"""Site menu photos from the app (owner 17.12.2026: «мы с тобой всё меню отгенерили, так что наши новые изображения поставь»).

menu/match_app_photos.py maps card keys to the app list menu-media.json (rules + menu/app_photo_overrides.json) →
menu/app_photo_map.json; menu/build_cards.py takes the app photo first: crop 4:5 around the dish → img/app/<slug>.webp
960×1200 and -480.webp 480×600, webp q85 with the XMP mark «made by AI», manifest img/app/sources.json («+ap1»).
Guards: every matched item uses its app photo, under a new name; the overrides are applied; no photo is invented (the
photo is the one of the matched app item, whole cakes / frozen goods / raw meat get none by the rules, the rest keep
their old photo); the AI mark; the crop centres the dish; app files are never re-encoded in place.
Site-only photos (owner 18.12.2026 «делай сам всё, причём тут приложение»; first — «Сырники классические», the old photo was
poor quality): menu/site_photo_map.json {key: {photo, ai}}, the source in img/app/src/ (not in the app list), the same way
before the app photo → img/app/<slug>-<source sha256[:8]>.webp (a new photo gets a new name by itself), «site:» in sources.json.
Run from the repo root: python3 -m unittest discover -s tests -v"""
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'menu'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_cards as bc  # noqa: E402
import match_app_photos as mp  # noqa: E402
import match_names as mn  # noqa: E402
import xmp_ai  # noqa: E402

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None

APP_MEDIA = os.path.join(ROOT, 'media', 'app')


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as f:
        return json.load(f)


class TestAppPhotoMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map = load('menu', 'app_photo_map.json')
        cls.over = {k: v for k, v in load('menu', 'app_photo_overrides.json').items() if not k.startswith('_')}
        cls.media = load('media', 'app', 'menu-media.json')['items']
        cls.site = mn.site_keys(os.path.join(ROOT, 'index.html'))
        cls.secs = {}
        for k, s, _ in cls.site:
            cls.secs.setdefault(k, s)

    def test_reproducible(self):
        """the committed map and report are what the tool gives now (rerun menu/match_app_photos.py after a menu change)"""
        m, txt = mp.run()
        self.assertEqual(m, self.map)
        with open(os.path.join(ROOT, 'menu', 'app_photo_report.md'), encoding='utf-8') as f:
            self.assertEqual(txt, f.read())

    def test_no_photo_invented(self):
        for key, e in self.map.items():
            self.assertIn(key, self.secs, '%s: not a card key of the site menu' % key)
            self.assertIn(e['app'], self.media, key)
            self.assertEqual(e['photo'], self.media[e['app']]['photo'], '%s: the photo of the matched app item' % key)
            self.assertEqual(e['ai'], bool(self.media[e['app']].get('ai')), key)
            self.assertTrue(os.path.isfile(os.path.join(APP_MEDIA, e['photo'])), e['photo'])
            if self.secs[key] in mp.SKIP_SECTIONS:
                self.assertIn(key, self.over, '%s: whole cakes, frozen goods and raw meat — only by hand' % key)

    def test_overrides_applied(self):
        self.assertEqual(self.over, {'Эспрессо / Доппио': 'эспрессо двойной', 'Бамбл кофе на соке / на фреше': 'бамбл кофе',
                                     'С солёной карамелью': 'раф солёная карамель', 'Четыре сезона': 'пицца 4 сезона'})
        for key, a in self.over.items():
            if a is None:
                self.assertNotIn(key, self.map)
            else:
                self.assertEqual(self.map[key]['app'], a, key)

    def test_rule_pairs(self):
        for key, a in (('Маргарита', 'пицца маргарита'), ('Сырный', 'сырный соус'), ('Дзадзики', 'соус дзадзики'),
                       ('Ассам', 'чай ассам'), ('Маракуйя-ананас-апельсин', 'чай ананас-маракуйя-апельсин'),
                       ('Классический @ Раф', 'раф классический'), ('Яблочный @ Глинтвейн б/а', 'глинтвейн яблочный'),
                       ('Ice Латте', 'айс латте'), ('Колд-брю: цитрус, вишня-лайм', 'колд-брю'),
                       ('Чай по-казахски (нават, иримшик)', 'чай по-казахски'), ('Блины с бананом и с шоколадом', 'блины с бананом и шоколадом'),
                       ('Медовик @ Десерты', 'медовик'), ('Рибай на кости', 'рибай на кости'), ('Ice cream-Cola', 'ice cream cola')):
            self.assertEqual(self.map.get(key, {}).get('app'), a, key)
        for key in ('Классический @ Ice tea', 'Медовик @ Торты (целиком)', 'Чизкейк испанский', 'Рибай', 'Манты с говядиной',
                    'Капучино 0.3 + синнабон', 'Малина-лимон', 'Курица гриль'):
            self.assertNotIn(key, self.map, '%s: doubtful or not the same product — not applied' % key)
        self.assertEqual(len(self.map), 147)          # 144 (#107) + v15 samsa ×2, vareniki (#114)


