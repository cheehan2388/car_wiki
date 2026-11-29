---
title: 執行紀錄
type: meta
updated: 2026-11-26
---

# 執行紀錄

## 2026-11-26 #001 建立 wiki 骨架

- 核心問題：車輛動力學的各個領域，各自在回答什麼問題？哪一個最適合我深入？
- 使用者背景：理論力學、控制、訊號處理（基礎），會 MATLAB、Python，手邊沒有來源 → 寫進 [[me]]。
- 存放：雲端工作區＋git；成品發布成網頁。

## 2026-11-26 #002 收錄第一批 14 份公開來源

| 來源 | 讀了什麼 |
|---|---|
| s01-cpm-lecture | 全文摘要（投影片文字，公式符號遺失） |
| s02-kong-2015 | 全文摘要 |
| s03-guiggiani-misconceptions | 全文摘要 |
| s04-wiki-understeer | 全文摘要（二手：維基） |
| s05-mathworks-magic-formula | 全文摘要 |
| s06-tno-mftyre-2013 | 搜尋摘錄 |
| s07-grip-2009 | 全文摘要 |
| s08-iso-7401 | 摘要頁 |
| s09-iso-4138 | 摘要頁 |
| s10-fiori-2016 | 摘要頁 |
| s11-dimartino-2022 | 全文摘要 |
| s12-ribeiro-2026 | 全文摘要 |
| s13-mathworks-bicycle | 搜尋摘錄 |
| s14-nonholonomic-2021 | 全文摘要（只讀前半） |

- 新增模型頁：[[kinematic-bicycle-model]]、[[bicycle-model]]、[[longitudinal-model]]、[[magic-formula]]、[[quarter-car-model]]、[[energy-model]]
- 新增概念頁：[[slip-angle-cornering-stiffness]]、[[tire-saturation]]、[[understeer-gradient]]、[[handling-tests]]、[[sideslip-angle]]、[[load-transfer]]、[[model-validation]]
- 新增方向頁：[[dir-stability-control]]、[[dir-path-tracking]]、[[dir-handling]]、[[dir-ev-energy]]、[[dir-ride-comfort]]
- 分支判斷：
  - 拆頁（2 份以上來源）：以上 18 頁，每頁的 sources 欄位列出依據。
  - 先進待辦（只有 1 份）：多體模型、點質量模型、EKF、再生煞車效率、非對稱阻尼 → [[todo]]。
- 刻意沒收：Stanford ME106 作業、MacAdam 1989、三輪車專利（只看到搜尋片段，且專利不是可靠的教學來源）。

## 2026-11-26 #003 寫檢查器並跑知識庫檢查

- 第 1 次：程式錯誤，s11、s14 標題含「: 」讓 YAML 解析失敗 → 標題加引號；檢查器改成回報解析錯誤而不是當掉。
- 第 2 次失敗 4 項：
  - dir-stability-control 的 sources 列了 s02-kong-2015，內文沒引用 → 從 sources 移除。
  - me.md、updates.md、index.md 連到還不存在的 [[map]] → 產出 output/map.md 後解決。
- 第 3 次：32 頁全部通過。
- 機械性錯誤的處理：index.md 改由 tools/gen_index.py 自動產生，不再手寫。

## 2026-11-26 #004 產出方向地圖 v0 並跑產出檢查

- 產出 [[map]]：10 個單位（導言、共同主幹 3 個、方向 5 個、下一步）。
- 第 1 次：10 個單位全部通過。

## 2026-11-26 #005 檢查器本身的測試

- 在副本裡故意改錯，確認檢查器抓得到：
  - 段落改名（比喻 → 類比）→ 抓到。
  - magic-formula 只留搜尋摘錄來源 → 抓到兩項（內文引用未列、只有搜尋摘錄）。
  - 連結拼錯 → 抓到。
  - 數字 0.33 改成 0.35、2 改成 3.7 → 抓到。
  - 「側滑角」提前到導言 → 抓到術語順序錯誤。
- 漏判：0.33 改成 0.3 沒被抓到，因為數字比對用了字串包含（0.3 是 0.33 的子字串）。
  → 修規則：只做數值比對，不做字串比對。
- 修完後原版產出反而失敗 1 項：next 單位的「1 到 2 個方向」原本靠字串誤配通過 → 改成文字「一兩個」，因為這是建議不是事實。
- 再跑：兩個檢查全部通過。

