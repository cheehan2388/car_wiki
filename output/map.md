---
title: 車輛動力學方向地圖 v0
type: output
updated: 2026-11-29
---

<!-- unit: intro | refs: me, log -->
### 這張地圖在回答什麼

核心問題：車輛動力學的各個領域，各自在回答什麼問題？哪一個最適合你深入？

中間是每個方向都會用到的**共同主幹**，周圍是六個**方向**。每一句都連回知識庫裡有出處的頁面，點進去可以看原始來源。這一版收了 23 份公開來源，起點設定在你已經懂的理論力學、控制、訊號處理（[[me]]）。

<!-- unit: path | refs: kinematic-bicycle-model, bicycle-model-lesson, tire-saturation, magic-formula, understeer-gradient, handling-tests, todo -->
### 從這裡開始讀

照這個順序讀，每一步都在回答上一步留下的問題。

1. **購物車：只看幾何。** 輪子指哪、車就走哪；輸入是速度和轉角，不需要力（[[kinematic-bicycle-model]]）。留下的問題：高速時輪胎會斜著走，怎麼辦？
2. **單車模型：動力學方程在這裡。** 單車模型是把四輪車的前後各併成一輪。看 [[bicycle-model-lesson]] 的「推導」：步驟 1–3 是牛頓方程，步驟 4–5 是輪胎的線性模型，步驟 6 整理成狀態空間。輪胎的基本觀念也在這一步。
3. **輪胎進階：線性不夠用時。** 輪胎力有上限（[[tire-saturation]]），再來是 [[magic-formula]]。
4. **用模型回答問題。** 車子推頭還是甩尾（[[understeer-gradient]]）。
5. **跟實車對照。** [[handling-tests]]

目前只有第 2 步有完整的學習頁，其他步驟還是摘要卡，會依序補上學習頁（[[todo]]）。

<!-- unit: trunk-models | refs: longitudinal-model, kinematic-bicycle-model, bicycle-model, s03-guiggiani-misconceptions -->
### 共同主幹 ①：兩個方向的運動

- **縱向**：驅動力扣掉坡度、滾動、慣性、空氣四種阻力，決定加減速（[[longitudinal-model]]）。
- **側向與橫擺**：**單車模型**把四輪車的前後各併成一輪，用來算轉彎時車子怎麼側移、怎麼轉頭。它代表的是四輪車，不是腳踏車（[[s03-guiggiani-misconceptions]]）。
  - 運動學版只看幾何，不算力，適合低速（[[kinematic-bicycle-model]]）。
  - 動力學版加入輪胎側向力，車速高時需要（[[bicycle-model]]）。

<!-- unit: trunk-tire | refs: slip-angle-cornering-stiffness, tire-saturation, magic-formula -->
### 共同主幹 ②：輪胎

- 輪胎指的方向和實際走的方向差一個**側偏角**；角度小時，側向力和它成正比，比例常數叫**側偏剛度**（[[slip-angle-cornering-stiffness]]）。
- 輪胎力有上限，縱向和側向共用，到頂叫**飽和**；這時線性模型失效（[[tire-saturation]]）。
- Magic Formula 用 B、C、D、E 四個係數描述整條曲線；峰值係數 D 在乾柏油為 1、冰面為 0.1（[[magic-formula]]）。

<!-- unit: trunk-validation | refs: model-validation, handling-tests -->
### 共同主幹 ③：驗證

模型寫完要跟可信的數據比：多步預測誤差、標準操控試驗、不同路面（[[model-validation]]）。標準試驗用固定的方向盤輸入（繞圓、階躍、正弦）量車子反應，時域與頻域各至少做一種（[[handling-tests]]）。

<!-- unit: dir-stability | refs: dir-stability-control, s07-grip-2009, sideslip-angle -->
### 方向 A：底盤穩定控制（ESC）

**在做什麼**：車子快打滑時用煞車把它拉回來。ESC 把實測橫擺角速度跟參考模型比，偏差太大就介入（[[s07-grip-2009]]）。難點是**側滑角**（車頭方向與實際前進方向的夾角）量產車量不到，只能估；一般駕駛時約 2 度以下（[[sideslip-angle]]）。

**跟你的接點**：觀測器、卡爾曼濾波是主角。

**第一步**：寫線性單車模型加觀測器，故意把側偏剛度改錯，看估測怎麼偏（[[dir-stability-control]]）。

