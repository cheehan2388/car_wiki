---
title: Boyali、Mita、John〈A Tutorial On Autonomous Vehicle Steering Controller Design, Simulation and Implementation〉
type: source
sources: []
url: https://arxiv.org/pdf/1803.03758
read: 全文摘要
updated: 2026-11-27
---

# Boyali 等人：自駕轉向控制器設計教學

## 一句話

自駕轉向控制的教學文，用單車模型推出橫向位置與航向的四狀態模型。

## 讀了什麼

全文摘要：工具讀了 arXiv 全文（豐田工業大學；文件本身未標年份，arXiv 編號表示 2018 年 3 月上傳）。工具指出式 (13) 標號與式 (17) 矩陣有筆誤，已依前後式修正。

## 四問題

### 回答什麼問題

做自駕路徑追蹤時，怎麼把單車模型寫成控制器能用的狀態空間形式？

### 前提與適用範圍

側滑角小（可線性化）、輪胎在線性區、路面摩擦固定（$\mu = 1$）、縱向車速固定。低速時輪胎側偏可忽略，運動學模型就夠，高速才需要動力學模型。

### 參數與取得

$m$、$I_z$、$L_f$、$L_r$、單一輪胎側偏剛度 $C_{\alpha f}$、$C_{\alpha r}$（側向力寫成 $2C_\alpha\alpha$）。

### 怎麼驗證

文中有模擬與實車實作；讀到的摘要未給定量誤差。

## 原文重點

- 質心側滑角 $\beta = \arctan(\dot y / V_x) \approx \dot y / V_x$。
- 前後軸的速度方向 $\beta_f \approx (\dot y + L_f\dot\psi)/V_x$、$\beta_r \approx (\dot y - L_r\dot\psi)/V_x$。
- 側向力 $F_{yf} = 2C_{\alpha f}\alpha_f$、$F_{yr} = 2C_{\alpha r}\alpha_r$；力矩平衡 $I_z\ddot\psi = F_{yf}L_f - F_{yr}L_r$。
- 狀態取 $[y,\ \dot y,\ \psi,\ \dot\psi]^T$，其中側向加速度方程含 $-V_x\dot\psi$ 一項。

## 推論

- $\dot y + L_f\dot\psi$ 這一項就是「剛體上一點的速度 = 質心速度 + 角速度 × 距離」，理論力學的剛體運動學。
- 它跟 [[s15-mondek-2017]] 的差別只是狀態選法（$\dot y$ 對 $\beta$）和側偏剛度寫法（單輪 ×2 對整軸）。

## 相關頁

[[bicycle-model-lesson]]、[[s15-mondek-2017]]、[[dir-path-tracking]]