## 2026-11-26 #006 產生成品並發布

- tools/build.py：先跑 gen_index、check、check_output，全部通過才產生 output/site.html。
- 實際截圖看了一眼（1280 寬與 390 寬）：
  - 手機版矩陣原本要橫向捲動 → 手機隱藏方向名稱只留 A–E，縮小間距，現在不必捲動。
  - 卡片裡來源連結顯示完整英文標題，太長 → 連結只顯示作者或機構（〈 之前），完整標題留在知識庫。
  - 「跟你的接點」與「第一步」黏成同一段 → 分段。
  - 兩種寬度都沒有橫向溢出、沒有 JS 錯誤；點連結會自動展開對應的知識頁。
- 發布為網頁（artifact slug 4131e130-7214-42ff-99d0-7da2bbfc5f8d）。

## 2026-11-27 #007 修 GitHub Pages 部署失敗

- 症狀：pages build and deployment #1 在 Build with Jekyll 失敗。
- 原因（從 Actions log）：Pages 設定為從 main 分支的 /docs 發布，但 repo 沒有 docs/ 資料夾（No such file or directory - /github/workspace/docs）。
- 修法：build.py 產生成品時，同時寫 docs/index.html 和 docs/.nojekyll（直接發布靜態網頁，不經過 Jekyll）。

## 2026-11-27 #008 公式改用 LaTeX

- 使用者問公式能不能用 md 的 `$` 表示 → 26 處公式改成 LaTeX。
- check.py 新增：`$` 沒成對就失敗（在副本裡故意刪掉一個 `$`，確認抓得到）。
- build.py：markdown 轉換前先把公式換成佔位符，避免 `_` 被當成斜體；網頁用 MathJax（SVG 輸出）排版。
- 截圖發現：清單裡的獨立公式後面，下一個清單項目被黏進同一段 → 公式縮排改成 4 格，前後空一行，並寫進 AGENTS.md。

## 2026-11-27 #009 新增學習頁類型與單車模型學習頁

- 使用者回饋：看不懂；沒有圖、不知道為什麼要學，以前學過很快忘了；要從「公式為什麼存在 → 怎麼假設 → 推導」開始 → 記進 [[me]]（卡住過、解釋方式偏好）。
- 收錄 3 份來源：

| 來源 | 讀了什麼 |
|---|---|
| s15-mondek-2017 | 全文摘要（工具指出原文 A、B 矩陣排版有誤並重新整理） |
| s16-linkoping-lecture4 | 全文摘要（部分投影片亂碼，式子由工具重建） |
| s17-boyali-tutorial | 全文摘要（工具指出式 13 與式 17 有筆誤並修正） |

- 因為三份來源都經過工具整理或修正，我用 sympy 從物理方程重推（impl/derive_bicycle.py → impl/derive_output.txt）：
  - A、B 矩陣與 s15 一致；用整軸側偏剛度推出的不足轉向梯度，乘上 g 等於 s16 的 K_us；臨界車速與 s16 一致。
  - 範例數值：極點 −13.05 ± 4.07j、阻尼比 0.95、r/δ = 4.14 1/s、K_us = 1.73 deg/g。
- 新增：[[bicycle-model-lesson]]、tools/fig_bicycle.py（受力圖）、impl/bicycle.py（階躍響應與增益圖）。
- 更新：[[understeer-gradient]] 補上計算式（原本在 todo 裡缺來源）、[[bicycle-model]] 連到學習頁、[[todo]] 列出下一批學習頁。
- check.py 新增：lesson 頁型的段落順序、圖片要存在、學習頁至少一張圖。

## 2026-11-27 #010 加入學習順序

- 使用者回饋：讀的順序有點亂，不知道動力學方程在哪看、輪胎什麼時候讀。
- 首頁新增產出單位 path（從這裡開始讀），放在最上面：五步，每一步都標出它回答上一步留下的什麼問題。
- 規則調整：
  - terms.yml 把「單車模型」的解釋單位從 trunk-models 改成 path，因為 path 現在第一個提到它，並在 path 裡解釋。
  - check_output.py 的單位字數上限從 520 放寬到 650：path 要列五步，520 字會被誤擋。
- todo.md 的學習頁待做改成照這五步排序。

