"""「物理＋學習」五個學習頁共用的小實驗設定。

情境：同一台單車模型（參數取自 Mondek & Hromčík 2017，見 bicycle-model-lesson），
但「物理模型」把後軸側偏剛度 CR 估錯了。每一頁用一種接法把誤差補回來，數字都是 Wiki 的示意實驗，不是論文結果。

狀態 x = [β, r]（側滑角 rad、橫擺角速度 rad/s），輸入 δ（前輪轉向角 rad），車速固定 15.5 m/s。
"""
import pathlib

import matplotlib
import numpy as np
from scipy.linalg import expm

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams["font.family"] = ["Noto Sans CJK TC", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
IMG = pathlib.Path(__file__).resolve().parent.parent / "lessons/img"
IMG.mkdir(parents=True, exist_ok=True)

V = 15.5
TRUE = dict(m=1500.0, Iz=2000.0, lf=1.3, lr=1.7, CF=100000.0, CR=120000.0)  # 「真車」：Mondek 2017 表 I
NOMINAL = dict(TRUE, CR=80000.0)  # 「物理模型」：示意，把 CR 估小了三分之一

BLUE, ORANGE, GREY, GREEN, INK = "#1f6feb", "#e8590c", "#8a8f98", "#0b7a52", "#1b1d21"


def AB(p, v=V):
    """bicycle-model-lesson 步驟 6 的連續時間 A、B。"""
    m, Iz, lf, lr, CF, CR = (p[k] for k in ("m", "Iz", "lf", "lr", "CF", "CR"))
    A = np.array([[-(CF + CR) / (m * v), -1 - (CF * lf - CR * lr) / (m * v**2)],
                  [-(CF * lf - CR * lr) / Iz, -(CF * lf**2 + CR * lr**2) / (Iz * v)]])
    B = np.array([[CF / (m * v)], [CF * lf / Iz]])
    return A, B


def discrete(p, dt, v=V):
    """零階保持離散化：x[k+1] = Ad x[k] + Bd δ[k]。"""
    A, B = AB(p, v)
    M = expm(np.block([[A, B], [np.zeros((1, 3))]]) * dt)
    return M[:2, :2], M[:2, 2:]


def yaw_gain(p, v=V):
    A, B = AB(p, v)
    return float(-np.linalg.solve(A, B)[1, 0])


def reference(t):
    """要追的橫擺角速度 r_ref(t)（rad/s）：先右轉、再左轉、最後一段正弦，像一段連續彎。"""
    r = np.where(t < 1.0, 0.0, np.where(t < 2.5, 0.08, np.where(t < 4.0, -0.06, 0.0)))
    return r + np.where(t >= 4.0, 0.07 * np.sin(2 * np.pi * 0.5 * (t - 4.0)), 0.0)


def style(ax):
    ax.grid(alpha=.3)
    ax.spines[["top", "right"]].set_visible(False)
