"""致動器網路的示意實驗（actuator-net-lesson 用）。用法：python3 impl/actuator_net.py

Hwangbo 2019 的做法：剛體部分用物理模擬器，最難建模的「致動器」（指令 → 實際輸出）改用神經網路，
網路從實機紀錄學。這裡換成車的版本：
- 剛體：單車模型（物理，hybrid_common.TRUE）。
- 致動器：轉向機構，指令 δ_cmd → 實際前輪角 δ。「真的」轉向機構有 0.02 s 延遲、一階落後（τ = 0.06 s）和轉速上限
  （0.5 rad/s）。這三個數字是示意，不是量測值。
- 三種致動器模型：理想（δ = δ_cmd）、手寫的分析模型（只有一階落後，τ 猜成 0.04 s）、學到的網路。
- 網路輸入照 Hwangbo：誤差 δ_cmd − δ 與 δ 的變化率，取 t、t−0.01、t−0.02 三個時刻；輸出下一步的變化率。
  Hwangbo 用 3 層 × 32、softsign；sklearn 沒有 softsign，改用 tanh（Hwangbo 說兩者驗證誤差相近）。
- 資料：照 Hwangbo「正弦掃頻＋手動擾動」的精神，送 1–6 Hz 正弦加隨機跳動的指令，100 Hz 記錄 4 分鐘。

最後把同一個「在理想致動器上調好」的橫擺角速度回授控制器，分別放進四種模擬裡看。
"""
import numpy as np
from sklearn.neural_network import MLPRegressor

from hybrid_common import BLUE, GREEN, GREY, IMG, ORANGE, TRUE, discrete, plt, reference, style

DT = 0.01
DELAY = 2            # 0.02 s
TAU_TRUE, TAU_GUESS = 0.06, 0.04
RATE = 0.5           # rad/s
AD, BD = discrete(TRUE, DT)


class TrueSteer:
    def __init__(self):
        self.buf = [0.0] * DELAY
        self.d = 0.0

    def step(self, cmd):
        self.buf.append(cmd)
        c = self.buf.pop(0)
        rate = np.clip((c - self.d) / TAU_TRUE, -RATE, RATE)
        self.d += rate * DT
        return self.d


class AnalyticSteer:
    def __init__(self):
        self.d = 0.0

    def step(self, cmd):
        self.d += (cmd - self.d) / TAU_GUESS * DT
        return self.d


class IdealSteer:
    def step(self, cmd):
        return cmd


def features(err_hist, rate_hist):
    return np.array([err_hist[-1], err_hist[-2], err_hist[-3], rate_hist[-1], rate_hist[-2], rate_hist[-3]])


class NetSteer:
    def __init__(self, net, scale):
        self.net, self.scale = net, scale
        self.d, self.e, self.r = 0.0, [0.0] * 3, [0.0] * 3

    def step(self, cmd):
        self.e.append(cmd - self.d)
        rate = float(self.net.predict((features(self.e, self.r) / self.scale)[None])[0])
        self.r.append(rate)
        self.d += rate * DT
        return self.d


