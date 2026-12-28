#!/usr/bin/env python3
"""
更新文章列表與 sitemap（只用 Python 標準庫，不用安裝任何東西）。

做三件事：
  1. 掃描 site/blog/*/index.html，讀出每篇的標題、描述、日期、封面圖。
  2. 把文章卡片寫進：
       site/index.html       <!-- POSTS:LATEST:START --> ... <!-- POSTS:LATEST:END -->（最新 3 篇）
       site/blog/index.html  <!-- POSTS:ALL:START -->    ... <!-- POSTS:ALL:END -->（全部）
  3. 重新產生 site/sitemap.xml。
  3b. 把「延伸閱讀」寫進每篇文章的 <!-- RELATED:START --> ... <!-- RELATED:END -->：
      其他文章（最新優先，最多 RELATED_MAX 篇，不含自己）＋固定的「所有文章與咖啡指南」「關於 ROU Roasters」卡片。
      現在只有一篇文章，所以只會出現兩張固定卡片；之後新增文章，會自動出現在其他文章的延伸閱讀裡。
  4. 把 site/ 和 templates/ 裡的網站網址（canonical、og:url、og:image、JSON-LD、robots.txt 的 Sitemap）
     統一換成下面的 SITE_URL。

文章頁裡 <meta name="robots" content="noindex"> 的會被當成草稿，不列入列表和 sitemap。

用法（在專案根目錄）：
  python3 tools/build_index.py
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

# 網站網址只在這裡設定（結尾不要加斜線）。
# rouroasters.com 還沒買，目前先用 GitHub Pages 的網址 https://rouroasters.github.io。
# 買好網域後：把這裡改成 "https://rouroasters.com"，在專案根目錄跑 python3 tools/build_index.py，
# 再推上 GitHub，全站的 canonical、og、JSON-LD、sitemap、robots.txt 就會一起換掉。
SITE_URL = "https://rouroasters.github.io"

# 本站用過（或之後會用）的網址。換網址時，這些都會被換成上面的 SITE_URL。
KNOWN_SITE_URLS = [
    "https://rouroasters.com",
    "https://rouroasters.github.io",
]
LATEST_COUNT = 3
RELATED_MAX = 2   # 延伸閱讀最多放幾篇其他文章（另外固定有 2 張連結卡片）

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BLOG = SITE / "blog"

# 固定頁面：(路徑, 最後修改日)。改了這些頁面時，順手更新日期。
STATIC_PAGES = [
    ("/", "2026-12-10"),      # 填 None = 用最新文章的日期
    ("/blog/", "2026-12-10"),
    ("/about/", "2026-12-10"),
    ("/tools/cafe-decibel/", "2026-12-28"),
]


def rewrite_site_urls() -> None:
    """把 site/ 和 templates/ 裡其他本站網址換成 SITE_URL（只換網址本身，不動外部連結）。"""
    others = [u for u in KNOWN_SITE_URLS if u != SITE_URL]
    # 長的先換，避免 https://rouroasters.com 誤傷 https://rouroasters.com.tw 這類網址
    others.sort(key=len, reverse=True)
    patterns = [(re.compile(re.escape(u) + r"(?![\w.-])"), u) for u in others]
    changed = 0
    for base in (SITE, ROOT / "templates"):
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".html", ".txt", ".xml"}:
                continue
            doc = path.read_text(encoding="utf-8")
            new_doc = doc
            for pat, _ in patterns:
                new_doc = pat.sub(SITE_URL, new_doc)
            if new_doc != doc:
                path.write_text(new_doc, encoding="utf-8")
                changed += 1
                print(f"  已換網址 {path.relative_to(ROOT)}")
    print(f"  網站網址：{SITE_URL}（改了 {changed} 個檔案）")


def meta(doc: str, attr: str, name: str) -> str | None:
    """讀 <meta property="..."> 或 <meta name="...">，不管屬性先後順序。"""
    for tag in re.findall(r"<meta\b[^>]*>", doc, flags=re.I):
        if re.search(rf'\b{attr}\s*=\s*"{re.escape(name)}"', tag, flags=re.I):
            m = re.search(r'\bcontent\s*=\s*"([^"]*)"', tag, flags=re.I)
            if m:
                return html.unescape(m.group(1))
    return None


def load_posts() -> list[dict]:
    posts = []
    for page in sorted(BLOG.glob("*/index.html")):
        doc = page.read_text(encoding="utf-8")
        slug = page.parent.name
        robots = (meta(doc, "name", "robots") or "").lower()
        if "noindex" in robots:
            print(f"  略過草稿：{slug}")
            continue

        title = meta(doc, "property", "og:title")
        desc = meta(doc, "name", "description")
        published = meta(doc, "property", "article:published_time")
        modified = meta(doc, "property", "article:modified_time") or published
        image = meta(doc, "property", "og:image") or ""
        card_image = meta(doc, "name", "rou:card-image")  # 可選：指定卡片縮圖

        missing = [k for k, v in {"og:title": title, "description": desc,
                                  "article:published_time": published}.items() if not v]
        if missing:
            sys.exit(f"錯誤：{page.relative_to(ROOT)} 缺少 {', '.join(missing)}")

        if not card_image:
            card_image = image.replace(SITE_URL, "") if image.startswith(SITE_URL) else image

        posts.append({
            "slug": slug,
            "url": f"/blog/{slug}/",
            "title": title,
            "desc": desc,
            "date": published[:10],
            "modified": modified[:10],
            "image": card_image,
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def card(p: dict, indent: str, h: str) -> str:
    e = html.escape
    img = ""
    if p["image"]:
        img = (f'{indent}    <img src="{e(p["image"])}" alt="" width="1080" height="1350" '
               f'loading="lazy" decoding="async">\n')
    return (
        f'{indent}  <li class="post-card">\n'
        f'{img}'
        f'{indent}    <div class="body">\n'
        f'{indent}      <{h}><a href="{e(p["url"])}">{e(p["title"])}</a></{h}>\n'
        f'{indent}      <p class="meta"><time datetime="{p["date"]}">{p["date"]}</time></p>\n'
        f'{indent}      <p>{e(p["desc"])}</p>\n'
        f'{indent}    </div>\n'
        f'{indent}  </li>\n'
    )


def fill(path: Path, marker: str, posts: list[dict], h: str) -> None:
    doc = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"([ \t]*)<!-- POSTS:{marker}:START -->.*?<!-- POSTS:{marker}:END -->",
        flags=re.S,
    )
    m = pattern.search(doc)
    if not m:
        sys.exit(f"錯誤：{path.relative_to(ROOT)} 找不到 POSTS:{marker} 標記")
    indent = m.group(1)
    if posts:
        body = f'{indent}<ul class="post-list">\n' + "".join(card(p, indent, h) for p in posts) + f"{indent}</ul>\n"
    else:
        body = f'{indent}<p class="muted">文章準備中。</p>\n'
    block = (f"{indent}<!-- POSTS:{marker}:START -->\n"
             f"{indent}<!-- 這一段由 tools/build_index.py 產生，手動修改會被覆蓋 -->\n"
             f"{body}{indent}<!-- POSTS:{marker}:END -->")
    path.write_text(doc[:m.start()] + block + doc[m.end():], encoding="utf-8")
    print(f"  已更新 {path.relative_to(ROOT)}（{len(posts)} 篇）")


RELATED_FIXED = [
    ("/blog/", "所有文章與咖啡指南", "咖啡知識與咖啡廳整理，每篇都標了發布日期和查證來源。"),
    ("/about/", "關於 ROU Roasters", "品牌簡介，以及發現資料有誤時怎麼聯絡。"),
]


def related_block(current_slug: str, posts: list[dict], indent: str) -> str:
    e = html.escape
    others = [p for p in posts if p["slug"] != current_slug][:RELATED_MAX]
    cards = [(p["url"], p["title"], p["desc"]) for p in others] + RELATED_FIXED
    li = "".join(
        f'{indent}    <li class="related-card"><a href="{e(u)}"><strong>{e(t)}</strong><span>{e(d)}</span></a></li>\n'
        for u, t, d in cards
    )
    return (f'{indent}<!-- RELATED:START -->\n'
            f'{indent}<!-- 這一段由 tools/build_index.py 產生，手動修改會被覆蓋 -->\n'
            f'{indent}<section class="related" aria-labelledby="related-title">\n'
            f'{indent}  <h2 id="related-title">延伸閱讀</h2>\n'
            f'{indent}  <ul class="related-list">\n{li}{indent}  </ul>\n'
            f'{indent}</section>\n'
            f'{indent}<!-- RELATED:END -->')


def fill_related(posts: list[dict]) -> None:
    pattern = re.compile(r"([ \t]*)<!-- RELATED:START -->.*?<!-- RELATED:END -->", flags=re.S)
    for page in sorted(BLOG.glob("*/index.html")):
        doc = page.read_text(encoding="utf-8")
        m = pattern.search(doc)
        if not m:
            print(f"  提醒：{page.relative_to(ROOT)} 沒有 RELATED 標記，略過延伸閱讀")
            continue
        block = related_block(page.parent.name, posts, m.group(1))
        new_doc = doc[:m.start()] + block + doc[m.end():]
        if new_doc != doc:
            page.write_text(new_doc, encoding="utf-8")
        print(f"  已更新延伸閱讀 {page.relative_to(ROOT)}")


def sitemap(posts: list[dict]) -> None:
    newest = max((p["modified"] for p in posts), default="2026-12-09")
    rows = []
    for loc, lastmod in STATIC_PAGES:
        rows.append((SITE_URL + loc, lastmod or newest))
    for p in posts:
        rows.append((SITE_URL + p["url"], p["modified"]))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod in rows:
        xml.append(f"  <url>\n    <loc>{html.escape(loc)}</loc>\n    <lastmod>{lastmod}</lastmod>\n  </url>")
    xml.append("</urlset>\n")
    (SITE / "sitemap.xml").write_text("\n".join(xml), encoding="utf-8")
    print(f"  已更新 site/sitemap.xml（{len(rows)} 個網址）")


def main() -> None:
    print("統一網站網址…")
    rewrite_site_urls()
    print("掃描文章…")
    posts = load_posts()
    fill(SITE / "index.html", "LATEST", posts[:LATEST_COUNT], "h3")   # 首頁在 h2「最新文章」底下
    fill(BLOG / "index.html", "ALL", posts, "h2")                    # 列表頁在 h1 底下
    fill_related(posts)
    sitemap(posts)
    print("完成。")


if __name__ == "__main__":
    main()
