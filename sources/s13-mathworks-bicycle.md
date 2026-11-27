---
title: MathWorks Vehicle Dynamics Blockset〈Bicycle Model〉與〈Vehicle Body 3DOF〉文件
type: source
sources: []
url: https://www.mathworks.com/help/vdynblks/ref/bicyclemodel.html
read: 搜尋摘錄
updated: 2026-11-26
---

# MathWorks：Bicycle Model 與 Vehicle Body 3DOF 區塊

## 一句話

MATLAB 現成的單車模型區塊，用線性側偏剛度算側向力，不含側向載荷轉移。

## 讀了什麼

搜尋摘錄：只看到搜尋結果中的文件片段，沒有完整讀過頁面。

## 四問題

### 回答什麼問題

在 Simulink 裡怎麼模擬車子的縱向、側向與橫擺運動？

### 前提與適用範圍

單軌（bicycle）設定下，力作用在前後軸中心線上，沒有側向載荷轉移；適合不受傳動系或非線性輪胎影響的高階研究。

### 參數與取得

車身尺寸、質量、轉動慣量、空氣動力參數、前後輪側偏剛度。

### 怎麼驗證

片段未說明。

## 原文重點

- 區塊計算縱向、側向、橫擺三個自由度。
- 用輪胎側偏角與線性側偏剛度計算側向力；車身側滑角 $\beta = V_y / V_x$。
- 速度輸入版本假設縱向為準穩態（縱向加速度約為零）。

## 推論

- 會 MATLAB 的話，可以先自己用程式寫單車模型，再跟這個區塊的結果對照，檢查自己有沒有寫錯。

## 相關頁

[[bicycle-model]]、[[load-transfer]]、[[slip-angle-cornering-stiffness]]
