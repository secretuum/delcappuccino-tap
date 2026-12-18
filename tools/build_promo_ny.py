#!/usr/bin/env python3
"""Pictures of the New Year sets (owner 18.12.2026): one festive table per set — the card picture of the site and the ad posters.

The owner's look (18.12): a dark red velvet table with fir branches and a bow (our
AI background, img/promo/src/fon-*.jpg), every dish of the set cut out of OUR photo as it is (img/promo/cut/<id>.webp,
tools/cut_promo_ny.py — no repainting, so counts and shapes stay true) and laid out on it with a soft contact shadow; each
dish labelled with its name and amount and a thin leader line; the title «Жаңа жылдық сет» over «Новогодний сет №N»; the
price on a cream plate; a «в подарок» badge by the cake; a small visible «Изображения созданы ИИ» (Kazakhstan AI law, art.
21) and the XMP «made by AI» mark in every file. All texts and positions come from tools/promo_ny.json; text in Onest
(assets/fonts, the four subsets picked per character).

Formats: «site» 1080×1440 (3:4, the whole background) — the slides of the New Year block of the site
(img/promo/ny-set<n>.<hash>.webp 540×720 and -2x 1080×1440, ≤ 150 KB, names written back into promo_ny.json «built»; the
bottom band stays clear for the order button, the top for the story bars); «4x5» 1080×1350 — the feed poster; «9x16»
1080×1920 — the stories poster. Layout positions are fractions of the «stage» (the free middle of the background between the
title and the price) and dish widths are scaled per format, so one layout serves all three.

Run from the repo root (Pillow only):
    python3 tools/build_promo_ny.py                    # site card pictures → img/promo/, promo_ny.json «built»
    python3 tools/build_promo_ny.py --preview DIR      # + JPEG previews of the card pictures (outside the repo)
    python3 tools/build_promo_ny.py --poster DIR       # ad posters, JPEG q90 with XMP, 4x5 and 9x16 per set (outside the repo)
then python3 tools/seo_jsonld.py and python3 tools/sw_version.py. Old card pictures the data no longer names are listed (git rm).
"""
import argparse
import glob
import hashlib
import io
import json
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import xmp_ai  # noqa: E402

DATA = os.path.join(ROOT, 'tools', 'promo_ny.json')
OUT = 'img/promo'
CUT = 'img/promo/cut'
LIMIT = 150 * 1024
Q = 82
LANGS = ('ru', 'kk', 'en')
# format: canvas, background (crop top, crop bottom in source px), title y, stage (y0, y1), price plate centre y, foot y,
# scale of the dishes (the tall stories frame has more room)
FORMATS = {
    # the site picture (promo-ny-hero-1812, owner 18.12: the block is one picture with one button over its bottom, like the
    # hero): the whole 3:4 background; the band under «Изображения созданы ИИ» (y > 1225) stays clear for the button,
    # the top 60 px (the bow) for the story bars. 'clear' — y from which nothing but the background is drawn (checked)
    'site': {'size': (1080, 1440), 'bg': 'img/promo/src/fon-3x4.jpg', 'crop': (0, 0), 'title': 186, 'stage': (316, 1070),
             'scale': 0.9, 'price': 1122, 'foot': 1186, 'clear': 1225},
    '4x5': {'size': (1080, 1350), 'bg': 'img/promo/src/fon-3x4.jpg', 'crop': (30, 114), 'title': 214, 'stage': (340, 1180),
            'price': 1222, 'foot': 1318},
    '9x16': {'size': (1080, 1920), 'bg': 'img/promo/src/fon-9x16.jpg', 'crop': (0, 0), 'title': 300, 'stage': (540, 1590), 'scale': 1.22,
             'price': 1712, 'foot': 1872},
}
CREAM = (255, 244, 226)
GOLD = (245, 200, 66)          # --c-highlight
INK = (58, 6, 9)
FONTS_CSS = os.path.join(ROOT, 'assets', 'fonts', 'fonts.css')