## 2026-11-29 #011 網站拆成多頁（照 Quant_wiki）

- 使用者要求：車輛動力學的內容不要全部塞在一頁，參考 Quant_wiki 拆到不同頁面。並更新 [[me]]：懂 policy 和 reward；SAC、PPO 不太懂；MPC、高斯過程不懂。
- 參考 Quant_wiki 的三個做法：首頁是唯一入口；知識庫一次只顯示一頁；用 editions 做主題篇。另外照搬它的頁長規則（3,000 字，超過拆（一）（二））。
- 新的 tools/build.py 產生 docs/ 五頁：index（入口＋最新更新）、map（方向地圖）、wiki（完整知識庫）、lateral（側向動力學入門篇，editions/lateral.txt）、process（過程說明＋本紀錄）。output/site.html 不再產生，已移除。
- updates.md 改成 `## 日期 | 標題 | 連結`，build.py 會擋下連到不存在頁面的更新。
- check.py 新增：
  - 讀者字數上限 3,000。第一次跑，[[bicycle-model-lesson]] 是 3,010 字，被擋下。
  - 拆頁規則：prev/next 要互相對應、內文要連過去；固定段落以整條鏈合起來檢查。
- 拆頁：單車模型學習頁拆成（一）一句話到推導、（二）[[bicycle-model-lesson-2]] 推出來能做什麼到相關頁。
- 字數算法第一版把來源頁連結算成完整英文標題（例如 s15 的全名），字數被灌水。改成跟網頁一樣只算〈之前的作者名。
- 在副本裡故意改錯，確認檢查器抓得到：
  - 把（二）接回（一）並加長 → 抓到「讀者字數 3166」。
  - 拿掉（二）的 prev → 抓到兩項（prev/next 不對應；（二）的段落不完整）。
  - updates.md 連到 `wiki.html#no-such-page` → build.py 拒絕產生。
- 截圖（1280 寬與 390 寬）：
  - 第一次：知識庫目錄把（二）排在（一）前面，因為檔名排序時 `-` 在 `.` 前面 → 有 prev 的頁改成接在它的 prev 後面。
  - 第一次：完整知識庫的說明寫「灰色連結不在這一篇」，但完整版沒有篇外的頁 → 說明文字分成完整版和篇兩種。
  - MathJax 在預覽環境的 CDN 載入失敗時 JS 會報錯 → 改成載入失敗就保留 LaTeX 原文，不報錯。
  - 五頁在兩種寬度都沒有橫向溢出、沒有 JS 錯誤。

## 2026-11-29 #012 收錄「物理模型＋學習」五篇（加一篇補充來源）

- 使用者指定五篇：Johannink 2019、Silver 2018、Hwangbo 2019、Hewing 2020 綜述、Sharma 2024（2410.03066）。使用者程度：懂 policy、reward；SAC、PPO 不太懂；MPC、高斯過程不懂（[[me]]）。
- 收錄後知識庫共 23 份來源。

| 來源 | 讀了什麼 |
|---|---|
| s18-johannink-2019 | 全文摘要（arXiv 1812.03201） |
| s19-silver-2018 | 全文摘要（arXiv 1812.06298；成功率是工具從圖讀的約值） |
| s20-hwangbo-2019 | 全文摘要（arXiv 1901.08652） |
| s21-hewing-2020-review | 搜尋摘錄（期刊全文頁要另外批准，沒讀到；只看到摘要、章節標題、分類表片段） |
| s22-hewing-2019-cautious-mpc | 全文摘要（arXiv 1705.10702；表 I 百分比欄排版亂掉，改用內文數字） |
| s23-sharma-2024 | 全文摘要（arXiv 2410.03066） |

