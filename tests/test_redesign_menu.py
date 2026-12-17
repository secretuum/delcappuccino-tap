"""Menu overlay, dish card and text menus in the app style (owner 16.12: approved draft Menu, MenuDesktop, Dish).

Guards: the flavour of every tab (kitchen — kitchen, bar — coffee, desserts — dessert, frozen — base), no cream, photo tiles
only for items with a photo in menu/cards.json and plain rows for the rest, KBJU only when the data fits the chosen size,
the size segment and its prices, the entry point other zones use (openMenu → loadCards → openCard), and the order button —
inactive until the iPhone app (owner 16.12). Checks run on a stub DOM in node, without a browser."""
import json
import os
import re
import subprocess
import tempfile
import unittest

from test_redesign import as_run, find_node, read, style

FL = {'kitchen': 'kitchen', 'bar': 'coffee', 'dessert': 'dessert', 'frozen': 'base'}
TEXT_MENUS = ('menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html')
NB = ' '

HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const { html, cards } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const els = {};
const el = id => ({ id, innerHTML: '', textContent: '', hidden: true, className: '', style: { setProperty() {}, removeProperty() {} }, dataset: {},
  scrollTop: 0, offsetHeight: 0, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {},
  removeEventListener() {}, appendChild(x) { return x; }, insertAdjacentHTML() {}, contains() { return false; }, getAttribute() { return null; },
  scrollIntoView() {}, querySelector(sel) { return (this._q = this._q || {})[sel] || (this._q[sel] = el(sel)); }, querySelectorAll() { return []; },
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }, scrollTo() {}, setAttribute() {}, removeAttribute() {}, focus() {},
  closest() { return null; }, play() { return Promise.resolve(); }, pause() {} });
const document = { getElementById: id => els[id] || (els[id] = el(id)), querySelector: () => el('q'), querySelectorAll: () => [],
  addEventListener() {}, createElement: () => el('x'), body: el('body'), documentElement: el('html'), head: el('head'), readyState: 'loading', activeElement: null };
const ctx = { document, console, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: () => 0, requestIdleCallback: () => 0,
  matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), IntersectionObserver: function () { return { observe() {} }; },
  fetch: () => Promise.resolve({ ok: true, json: () => Promise.resolve(cards) }), localStorage: { getItem() { return null; }, setItem() {} },
  navigator: {}, location: { hash: '', pathname: '/', search: '' }, history: { replaceState() {} }, addEventListener() {}, scrollTo() {}, Image: function () {} };