def load(path=DATA):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(data, path=DATA):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def problems(data):
    """what stops publishing: a set without a price or items, an item without a name, amount, photo or place"""
    out = []
    items = data.get('items') or {}
    for k in ('title', 'order'):
        for l in LANGS:
            if not (data.get(k) or {}).get(l):
                out.append('%s.%s is empty' % (k, l))
    if not data.get('branches'):
        out.append('branches: empty list')
    if not data.get('sets'):
        out.append('no sets')
    for s in data.get('sets') or []:
        n = s.get('n')
        if not isinstance(s.get('price'), int) or s['price'] <= 0:
            out.append('set %s: no price' % n)
        if not s.get('items'):
            out.append('set %s: no items' % n)
        for l in LANGS:
            if not (s.get('by') or {}).get(l):
                out.append('set %s: by.%s is empty' % (n, l))
        for it in s.get('items') or []:
            d = items.get(it.get('id'))
            if not d:
                out.append('set %s: unknown item %r' % (n, it.get('id')))
                continue
            for l in LANGS:
                if not d.get(l):
                    out.append('item %s: no %s name' % (it['id'], l))
            if not d.get('photo'):
                out.append('item %s: no photo' % it['id'])
            if not isinstance(it.get('qty'), int) or it['qty'] <= 0 or it.get('unit') not in (data.get('units') or {}):
                out.append('set %s: %s has no amount' % (n, it['id']))
            at, lab = it.get('at'), it.get('label')
            if not (isinstance(at, list) and len(at) == 3) or not (lab is None or (isinstance(lab, list) and len(lab) == 3
                                                                                  and lab[2] in ('l', 'r', 'c'))):
                out.append('set %s: %s has no place (at: [cx, cy, w], label: null or [x, y, l|r|c])' % (n, it['id']))
        if not sum(1 for it in s.get('items') or [] if it.get('gift')):
            out.append('set %s: no gift item' % n)
    return out


def qty(data, it, lang='ru'):
    w = data['units'][it['unit']][lang]
    if isinstance(w, list):
        w = w[1 if it['qty'] > 1 else 0]
    return '%d %s' % (it['qty'], w)


def price_text(p):
    return re.sub(r'\B(?=(\d{3})+$)', ' ', str(p)) + ' ₸'


# ── text in Onest: the four subset files of assets/fonts, picked per character by their unicode-range ──
_RANGES = None
_FONTS = {}


def ranges():
    global _RANGES
    if _RANGES is None:
        _RANGES = []
        css = open(FONTS_CSS, encoding='utf-8').read()
        for src, rng in re.findall(r"src:url\(([^)]+)\)[^;]*;unicode-range:([^}]+)\}", css):
            spans = []
            for part in rng.split(','):
                a, _, b = part.strip()[2:].partition('-')
                spans.append((int(a, 16), int(b or a, 16)))
            _RANGES.append((os.path.join(ROOT, src), spans))
    return _RANGES


def font_for(ch, size, weight):
    c = ord(ch)
    path = next((p for p, spans in ranges() if any(a <= c <= b for a, b in spans)), ranges()[-1][0])
    key = (path, size, weight)
    if key not in _FONTS:
        f = ImageFont.truetype(path, size)
        f.set_variation_by_axes([weight])
        _FONTS[key] = f
    return _FONTS[key]


def runs(text, size, weight):
    out = []
    for ch in text:
        f = font_for(ch, size, weight)
        if out and out[-1][0] is f:
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


def text_w(text, size, weight, track=0):
    return sum(f.getlength(t) for f, t in runs(text, size, weight)) + track * max(len(text) - 1, 0)