- s22 是使用者沒指定的補充來源：綜述只有搜尋摘錄，不能單獨支撐學習頁；s22 是同一位第一作者把「學模型」做成具體方法，實驗剛好是單車模型。
- 發現：Sharma 2024 的全域規劃用 Dijkstra，不是 A*；「被擋」檢查的門檻論文沒寫。
- 新增頁面類型 guide（導覽頁）：一句話 → 先看圖 → 怎麼讀 → 對照表 → 相關頁，至少一張圖。check.py、gen_index.py、build.py 同步更新。
- 新增來源頁規則：frontmatter `hybrid: true` 的來源頁，在四問題後面多一段「物理與學習怎麼分工」，固定回答物理那一半、學習那一半、接在哪裡（第 0 步和使用者約定的固定欄位）。
- 分支判斷：
  - 殘差學習：s18、s19、s22 三份 → 拆成 [[residual-learning]]。
  - MPC：s22、s02、s21 → 拆成 [[model-predictive-control]]（s21 只是搜尋摘錄，核心說法由 s22 支撐）。
  - 演員—評論家：s18、s19、s23 → 拆成 [[actor-critic]]。三份都沒講 SAC 和 TD3 的內部差別，記進 todo。
  - 高斯過程：只有 s22 讀了全文（s21 是搜尋摘錄）→ 不拆頁，寫在 [[gp-mpc-lesson]] 裡，記進 todo。
  - 模擬與實機落差：s20、s18 都談到，但這次的學習頁已經涵蓋，先記進 todo。
  - 安全過濾：只有 s21 的搜尋摘錄 → 記進 todo。
- 新增：導覽 [[hybrid-guide]]、方向 [[dir-hybrid-learning]]、五個學習頁（[[residual-rl-lesson]]、[[residual-policy-lesson]]、[[actuator-net-lesson]]、[[gp-mpc-lesson]]（一）（二）、[[hybrid-switch-lesson]]）、篇 editions/hybrid.txt、方向地圖的方向 F。
- 示意實驗（impl/，共用 hybrid_common.py：單車模型，物理模型把 CR 從 120000 估成 80000）：
  - residual_rl.py：殘差從物理前饋的 0.87 deg/s 起跑；從零學從 3.24 起跑，160 回合後才追上，最後兩者都是 0.20。學到的前饋修正 0.048，推導的理想值 0.042。
  - 零初始化：量化的基礎控制器 0.79；零初始化從 0.79 起跑，隨機初始化平均從 2.05 起跑。
  - actuator_net.py：網路的一步誤差 0.35 deg/s，分析模型 62.91，理想模型 303.55；閉迴路和「實車」差 0.01（網路）、0.77（分析）、0.87（理想）。
  - gp_mpc.py：MPC 追蹤誤差 0.670（物理）→ 0.479（物理＋GP），真車模型 0.480。高斯過程平均與變異數公式手算和 sklearn 一致。8° 時真值跑出 ±2σ 帶子外 → 寫進學習頁：不確定度不是保證。
  - hybrid_switch.py：$n = 3$ 的切換次數 4.6（$n = 1$ 是 16.2）；推導的 $p^3$、$(1-p)^3$ 和模擬一致，差異來自邊界效應。
- 實驗調整紀錄：
  - 殘差隨機初始化的標準差 0.3 讓回合發散到 1e57 → 改成 0.1，發散的回合記成 20 deg/s。
  - GP-MPC 第一版的真車是線性的，殘差也是線性，GP 的不確定度看不出變化 → 真車改成會飽和的輪胎（tanh，μ = 0.6）。
  - GP-MPC 第二版用階躍的目標，誤差被階躍瞬間主導，看不出模型差異 → 目標加 0.2 s 一階濾波。
- 檢查第 1 次失敗 11 項：
  - s21 的標題有「: 」，YAML 解析失敗 → 標題加引號。
  - 5 頁含禁用字「保證」：都是控制論文的「嚴格保證」（guarantee），是技術用語。→ 修規則：禁用字改成「保證有效」「保證成功」「保證不會」這類片語。
  - log.md 沒記 6 份來源 → 寫這一筆。
  - check_output：方向地圖導言的「23」在引用頁找不到 → 這一筆寫上來源總數。
- 在副本裡故意改錯，確認新規則抓得到：
  - 把 s20 的「**接在哪裡**」改成普通文字 → 抓到。
  - 拿掉導覽頁的圖 → 抓到。
  - 方向地圖 F 的 10.32 改成 10.3 → check_output 抓到。
- 漏判（還沒修）：學習頁裡的數字沒有程式檢查是否追溯得到；check_output 只管方向地圖。已記進 todo。
- 截圖（1280 寬與 390 寬）：新篇的 8 頁、首頁、方向地圖都沒有橫向溢出、沒有 JS 錯誤，圖片都載入。導覽頁的「相關頁」原本寫 digital twin 專題，和方向頁的說法不一致 → 統一成「RL 導航專題」。
