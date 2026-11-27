---
title: TNO Schmeitz 2013〈MF-Tyre/MF-Swift〉簡報
type: source
sources: []
url: https://publications.tno.nl/publication/34606988/ORSVMS/schmeitz-2013-mftyre-presentatie.pdf
read: 搜尋摘錄
updated: 2026-11-26
---

# TNO：MF-Tyre／MF-Swift 簡報

## 一句話

說明 Magic Formula 每個係數控制曲線的哪個特徵，以及它的由來。

## 讀了什麼

搜尋摘錄：只看到搜尋結果中的投影片片段，沒有讀全文。作者 Antoine Schmeitz（TNO）。

## 四問題

### 回答什麼問題

Magic Formula 的形狀從哪來、每個係數各管什麼？

### 前提與適用範圍

片段未說明。

### 參數與取得

B 剛度因子、C 形狀因子、D 峰值因子、E 曲率因子，另有水平與垂直偏移 SH、SV。

### 怎麼驗證

片段未說明。

## 原文重點

- 公式形式（輸入 $x$ 可以是側偏角或滑移率）：

    $$f = D\sin\!\Big(C\arctan\big\{Bx - E\,[\,Bx - \arctan(Bx)\,]\big\}\Big)$$

- C 決定 x 很大時的極限值；$BCD$ 決定原點附近的斜率；B、E、C 決定峰值位置。
- 最早的版本由 Volvo 的 Egbert Bakker 與 Pacejka 教授（台夫特理工大學）發展。
- 簡報範例參數：B = 8、C = 1.5、D = 5500、E = −2。

## 推論

- 「原點斜率 = $BCD$」跟 [[s05-mathworks-magic-formula]] 的說法一致（後者再乘上 $F_z$），兩份來源互相印證。
- 本來源只是片段，不能單獨支撐任何核心說法。

## 相關頁

[[magic-formula]]、[[s05-mathworks-magic-formula]]
