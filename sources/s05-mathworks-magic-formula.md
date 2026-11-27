---
title: MathWorks Simscape〈Tire-Road Interaction (Magic Formula)〉文件
type: source
sources: []
url: https://www.mathworks.com/help/sdl/ref/tireroadinteractionmagicformula.html
read: 全文摘要
updated: 2026-11-26
---

# MathWorks：Magic Formula 輪胎—路面模型

## 一句話

用 B、C、D、E 四個係數擬合輪胎縱向力隨滑移率的變化，並給出不同路面的典型值。

## 讀了什麼

全文摘要：工具讀了 MathWorks Simscape Driveline 的區塊說明頁。

## 四問題

### 回答什麼問題

輪胎在不同滑移下能產生多大的縱向力？

### 前提與適用範圍

這個區塊只處理縱向運動，忽略輪胎柔度與慣量，也不處理外傾、轉彎與側向運動。

### 參數與取得

B（剛度）、C（形狀）、D（峰值）、E（曲率）；由實測輪胎數據擬合，文件附有典型路面的係數。

### 怎麼驗證

文件未說明驗證方式；係數來自經驗輪胎數據。

## 原文重點

- 公式（$\kappa$ 為滑移率）：

    $$F_x = F_z\, D\sin\!\Big(C\arctan\big\{B\kappa - E\,[\,B\kappa - \arctan(B\kappa)\,]\big\}\Big)$$

- 典型係數（B, C, D, E）：乾柏油 (10, 1.9, 1, 0.97)、濕柏油 (12, 2.3, 0.82, 1)、雪地 (5, 2, 0.3, 1)、冰面 (4, 2, 0.1, 1)。
- 滑移率 $\kappa = 0$ 處的斜率為 $B C D F_z$。
- 車輪鎖死滑動時 $\kappa = -1$，純滾動時 $\kappa = 0$。

## 推論

- D 大致就是路面摩擦係數的角色：冰面只有乾柏油的十分之一。
- 這個區塊只有縱向；做側向（轉彎）要用同一形式的公式，輸入改成側偏角，參數另外擬合。

## 相關頁

[[magic-formula]]、[[tire-saturation]]、[[slip-angle-cornering-stiffness]]
