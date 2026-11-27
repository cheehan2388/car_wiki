"""知識庫檢查。失敗時以非 0 結束。用法：python3 tools/check.py"""
import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
KNOWLEDGE = {"sources": "source", "concepts": "concept", "models": "model", "directions": "direction", "lessons": "lesson"}
FOUR_Q = ["回答什麼問題", "前提與適用範圍", "參數與取得", "怎麼驗證"]
SECTIONS = {
    "source": ["一句話", "讀了什麼", "四問題", "原文重點", "推論", "相關頁"],
    "concept": ["一句話", "比喻", "四問題", "細節", "相關頁"],
    "model": ["一句話", "比喻", "四問題", "細節", "相關頁"],
    "direction": ["一句話", "日常在做什麼", "需要的模型", "建議（推論）", "相關頁"],
    "lesson": ["一句話", "為什麼要學", "先看圖", "假設", "推導", "推出來能做什麼", "自己動手", "檢查自己懂了沒", "相關頁"],
}
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
READ_LEVELS = {"全文摘要", "摘要頁", "搜尋摘錄"}
ONE_LINE_MAX = 60
MIN_LINKS = 2
BANNED = ["保證", "絕對", "一定會", "穩賺"]
LINK = re.compile(r"\[\[([^\]]+)\]\]")

errors = []


def err(page, msg):
    errors.append(f"{page}: {msg}")


def split(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None, text
    _, fm, body = text.split("---", 2)
    try:
        return yaml.safe_load(fm) or {}, body
    except yaml.YAMLError as e:
        err(path.stem, f"frontmatter 無法解析：{str(e).splitlines()[0]}")
        return None, body


def sections(body, level="## "):
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith(level) and not line.startswith(level + "#"):
            cur = [line[len(level):].strip(), []]
            out.append(cur)
        elif cur is not None:
            cur[1].append(line)
    return [(h, "\n".join(c).strip()) for h, c in out]


def all_stems():
    stems = {}
    for p in ROOT.rglob("*.md"):
        if "tools" in p.parts or ".git" in p.parts:
            continue
        if p.stem in stems:
            err(p.name, f"檔名重複：{stems[p.stem]} 與 {p}")
        stems[p.stem] = p
    return stems


def main():
    stems = all_stems()
    pages = {}
    for folder, typ in KNOWLEDGE.items():
        for p in sorted((ROOT / folder).glob("*.md")):
            fm, body = split(p)
            pages[p.stem] = (p, typ, fm, body)

    source_read = {s: (fm or {}).get("read") for s, (_, t, fm, _) in pages.items() if t == "source"}

    for stem, (p, typ, fm, body) in pages.items():
        if fm is None:
            err(stem, "缺 frontmatter")
            continue
        for key in ["title", "type", "sources", "updated"]:
            if key not in fm:
                err(stem, f"frontmatter 缺 {key}")
        if fm.get("type") != typ:
            err(stem, f"type={fm.get('type')} 與資料夾不符（應為 {typ}）")
        if typ == "source":
            if not fm.get("url"):
                err(stem, "來源頁缺 url")
            if fm.get("read") not in READ_LEVELS:
                err(stem, f"read 必須是 {sorted(READ_LEVELS)} 之一")
            if not re.match(r"s\d\d-", stem):
                err(stem, "來源頁檔名要以 sNN- 開頭")

        secs = sections(body)
        heads = [h for h, _ in secs]
        if heads != SECTIONS[typ]:
            err(stem, f"段落應為 {SECTIONS[typ]}，實際為 {heads}")
        content = dict(secs)
        for h in SECTIONS[typ]:
            if h in content and not content[h]:
                err(stem, f"段落「{h}」是空的")
        one = content.get("一句話", "")
        if len(one) > ONE_LINE_MAX:
            err(stem, f"一句話 {len(one)} 字，超過 {ONE_LINE_MAX}")
        if "四問題" in content:
            sub = sections(content["四問題"], "### ")
            if [h for h, _ in sub] != FOUR_Q:
                err(stem, f"四問題小標應為 {FOUR_Q}，實際為 {[h for h, _ in sub]}")
            for h, c in sub:
                if not c:
                    err(stem, f"四問題「{h}」是空的")

        links = set(LINK.findall(body))
        for l in links:
            if l not in stems:
                err(stem, f"連結 [[{l}]] 不存在")
        if len(links - {stem}) < MIN_LINKS:
            err(stem, f"只連了 {len(links - {stem})} 頁，至少要 {MIN_LINKS} 頁")

        srcs = fm.get("sources") or []
        if typ == "source":
            if srcs:
                err(stem, "來源頁的 sources 應為 []")
        else:
            if not srcs:
                err(stem, "非來源頁一定要有 sources")
            for s in srcs:
                if s not in source_read:
                    err(stem, f"sources 填了不存在的來源頁 {s}")
                elif f"[[{s}]]" not in body:
                    err(stem, f"sources 列了 {s}，但內文沒有引用")
            cited = {l for l in links if l in source_read}
            for c in cited - set(srcs):
                err(stem, f"內文引用了 {c}，但 sources 沒列")
            if srcs and all(source_read.get(s) == "搜尋摘錄" for s in srcs):
                err(stem, "所有來源都是搜尋摘錄，不能單獨支撐概念頁")

        # 圖片要存在；學習頁至少要有一張圖
        imgs = IMAGE.findall(body)
        for src in imgs:
            if not (p.parent / src).exists():
                err(stem, f"圖片 {src} 不存在")
        if typ == "lesson" and not imgs:
            err(stem, "學習頁至少要有一張圖")

        # 公式：$...$ 行內、$$...$$ 獨立一行；$ 沒成對會讓 GitHub 和網頁都顯示錯
        no_block = re.sub(r"\$\$.+?\$\$", "", body, flags=re.S)
        for i, line in enumerate(no_block.splitlines(), 1):
            if len(re.findall(r"(?<!\\)\$", line)) % 2:
                err(stem, f"公式的 $ 沒成對：{line.strip()[:40]}")

        for w in BANNED:
            if w in body:
                err(stem, f"含禁用字「{w}」")

    index = (ROOT / "index.md").read_text(encoding="utf-8") if (ROOT / "index.md").exists() else ""
    log = (ROOT / "log.md").read_text(encoding="utf-8") if (ROOT / "log.md").exists() else ""
    for stem, (_, typ, _, _) in pages.items():
        if f"[[{stem}]]" not in index:
            err("index.md", f"沒列出 {stem}")
        if typ == "source" and stem not in log:
            err("log.md", f"沒記錄來源 {stem}")

    for meta in ["me", "todo", "updates", "index"]:
        p = ROOT / f"{meta}.md"
        if p.exists():
            for l in LINK.findall(p.read_text(encoding="utf-8")):
                if l not in stems:
                    err(f"{meta}.md", f"連結 [[{l}]] 不存在")

    n = len(pages)
    if errors:
        print(f"知識庫檢查：{n} 頁，失敗 {len(errors)} 項")
        for e in errors:
            print("  ✗", e)
        sys.exit(1)
    print(f"知識庫檢查：{n} 頁，全部通過")


if __name__ == "__main__":
    main()
