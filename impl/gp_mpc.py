"""學習式 MPC 的示意實驗（gp-mpc-lesson 用）。用法：python3 impl/gp_mpc.py

照 Hewing、Kabzan、Zeilinger（s22）的模型結構：x[k+1] = f(x, u) + B_d·g(x, u)
- 「真車」：單車模型，但輪胎會飽和：每根軸的側向力 F = F_max·tanh(C·α / F_max)，F_max = μ·軸荷，μ = 0.6（示意，
  像濕路面）。所以轉得越急，真車和線性模型差越多。
- f：物理模型＝線性單車模型（輪胎不飽和），而且 CR 估錯（hybrid_common.NOMINAL）。
- g：從資料學的殘差，用高斯過程（GP）。訓練資料 y = x[k+1] − f(x[k], u[k])，這裡 B_d = I（兩個狀態都修）。
- 資料：在「真車」上隨機打方向盤（±4° 內）6.5 秒，每 20 ms 一筆，共 325 筆（筆數照 s22 的賽車實驗），
  狀態加一點量測雜訊。
- 目標 r_ref：hybrid_common.reference 放大 3 倍、再用 0.2 s 的一階濾波變平滑（駕駛不會瞬間打方向盤），
  側向加速度最高約 3.9 m/s²，輪胎進入非線性區。
- MPC：每 20 ms 往前預測 15 步（0.3 s），找一串轉角讓 r 跟上 r_ref，轉角限制 ±3°。
  GP 平均值在目前狀態附近線性化（s22 也用線性化傳遞），所以每一步是一個帶上下限的最小平方問題。
比較三種預測模型：只有物理模型、物理＋GP、真車模型（上限參考）。
"""
import numpy as np
from scipy.optimize import lsq_linear
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel

from hybrid_common import BLUE, GREY, IMG, NOMINAL, ORANGE, TRUE, discrete, plt, reference, style

DT, N = 0.02, 15
UMAX = np.radians(6.0)
MU, G = 0.6, 9.81
REF_SCALE = 3.0
Q, R, S = 1.0, 1e-3, 5e-2
AT, BT = discrete(TRUE, DT)
AN, BN = discrete(NOMINAL, DT)


def deriv(x, u, p=TRUE, v=15.5):
    m, Iz, lf, lr, CF, CR = (p[k] for k in ("m", "Iz", "lf", "lr", "CF", "CR"))
    L = lf + lr
    beta, r = x
    aF = u - beta - lf * r / v
    aR = -beta + lr * r / v
    FmF, FmR = MU * m * G * lr / L, MU * m * G * lf / L
    FF = FmF * np.tanh(CF * aF / FmF)
    FR = FmR * np.tanh(CR * aR / FmR)
    return np.array([(FF + FR) / (m * v) - r, (lf * FF - lr * FR) / Iz])


def f_true(x, u, sub=4):
    h = DT / sub
    for _ in range(sub):  # RK4
        k1 = deriv(x, u)
        k2 = deriv(x + h / 2 * k1, u)
        k3 = deriv(x + h / 2 * k2, u)
        k4 = deriv(x + h * k3, u)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return x


def f_nom(x, u):
    return AN @ x + BN[:, 0] * u


def collect(rng):
    x, Z, Y = np.zeros(2), [], []
    u_seq = np.repeat(rng.uniform(-4, 4, 70), 5)[:325]  # 每 0.1 s 換一個轉角
    for u in np.radians(u_seq):
        xn = f_true(x, u) + rng.normal(0, [2e-5, 1e-4])
        Z.append([x[0], x[1], u])
        Y.append(xn - f_nom(x, u))
        x = xn
    return np.array(Z), np.array(Y)


