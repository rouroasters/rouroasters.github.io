#!/usr/bin/env python3
"""
一次性工具：把文末「出發前的小提醒」問答區塊（3 題，<details> 收合）（HTML + FAQPage JSON-LD）寫進指定文章。
問答內容只寫在這個檔案的 FAQ 裡，HTML 和 JSON-LD 都從同一份資料產生，兩邊文字一定一致。
每個答案的每個事實，都要能在該文章本文裡找到。

用法：python3 tools/faq_block.py site/blog/<slug>/index.html
（會取代文章裡 <!-- FAQ:START --> ... <!-- FAQ:END --> 與 <!-- FAQ-JSONLD:START --> ... <!-- FAQ-JSONLD:END -->；
  找不到標記時，區塊放在「分享這篇文章」前、JSON-LD 放在 </head> 前。）
"""
import html, json, re, sys
from pathlib import Path

# 每題：(問題, [段落或清單])；清單用 ("ul", [項目…])；文字可含 <strong>、<time>，JSON-LD 會去掉標籤。
FAQ = [
    ("哪些店家只收現金？", [
        "necessary coffee roasters：有 5 則 Google 評論提醒只收現金。",
        "Coffee Immerse 沈浸咖啡：有 4 則 Google 評論提到只收現金或轉帳。",
        "以上是評論者的說法，不是店家公告。其他 5 間，這篇沒有整理付款方式。",
    ]),
    ("哪些店有自家烘焙或手沖？", [
        "自家烘焙：Riff Coffee Roasters、necessary coffee roasters、言謝咖啡 Thank U Cafe。日淬 Sun Drip Coffee 的豆子是跟鬧蟬烘豆工作室合作的。",
        "手沖：",
        ("ul", [
            "Coffee Immerse 沈浸咖啡：每天都有一支「今日手沖」。",
            "一芯廚房 IXiN Life：店主自己手沖，有幾款豆子可以選。",
            "周室咖啡 Cafe Perima：主打手沖。",
            "necessary coffee roasters：自家烘豆，可選豆手沖。",
            "Riff、言謝、日淬：Google 評論裡也有人提到手沖。",
        ]),
    ]),
    ("哪幾天適合安排咖啡散步？／各店公休日？", [
        "依 Google 地圖 <time datetime=\"2026-12-09\">2026-12-09</time> 的資料：",
        ("ul", [
            "每天營業：necessary coffee roasters、日淬 Sun Drip Coffee（WalkerLand 2024 寫日淬不定休）。",
            "週一公休：Riff Coffee Roasters、Coffee Immerse 沈浸咖啡、周室咖啡 Cafe Perima。",
            "週三、週四公休：言謝咖啡 Thank U Cafe。",
            "週六、週日公休：一芯廚房 IXiN Life。",
        ]),
        "週一休的比較多，想一次走好幾間，避開週一會比較好排。",
    ]),
]

def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def render_html(indent="        "):
    """純 <details>／<summary>，預設收合；不需要 JS，內容留在 HTML 裡，搜尋引擎讀得到。"""
    out = [f'{indent}<!-- FAQ:START -->',
           f'{indent}<section class="faq" aria-labelledby="faq-title">',
           f'{indent}  <h2 id="faq-title">出發前的小提醒</h2>',
           f'{indent}  <div class="faq-list">']
    for q, blocks in FAQ:
        out += [f'{indent}    <details class="faq-item">',
                f'{indent}      <summary class="faq-q">{html.escape(q)}</summary>',
                f'{indent}      <div class="faq-body">']
        for b in blocks:
            if isinstance(b, tuple):
                out.append(f'{indent}        <ul>')
                out += [f'{indent}          <li>{x}</li>' for x in b[1]]
                out.append(f'{indent}        </ul>')
            else:
                out.append(f'{indent}        <p>{b}</p>')
        out += [f'{indent}      </div>', f'{indent}    </details>']
    out += [f'{indent}  </div>', f'{indent}</section>', f'{indent}<!-- FAQ:END -->']
    return "\n".join(out)

def render_jsonld():
    ents = []
    for q, blocks in FAQ:
        parts = []
        for b in blocks:
            parts += [plain(x) for x in b[1]] if isinstance(b, tuple) else [plain(b)]
        ents.append({"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": " ".join(parts)}})
    data = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "zh-Hant-TW", "mainEntity": ents}
    body = json.dumps(data, ensure_ascii=False, indent=2)
    body = "\n".join("  " + l for l in body.splitlines())
    return ('  <!-- FAQ-JSONLD:START -->\n  <script type="application/ld+json">\n' + body +
            '\n  </script>\n  <!-- FAQ-JSONLD:END -->')

def main():
    path = Path(sys.argv[1]); doc = path.read_text(encoding="utf-8")
    h, j = render_html(), render_jsonld()
    pat = lambda n: re.compile(rf"[ \t]*<!-- {n}:START -->.*?<!-- {n}:END -->", re.S)
    if pat("FAQ").search(doc):
        doc = pat("FAQ").sub(lambda m: h, doc, count=1)
    else:
        i = doc.index('        <section class="share" ')
        doc = doc[:i] + h + "\n\n" + doc[i:]
    if pat("FAQ-JSONLD").search(doc):
        doc = pat("FAQ-JSONLD").sub(lambda m: j, doc, count=1)
    else:
        i = doc.index("</head>")
        doc = doc[:i] + j + "\n" + doc[i:]
    path.write_text(doc, encoding="utf-8")
    print("已寫入", path)

if __name__ == "__main__":
    main()
