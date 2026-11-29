"""殘差強化學習的示意實驗（residual-rl-lesson、residual-policy-lesson 用）。用法：python3 impl/residual_rl.py

任務：讓車的橫擺角速度 r 跟上 r_ref(t)。
- 基礎控制器 π_H：只用「物理模型」的穩態增益做前饋，δ = r_ref / G_nominal。因為 CR 估錯，增益估錯，會有穩態誤差。
- 殘差 π_θ：線性函數 θ·φ(s)，φ = [r_ref, r_ref − r, β]，θ 從 0 開始（Silver 2018 的零初始化）。
- 實際送出：δ = π_H + π_θ（Johannink 2019 式 5）。
- 從零學：同樣的線性策略、同樣的學習法，但沒有 π_H。

學習法：論文用 TD3（Johannink）或 DDPG+HER（Silver）。這裡為了讓程式短、看得懂，改用最簡單的「隨機方向搜尋」
（每輪試 8 個方向的 ±擾動，往回報變好的方向走）。這不是論文的演算法，只示範「加在動作上」這個結構。
獎勵 = −(r − r_ref) 的均方根，單位 deg/s（發散的回合記成 20）。每種設定跑 10 個種子。
"""
import numpy as np

from hybrid_common import (BLUE, GREEN, GREY, IMG, NOMINAL, ORANGE, TRUE, discrete, plt, reference, style,
                           yaw_gain)

DT = 0.01
T = np.arange(0, 7.0, DT)
RREF = reference(T)
AD, BD = discrete(TRUE, DT)
G_NOM = yaw_gain(NOMINAL)
G_TRUE = yaw_gain(TRUE)
QUANT = np.radians(0.25)  # Silver 頁用：把基礎控制器的輸出量化成 0.25° 一格（不可微分）


def base_ff(rref, x):
    return rref / G_NOM


def base_quantized(rref, x):
    return np.round(rref / G_NOM / QUANT) * QUANT


def rollout(theta, base, noise=0.0, rng=None):
    x = np.zeros(2)
    err = np.empty(len(T))
    for k, rr in enumerate(RREF):
        phi = np.array([rr, rr - x[1], x[0]])
        d = (base(rr, x) if base else 0.0) + theta @ phi
        if noise:
            d += noise * rng.standard_normal()
        x = AD @ x + BD[:, 0] * d
        err[k] = x[1] - rr
    rms = np.degrees(np.sqrt(np.mean(err**2)))
    return -min(rms, 20.0) if np.isfinite(rms) else -20.0  # 發散的回合一律記成 20 deg/s


def search(base, theta0, iters=40, n_dir=8, sigma=0.05, step=0.02, seed=0):
    rng = np.random.default_rng(seed)
    th = theta0.copy()
    curve = [rollout(th, base)]
    for _ in range(iters):
        d = rng.standard_normal((n_dir, 3))
        rp = np.array([rollout(th + sigma * di, base) for di in d])
        rm = np.array([rollout(th - sigma * di, base) for di in d])
        sr = np.concatenate([rp, rm]).std() + 1e-8
        th = th + step / (n_dir * sr) * ((rp - rm)[:, None] * d).sum(0)
        curve.append(rollout(th, base))
    return np.array(curve), th


def band(ax, curves, color, label):
    x = np.arange(curves.shape[1]) * 16  # 每輪 16 回合
    ax.plot(x, curves.mean(0), color=color, lw=2.2, label=label)
    ax.fill_between(x, curves.min(0), curves.max(0), color=color, alpha=.15, lw=0)


