---
title: Magic Formula 輪胎模型
type: model
sources: [s05-mathworks-magic-formula, s06-tno-mftyre-2013]
updated: 2026-11-26
---

# Magic Formula 輪胎模型

## 一句話

用一條有四個係數的經驗公式，描述輪胎力從線性區一路到飽和的曲線。

## 比喻

像擰毛巾：一開始越用力擰出越多水（線性區），擰到某個程度就再也擰不出更多（飽和），甚至手會打滑。

## 四問題

### 回答什麼問題

輪胎在不同滑移率或側偏角下，能產生多大的力？（[[s05-mathworks-magic-formula]]、[[s06-tno-mftyre-2013]]）

### 前提與適用範圍

經驗公式，係數從實測輪胎數據擬合；MATLAB 的縱向區塊忽略輪胎柔度與慣量（[[s05-mathworks-magic-formula]]）。

### 參數與取得

B（剛度）、C（形狀）、D（峰值）、E（曲率）（[[s05-mathworks-magic-formula]]）。MATLAB 文件附有乾、濕柏油與雪地、冰面的典型值。

### 怎麼驗證

用輪胎試驗數據擬合後比較曲線；兩份來源都沒有給驗證細節，待補。

## 細節

- 公式，$x$ 是滑移率或側偏角（[[s06-tno-mftyre-2013]]）：

    $$F = D\sin\!\Big(C\arctan\big\{Bx - E\,[\,Bx - \arctan(Bx)\,]\big\}\Big)$$

    MATLAB 縱向版本再乘上垂直載重 $F_z$（[[s05-mathworks-magic-formula]]）。

- 原點附近的斜率由 $BCD$ 決定（[[s05-mathworks-magic-formula]]、[[s06-tno-mftyre-2013]]），這就是線性區的側偏剛度或縱向滑移剛度。
- 乾柏油 $D = 1$、冰面 $D = 0.1$（[[s05-mathworks-magic-formula]]）。

## 相關頁

[[slip-angle-cornering-stiffness]]、[[tire-saturation]]
