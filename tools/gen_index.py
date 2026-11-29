"""自動產生 index.md（目錄漏列是機械性錯誤，所以改成自動產生）。"""
import pathlib
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDERS = [("guides", "導覽"), ("lessons", "學習頁"), ("sources", "來源"), ("models", "模型"), ("concepts", "概念"), ("directions", "方向")]


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    return yaml.safe_load(text.split("---", 2)[1]) or {}


def main():
    lines = ["---", "title: 目錄", "type: meta", "---", "", "# 目錄", "",
             "核心問題：車輛動力學的各個領域，各自在回答什麼問題？哪一個最適合我深入？", "",
             "入口：[[map]]（方向地圖）、[[me]]（學習者程度）、[[todo]]（待辦）", ""]
    for folder, label in FOLDERS:
        lines.append(f"## {label}")
        lines.append("")
        if not (ROOT / folder).is_dir():
            continue
        for p in sorted((ROOT / folder).glob("*.md")):
            fm = frontmatter(p)
            extra = f"（{fm.get('read')}）" if folder == "sources" else ""
            lines.append(f"- [[{p.stem}]] {fm.get('title', '')}{extra}")
        lines.append("")
    (ROOT / "index.md").write_text("\n".join(lines), encoding="utf-8")
    print("index.md 已重新產生")


if __name__ == "__main__":
    main()
