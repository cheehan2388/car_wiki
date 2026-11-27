"""產生單車模型受力圖 lessons/img/bicycle-model.svg。用法：python3 tools/fig_bicycle.py

角度刻意畫得比實際大，方便看清楚；座標慣例同 Mondek 2017：x 向前、y 向右（俯視圖往下）。
"""
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "lessons/img/bicycle-model.svg"
INK, ORANGE, BLUE, GREY, FORCE = "#1b1d21", "#e8590c", "#1f6feb", "#8a8f98", "#0b7a52"


def pt(cx, cy, ang, r):
    a = math.radians(ang)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def arrow(x1, y1, x2, y2, color, w=2.5, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    mk = {INK: "aI", ORANGE: "aO", BLUE: "aB", FORCE: "aF"}[color]
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d} marker-end="url(#{mk})"/>'


def line(x1, y1, x2, y2, color, w=1.5, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}/>'


def arc(cx, cy, r, a0, a1, color, w=1.5, head=False):
    x0, y0 = pt(cx, cy, a0, r)
    x1, y1 = pt(cx, cy, a1, r)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    mk = ' marker-end="url(#aI)"' if head else ""
    return f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 {large} {sweep} {x1:.1f},{y1:.1f}" fill="none" stroke="{color}" stroke-width="{w}"{mk}/>'