class GPModel:
    def __init__(self, Z, Y):
        self.s = np.abs(Z).max(0)
        self.gps = []
        for j in range(2):
            k = ConstantKernel(1.0) * RBF([1.0, 1.0, 1.0], (1e-2, 1e3)) + WhiteKernel(1e-4, (1e-8, 1e-1))
            gp = GaussianProcessRegressor(k, normalize_y=True, random_state=0, n_restarts_optimizer=2)
            gp.fit(Z / self.s, Y[:, j])
            self.gps.append(gp)

    def mean_std(self, Z):
        out = [gp.predict(np.atleast_2d(Z) / self.s, return_std=True) for gp in self.gps]
        return np.stack([o[0] for o in out], 1), np.stack([o[1] for o in out], 1)


def linearize(fn, x, u, eps=1e-5):
    f0 = fn(x, u)
    A = np.stack([(fn(x + eps * e, u) - f0) / eps for e in np.eye(2)], 1)
    B = ((fn(x, u + eps) - f0) / eps)[:, None]
    c = f0 - A @ x - B[:, 0] * u
    return A, B, c


def mpc_step(fn, x0, u_prev, rref):
    A, B, c = linearize(fn, x0, u_prev)
    # 堆疊：x_i = A^i x0 + Σ A^{i-1-j}(B u_j + c)，只取 r（第二個狀態）
    rows, rhs = [], []
    Ap = np.eye(2)
    pw = [np.linalg.matrix_power(A, i) for i in range(N + 1)]
    for i in range(1, N + 1):
        row = np.zeros(N)
        for j in range(i):
            row[j] = (pw[i - 1 - j] @ B)[1, 0]
        free = (pw[i] @ x0 + sum(pw[i - 1 - j] @ c for j in range(i)))[1]
        rows.append(np.sqrt(Q) * row)
        rhs.append(np.sqrt(Q) * (rref[i - 1] - free))
    D = np.eye(N) - np.eye(N, k=-1)
    d0 = np.zeros(N)
    d0[0] = u_prev
    M = np.vstack([np.array(rows), np.sqrt(R) * np.eye(N), np.sqrt(S) * D])
    b = np.concatenate([rhs, np.zeros(N), np.sqrt(S) * d0])
    return lsq_linear(M, b, bounds=(-UMAX, UMAX)).x[0]


def ref(t):
    raw = REF_SCALE * reference(t)
    out, y = np.empty_like(raw), 0.0
    for i, v in enumerate(raw):
        y += (v - y) * DT / 0.2
        out[i] = y
    return out


def run(fn, seconds=7.0):
    t = np.arange(0, seconds, DT)
    rref_full = ref(np.arange(0, seconds + N * DT, DT))
    x, u, rs = np.zeros(2), 0.0, []
    for k in range(len(t)):
        u = mpc_step(fn, x, u, rref_full[k + 1:k + 1 + N])
        x = f_true(x, u)
        rs.append(x[1])
    return t, rref_full[:len(t)], np.array(rs)


