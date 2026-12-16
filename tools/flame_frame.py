#!/usr/bin/env python3
"""tools/flame_frame.py — огонёк-рамка акции «Курица гриль» (как эмодзи 🔥): SVG с плавными кривыми + clip-path видео.

Запуск из корня:  python3 tools/flame_frame.py            — печатает блоки для index.html:
  1) <svg class="grill-fire">  — внешнее пламя (красно-оранжевое) и внутренний язык (жёлтый) — сплошные цвета, без градиентов
                                  (владелец 11.11: «все плоским»; цвета — OUTER_FILL, INNER_FILL ниже);
  2) CSS .grill-win            — окно: положение бокса в % рамки, clip-path: polygon(...) в % бокса (точки — выборка
                                  той же кривой, что у внутреннего языка, чуть меньше), z-index:1 — окно лежит НАД svg;
                                  внутри окна: видео (object-fit:cover) и подпись — всё режется контуром.
  --preview файл.png            — отрисовать постер в рамке (Pillow) для проверки глазами.
В stderr: доля бокса видео, которую оставляет окно (tests/test_perf.py требует ≥ 50 %).

Геометрия в единицах viewBox W×H. Бокс видео — габарит окна (object-fit:cover показывает центр ролика);
бегущая строка — внутри окна, в нижней трети (CSS .grill-ticker).
"""
import sys

W, H = 910, 620
# Правка владельца (19.10, #30 → «курицы мало, огонь меньше»): видео — главное, огонь — тонкая кайма с языками сверху.
# Внешнее пламя: скруглённое тело по периметру окна + три языка сверху. M/L/C.
OUTER = [
    ('M', (60, 600)),                                # нижние углы прямые (владелец 11.11): к низу рамки вплотную
    ('L', (850, 600)),                               # прилегает полоса «ВНИМАНИЕ», скругление — у неё
    ('L', (850, 240)),                               # правый бок вверх
    ('C', (850, 170), (800, 120), (770, 60)),        # правый язычок
    ('C', (740, 120), (680, 170), (640, 190)),       # впадина
    ('C', (600, 150), (520, 70), (470, 0)),          # главный язык
    ('C', (420, 80), (370, 140), (330, 180)),        # впадина
    ('C', (290, 150), (230, 110), (190, 70)),        # левый язычок
    ('C', (160, 120), (100, 170), (60, 240)),        # в левый бок
    ('Z',),
]
# Окно видео: почти прямоугольник 80% ширины бокса со скруглённым низом и короткими языками сверху —
# object-fit:cover показывает курицу целиком (бокс окна 730×485 ≈ 3:2 против 16:9 ролика: срез по 7% с боков).
WINDOW = [
    ('M', (90, 530)),
    ('C', (90, 555), (105, 570), (130, 570)),
    ('L', (780, 570)),
    ('C', (805, 570), (820, 555), (820, 530)),
    ('L', (820, 250)),
    ('C', (820, 205), (790, 165), (755, 130)),       # правый язычок
    ('C', (735, 165), (680, 205), (645, 215)),
    ('C', (590, 180), (520, 120), (470, 85)),        # главный язык
    ('C', (430, 130), (370, 180), (335, 205)),
    ('C', (300, 180), (240, 150), (185, 125)),       # левый язычок
    ('C', (150, 160), (110, 205), (90, 250)),
    ('Z',),
]
# Правка владельца 1.11 («огонь по размеру плитки подписки»): пламя целиком — в бокс W×H без полей (было x 60–850, низ 600),
# языки не выступают. Растягиваем не равномерно, а по зонам: кайма по бокам и снизу (30 ед.) переезжает к краю как есть,
# растягивается только середина — толщина каймы прежняя, тело и языки чуть шире.
SRC_X = (60, 90, 820, 850)          # внешний край, край окна слева … справа (исходная геометрия выше)
DST_X = (0, 30, 880, 910)
SRC_Y = (570, 600)                  # низ окна, низ пламени
DST_Y = (590, 620)


def _pw(v, src, dst):
    """кусочно-линейное отображение: точки src → dst, между ними — линейно, за краями — сдвиг"""
    if v <= src[0]:
        return v + dst[0] - src[0]
    for (a, b), (c, d) in zip(zip(src, src[1:]), zip(dst, dst[1:])):
        if v <= b:
            return c + (v - a) * (d - c) / (b - a)
    return v + dst[-1] - src[-1]


def fit(path):
    ys = lambda y: _pw(y, (0,) + SRC_Y, (0,) + DST_Y)
    return [(seg[0],) + tuple((_pw(x, SRC_X, DST_X), ys(y)) for x, y in seg[1:]) for seg in path]


