"""Главные /, /kk/, /en/ в виде приложения del Cappuccino (owner 16.12: app style; макеты Main / Branches / Desktop, одобрены
с правками: подписки нет — «кофейную подписку не продаем еще», значок КМДБ — картинкой, «Заказать в приложении» — неактивна,
пока приложение только для Android).
Стражи: подписки нет; значок КМДБ — картинка с alt; карточка «Курица гриль»; полка «хиты меню» — из данных меню и
menu/cards.json; карточка точки; нижний лист выбора филиала; кнопка заказа — неактивная, без ссылки и события.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import html as H, json, os, re, subprocess, sys, tempfile, unittest
from urllib.parse import quote, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_perf import as_run, find_node  # noqa: E402

PAGES = {'ru': 'index.html', 'kk': 'kk/index.html', 'en': 'en/index.html'}
NB = ' '


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def body(html):
    """разметка <body> без скриптов (данные меню и код — не кнопки страницы)"""
    return re.sub(r'<script\b.*?</script>', '', html.split('</head>', 1)[1], flags=re.S)


def css_rule(html, sel):
    """тело первого правила вне @media (правило с новой строки)"""
    m = re.search(r'\n' + re.escape(sel) + r'\{([^}]*)\}', re.sub(r'/\*.*?\*/', '', html, flags=re.S))
    return m.group(1) if m else None


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {l: read(p) for l, p in PAGES.items()}
        cls.i18n = seo.i18n()


class TestNoSubscription(Base):
    def test_no_subscription_anywhere_on_home_pages(self):
        """владелец 16.12: «кофейную подписку не продаем еще» — ни плитки, ни текста, ни видео-загрузчика подписки; ссылок
        на сторы нет; скрипт сборки ролика и сами файлы остаются (ролик налива кофе — теперь в hero)"""
        for l, html in self.pages.items():
            self.assertNotRegex(html, r'sub-tile|sub-video|class="sub"|<!-- подписка', l)
            self.assertNotRegex(html.split('</head>', 1)[1], r'(?i)подписк|жазылым|subscription|30 чашек|coffee every day', '%s: о подписке ни слова' % l)
            self.assertNotRegex(html, r'apps\.apple\.com|itunes\.apple|play\.google\.com', '%s: ссылок на сторы нет' % l)
        for l in PAGES:
            self.assertNotIn('sub', self.i18n[l], '%s: строк подписки в tools/pages_i18n.json нет' % l)
        self.assertFalse(hasattr(seo, 'SUB_JS') or hasattr(seo, 'SUB_VIDEO') or hasattr(seo, 'APP_LINKS'))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'tools', 'build_sub_video.py')))
        for f in ('latte-pour.0aa34e2d.webm', 'latte-pour.eaff9eed.mp4', 'latte-pour-poster.eace987c.webp'):   # owner 17.12: deleted
            self.assertFalse(os.path.exists(os.path.join(ROOT, 'assets', f)), f)
        self.assertNotIn('`sub.', read('menu/kk_review.md'))


class TestHalalBadge(Base):
    def test_kmdb_badge_is_an_image_with_alt(self):
        """владелец 16.12: «значок надо показывать, а не писать текст» — картинка КМДБ Halal 64 px (компьютер 72) рядом с
        текстом под фото, alt на языке страницы; текстовой плашки «сертифицировано» больше нет"""
        alts = {'ru': 'КМДБ Halal — продукция сертифицирована', 'kk': self.i18n['kk']['page']['halal_alt'], 'en': self.i18n['en']['page']['halal_alt']}
        for l, html in self.pages.items():
            intro = re.search(r'<div class="hero-intro">(.*?)</div>', html, re.S).group(1)
            img = re.findall(r'<img class="halal" ([^>]*)>', intro)
            self.assertEqual(len(img), 1, l)
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', img[0]))
            self.assertEqual(a['alt'], alts[l], l)
            self.assertRegex(a['src'], r'^/?assets/halal-104\.webp$', l)
            self.assertEqual((a['width'], a['height']), ('104', '104'), l)
            self.assertIn('156w', a['srcset'], l)
            for f in re.findall(r'(\S+) \d+w', a['srcset']):
                self.assertTrue(os.path.isfile(os.path.join(ROOT, f.lstrip('/'))), f)
            self.assertNotIn('hero-badge', html, l)
        self.assertRegex(self.i18n['kk']['page']['halal_alt'], r'^ҚМДБ Halal — ')
        self.assertRegex(self.i18n['en']['page']['halal_alt'], r'^KMDB Halal — ')
        css = self.pages['ru']
        self.assertIn('.halal{flex:none;width:64px;height:64px;', css)
        self.assertIn('.halal{width:72px;height:72px}', css)


class TestOrderButton(Base):
    def test_order_inactive_everywhere(self):
        """владелец 16.12: «кнопку заказать в приложении надо … сделать неактивной, так как у нас приложение только андроид»:
        каждая «Заказать в приложении» на /, /kk/, /en/ — одна общая форма: <button disabled> «… скоро», не ссылка, без href и
        без track('cta_order'); включается одной константой seo.ORDER_ON (до приложения для iPhone)"""
        self.assertIs(seo.ORDER_ON, False)
        for l, html in self.pages.items():
            d = self.i18n[l]['home']
            want = '<button type="button" class="btn secondary" disabled>%s <small>%s</small></button>' % (d['order'], d['soon'])
            self.assertEqual(seo.order_btn(l), want, l)
            self.assertEqual(body(html).count(d['order']), 2, '%s: в шапке компьютера и под фото' % l)
            self.assertEqual(body(html).count(want), 2, l)
            self.assertNotIn("track('cta_order'", body(html), l)
            self.assertNotRegex(body(html), r'<a\b[^>]*>\s*%s' % re.escape(d['order']), '%s: не ссылка' % l)
            header = re.search(r'<header>(.*?)</header>', html, re.S).group(1)
            self.assertIn(want, header, l)
            actions = re.search(r'<div class="actions">(.*?)</div>', html, re.S).group(1)
            btns = re.findall(r'<(?:a|button)\b[^>]*>.*?</(?:a|button)>', actions)
            self.assertEqual(len(btns), 3, l)
            self.assertRegex(btns[0], r'^<(?:a|button) class="btn"[^>]*track\(\'cta_book\'', '%s: главная кнопка — бронь столика' % l)
            self.assertRegex(btns[1], r'^<(?:a|button) class="btn secondary"[^>]*track\(\'cta_route\'', '%s: потом маршрут' % l)
            self.assertEqual(btns[2], want, '%s: неактивная — последней' % l)
        self.assertEqual((self.i18n['ru']['home']['order'], self.i18n['ru']['home']['soon']), ('Заказать в приложении', 'скоро'))
        self.assertIn('owner 16.12: inactive until the iPhone app', read('tools/seo_jsonld.py'))
        self.assertIn('.btn:disabled{--tone-bg:var(--c-disabled);--tone-p:var(--c-disabled);color:var(--c-muted);cursor:default}', self.pages['ru'])

    def test_switch_on_makes_a_link(self):
        """ORDER_ON = True — та же кнопка становится ссылкой на приложение с событием cta_order (проверка переключателя)"""
        seo.ORDER_ON = True
        try:
            on = seo.order_btn('ru')
        finally:
            seo.ORDER_ON = False
        self.assertRegex(on, r'^<a class="btn secondary" href="https://[^"]+" target="_blank" rel="noopener" onclick="track\(\'cta_order\'\)">Заказать в приложении</a>$')


class TestGrillCard(Base):
    def test_one_grill_card_with_menu_prices(self):
        """«акции» — одна карточка «Курица гриль»: видео (без автозапуска) с постером, лимонная наклейка, название, старая
        цена зачёркнута, новая — в лимонной пилюле; цены — из MENU_KITCHEN (старая — поле old); JSON-LD-предложение осталось"""
        html = self.pages['ru']
        item = re.search(r"\{n:'Курица гриль', p:(\d+), old:(\d+)", html)
        new, old = (('{:,}'.format(int(x)).replace(',', NB) + NB + '₸') for x in item.groups())
        for l, page in self.pages.items():
            promo = re.search(r'<section class="promo sec shell" id="promo"[^>]*>(.*?)</section>', page, re.S).group(1)
            cards = re.findall(r'<a class="promo-card grill-promo" [^>]*>.*?</a>', promo, re.S)
            self.assertEqual(len(cards), 1, l)
            c = cards[0]
            self.assertIn('<span class="sticker">%s</span>' % self.i18n[l]['home']['sticker'], c, l)
            self.assertIn('<span class="grill-price"><s>%s</s><span class="sale">%s</span></span>' % (old, new), c, l)
            self.assertRegex(c, r'<video class="grill-video" poster="/?assets/grill-poster\.[0-9a-f]{8}\.webp" width="910" height="512" muted loop playsinline preload="none"', l)
            self.assertNotIn('autoplay', c)
            self.assertIn('<b class="t-big">%s</b>' % seo.tr_dict(html, l)[seo.GRILL] if l != 'ru' else '<b class="t-big">Курица гриль</b>', c, l)
        ld = json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', html, re.S).group(1))
        self.assertIn('Курица гриль', json.dumps(ld, ensure_ascii=False), 'предложение «Курицы гриль» в JSON-LD')
        self.assertIn('position:relative;display:block;height:240px;', css_rule(html, '.promo-card'))
        self.assertIn('border-radius:var(--r-lg)', css_rule(html, '.promo-card'))
        self.assertIn('background:var(--c-highlight);color:var(--c-on-highlight)', css_rule(html, '.sticker'), 'текст наклейки — --c-on-highlight')


class TestHitsShelf(Base):
    def test_hits_from_menu_data_and_cards(self):
        """«хиты меню»: позиции с пометкой hit, у которых есть фото в menu/cards.json (img480), по одной на раздел, бар /
        кухня / десерты вперемешку, не больше seo.HITS_MAX; цена — из меню («от» у нескольких объёмов); нажатие на главной —
        карточка блюда в меню (openDish), на /kk/ и /en/ — the same dish card in the page language
        (redesign-polish: /#menu-<lang>/<name>[/<section>], DISH_HASH in tools/home.js); справа «всё меню ›»"""
        html = self.pages['ru']
        with open(os.path.join(ROOT, 'menu', 'cards.json'), encoding='utf-8') as f:
            cards = json.load(f)
        got = seo.hits(html)
        self.assertTrue(3 <= len(got) <= seo.HITS_MAX, len(got))
        secs = [s for s, _, _ in got]
        self.assertEqual(len(secs), len(set(secs)), 'по одной позиции на раздел')
        for l, page in self.pages.items():
            shelf = re.search(r'<section class="hits sec" id="hits" aria-labelledby="hits-h">(.*?)</section>', page, re.S)
            self.assertIsNotNone(shelf, l)
            shelf = shelf.group(1)
            self.assertIn('<h2 id="hits-h">%s</h2>' % self.i18n[l]['home']['hits_h2'], shelf, l)
            self.assertRegex(shelf, r'<a class="more" href="/?#menu(?:-%s)?"[^>]*>%s ›</a>' % (l, re.escape(self.i18n[l]['home']['hits_all'])), l)
            tiles = re.findall(r'<a class="hit" href="([^"]+)" onclick="([^"]+)"><span class="ph"><img src="([^"]+)" srcset="([^" ]+) 2x" width="480" height="(\d+)" '
                               r'loading="lazy" decoding="async" alt=""></span><span class="t-name">([^<]+)</span><b class="t-price">([^<]+)</b></a>', shelf)
            self.assertEqual(len(tiles), len(got), l)
            for (sec, it, card), (href, click, src, full, h, name, price) in zip(got, tiles):
                self.assertEqual(src.lstrip('/'), card['img480'], l)
                self.assertTrue(os.path.isfile(os.path.join(ROOT, card['img480'])), card['img480'])
                # owner 16.12 «картинки стали слишком пережаты» (fixes-1612): high-DPR screens take the full photo
                self.assertEqual((full.lstrip('/'), full.startswith('/')), (card['img'], l != 'ru'), l)
                self.assertTrue(os.path.isfile(os.path.join(ROOT, card['img'])), card['img'])
                self.assertEqual(int(h), round(480 * card['ar'][1] / card['ar'][0]), l)
                self.assertIn('hit', it['m'])
                self.assertIn(card, (cards.get(it['n'] + ' @ ' + sec), cards.get(it['n'])))
                ps = str(it['p']).split('/')
                want = '{:,}'.format(int(ps[0])).replace(',', NB) + NB + '₸'
                self.assertEqual(price, self.i18n[l]['home']['from'].format(p=want) if len(ps) > 1 else want, l)
                if l == 'ru':
                    self.assertEqual(name, it['n'])
                    self.assertEqual(click, "event.preventDefault();track('cta_menu',{src:'hit'});openDish('%s','%s',this)" % (seo.js_attr(it['n']), seo.js_attr(sec)))
                else:
                    self.assertEqual(H.unescape(name), seo.tr_dict(html, l)[it['n']], l)
                    # owner 16.12: app style (redesign-polish) — the dish card on the home page, in this language; the section
                    # only when the card key is «name @ section» (as cardKey in tools/home.js)
                    want = '/#menu-%s/%s' % (l, seo.hash_part(it['n'])) + ('/' + seo.hash_part(sec) if it['n'] + ' @ ' + sec in cards else '')
                    self.assertEqual((href, click), (want, "track('cta_menu',{src:'hit'})"), l)
                    self.assertEqual(unquote(href.split('/')[2]), it['n'], l)
        css = re.sub(r'/\*.*?\*/', '', html)
        self.assertIn('.hit-row{display:flex;gap:var(--s-12);overflow-x:auto;scroll-snap-type:x mandatory', css, 'телефон — полка с прокруткой')
        self.assertIn('grid-template-columns:repeat(5,minmax(0,1fr))', re.search(r'@media\(min-width:1024px\)\{.*?\.hit-row\{([^}]*)\}', css, re.S).group(1),
                      'компьютер — 5 колонок')

    def test_open_dish_is_wired(self):
        """openDish(название, раздел, плитка) — в коде главной: меню, загрузка карточек, карточка блюда (тот же путь, что
        у тестов меню); заглушка раннего нажатия есть"""
        home = seo.home_js()[1]
        self.assertIn('\nfunction openDish(n,s,o){ openMenu(); loadCards().then(()=>openCard(n,o,s)); }', home)
        self.assertRegex(self.pages['ru'], r"\[(?:'\w+',)*'openDish'(?:,'\w+')*\]\.forEach\(function\(n\)\{w\[n\]=function")


    def test_dish_link_opens_the_card_in_node(self):
        """redesign-polish: a hit tile on /kk/ and /en/ → /#menu-<lang>/<name>[/<section>] on the home page: LANG_JS keeps the
        page (the mark is the language), the menu opens in that language with the dish card of that tile; the event menu_card
        is the card, cta_menu was the tap on /kk/ (not repeated). As the browser: location.hash percent-encoded.
        Home page scripts whole, on the DOM stub of tests/test_polish_main.py; cards.json — the real file"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import test_polish_main as pm
        pre, page = pm.FOCUS_HARNESS.split('ctx.window = ctx;')[0].split('const els = {}', 1)
        page = 'const els = {}' + page.replace("location: { hash: '', pathname: '/', search: '' }", "location: { hash, pathname: '/', search: '' }")
        page = page.replace('fetch: () => new Promise(() => {})', 'fetch: () => Promise.resolve({ ok: true, json: () => Promise.resolve(CARDS) })')
        harness = pre + """const CARDS = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')), hashes = JSON.parse(process.argv[4]), out = [];
(async () => {
  for (const hash of hashes) {
    let R; { """ + page + """ctx.window = ctx; vm.createContext(ctx); scripts.forEach(s => vm.runInContext(s, ctx)); R = c => vm.runInContext(c, ctx);
      for (let i = 0; i < 20; i++) await null;
      const ev = R('dataLayer').map(a => [...a]).filter(a => a[0] === 'event').map(a => a[1]);
      out.push({ hash, lang: R('menuLang'), open: els['menu-modal'].classList.contains('open'), card: R('cardName'),
        shown: !els['mm-card'].hidden, events: ev }); }
  }
  console.log(JSON.stringify(out));
})();
"""
        want = []
        for l in ('kk', 'en'):
            for h in re.findall(r'<a class="hit" href="/(#menu-[^"]+)"', self.pages[l]):
                parts = [unquote(x) for x in H.unescape(h).split('/')[1:]]
                want.append((quote(H.unescape(h), safe="#/%-._~!$&'()*+,;=:@"), l, ' @ '.join(parts)))
        self.assertEqual(len(want), 2 * len(seo.hits(self.pages['ru'])))
        lang_re = re.search(r'm=/(.*?)/\.exec\(o\.hash\)', seo.LANG_JS).group(1)
        with tempfile.TemporaryDirectory() as d:
            h = os.path.join(d, 'dish.js')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            r = subprocess.run([node, h, pm.main_file(d), os.path.join(ROOT, 'menu', 'cards.json'), json.dumps([w[0] for w in want])],
                               capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout.strip().splitlines()[-1])
        for (hsh, l, key), g in zip(want, got):
            self.assertEqual(re.match(lang_re, hsh).group(3), l, '%s: LANG_JS keeps the home page' % hsh)
            self.assertEqual((g['lang'], g['open'], g['card'], g['shown']), (l, True, key, True), hsh)
            self.assertIn('menu_card', g['events'], hsh)
            self.assertNotIn('cta_menu', g['events'], '%s: the tap was tracked on /%s/' % (hsh, l))

def lum(rgb):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(x / 255) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class TestHeroContrast(Base):
    """redesign-polish (owner 16.12: app style): the white caption and h1 right on the latte photo of the hero are readable
    over the whole text area, the app way (heroFade and videoTextShadow of kofe-app theme/frost.ts). The shade lies on the
    caption itself (.hero-cap::before): it starts 96 px above the first line and is already full (.58) at the first line,
    then grows to the bottom of the photo — so it follows the text in every language, width and font size; the photo stays
    clear above it. Measured on the real poster and every video frame (PIL, 320–1280 px, ru/kk/en, with the parallax of
    ≥ 901 px): caption ≥ 4.86:1, h1 ≥ 5.27:1 (before: 1.36 and 1.60 at the worst frame). The bound below needs no photo:
    white text over a WHITE pixel under the shade at the first line is already ≥ 4.5:1 (small-text level), so h1
    (large text, 3:1) is too. On the computer the caption is ink on white; the photo's bottom shade (::after, same token) is under the menu chips.
    owner 17.12: hero caption removed — the small line above the h1 is gone; the h1 is now the first line, the shade (anchored
    to the caption block, 96 px above its first line) moves with it and the bound below still holds for the h1"""
    SHADE = 'linear-gradient(180deg,rgba(10,12,10,0),rgba(10,12,10,.58) 96px,rgba(10,12,10,.72))'
    TEXT = '0 1px 10px rgba(0,0,0,.4)'
    DESK = '@media(min-width:1024px)'

    def test_tokens_and_rules(self):
        for l, html in self.pages.items():
            root = dict(re.findall(r'(--[\w-]+):\s*([^;]+?)\s*;', re.search(r':root\{(.*?)\}', html, re.S).group(1)))
            self.assertEqual(root['--shade-hero'], self.SHADE, l)
            self.assertEqual(root['--shadow-text'], self.TEXT, l)
            cap = css_rule(html, '.hero-cap')
            for part in ('z-index:2;position:relative;', 'color:#FFFFFF;text-shadow:var(--shadow-text)'):
                self.assertIn(part, cap, l)
            self.assertEqual(css_rule(html, '.hero-cap::before'), "content:'';position:absolute;z-index:-1;left:0;right:0;top:-96px;"
                             "bottom:0;border-radius:0 0 var(--r-lg) var(--r-lg);background:var(--shade-hero);pointer-events:none", l)
            self.assertIn('border-radius:0 0 var(--r-lg) var(--r-lg)', css_rule(html, '.hero-zone'), '%s: the shade has the photo radius' % l)
            # owner 17.12: hero caption removed — no small line above the h1 on /, /kk/, /en/ (and no .tag rule left); the h1 is
            # the first line, so the shade starts 96 px above the h1 and is full at its first line
            cap_html = re.search(r'<div class="hero-cap">(.*?)</div>', html, re.S).group(1)
            self.assertRegex(cap_html, r'^\s*<h1>', '%s: the h1 is the first line of the caption block' % l)
            self.assertNotIn('<p', cap_html, l)
            self.assertNotRegex(re.sub(r'/\*.*?\*/', '', html, flags=re.S), r'[\n ,]\.tag[{,]', '%s: the caption style is gone' % l)
            self.assertEqual(css_rule(html, '.hero-zone::after'), 'bottom:0;height:200px;background:var(--shade-hero);display:none', l)
            desk = re.sub(r'/\*.*?\*/', '', html).split(self.DESK + '{', 1)[1]
            for r in ('.hero-cap::before{display:none}', '.hero-zone::after{display:block}', '.hero-cap{grid-area:c;padding:0;color:var(--c-text);text-shadow:none}'):
                self.assertRegex(desk[:desk.index('\n}\n')], r'\n *' + re.escape(r) + r'\n', '%s: computer — %s' % (l, r))

    def test_white_over_white_photo(self):
        stops = re.findall(r'rgba\(10,12,10,([\d.]+)\)(?: (\d+)px)?', self.SHADE)
        self.assertEqual([(a, p) for a, p in stops], [('0', ''), ('.58', '96'), ('.72', '')])
        full, bottom = float(stops[1][0]), float(stops[2][0])
        self.assertIn('top:-%spx;' % stops[1][1], css_rule(self.pages['ru'], '.hero-cap::before'), 'full shade right at the first line')
        self.assertLessEqual(full, bottom, 'the shade only grows below the first line')
        under = lambda a: tuple(255 * (1 - a) + k * a for k in (10, 12, 10))     # a white photo pixel under the shade
        self.assertGreaterEqual(ratio((255, 255, 255), under(full)), 4.5, 'caption (14 px) over white: %.2f' % ratio((255, 255, 255), under(full)))
        # the section pills on the phone (white on --c-glass-dark over the shade): ≥ 3:1 even over white at the first line
        glass = tuple(x * 0.88 + 255 * 0.12 for x in under(full))
        self.assertGreaterEqual(ratio((255, 255, 255), glass), 3.0)

class TestFabAfterHero(Base):
    """owner 16.12 (fixes-1612, screenshot): on a phone the floating «меню» (bottom right, owner 11.11) lay over the intro text and
    the KMDB badge. With JS it now waits until the whole hero — photo, KMDB badge, actions — has left the screen: one
    IntersectionObserver on .hero (no scroll handler), class on = shown; fade + slide, at once with reduced motion. The hidden
    state needs class fio on <html>, set in <head> only when IntersectionObserver exists, so nothing flashes on load; without JS
    (or without IntersectionObserver) the button is there as before. The room under the footer for it —
    TestFooterClearsFab (owner 17.12: 176 px + safe area)."""

    def test_css_and_head_class(self):
        for l, html in self.pages.items():
            css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>'):html.index('</style>')], flags=re.S)
            mob = ''.join(re.findall(r'@media\(max-width:1023px\)\{(.*?\})\s*\}', css, re.S))
            self.assertIn('.fab-menu{display:inline-flex}', mob, '%s: without JS the button shows on phones as before' % l)
            hide = re.search(r'\.fio \.fab-menu:not\(\.on\)\{([^}]*)\}', mob)
            self.assertIsNotNone(hide, '%s: hidden only under .fio and only on phones' % l)
            for need in ('opacity:0', 'visibility:hidden', 'transform:translateY(16px)'):
                self.assertIn(need, hide.group(1), l)
            move = re.search(r'\.fio \.fab-menu\{transition:([^}]*)\}', mob).group(1)
            for need in ('background-color .15s', 'opacity .3s', 'transform .3s', 'visibility .3s'):
                self.assertIn(need, move, l)
            reduced = ''.join(re.findall(r'@media\(prefers-reduced-motion:reduce\)\{(.*?\})\s*\}', css, re.S))
            self.assertIn('.fio .fab-menu{transition:none}', reduced, '%s: reduced motion — at once' % l)
            base = re.search(r'(?:^|\})\s*\.fab-menu\{([^}]*)\}', css).group(1)
            self.assertNotRegex(base, r'opacity|visibility', '%s: no hiding outside .fio' % l)
            self.assertNotRegex(html, r'class="fab-menu[^"]', '%s: markup unchanged (no state class)' % l)
            head = html.split('</head>')[0]
            self.assertEqual(head.count(seo.FIO_JS), 1, l)
            self.assertLess(head.index(seo.FIO_JS), head.index('<style>'), '%s: class before first paint' % l)
            self.assertEqual(seo.FIO_JS, "<script>'IntersectionObserver'in window&&document.documentElement.classList.add('fio')</script>")
            hero = re.search(r'<section class="hero">(.*?)</section>', html, re.S).group(1)
            for part in ('class="hero-zone"', '<img class="halal"', 'class="actions"'):
                self.assertIn(part, hero, '%s: %s is inside the observed .hero — the button cannot cover it' % (l, part))

    def test_one_observer_in_shared_code(self):
        js = seo.script_body(seo.FAB_JS)
        self.assertIn(js, seo.site_js()[1], 'in assets/site.<hash>.js (/, /kk/, /en/)')
        self.assertNotRegex(js, r'scroll|requestAnimationFrame|setInterval', 'no scroll handler')
        self.assertEqual(js.count('new IntersectionObserver('), 1)
        self.assertIn(".observe(h)", js)
        self.assertIn("querySelector('.hero')", js)

    def test_behaviour_in_node(self):
        node = find_node()
        if not node:
            self.skipTest('нет node')
        harness = r"""
const vm = require('vm'); const js = %s; const out = {};
function run(io, hero) {
  const cls = new Set(), seen = []; let cb = null;
  const fab = { classList: { add: c => cls.add(c), toggle: (c, on) => on ? cls.add(c) : cls.delete(c) } };
  const ctx = { document: { querySelector: s => s === '.fab-menu' ? fab : (s === '.hero' ? hero : null) } };
  if (io) ctx.IntersectionObserver = function (f) { cb = f; this.observe = el => seen.push(el); };
  ctx.window = ctx; vm.createContext(ctx); vm.runInContext(js, ctx);
  const states = [cls.has('on')];
  if (cb) for (const v of [true, false, true, false]) { cb([{ isIntersecting: v }]); states.push(cls.has('on')); }
  return { states, observed: seen.length, sameHero: seen[0] === hero };
}
out.io = run(true, { id: 'hero' }); out.noIo = run(false, { id: 'hero' }); out.noHero = run(true, null);
console.log(JSON.stringify(out));
""" % json.dumps(seo.script_body(seo.FAB_JS))
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'fab.js')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(harness)
            r = subprocess.run([node, f], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout.strip().splitlines()[-1])
        # hero on screen → hidden; scrolled past → shown; back up → hidden again
        self.assertEqual(got['io'], {'states': [False, False, True, False, True], 'observed': 1, 'sameHero': True})
        self.assertEqual(got['noIo']['states'], [False], 'no IntersectionObserver — no class fio either, the button shows')
        self.assertEqual(got['noHero']['states'], [True], 'no hero — shown at once')



TN_HARNESS = r"""
const vm = require('vm'); const js = process.argv[2] ? require('fs').readFileSync(process.argv[2], 'utf8') : '';
function make(opt) {
  const log = [], cls = new Set(), hs = {}, timers = []; let tid = 0, anim = null, fontsDone = null;
  const W = () => opt.set;
  const tx = () => anim && anim.playing !== undefined ? -37.5 : 0;     // the track may stand anywhere — only the difference counts
  const c = { getBoundingClientRect: () => ({ left: 16 + W() + tx() }) };
  const t = { offsetLeft: 16, getBoundingClientRect: () => ({ left: 16 + tx() }), querySelector: s => s === 'span' ? c : null };
  if (opt.animate !== false) t.animate = (kf, o) => {
    if (anim) log.push('second');
    anim = { kf, o, ct: 0, playing: true, cancelled: false,
             get currentTime() { return this.ct; }, set currentTime(v) { this.ct = v; },
             play() { this.playing = true; }, pause() { this.playing = false; }, cancel() { this.cancelled = true; this.playing = false; } };
    log.push(['animate', kf, o]); return anim;
  };
  const n = { clientWidth: opt.cw || 390, scrollLeft: 0, querySelector: s => s === '.tn' ? t : null,
              classList: { add: x => cls.add(x), toggle: (x, on) => on ? cls.add(x) : cls.delete(x) },
              addEventListener: (e, f, o) => { (hs[e] = hs[e] || []).push({ f, o }); } };
  const ctx = {
    document: { querySelector: s => s === '.top-nav' ? n : null,
                fonts: { ready: { then: f => { fontsDone = f; } } } },
    matchMedia: q => ({ matches: /reduce/.test(q) && !!opt.reduce }),
    getComputedStyle: el => ({ overflowX: el === n ? (opt.overflow || 'auto') : 'visible' }),
    setTimeout: (f, ms) => { timers.push({ id: ++tid, f, ms }); return tid; },
    clearTimeout: id => { const i = timers.findIndex(x => x.id === id); if (i >= 0) timers.splice(i, 1); },
    addEventListener: (e, f) => { (hs['win:' + e] = hs['win:' + e] || []).push({ f }); },
  };
  ctx.window = ctx; vm.createContext(ctx); vm.runInContext(js, ctx);
  const fire = (e, ev) => (hs[e] || []).forEach(h => h.f(ev || {}));
  const flush = () => { const ts = timers.splice(0); ts.forEach(x => x.f()); return ts.map(x => x.ms); };
  return { ctx, n, t, c, cls, hs, log, timers, fire, flush, get anim() { return anim; }, fonts: () => fontsDone && fontsDone(), opt };
}
const out = {};
let m = make({ set: 438, reduce: true });
out.reduce = { calls: m.log.length, mq: m.cls.has('mq'), hook: typeof m.ctx.dcTn, listeners: Object.keys(m.hs).length };
m = make({ set: 438, animate: false });
out.noWaapi = { mq: m.cls.has('mq'), hook: typeof m.ctx.dcTn };
m = make({ set: 438, overflow: 'visible' });
out.desktop = { calls: m.log.length, mq: m.cls.has('mq') };
m = make({ set: 300 });
out.fits = { calls: m.log.length, mq: m.cls.has('mq') };
m = make({ set: 437.6 });
const a = m.anim;
out.run = { kf: a.kf, dur: a.o.duration, it: a.o.iterations === Infinity, mq: m.cls.has('mq'), playing: a.playing,
            passive: m.hs.touchstart[0].o && m.hs.touchstart[0].o.passive === true,
            scrollPassive: m.hs.scroll[0].o && m.hs.scroll[0].o.passive === true };
const steps = [];
const st = () => steps.push([a.playing, m.timers.length]);
m.fire('touchstart'); st();                         // finger down — stops at once
a.ct = 1000; m.n.scrollLeft = 100;                  // the finger moved the row by 100 px
m.fire('touchend'); st();                           // let go — still stopped, resume is waiting
m.fire('scroll'); st();                             // momentum scroll — the wait starts again (one timer)
const waits = m.flush(); st();                      // quiet — goes on
out.touch = { steps: steps.slice(), waits, ct: a.ct, scrollLeft: m.n.scrollLeft };
steps.length = 0;
m.fire('pointerenter', { pointerType: 'touch' }); st();
m.fire('pointerenter', { pointerType: 'mouse' }); st();
m.fire('pointerleave', { pointerType: 'mouse' }); st(); m.flush(); st();
out.hover = steps.slice();
steps.length = 0;
a.ct = 2000; m.n.scrollLeft = 0;
m.fire('focusin', { target: { matches: s => false } }); st();
m.fire('focusin', { target: { matches: s => s === ':focus-visible' } }); st();
out.focus = { steps: steps.slice(), ct: a.ct, scrollLeft: m.n.scrollLeft };
m.fire('focusout'); m.n.scrollLeft = 0; m.flush();
steps.length = 0;
m.ctx.dcTn(false); st(); m.ctx.dcTn(true); st();
out.hero = steps.slice();
a.ct = 0; m.n.scrollLeft = 50; m.fire('scroll');      // a scroll while playing (no resume pending) — folded 0.8 s later
out.stray = { waiting: m.timers.length, playing: a.playing }; m.flush();
out.stray.ct = a.ct; out.stray.scrollLeft = m.n.scrollLeft;
m.fire('scroll'); out.stray.quiet = m.timers.length;       // the scroll event of scrollLeft = 0 — nothing to do
m.opt.set = 500; m.fonts();
out.fonts = { cancelled: a.cancelled, kf: m.anim.kf, dur: m.anim.o.duration, second: m.log.includes('second') };
m.opt.set = 500; (m.hs['win:resize'] || []).forEach(h => h.f());
out.resizeSame = m.log.filter(x => Array.isArray(x)).length;
console.log(JSON.stringify(out));
"""


class TestHeroPillsScroll(Base):
    """owner 17.12: hero pills scroll — on a 390 px phone the last section pill at the bottom of the hero (меню · акции ·
    адреса · о нас · вопросы) was cut off and a swipe did not move the row (owner's iPhone screenshot 17.12).
    Why: <header> lies over the photo with pointer-events:none (taps go through to the photo); only its a, button and
    details had pointer-events:auto — the scroller .top-nav did not, and iOS WebKit does not pan a scroller with
    pointer-events:none even from a child with auto (WebKit bug 183870). Now the scroller takes touches, and the row also
    scrolls by itself: one Web Animations transform on the track .tn (35 px/s, endless) over the pills and their copy
    (aria-hidden, links tabindex -1 — screen readers and the keyboard meet each section once). Pause: finger on the row,
    mouse over it, keyboard focus, hero off screen; resume 0.8 s after the last touch or scroll, from where the finger left
    it. Reduced motion, no JS, no Web Animations — no copy, no movement: a normal row to swipe. Computer (≥ 1024): chips in
    the header row as before (.tn{display:contents})."""
    DESK = '@media(min-width:1024px)'

    def css(self, html):
        return re.sub(r'/\*.*?\*/', '', html[html.index('<style>'):html.index('</style>')], flags=re.S)

    def test_copy_is_hidden_from_screen_readers_and_keyboard(self):
        for l, html in self.pages.items():
            m = re.search(r'<nav class="top-nav"[^>]*><span class="tn">(.*?)<span aria-hidden="true">(.*?)</span></span></nav>', html, re.S)
            self.assertIsNotNone(m, '%s: track = the links, then the copy as the last child' % l)
            first = re.findall(r'<a [^>]*>[^<]*</a>', m.group(1))
            copy = re.findall(r'<a [^>]*>[^<]*</a>', m.group(2))
            self.assertEqual(len(first), 5, l)
            self.assertEqual(re.sub(r'<a [^>]*>[^<]*</a>|\s', '', m.group(1)), '', '%s: only links before the copy' % l)
            self.assertEqual(''.join(copy), m.group(2), '%s: only links in the copy' % l)
            for a in first:
                self.assertNotRegex(a, r'tabindex|aria-hidden', '%s: the first set is the real one' % l)
            self.assertEqual(copy, ['<a tabindex="-1" ' + a[3:] for a in first], '%s: the copy = the same links (href, onclick, text) with tabindex -1' % l)
            self.assertEqual(seo.with_tn(html), html, '%s: the copy is as the generator builds it' % l)
            self.assertEqual(html.count('<span class="tn">'), 1, l)
        # the generator rebuilds the copy from the links in front of it
        ru = self.pages['ru']
        changed = seo.with_tn(ru.replace('<a href="#faq">Вопросы</a>\n', '<a href="#faq">Вопросы?</a>\n', 1))
        self.assertIn('<a tabindex="-1" href="#faq">Вопросы?</a></span></span></nav>', changed)

    def test_row_is_swipeable_and_nothing_blocks_touches(self):
        for l, html in self.pages.items():
            css = self.css(html)
            self.assertRegex(css, r'\nheader\{[^}]*pointer-events:none', '%s: the header lets taps through to the photo' % l)
            on = re.search(r'\nheader :is\(([^)]*)\)\{pointer-events:auto\}', css)
            self.assertIsNotNone(on, l)
            self.assertIn('.top-nav', on.group(1).split(','), '%s: the scroller itself takes touches (WebKit bug 183870)' % l)
            nav = css_rule(html, '.top-nav')
            self.assertIn('overflow-x:auto', nav, l)
            self.assertNotIn('pointer-events:none', nav, l)
            self.assertNotRegex(css, r'touch-action:\s*(?:none|pan-y|pinch-zoom)', '%s: no touch-action that stops a sideways pan' % l)
            # layers over the bottom of the hero: the shades take no touches; the header (with the row) is above the caption
            self.assertIn('pointer-events:none', css_rule(html, '.hero-cap::before'), l)
            self.assertIn('pointer-events:none', css_rule(html, '.hero-zone::before,.hero-zone::after'), l)
            z = lambda sel: int(re.search(r'z-index:(-?\d+)', css_rule(html, sel)).group(1))
            for sel in ('.hero-cap', '.hero-zone::before,.hero-zone::after'):
                self.assertGreater(z('header'), z(sel), '%s: %s is under the header' % (l, sel))
            self.assertRegex(css, r'\n\.tn,\.mq \.tn>span\{flex:none;display:flex;gap:var\(--s-8\)\}\n\.tn>span\{display:none\}\n',
                             '%s: the copy shows only with class mq (set by the script)' % l)
            self.assertNotRegex(css, r'\.tn[^{]*\{[^}]*(?:animation|transition|transform)', '%s: the movement is only in the script' % l)
            desk = css.split(self.DESK + '{', 1)[1]
            self.assertRegex(desk[:desk.index('\n}\n')], r'\n *\.tn\{display:contents\}\n', '%s: computer — chips as before' % l)

    def test_script_in_shared_code(self):
        js = seo.script_body(seo.TN_JS)
        self.assertIn(js, seo.site_js()[1], 'in assets/site.<hash>.js (/, /kk/, /en/)')
        self.assertIn('window.dcTn&&dcTn(v)', seo.script_body(seo.FAB_JS), 'the observer on .hero also stops the row')
        self.assertNotIn('IntersectionObserver', js, 'no second observer — the one on .hero is reused')
        self.assertNotRegex(js, r'requestAnimationFrame|setInterval', 'no per-frame code — the browser moves the row')
        self.assertLess(js.index('prefers-reduced-motion: reduce'), js.index('.animate('), 'reduced motion is checked first')

    def test_behaviour_in_node(self):
        node = find_node()
        if not node:
            self.skipTest('нет node')
        with tempfile.TemporaryDirectory() as d:
            h, f = os.path.join(d, 'tn.js'), os.path.join(d, 'code.js')
            with open(h, 'w', encoding='utf-8') as fh:
                fh.write(TN_HARNESS)
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(seo.script_body(seo.TN_JS))
            r = subprocess.run([node, h, f], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout.strip().splitlines()[-1])
        # reduced motion: nothing at all — no copy (no class mq), no animation, no listeners
        self.assertEqual(got['reduce'], {'calls': 0, 'mq': False, 'hook': 'undefined', 'listeners': 0})
        self.assertEqual(got['noWaapi'], {'mq': False, 'hook': 'undefined'}, 'no Web Animations — a normal row')
        self.assertEqual(got['desktop'], {'calls': 0, 'mq': False}, 'computer: the row is not a scroller — nothing moves')
        self.assertEqual(got['fits'], {'calls': 0, 'mq': False}, 'a set narrower than the row — no loop (it would show a hole)')
        run = got['run']
        self.assertEqual(run['kf'], [{'transform': 'none'}, {'transform': 'translateX(-437.6px)'}], 'one set to the left, unrounded: the copy takes its place')
        speed = 437.6 / (run['dur'] / 1000)
        self.assertTrue(30 <= speed <= 40, 'about 30–40 px/s: %.1f' % speed)
        self.assertTrue(run['it'] and run['mq'] and run['playing'] and run['passive'] and run['scrollPassive'], run)
        # finger: stops at once; after the last touch or scroll — waits 0.8 s, then goes on from where the finger left it
        d = run['dur']
        self.assertEqual(got['touch']['steps'], [[False, 0], [False, 1], [False, 1], [True, 0]])
        self.assertEqual(got['touch']['waits'], [800])
        self.assertAlmostEqual(got['touch']['ct'], (1000 + 100 / 437.6 * d) % d, places=6)
        self.assertEqual(got['touch']['scrollLeft'], 0, 'the hand scroll is folded into the animation')
        # mouse over the row stops it; a touch "pointerenter" does not (iOS taps)
        self.assertEqual(got['hover'], [[True, 0], [False, 0], [False, 1], [True, 0]])
        # keyboard focus (focus-visible) stops it and puts the track back to 0, the offset moves into scrollLeft
        self.assertEqual(got['focus']['steps'], [[True, 0], [False, 0]])
        self.assertEqual(got['focus']['ct'], 0)
        self.assertAlmostEqual(got['focus']['scrollLeft'], 2000 / d * 437.6, places=6)
        self.assertEqual(got['hero'], [[False, 0], [True, 0]], 'hero off screen — stopped; back — goes on')
        self.assertEqual(got['stray']['waiting'], 1)
        self.assertAlmostEqual(got['stray']['ct'], 50 / 437.6 * d, places=6)
        self.assertEqual((got['stray']['scrollLeft'], got['stray']['quiet']), (0, 0))
        self.assertEqual(got['fonts'], {'cancelled': True, 'kf': [{'transform': 'none'}, {'transform': 'translateX(-500px)'}],
                                        'dur': 500 / .035, 'second': True}, 'fonts ready — measured again')
        self.assertEqual(got['resizeSame'], 2, 'resize with the same width — the loop is not restarted')

    def test_kk_en_css_only_loses_whitespace(self):
        """/kk/ and /en/ (owner 17.12: hero pills scroll — room under the 80 KB limit): their inline CSS is the home page CSS
        subset with only meaningless whitespace removed (css_min) — compared token by token, a space inside a value or a
        selector (0 var(…), header :is(…), calc(a - b)) may not go"""
        src = seo.css_subset(self.pages['ru'])
        toks = lambda css: [re.sub(r'\s+', ' ', x) for x in re.findall(r'[{};,]|[^\s{};,]+(?:\s+[^\s{};,]+)*', css)]
        for l in ('kk', 'en'):
            html = self.pages[l]
            css = html[html.index('<style>') + 7:html.index('</style>')]
            got = css[css.index(':root{'):].strip()
            self.assertEqual(got, seo.css_min(src).strip(), l)
            self.assertEqual(toks(got), toks(src), '%s: only whitespace next to { } ; , differs' % l)
            self.assertNotIn('/*', got, l)
            self.assertLess(len(got.encode()), len(src.encode()), l)
        self.assertEqual(seo.css_min("a{content:'x ;  y'}\n  b {c: 0 var(--d) ,e}"), "a{content:'x ;  y'}\nb{c: 0 var(--d) ,e}")


WOFF2_TAGS = ('cmap head hhea hmtx maxp name OS/2 post cvt  fpgm glyf loca prep CFF  VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea '
              'vmtx BASE GDEF GPOS GSUB EBSC JSTF MATH CBDT CBLC COLR CPAL SVG  sbix acnt avar bdat bloc bsln cvar fdsc feat fmtx fvar gvar '
              'hsty just lcar mort morx opbd prop trak Zapf Silf Glat Gloc Feat Sill')


def woff2_metrics(path):
    """vertical metrics of a WOFF2 font (head, hhea, OS/2 are stored untransformed in the one brotli stream); the same
    numbers as fontTools 4.69 gives for assets/fonts/onest-*.woff2 (checked 17.12)"""
    import brotli, struct
    tags = [WOFF2_TAGS[i:i + 4] for i in range(0, len(WOFF2_TAGS), 5)]
    with open(path, 'rb') as f:
        b = f.read()
    assert b[:4] == b'wOF2', path
    pos, tables = 48, []

    def u128(p):
        v = 0
        for i in range(5):
            v = v << 7 | b[p + i] & 127
            if not b[p + i] & 128:
                return v, p + i + 1
    for _ in range(struct.unpack('>H', b[12:14])[0]):
        flags = b[pos]
        pos += 1
        tag = tags[flags & 63] if flags & 63 != 63 else b[pos:pos + 4].decode()
        pos += 4 if flags & 63 == 63 else 0
        size, pos = u128(pos)
        if (tag in ('glyf', 'loca')) == (flags >> 6 == 0):         # transformed: glyf/loca with version 0, others with 1–3
            size, pos = u128(pos)
        tables.append((tag, size))
    data, off, t = brotli.decompress(b[pos:pos + struct.unpack('>I', b[20:24])[0]]), 0, {}
    for tag, size in tables:
        t[tag], off = data[off:off + size], off + size
    o = t['OS/2']
    asc, desc, gap = struct.unpack('>hhh', t['hhea'][4:10])
    ta, td, tg = struct.unpack('>hhh', o[68:74])
    return {'upm': struct.unpack('>H', t['head'][18:20])[0], 'hhea': (asc, -desc, gap), 'typo': (ta, -td, tg),
            'use_typo': bool(struct.unpack('>H', o[62:64])[0] & 128), 'xh': struct.unpack('>h', o[86:88])[0]}


class TestFabOptical(Base):
    """owner 17.12 (screenshot 09.27.07): the label of the floating «меню» «сидит криво, не ровно» — it sat lower than the ≡
    icon. Lower-case labels (меню, мәзір, menu) have no ascenders: the eye centres the x-height band, while a 16 px line box
    centres the whole em of Onest. Onest (all four woff2 subsets, read from the files below): unitsPerEm 1000, ascent 970,
    descent 305 (hhea = OS/2 typo, USE_TYPO_METRICS on, lineGap 0), x-height 527, cap height 707. At 16 px with line-height 1
    the content area is 20.4 px, the baseline 13.32 px below the line top, the x-height 8.43 px: the middle of the x-height
    is 9.10 px below the line top — 1.10 px under the middle of the line (on the screenshot: 4 device px = 1.3 px at 3x).
    Fix: bottom padding 2.2 px (the pair goes up 1.1 px) and icon margin-top 2.2 px (the icon goes back down) — the icon
    centre, the x-height centre and the centre of the 44 px pill are the same line (±0.25 px)."""
    ONEST = {'upm': 1000, 'hhea': (970, 305, 0), 'typo': (970, 305, 0), 'use_typo': True, 'xh': 527}

    def test_metrics_from_the_font_files(self):
        try:
            import brotli  # noqa: F401
        except ImportError:
            self.skipTest('нет brotli — WOFF2 не прочитать')
        import glob
        files = glob.glob(os.path.join(ROOT, 'assets', 'fonts', 'onest-*.woff2'))
        self.assertEqual(len(files), 4)
        for f in files:
            self.assertEqual(woff2_metrics(f), self.ONEST, os.path.basename(f))

    def test_icon_and_x_height_on_one_line(self):
        m = self.ONEST
        for l, html in self.pages.items():
            css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>'):html.index('</style>')], flags=re.S)
            fab = re.search(r'(?:^|\})\s*\.fab-menu\{([^}]*)\}', css).group(1)
            ic = re.search(r'(?:^|\})\s*\.fab-menu \.ic\{([^}]*)\}', css).group(1)
            px = lambda body, prop: float(re.search(r'(?:^|;)%s:([\d.]+)px' % prop, body).group(1))
            self.assertIn('height:var(--h-btn-sm)', fab, l)
            self.assertIn('align-items:center', fab, l)
            self.assertIn('line-height:1;', fab, l)
            fs, H, pill = px(fab, 'font-size'), 44.0, re.search(r'(?:^|;)padding:0 var\(--s-24\) ([\d.]+)px(?:;|$)', fab)
            self.assertIsNotNone(pill, '%s: bottom padding lifts the label' % l)
            pb, size, mt = float(pill.group(1)), px(ic, 'width'), px(ic, 'margin-top')
            self.assertEqual(px(ic, 'height'), size, l)
            box = H - pb                                              # content box (border-box, no border)
            icon_c = (box - (size + mt)) / 2 + mt + size / 2          # flex centre of the icon's margin box
            line_top = (box - fs) / 2                                 # the label's line box: 1 × font-size
            k = fs / m['upm']
            asc, desc = m['typo'][0] * k, m['typo'][1] * k
            base = line_top + (fs - asc - desc) / 2 + asc             # half-leading + ascent
            x_c = base - m['xh'] * k / 2
            self.assertAlmostEqual(icon_c, x_c, delta=.25, msg='%s: icon %.2f vs x-height %.2f' % (l, icon_c, x_c))
            self.assertAlmostEqual(x_c, H / 2, delta=.25, msg='%s: the pair is centred in the pill (%.2f)' % (l, x_c))
        # ≡ is symmetric in its box: lines at 7, 12, 17 of 24 — its centre is the box centre
        self.assertIn('<symbol id="i-menu" viewBox="0 0 24 24"', self.pages['ru'])
        self.assertIn('<path d="M4 7h16M4 12h16M4 17h16"/>', self.pages['ru'])


class TestFooterClearsFab(Base):
    """owner 17.12 (screenshot 09.27.07): at the very bottom of the page the floating «меню» covered the footer's last line
    («© 2026 Del Cappuccino · Приложение … (DISI TREID, TOO)»). On that phone the browser's floating bottom bar covers the
    end of the page (~97 px: the button stood 113 px above the end of the page instead of 16) and does not report it in
    env(safe-area-inset-bottom). The last line must end above the button at the bottom of the page: footer room under it ≥
    button offset + button height + a gap + such a bar; the safe area is added to both (the button rises by it too). The
    page ends with the footer: after it only fixed layers (the button, the branch sheet, the menu)."""
    BAR, GAP = 97, 16

    def test_last_line_above_the_button(self):
        for l, html in self.pages.items():
            css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>'):html.index('</style>')], flags=re.S)
            root = dict(re.findall(r'(--[\w-]+):\s*([^;]+?)\s*;', re.search(r':root\{(.*?)\}', css, re.S).group(1)))
            fab = re.search(r'(?:^|\})\s*\.fab-menu\{([^}]*)\}', css).group(1)
            self.assertIn('bottom:calc(var(--s-16) + env(safe-area-inset-bottom))', fab, l)
            self.assertIn('height:var(--h-btn-sm)', fab, l)
            lift, height = int(root['--s-16'][:-2]), int(root['--h-btn-sm'][:-2])
            foot = css_rule(html, 'footer')
            room = re.search(r'padding:var\(--s-24\) 0 calc\((\d+)px \+ env\(safe-area-inset-bottom\)\);', foot)
            self.assertIsNotNone(room, '%s: phone footer room counts the safe area' % l)
            self.assertGreaterEqual(int(room.group(1)), lift + height + self.GAP + self.BAR,
                                    '%s: the last footer line ends above «меню» even under a floating browser bar' % l)
            mob = ''.join(re.findall(r'@media\(max-width:(?:1023|680)px\)\{(.*?\})\s*\}', css, re.S))
            self.assertNotRegex(mob, r'(?:^|\})\s*footer\{', '%s: no phone rule takes the room back' % l)
            self.assertRegex(html, r'<p class="f-co">[^<]*</p>\s*</div>\s*</footer>', '%s: «© …» is the last line of the footer' % l)
            # top-level elements after the footer (they start a line): each one is a fixed layer
            tail = re.sub(r'<script\b.*?</script>', '', html[html.index('</footer>') + 9:], flags=re.S)
            top = re.findall(r'\n<(\w+)([^>]*)>', tail)
            self.assertTrue(top, l)
            for tag, attrs in top:
                if tag in ('body', 'html'):
                    continue
                cls = re.search(r'class="([\w-]+)', attrs)
                self.assertIsNotNone(cls, '%s: <%s%s> after the footer' % (l, tag, attrs[:40]))
                rule = re.search(r'(?:^|\})\s*\.%s\{([^}]*)\}' % cls.group(1), css)
                self.assertIn('position:fixed', rule.group(1), '%s: .%s after the footer is a fixed layer' % (l, cls.group(1)))

class TestBranchCards(Base):
    def test_card_structure(self):
        """карточка точки: белая (радиус 20, без рамки) на полосе surface; название и часы пилюлей (accent-soft, текст
        accent-dk), адрес, удобства; кнопки позвонить · WhatsApp · маршрут (события loc_*), у bakery — «Меню»; ближайшая —
        первой, с кольцом акцента и «ближайшая к вам» (tools/near.js, текст — в разметке на языке страницы); компьютер — 3 колонки"""
        for l, html in self.pages.items():
            loc = re.search(r'<section class="locations sec" id="locations">(.*?)</section>', html, re.S).group(1)
            self.assertIn('<p class="near-tag" hidden>%s</p>' % self.i18n[l]['home']['near'], loc, l)
            cards = re.findall(r'<div class="loc-card">\n *<div class="lc-head"><small>[^<]+</small><span class="lc-hrs">[^<]+</span></div>\n *<h3>[^<]+</h3>'
                               r'.*?<div class="loc-links">(.*?)</div>', loc, re.S)
            self.assertEqual(len(cards), 5, l)
            for links in cards:
                evs = re.findall(r"track\('(loc_\w+)'", links)
                self.assertEqual(evs[:3], ['loc_call', 'loc_wa', 'loc_route'], l)
        css = re.sub(r'/\*.*?\*/', '', self.pages['ru'])
        rule = lambda sel: css_rule(self.pages['ru'], sel)
        self.assertIn('border-radius:var(--r-md);background:var(--c-bg)', rule('.loc-card'))
        self.assertIn('outline:2px solid var(--c-accent)', rule('.loc-card.near'))
        self.assertIn('background:var(--c-accent-soft);color:var(--c-accent-dk)', rule('.lc-hrs'))
        self.assertIn('.loc-grid{grid-template-columns:repeat(3,minmax(0,1fr))', css)
        near = read('tools/near.js')
        self.assertIn("near.c.className += ' near';", near)
        self.assertIn("d.querySelector('.near-tag')", near)
        self.assertIn('window.dcPick', near)


SHEET_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const { html } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const els = {};
const el = id => ({ id, innerHTML: '', textContent: '', style: { setProperty() {}, removeProperty() {} }, dataset: {}, scrollTop: 0,
  classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {}, removeEventListener() {},
  appendChild(x) { return x; }, insertAdjacentHTML() {}, contains() { return false; }, getAttribute() { return null; }, scrollIntoView() {},
  querySelector() { return el('q'); }, querySelectorAll() { return []; }, getBoundingClientRect() { return { top: 0, bottom: 0 }; },
  scrollTo() {}, setAttribute() {}, removeAttribute() {}, focus() {}, closest() { return null; } });
const document = { getElementById: id => els[id] || (els[id] = el(id)), querySelector: () => el('q'), querySelectorAll: () => [],
  addEventListener() {}, createElement: () => el('x'), body: el('body'), documentElement: el('html'), head: el('head'), activeElement: null };
const ctx = { document, console, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: () => 0, requestIdleCallback: () => 0,
  matchMedia: () => ({ matches: true, addEventListener() {}, addListener() {} }), IntersectionObserver: function () { return { observe() {} }; },
  fetch: () => new Promise(() => {}), localStorage: { getItem: () => null, setItem() {} }, navigator: {},
  location: { hash: '', pathname: '/', search: '' }, history: { replaceState() {} }, addEventListener() {}, scrollTo() {} };
ctx.window = ctx; vm.createContext(ctx);
scripts.forEach(s => vm.runInContext(s, ctx));
const out = {};
for (const intent of ['book', 'route']) {
  vm.runInContext("openModal('" + intent + "')", ctx);
  out[intent] = els['branch-list'].innerHTML;
}
// выбор строки: кольцо и галочка переходят на неё, aria-expanded — следом
const rows = [0, 1].map(i => { const cls = new Set(i ? [] : ['on']), attrs = {};
  const btn = { setAttribute: (k, v) => { attrs[k] = String(v); } };
  const r = { classList: { toggle: (c, on) => on ? cls.add(c) : cls.delete(c) }, firstElementChild: btn, _cls: cls, _a: attrs };
  btn.parentNode = r; return r; });
els['branch-list'].querySelectorAll = s => s === '.branch-row' ? rows : [];
els['branch-list'].onclick({ target: { closest: s => s === '.br-pick' ? rows[1].firstElementChild : null } });
out.pick = rows.map(r => [r._cls.has('on'), r._a['aria-expanded']]);
console.log(JSON.stringify(out));
"""


class TestSheet(Base):
    def test_sheet_css(self):
        """нижний лист как в приложении: светлое стекло, верх 40 (на ≥ 640 — окно по центру), строки белые 18, выбранная —
        кольцо акцента и галочка; крестик — белый круг; без JS листа нет (его открывают кнопки кода)"""
        css = re.sub(r'/\*.*?\*/', '', self.pages['ru'])
        rule = lambda sel: css_rule(self.pages['ru'], sel)
        self.assertIn('border-radius:var(--r-sheet) var(--r-sheet) 0 0;background:var(--c-glass-plain)', rule('.sheet'))
        self.assertEqual(re.search(r'--r-sheet:\s*(\d+px)', css).group(1), '40px')
        self.assertIn('border-radius:18px;background:var(--c-bg)', rule('.branch-row'))
        self.assertIn('outline:2px solid var(--c-accent)', rule('.branch-row.on'))
        self.assertIn('background:var(--c-accent)', rule('.on .br-dot'))
        self.assertIn('.on .br-acts{display:grid}', css)
        self.assertIn('<div class="modal" id="modal" role="dialog" aria-modal="true" aria-labelledby="modal-h"', self.pages['ru'])

    def test_sheet_rows_in_node(self):
        node = find_node()
        if not node:
            self.skipTest('нет node')
        with tempfile.TemporaryDirectory() as d:
            h, data = os.path.join(d, 'h.js'), os.path.join(d, 'data.json')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(SHEET_HARNESS)
            with open(data, 'w', encoding='utf-8') as f:
                json.dump({'html': as_run(self.pages['ru'])}, f)
            r = subprocess.run([node, h, data], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout)
        n = len(re.findall(r"\{n:'\d+ · ", re.search(r'const BRANCHES = \[(.*?)\n\];', self.pages['ru'], re.S).group(1)))
        for intent, first in (('book', 'modal_wa'), ('route', 'modal_route')):
            rows = re.findall(r'<div class="branch-row( on)?">\s*<button class="br-pick" type="button" aria-expanded="(\w+)">(.*?)</button>\s*'
                              r'<div class="br-acts">(.*?)</div>\s*</div>', got[intent], re.S)
            self.assertEqual(len(rows), n, intent)
            self.assertEqual([(on, ex) for on, ex, _, _ in rows], [(' on', 'true')] + [('', 'false')] * (n - 1), '%s: выбрана первая' % intent)
            for _, _, pick, acts in rows:
                self.assertRegex(pick, r'<span class="bn"><b>[^<\d][^<]*</b><small>[^<]+ · [^<]+</small></span><span class="br-dot" aria-hidden="true"></span>$')
                evs = re.findall(r"track\('(modal_\w+)'", acts)
                self.assertEqual(evs[0], first, '%s: главное действие во всю ширину' % intent)
                self.assertEqual(sorted(evs[:3]), ['modal_call', 'modal_route', 'modal_wa'], intent)
                self.assertRegex(acts, r'^<a class="btn small(?: wa)?" ', 'первая — акцентная')
            self.assertEqual(sum('modal_menu' in a for _, _, _, a in rows), 1, 'у bakery — «Меню»')
        self.assertEqual(got['pick'], [[False, 'false'], [True, 'true']], 'нажатие переносит выбор на строку')


if __name__ == '__main__':
    unittest.main()