def main():
    Z, Y = collect(np.random.default_rng(0))
    gp = GPModel(Z, Y)
    f_gp = lambda x, u: f_nom(x, u) + gp.mean_std(np.array([x[0], x[1], u]))[0][0]
    print(f"訓練資料 {len(Z)} 筆；GP 核參數：")
    for g in gp.gps:
        print("  ", g.kernel_)

    # 驗算學習頁的公式：μ = k*ᵀ (K + σ²I)⁻¹ y，σ² = k** − k*ᵀ (K + σ²I)⁻¹ k*（在正規化後的尺度上）。
    # sklearn 的 return_std 把量測雜訊 σ_n² 也算進去，所以比對時手算的變異數要加上它。
    g = gp.gps[1]
    kern, noise = g.kernel_.k1, g.kernel_.k2.noise_level
    Xs = Z / gp.s
    ys = (Y[:, 1] - g._y_train_mean) / g._y_train_std
    zq = np.array([[0.0, 0.0, np.radians(2.0)]]) / gp.s
    K = kern(Xs) + noise * np.eye(len(Xs))
    ks = kern(Xs, zq)[:, 0]
    mu_hand = ks @ np.linalg.solve(K, ys) * g._y_train_std + g._y_train_mean
    var_hand = (kern(zq)[0, 0] - ks @ np.linalg.solve(K, ks) + noise) * g._y_train_std ** 2
    mu_sk, sd_sk = g.predict(zq, return_std=True)
    print(f"公式驗算（δ = 2°）：手算 μ = {mu_hand:.6e}、sklearn {mu_sk[0]:.6e}；"
          f"手算 σ = {np.sqrt(var_hand):.6e}、sklearn {sd_sk[0]:.6e}")

    res = {}
    fig, ax = plt.subplots(figsize=(9, 3.6), constrained_layout=True)
    for name, fn, c, ls in (("MPC＋只有物理模型", f_nom, ORANGE, "-"), ("MPC＋物理模型＋GP 殘差", f_gp, BLUE, "-"),
                            ("MPC＋真車模型（參考）", f_true, GREY, "--")):
        t, rr, r = run(fn)
        res[name] = np.degrees(np.sqrt(np.mean((r - rr) ** 2)))
        ax.plot(t, np.degrees(r), color=c, lw=2, ls=ls, label=f"{name}：誤差 {res[name]:.2f} deg/s")
    ax.plot(t, np.degrees(rr), color="k", lw=1, ls=":", label="目標 r_ref")
    ax.set(title="物理模型估錯時，MPC 有固定的落差；補上 GP 學到的殘差就幾乎消失（示意實驗）",
           xlabel="時間 (s)", ylabel="r (deg/s)")
    ax.legend(frameon=False, fontsize=9)
    style(ax)
    fig.savefig(IMG / "gp-mpc-tracking.png", dpi=130)
    for k, v in res.items():
        print(f"{k}：誤差 RMS {v:.3f} deg/s")

    # GP 知道自己哪裡不確定：β = r = 0，只改 δ，看 r 那一維殘差的預測
    us = np.radians(np.linspace(-10, 10, 401))
    Zq = np.stack([np.zeros_like(us), np.zeros_like(us), us], 1)
    mu, sd = gp.mean_std(Zq)
    truth = np.array([(f_true(np.zeros(2), u) - f_nom(np.zeros(2), u))[1] for u in us])
    fig, ax = plt.subplots(figsize=(9, 4.2), constrained_layout=True)
    ax.axvspan(-4, 4, color=BLUE, alpha=.07, lw=0, label="有訓練資料的轉角範圍（±4°）")
    ax.fill_between(np.degrees(us), np.degrees(mu[:, 1] - 2 * sd[:, 1]), np.degrees(mu[:, 1] + 2 * sd[:, 1]),
                    color=BLUE, alpha=.2, lw=0, label="GP 平均 ± 2 個標準差")
    ax.plot(np.degrees(us), np.degrees(mu[:, 1]), color=BLUE, lw=2, label="GP 平均（學到的殘差）")
    ax.plot(np.degrees(us), np.degrees(truth), color="k", lw=1.2, ls="--", label="真正的殘差（真車 − 物理模型）")
    ax.set(title="GP 不只給答案，也給「有多不確定」：離資料越遠，帶子越寬",
           xlabel="前輪轉角 δ (deg)（β = r = 0）", ylabel="r 的一步殘差 (deg/s)")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    style(ax)
    fig.savefig(IMG / "gp-mpc-uncertainty.png", dpi=130)
    for dd in (0, 4, 8):
        i = np.argmin(abs(np.degrees(us) - dd))
        print(f"δ = {dd}° 時 GP 標準差 {np.degrees(sd[i, 1]):.3f} deg/s，GP 平均誤差 {np.degrees(mu[i, 1] - truth[i]):.3f} deg/s")
    print("圖已存到", IMG)


if __name__ == "__main__":
    main()
