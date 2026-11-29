---
title: 方向：物理模型＋學習（混合方法）
type: direction
sources: [s18-johannink-2019, s19-silver-2018, s20-hwangbo-2019, s22-hewing-2019-cautious-mpc, s23-sharma-2024]
updated: 2026-11-29
---

# 方向：物理模型＋學習（混合方法）

## 一句話

物理模型不夠準、純學習又太慢太危險時，把兩者接起來，各做擅長的部分。

## 日常在做什麼

從來源看，這個方向處理的問題包括：
- 在現成控制器上用強化學習學修正量，並在實機上訓練（[[s18-johannink-2019]]、[[s19-silver-2018]]）。
- 找出模擬和實機差最多的那一塊，用實機資料學它，再放回模擬器裡訓練策略（[[s20-hwangbo-2019]]）。
- 用資料修正 MPC 裡的車輛模型，並用不確定度收緊限制，在遙控賽車上驗證（[[s22-hewing-2019-cautious-mpc]]）。
- 設計傳統規劃器和強化學習規劃器之間的切換規則（[[s23-sharma-2024]]）。

## 需要的模型

- [[bicycle-model]]：車上的物理那一半通常從它開始（[[s22-hewing-2019-cautious-mpc]] 的賽車就是單車模型）。
- [[residual-learning]]：加在動作上、加在模型上的共同想法。
- [[model-predictive-control]]：學到的模型最常放進去的控制器。
- [[actor-critic]]：殘差 RL 和 SAC 背後的訓練方法。
- [[model-validation]]：學完一定要跟實車比，模擬看起來好不代表實機好（[[s20-hwangbo-2019]]）。

## 建議（推論）

- 跟你背景的接點：控制背景直接對應 MPC 和穩定性；你懂 policy 和 reward，殘差 RL 只差「把 policy 拆成兩半」這一步（[[me]]）。
- 跟你的 RL 導航專題的接點：[[s23-sharma-2024]] 就是那個專題用的 Hybrid 論文；這個方向把同一個想法（傳統＋學習）推到車輛動力學。
- 入門第一步：照 [[hybrid-guide]] 的順序讀，每頁都跑一次 `impl/` 的小實驗，把「物理模型估錯多少」改大改小，看哪一種接法最先撐不住。

## 相關頁

[[hybrid-guide]]、[[dir-path-tracking]]、[[dir-stability-control]]
