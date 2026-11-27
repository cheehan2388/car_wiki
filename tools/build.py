"""產生成品網頁 output/site.html。先跑兩個檢查，沒過就拒絕產生。用法：python3 tools/build.py"""
import base64
import html
import pathlib
import re
import subprocess
import sys

import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[\[([^\]]+)\]\]")
UNIT = re.compile(r"<!-- unit: (?P<id>[\w-]+) \| refs: (?P<refs>[^>]*?) -->")
GROUPS = [("lessons", "學習頁"), ("directions", "方向"), ("models", "模型"), ("concepts", "概念"), ("sources", "來源")]
DIR_LETTER = {"dir-stability-control": "A", "dir-path-tracking": "B", "dir-handling": "C",
              "dir-ev-energy": "D", "dir-ride-comfort": "E"}
DIR_SHORT = {"dir-stability-control": "穩定控制", "dir-path-tracking": "路徑追蹤", "dir-handling": "操控調校",
             "dir-ev-energy": "能耗續航", "dir-ride-comfort": "乘適性"}


IMG = re.compile(r'<img alt="([^"]*)" src="(img/[^"]+)"\s*/?>')
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}


def inline_img(m):
    """網頁是單一檔案，所以把學習頁的圖片轉成 data URI 內嵌。"""
    p = ROOT / "lessons" / m.group(2)
    data = base64.b64encode(p.read_bytes()).decode()
    return f'<img alt="{m.group(1)}" src="data:{MIME[p.suffix]};base64,{data}">'


def run(cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        print("檢查沒過，拒絕產生成品。")
        sys.exit(1)


def split(path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---", 2)
    return yaml.safe_load(fm) or {}, body


def main():
    run(["tools/gen_index.py"])
    run(["tools/check.py"])
    run(["tools/check_output.py"])

    pages = {}
    for folder, _ in GROUPS:
        for p in sorted((ROOT / folder).glob("*.md")):
            fm, body = split(p)
            pages[p.stem] = {"folder": folder, "fm": fm, "body": body}
    published = set(pages)  # 這次上線的頁面清單；連到清單外的連結變成純文字

    def title(stem):
        if stem in pages:
            t = pages[stem]["fm"]["title"]
            # 來源頁在連結裡只顯示作者或機構（〈 之前的部分），完整標題留在知識庫
            return t.split("〈")[0].strip() if pages[stem]["folder"] == "sources" and "〈" in t else t
        return {"map": "方向地圖", "me": "學習者程度", "todo": "待辦", "log": "執行紀錄", "index": "目錄"}.get(stem, stem)

    def linkify(text):
        def rep(m):
            s = m.group(1)
            t = html.escape(title(s))
            if s in published or s == "map":
                return f'<a href="#{s}">{t}</a>'
            return f"<span class=\"off\">{t}</span>"
        return LINK.sub(rep, text)

    math_re = re.compile(r"\$\$.+?\$\$|(?<!\\)\$[^$\n]+?\$", re.S)

    def md(text):
        # 公式先換成佔位符，避免 markdown 把 _ 和 * 當成斜體；轉完再放回，交給 MathJax 排版
        saved = []

        def keep(m):
            saved.append(m.group(0))
            return f"MATHPH{len(saved) - 1}END"
        h = markdown.markdown(linkify(math_re.sub(keep, text)), extensions=["tables"])
        for i, f in enumerate(saved):
            h = h.replace(f"MATHPH{i}END", html.escape(f, quote=False))
        return IMG.sub(inline_img, h)

    # 產出單位
    _, mbody = split(ROOT / "output/map.md")
    ms = list(UNIT.finditer(mbody))
    units = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(mbody)
        units[m.group("id")] = md(mbody[m.end():end].strip())

    # 矩陣：從方向頁的「需要的模型」段落讀出連結
    dirs = [d for d in DIR_LETTER]
    need = {}
    for d in dirs:
        sec = pages[d]["body"].split("## 需要的模型", 1)[1].split("\n## ", 1)[0]
        need[d] = [l for l in dict.fromkeys(LINK.findall(sec)) if l in pages]
    rows = list(dict.fromkeys(l for d in dirs for l in need[d]))
    rows.sort(key=lambda r: -sum(r in need[d] for d in dirs))
    top = rows[0]
    top_n = sum(top in need[d] for d in dirs)
    head = "".join(f'<th scope="col"><a href="#{d}"><b>{DIR_LETTER[d]}</b><span>{DIR_SHORT[d]}</span></a></th>' for d in dirs)
    body_rows = []
    for r in rows:
        n = sum(r in need[d] for d in dirs)
        cells = "".join(f'<td>{"<i class=on></i>" if r in need[d] else "<i></i>"}</td>' for d in dirs)
        body_rows.append(f'<tr class="{"hot" if n > 1 else ""}"><th scope="row"><a href="#{r}">{html.escape(title(r))}</a></th>{cells}<td class="n">{n}</td></tr>')
    matrix = f'<table class="mx"><thead><tr><th></th>{head}<th class="n">用到</th></tr></thead><tbody>{"".join(body_rows)}</tbody></table>'

    # 最新更新
    _, ubody = split(ROOT / "updates.md")
    latest = ubody.split("\n## ", 2)[1] if "\n## " in ubody else ""
    latest_title, _, latest_rest = latest.partition("\n")

    # 知識庫
    kb = []
    for folder, label in GROUPS:
        items = []
        for s, pg in pages.items():
            if pg["folder"] != folder:
                continue
            fm = pg["fm"]
            meta = ""
            if folder == "sources":
                meta = f'<p class="meta">讀了什麼：{html.escape(fm["read"])}　·　<a href="{html.escape(fm["url"])}">原始連結</a></p>'
            content = re.sub(r"^# .*\n", "", pg["body"].strip())
            items.append(f'<details id="{s}"><summary>{html.escape(fm["title"])}</summary>{meta}{md(content)}</details>')
        cls = "grp full" if folder == "lessons" else "grp"
        kb.append(f'<section class="{cls}"><h3>{label}<span>{len(items)}</span></h3>{"".join(items)}</section>')

    tpl = (ROOT / "tools/site_template.html").read_text(encoding="utf-8")
    out = (tpl.replace("{{latest_title}}", html.escape(latest_title.strip()))
              .replace("{{latest}}", md(latest_rest.strip()))
              .replace("{{matrix}}", matrix)
              .replace("{{finding}}", f"{html.escape(title(top))}被 {top_n} 個方向共用，最值得先學")
              .replace("{{kb}}", "".join(kb))
              .replace("{{n_pages}}", str(len(pages))))
    for uid, h in units.items():
        out = out.replace("{{unit:" + uid + "}}", f'<div class="unit" id="u-{uid}">{h}</div>')
    left = re.findall(r"\{\{[^}]+\}\}", out)
    if left:
        print("模板有未填的欄位：", left)
        sys.exit(1)
    (ROOT / "output/site.html").write_text(out, encoding="utf-8")
    # GitHub Pages 設定為從 main 的 /docs 發布：放一份 index.html，加 .nojekyll 讓 Pages 不跑 Jekyll
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(out, encoding="utf-8")
    (docs / ".nojekyll").write_text("", encoding="utf-8")
    print(f"成品已產生：output/site.html（{len(pages)} 個知識頁、{len(units)} 個產出單位）")


if __name__ == "__main__":
    main()