@unittest.skipIf(Image is None, 'needs Pillow')
class TestAppPhotosOnCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.map = load('menu', 'app_photo_map.json')
        cls.site = {k: v for k, v in load('menu', 'site_photo_map.json').items() if not k.startswith('_')}
        cls.cards = load('menu', 'cards.json')
        cls.app_sources = load('img', 'app', 'sources.json')
        cls.menu_sources = load('img', 'menu', 'sources.json')

    def test_matched_items_use_the_app_photo(self):
        for key, e in self.map.items():
            if key in self.site:                                # a site-only photo wins (TestSitePhotos)
                continue
            c, sl = self.cards[key], bc.slug(key)
            self.assertEqual((c['img'], c['img480'], c['ar']), ('img/app/%s.webp' % sl, 'img/app/%s-480.webp' % sl, [960, 1200]), key)
            self.assertRegex(self.app_sources[sl], r'^app:%s:\d+:%s\+%s \[960, 1200\]$' % (re.escape(e['photo']), bc.APP_FMT, bc.APP_MARK), key)

    def test_others_keep_their_photo(self):
        for key, c in self.cards.items():
            if key in self.map or key in self.site or not c.get('img'):
                continue
            self.assertTrue(c['img'].startswith('img/menu/'), key)
            self.assertIn(os.path.basename(c['img'])[:-5], self.menu_sources, key)

    def test_new_names(self):
        """new paths (phones, the service worker and Cloudflare keep img/menu/* for long), every app file made by the build"""
        app_files = {f for f in os.listdir(os.path.join(ROOT, 'img', 'app')) if f.endswith('.webp')}
        made = {sl + suf for sl in self.app_sources for suf in ('.webp', '-480.webp')}
        self.assertEqual(app_files, made, 'img/app/ holds only files of img/app/sources.json')
        for key in self.map:
            self.assertFalse(self.cards[key]['img'].startswith('img/menu/'), key)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'img', 'menu', 'sources.json')))

    def test_sizes_and_ai_mark(self):
        for sl in self.app_sources:
            for suf, size, limit in (('.webp', (960, 1200), 250 * 1024), ('-480.webp', (480, 600), 100 * 1024)):
                p = os.path.join(ROOT, 'img', 'app', sl + suf)
                with open(p, 'rb') as f:
                    data = f.read()
                self.assertLessEqual(len(data), limit, p)
                self.assertEqual(xmp_ai.source_type(data), xmp_ai.SOURCE_TYPE, '%s: no XMP «made by AI»' % p)
                with Image.open(io.BytesIO(data)) as im:
                    self.assertEqual((im.format, im.size), ('WEBP', size), p)

    def test_hits_shelf_on_app_photos(self):
        """the «хиты меню» shelf reads cards.json: 4:5 tiles from img/app with the full photo as 2x"""
        with open(os.path.join(ROOT, 'index.html'), encoding='utf-8') as f:
            html = f.read()
        tiles = re.findall(r'<img src="(img/[a-z]+/[^"]+-480\.webp)" srcset="(img/[a-z]+/[^" ]+\.webp) 2x" width="480" height="(\d+)"', html)
        self.assertGreaterEqual(len(tiles), 5)
        app = [t for t in tiles if t[0].startswith('img/app/')]
        self.assertTrue(app, 'hits with app photos')
        for small, full, h in app:
            self.assertEqual((full, h), (small[:-9] + '.webp', '600'))


