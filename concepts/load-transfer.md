---
title: 載荷轉移
type: concept
sources: [s03-guiggiani-misconceptions, s04-wiki-understeer, s13-mathworks-bicycle]
updated: 2026-11-26
---

# 載荷轉移

## 一句話

加速、煞車、轉彎時，四個輪子分到的重量會改變，進而改變每個輪胎的抓地力。

## 比喻

像站在公車上：車子煞車時你往前傾，重量壓到腳尖；轉彎時壓到外側的腳。

## 四問題

### 回答什麼問題

轉彎或加減速時，哪個輪子被壓得比較重？這會怎麼影響操控？（[[s04-wiki-understeer]]）

### 前提與適用範圍

- 最簡單的單車模型沒有側向載荷轉移（MATLAB 單軌區塊即如此，[[s13-mathworks-bicycle]]），但單車模型本身可以擴充納入（[[s03-guiggiani-misconceptions]]）。

### 參數與取得

知識庫目前沒有載荷轉移的計算式與所需參數的可靠來源（已記進 [[todo]]）。

### 怎麼驗證

目前來源未說明。

## 細節

- 側向載荷轉移是影響不足轉向梯度的因素之一（[[s04-wiki-understeer]]）。
- 有文獻的右前輪載荷轉移式含縱向 × 側向加速度的乘積項，Guiggiani 認為這代表假設不一致（[[s03-guiggiani-misconceptions]]）。

## 相關頁

[[understeer-gradient]]、[[bicycle-model]]、[[dir-handling]]
