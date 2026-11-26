---
title: 輪胎飽和與摩擦圓
type: concept
sources: [s01-cpm-lecture, s05-mathworks-magic-formula, s07-grip-2009]
updated: 2026-11-26
---

# 輪胎飽和與摩擦圓

## 一句話

輪胎能出的力有上限，縱向和側向共用這個上限；到頂之後線性模型就失效。

## 比喻

像一個人雙手提東西：力氣總量固定，左手（煞車）提得多，右手（轉彎）就提得少。

## 四問題

### 回答什麼問題

為什麼車子在極限時會突然推頭或甩尾？（[[s07-grip-2009]]）

### 前提與適用範圍

- 摩擦圓是好的近似，因為縱向與側向的峰值力幾乎相同（[[s01-cpm-lecture]]）。
- 低摩擦路面（冰）會更早飽和（[[s07-grip-2009]]）。

### 參數與取得

路面摩擦係數通常未知，要估測；而且低摩擦和路面坡度很難分辨（[[s07-grip-2009]]）。Magic Formula 的峰值係數 D 在乾柏油為 1、冰面為 0.1（[[s05-mathworks-magic-formula]]）。

### 怎麼驗證

在低摩擦路面（冰雪湖面）做大側滑角試驗（[[s07-grip-2009]]）。

## 細節

- 線性輪胎力模型超過線性區就飽和，可能造成不足或過度轉向（[[s07-grip-2009]]）。

## 相關頁

[[slip-angle-cornering-stiffness]]、[[magic-formula]]、[[dir-stability-control]]
