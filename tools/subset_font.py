#!/usr/bin/env python3
"""
重新產生網站用的粉圓子集字體（woff2）。

掃描 site/ 和 templates/ 裡的 HTML、CSS，收集用到的字，加上基本英數字，
用 fonttools 的 pyftsubset 從完整的 jf open 粉圓 2.1 裁出子集，
輸出到 site/assets/fonts/jf-openhuninn-2.1-subset.woff2。

需要 fonttools 和 brotli：
  python3 -m venv .venv && .venv/bin/pip install fonttools brotli
  .venv/bin/python tools/subset_font.py

完整字體預設位置：/workspace/coffee-social/fonts/jf-openhuninn-2.1.ttf
（來源：https://github.com/justfont/open-huninn-font ，SIL OFL 1.1）
可用 --source 指定別的路徑。
"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = Path("/workspace/coffee-social/fonts/jf-openhuninn-2.1.ttf")
OUT = ROOT / "site" / "assets" / "fonts" / "jf-openhuninn-2.1-subset.woff2"


def collect_chars() -> set[str]:
    chars: set[str] = set()
    files = list((ROOT / "site").rglob("*.html")) + list((ROOT / "site").rglob("*.css")) \
        + list((ROOT / "templates").rglob("*.html")) \
        + list((ROOT / "site" / "assets" / "js").rglob("*.js"))
    for f in files:
        t = f.read_text(encoding="utf-8")
        t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
        t = re.sub(r"<script.*?</script>", "", t, flags=re.S)
        if f.suffix == ".html":
            attrs = " ".join(re.findall(r'(?:alt|content|aria-label|title)="([^"]*)"', t))
            t = re.sub(r"<[^>]+>", " ", t) + " " + attrs
        chars |= set(html.unescape(t))
    return {c for c in chars if not c.isspace() and ord(c) > 31}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    args = ap.parse_args()
    if not args.source.exists():
        sys.exit(f"找不到完整字體：{args.source}")
    chars = collect_chars()
    txt = OUT.parent / ".subset-chars.txt"
    txt.write_text("".join(sorted(chars)), encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        sys.executable, "-m", "fontTools.subset", str(args.source),
        f"--text-file={txt}", "--unicodes=U+0020-007E",
        "--flavor=woff2", "--layout-features=*", f"--output-file={OUT}",
    ], check=True)
    txt.unlink()
    print(f"字數：{len(chars)}；輸出：{OUT.relative_to(ROOT)}（{OUT.stat().st_size/1024:.0f} KB）")


if __name__ == "__main__":
    main()