def draw_text(img, xy, text, size, weight=500, fill=CREAM, anchor='l', track=0, shadow=True):
    """text with its baseline-free top at xy[1]; anchor l / c / r on x; a soft dark shadow under it on the velvet"""
    w = text_w(text, size, weight, track)
    x = xy[0] - (w / 2 if anchor == 'c' else w if anchor == 'r' else 0)
    y = xy[1]
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = x
    for f, t in runs(text, size, weight):
        if track:
            for ch in t:
                d.text((cx, y), ch, font=f, fill=fill)
                cx += f.getlength(ch) + track
        else:
            d.text((cx, y), t, font=f, fill=fill)
            cx += f.getlength(t)
    if shadow:
        sh = Image.new('RGBA', img.size, (20, 0, 2, 0))
        sh.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(max(2, size // 9))).point(lambda v: min(255, int(v * 0.9))))
        img.alpha_composite(sh, (0, 2))
    img.alpha_composite(layer)
    return w


# ── the table ──
def background(fmt):
    F = FORMATS[fmt]
    im = Image.open(os.path.join(ROOT, F['bg'])).convert('RGB')
    t, b = F['crop']
    W, H = F['size']
    im = im.crop((0, t, im.width, im.height - b))
    want = W / H
    if im.width / im.height > want:                        # wider: cut the sides
        nw = round(im.height * want)
        im = im.crop(((im.width - nw) // 2, 0, (im.width - nw) // 2 + nw, im.height))
    else:                                                  # taller: cut top and bottom evenly
        nh = round(im.width / want)
        im = im.crop((0, (im.height - nh) // 2, im.width, (im.height - nh) // 2 + nh))
    return im.resize((W, H), Image.LANCZOS).convert('RGBA')


def stage_xy(fmt, x, y):
    F = FORMATS[fmt]
    y0, y1 = F['stage']
    return x * F['size'][0], y0 + y * (y1 - y0)


def place(data, fmt, it):
    """(dish image, its box) for item it of a set: width at[2] of the canvas, centre at[0], at[1] of the stage"""
    W = FORMATS[fmt]['size'][0]
    cut = Image.open(os.path.join(ROOT, CUT, '%s.webp' % it['id'])).convert('RGBA')
    w = round(it['at'][2] * W * FORMATS[fmt].get('scale', 1))
    h = round(cut.height * w / cut.width)
    cx, cy = stage_xy(fmt, it['at'][0], it['at'][1])
    return cut.resize((w, h), Image.LANCZOS), (round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2))


def contact_shadow(img, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    layer = Image.new('L', img.size, 0)
    rx, ry = w * 0.44, max(10, h * 0.16)
    cx, cy = (x0 + x1) / 2 + w * 0.03, y1 - ry * 0.9
    ImageDraw.Draw(layer).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=150)
    layer = layer.filter(ImageFilter.GaussianBlur(ry * 0.9))
    sh = Image.new('RGBA', img.size, (18, 0, 3, 0))
    sh.putalpha(layer)
    img.alpha_composite(sh)


def leader(img, a, b):
    """thin cream line from the label (a) to the dish (b), a small dot at the dish end"""
    d = ImageDraw.Draw(img)
    d.line([a, b], fill=CREAM + (200,), width=2)
    r = 5
    d.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=CREAM + (235,))


def pill(img, centre, text, size, weight, bg, fg, pad=(22, 10)):
    w = text_w(text, size, weight)
    h = size * 1.25 + pad[1] * 2
    x0, y0 = centre[0] - w / 2 - pad[0], centre[1] - h / 2
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sh = Image.new('L', img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 6, x0 + w + 2 * pad[0], y0 + h + 6), h / 2, fill=110)
    s = Image.new('RGBA', img.size, (18, 0, 3, 0))
    s.putalpha(sh.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(s)
    ImageDraw.Draw(layer).rounded_rectangle((x0, y0, x0 + w + 2 * pad[0], y0 + h), h / 2, fill=bg)
    img.alpha_composite(layer)
    draw_text(img, (centre[0], y0 + pad[1] + size * 0.02), text, size, weight, fg, 'c', shadow=False)
    return (x0, y0, x0 + w + 2 * pad[0], y0 + h)


def sticker(img, centre, text):
    """the gift badge: a gold pill tilted like the app sticker (−4°)"""
    size = 28
    w = text_w(text, size, 600) + 40
    h = size * 1.25 + 20
    layer = Image.new('RGBA', (int(w) + 40, int(h) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), h / 2, fill=GOLD + (255,))
    draw_text(layer, (20 + w / 2, 20 + 10), text, size, 600, INK + (255,), 'c', shadow=False)
    layer = layer.rotate(4, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', layer.size, (18, 0, 3, 0))
    sh.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5)))
    pos = (int(centre[0] - layer.width / 2), int(centre[1] - layer.height / 2))
    img.alpha_composite(sh, (pos[0], pos[1] + 5))
    img.alpha_composite(layer, pos)
    return (pos[0] + 14, pos[1] + 14, pos[0] + layer.width - 14, pos[1] + layer.height - 14)


def opaque(im, box):
    """the box of the visible dish (alpha > 60) on the canvas — labels go under it, not under the cut-out margin"""
    b = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox() or (0, 0, im.width, im.height)
    return (box[0] + b[0], box[1] + b[1], box[0] + b[2], box[1] + b[3])


def hit(a, b, gap=0):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def compose(data, s, fmt, lang='ru', url=False, check=None):
    """the picture of set s in format fmt; layout problems (text over a dish or over other text, text off the table)
    are added to check (a list) when given"""
    F = FORMATS[fmt]
    W, H = F['size']
    img = background(fmt)
    T = data['poster'][lang]
    warn = check if check is not None else []
    # title under the bow
    draw_text(img, (W / 2, F['title']), data['title']['kk'].upper(), 30, 500, GOLD, 'c', track=6)
    draw_text(img, (W / 2, F['title'] + 46), '%s №%d' % (data['title'][lang], s['n']), 66, 600, CREAM, 'c')
    title_bottom = F['title'] + 46 + 80
    # dishes back to front, a mask of all of them for the checks
    placed = []
    dishes = Image.new('L', img.size, 0)
    for it in sorted(s['items'], key=lambda x: x['at'][1]):
        im, box = place(data, fmt, it)
        contact_shadow(img, box)
        img.alpha_composite(im, box[:2])
        dishes.paste(im.getchannel('A'), box[:2], im.getchannel('A'))
        placed.append((it, box, opaque(im, box)))
    # price plate
    plate = pill(img, (W / 2, F['price']), '%s %s' % (T['price'], price_text(s['price'])), 44, 600, CREAM + (255,), INK, pad=(36, 16))
    # labels: name (wrapped after the first word when long) and amount; by default centred right under the visible dish,
    # or at label [x, y, l|r|c] (stage fractions) with a thin leader line to the dish; the gift — a gold sticker on it
    rects = []
    for it, box, ob in placed:
        name, q = data['items'][it['id']][lang], qty(data, it, lang)
        lines = [name] if text_w(name, 32, 600) <= 0.30 * W or ' ' not in name else name.split(' ', 1)
        if it.get('label'):
            lx, ly = stage_xy(fmt, it['label'][0], it['label'][1])
            al = it['label'][2]
        else:
            lx, ly, al = (ob[0] + ob[2]) / 2, ob[3] + 4, 'c'
        tw = 0
        for i, line in enumerate(lines):
            tw = max(tw, draw_text(img, (lx, ly + 38 * i), line, 32, 600, CREAM, al))
        tw = max(tw, draw_text(img, (lx, ly + 38 * len(lines) + 2), q, 28, 500, GOLD, al))
        th = 38 * len(lines) + 36
        x0 = lx - (tw / 2 if al == 'c' else tw if al == 'r' else 0)
        rect = (x0, ly + 4, x0 + tw, ly + th)
        rects.append((it['id'], rect))
        if it.get('label'):
            cx, cy = (ob[0] + ob[2]) / 2, (ob[1] + ob[3]) / 2
            ax, ay = min(max(cx, x0 - 10), x0 + tw + 10), min(max(cy, ly + 8), ly + th - 4)
            dx, dy = cx - ax, cy - ay
            dist = math.hypot(dx, dy) or 1
            reach = 0.62 * min(ob[2] - ob[0], ob[3] - ob[1]) / 2
            if dist > reach + 24:
                leader(img, (ax, ay), (cx - dx / dist * reach, cy - dy / dist * reach))
        if it.get('gift'):
            bx, by = it.get('badge') or (0.12, 0.2)
            rects.append(('badge', sticker(img, (ob[0] + (ob[2] - ob[0]) * bx, ob[1] + (ob[3] - ob[1]) * by), T['gift'])))
    # checks: text over text, text over a dish, anything under the title or the price plate, off the canvas
    for i, (a, ra) in enumerate(rects):
        for b, rb in rects[i + 1:]:
            if hit(ra, rb, 6):
                warn.append('%s %s: text of %s and %s overlap' % (fmt, lang, a, b))
        if a != 'badge':
            crop = dishes.crop(tuple(int(v) for v in ra)).point(lambda v: 255 if v > 128 else 0)
            area = max(1, crop.width * crop.height)
            if crop.histogram()[255] / area > 0.03:
                warn.append('%s %s: label of %s lies on a dish' % (fmt, lang, a))
        if ra[0] < 16 or ra[2] > W - 16 or ra[3] > plate[1] - 6 or ra[1] < title_bottom:
            warn.append('%s %s: text of %s leaves the table' % (fmt, lang, a))
    for it, box, ob in placed:
        if ob[1] < title_bottom - 10 or ob[3] > plate[1] - 4:
            warn.append('%s %s: dish %s runs into the title or the price' % (fmt, lang, it['id']))
    if F.get('clear') and (plate[3] > F['clear'] or F['foot'] + 30 > F['clear']):
        warn.append('%s %s: the price or the AI note runs into the band of the button' % (fmt, lang))
    # foot: the AI line (and the site on posters)
    foot = T['ai'] + ('  ·  tap.delcappuccino.kz' if url else '')
    draw_text(img, (W / 2, F['foot']), foot, 22, 400, CREAM + (190,), 'c')
    return img.convert('RGB')


def webp(im, q=Q, limit=LIMIT):
    while True:
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=q, method=6, xmp=xmp_ai.PACKET)
        if buf.tell() <= limit or q <= 50:
            return buf.getvalue()
        q -= 4


def write(data_bytes, stem):
    name = '%s/%s.%s.webp' % (OUT, stem, hashlib.sha256(data_bytes).hexdigest()[:8])
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        with open(path, 'wb') as f:
            f.write(data_bytes)
    return name


def build(data, preview=None):
    os.makedirs(os.path.join(ROOT, OUT), exist_ok=True)
    W, H = FORMATS['site']['size']
    warn = []
    for s in data['sets']:
        big = compose(data, s, 'site', check=warn)
        if warn:
            sys.exit('build_promo_ny: set %d layout:\n  ' % s['n'] + '\n  '.join(warn))
        small = big.resize((W // 2, H // 2), Image.LANCZOS)
        s['built'] = {'img': write(webp(small), 'ny-set%d' % s['n']), 'img2x': write(webp(big), 'ny-set%d-2x' % s['n']),
                      'w': W // 2, 'h': H // 2}
        if preview:
            os.makedirs(preview, exist_ok=True)
            big.save(os.path.join(preview, 'ny-set%d.jpg' % s['n']), quality=88)
    return data


def posters(data, out, only=None):
    os.makedirs(out, exist_ok=True)
    done = []
    for s in data['sets']:
        if only and s['n'] not in only:
            continue
        for fmt in ('4x5', '9x16'):
            warn = []
            im = compose(data, s, fmt, url=True, check=warn)
            for w in warn:
                print('set %d %s' % (s['n'], w))
            buf = io.BytesIO()
            im.save(buf, 'JPEG', quality=90)
            p = os.path.join(out, 'novogodnii-set-%d-%s.jpg' % (s['n'], fmt))
            with open(p, 'wb') as f:
                f.write(xmp_ai.stamp(buf.getvalue()))
            done.append(p)
    return done


def stale(data):
    want = {os.path.join(ROOT, s['built'][k]) for s in data['sets'] if s.get('built') for k in ('img', 'img2x')}
    return sorted(p for p in glob.glob(os.path.join(ROOT, OUT, 'ny-set*.webp')) if p not in want)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--preview', help='folder for JPEG previews of the card pictures (outside the repo)')
    ap.add_argument('--poster', help='folder for the ad posters (outside the repo)')
    ap.add_argument('--sets', default='', help='only these sets, e.g. 1,3')
    a = ap.parse_args(argv)
    data = load()
    bad = problems(data)
    if bad:
        sys.exit('build_promo_ny: fix tools/promo_ny.json first:\n  ' + '\n  '.join(bad))
    if a.poster:
        for p in posters(data, a.poster, {int(x) for x in a.sets.split(',') if x}):
            print('poster:', p)
        return
    save(build(data, a.preview))
    for s in data['sets']:
        b = s['built']
        print('set %d: %s (%d B), %s (%d B)' % (s['n'], b['img'], os.path.getsize(os.path.join(ROOT, b['img'])),
                                               b['img2x'], os.path.getsize(os.path.join(ROOT, b['img2x']))))
    for p in stale(data):
        print('stale (git rm):', os.path.relpath(p, ROOT))


if __name__ == '__main__':
    main()
