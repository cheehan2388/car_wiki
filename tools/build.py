"""一個指令產生整個網站 docs/（GitHub Pages 從 main 的 /docs 發布）。用法：python3 tools/build.py

2026-11-29 照 Quant_wiki 的做法拆成多頁（原本全部塞在一個 site.html）：
  docs/index.html    首頁，唯一入口：幾個清楚的選擇＋「最新更新」（來自 updates.md）
  docs/map.html      方向地圖與「從這裡開始讀」（產出單位來自 output/map.md）
  docs/wiki.html     完整知識庫：左邊目錄，一次只顯示一頁
  docs/<篇>.html     editions/<篇>.txt 列出的頁（加上它們引用的來源頁）；連到篇外的頁變成純文字
  docs/process.html  過程說明（output/process.md）＋執行紀錄（log.md），跟給讀者的成品分開

步驟：gen_index → check.py → check_output.py → 檢查 updates.md 的連結 → 產生。任一沒過就停止。
"""
import base64
import html
import json
import pathlib
import re
import subprocess
import sys

import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LINK = re.compile(r"\[\[([^\]]+)\]\]")
UNIT = re.compile(r"<!-- unit: (?P<id>[\w-]+) \| refs: (?P<refs>[^>]*?) -->")
IMG = re.compile(r'<img alt="([^"]*)" src="([^":]+\.(?:svg|png|jpg))"\s*/?>')  # 相對路徑的圖都內嵌
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}
MATH = re.compile(r"\$\$.+?\$\$|(?<!\\)\$[^$\n]+?\$", re.S)
GROUPS = [("guides", "導覽"), ("lessons", "學習頁"), ("directions", "方向"), ("models", "模型"),
          ("concepts", "概念"), ("sources", "來源")]
META = [("me", "學習者程度"), ("todo", "待辦"), ("log", "執行紀錄")]
DIR_LETTER = {"dir-stability-control": "A", "dir-path-tracking": "B", "dir-handling": "C",
              "dir-ev-energy": "D", "dir-ride-comfort": "E", "dir-hybrid-learning": "F"}
DIR_SHORT = {"dir-stability-control": "穩定控制", "dir-path-tracking": "路徑追蹤", "dir-handling": "操控調校",
             "dir-ev-energy": "能耗續航", "dir-ride-comfort": "乘適性", "dir-hybrid-learning": "物理＋學習"}


def run(cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr.strip())
        print("檢查沒過，拒絕產生成品。")
        sys.exit(1)


def split(path):
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---", 2)
    return yaml.safe_load(fm) or {}, body


def load_pages():
    pages = {}
    for folder, _ in GROUPS:
        for p in sorted((ROOT / folder).glob("*.md")):
            fm, body = split(p)
            pages[p.stem] = {"folder": folder, "fm": fm, "body": body, "path": p}
    for stem, _ in META:
        fm, body = split(ROOT / f"{stem}.md")
        pages[stem] = {"folder": "meta", "fm": fm, "body": body, "path": ROOT / f"{stem}.md"}
    return pages


PAGES = load_pages()


def title(stem):
    if stem in PAGES:
        t = str(PAGES[stem]["fm"].get("title", stem))
        # 來源頁在連結裡只顯示作者或機構（〈 之前），完整標題留在知識庫
        return t.split("〈")[0].strip() if PAGES[stem]["folder"] == "sources" and "〈" in t else t
    return {"map": "方向地圖", "index": "目錄"}.get(stem, stem)


def inline_img(m, base):
    """圖片轉成 data URI 內嵌，網頁不必另外帶圖檔。"""
    p = (base / m.group(2)).resolve()
    data = base64.b64encode(p.read_bytes()).decode()
    return f'<img alt="{m.group(1)}" src="data:{MIME[p.suffix]};base64,{data}">'


