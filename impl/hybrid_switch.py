"""DWA／RL 切換規則的示意實驗（hybrid-switch-lesson 用）。用法：python3 impl/hybrid_switch.py

Sharma 等人 2024（s23）的切換規則：規劃器每秒跑 5 次（5 Hz）；每次檢查「眼前那段路有沒有被擋」；
記住最近 n = 3 次結果，三次都是「被擋」才用 SAC（強化學習），否則用 DWA（傳統）。

這裡不重做導航，只看這條規則本身：
- 情境：第 4 秒到第 8 秒路上真的有障礙物；其他時間路是通的。
- 每次檢查會出錯：通的路有 p 的機率被誤判成「被擋」，被擋的路也有 p 的機率被誤判成「通」（示意：p = 0.15）。
- 比較 n = 1（每次只看這一次）和 n = 3（論文的設定），各模擬 2,000 次。
- 看三件事：切換次數（來回亂切會讓動作不連續）、真的被擋時要等多久才換成 SAC、路通時被誤用 SAC 的時間比例。

另外把論文表 I 的數字畫成圖（數字照抄來源頁，不是我的實驗）。
"""
import numpy as np

from hybrid_common import BLUE, GREY, IMG, ORANGE, plt, style

HZ, SECONDS, P_ERR = 5, 12.0, 0.15
T = np.arange(0, SECONDS, 1 / HZ)
BLOCKED = (T >= 4.0) & (T < 8.0)


def simulate(n, rng):
    obs = np.where(rng.random(len(T)) < P_ERR, ~BLOCKED, BLOCKED)
    use_rl = np.array([k >= n - 1 and obs[k - n + 1:k + 1].all() for k in range(len(T))])
    switches = int(np.sum(use_rl[1:] != use_rl[:-1]))
    first = np.argmax(use_rl & BLOCKED) if (use_rl & BLOCKED).any() else None
    delay = (T[first] - 4.0) if first is not None else np.nan
    false_rl = use_rl[~BLOCKED].mean()
    blocked_dwa = (~use_rl[BLOCKED]).mean()
    return obs, use_rl, switches, delay, false_rl, blocked_dwa


def main():
    rng = np.random.default_rng(0)
    stats = {}
    for n in (1, 3):
        r = [simulate(n, rng) for _ in range(2000)]
        stats[n] = dict(sw=np.mean([x[2] for x in r]), delay=np.nanmean([x[3] for x in r]),
                        false_rl=np.mean([x[4] for x in r]), blocked_dwa=np.mean([x[5] for x in r]))
        s = stats[n]
        print(f"n = {n}：平均切換 {s['sw']:.1f} 次；被擋後平均 {s['delay']:.2f} s 才換成 SAC；"
              f"路通時誤用 SAC {100 * s['false_rl']:.1f}% 的時間；被擋時還在用 DWA {100 * s['blocked_dwa']:.1f}% 的時間")

    # 圖 1：一次模擬的時間軸
    obs, rl1, *_ = simulate(1, np.random.default_rng(3))
    rng3 = np.random.default_rng(3)
    obs3, rl3, *_ = simulate(3, rng3)
    fig, ax = plt.subplots(figsize=(9, 3.4), constrained_layout=True)
    ax.axvspan(4, 8, color=GREY, alpha=.15, lw=0)
    ax.text(6, 3.55, "路真的被擋（第 4–8 秒）", ha="center", fontsize=10, color="#55585e")
    ax.scatter(T, np.where(obs3, 2.6, 2.4), s=14, color="k", label="每次檢查的結果（上＝被擋，下＝通；有 15% 會判錯）")
    ax.step(T, np.where(rl1, 1.6, 1.0), where="post", color=ORANGE, lw=2, label="n = 1：看到一次被擋就換 SAC")
    ax.step(T, np.where(rl3, 0.6, 0.0), where="post", color=BLUE, lw=2, label="n = 3（論文）：連續三次被擋才換")
    ax.set_yticks([0, 0.6, 1.0, 1.6, 2.4, 2.6], ["DWA", "SAC", "DWA", "SAC", "通", "被擋"])
    ax.set(title="切換規則：一次就換會來回亂切；連三次才換比較穩，但慢一點（示意實驗）", xlabel="時間 (s)",
           ylim=(-0.3, 3.9))
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1)
    style(ax)
    fig.set_size_inches(9, 4.4)
    fig.savefig(IMG / "hybrid-switch-timeline.png", dpi=130)

    # 圖 2：論文表 I（s23）
    sc = ["C1 蜿蜒窄門", "C2 突然出現的障礙物", "C3 迎面行人"]
    time = {"DWA": [21.80, 30.70, 27.50], "SAC": [37.20, 28.50, 33.10], "Hybrid": [21.10, 23.60, 27.10]}
    coll = {"DWA": [50, 100, 100], "SAC": [0, 0, 0], "Hybrid": [0, 0, 0]}
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), constrained_layout=True)
    x = np.arange(3)
    for i, (k, c) in enumerate((("DWA", GREY), ("SAC", ORANGE), ("Hybrid", BLUE))):
        ax[0].bar(x + (i - 1) * 0.27, time[k], 0.27, color=c, label=k)
        ax[1].bar(x + (i - 1) * 0.27, coll[k], 0.27, color=c, label=k)
    ax[0].set(title="完成時間 (s)", xticks=x)
    ax[1].set(title="碰撞比例 (%)", xticks=x)
    for a in ax:
        a.set_xticklabels(sc, fontsize=9)
        style(a)
    ax[0].legend(frameon=False)
    fig.suptitle("Sharma 等人 2024 表 I（實機，每個場景 10 趟）", fontsize=12)
    fig.savefig(IMG / "hybrid-switch-table.png", dpi=130)
    print("圖已存到", IMG)


if __name__ == "__main__":
    main()
