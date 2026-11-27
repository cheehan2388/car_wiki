---
title: 單車模型（動力學）
type: model
sources: [s01-cpm-lecture, s02-kong-2015, s03-guiggiani-misconceptions, s13-mathworks-bicycle, s14-nonholonomic-2021]
updated: 2026-11-26
---

# 單車模型（動力學）

## 一句話

把四輪車簡化成前後兩輪，用輪胎側向力算側向與橫擺運動；幾乎所有方向的共同主幹。

## 比喻

像在冰上推一張有兩個滑輪的板子：輪子指的方向和板子真正走的方向會差一點點，這個「差」產生輪胎側向力，力再決定板子怎麼轉。

## 四問題

### 回答什麼問題

轉動方向盤後，車子的側向速度與橫擺角速度會怎麼變？（[[s01-cpm-lecture]]、[[s13-mathworks-bicycle]]）

### 前提與適用範圍

- 取消運動學模型「速度方向等於輪子方向」的假設，用牛頓第二定律與力矩平衡推導（[[s01-cpm-lecture]]）。
- 常見版本用線性輪胎模型，只在輪胎沒飽和時成立（[[s02-kong-2015]]）。
- 它代表的是四輪車，不是腳踏車；需要時可以納入載荷轉移與車身側傾（[[s03-guiggiani-misconceptions]]）。MATLAB 的單軌區塊則不含側向載荷轉移（[[s13-mathworks-bicycle]]）。

### 參數與取得

質量 m、橫擺轉動慣量 Iz、lf、lr、前後輪側偏剛度（[[s02-kong-2015]]）。側偏剛度通常最難取得，見 [[slip-angle-cornering-stiffness]]。

### 怎麼驗證

多步預測誤差比較（[[s02-kong-2015]]），或跟操控試驗的實測響應比較（見 [[handling-tests]]）。

## 細節

- 比運動學模型準，但更複雜、較難追查錯誤、參數化更費工（[[s01-cpm-lecture]]）。
- 輪胎模型在車速趨近零時會發散，因為側偏角的分母有車速（[[s02-kong-2015]]）。
- 也可以完全不用輪胎模型，改用無滑動約束推導（[[s14-nonholonomic-2021]]），這是另一種取捨。

## 相關頁

[[bicycle-model-lesson]]（從假設一步一步推導，有圖）、[[kinematic-bicycle-model]]、[[slip-angle-cornering-stiffness]]、[[understeer-gradient]]、[[sideslip-angle]]