@unittest.skipIf(Image is None, 'needs Pillow')
class TestSitePhotos(unittest.TestCase):
    """owner 18.12.2026: the site makes its own photos — menu/site_photo_map.json, sources in img/app/src/"""
    @classmethod
    def setUpClass(cls):
        cls.site = {k: v for k, v in load('menu', 'site_photo_map.json').items() if not k.startswith('_')}
        cls.cards = load('menu', 'cards.json')
        cls.app_sources = load('img', 'app', 'sources.json')
        cls.media = load('media', 'app', 'menu-media.json')['items']
        cls.keys = {k for k, _, _ in mn.site_keys(os.path.join(ROOT, 'index.html'))}

    def test_site_photos_on_cards(self):
        self.assertTrue(self.site)
        app_photos = {v.get('photo') for v in self.media.values()}
        for key, e in self.site.items():
            self.assertIn(key, self.keys, '%s: not a card key of the site menu' % key)
            self.assertEqual(set(e), {'photo', 'ai'}, key)
            self.assertTrue(e['photo'].startswith('img/app/src/'), '%s: the source lives in img/app/src/' % key)
            self.assertNotIn(e['photo'], app_photos, key)
            src = os.path.join(ROOT, e['photo'])
            with open(src, 'rb') as f:
                data = f.read()
            if e['ai']:
                self.assertEqual(xmp_ai.source_type(data), xmp_ai.SOURCE_TYPE, '%s: no XMP «made by AI» in the source' % e['photo'])
            with Image.open(io.BytesIO(data)) as im:
                self.assertGreaterEqual(im.width, 960, e['photo'])
            sl = '%s-%s' % (bc.slug(key), hashlib.sha256(data).hexdigest()[:8])
            c = self.cards[key]
            self.assertEqual((c['img'], c['img480'], c['ar']), ('img/app/%s.webp' % sl, 'img/app/%s-480.webp' % sl, [960, 1200]), key)
            self.assertEqual(self.app_sources[sl], 'site:%s:%d:%s+%s [960, 1200]' % (e['photo'], len(data), bc.APP_FMT, bc.APP_MARK), key)

    def test_syrniki(self):
        """owner 18.12: «Сырники классические» (sweet breakfasts) — the new photo; the frozen pack keeps its own photo"""
        self.assertEqual(self.site['Сырники классические @ Сладкие завтраки'],
                         {'photo': 'img/app/src/syrniki-klassicheskie.jpg', 'ai': True})
        self.assertEqual(self.cards['Сырники классические @ Сладкие завтраки']['img'],
                         'img/app/syrniki-klassicheskie-sladkie-zavtraki-11533712.webp')
        self.assertTrue(self.cards['Сырники классические @ Полуфабрикаты']['img'].startswith('img/menu/'))
        self.assertNotIn('сырники классические', self.media, 'the app list is not changed by a site photo')