def excitation(rng, seconds):
    t = np.arange(0, seconds, DT)
    f = 1 + 5 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 37))          # 1–6 Hz 慢慢掃
    amp = np.radians(2 + 3 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 23)))
    cmd = amp * np.sin(2 * np.pi * np.cumsum(f) * DT)
    jumps = np.repeat(rng.normal(0, np.radians(2), len(t) // 50 + 1), 50)[:len(t)]  # 每 0.5 s 隨機跳一次
    return cmd + jumps


def dataset(cmd):
    act = TrueSteer()
    d_prev, e, r, X, y = 0.0, [0.0] * 3, [0.0] * 3, [], []
    for c in cmd:
        e.append(c - d_prev)
        x = features(e, r)
        d = act.step(c)
        rate = (d - d_prev) / DT
        X.append(x)
        y.append(rate)
        r.append(rate)
        d_prev = d
    return np.array(X), np.array(y)


def one_step_errors(cmd, model_fn):
    """每一步都從真實狀態出發，只預測下一步的變化率（像 Hwangbo 圖 6 的力矩預測）。"""
    X, y = dataset(cmd)
    return np.sqrt(np.mean((model_fn(X) - y) ** 2))


def closed_loop(steer, kp=0.6, seconds=7.0):
    t = np.arange(0, seconds, DT)
    rref = reference(t)
    x, rs, ds = np.zeros(2), [], []
    for rr in rref:
        cmd = rr / 4.14 + kp * (rr - x[1])   # 前饋用真車增益 4.14 1/s，再加比例回授
        d = steer.step(cmd)
        x = AD @ x + BD[:, 0] * d
        rs.append(x[1])
        ds.append(d)
    return t, rref, np.array(rs), np.array(ds)


def main():
    rng = np.random.default_rng(0)
    X, y = dataset(excitation(rng, 240))
    scale = np.abs(X).max(0) + 1e-9
    n = int(0.9 * len(X))
    net = MLPRegressor(hidden_layer_sizes=(32, 32, 32), activation="tanh", max_iter=400, random_state=0,
                       early_stopping=False, learning_rate_init=1e-3, tol=1e-7)
    net.fit(X[:n] / scale, y[:n])
    val = lambda f: np.sqrt(np.mean((f(X[n:]) - y[n:]) ** 2))
    ideal_fn = lambda Z: Z[:, 0] / DT          # 理想：一步就到指令
    analytic_fn = lambda Z: Z[:, 0] / TAU_GUESS
    net_fn = lambda Z: net.predict(Z / scale)
    print(f"資料：{len(X)} 筆（{len(X) * DT / 60:.0f} 分鐘，100 Hz），90% 訓練、10% 驗證")
    print("驗證集，下一步轉向角速度的均方根誤差 (deg/s)：")
    for name, f in (("理想", ideal_fn), ("分析", analytic_fn), ("網路", net_fn)):
        print(f"  {name}：{np.degrees(val(f)):.2f}")
    test_cmd = excitation(np.random.default_rng(1), 30)
    print("另一段沒看過的指令（30 秒）：")
    for name, f in (("理想", ideal_fn), ("分析", analytic_fn), ("網路", net_fn)):
        print(f"  {name}：{np.degrees(one_step_errors(test_cmd, f)):.2f}")

    runs = [("真的轉向機構（「實車」）", TrueSteer(), "k", 4.0),
            ("模擬：理想致動器", IdealSteer(), GREY, 1.8),
            ("模擬：手寫分析模型", AnalyticSteer(), ORANGE, 1.8),
            ("模擬：學到的致動器網路", NetSteer(net, scale), BLUE, 1.8)]
    fig, ax = plt.subplots(figsize=(9, 3.6), constrained_layout=True)
    out = {}
    for name, st, c, lw in runs:
        t, rref, r, d = closed_loop(st)
        out[name] = r
        ax.plot(t, np.degrees(r), color=c, lw=lw, label=name, ls="--" if c == BLUE else "-",
                alpha=.35 if c == "k" else 1)
    ax.plot(t, np.degrees(rref), color=GREEN, lw=1, ls=":", label="目標 r_ref")
    ax.set(title="同一個控制器：理想致動器的模擬看起來很穩，實車卻在抖（示意實驗）",
           xlabel="時間 (s)", ylabel="r (deg/s)", xlim=(0.8, 4.2))
    ax.legend(frameon=False, fontsize=9, ncol=2)
    style(ax)
    fig.savefig(IMG / "actuator-net-closed-loop.png", dpi=130)
    real = out["真的轉向機構（「實車」）"]
    print("閉迴路：模擬和實車的 r 差多少（RMS，deg/s）：")
    for name, r in out.items():
        if r is not real:
            print(f"  {name}：{np.degrees(np.sqrt(np.mean((r - real) ** 2))):.2f}")
    print("圖已存到", IMG)


if __name__ == "__main__":
    main()
