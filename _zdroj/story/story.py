"""LUMERA Real Estate – Instagram/Facebook story (1080x1920) for a listing.

Usage: python3 story.py photo.jpg out.jpg "NA PREDAJ" "Trenčín – Formula" "3-izbový byt · 82,92 m²" "389 900 €" [focus_x]
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, 'fonts', n), s)
LOGO = os.path.join(HERE, '..', '..', 'logo.png')

NAVY = (0, 25, 57)
GOLD = (217, 174, 82)
WHITE = (247, 245, 240)
SOFT = (214, 221, 232)

NAME = 'Samuel Bucha'
PHONE = '0949 888 663'
WEB = 'lumera.sk'

W, H = 1080, 1920
PHOTO_H = 1300
M = 84  # side margin


def cover(im, w, h, fx=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - w) * fx)
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def make(photo, out, badge, title, sub, price, fx=0.5):
    c = Image.new('RGB', (W, H), NAVY)
    c.paste(cover(Image.open(photo).convert('RGB'), W, PHOTO_H, fx), (0, 0))

    # gradient: photo fades into navy
    g = Image.new('L', (1, H), 0)
    start, end = 760, PHOTO_H
    for y in range(H):
        t = 0 if y < start else min(1, (y - start) / (end - start))
        g.putpixel((0, y), int(255 * (t ** 1.4)))
    c.paste(Image.new('RGB', (W, H), NAVY), (0, 0), g.resize((W, H)))
    # light top shade so the logo reads on bright photos
    top = Image.new('L', (1, 360))
    for y in range(360):
        top.putpixel((0, y), int(120 * (1 - y / 360) ** 2))
    c.paste(Image.new('RGB', (W, 360), NAVY), (0, 0), top.resize((W, 360)))

    # logo top centre, with soft shadow
    lg = Image.open(LOGO).convert('RGBA')
    lw = 330
    lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
    lx, ly = (W - lw) // 2, 170
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    a = lg.split()[3].point(lambda v: int(v * 0.55))
    sh.paste((0, 10, 25, 255), (lx + 2, ly + 4), a)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    c = Image.alpha_composite(c.convert('RGBA'), sh)
    c.alpha_composite(lg, (lx, ly))
    c = c.convert('RGB')
    d = ImageDraw.Draw(c)

    # text block (kept above Instagram's bottom UI zone)
    fb = F('manrope-700.ttf', 30)
    ft = F('cormorant-garamond-600.ttf', 92)
    fs = F('manrope-500.ttf', 36)
    fp = F('cormorant-garamond-600.ttf', 84)
    fn = F('manrope-700.ttf', 34)
    fc = F('manrope-500.ttf', 32)

    y = 1080
    # badge
    bw = d.textlength(badge, font=fb) + 64
    d.rectangle((M, y, M + bw, y + 64), fill=NAVY)
    d.rectangle((M, y, M + 8, y + 64), fill=GOLD)
    d.text((M + 36, y + 32), badge, font=fb, fill=WHITE, anchor='lm')

    y = 1196
    ts = 92
    while d.textlength(title, font=ft) > W - 2 * M and ts > 56:
        ts -= 4; ft = F('cormorant-garamond-600.ttf', ts)
    d.text((M, y), title, font=ft, fill=WHITE, anchor='la')
    y += 118
    ss = 36
    while d.textlength(sub, font=fs) > W - 2 * M and ss > 26:
        ss -= 2; fs = F('manrope-500.ttf', ss)
    d.text((M, y), sub, font=fs, fill=SOFT, anchor='la')
    y += 76
    d.text((M, y), price, font=fp, fill=GOLD, anchor='la')
    y += 132
    d.rectangle((M, y, M + 120, y + 4), fill=GOLD)
    y += 38
    d.text((M, y), NAME, font=fn, fill=WHITE, anchor='la')
    y += 54
    d.text((M, y), 'Obhliadky: ' + PHONE, font=fc, fill=SOFT, anchor='la')
    y += 48
    d.text((M, y), WEB, font=fc, fill=GOLD, anchor='la')
    c.save(out, quality=93)


if __name__ == '__main__':
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], a[4], a[5], float(a[6]) if len(a) > 6 else 0.5)
