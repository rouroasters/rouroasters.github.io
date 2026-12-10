# 產生「分享這篇文章」區塊的 HTML（底部完整版 / 頂部精簡版），方便之後每篇文章都放。
# 用法：python3 tools/share_snippet.py --title "標題" --url "https://rouroasters.github.io/blog/slug/" [--story-image ./story-share.jpg] [--ig-post-url https://www.instagram.com/p/xxxx/]
# --story-image：該文章的 9:16 限動分享圖（相對文章頁的路徑）。
# --ig-post-url：這篇文章對應的 @rouroasters IG 貼文網址；有填時 IG 按鈕變成外連「IG 轉發限動」，留空時走限動圖分享／Modal。
import argparse, html, json, re, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_footer = (ROOT / 'site/index.html').read_text(encoding='utf-8')

def footer_icon(key):
    m = re.search(r'<a href="https://www\.' + key + r'[^"]*"[^>]*>(<svg.*?</svg>)</a>', _footer, re.S)
    return re.sub(r'width="\d+" height="\d+"', 'width="18" height="18"', m.group(1))

LINE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 3C6.48 3 2 6.64 2 11.13c0 4.02 3.56 7.39 8.37 8.03.33.07.77.22.88.5.1.26.07.66.03.92l-.14.86c-.04.25-.2.99.87.54 1.07-.45 5.76-3.39 7.86-5.81C21.32 14.62 22 12.95 22 11.13 22 6.64 17.52 3 12 3Z"/></svg>'
LINK = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'
MORE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>'
Q = lambda s: urllib.parse.quote(s, safe='')

def block(title, url, compact=False, pad='        ', story_image=None, ig_post_url=''):
    line = 'https://line.me/R/share?text=' + Q(f'{title}\n{url}\nvia @rouroasters')
    threads = 'https://www.threads.net/intent/post?text=' + Q(f'{title}\n@rouroasters\n{url}')
    fb = 'https://www.facebook.com/sharer/sharer.php?u=' + Q(url)
    cls = 'share share--compact' if compact else 'share'
    label = f'\n{pad}  <span class="share-label-inline" id="share-top-title">分享</span>' if compact else f'\n{pad}  <h2 id="share-title">分享這篇文章</h2>'
    aria = 'aria-labelledby="share-top-title"' if compact else 'aria-labelledby="share-title"'
    tag = 'div' if compact else 'section'
    attrs = f'data-share-title="{html.escape(title, quote=True)}" data-share-url="{html.escape(url, quote=True)}"'
    if story_image:
        attrs += f' data-story-image="{html.escape(story_image, quote=True)}"'
    attrs += f' data-ig-post-url="{html.escape(ig_post_url, quote=True)}"'
    items = [
        f'<a class="share-btn" href="{line}" target="_blank" rel="noopener" data-share="line">{LINE}<span>LINE</span></a>',
        f'<a class="share-btn" href="{threads}" target="_blank" rel="noopener" data-share="threads">{footer_icon("threads")}<span>Threads</span></a>',
        f'<a class="share-btn" href="{fb}" target="_blank" rel="noopener" data-share="facebook">{footer_icon("facebook")}<span>Facebook</span></a>',
        (f'<a class="share-btn" href="{html.escape(ig_post_url, quote=True)}" target="_blank" rel="noopener" data-share="ig-post">{footer_icon("instagram")}<span>IG 轉發限動</span></a>'
         if ig_post_url else
         f'<button class="share-btn" type="button" data-share="ig" hidden>{footer_icon("instagram")}<span class="share-label">IG 限動分享</span></button>'),
        f'<button class="share-btn" type="button" data-share="copy" hidden>{LINK}<span class="share-label">複製連結</span></button>',
        f'<button class="share-btn" type="button" data-share="native" hidden>{MORE}<span>更多分享</span></button>',
    ]
    lis = f'\n{pad}    '.join(f'<li>{i}</li>' for i in items)
    hint = (f'\n{pad}  <p class="share-hint">分享時會附上 <span class="nowrap">@rouroasters</span>，歡迎 tag 我們。</p>'
            f'\n{pad}  <p class="share-ig-note">「IG 限動分享」會準備一張 9:16 限動圖，並複製標題、連結和 <span class="nowrap">@rouroasters</span>，可以直接貼到 IG 限動或貼文。</p>'
            f'\n{pad}  <p class="share-fallback" hidden>無法自動複製，請手動複製這個連結：<a href="{url}">{url}</a></p>') if not compact else ''
    status = f'\n{pad}  <p class="share-status" role="status" aria-live="polite"></p>' if not compact else f'\n{pad}  <p class="share-status visually-hidden" role="status" aria-live="polite"></p>'
    return (f'{pad}<{tag} class="{cls}" {attrs} {aria}>{label}\n'
            f'{pad}  <ul class="share-list">\n{pad}    {lis}\n{pad}  </ul>{hint}{status}\n{pad}</{tag}>')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--title', required=True); ap.add_argument('--url', required=True)
    ap.add_argument('--compact', action='store_true')
    ap.add_argument('--story-image'); ap.add_argument('--ig-post-url', default='')
    a = ap.parse_args(); print(block(a.title, a.url, a.compact, story_image=a.story_image, ig_post_url=a.ig_post_url))
