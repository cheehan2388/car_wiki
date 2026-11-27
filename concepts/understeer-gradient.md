---
title: 不足轉向梯度
type: concept
sources: [s04-wiki-understeer, s09-iso-4138, s16-linkoping-lecture4, s15-mondek-2017]
updated: 2026-11-27
---

# 不足轉向梯度

## 一句話

轉彎越快（側向加速度越大），需要多打多少方向盤；用來描述車子推頭或甩尾的傾向。

## 比喻

像推一台越推越重的購物車：彎道越急，你越要多轉一點把手，車才跟得上；多轉的量隨急度增加多快，就是這個梯度。

## 四問題

### 回答什麼問題

車子的穩態操控是不足轉向、中性還是過度轉向？（[[s04-wiki-understeer]]）

### 前提與適用範圍

穩態、平路；報告時要同時寫試驗方法、車速、側向加速度（[[s04-wiki-understeer]]）。

### 參數與取得

受輪胎側偏剛度、側向載荷轉移、重量分配、轉向系統柔度等影響（[[s04-wiki-understeer]]）。只考慮重量分配與側偏剛度時，單輪載重 $W_f$、$W_r$ 與單輪側偏剛度 $C_{\alpha f}$、$C_{\alpha r}$ 就能算出（[[s16-linkoping-lecture4]]），式子見細節。

### 怎麼驗證

穩態迴轉試驗：定半徑、定速、定轉向角三種（[[s04-wiki-understeer]]）；正式規範見 ISO 4138（[[s09-iso-4138]]，只讀到簡介）。

## 細節

- 定義（SAE J670）：不足轉向角對側向加速度的變化率，單位 deg/g；正值為不足轉向，負值為過度轉向（[[s04-wiki-understeer]]）。
- 計算式（[[s16-linkoping-lecture4]]）：

    $$K_{us} = \frac{W_f}{C_{\alpha f}} - \frac{W_r}{C_{\alpha r}}, \qquad \delta_f = \frac{L}{R} + K_{us}\frac{a_y}{g}$$

- 用 [[s15-mondek-2017]] 的整軸側偏剛度推，得到同一個式子；推導與驗算見 [[bicycle-model-lesson]]。
- 特徵車速：不足轉向車需要兩倍 Ackermann 轉向角的車速；臨界車速：過度轉向車側向加速度增益變無限大的車速（[[s04-wiki-understeer]]）。

## 相關頁

[[bicycle-model-lesson]]、[[handling-tests]]、[[load-transfer]]、[[dir-handling]]