@unittest.skipIf(Image is None, 'needs Pillow')
class TestAppCrop(unittest.TestCase):
    def frame(self, dish=None, prop=None, bg=(238, 222, 205)):
        im = Image.new('RGB', (1440, 2560), bg)
        d = ImageDraw.Draw(im)
        for y in range(0, 2560, 4):                                    # soft light: a smooth vertical gradient, no edges
            d.line((0, y, 1439, y), fill=tuple(min(255, c + y // 160) for c in bg))
        if dish:
            x0, y0, x1, y1 = dish
            d.ellipse(dish, fill=(250, 250, 248), outline=(120, 110, 100), width=6)
            for i in range(x0 + 120, x1 - 120, 40):                       # food: texture with edges
                d.line((i, y0 + 80, i + 30, y1 - 80), fill=(150, 60, 30), width=8)
        if prop:
            d.rectangle(prop, fill=(90, 80, 70))
        return im

    def test_dish_in_the_middle(self):
        box = bc.app_crop(self.frame(dish=(160, 1100, 1280, 1800)))
        self.assertEqual((box[0], box[2], box[3] - box[1]), (0, 1440, 1800), '4:5 at the full width')
        self.assertAlmostEqual((box[1] + box[3]) / 2, (1100 + 1800) / 2, delta=40)

    def test_clamped_to_the_frame(self):
        box = bc.app_crop(self.frame(dish=(160, 2000, 1280, 2540)))
        self.assertEqual(box[3], 2560)

    def test_plain_frame_centred(self):
        box = bc.app_crop(self.frame())
        self.assertEqual(box[1], (2560 - 1800) // 2)

    def test_small_far_prop_does_not_move_the_crop(self):
        box = bc.app_crop(self.frame(dish=(160, 1200, 1280, 1900), prop=(1380, 40, 1439, 90)))
        self.assertAlmostEqual((box[1] + box[3]) / 2, (1200 + 1900) / 2, delta=40)


@unittest.skipIf(Image is None, 'needs Pillow')
class TestNeverInPlace(unittest.TestCase):
    def test_changed_source_is_not_reencoded(self):
        with tempfile.TemporaryDirectory() as d:
            media, out = os.path.join(d, 'media'), os.path.join(d, 'img')
            os.makedirs(os.path.join(media, 'v1'))
            Image.new('RGB', (1440, 2560), (200, 180, 160)).save(os.path.join(media, 'v1', 'a.jpg'))
            Image.new('RGB', (1440, 2560), (20, 80, 160)).save(os.path.join(media, 'v1', 'b.jpg'))
            item, sources = {'name': 'Тест'}, {}
            rep = bc.Report()
            got = bc.handle_app_photo(item, {'photo': 'v1/a.jpg', 'ai': True}, out, rep, False, sources, media=media)
            self.assertEqual(got[2], [960, 1200])
            first = open(os.path.join(out, 'test.webp'), 'rb').read()
            self.assertEqual(xmp_ai.source_type(first), xmp_ai.SOURCE_TYPE)
            again = bc.handle_app_photo(item, {'photo': 'v1/a.jpg', 'ai': True}, out, rep, False, sources, media=media)
            self.assertEqual(again, got)
            self.assertEqual(rep.errors, 0)
            bc.handle_app_photo(item, {'photo': 'v1/b.jpg', 'ai': True}, out, rep, False, sources, media=media)
            self.assertEqual(rep.errors, 1, 'another source for an existing file — an error, not a silent re-encode')
            self.assertEqual(open(os.path.join(out, 'test.webp'), 'rb').read(), first)
            self.assertTrue(sources['test'].startswith('app:v1/a.jpg:'))

    def test_site_photo_new_name_per_source(self):
        """a site photo: <slug>-<source hash>; another source for the same dish — another name, no error, old file kept"""
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, 'src'), os.path.join(d, 'img')
            os.makedirs(src)
            Image.new('RGB', (1440, 2560), (200, 180, 160)).save(os.path.join(src, 'a.jpg'))
            Image.new('RGB', (1440, 2560), (20, 80, 160)).save(os.path.join(src, 'b.jpg'))
            item, sources, rep = {'name': 'Тест'}, {}, bc.Report()
            h = {f: hashlib.sha256(open(os.path.join(src, f), 'rb').read()).hexdigest()[:8] for f in ('a.jpg', 'b.jpg')}
            got = bc.handle_app_photo(item, {'photo': 'src/a.jpg', 'ai': True}, out, rep, False, sources, media=d, kind='site')
            rel = os.path.relpath(out, ROOT).replace(os.sep, '/')
            self.assertEqual(got, ('%s/test-%s.webp' % (rel, h['a.jpg']), '%s/test-%s-480.webp' % (rel, h['a.jpg']), [960, 1200]))
            self.assertTrue(sources['test-' + h['a.jpg']].startswith('site:src/a.jpg:'))
            got2 = bc.handle_app_photo(item, {'photo': 'src/b.jpg', 'ai': True}, out, rep, False, sources, media=d, kind='site')
            self.assertEqual(got2[0], '%s/test-%s.webp' % (rel, h['b.jpg']))
            self.assertEqual(rep.errors, 0)
            self.assertEqual(sorted(os.listdir(out)), sorted('test-%s%s.webp' % (x, s) for x in h.values() for s in ('', '-480')))
            with open(os.path.join(out, 'test-%s.webp' % h['b.jpg']), 'rb') as f:
                self.assertEqual(xmp_ai.source_type(f.read()), xmp_ai.SOURCE_TYPE)


if __name__ == '__main__':
    unittest.main()