OUTER, WINDOW = fit(OUTER), fit(WINDOW)
INNER_K = 1.045                                       # жёлтая кромка: окно, увеличенное вокруг своего центра
OUTER_FILL, INNER_FILL = '#F23A10', '#FFE500'         # плоско (11.11): пламя и кромка — сплошные, жёлтый = бегущая строка;
                                                      # OUTER_FILL was --c-flame of the home page (token removed 16.12: no fire on the page)
CLIP_N = 6                                            # точек clip-path на кривую: отклонение < 0,5 px при 540 px — вид тот же, видео легче
TICKER_Y0 = None                                      # бегущая строка (CSS .grill-ticker) — с 1.11 не в огне, а полосой под плитками акций


def scaled(path, k, center):
    cx, cy = center
    return [(seg[0],) + tuple((cx + (x - cx) * k, cy + (y - cy) * k) for x, y in seg[1:]) for seg in path]


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def d_attr(path):
    parts = []
    for seg in path:
        if seg[0] == 'Z':
            parts.append('Z')
        else:
            parts.append(seg[0] + ' '.join(f'{x:.0f} {y:.0f}' for x, y in seg[1:]))
    return ' '.join(parts)


def flatten(path, n=12):
    """Точки вдоль пути (выборка кубических кривых), для clip-path polygon и площади."""
    pts, cur = [], None
    for seg in path:
        if seg[0] == 'M':
            cur = seg[1]; pts.append(cur)
        elif seg[0] == 'L':
            cur = seg[1]; pts.append(cur)
        elif seg[0] == 'C':
            p0, p1, p2, p3 = cur, seg[1], seg[2], seg[3]
            for i in range(1, n + 1):
                t = i / n
                x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
                y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
                pts.append((x, y))
            cur = p3
    return pts


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def build():
    window = WINDOW
    bx, by, bw, bh = [round(v) for v in bbox(flatten(window))]   # бокс видео = габарит окна; object-fit:cover
    inner = scaled(WINDOW, INNER_K, (bx + bw / 2, by + bh / 2))
    poly = [(min(max((x - bx) / bw, 0), 1) * 100, min(max((y - by) / bh, 0), 1) * 100) for x, y in flatten(window, CLIP_N)]
    visible = area(poly) / (100 * 100)
    svg = (f'<svg class="grill-fire" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
           f'<path class="grill-fire-outer" fill="{OUTER_FILL}" d="{d_attr(OUTER)}"/>'
           f'<path class="grill-fire-inner" fill="{INNER_FILL}" d="{d_attr(inner)}"/>'
           '</svg>')
    css = (f'.grill-win{{position:absolute;left:{bx / W * 100:.2f}%;top:{by / H * 100:.2f}%;width:{bw / W * 100:.2f}%;height:{bh / H * 100:.2f}%;'
           'overflow:hidden;z-index:1;clip-path:polygon(' +
           ','.join(f'{x:.1f}% {y:.1f}%' for x, y in poly) + ')}')
    return svg, css, poly, visible, inner, window


def preview(out, poster):
    from PIL import Image, ImageDraw
    svg, css, poly, visible, inner, window = build()
    im = Image.new('RGB', (W, H), (254, 241, 232))
    dr = ImageDraw.Draw(im)
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    dr.polygon(flatten(OUTER), fill=hexrgb(OUTER_FILL))
    dr.polygon(flatten(inner), fill=hexrgb(INNER_FILL))
    bx, by, bw, bh = [round(v) for v in bbox(flatten(window))]
    v = Image.open(poster).convert('RGB')
    k = max(bw / v.width, bh / v.height)
    v = v.resize((round(v.width * k), round(v.height * k)))
    v = v.crop(((v.width - bw) // 2, (v.height - bh) // 2, (v.width - bw) // 2 + bw, (v.height - bh) // 2 + bh))
    mask = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(mask).polygon([(x / 100 * bw, y / 100 * bh) for x, y in poly], fill=255)
    im.paste(v, (bx, by), mask)
    dr.rectangle((bx, by + bh * 0.77, bx + bw, by + bh * 0.93), outline=(255, 229, 0))   # полоса тикера
    im.save(out)


if __name__ == '__main__':
    svg, css, poly, visible, *_ = build()
    print(f'окно оставляет {visible:.1%} бокса видео', file=sys.stderr)
    if '--preview' in sys.argv:
        preview(sys.argv[sys.argv.index('--preview') + 1], sys.argv[sys.argv.index('--preview') + 2])
    else:
        print(svg)
        print(css)
