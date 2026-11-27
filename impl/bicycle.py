"""線性單車模型：自己跑一次就懂它在算什麼。用法：python3 impl/bicycle.py

狀態 x = [β, r]（側滑角 rad、橫擺角速度 rad/s），輸入 δ（前輪轉向角 rad）。
參數取自 Mondek & Hromčík 2017 表 I；「過度轉向版」是把後軸側偏剛度改小的示意參數，不是真車。
會輸出兩張圖到 lessons/img/：轉向階躍響應、穩態橫擺增益隨車速的變化。
"""
import pathlib

import matplotlib
import numpy as np
from scipy.integrate import solve_ivp

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams["font.family"] = ["Noto Sans CJK TC", "sans-serif"]
OUT = pathlib.Path(__file__).resolve().parent.parent / "lessons/img"

BASE = dict(m=1500.0, Iz=2000.0, lf=1.3, lr=1.7, CF=100000.0, CR=120000.0)  # Mondek 2017
OVER = dict(BASE, CR=70000.0)  # 示意：後輪抓地變弱 → 過度轉向


def AB(p, v):
    """步驟 6 推出來的狀態空間矩陣。"""
    m, Iz, lf, lr, CF, CR = (p[k] for k in ("m", "Iz", "lf", "lr", "CF", "CR"))
    A = np.array([[-(CF + CR) / (m * v), -1 - (CF * lf - CR * lr) / (m * v**2)],
                  [-(CF * lf - CR * lr) / Iz, -(CF * lf**2 + CR * lr**2) / (Iz * v)]])
    B = np.array([CF / (m * v), CF * lf / Iz])
    return A, B


def yaw_gain(p, v):
    """穩態：ẋ = 0 → x = −A⁻¹ B δ，取 r/δ。"""
    A, B = AB(p, v)
    return -np.linalg.solve(A, B)[1]


def step(p, v, delta=np.radians(1.0), t_end=1.5):
    A, B = AB(p, v)
    sol = solve_ivp(lambda t, x: A @ x + B * delta, (0, t_end), [0.0, 0.0], max_step=0.005)
    return sol.t, sol.y


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # 圖 1：前輪突然轉 1 度，三種車速下 r(t)、β(t)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), constrained_layout=True)
    for v, c in ((10, "#8a8f98"), (15.5, "#1f6feb"), (25, "#e8590c")):
        t, x = step(BASE, v)
        ax[0].plot(t, np.degrees(x[1]), color=c, lw=2, label=f"v = {v} m/s")
        ax[1].plot(t, np.degrees(x[0]), color=c, lw=2)
    ax[0].set(title="橫擺角速度 r（前輪轉 1°）", xlabel="時間 (s)", ylabel="deg/s")
    ax[1].set(title="側滑角 β", xlabel="時間 (s)", ylabel="deg")
    ax[0].legend(frameon=False)
    for a in ax:
        a.grid(alpha=.3)
        a.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / "bicycle-step.png", dpi=130)

    # 圖 2：穩態橫擺增益 r/δ 隨車速
    vs = np.linspace(2, 60, 300)
    fig, ax = plt.subplots(figsize=(9, 3.4), constrained_layout=True)
    L = BASE["lf"] + BASE["lr"]
    ax.plot(vs, vs / L, color="#8a8f98", lw=1.5, ls="--", label="中性轉向：v / L")
    ax.plot(vs, [yaw_gain(BASE, v) for v in vs], color="#1f6feb", lw=2.5, label="Mondek 參數（不足轉向）")
    vo = vs[vs < 58]
    ax.plot(vo, [yaw_gain(OVER, v) for v in vo], color="#e8590c", lw=2.5, label="示意：後輪變弱（過度轉向）")
    ax.set(title="穩態橫擺增益 r/δ：車速越快，同樣轉角轉得越快嗎？", xlabel="車速 v (m/s)", ylabel="r/δ (1/s)", ylim=(0, 40))
    ax.legend(frameon=False)
    ax.grid(alpha=.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUT / "bicycle-gain.png", dpi=130)

    A, B = AB(BASE, 15.5)
    eig = np.linalg.eigvals(A)
    print("v = 15.5 m/s 時 A =\n", A.round(3))
    print("B =", B.round(3))
    print("極點 =", eig.round(2))
    print(f"穩態橫擺增益 r/δ = {yaw_gain(BASE, 15.5):.2f} 1/s")
    m, lf, lr, CF, CR = (OVER[k] for k in ("m", "lf", "lr", "CF", "CR"))
    print(f"示意過度轉向車的臨界車速 = {np.sqrt(CF * CR * L**2 / (m * (CF * lf - CR * lr))):.1f} m/s")
    print("圖已存到", OUT)


if __name__ == "__main__":
    main()
