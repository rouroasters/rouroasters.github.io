#!/usr/bin/env python3
"""產生文章的 9:16 IG 限動分享圖（1080×1920）。
用法：python3 tools/build_story_share.py
輸出：site/blog/taipei-liuzhangli-xinyi-anhe-cafe-map/story-share.jpg
      /workspace/coffee-social/site/v1-shots/story-share-preview.png
版面：米白底 → ROU logo → 深底封面地圖（圓角卡片）→ 文章標題 → 小字副標 → 細線 → @rouroasters / 網址
底部 260px 是 IG 限動連結貼紙的安全區，不放重要文字。
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / 'site/blog/taipei-liuzhangli-xinyi-anhe-cafe-map'
FONT = '/workspace/coffee-social/fonts/jf-openhuninn-2.1.ttf'
LOGO = '/workspace/coffee-social/week1/logo_cut.png'
COVER = ART / 'map-cover.jpg'

W, H = 1080, 1920
BG = (0xFA, 0xF6, 0xF0)
INK = (0x3A, 0x33, 0x30)
INK_SOFT = (0x6B, 0x61, 0x5B)
BLUE = (0x5D, 0x6F, 0x88)
LINE = (0xE6, 0xD9, 0xC3)
SAFE_BOTTOM = 260          # 底部連結貼紙安全區

TITLE = ['台北咖啡廳指南', '六張犁、信義安和', '7 間值得收藏的咖啡廳']
SUB = ['從近一年 280 多則 Google Maps 評論中整理', '每家店的招牌品項、空間特色與營業資訊']

def font(size):
    return ImageFont.truetype(FONT, size)

def rounded(im, r):
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    out = im.convert('RGBA'); out.putalpha(mask)
    return out

def center_text(d, y, text, f, fill):
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    d.text(((W - (r - l)) / 2 - l, y - t), text, font=f, fill=fill)
    return b - t

def build():
    canvas = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(canvas)

    # logo
    logo = Image.open(LOGO).convert('RGBA')
    lw = 230; lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    y = 84
    canvas.paste(logo, ((W - lw) // 2, y), logo)
    y += lh + 36

    # cover card
    cover = Image.open(COVER).convert('RGB')
    cw = 600; ch = round(cover.height * cw / cover.width)
    cover = cover.resize((cw, ch), Image.LANCZOS)
    cx = (W - cw) // 2
    # soft shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([cx, y + 14, cx + cw, y + ch + 14], 36, fill=(90, 70, 50, 55))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    canvas.paste(sh, (0, 0), sh)
    card = rounded(cover, 36)
    canvas.paste(card, (cx, y), card)
    ImageDraw.Draw(canvas).rounded_rectangle([cx, y, cx + cw - 1, y + ch - 1], 36, outline=(0xE6, 0xD9, 0xC3), width=3)
    y += ch + 52

    # title
    ft = font(66)
    for i, line in enumerate(TITLE):
        h = center_text(d, y, line, ft, INK)
        y += 92
    y += 14

    # subtitle
    fs = font(36)
    for line in SUB:
        center_text(d, y, line, fs, INK_SOFT)
        y += 54

    # divider + handle
    y += 18
    d.line([(W / 2 - 70, y), (W / 2 + 70, y)], fill=LINE, width=3)
    y += 34
    fh = font(34)
    center_text(d, y, '@rouroasters', fh, BLUE)
    y += 50
    center_text(d, y, 'rouroasters.github.io', font(30), BLUE)
    end = y + 40
    assert end <= H - SAFE_BOTTOM, f'內容進入底部安全區：{end} > {H - SAFE_BOTTOM}'
    return canvas

if __name__ == '__main__':
    im = build()
    im.save(ART / 'story-share.jpg', quality=90, optimize=True, progressive=True)
    im.save('/workspace/coffee-social/site/v1-shots/story-share-preview.png')
    print('ok', im.size)
