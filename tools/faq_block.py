#!/usr/bin/env python3
"""
一次性工具：把「還想知道什麼？」問答區塊（HTML + FAQPage JSON-LD）寫進指定文章。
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
    ("付款要注意什麼？哪幾間只收現金？", [
        "文章裡有 2 間被 Google 評論提醒付款方式：",
        ("ul", [
            "necessary coffee roasters：有 5 則評論提醒只收現金。",
            "Coffee Immerse 沈浸咖啡：有 4 則評論提到只收現金或轉帳，沒有發票；評論說店旁邊就有 7-11 的 ATM。",
        ]),
        "以上是評論者的說法，不是店家公告。其他 5 間，這篇沒有整理付款方式。營業資訊會變，出發前記得看店家 IG。",
    ]),
    ("哪幾間有自家烘焙或手沖？", [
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
    ("哪幾間每天營業？哪幾天公休？", [
        "依 Google 地圖 <time datetime=\"2026-12-09\">2026-12-09</time> 的資料：",
        ("ul", [
            "每天營業：necessary coffee roasters、日淬 Sun Drip Coffee（WalkerLand 2024 寫日淬不定休）。",
            "週一公休：Riff Coffee Roasters、Coffee Immerse 沈浸咖啡、周室咖啡 Cafe Perima。",
            "週三、週四公休：言謝咖啡 Thank U Cafe。",
            "週六、週日公休：一芯廚房 IXiN Life。",
        ]),
        "想一次走好幾間，避開週一會比較好排。",
    ]),
    ("評分和評論數怎麼看？", [
        "每間店的星等和評論總數，是 Google Maps 顯示的數字。「Google 評論常提到的 3 件事」是另外整理的：取每間店「最新」排序、近一年內有文字的評論（2026-12-10 擷取，7 間共 283 則），用關鍵詞歸類，再統計每個主題被幾則評論提到。",
        "necessary 和 Coffee Immerse 評論很多，只抓到近 8 個月、近 7 個月最新的 60 則。一芯廚房近一年只有 1 則有字評論，樣本太少，沒有做近期分析。這篇不代表哪一間勝過哪一間，評論比例也只代表這批樣本。",
    ]),
    ("出發前還要確認什麼？", [
        "營業時間常常會改，尤其是小店。公休日是 2026 年 12 月 9 日查到的，出門前記得點進店家 IG 看最新公告。",
        "日淬沒有明顯招牌，店在邊間，找的時候留意一下。一芯廚房的資料比較舊。這兩間特別建議先確認。",
    ]),
]

def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))

def render_html(indent="        "):
    out = [f'{indent}<!-- FAQ:START -->',
           f'{indent}<section class="faq" aria-labelledby="faq-title">',
           f'{indent}  <h2 id="faq-title">還想知道什麼？</h2>',
           f'{indent}  <p class="faq-lead">點問題看答案。內容都來自上面整理的店家資料與 Google 評論。</p>',
           f'{indent}  <div class="faq-list">']
    for i, (q, blocks) in enumerate(FAQ, 1):
        out += [f'{indent}    <div class="faq-item">',
                f'{indent}      <h3 class="faq-q"><button class="faq-btn" type="button" id="faq-q{i}" aria-controls="faq-a{i}"><span>{html.escape(q)}</span><span class="faq-icon" aria-hidden="true"></span></button></h3>',
                f'{indent}      <div class="faq-panel" id="faq-a{i}" role="region" aria-labelledby="faq-q{i}"><div class="faq-panel-inner"><div class="faq-body">']
        for b in blocks:
            if isinstance(b, tuple):
                out.append(f'{indent}        <ul>')
                out += [f'{indent}          <li>{x}</li>' for x in b[1]]
                out.append(f'{indent}        </ul>')
            else:
                out.append(f'{indent}        <p>{b}</p>')
        out += [f'{indent}      </div></div></div>', f'{indent}    </div>']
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
