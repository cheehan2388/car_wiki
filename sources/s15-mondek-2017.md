---
title: Mondek、Hromčík 2017〈Linear analysis of lateral vehicle dynamics〉
type: source
sources: []
url: https://skoge.folk.ntnu.no/prost/proceedings/process-control-slovakia-2017/data/papers/043.pdf
read: 全文摘要
updated: 2026-11-27
---

# Mondek、Hromčík 2017：側向車輛動力學的線性分析

## 一句話

從非線性單車模型出發，線性化成兩個狀態的系統，再分析它的穩定性與參數影響。

## 讀了什麼

全文摘要：工具讀了全文 PDF（捷克理工大學，2017 年斯洛伐克製程控制研討會論文）。工具指出論文印出的 A、B 矩陣有排版錯誤，它依論文的方程式重新整理；我再用 sympy 從論文的線性化方程式重推一次，結果一致（見 [[bicycle-model-lesson]]）。

## 四問題

### 回答什麼問題

最簡單的單車模型，它的動態特性（極點、穩定性）怎麼隨車輛參數與車速改變？

### 前提與適用範圍

論文列出的假設：只有平面運動；質心投影在路面上，所以沒有縱向與側向載荷轉移；忽略空氣下壓力與阻力；只有前輪轉向且轉角小；輪胎垂直載重固定；轉彎時縱向車速固定（$\dot v = 0$）；線性輪胎（小側偏角時 $F_y = C_\alpha \alpha$）。

### 參數與取得

質量 $m$、橫擺轉動慣量 $I_z$、$l_f$、$l_r$、前後軸側偏剛度 $C_{\alpha,F}$、$C_{\alpha,R}$（整根軸的值）。範例值見原文重點。

### 怎麼驗證

論文以線性分析與數值範例為主；讀到的部分未見實車驗證。

## 原文重點

- 座標：$x$ 從質心指向車頭、$y$ 指向駕駛右側、$z$ 指向地面。
- 側滑角定義 $\beta = \arctan(v_y / v_x)$。
- 側偏角小角度近似：$\alpha_F \approx \delta - \beta - \dfrac{l_f r}{v}$，$\alpha_R \approx -\beta + \dfrac{l_r r}{v}$。
- 線性化後的兩條方程：

    $$m v(\dot\beta + r) = C_{\alpha,F}\,\alpha_F + C_{\alpha,R}\,\alpha_R$$

    $$I_z \dot r = l_f\, C_{\alpha,F}\,\alpha_F - l_r\, C_{\alpha,R}\,\alpha_R$$

- 狀態取 $[\beta,\ r]^T$、輸入取 $\delta$，寫成狀態空間形式。
- 表 I 範例參數：$m = 1500$ kg、$v = 15.5$ m/s、$I_z = 2000$ kg·m²、$L = 3$ m、$l_f = 1.3$ m、$l_r = 1.7$ m、$C_{\alpha,F} = 100000$ N/rad、$C_{\alpha,R} = 120000$ N/rad。

## 推論

- 這篇的推導順序（假設 → 牛頓方程 → 側偏角 → 線性輪胎 → 狀態空間）剛好就是學習頁要的骨架。
- 側偏剛度用的是「整根軸」的值；有些來源用「單一輪胎」的值再乘 2（[[s16-linkoping-lecture4]]、[[s17-boyali-tutorial]]），代入時要注意。

## 相關頁

[[bicycle-model]]、[[bicycle-model-lesson]]、[[s16-linkoping-lecture4]]
