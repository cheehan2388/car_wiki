---
title: 輪胎側偏角與側偏剛度
type: concept
sources: [s02-kong-2015, s05-mathworks-magic-formula, s07-grip-2009, s13-mathworks-bicycle]
updated: 2026-11-26
---

# 輪胎側偏角與側偏剛度

## 一句話

輪胎指的方向和實際走的方向差一個角度，小角度時側向力和這個角度成正比。

## 比喻

像斜著推一塊橡皮擦：推的方向和它滑的方向不一樣，橡皮擦會「扭」一下產生阻力；角度越大，阻力越大，直到它整個滑走。

## 四問題

### 回答什麼問題

轉彎時輪胎的側向力從哪裡來、有多大？（[[s02-kong-2015]]、[[s13-mathworks-bicycle]]）

### 前提與適用範圍

線性關係（側向力 = −側偏剛度 × 側偏角，$F_y = -C_\alpha\,\alpha$）只在線性區成立，超過就飽和（[[s07-grip-2009]]）。

### 參數與取得

側偏剛度是單車模型的關鍵參數（[[s02-kong-2015]]）。可以從輪胎曲線原點附近的斜率取得（[[s05-mathworks-magic-formula]] 的縱向版本對應為 $BCDF_z$）。

### 怎麼驗證

兩份來源都沒說明怎麼量側偏剛度，待補（已記進 [[todo]]）。

## 細節

- 側偏角的計算式分母有車速，車速趨近零時會發散（[[s02-kong-2015]]）。
- MATLAB 的單車區塊用的就是線性側偏剛度（[[s13-mathworks-bicycle]]）。

## 相關頁

[[tire-saturation]]、[[magic-formula]]、[[bicycle-model]]
