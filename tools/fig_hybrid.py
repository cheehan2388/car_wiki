"""產生「物理＋學習」各頁的方塊圖（SVG）。用法：python3 tools/fig_hybrid.py

配色固定：藍色＝物理模型或傳統控制器，橘色＝學出來的部分，灰色＝真實世界。
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "lessons/img"
INK, BLUE, ORANGE, GREY, SOFT = "#1b1d21", "#1f6feb", "#e8590c", "#6b7078", "#f3f4f6"
FONT = 'font-family="Noto Sans TC, Noto Sans CJK TC, sans-serif"'


def svg(w, h, body):
    defs = "".join(
        f'<marker id="a{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for n, c in (("I", INK), ("B", BLUE), ("O", ORANGE), ("G", GREY)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>'
            f'<defs>{defs}</defs><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>')


def box(x, y, w, h, title, sub="", color=INK, fill="#fff", dash=False):
    d = ' stroke-dasharray="6 4"' if dash else ""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{color}" stroke-width="2"{d}/>'
    ty = y + h / 2 + (-4 if sub else 6)
    s += f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="16" font-weight="700" fill="{color}">{title}</text>'
    if sub:
        s += f'<text x="{x + w / 2}" y="{ty + 20}" text-anchor="middle" font-size="13" fill="{GREY}">{sub}</text>'
    return s


def arrow(pts, color=INK, label="", lx=None, ly=None, w=2):
    mk = {INK: "I", BLUE: "B", ORANGE: "O", GREY: "G"}[color]
    p = " ".join(f"{x},{y}" for x, y in pts)
    s = f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" marker-end="url(#a{mk})"/>'
    if label:
        if lx is None:
            (x1, y1), (x2, y2) = pts[0], pts[1]
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2 - 8
        s += f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="13" fill="{color}">{label}</text>'
    return s


def text(x, y, t, size=13, color=INK, anchor="middle", weight="400"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{t}</text>'


def circle_sum(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="15" fill="#fff" stroke="{INK}" stroke-width="2"/>'
            + text(x, y + 6, "+", 20, INK, weight="700"))


def residual_rl():
    b = text(20, 28, "殘差強化學習：物理控制器負責大部分，RL 只學「修正量」", 17, INK, "start", "700")
    b += box(40, 70, 200, 70, "狀態 s", "感測器量到的", GREY)
    b += box(320, 50, 220, 62, "基礎控制器 π_H", "人寫的、物理模型推的", BLUE)
    b += box(320, 140, 220, 62, "殘差策略 π_θ", "神經網路，RL 訓練", ORANGE)
    b += circle_sum(620, 126)
    b += box(700, 91, 140, 70, "機器人／車", "真實世界", GREY)
    b += arrow([(240, 95), (280, 95), (280, 81), (320, 81)])
    b += arrow([(240, 115), (280, 115), (280, 171), (320, 171)])
    b += arrow([(540, 81), (620, 81), (620, 109)], BLUE, "u_H", 580, 72)
    b += arrow([(540, 171), (620, 171), (620, 143)], ORANGE, "u_θ", 580, 192)
    b += arrow([(637, 126), (700, 126)], INK, "u", 668, 116)
    b += arrow([(770, 161), (770, 250), (430, 250), (430, 204)], GREY, "獎勵 r 只用來訓練 π_θ", 600, 270)
    b += text(668, 222, "u = u_H + u_θ", 15, INK, weight="700")
    return svg(880, 290, b)


def residual_policy():
    b = text(20, 28, "零初始化：訓練一開始，殘差的輸出是 0，整個策略就等於原本的控制器", 17, INK, "start", "700")
    b += box(40, 60, 230, 70, "初始策略 π(s)", "可以是規則、查表、MPC", BLUE)
    b += box(40, 160, 230, 90, "", "", ORANGE)
    b += text(155, 152, "殘差 f_θ(s)：小神經網路", 13, ORANGE, weight="700")
    # 小網路
    xs = [80, 135, 190, 240]
    for i, x in enumerate(xs[:-1]):
        for y1 in (185, 205, 225):
            for y2 in ((205,) if i == len(xs) - 2 else (185, 205, 225)):
                col = ORANGE if i == len(xs) - 2 else "#c9cbcf"
                b += f'<line x1="{x}" y1="{y1}" x2="{xs[i + 1]}" y2="{y2}" stroke="{col}" stroke-width="{2 if col == ORANGE else 1}" stroke-dasharray="{"4 3" if col == ORANGE else ""}"/>'
    for i, x in enumerate(xs):
        for y in ((205,) if i == len(xs) - 1 else (185, 205, 225)):
            b += f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'
    b += text(215, 248, "最後一層權重 = 0", 12, ORANGE)
    b += circle_sum(360, 155)
    b += arrow([(270, 95), (360, 95), (360, 138)], BLUE, "π(s)", 315, 86)
    b += arrow([(270, 205), (360, 205), (360, 172)], ORANGE, "f_θ(s) = 0", 315, 226)
    b += arrow([(377, 155), (450, 155)])
    b += box(450, 115, 400, 80, "π_θ(s) = π(s) + f_θ(s)", "第 0 步：π_θ(s) = π(s)，不會比原本差", INK, SOFT)
    b += text(650, 240, "梯度 ∇_θ π_θ = ∇_θ f_θ：π 不必可微分", 14, INK)
    return svg(880, 270, b)


def actuator_net():
    b = text(20, 28, "致動器網路：剛體用物理模擬，最難建模的那一段換成從實機資料學的網路", 17, INK, "start", "700")
    b += f'<rect x="300" y="50" width="560" height="200" rx="12" fill="{SOFT}" stroke="{GREY}" stroke-dasharray="6 4"/>'
    b += text(740, 236, "模擬器（訓練策略用）", 14, GREY, weight="700")
    b += box(40, 110, 200, 80, "策略", "神經網路，RL 在模擬裡訓練", INK)
    b += box(330, 110, 220, 80, "致動器網路", "目標角 → 實際力矩／角度", ORANGE)
    b += box(620, 110, 210, 80, "剛體動力學", "物理：質量、慣量、接觸", BLUE)
    b += arrow([(240, 150), (330, 150)], INK, "目標位置", 285, 140)
    b += arrow([(550, 150), (620, 150)], ORANGE, "力矩", 585, 140)
    b += arrow([(725, 110), (725, 92), (140, 92), (140, 110)], BLUE, "狀態（位置、速度）", 440, 86)
    b += box(330, 280, 220, 56, "實機紀錄", "幾分鐘的指令與輸出", GREY)
    b += arrow([(440, 280), (440, 192)], GREY, "監督式學習", 400, 236)
    return svg(880, 350, b)


def gp_mpc():
    b = text(20, 28, "學習式 MPC：每一步往前預測一段，預測用「物理模型＋學到的修正」，不確定的地方留更多餘裕", 16, INK, "start", "700")
    x0, y0, dx = 80, 200, 62
    b += f'<line x1="{x0 - 20}" y1="{y0 + 70}" x2="860" y2="{y0 + 70}" stroke="{GREY}"/>'
    b += text(840, y0 + 92, "時間", 13, GREY)
    b += f'<line x1="{x0}" y1="60" x2="{x0}" y2="{y0 + 70}" stroke="{INK}" stroke-dasharray="3 3"/>'
    b += text(x0, y0 + 92, "現在", 13, INK, weight="700")
    b += f'<line x1="{x0 - 20}" y1="80" x2="860" y2="80" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="8 5"/>'
    b += text(855, 72, "限制（例如不能衝出車道）", 13, ORANGE, "end")
    up, lo, mid = [], [], []
    for i in range(11):
        x = x0 + i * dx
        m = y0 - 10 * i + 0.6 * i * i
        w = 4 + 3.2 * i
        mid.append((x, m))
        up.append((x, m - w))
        lo.append((x, m + w))
    tube = " ".join(f"{x},{y}" for x, y in up + lo[::-1])
    b += f'<polygon points="{tube}" fill="{ORANGE}" fill-opacity=".15"/>'
    b += '<polyline points="' + " ".join(f"{x},{y}" for x, y in mid) + f'" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
    for x, y in mid[1:]:
        b += f'<circle cx="{x}" cy="{y}" r="3.5" fill="{BLUE}"/>'
    b += text(x0 + 6 * dx, y0 + 50, "預測：x⁺ = f(x,u)【物理】 + g(x,u)【GP 學的】", 14, BLUE, weight="700")
    b += text(x0 + 9 * dx, 118, "GP 的不確定度：越往後越寬", 13, ORANGE)
    b += text(x0 + 9 * dx, 136, "→ 離限制要留更遠", 13, ORANGE)
    b += box(x0 - 50, y0 - 10, 44, 32, "u₀", "", INK)
    b += text(x0 + 4 * dx, 60, "只執行第一步 u₀，下一個時刻重算一次（滾動）", 14, INK)
    return svg(880, 310, b)


def hybrid_switch():
    b = text(20, 28, "切換式混合：兩個規劃器一起跑，一個簡單的規則決定這一步聽誰的", 17, INK, "start", "700")
    b += box(40, 110, 170, 70, "光達＋路線", "全域路徑的 8 個路點", GREY)
    b += box(300, 60, 210, 62, "DWA（傳統）", "路通的時候：平順", BLUE)
    b += box(300, 160, 210, 62, "SAC（強化學習）", "被擋的時候：會繞", ORANGE)
    b += box(300, 262, 210, 62, "路有沒有被擋？", "記住最近 3 次", INK, SOFT)
    b += f'<polygon points="640,145 690,120 690,170" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    b += text(668, 150, "開關", 12)
    b += box(740, 110, 120, 70, "車／機器人", "", GREY)
    b += arrow([(210, 130), (255, 130), (255, 91), (300, 91)])
    b += arrow([(210, 150), (255, 150), (255, 191), (300, 191)])
    b += arrow([(210, 165), (240, 165), (240, 293), (300, 293)])
    b += arrow([(510, 91), (600, 91), (600, 135), (640, 135)], BLUE)
    b += arrow([(510, 191), (600, 191), (600, 158), (640, 158)], ORANGE)
    b += arrow([(510, 293), (665, 293), (665, 172)], INK, "3 次都被擋 → SAC；否則 DWA", 640, 318)
    b += arrow([(690, 145), (740, 145)])
    b += text(600, 60, "兩個都在算，只送出被選中的那一個", 13, GREY)
    return svg(880, 340, b)


def four_ways():
    b = text(20, 30, "物理模型＋學習：四種接法（學到的部分是橘色）", 18, INK, "start", "700")
    cols = [("① 加在動作上", "殘差強化學習", "Johannink 2019、Silver 2018"),
            ("② 換掉一個子模型", "致動器網路", "Hwangbo 2019"),
            ("③ 修正 MPC 的預測模型", "學習式 MPC", "Hewing 2019、2020"),
            ("④ 看情況切換", "DWA／RL 混合", "Sharma 2024")]
    for i, (t, s, src) in enumerate(cols):
        x = 20 + i * 215
        b += f'<rect x="{x}" y="50" width="200" height="300" rx="10" fill="{SOFT}"/>'
        b += text(x + 100, 78, t, 15, INK, weight="700")
        b += text(x + 100, 98, s, 13, GREY)
        b += text(x + 100, 338, src, 12, GREY)
    # ①
    x = 20
    b += box(x + 20, 120, 160, 44, "物理控制器", "", BLUE)
    b += box(x + 20, 190, 160, 44, "RL 殘差", "", ORANGE)
    b += circle_sum(x + 100, 270)
    b += arrow([(x + 20, 142), (x + 10, 142), (x + 10, 270), (x + 84, 270)], BLUE)
    b += arrow([(x + 100, 234), (x + 100, 255)], ORANGE)
    b += text(x + 100, 310, "u = u_物理 + u_學", 13)
    # ②
    x = 235
    b += f'<rect x="{x + 15}" y="115" width="170" height="160" rx="8" fill="#fff" stroke="{BLUE}" stroke-width="2"/>'
    b += text(x + 100, 138, "物理模擬器", 13, BLUE, weight="700")
    b += box(x + 35, 152, 130, 44, "剛體", "", BLUE)
    b += box(x + 35, 214, 130, 44, "致動器", "", ORANGE)
    b += text(x + 100, 310, "難建模的零件換成網路", 13)
    # ③
    x = 450
    b += box(x + 20, 120, 160, 44, "物理模型 f", "", BLUE)
    b += box(x + 20, 190, 160, 44, "學到的 g（GP）", "", ORANGE)
    b += box(x + 20, 258, 160, 36, "MPC 用 f + g 預測", "", INK)
    b += arrow([(x + 20, 142), (x + 10, 142), (x + 10, 276), (x + 19, 276)], BLUE)
    b += arrow([(x + 100, 234), (x + 100, 256)], ORANGE)
    b += text(x + 100, 316, "控制器不變，模型變準", 13)
    # ④
    x = 665
    b += box(x + 20, 120, 160, 44, "傳統規劃器", "", BLUE)
    b += box(x + 20, 190, 160, 44, "RL 規劃器", "", ORANGE)
    b += f'<polygon points="{x + 85},262 {x + 115},248 {x + 115},276" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    b += arrow([(x + 20, 142), (x + 10, 142), (x + 10, 262), (x + 83, 262)], BLUE)
    b += arrow([(x + 140, 234), (x + 140, 262), (x + 117, 262)], ORANGE)
    b += text(x + 100, 310, "規則決定這一步聽誰的", 13)
    return svg(880, 365, b)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("residual-rl", residual_rl), ("residual-policy", residual_policy), ("actuator-net", actuator_net),
                     ("gp-mpc", gp_mpc), ("hybrid-switch", hybrid_switch), ("hybrid-four-ways", four_ways)):
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print("圖已存到", OUT)


if __name__ == "__main__":
    main()