def main():
    seeds = range(10)
    print(f"真車穩態增益 {G_TRUE:.2f} 1/s，物理模型以為是 {G_NOM:.2f} 1/s")
    z = np.zeros(3)
    r_base = rollout(z, base_ff)
    r_ideal = rollout(z, lambda rr, x: rr / G_TRUE)
    res = np.array([search(base_ff, z, seed=s)[0] for s in seeds])
    scr = np.array([search(None, z, seed=s)[0] for s in seeds])
    print(f"只用基礎控制器：{-r_base:.2f} deg/s；用真車增益的前饋（參考）：{-r_ideal:.2f} deg/s")
    print(f"殘差：開始 {-res[:, 0].mean():.2f}，第 10 輪 {-res[:, 10].mean():.2f}，最後 {-res[:, -1].mean():.2f} deg/s")
    print(f"從零學：開始 {-scr[:, 0].mean():.2f}，第 10 輪 {-scr[:, 10].mean():.2f}，最後 {-scr[:, -1].mean():.2f} deg/s")

    # 圖 1（Johannink 頁）：學習曲線
    fig, ax = plt.subplots(figsize=(9, 3.6), constrained_layout=True)
    band(ax, -res, BLUE, "殘差：物理前饋 + 學到的修正")
    band(ax, -scr, ORANGE, "從零學：沒有物理前饋")
    ax.axhline(-r_base, color=GREY, ls="--", lw=1.5, label="只用物理前饋（不學）")
    ax.set(title="追橫擺角速度的誤差：殘差從「物理模型的成績」起跑（示意實驗，10 個種子）",
           xlabel="跑過的回合數", ylabel="誤差 RMS (deg/s)", ylim=(0, None))
    ax.legend(frameon=False)
    style(ax)
    fig.savefig(IMG / "residual-rl-curve.png", dpi=130)

    # 圖 2（Johannink 頁）：學完之後的響應
    _, th = search(base_ff, z, seed=0)
    fig, ax = plt.subplots(figsize=(9, 3.2), constrained_layout=True)
    for theta, base, c, lab in ((z, base_ff, GREY, "只用物理前饋"), (th, base_ff, BLUE, "加上學到的殘差")):
        x = np.zeros(2)
        rs = []
        for rr in RREF:
            d = base(rr, x) + theta @ np.array([rr, rr - x[1], x[0]])
            x = AD @ x + BD[:, 0] * d
            rs.append(x[1])
        ax.plot(T, np.degrees(rs), color=c, lw=2, label=lab)
    ax.plot(T, np.degrees(RREF), color="k", lw=1, ls=":", label="目標 r_ref")
    ax.set(title="學完之後：殘差把「增益估錯」造成的落差補回來", xlabel="時間 (s)", ylabel="r (deg/s)")
    ax.legend(frameon=False, ncol=3)
    style(ax)
    fig.savefig(IMG / "residual-rl-response.png", dpi=130)
    print("學到的 θ =", th.round(3))

    # 圖 3（Silver 頁）：不可微分的基礎控制器；零初始化 vs 隨機初始化
    rq = rollout(z, base_quantized)
    zero = np.array([search(base_quantized, z, seed=s)[0] for s in seeds])
    rand = np.array([search(base_quantized, np.random.default_rng(100 + s).normal(0, 0.1, 3), seed=s)[0] for s in seeds])
    print(f"量化的基礎控制器：{-rq:.2f} deg/s")
    print(f"零初始化：開始 {-zero[:, 0].mean():.2f}，最後 {-zero[:, -1].mean():.2f}；"
          f"隨機初始化：開始 {-rand[:, 0].mean():.2f}（最差 {-rand[:, 0].min():.2f}），最後 {-rand[:, -1].mean():.2f} deg/s")
    fig, ax = plt.subplots(figsize=(9, 3.6), constrained_layout=True)
    band(ax, -zero, BLUE, "殘差最後一層設成 0：一開始就等於基礎控制器")
    band(ax, -rand, GREEN, "殘差隨機初始化：一開始比基礎控制器還差")
    ax.axhline(-rq, color=GREY, ls="--", lw=1.5, label="只用基礎控制器（量化成 0.25° 一格，不可微分）")
    ax.set(title="零初始化讓殘差「不會先把好控制器弄壞」（示意實驗，10 個種子）",
           xlabel="跑過的回合數", ylabel="誤差 RMS (deg/s)", ylim=(0, None))
    ax.legend(frameon=False)
    style(ax)
    fig.savefig(IMG / "residual-policy-init.png", dpi=130)
    print("圖已存到", IMG)


if __name__ == "__main__":
    main()