def md(text, href, base=ROOT / "lessons"):
    """markdown → html。href(stem) 回傳連結網址，None 表示變成純文字。公式先換成佔位符，交給 MathJax。"""
    saved = []

    def keep(m):
        saved.append(m.group(0))
        return f"MATHPH{len(saved) - 1}END"

    def link(m):
        s = m.group(1)
        t = html.escape(title(s))
        u = href(s)
        return f'<a href="{u}">{t}</a>' if u else f'<span class="off" title="不在這一篇">{t}</span>'

    h = markdown.markdown(LINK.sub(link, MATH.sub(keep, text)), extensions=["tables"])
    for i, f in enumerate(saved):
        h = h.replace(f"MATHPH{i}END", html.escape(f, quote=False))
    return IMG.sub(lambda m: inline_img(m, base), h)


# ---------- 篇（editions） ----------

def load_editions():
    eds = []
    for p in sorted((ROOT / "editions").glob("*.txt")):
        info, stems = {}, []
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("#"):
                k, _, v = line[1:].partition(":")
                info[k.strip()] = v.strip()
            elif line:
                stems.append(line)
        missing = [s for s in stems if s not in PAGES]
        if missing:
            sys.exit(f"editions/{p.name} 列了不存在的頁：{missing}")
        # 篇裡的頁引用的來源頁自動放進來，讀者才點得到出處
        cited = [s for st in stems for s in (PAGES[st]["fm"].get("sources") or []) if s not in stems]
        eds.append({"name": p.stem, "file": f"{p.stem}.html", "title": info.get("title", p.stem),
                    "desc": info.get("desc", ""), "stems": stems + list(dict.fromkeys(cited))})
    return eds


# ---------- 共用外框 ----------

def nav_bar(current, editions):
    items = [("index.html", "首頁"), ("map.html", "方向地圖")]
    items += [(e["file"], e["title"].split("：")[0]) for e in editions]
    items += [("wiki.html", "完整知識庫"), ("process.html", "怎麼做的")]
    return "".join(f'<a href="{f}"{" aria-current=page" if f == current else ""}>{html.escape(t)}</a>' for f, t in items)


def shell(tpl_name, current, editions, **fields):
    out = (ROOT / "tools" / tpl_name).read_text(encoding="utf-8")
    fields["nav"] = nav_bar(current, editions)
    fields["base_css"] = (ROOT / "tools/base.css").read_text(encoding="utf-8")
    for k, v in fields.items():
        out = out.replace("{{" + k + "}}", v)
    left = [x for x in re.findall(r"\{\{[^}]+\}\}", out) if not x.startswith("{{unit:")]
    if left:
        sys.exit(f"{tpl_name} 有未填的欄位：{left}")
    return out


# ---------- 知識庫瀏覽頁（完整版與各篇共用） ----------