<!-- unit: dir-path | refs: dir-path-tracking, s02-kong-2015 -->
### 方向 B：自駕路徑規劃與追蹤

**在做什麼**：讓車沿規劃路線走，關鍵是選一個夠準又算得動的模型放進控制器，例如 **MPC**（模型預測控制：每一步用模型預測未來幾步，再挑最好的輸入）。實測中，4 步預測誤差運動學模型為 0.33 m（200 ms 離散）、動力學模型為 0.27 m（100 ms 離散），中低速兩者差不多（[[s02-kong-2015]]）。

**跟你的接點**：MPC、最佳控制。

**第一步**：同一組轉向輸入，比較兩種單車模型在不同車速下的軌跡差（[[dir-path-tracking]]）。

<!-- unit: dir-handling | refs: dir-handling, understeer-gradient, handling-tests -->
### 方向 C：操控性能評估與調校

**在做什麼**：把「開起來的感覺」變成數字再去調。代表指標是**不足轉向梯度**：轉彎越快需要多打多少方向，正值推頭、負值甩尾，單位 deg/g（[[understeer-gradient]]）。暫態則看響應時間、超越量、增益（[[handling-tests]]）。

**跟你的接點**：頻域試驗就是量轉移函數。

**第一步**：用單車模型畫「方向盤角 → 橫擺角速度」的伯德圖，看車速改變時怎麼變（[[dir-handling]]）。

<!-- unit: dir-ev | refs: dir-ev-energy, energy-model, s10-fiori-2016 -->
### 方向 D：電動車能耗與續航

**在做什麼**：估一段路要耗多少電、煞車能回收多少，幾乎只用縱向模型。只用逐秒車速、加速度、坡度的模型，平均誤差可到 5.9%（[[s10-fiori-2016]]）；空調等輔助負載全年約多耗 12%（[[energy-model]]）。

**跟你的接點**：數學最簡單、入門最快；數據驅動部分用到迴歸與訊號處理。

**第一步**：寫四個阻力項，輸入一段行車循環速度曲線，算輪端能量（[[dir-ev-energy]]）。

<!-- unit: dir-ride | refs: dir-ride-comfort, quarter-car-model, s12-ribeiro-2026 -->
### 方向 E：懸吊與乘適性

**在做什麼**：在坐得舒服和輪胎壓得住地之間取捨。基本工具是**四分之一車模型**：只取一個車角，車身與車輪兩個質量加彈簧阻尼（[[quarter-car-model]]）。軟懸吊舒適但抓地差，硬的反之（[[s12-ribeiro-2026]]）。

**跟你的接點**：多自由度振動＋路面功率譜，理論力學和訊號處理最直接用得上。

**第一步**：寫四分之一車模型，畫「路面 → 車身加速度」頻率響應，找兩個共振頻率（[[dir-ride-comfort]]）。

<!-- unit: dir-hybrid | refs: dir-hybrid-learning, hybrid-guide, s22-hewing-2019-cautious-mpc -->
### 方向 F：物理模型＋學習

**在做什麼**：物理模型不夠準的地方，用資料補。例如 MPC 裡的單車模型加上**高斯過程**（一種同時給出預測和「有多不確定」的回歸方法）學的修正，遙控賽車平均圈速從 10.32 s 降到 9.61 s（[[s22-hewing-2019-cautious-mpc]]）。補的位置有四種：動作、子模型、預測模型、切換（[[hybrid-guide]]）。

**跟你的接點**：你懂 policy 和 reward，殘差強化學習只多一步；控制背景直接接 MPC。

**第一步**：照導覽的順序讀五個學習頁，每頁跑一次小實驗（[[dir-hybrid-learning]]）。

<!-- unit: next | refs: me, todo, bicycle-model, bicycle-model-lesson, hybrid-guide -->
### 接下來怎麼選（推論）

A、B、C 三個方向都靠單車模型（[[bicycle-model]]），F 也用它當物理那一半；D 用縱向模型，E 用四分之一車模型。如果還沒想好，先寫一個自己的單車模型最划算，因為三個方向共用。從 [[bicycle-model-lesson]] 開始：有圖、有假設、一步一步推導。想學「物理＋學習」就接著讀 [[hybrid-guide]]。建議你讀完後挑一兩個有感覺的方向告訴我，下一輪就往那邊收來源、補 [[todo]] 裡缺的公式，並更新 [[me]]。
