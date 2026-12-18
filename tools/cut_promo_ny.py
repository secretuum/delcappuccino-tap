#!/usr/bin/env python3
"""Cut-outs of the New Year set dishes (owner 18.12.2026: the dishes on one festive table). Each photo of tools/promo_ny.json
(items.*.photo) is cut out exactly as it is — no repainting, so the counts and shapes stay true — with the rembg model
isnet-general-use (mask and soft 1 px edge as menu/cutout_photos.py: get_mask, defringe — no white fringe). The result,
cropped to the dish with its plate, goes to img/promo/cut/<id>.webp (RGBA, ≤ 1100 px, XMP «made by AI» like the sources);
tools/build_promo_ny.py lays them out with Pillow only, so the model is needed only when a photo changes.

Needs onnxruntime and numpy (not in the repo; any venv that has them, Pillow from the system):
    PYTHONPATH=/usr/lib/python3/dist-packages <venv>/bin/python tools/cut_promo_ny.py \\
        --model ~/.rembg/models/isnet-general-use/isnet-general-use.onnx [--only id,…] [--sheet DIR]
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'menu'))
import xmp_ai  # noqa: E402

DATA = os.path.join(ROOT, 'tools', 'promo_ny.json')
OUT = os.path.join(ROOT, 'img', 'promo', 'cut')
MAX = 1100


def fit_plate(im, guess):
    """ellipse (cx, cy, rx, ry) in photo pixels: around the guess (±10 %), the one whose outline has the strongest edge"""
    import numpy as np
    from PIL import ImageFilter
    sm = im.copy()
    sm.thumbnail((480, 480))
    W, H = sm.size
    g = np.asarray(sm.convert('L').filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32)
    mag = np.zeros_like(g)
    mag[1:-1, 1:-1] = np.hypot(g[1:-1, 2:] - g[1:-1, :-2], g[2:, 1:-1] - g[:-2, 1:-1])
    t = np.linspace(0, 2 * np.pi, 480, endpoint=False)
    ct, st = np.cos(t), np.sin(t)

    def score(p):
        x = np.clip((p[0] + p[2] * ct).astype(int), 0, W - 1)
        y = np.clip((p[1] + p[3] * st).astype(int), 0, H - 1)
        return float(mag[y, x].mean())
    best = [guess[0] * W, guess[1] * H, guess[2] * W, guess[3] * H]
    for span, steps in ((0.10, 9), (0.03, 9), (0.01, 7)):
        for i in range(4):
            base = best[2] if i in (0, 2) else best[3]
            cands = [best[:i] + [best[i] + base * span * (k / (steps // 2) - 1)] + best[i + 1:] for k in range(steps)]
            best = max(cands, key=score)
    k = im.size[0] / W
    return [v * k for v in best]


def ellipse_mask(size, e, inset=1.5):
    """soft-edged ellipse alpha (0…1) of the photo size; inset px inside the fitted rim, so no background shows"""
    import numpy as np
    from PIL import Image, ImageDraw
    cx, cy, rx, ry = e
    big = Image.new('L', (size[0] * 2, size[1] * 2), 0)
    ImageDraw.Draw(big).ellipse(((cx - rx + inset) * 2, (cy - ry + inset) * 2, (cx + rx - inset) * 2, (cy + ry - inset) * 2), fill=255)
    return np.asarray(big.resize(size, Image.LANCZOS), dtype=np.float32) / 255


def cut(path, session, plate=None):
    import numpy as np
    from PIL import Image
    import cutout_photos as cp
    im = Image.open(path).convert('RGB')
    alpha = np.asarray(cp.get_mask(im, session), dtype=np.float32) / 255
    if plate:
        # the model often drops a white plate on a light background: the plate is an ellipse in the photo — a rough guess
        # in the data (plate: [cx, cy, rx, ry], fractions of the photo), fitted to the strongest rim edge, added to the mask
        alpha = np.maximum(alpha, ellipse_mask(im.size, fit_plate(im, plate)))
    rgb = np.asarray(im, dtype=np.float32) / 255
    rgb = cp.defringe(rgb, alpha)
    ys, xs = np.where(alpha > 0.02)
    pad = int(0.02 * max(im.size))
    x0, y0 = max(int(xs.min()) - pad, 0), max(int(ys.min()) - pad, 0)
    x1, y1 = min(int(xs.max()) + pad + 1, im.size[0]), min(int(ys.max()) + pad + 1, im.size[1])
    out = Image.fromarray((np.dstack([rgb, alpha])[y0:y1, x0:x1] * 255).astype('uint8'), 'RGBA')
    out.thumbnail((MAX, MAX), Image.LANCZOS)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--model', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--sheet', help='folder for a check sheet (cut-outs on dark red), outside the repo')
    a = ap.parse_args(argv)
    import cutout_photos as cp
    from PIL import Image
    with open(DATA, encoding='utf-8') as f:
        data = json.load(f)
    only = set(filter(None, a.only.split(',')))
    session = cp.new_session(a.model)
    os.makedirs(OUT, exist_ok=True)
    done = []
    for k, it in data['items'].items():
        if not it.get('photo') or (only and k not in only):
            continue
        im = cut(os.path.join(ROOT, it['photo']), session, it.get('plate'))
        p = os.path.join(OUT, '%s.webp' % k)
        im.save(p, 'WEBP', quality=90, alpha_quality=100, method=6, xmp=xmp_ai.PACKET)
        done.append((k, im))
        print('%s: %s %dx%d %d B' % (k, os.path.relpath(p, ROOT), im.size[0], im.size[1], os.path.getsize(p)))
    if a.sheet and done:
        os.makedirs(a.sheet, exist_ok=True)
        tiles = []
        for k, im in done:
            t = im.copy()
            t.thumbnail((300, 300))
            bg = Image.new('RGBA', (320, 320), (90, 12, 18, 255))
            bg.alpha_composite(t, ((320 - t.width) // 2, (320 - t.height) // 2))
            tiles.append(bg)
        sh = Image.new('RGBA', (320 * len(tiles), 320))
        for i, t in enumerate(tiles):
            sh.paste(t, (i * 320, 0))
        sh.convert('RGB').save(os.path.join(a.sheet, 'cutouts.jpg'), quality=85)


if __name__ == '__main__':
    main()