def viewer(stems, out_name, heading, editions, start, hint):
    inside = set(stems)

    def href(s):
        if s in inside:
            return f"#{s}"
        if s == "map":
            return "map.html"
        return None

    backlinks = {s: [] for s in stems}
    for s in stems:
        for l in dict.fromkeys(LINK.findall(PAGES[s]["body"])):
            if l in backlinks and l != s and s not in backlinks[l]:
                backlinks[l].append(s)

    # 拆頁的（一）（二）在目錄裡要排在一起、照順序：有 prev 的頁接在它的 prev 後面
    ordered = [s for s in stems if not PAGES[s]["fm"].get("prev") or PAGES[s]["fm"]["prev"] not in inside]
    i = 0
    while i < len(ordered):
        nxt = PAGES[ordered[i]]["fm"].get("next")
        if nxt in inside and nxt not in ordered:
            ordered.insert(i + 1, nxt)
        i += 1
    stems = ordered + [s for s in stems if s not in ordered]

    data, nav = {}, []
    labels = dict(GROUPS) | {"meta": "紀錄與待辦"}
    for folder in [g for g, _ in GROUPS] + ["meta"]:
        items = [s for s in stems if PAGES[s]["folder"] == folder]
        if items:
            nav.append({"label": labels[folder], "items": [{"slug": s, "title": title(s)} for s in items]})
    for s in stems:
        pg = PAGES[s]
        fm = pg["fm"]
        meta = []
        if pg["folder"] == "sources":
            meta.append(f'讀了什麼：{html.escape(str(fm.get("read")))}')
            meta.append(f'<a href="{html.escape(fm["url"])}">原始連結</a>')
        if fm.get("updated"):
            meta.append(f'更新：{fm["updated"]}')
        body = re.sub(r"^\s*# .*\n", "", pg["body"].strip() + "\n", count=1)
        nb = []
        for k, lab in (("prev", "上一頁"), ("next", "下一頁")):
            if fm.get(k) in inside:
                nb.append(f'<a class="{k}" href="#{fm[k]}"><b>{lab}</b>{html.escape(title(fm[k]))}</a>')
        data[s] = {"t": str(fm.get("title", s)), "m": "　·　".join(meta),
                   "h": md(body, href, pg["path"].parent), "pn": "".join(nb),
                   "b": [[b, title(b)] for b in backlinks[s]]}
    payload = json.dumps({"nav": nav, "pages": data, "start": start}, ensure_ascii=False).replace("</", "<\\/")
    return shell("viewer_template.html", out_name, editions, title=html.escape(heading),
                 heading=html.escape(heading), n=str(len(stems)), hint=hint, data=payload)


# ---------- 方向地圖 ----------

def map_page(editions):
    def href(s):
        if s == "map":
            return "map.html"
        return f"wiki.html#{s}" if s in PAGES else None

    _, mbody = split(ROOT / "output/map.md")
    ms = list(UNIT.finditer(mbody))
    units = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(mbody)
        units[m.group("id")] = md(mbody[m.end():end].strip(), href)

    # 矩陣：從方向頁的「需要的模型」段落讀出連結
    dirs = [d for d in DIR_LETTER if d in PAGES]
    need = {}
    for d in dirs:
        sec = PAGES[d]["body"].split("## 需要的模型", 1)[1].split("\n## ", 1)[0]
        need[d] = [l for l in dict.fromkeys(LINK.findall(sec)) if l in PAGES]
    rows = list(dict.fromkeys(l for d in dirs for l in need[d]))
    rows.sort(key=lambda r: -sum(r in need[d] for d in dirs))
    top = rows[0]
    top_n = sum(top in need[d] for d in dirs)
    head = "".join(f'<th scope="col"><a href="wiki.html#{d}"><b>{DIR_LETTER[d]}</b><span>{DIR_SHORT[d]}</span></a></th>' for d in dirs)
    body_rows = []
    for r in rows:
        n = sum(r in need[d] for d in dirs)
        cells = "".join(f'<td>{"<i class=on></i>" if r in need[d] else "<i></i>"}</td>' for d in dirs)
        body_rows.append(f'<tr class="{"hot" if n > 1 else ""}"><th scope="row"><a href="wiki.html#{r}">{html.escape(title(r))}</a></th>{cells}<td class="n">{n}</td></tr>')
    matrix = f'<table class="mx"><thead><tr><th></th>{head}<th class="n">用到</th></tr></thead><tbody>{"".join(body_rows)}</tbody></table>'

    out = shell("site_template.html", "map.html", editions, matrix=matrix,
                finding=f"{html.escape(title(top))}被 {top_n} 個方向共用，最值得先學",
                n_dirs=str(len(dirs)))
    for uid, h in units.items():
        out = out.replace("{{unit:" + uid + "}}", f'<div class="unit" id="u-{uid}">{h}</div>')
    left = re.findall(r"\{\{[^}]+\}\}", out)
    if left:
        sys.exit(f"site_template.html 有未填的欄位：{left}")
    return out


# ---------- 最新更新 ----------

UPD = re.compile(r"^## (\d{4}-\d{2}-\d{2}) \| (.+?) \| (\S+)\s*$", re.M)