def text(x, y, s, color=INK, size=15, anchor="middle", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="middle">{s}</text>'


def wheel(cx, cy, ang, length, width):
    return (f'<rect x="{cx - length / 2:.1f}" y="{cy - width / 2:.1f}" width="{length}" height="{width}" rx="5" '
            f'fill="{INK}" transform="rotate({ang} {cx} {cy})"/>')


def italic(sym, sub=""):
    s = f'<tspan font-style="italic">{sym}</tspan>'
    if sub:
        s += f'<tspan font-size="11" dy="4">{sub}</tspan><tspan dy="-4"> </tspan>'
    return s


parts = []
# ---- 主圖：整台車 ----
CGx, CGy, RX, FX = 300, 215, 130, 430
DELTA, BETA = 24, 18
parts.append(text(40, 34, "整台車（俯視）", INK, 17, "start", 700))
parts.append(text(40, 58, "x 向前、y 向右；角度畫得比實際大", GREY, 13, "start"))
parts.append(f'<rect x="100" y="185" width="370" height="60" rx="26" fill="#eef0f3" stroke="#c9ccd2"/>')
parts.append(line(60, CGy, 545, CGy, GREY, 1.2, "6 5"))
parts.append(text(552, CGy, italic("x"), GREY, 14, "start"))
parts.append(line(RX, CGy, FX, CGy, INK, 3))
parts.append(wheel(RX, CGy, 0, 70, 18))
parts.append(wheel(FX, CGy, DELTA, 70, 18))
parts.append(text(RX, 168, "後輪（兩輪併一輪）", INK, 13))
parts.append(text(FX, 168, "前輪（會轉向）", INK, 13))
# 質心
parts.append(f'<circle cx="{CGx}" cy="{CGy}" r="9" fill="#fff" stroke="{INK}" stroke-width="2"/>'
             f'<path d="M{CGx},{CGy - 9} A9,9 0 0 1 {CGx + 9},{CGy} L{CGx},{CGy} Z" fill="{INK}"/>'
             f'<path d="M{CGx},{CGy + 9} A9,9 0 0 1 {CGx - 9},{CGy} L{CGx},{CGy} Z" fill="{INK}"/>')
# 質心速度與 β
vx, vy = pt(CGx, CGy, BETA, 82)
parts.append(arrow(CGx, CGy, vx, vy, BLUE, 2.8))
parts.append(text(vx - 8, vy + 18, italic("v"), BLUE, 16, "end"))
parts.append(arc(CGx, CGy, 56, 0, BETA, BLUE))
bx, by = pt(CGx, CGy, BETA / 2, 70)
parts.append(text(bx, by, italic("β"), BLUE, 16))
# 橫擺角速度 r（順時針為正）
parts.append(arc(CGx, CGy, 40, 215, 325, INK, 2, head=True))
parts.append(text(CGx, CGy - 55, italic("r"), INK, 16))
# 側向力
parts.append(arrow(RX, CGy + 10, RX, CGy + 72, FORCE, 3))
parts.append(text(RX + 8, CGy + 82, italic("F", "yR"), FORCE, 16, "start"))
fx2, fy2 = pt(FX, CGy, DELTA + 90, 70)
parts.append(arrow(FX, CGy, fx2, fy2, FORCE, 3))
parts.append(text(fx2 + 4, fy2 + 14, italic("F", "yF"), FORCE, 16, "start"))
# 尺寸
DY = 340
for x in (RX, CGx, FX):
    parts.append(line(x, CGy + 30 if x != FX else CGy + 40, x, DY + 8, GREY, 1, "3 3"))
parts.append(line(RX, DY, CGx, DY, INK, 1.2))
parts.append(line(CGx, DY, FX, DY, INK, 1.2))
parts.append(text((RX + CGx) / 2, DY - 13, italic("l", "r"), INK, 16))
parts.append(text((CGx + FX) / 2, DY - 13, italic("l", "f"), INK, 16))
parts.append(text(CGx, DY + 24, "質心 CG", INK, 13))

# ---- 右側放大：前輪 ----
OX = 590
parts.append(f'<rect x="{OX}" y="18" width="300" height="384" rx="10" fill="#f7f8fa" stroke="#d5d8dd"/>')
parts.append(text(OX + 20, 46, "前輪放大：側偏角怎麼來", INK, 16, "start", 700))
parts.append(text(OX + 20, 76, italic("α", "F") + " = " + italic("δ") + " − 前軸速度方向", INK, 15, "start"))
CX, CY, D2, V2 = 690, 205, 28, 14
parts.append(line(CX - 60, CY, CX + 185, CY, GREY, 1.2, "6 5"))
wx, wy = pt(CX, CY, D2, 170)
parts.append(line(CX, CY, wx, wy, ORANGE, 2, "7 5"))
parts.append(wheel(CX, CY, D2, 120, 28))
ux, uy = pt(CX, CY, V2, 165)
parts.append(arrow(CX, CY, ux, uy, BLUE, 2.8))
parts.append(arc(CX, CY, 95, 0, D2, ORANGE))
dx, dy = pt(CX, CY, 6, 108)
parts.append(text(dx, dy + 4, italic("δ"), ORANGE, 16))
parts.append(arc(CX, CY, 150, V2, D2, INK, 2))
ax, ay = pt(CX, CY, (V2 + D2) / 2, 165)
parts.append(text(ax + 2, ay, italic("α", "F"), INK, 16))
gx, gy = pt(CX, CY, D2 + 90, 92)
parts.append(arrow(CX, CY, gx, gy, FORCE, 3))
parts.append(text(gx - 6, gy + 16, italic("F", "yF") + " = " + italic("C", "F") + italic("α", "F"), FORCE, 15, "start"))
# 圖例
LY = 352
parts.append(line(OX + 20, LY, OX + 50, LY, BLUE, 2.8))
parts.append(text(OX + 58, LY, "速度方向", INK, 13, "start"))
parts.append(line(OX + 140, LY, OX + 170, LY, ORANGE, 2, "7 5"))
parts.append(text(OX + 178, LY, "輪子指的方向", INK, 13, "start"))
parts.append(line(OX + 20, LY + 26, OX + 50, LY + 26, FORCE, 3))
parts.append(text(OX + 58, LY + 26, "輪胎側向力（垂直於輪子）", INK, 13, "start"))

defs = "".join(
    f'<marker id="{i}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    for i, c in (("aI", INK), ("aO", ORANGE), ("aB", BLUE), ("aF", FORCE)))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" width="900" height="420" '
       f'font-family="Noto Sans TC, Noto Sans CJK TC, PingFang TC, Microsoft JhengHei, sans-serif" role="img" '
       f'aria-label="單車模型俯視受力圖：質心、前後軸距離、速度與側滑角、橫擺角速度、前後輪側向力，以及前輪側偏角的放大圖">'
       f'<defs>{defs}</defs><rect width="900" height="420" rx="12" fill="#ffffff"/>{"".join(parts)}</svg>')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(svg, encoding="utf-8")
print("已產生", OUT)
