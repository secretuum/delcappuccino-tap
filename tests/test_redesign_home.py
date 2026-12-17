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
        for f in ('latte-pour.0aa34e2d.webm', 'latte-pour.eaff9eed.mp4', 'latte-pour-poster.eace987c.webp'):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, 'assets', f)), f)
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
    (or without IntersectionObserver) the button is there as before. The 88 px reserve under the footer stays
    (test_redesign.test_fab_menu_right_corner)."""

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