def load_updates(valid):
    _, body = split(ROOT / "updates.md")
    ms = list(UPD.finditer(body))
    if not ms:
        sys.exit("updates.md 沒有任何「## 日期 | 標題 | 連結」")
    ups, bad = [], []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(body)
        target = m.group(3)
        file, _, anchor = target.partition("#")
        if file not in valid or (anchor and anchor not in valid[file]):
            bad.append(target)
        ups.append({"date": m.group(1), "title": m.group(2), "link": target, "text": body[m.end():end].strip()})
    if bad:
        print("updates.md 連到不存在的頁：", bad)
        print("檢查沒過，拒絕產生成品。")
        sys.exit(1)
    return ups


def home_page(editions, ups):
    cards = [("第一次來", "map.html", "方向地圖與「從這裡開始讀」",
              "先看車輛動力學有哪些方向、共同主幹是什麼，再照五步順序讀。")]
    for e in editions:
        cards.append(("想學一個主題", e["file"], e["title"], e["desc"]))
    cards += [("想查證或自己逛", "wiki.html", "完整知識庫", f"全部 {sum(p['folder'] != 'meta' for p in PAGES.values())} 頁，每頁都標出來源和「讀了什麼」。"),
              ("想知道怎麼做的", "process.html", "過程說明與執行紀錄", "收錄和產出兩個迴圈、檢查器抓到什麼、怎麼修。")]
    ch = "".join(f'<a class="card" href="{f}"><small>{html.escape(k)}</small><b>{html.escape(t)}</b><span>{html.escape(d)}</span></a>'
                 for k, f, t, d in cards)
    up = "".join(
        f'<li{" class=new" if i == 0 else ""}><time>{u["date"]}</time>{"<em>最新</em>" if i == 0 else ""}'
        f'<a href="{html.escape(u["link"])}">{html.escape(u["title"])}</a>'
        f'{md(u["text"], lambda s: f"wiki.html#{s}" if s in PAGES else None)}</li>'
        for i, u in enumerate(ups))
    return shell("home_template.html", "index.html", editions, cards=ch, updates=up)


def process_page(editions):
    def href(s):
        return f"wiki.html#{s}" if s in PAGES else ("map.html" if s == "map" else None)
    _, pbody = split(ROOT / "output/process.md")
    _, lbody = split(ROOT / "log.md")
    body = md(pbody.strip(), href) + '<h2 id="log">執行紀錄（log.md 原文）</h2>' + md(re.sub(r"^\s*# .*\n", "", lbody, count=1), href)
    return shell("plain_template.html", "process.html", editions, title="怎麼做的", body=body)


def main():
    run(["tools/gen_index.py"])
    run(["tools/check.py"])
    run(["tools/check_output.py"])

    editions = load_editions()
    all_stems = [s for s in PAGES if PAGES[s]["folder"] != "meta"] + [s for s, _ in META]
    valid = {"index.html": set(), "map.html": set(), "process.html": {"log"}, "wiki.html": set(all_stems)}
    for e in editions:
        valid[e["file"]] = set(e["stems"])
    ups = load_updates(valid)

    DOCS.mkdir(exist_ok=True)
    out = {"index.html": home_page(editions, ups), "map.html": map_page(editions),
           "wiki.html": viewer(all_stems, "wiki.html", "完整知識庫", editions, "bicycle-model-lesson",
                                 "左邊是目錄。來源頁最上面標出「讀了什麼」，可信度依序是全文摘要、摘要頁、搜尋摘錄。"),
           "process.html": process_page(editions)}
    for e in editions:
        out[e["file"]] = viewer(e["stems"], e["file"], e["title"], editions, e["stems"][0],
                                "左邊是目錄。灰色、不能點的連結不在這一篇，可到「完整知識庫」查。")
    for name, text in out.items():
        (DOCS / name).write_text(text, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")  # 直接發布靜態網頁，不經過 Jekyll
    print(f"網站已產生：docs/ 共 {len(out)} 頁（{', '.join(out)}）")


if __name__ == "__main__":
    main()
