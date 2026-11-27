"""用 sympy 驗算單車模型的推導。用法：python3 impl/derive_bicycle.py

從兩條物理方程出發（側向牛頓定律、橫擺力矩平衡），一步一步代入，
確認學習頁裡的每個結果都是算出來的，不是抄來的。
符號與 Mondek & Hromčík 2017 相同：C_F、C_R 是「整根軸」的側偏剛度。
"""
import sympy as sp

m, Iz, lf, lr, CF, CR, v, g = sp.symbols("m I_z l_f l_r C_F C_R v g", positive=True)
beta, r, delta, dbeta, dr, R = sp.symbols("beta r delta beta_dot r_dot R")
L = lf + lr

# 步驟 4：前後軸的輪胎側偏角（小角度）
alpha_F = delta - beta - lf * r / v
alpha_R = -beta + lr * r / v

# 步驟 5：線性輪胎
FyF = CF * alpha_F
FyR = CR * alpha_R

# 步驟 1–3：側向牛頓定律 m*v*(β̇ + r) = ΣFy，橫擺 Iz*ṙ = lf*FyF − lr*FyR
eq_lat = sp.Eq(m * v * (dbeta + r), FyF + FyR)
eq_yaw = sp.Eq(Iz * dr, lf * FyF - lr * FyR)
sol = sp.solve([eq_lat, eq_yaw], [dbeta, dr], dict=True)[0]

# 步驟 6：整理成狀態空間 ẋ = A x + B δ
X = sp.Matrix([beta, r])
f = sp.Matrix([sp.expand(sol[dbeta]), sp.expand(sol[dr])])
A = sp.simplify(f.jacobian(X))
B = sp.simplify(f.jacobian([delta]))
print("A =")
sp.pprint(A)
print("B =")
sp.pprint(B)

# 和 Mondek 2017（經摘要工具整理）的 A、B 比對
A_ref = sp.Matrix([[-(CF + CR) / (m * v), -1 - (CF * lf - CR * lr) / (m * v**2)],
                   [-(CF * lf - CR * lr) / Iz, -(CF * lf**2 + CR * lr**2) / (Iz * v)]])
B_ref = sp.Matrix([CF / (m * v), CF * lf / Iz])
print("A 與來源一致：", sp.simplify(A - A_ref) == sp.zeros(2, 2))
print("B 與來源一致：", sp.simplify(B - B_ref) == sp.zeros(2, 1))

# 特徵多項式 s^2 + a1 s + a0
s = sp.symbols("s")
poly = sp.Poly(sp.expand((s * sp.eye(2) - A).det() ), s)
a1 = sp.simplify(poly.coeff_monomial(s))
a0 = sp.simplify(poly.coeff_monomial(1))
print("a1 =", a1)
print("a0 =", sp.factor(a0))

# 穩態：β̇ = ṙ = 0
ss = sp.solve([e.subs({dbeta: 0, dr: 0}) for e in (eq_lat, eq_yaw)], [beta, r], dict=True)[0]
gain = sp.simplify(ss[r] / delta)
print("穩態橫擺增益 r/δ =", gain)

# 穩態轉向角：r = v/R 代入，解出 δ = L/R + K * v^2/R
dss = sp.solve(sp.Eq(gain * delta, v / R), delta)[0]
K = sp.simplify(sp.expand((dss - L / R) * R / v**2))
print("δ = L/R + K·v²/R，K =", K)

# 與 Linköping 講義的不足轉向梯度比對：K_us = W_f/C_αf − W_r/C_αr（單輪側偏剛度、單輪載重）
# 換算：單輪 C_α = 整軸 C/2；單輪載重 W_f = (m g /2)(l_r/L)、W_r = (m g /2)(l_f/L)
Kus = (m * g / 2 * lr / L) / (CF / 2) - (m * g / 2 * lf / L) / (CR / 2)
print("K·g 與講義 K_us 一致：", sp.simplify(K * g - Kus) == 0)

# 臨界車速（過度轉向時 a0 = 0 的車速）
vc = sp.solve(sp.Eq(a0, 0), v)
print("臨界車速 v_crit =", vc)
print("與講義 sqrt(gL/(-K_us)) 一致：",
      [sp.simplify(x**2 - g * L / (-Kus)) == 0 for x in vc])

# 範例數值（Mondek 2017 表 I）
P = {m: 1500, Iz: 2000, lf: 1.3, lr: 1.7, CF: 100000, CR: 120000, v: 15.5, g: 9.81}
An = A.subs(P).evalf()
eig = [complex(e) for e in An.eigenvals()]
wn = abs(eig[0])
print("範例：極點 =", [f"{e.real:.2f}{e.imag:+.2f}j" for e in eig])
print(f"範例：自然頻率 ω_n = {wn:.2f} rad/s，阻尼比 ζ = {-eig[0].real / wn:.2f}")
print(f"範例：穩態橫擺增益 r/δ = {float(gain.subs(P)):.2f} 1/s")
print(f"範例：不足轉向梯度 K_us = {float(Kus.subs(P)):.4f} rad = {float(Kus.subs(P)) * 57.29578:.2f} deg/g")
print(f"範例：特徵車速 sqrt(gL/K_us) = {float(sp.sqrt(g * L / Kus).subs(P)):.1f} m/s")
