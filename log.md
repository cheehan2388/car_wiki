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
