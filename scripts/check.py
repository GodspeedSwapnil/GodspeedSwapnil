"""Validate the README and every SVG. Exits non-zero if something would break on GitHub.

Usage: python scripts/check.py
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(r'<script|<foreignObject|<image|@import|@font-face|\bon\w+=|(?:href|src)=(?!"#)|url\((?!#)', re.I)
MAX_KB = 150


def main() -> int:
    problems = []
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    used = set(re.findall(r'(?:src|srcset)="\./([^"]+)"', readme))
    problems += [f"README points to a missing file: {p}" for p in sorted(used) if not (ROOT / p).is_file()]
    problems += ["README image without alt text" for tag in re.findall(r"<img[^>]*>", readme) if "alt=" not in tag]
    problems += [f"README uses unsupported markup: {t}" for t in re.findall(r"<(?:script|style|iframe|canvas)\b|\sstyle=", readme)]

    drawn = {p.relative_to(ROOT).as_posix(): p for p in (ROOT / "assets").rglob("*.svg")}
    problems += [f"Unused asset: {p}" for p in sorted(drawn.keys() - used)]
    for name, path in sorted(drawn.items()):
        source = path.read_text(encoding="utf-8")
        try:
            root = ET.fromstring(source)
        except ET.ParseError as e:
            problems.append(f"{name}: invalid XML ({e})")
            continue
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        if len(ids) != len(set(ids)):
            problems.append(f"{name}: duplicate ids")
        for ref in set(re.findall(r'(?:url\(|href=")#([^)"]+)', source)) - set(ids):
            problems.append(f"{name}: reference to unknown id {ref}")
        if m := FORBIDDEN.search(source):
            problems.append(f"{name}: not allowed in a README image: {m[0]}")
        if "prefers-reduced-motion" not in source:
            problems.append(f"{name}: ignores reduced-motion")
        if path.stat().st_size > MAX_KB * 1024:
            problems.append(f"{name}: larger than {MAX_KB} KB")
    for p in problems:
        print("FAIL", p)
    print(f"{len(drawn)} SVGs, {sum(p.stat().st_size for p in drawn.values()) / 1024:.0f} KB in total, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
