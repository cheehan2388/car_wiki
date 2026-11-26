# car_wiki

車輛動力學學習 wiki：先收有出處的資料、整理成知識頁，再從知識頁產出成品（目前是「方向地圖 v0」）。

核心問題：**車輛動力學的各個領域，各自在回答什麼問題？哪一個最適合我深入？**

## 目錄

| 路徑 | 內容 |
|---|---|
| `sources/` | 來源頁，一份資料一頁，標明讀了什麼（全文摘要／摘要頁／搜尋摘錄） |
| `models/` `concepts/` `directions/` | 模型、概念、方向頁 |
| `output/map.md` | 方向地圖的產出單位；`output/site.html` 是產生的網頁 |
| `tools/` | 檢查器與建置腳本 |
| `AGENTS.md` | 規則檔，給接手的 AI 看 |
| `me.md` `todo.md` `log.md` `updates.md` `index.md` | 學習者程度、待辦、執行紀錄、最新更新、目錄 |

## 常用指令

```bash
pip install pyyaml markdown
python3 tools/check.py         # 知識庫檢查
python3 tools/check_output.py  # 產出檢查（數字可追溯、術語先解釋）
python3 tools/build.py         # 先跑兩個檢查，通過才產生 output/site.html
```