ctx.window = ctx; vm.createContext(ctx);
scripts.forEach(s => vm.runInContext(s, ctx));
const R = code => vm.runInContext(code, ctx);
const box = () => els['mm-card-box'].innerHTML;
(async () => {
  const out = {};
  // entry point of other zones (redesign-home openDish): the menu opens, cards load, the card opens
  R("openMenu()");
  out.entry = await R("loadCards().then(() => openCard('Рибай на кости'))");
  out.entryCard = box(); out.entryHidden = els['mm-card'].hidden;
  R("closeCard()");
  out.feed = {}; out.tabs = {}; out.cats = {}; out.items = {};
  for (const mode of ['cafe', 'togo']) {
    R(`switchMenuMode('${mode}')`);
    out.feed[mode] = els['mm-cols'].innerHTML; out.tabs[mode] = els['mm-tabs'].innerHTML; out.cats[mode] = [];
    for (const t of Object.keys(MENU_MODES_()[mode].tabs)) { R(`switchMenuTab('${t}')`); out.cats[mode].push([t, els['mm-cats'].className]); }
    out.items[mode] = R(`(() => { const o = []; for (const [t, secs] of Object.entries(MENU_MODES[${JSON.stringify(mode)}].tabs)) for (const s of secs)
      for (const it of s.items) { const k = cardKey(it.n, s.t); o.push([t, s.t, it.n, !!(k && CARDS[k].img), !!k, (it.m || []).includes('hit')]); } return o; })()`);
  }
  R("switchMenuMode('cafe')");
  const open = (n, sec) => R(`openCard(${JSON.stringify(n)}, null, ${JSON.stringify(sec)})`) && box();
  out.cap = [open('Капучино', 'Классический кофе')];
  for (const i of [1, 2]) { R(`pickSize(${i})`); out.cap.push({ k: els['mm-card-k'].innerHTML, pr: els['mm-card-pr'].innerHTML }); }
  R("closeCard()");
  out.esp = [open('Эспрессо / Доппио', 'Классический кофе')]; R("pickSize(1)"); out.esp.push(els['mm-card-k'].innerHTML); R("closeCard()");
  out.tea = [open('Ташкентский', 'Авторские чаи')]; R("pickSize(1)"); out.tea.push({ k: els['mm-card-k'].innerHTML, pr: els['mm-card-pr'].innerHTML }); R("closeCard()");
  out.mors = open('Морс клюквенный', 'Напитки'); R("closeCard()");
  out.kurica = open('Курица гриль', 'Блюда на гриле'); R("closeCard()");
  R("switchMenuLang('kk')"); out.kkTea = open('Ташкентский', 'Авторские чаи'); R("closeCard()");
  R("switchMenuLang('en')"); out.enCap = open('Капучино', 'Классический кофе'); R("closeCard(); switchMenuLang('ru')");
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
""".replace('MENU_MODES_()', '(() => R("MENU_MODES"))()')


def esc_a(s):
    """escA from tools/home.js"""
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')


class TestMenuInNode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        node = find_node()
        if not node:
            raise unittest.SkipTest('нет node')
        with tempfile.TemporaryDirectory() as d:
            h, data = os.path.join(d, 'm.js'), os.path.join(d, 'data.json')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(HARNESS)
            with open(data, 'w', encoding='utf-8') as f:
                json.dump({'html': as_run(read('index.html')), 'cards': json.loads(read('menu/cards.json'))}, f)
            r = subprocess.run([node, h, data], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise AssertionError(r.stderr[-1500:])
        cls.got = json.loads(r.stdout)

    def test_flavour_per_tab(self):
        """tab pill, anchor row and part — the flavour of their tab, in both modes"""
        for mode, tabs in self.got['tabs'].items():
            pills = re.findall(r'<button class="mm-tab mm-fl-(\w+)(?: on)?" type="button" onclick="switchMenuTab\(\'(\w+)\'\)">', tabs)
            self.assertEqual(sorted(pills), sorted((FL[t], t) for t in dict(self.got['cats'][mode])), mode)
            for t, cls in self.got['cats'][mode]:
                self.assertEqual(cls, 'mm-cats mm-fl-' + FL[t], '%s %s: anchors in the tab flavour' % (mode, t))
            parts = re.findall(r'<section class="mm-part mm-fl-(\w+)" id="mm-part-(\w+)"', self.got['feed'][mode])
            self.assertTrue(parts, mode)
            self.assertEqual(parts, [(FL[t], t) for _, t in parts], mode)

    def test_tiles_only_with_photo_rows_for_the_rest(self):
        """an item with a photo in menu/cards.json — a tile (a section hit — the big card); without a photo — a plain row; no invented photos"""
        for mode, items in self.got['items'].items():
            feed = self.got['feed'][mode]
            tiles = re.findall(r'<div class="mm-(?:pc|hit)" data-n="([^"]*)" data-sec="([^"]*)">', feed)
            rows = re.findall(r'<div class="mm-it(?: has-card)?"(?: data-n="([^"]*)" data-sec="([^"]*)")?>', feed)
            with_pic = [(esc_a(n), esc_a(s)) for _, s, n, pic, _, _ in items if pic]
            self.assertEqual(sorted(tiles), sorted(with_pic), '%s: tiles = items with a photo' % mode)
            self.assertEqual(len(rows), len(items) - len(with_pic), '%s: the rest — rows' % mode)
            self.assertEqual(sorted(r for r in rows if r[0]), sorted((esc_a(n), esc_a(s)) for _, s, n, pic, card, _ in items if card and not pic),
                             '%s: rows with a card (no photo) still open it' % mode)
            self.assertNotRegex(''.join(re.findall(r'<div class="mm-it.*?<span class="sp"></span>', feed, re.S)), r'<img|#i-photo')
            # the big card: one per section at most, the first hit with a photo, with the «хит» sticker
            hit_items = {(esc_a(n), esc_a(s)) for _, s, n, pic, _, hit in items if pic and hit}
            for sec in re.findall(r'<section class="mm-sec.*?</section>', feed, re.S):
                hits = re.findall(r'<div class="mm-hit" data-n="([^"]*)" data-sec="([^"]*)">', sec)
                self.assertLessEqual(len(hits), 1)
                self.assertTrue(set(hits) <= hit_items, hits)
            self.assertTrue(hit_items and re.search(r'<div class="mm-hit"', feed), mode)
            for ph in re.findall(r'<div class="mm-hit"[^>]*><div class="ph">(.*?)</div>', feed):
                self.assertIn('<span class="sticker">хит</span>', ph)

    def test_entry_point(self):
        """other zones open a dish so: openMenu(); loadCards().then(() => openCard(name)) — signatures unchanged"""
        self.assertTrue(self.got['entry'])
        self.assertFalse(self.got['entryHidden'])
        self.assertIn('<h3 class="mm-card-t" id="mm-card-t">Рибай на кости</h3>', self.got['entryCard'])
        js = read('tools/home.js')
        for sig in ('function openMenu(mode){', 'function loadCards(){', 'function openCard(name, opener, sec){'):
            self.assertIn(sig, js)

    def test_size_segment_and_prices(self):
        """sizes — a segment from the price tiers (labels: the volume, else the section note); the bar shows the chosen price"""
        cap = self.got['cap']
        self.assertIn('<div class="seg mm-sizes" role="group" aria-label="Объём"><button type="button" class="seg-btn on" aria-pressed="true" '
                      'data-size="0">200 мл</button><button type="button" class="seg-btn" aria-pressed="false" data-size="1">300 мл</button>'
                      '<button type="button" class="seg-btn" aria-pressed="false" data-size="2">400 мл</button></div>', cap[0])
        self.assertIn('id="mm-card-pr"><b>1%s400&nbsp;₸</b></span>' % NB, cap[0])
        self.assertEqual(cap[1]['pr'], '<b>1%s500&nbsp;₸</b>' % NB)
        self.assertEqual(cap[2]['pr'], '<b>1%s700&nbsp;₸</b>' % NB)
        self.assertIn('data-size="0">чашка 330 мл</button>', self.got['tea'][0], 'no volume — labels from the section note')
        self.assertIn('data-size="1">чайник 900 мл</button>', self.got['tea'][0])
        self.assertEqual(self.got['tea'][1]['pr'], '<b>2%s700&nbsp;₸</b>' % NB)
        self.assertIn('data-size="0">кесе 330 мл</button>', self.got['kkTea'], 'labels in the menu language')
        self.assertIn('data-size="1">1 л</button>', self.got['mors'])
        self.assertIn('aria-label="Size"', self.got['enCap'])
        self.assertNotIn('mm-sizes', self.got['kurica'], 'one price — no segment')

    def test_kbju_only_with_data(self):
        """KBJU tiles only when the card has them for the chosen size (w of the card = the size); est — «по оценке»"""
        cap = self.got['cap']
        self.assertIn('<p class="mm-card-kn">за 200 мл · по оценке</p>', cap[0])
        self.assertEqual(cap[1]['k'], '', '300 мл: the card data is for 200 мл — no tiles')
        self.assertEqual(cap[2]['k'], '')
        self.assertIn('<div class="mm-card-k">', self.got['esp'][0], 'espresso 25 мл — the data size')
        self.assertEqual(self.got['esp'][1], '', 'doppio 50 мл — no data')
        self.assertIn('<div id="mm-card-k"></div>', self.got['tea'][0], 'tea: w 427 мл fits neither 330 мл nor 900 мл — hidden')
        self.assertEqual(self.got['tea'][1]['k'], '')
        self.assertIn('<div class="mm-card-k">', self.got['mors'], 'морс 300 мл — the data size')
        self.assertIn('<div id="mm-card-k"></div>', self.got['kurica'], 'no KBJU in the card — no tiles')
        self.assertNotRegex(self.got['kurica'], r'ккал|mm-card-kn')

    def test_order_button_inactive(self):
        """owner 16.12: inactive until the iPhone app — a disabled button, not a link, no cta_order; the link and the switch — one place"""
        for c in (self.got['entryCard'], self.got['cap'][0], self.got['kurica'], self.got['enCap']):
            self.assertRegex(c, r'<div class="mm-card-bar"><span class="mm-card-p" id="mm-card-pr">.*</span>'
                                r'<button type="button" class="btn secondary mm-buy" disabled>[^<]+ <small>[^<]+</small></button></div>$')
            self.assertNotRegex(c, r'<a [^>]*mm-buy|cta_order|href=')
        self.assertIn('disabled>Order in the app <small>soon</small></button>', self.got['enCap'])
        js = read('tools/home.js')
        self.assertIn("/* order in the app: owner 16.12: inactive until the iPhone app; to turn on: ORDER_ON=1 */\n"
                      "const ORDER_ON=0, ORDER_APP='https://delcappuccino.kz/';", js)
        self.assertEqual(js.count('ORDER_APP'), 2, 'the app link — in one place')


class TestMenuStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.css = re.sub(r'/\*.*?\*/', '', style(cls.html), flags=re.S)
        a, b = cls.html.index('/* ── MENU OVERLAY'), cls.html.index('/* появление и уход (11.11)')
        cls.menu_css = re.sub(r'/\*.*?\*/', '', cls.html[a:b], flags=re.S)

    def test_flavour_classes(self):
        root = re.search(r':root\{(.*?)\}', self.css, re.S).group(1)
        for fl in set(FL.values()):
            for t in ('', '-soft', '-ink'):
                self.assertIn('--fl-%s%s:' % (fl, t), root)
            self.assertIn('.mm-fl-%s{--mf:var(--fl-%s);--mf-s:var(--fl-%s-soft);--mf-i:var(--fl-%s-ink)}' % (fl, fl, fl, fl), self.css)

    def test_no_cream(self):
        """the menu on white and surface: no cream under photos (the old #EDE4D4), sticker ink from --c-on-highlight"""
        self.assertNotRegex(self.menu_css, r'(?i)#EDE4D4|#FEF1E7|#F7E7D8|cream|#3A2A05')
        rule = lambda sel: re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', self.css).group(1)
        for sel in ('.mm-grid .ph', '.mm-card-pic', '.mm-card-k div'):
            self.assertIn('background:var(--c-surface)', rule(sel), sel)
        self.assertIn('color:var(--c-on-highlight)', rule('.sticker'))

    def test_no_floating_order_bar(self):
        """owner 16.12: no floating «заказать в приложении» bar in the overlay (an inactive bar would only cover the menu)"""
        overlay = self.html[self.html.index('<div class="menu-modal"'):self.html.index('<div class="mm-pop"')]
        self.assertNotRegex(overlay, r'(?i)заказать|delcappuccino\.kz|cta_order')

    def test_text_menus(self):
        """text menus: tab pills and part headings in the tab flavour, the order button in the footer — inactive"""
        main_disabled = re.search(r'(?:^|\})\.btn:disabled\{([^}]*)\}', self.css).group(1)
        for p in TEXT_MENUS:
            page = read(p)
            for t, fl in FL.items():
                if 'id="%s"' % t in page:
                    self.assertIn('<a class="fl-%s" href="#%s">' % (fl, t), page, p)
            self.assertIn('<div class="fl-coffee">', page, p)
            self.assertNotIn("track('cta_order'", page, p)
            self.assertRegex(page, r'<button type="button" class="btn secondary" disabled>[^<]+ <small>[^<]+</small></button>', p)
            self.assertIn('.btn:disabled{%s}' % main_disabled, style(page), '%s: the rule of the main page as is' % p)


class TestCardFixes1712(unittest.TestCase):
    """owner 17.12 on a phone screenshot of the dish card: (A) the photo did not fill the width — the × stood in its own column
    with an empty strip under it; «пусть лучше крестик будет на фото маленький аккуратный»; (B) the inactive «заказать в
    приложении · скоро» wrapped into two lines with «скоро» floating to the right"""
    # advance widths of the labels in Onest 500, in em (measured from assets/fonts/onest-300-600-*.woff2 at wght 500, 17.12),
    # and the widest price in the bar: «<s>7 200</s> 3 990 ₸» (15 px 400 + 20 px 600 tabular) — Рибай / Ти-бон, px
    LABEL_EM = {'ru': ('Заказать в приложении', 11.432), 'kk': ('Қосымшада тапсырыс беру', 13.245), 'en': ('Order in the app', 7.509)}
    WIDEST_PRICE = 121

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.css = re.sub(r'/\*.*?\*/', '', style(cls.html), flags=re.S)
        cls.wide = re.search(r'@media\(min-width:681px\)\{(.*?)\}@media', cls.css).group(1)

    def rules(self, sel, css=None):
        """bodies of every top-level rule with exactly this selector, joined (a selector may have several rules)"""
        return ';'.join(re.findall(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css or self.css))

    def px(self, body, prop):
        vals = re.findall(r'(?:^|;)' + re.escape(prop) + r':(-?[\d.]+)px', body)
        self.assertTrue(vals, '%s: no %s' % (body, prop))
        return float(vals[-1])

    def test_photo_full_width(self):
        pic = self.rules('.mm-card-pic')
        self.assertNotIn('aspect-ratio', pic, 'aspect-ratio + max-height narrowed the photo and left an empty strip')
        self.assertNotIn('max-height', pic)
        self.assertIn('margin:10px var(--s-16) 0', pic, 'the sheet width minus 16 px on each side')
        self.assertIn('height:min(calc(100vw - 32px),528px,48vh);height:min(calc(100vw - 32px),528px,48dvh)', pic,
                      'at most a square of the full width (the sheet is up to 560 px), at most 48 % of the screen')
        self.assertIn('border-radius:var(--r-lg)', pic)
        self.assertIn('--r-lg:28px', self.css, 'radius 28 as in the draft')
        self.assertIn('.mm-card-box.pic .mm-card-pic{grid-row:1/3;height:auto;margin:var(--s-16)}', self.wide,
                      'desktop: the photo column on the left, full height')

    def test_close_small_on_photo(self):
        x = self.rules('.mm-card-x')
        top, right, pad = self.px(x, 'top'), self.px(x, 'right'), self.px(x, 'padding')
        shared = self.rules('.sheet .x,.mm-x,.mm-card-x')
        self.assertIn('width:44px;height:44px', shared, 'touch area 44 px')
        self.assertIn('background-clip:content-box', x, 'the fill only inside the padding — a smaller circle')
        self.assertIn('border-radius:50%', x)
        self.assertEqual(44 - 2 * pad, 36, 'the visible circle is 36 px')
        handle = re.search(r'margin:var\(--s-8\) auto 0', self.rules('.mm-card-box::before'))
        self.assertTrue(handle and 'height:5px' in self.rules('.mm-card-box::before'))
        photo_top = 8 + 5 + 10                                     # handle margin + handle + photo margin
        self.assertEqual(top + pad - photo_top, 16, 'on the photo, 16 px below its top edge (as the «хит» sticker)')
        self.assertEqual(right + pad - 16, 16, 'on the photo, 16 px from its right edge')
        self.assertIn('.mm-card-x,.mm-card-box:not(.pic) .mm-card-x{top:var(--s-16);right:var(--s-16)}', self.wide)
        self.assertIn('.mm-card-box.pic .mm-card-x{--tone-bg:var(--btn-light);--tone-p:var(--btn-light-p)}', self.wide,
                      'desktop: the × is over the white text column — the light tone, not glass that is invisible on white')
        js = read('tools/home.js')
        self.assertIn("`<button type=\"button\" class=\"mm-card-x${c.img?' glass':''}\" aria-label=\"${ui.close}\">×</button>", js,
                      'the same button: glass over the photo, aria-label')
        self.assertIn("if(cardOpener && cardOpener.focus) cardOpener.focus();", js, 'focus returns to the dish that opened the card')
        self.assertIn("if(e.key==='Escape')", js)

    def test_order_label_one_line_soon_under(self):
        b = self.rules('.mm-buy:disabled')
        for need in ('flex-direction:column', 'gap:0', 'white-space:nowrap', 'overflow:hidden'):
            self.assertIn(need, b)
        small = self.rules('.mm-buy small')
        self.assertIn('font-size:12px', small, '«скоро» — a small second line')
        self.assertIn('.btn{display:inline-flex;align-items:center;justify-content:center;', self.css, 'both lines centred')
        fs, ls, pad_x = self.px(b, 'font-size'), self.px(b, 'letter-spacing'), float(re.search(r'padding:var\(--s-4\) var\(--s-(\d+)\)', b).group(1))
        narrow = re.search(r'@media\(max-width:374px\)\{\.mm-buy:disabled\{font-size:(\d+)px\}\}', self.css)
        self.assertTrue(narrow, 'a step smaller on narrow phones')
        bar_pad, gap = 16, 16                                      # .mm-card-bar padding 0 16 and gap 16
        self.assertIn('gap:var(--s-16);padding:var(--s-12) var(--s-16)', self.rules('.mm-card-bar'))
        ui = re.search(r'const MENU_UI = \{(.*?)\n\};', self.html, re.S).group(1)
        for lang, (label, em) in self.LABEL_EM.items():
            self.assertIn("order:'%s'" % label, ui, 'the measured label is the one on the page (%s)' % lang)
            for vw, size in ((360, float(narrow.group(1))), (375, fs), (393, fs)):
                label_px = em * size + ls * len(label)
                button = vw - 2 * bar_pad - gap - self.WIDEST_PRICE
                self.assertLessEqual(label_px, button - 8, '%s at %d px: %.0f px label in a %.0f px button' % (lang, vw, label_px, button))
                if vw >= 375:
                    self.assertLessEqual(label_px, button - 2 * pad_x, '%s at %d px: inside the padding' % (lang, vw))

    def test_other_order_buttons_untouched(self):
        """the home page and the text menus keep the one-line form (they have room); /kk/ gets no new CSS (raw budget)"""
        self.assertNotIn('flex-direction:column', self.rules('.btn:disabled'))
        for p in ('kk/index.html', 'en/index.html') + TEXT_MENUS:
            self.assertNotIn('mm-buy', read(p), p)


if __name__ == '__main__':
    unittest.main()
