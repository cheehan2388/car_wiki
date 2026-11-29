---
title: 學習頁：單車模型從哪來、怎麼推（二）
type: lesson
sources: [s15-mondek-2017, s16-linkoping-lecture4, s02-kong-2015]
updated: 2026-11-29
prev: bicycle-model-lesson
---

# 學習頁：單車模型從哪來、怎麼推（二）

上一頁 [[bicycle-model-lesson]] 推出了狀態空間 $\dot x = Ax + B\delta$。這一頁用它回答問題。

## 推出來能做什麼

**1. 穩態橫擺增益：同樣轉角，車子轉多快。** 令 $\dot\beta = \dot r = 0$，解出：

$$\frac{r}{\delta} = \frac{C_F C_R L\, v}{C_F C_R L^2 + m v^2 (C_R l_r - C_F l_f)}, \qquad L = l_f + l_r$$

用 [[s15-mondek-2017]] 的範例參數（$v = 15.5$ m/s），算出 $r/\delta = 4.14$ 1/s：前輪轉 1 度，車每秒大約轉 4.1 度。

![穩態橫擺增益隨車速變化](img/bicycle-gain.png)

圖中的藍線是範例車：車速變快，增益先升後平，代表車子「越快越不聽話」，這就是不足轉向。橘線是我把後軸側偏剛度改小的示意車，增益越升越快，最後爆掉，這就是過度轉向。

**2. 不足轉向梯度：推頭還是甩尾。** 把 $r = v/R$（繞半徑 $R$ 的圓）代入穩態式，整理成：

$$\delta = \frac{L}{R} + \underbrace{\frac{m\,(C_R l_r - C_F l_f)}{C_F C_R L}}_{K}\,\frac{v^2}{R}$$

第一項 $L/R$ 是低速時的幾何轉角；第二項是車速帶來的「要多打的方向」。$K$ 乘上 $g$，就是講義的不足轉向梯度 $K_{us} = W_f/C_{\alpha f} - W_r/C_{\alpha r}$（[[s16-linkoping-lecture4]]），兩者我用 sympy 驗證過相等。

- $C_R l_r > C_F l_f$：$K > 0$，不足轉向（推頭）。
- $C_R l_r < C_F l_f$：$K < 0$，過度轉向（甩尾）。

範例車的 $K_{us} = 0.0302$ rad，約 1.73 deg/g，是不足轉向。

**3. 穩定性：用控制的眼光看。** 特徵多項式 $s^2 + a_1 s + a_0$ 中，$a_1$ 永遠大於 0，所以穩定與否看 $a_0$。過度轉向車在超過臨界車速時 $a_0 < 0$，系統不穩定：

$$v_{crit} = \sqrt{\frac{C_F C_R L^2}{m\,(C_F l_f - C_R l_r)}}$$

這跟講義的 $\sqrt{gL/(-K_{us})}$ 是同一個式子（[[s16-linkoping-lecture4]]）。範例車在 15.5 m/s 時，極點約為 $-13.05 \pm 4.07j$，阻尼比 0.95，幾乎不會超越。

![轉向階躍響應](img/bicycle-step.png)

從模擬圖看到一件有趣的事（推論）：低速時 $\beta$ 是正的，車頭比速度方向更「外側」；車速變高後 $\beta$ 變成負的，車頭指得比實際走的方向更「內側」。

**4. 低速時會退化成運動學模型。** 車速很低時第二項消失，剩下 $\delta \approx L/R$，就是運動學模型的轉角（[[s16-linkoping-lecture4]]）。但不能直接代 $v = 0$：側偏角的分母有 $v$，車速趨近零時會發散（[[s02-kong-2015]]）。

## 自己動手

執行 `python3 impl/bicycle.py`，會印出 $A$、$B$、極點，並重新產生上面兩張圖。建議照這個順序改參數：

1. 把 `CR` 改小，直到 $C_R l_r < C_F l_f$，看增益曲線怎麼變，並記下臨界車速。
2. 把 `lf` 加大、`lr` 減小（質心往後移），看車子往哪一邊走。
3. 把步驟 1 的 $v_{crit}$ 公式自己算一次，跟程式印出的值比對。

## 檢查自己懂了沒

1. 為什麼側向加速度是 $v(\dot\beta + r)$，而不是只有 $v\dot\beta$？
2. 前輪側偏角裡的 $l_f r / v$ 是怎麼來的？車速越快，這一項越大還是越小？
3. 後輪側偏剛度變小，車子會往不足轉向還是過度轉向走？用 $K$ 的式子說明。
4. 為什麼這個模型在 $v \to 0$ 時不能用？

答不出來的題目，告訴我卡在哪一步，我會補在這頁，並記進 [[me]]。

## 相關頁

[[bicycle-model]]、[[kinematic-bicycle-model]]、[[understeer-gradient]]、[[slip-angle-cornering-stiffness]]、[[sideslip-angle]]、[[tire-saturation]]
