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
