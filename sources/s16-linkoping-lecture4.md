---
title: Åslund〈Vehicle Dynamics and Control〉第 4 講（林雪平大學 TSFS02）
type: source
sources: []
url: https://fs.isy.liu.se/courses/TSFS02/Lectures/Lecture4.pdf
read: 全文摘要
updated: 2026-11-27
---

# 林雪平大學 TSFS02 第 4 講：轉彎與不足轉向

## 一句話

用穩態轉彎推出不足轉向梯度與臨界車速，並說明低速時退化成運動學模型。

## 讀了什麼

全文摘要：工具讀了投影片 PDF（作者 Jan Åslund）。工具註明部分投影片文字抽取時亂碼，有些式子是依前後推導重建的；我用 sympy 驗證過，跟 [[s15-mondek-2017]] 推出的結果一致（見 [[bicycle-model-lesson]]）。

## 四問題

### 回答什麼問題

車子穩定繞圓時，要打多少方向？為什麼有的車推頭、有的車甩尾？

### 前提與適用範圍

縱向車速固定；線性輪胎 $F_y = C_\alpha \alpha$；穩態轉彎（定速、定半徑，所以 $\dot\Omega_z = 0$）；幾何上用小角度近似；軸荷依質心位置靜態分配；低速時輪胎側偏可忽略。

### 參數與取得

單一輪胎的側偏剛度 $C_{\alpha f}$、$C_{\alpha r}$（單車模型裡整根軸是 $2C_\alpha$）、單輪載重 $W_f$、$W_r$、軸距 $L$、質心到前後軸 $l_1$、$l_2$。

### 怎麼驗證

講義以推導為主，未見實驗資料。

## 原文重點

- 穩態側向力平衡 $F_{yf} + F_{yr} = m a_y$，力矩平衡 $F_{yf} l_1 - F_{yr} l_2 = 0$。
- 穩態轉向角：

    $$\delta_f = \frac{L}{R} + K_{us}\frac{a_y}{g}, \qquad K_{us} = \frac{W_f}{C_{\alpha f}} - \frac{W_r}{C_{\alpha r}}$$

- $K_{us} > 0$ 不足轉向、$K_{us} = 0$ 中性、$K_{us} < 0$ 過度轉向。
- 過度轉向車的臨界車速 $V_{crit} = \sqrt{gL / (-K_{us})}$，與半徑無關。
- 低速時 $\delta_f \approx L/R$，退化成運動學模型。

## 推論

- 這補上了 [[understeer-gradient]] 缺的計算式：前軸「每單位側偏剛度分到的重量」比後軸大，就是不足轉向。
- 講義的 $l_1$、$l_2$ 就是本 wiki 的 $l_f$、$l_r$。

## 相關頁

[[understeer-gradient]]、[[bicycle-model-lesson]]、[[s15-mondek-2017]]
