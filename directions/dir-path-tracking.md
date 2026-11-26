---
title: 方向：自駕路徑規劃與追蹤
type: direction
sources: [s01-cpm-lecture, s02-kong-2015, s14-nonholonomic-2021]
updated: 2026-11-26
---

# 方向：自駕路徑規劃與追蹤

## 一句話

讓車子沿著規劃好的路線走；核心是選一個「夠準又算得動」的模型放進控制器。

## 日常在做什麼

從來源看，這個方向處理的問題包括：
- 選擇控制器裡的預測模型：運動學還是動力學（[[s02-kong-2015]]、[[s01-cpm-lecture]]）。
- 設計 MPC 等控制器，並在實車上測追蹤誤差（[[s02-kong-2015]]）。
- 用最少狀態變數的模型設計路徑追蹤控制器（[[s14-nonholonomic-2021]]）。

## 需要的模型

- [[kinematic-bicycle-model]]：低速、規劃常用。
- [[bicycle-model]]：車速較高時需要。
- [[model-validation]]：多步預測誤差是選模型的依據。

## 建議（推論）

- 跟你背景的接點：MPC 與最佳控制（控制背景）；理論力學背景適合讀 [[s14-nonholonomic-2021]] 的推導。
- 入門第一步：用 Python 同時寫運動學與動力學單車模型，餵同一組轉向輸入，在不同車速下比較軌跡差多少。

## 相關頁

[[s02-kong-2015]]、[[dir-stability-control]]
