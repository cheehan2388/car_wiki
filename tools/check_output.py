"""產出檢查。失敗時以非 0 結束。用法：python3 tools/check_output.py [output/map.md]"""
import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
UNIT = re.compile(r"<!-- unit: (?P<id>[\w-]+) \| refs: (?P<refs>[^>]*?) -->")
LINK = re.compile(r"\[\[([^\]]+)\]\]")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")
ILLUSTRATIVE = re.compile(r"\{示意:[^}]*\}")
MAX_CHARS = 650  # 2026-11-27 由 520 放寬：學習路線單位要列五步，見 log #010

errors = []


def err(unit, msg):
    errors.append(f"[{unit}] {msg}")


def stems():
    return {p.stem: p for p in ROOT.rglob("*.md") if "tools" not in p.parts and ".git" not in p.parts}


def parse_units(text):
    matches = list(UNIT.finditer(text))
    units = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        refs = [r.strip() for r in m.group("refs").split(",") if r.strip()]
        units.append((m.group("id"), refs, text[m.end():end].strip()))
    return units


def numbers(text):
    return [float(n) for n in NUM.findall(text)]


def main():
    target = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "output/map.md")
    pages = stems()
    units = parse_units(target.read_text(encoding="utf-8"))
    if not units:
        print("產出檢查：找不到任何單位")
        sys.exit(1)
    terms = yaml.safe_load((ROOT / "tools/terms.yml").read_text(encoding="utf-8")) or {}
    order = [u[0] for u in units]

    for uid, refs, body in units:
        if not refs:
            err(uid, "沒有標出引用頁")
        for r in refs:
            if r not in pages:
                err(uid, f"引用頁 {r} 不存在")
        for l in set(LINK.findall(body)):
            if l not in refs:
                err(uid, f"內文連到 [[{l}]]，但 refs 沒列")
        plain = LINK.sub(lambda m: m.group(1), body)
        if len(plain) > MAX_CHARS:
            err(uid, f"{len(plain)} 字，超過 {MAX_CHARS}")

        # 數字可追溯：示意數字要明確標成 {示意:...} 才跳過
        checked = ILLUSTRATIVE.sub("", body)
        checked = LINK.sub("", checked)
        ref_text = "\n".join(pages[r].read_text(encoding="utf-8") for r in refs if r in pages)
        ref_nums = numbers(ref_text)
        for raw in NUM.findall(checked):
            n = float(raw)
            # 只做數值比對，不做字串比對（字串比對會讓 0.3 誤配到 0.33）
            ok = any(abs(n - x) < 1e-9 for x in ref_nums)
            if not ok and n.is_integer():
                ok = any(round(x) == n for x in ref_nums)
            if not ok:
                err(uid, f"數字 {raw} 在引用頁裡找不到")

    for term, home in terms.items():
        if home not in order:
            err("terms", f"術語「{term}」的解釋單位 {home} 不存在")
            continue
        home_body = units[order.index(home)][2]
        if term not in home_body:
            err(home, f"應該解釋「{term}」，但內文沒有出現")
        first = next((u[0] for u in units if term in u[2]), None)
        if first is not None and order.index(first) < order.index(home):
            err(first, f"「{term}」在解釋它的單位 {home} 之前就出現")

    if errors:
        print(f"產出檢查：{len(units)} 個單位，失敗 {len(errors)} 項")
        for e in errors:
            print("  ✗", e)
        sys.exit(1)
    print(f"產出檢查：{len(units)} 個單位，全部通過")


if __name__ == "__main__":
    main()
