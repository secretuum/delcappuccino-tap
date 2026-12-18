"""New Year sets in «акции» (promo-ny-1812, owner 18.12.2026): tools/promo_ny.json → tools/cut_promo_ny.py (cut-outs, once)
→ tools/build_promo_ny.py (card pictures and ad posters) → tools/seo_jsonld.py (assets/promo.<hash>.js, the row <div id="novyi-god"> on /, /kk/, /en/).

Guards:
- the data: the three sets exactly as the owner gave them (items, amounts, prices, the gift cake); the build refuses while a
  price, an item, a name, an amount, a place or a picture is missing; the pictures: every dish cut out of our photo, on the
  festive background, no text over a dish or over other text, the 4:5 size, ≤ 150 KB, the XMP «AI» mark;
- the direct link https://tap.delcappuccino.kz/#novyi-god (owner 18.12: in paid ads now — frozen): the id is on the Russian
  home page inside «акции», with and without JS, during and after the promo; no other hash logic of the site takes it;
- the row on a stub DOM (node): the cards go before the grill card, the row swipes only by hand (no timers, no scrolling by
  itself), it is a focusable region with arrows, dots are buttons; the order button opens WhatsApp of the branch — the saved
  one, else the nearest by geolocation asked only on the tap, else the list; after the end date the cards hide by themselves
  and /#novyi-god shows the «ended» note;
- sizes: the code file under its limit, the pictures ≤ 150 KB with the XMP «AI» mark, /kk/ and the other page limits are
  the old ones (tests/test_redesign.py, tests/test_perf.py).
"""
import copy, glob, gzip, json, os, re, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_promo_ny as bp  # noqa: E402
import seo_jsonld as seo  # noqa: E402
import xmp_ai  # noqa: E402

PAGES = {'ru': 'index.html', 'kk': 'kk/index.html', 'en': 'en/index.html'}
FORMATS_BG = ('img/promo/src/fon-3x4.jpg', 'img/promo/src/fon-9x16.jpg')
PROMO_GZIP_LIMIT = 7 * 1024      # new file (18.12): the cards, their CSS and ru/kk/en texts — /kk/ has no room for them

# the owner's table (18.12.2026) — do not change without the owner
OWNER_SETS = {
    1: (24000, [('Курица гриль', '1 кг'), ('Картошка', '400 г'), ('Оливье', '1 кг'), ('Самса с говядиной', '8 шт'),
                ('Самса с курицей', '8 шт'), ('Морс', '2 л'), ('Торт «Молочная девочка»', '1 кг')]),
    2: (30000, [('Манты', '50 шт'), ('Оливье', '1 кг'), ('Самса с говядиной', '8 шт'), ('Самса с курицей', '8 шт'),
                ('Морс', '2 л'), ('Торт «Молочная девочка»', '1 кг')]),
    3: (30000, [('Курица гриль', '1 кг'), ('Ти-бон стейк', '1 шт'), ('Рибай стейк', '1 шт'), ('Картошка', '400 г'),
                ('Оливье', '1 кг'), ('Самса с говядиной', '8 шт'), ('Самса с курицей', '8 шт'), ('Морс', '2 л'),
                ('Торт «Молочная девочка»', '1 кг')]),
}


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def find_node():
    n = shutil.which('node')
    if n:
        return n
    c = sorted(glob.glob(os.path.expanduser('~/.nvm/versions/node/*/bin/node')))
    return c[-1] if c else None


def promo_file():
    files = glob.glob(os.path.join(ROOT, 'assets', 'promo.*.js'))
    assert len(files) == 1, files
    return files[0]


class TestData(unittest.TestCase):
    def setUp(self):
        self.data = bp.load()

    def test_owner_sets(self):
        got = {}
        for s in self.data['sets']:
            items = []
            for it in s['items']:
                u = self.data['units'][it['unit']]['ru']
                items.append((self.data['items'][it['id']]['ru'], '%d %s' % (it['qty'], u)))
            got[s['n']] = (s['price'], items)
        self.assertEqual(got, OWNER_SETS)

    def test_gift_is_the_cake_in_every_set(self):
        for s in self.data['sets']:
            self.assertEqual([it['id'] for it in s['items'] if it.get('gift')], ['tort'], s['n'])

    def test_ready_to_publish(self):
        self.assertEqual(bp.problems(self.data), [])
        self.assertEqual(seo.promo_ny()['id'], 'novyi-god')

    def test_build_refuses_missing_price_item_name_amount_picture(self):
        cases = [lambda d: d['sets'][0].update(price=None), lambda d: d['sets'][1].update(items=[]),
                 lambda d: d['items']['olivie'].update(kk=None), lambda d: d['sets'][2]['items'][0].update(qty=None),
                 lambda d: d['sets'][0]['built'].update(img='img/promo/nope.webp'), lambda d: d.update(id='ny'),
                 lambda d: d.update(end='31.12.2026'), lambda d: d['ui']['en'].update(order=''),
                 lambda d: d['sets'][2]['items'][3].pop('at'), lambda d: d['items']['mors'].update(photo=None)]
        old = seo.PROMO_NY_JSON
        try:
            for i, f in enumerate(cases):
                d = copy.deepcopy(self.data)
                f(d)
                with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as t:
                    json.dump(d, t, ensure_ascii=False)
                seo.PROMO_NY_JSON = t.name
                try:
                    with self.assertRaises(SystemExit, msg='case %d' % i) as cm:
                        seo.promo_ny()
                    self.assertIn('promo', str(cm.exception))
                finally:
                    os.unlink(t.name)
        finally:
            seo.PROMO_NY_JSON = old

    def test_dates_may_be_null_and_are_not_shown(self):
        """owner 18.12: no dates for now — null runs the promo until a date is set; no date text in the code file"""
        self.assertIsNone(self.data['start'])
        self.assertIsNone(self.data['end'])
        self.assertNotRegex(open(promo_file(), encoding='utf-8').read(), r'\d\d\.\d\d\.20\d\d')

    def test_all_branches_for_now(self):
        nums = [seo.bnum(b) for b in seo.branches(read('index.html'))]
        self.assertEqual(self.data['branches'], nums, 'owner 18.12: every branch sells the sets for now')

    def test_no_temporary_pictures(self):
        """owner 18.12: all six new pictures arrived — none temporary; «Картошка» is the potato side (wedges), not the
        dessert «Картошка» (img/app/kartoshka.webp)"""
        for k, it in self.data['items'].items():
            self.assertNotIn('temp', it, k)
        self.assertEqual(self.data['items']['kartoshka']['photo'], 'img/app/kartofelnye-dolki.webp')
        self.assertEqual(self.data['items']['kartoshka']['ru'], 'Картошка')


class TestPictures(unittest.TestCase):
    def test_built_pictures(self):
        from PIL import Image
        data = bp.load()
        want = set()
        for s in data['sets']:
            b = s['built']
            self.assertEqual((b['w'], b['h']), (540, 675))
            for k, size in (('img', (540, 675)), ('img2x', (1080, 1350))):
                p = os.path.join(ROOT, b[k])
                want.add(p)
                self.assertRegex(b[k], r'^img/promo/ny-set%d(-2x)?\.[0-9a-f]{8}\.webp$' % s['n'])
                self.assertLessEqual(os.path.getsize(p), 150 * 1024, b[k])
                with open(p, 'rb') as f:
                    self.assertEqual(xmp_ai.source_type(f.read()), xmp_ai.SOURCE_TYPE, '%s: XMP «AI» mark' % b[k])
                self.assertEqual(Image.open(p).size, size, b[k])
        self.assertEqual(set(glob.glob(os.path.join(ROOT, 'img/promo/ny-set*.webp'))), want, 'old pictures: git rm')

    def test_sources_and_cutouts_carry_the_ai_mark(self):
        files = glob.glob(os.path.join(ROOT, 'img/promo/src/*.jpg')) + glob.glob(os.path.join(ROOT, 'img/promo/cut/*.webp'))
        self.assertGreaterEqual(len(files), 18)
        for p in files:
            with open(p, 'rb') as f:
                self.assertEqual(xmp_ai.source_type(f.read()), xmp_ai.SOURCE_TYPE, p)

    def test_every_dish_has_its_photo_and_cutout(self):
        from PIL import Image
        for k, it in bp.load()['items'].items():
            self.assertTrue(os.path.isfile(os.path.join(ROOT, it['photo'])), k)
            im = Image.open(os.path.join(ROOT, bp.CUT, '%s.webp' % k))
            self.assertEqual(im.mode, 'RGBA', '%s: a cut-out keeps its transparency' % k)
            a = im.getchannel('A')
            self.assertEqual(a.getpixel((0, 0)), 0, '%s: the corner is background' % k)
            self.assertGreater(a.histogram()[255] / (im.width * im.height), 0.3, '%s: the dish (with its plate) is kept' % k)

    def test_backgrounds(self):
        for f in FORMATS_BG:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, f)), f)
        self.assertEqual(sorted(bp.FORMATS), ['4x5', '9x16'])
        self.assertEqual(bp.FORMATS['4x5']['size'], (1080, 1350))
        self.assertEqual(bp.FORMATS['9x16']['size'], (1080, 1920))

    def test_layout_text_never_on_a_dish(self):
        """every set in both formats: no label over a dish or other text, nothing under the title or the price plate"""
        data = bp.load()
        warn = []
        for s in data['sets']:
            for fmt in bp.FORMATS:
                im = bp.compose(data, s, fmt, check=warn, url=fmt == '9x16')
                self.assertEqual(im.size, bp.FORMATS[fmt]['size'])
        self.assertEqual(warn, [])


class TestLink(unittest.TestCase):
    """https://tap.delcappuccino.kz/#novyi-god — frozen (paid ads, owner 18.12)"""

    def test_id_on_the_home_pages_inside_promo(self):
        self.assertEqual(seo.PROMO_NY_ID, 'novyi-god')
        for l, p in PAGES.items():
            html = read(p)
            self.assertEqual(html.count('id="novyi-god"'), 1, p)
            sec = re.search(r'<section class="promo sec shell" id="promo"[^>]*>(.*?)</section>', html, re.S).group(1)
            self.assertIn('<div id="novyi-god">', sec, '%s: the row is inside «акции»' % p)
            row = sec.split('<div id="novyi-god">', 1)[1]
            self.assertIn('grill-promo', row.split('</div>', 1)[0] if '</video>' in row else row, p)
            tag = '<script src="/assets/%s" defer></script>' % os.path.basename(promo_file())
            self.assertEqual(html.count(tag), 1, p)
            self.assertIn('</div>\n' + tag, html, '%s: the tag right after the row' % p)

    def test_not_on_other_pages(self):
        for p in ('404.html', 'ugolok/index.html', 'menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html', 'otzyv/index.html'):
            self.assertNotIn('/assets/promo.', read(p), p)

    def test_intro_skipped_for_the_ad_link(self):
        for p in PAGES.values():
            self.assertIn("||location.hash=='#novyi-god')return;", read(p), p)

    def test_no_other_hash_logic_takes_it(self):
        """MENU_HASH / DISH_HASH of tools/home.js and the language script in <head> (LANG_JS) do not match #novyi-god"""
        node = find_node()
        if not node:
            self.skipTest('no node')
        home = read('tools/home.js')
        rx = [re.search(r'const MENU_HASH=(/.*?/);', home).group(1), re.search(r'const DISH_HASH=(/.*?/);', home).group(1),
              re.search(r'm=(/\^#\(menu.*?/)\.exec\(o\.hash\)', seo.LANG_JS).group(1)]
        js = 'console.log(JSON.stringify([%s].map(r => r.test("#novyi-god"))))' % ','.join(rx)
        r = subprocess.run([node, '-e', js], capture_output=True, text=True, timeout=30)
        self.assertEqual(json.loads(r.stdout), [False, False, False], r.stderr)

    def test_canonical_and_og_stay_the_home_ones(self):
        html = read('index.html')
        self.assertIn('<link rel="canonical" href="%s">' % seo.SITE, html)
        self.assertNotRegex(html, r'<meta [^>]*(og:|twitter:)[^>]*novyi-god')


# stub DOM for tools/promo.js: a tiny HTML parser (the code writes innerHTML), selectors .class / tag / [attr], events
HARNESS = r"""
const vm = require('vm'), fs = require('fs');
const [code, opt] = [fs.readFileSync(process.argv[2], 'utf8'), JSON.parse(process.argv[3])];
const VOID = new Set(['img', 'path', 'use', 'br', 'input']);
class Node0 { constructor() { this.parentNode = null; } get nextSibling() { const p = this.parentNode; if (!p) return null; return p.childNodes[p.childNodes.indexOf(this) + 1] || null; } }
class Text extends Node0 { constructor(t) { super(); this.nodeType = 3; this.data = t; } get textContent() { return this.data; } }
class El extends Node0 {
  constructor(tag) { super(); this.nodeType = 1; this.localName = tag; this.tagName = tag.toUpperCase(); this.attrs = {}; this.childNodes = []; this.ls = {}; this.scrollLeft = 0; this.scrolls = []; this.style = {}; }
  get children() { return this.childNodes.filter(n => n.nodeType === 1); }
  get firstChild() { return this.childNodes[0] || null; }
  get firstElementChild() { return this.children[0] || null; }
  get className() { return this.attrs.class || ''; } set className(v) { this.attrs.class = v; }
  get id() { return this.attrs.id || ''; } get lang() { return this.attrs.lang || ''; }
  get href() { return this.attrs.href; } set href(v) { this.attrs.href = v; }
  set tabIndex(v) { this.attrs.tabindex = String(v); }
  get textContent() { return this.childNodes.map(c => c.textContent).join(''); }
  set textContent(v) { this.childNodes = []; this.appendChild(new Text(String(v))); }
  set innerHTML(h) { this.childNodes = []; parse(h, this); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; } setAttribute(k, v) { this.attrs[k] = String(v); } removeAttribute(k) { delete this.attrs[k]; }
  appendChild(n) { return this.insertBefore(n, null); }
  insertBefore(n, ref) { if (n.parentNode) { const s = n.parentNode.childNodes; s.splice(s.indexOf(n), 1); } const i = ref ? this.childNodes.indexOf(ref) : -1; if (i < 0) this.childNodes.push(n); else this.childNodes.splice(i, 0, n); n.parentNode = this; return n; }
  matches(sel) { return sel.split(',').some(s => one(this, s.trim())); }
  closest(sel) { let n = this; while (n && n.nodeType === 1) { if (n.matches(sel)) return n; n = n.parentNode; } return null; }
  querySelectorAll(sel) {
    if (/\S\s+\S/.test(sel) && !sel.includes(',')) { const [a, ...rest] = sel.trim().split(/\s+/); return this.querySelectorAll(a).flatMap(e => e.querySelectorAll(rest.join(' '))); }
    const out = []; (function w(n) { n.children.forEach(c => { if (c.matches(sel)) out.push(c); w(c); }); })(this); return out; }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  addEventListener(t, f) { (this.ls[t] = this.ls[t] || []).push(f); }
  getBoundingClientRect() { return { top: this.top || 0, bottom: 0, left: 0, right: 0 }; }
  get offsetTop() { return this.top || 0; } get offsetParent() { return null; }
  get offsetLeft() { const p = this.parentNode; return p ? p.children.indexOf(this) * 320 : 0; }
  get scrollWidth() { return this.children.length * 320; } get clientWidth() { return 360; }
  scrollTo(o) { this.scrolls.push(o.left); this.scrollLeft = o.left; }
  showModal() { this.attrs.open = ''; this.modal = 1; } close() { delete this.attrs.open; this.modal = 0; }
}
function one(el, s) {
  const m = s.match(/^([a-z0-9]*)((?:\.[\w-]+)*)((?:\[[\w-]+(?:="[^"]*")?\])*)$/i); if (!m) throw new Error('selector ' + s);
  if (m[1] && el.localName !== m[1].toLowerCase()) return false;
  const cls = (el.attrs.class || '').split(/\s+/);
  if (m[2] && !m[2].split('.').slice(1).every(c => cls.includes(c))) return false;
  for (const a of m[3].match(/\[[^\]]+\]/g) || []) { const [k, v] = a.slice(1, -1).split('='); if (!(k in el.attrs) || (v !== undefined && el.attrs[k] !== v.slice(1, -1))) return false; }
  return true;
}
function parse(h, root) {
  const re = /<\/([a-z0-9]+)>|<([a-z0-9]+)((?:\s+[\w:-]+(?:="[^"]*")?)*)\s*(\/?)>|([^<]+)/gi; let m, cur = root;
  while ((m = re.exec(h))) {
    if (m[1]) { cur = cur.parentNode; continue; }
    if (m[5] !== undefined) { cur.appendChild(new Text(m[5])); continue; }
    const e = new El(m[2].toLowerCase()); (m[3].match(/[\w:-]+(?:="[^"]*")?/g) || []).forEach(a => { const i = a.indexOf('='); e.attrs[i < 0 ? a : a.slice(0, i)] = i < 0 ? '' : a.slice(i + 2, -1).replace(/&quot;/g, '"').replace(/&amp;/g, '&'); });
    cur.appendChild(e); if (!m[4] && !VOID.has(e.localName)) cur = e;
  }
}
function fire(el, type, init) {
  const ev = Object.assign({ type, target: el, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } }, init || {});
  for (let n = el; n; n = n.parentNode) (n.ls && n.ls[type] || []).forEach(f => f.call(n, ev));
  return ev;
}
const html = new El('html'); html.attrs.lang = opt.lang;
const head = new El('head'), body = new El('body'); html.appendChild(head); html.appendChild(body);
body.innerHTML = '<section class="promo sec shell" id="promo"><h2 id="promo-h">акции</h2><div id="novyi-god"><a class="promo-card grill-promo" href="#menu-grill">grill</a></div></section>';
const timers = [], opened = [], tracked = [], winScroll = [], wls = {}, store = Object.assign({}, opt.store || {}), located = [];
const NOW = opt.now;
class D0 extends Date { constructor(...a) { if (a.length) super(...a); else super(NOW); } static now() { return NOW; } }
const document = { documentElement: html, head, body, createElement: t => new El(t), fonts: undefined,
  getElementById: id => html.querySelectorAll('[id="' + id + '"]')[0] || null, querySelector: s => html.querySelector(s) };
const ctx = { document, Date: D0, console, JSON, Math, String, Number, Object, Array, encodeURIComponent, Infinity,
  location: { hash: opt.hash || '', href: 'https://tap.delcappuccino.kz/' },
  localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
  navigator: { geolocation: {} },
  matchMedia: () => ({ matches: false }),
  setTimeout: f => { timers.push('setTimeout'); }, setInterval: f => { timers.push('setInterval'); },
  requestAnimationFrame: f => f(),
  addEventListener: (t, f) => { (wls[t] = wls[t] || []).push(f); },
  scrollTo: (a, b) => { winScroll.push(typeof a === 'object' ? a.top : b); },
  open: (u, t) => { opened.push(u); return {}; },
  track: (n, p) => tracked.push([n, p]),
  dcNear: { dist: (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), locate: (cb, ms) => { located.push(ms); cb(opt.here || null, opt.here ? undefined : 'denied'); } },
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx);
const row = document.getElementById('novyi-god'), sec = document.getElementById('promo');
const out = { errors: [] };
out.rowClass = row.className; out.role = row.getAttribute('role'); out.tabindex = row.getAttribute('tabindex'); out.label = row.getAttribute('aria-label');
out.order = row.children.map(c => c.id || c.className);
out.cards = row.querySelectorAll('.ny-card').map(c => ({
  id: c.id, h: c.querySelector('h3').textContent, by: c.querySelector('.ny-by').textContent,
  items: c.querySelectorAll('.ny-list li').map(li => [li.childNodes[0].textContent.trim(), li.querySelector('b').textContent]),
  price: c.querySelector('.ny-pr').textContent, href: c.querySelector('.ny-wa').getAttribute('href'),
  img: c.querySelector('img').attrs, over: c.querySelector('.ny-pic').children.length, br: c.querySelector('.ny-br').textContent }));
out.dots = sec.querySelectorAll('.ny-dots button').map(b => [b.getAttribute('aria-label'), b.getAttribute('aria-current')]);
out.note = (sec.querySelector('.ny-end') || { textContent: null }).textContent;
out.styles = head.children.length;
out.located0 = located.length;
out.winScroll = winScroll.length;
for (const step of opt.steps || []) {
  if (step === 'order1') { const ev = fire(row.querySelector('.ny-wa'), 'click'); out.prevented = ev.defaultPrevented; }
  if (step === 'change') fire(row.querySelector('.ny-ch'), 'click');
  if (step === 'list03') { const dlg = body.querySelector('dialog'); out.dialog = dlg && dlg.modal; fire(dlg.querySelector('[data-b="03"]'), 'click'); }
  if (step === 'right') fire(row, 'keydown', { key: 'ArrowRight' });
  if (step === 'dot3') fire(sec.querySelectorAll('.ny-dots button')[2], 'click');
  if (step === 'rehash') { winScroll.length = 0; ctx.location.hash = '#novyi-god'; (wls.hashchange || []).forEach(f => f({})); out.rehash = winScroll.length; out.note2 = (sec.querySelector('.ny-end') || { textContent: null }).textContent; }
  if (step === 'otherhash') { winScroll.length = 0; ctx.location.hash = '#menu'; (wls.hashchange || []).forEach(f => f({})); out.otherhash = winScroll.length; }
}
out.after = { hrefs: row.querySelectorAll('.ny-wa').map(a => a.getAttribute('href')), br: (row.querySelector('.ny-br') || { textContent: '' }).textContent,
  opened, tracked, store, located: located.length, rowScrolls: row.scrolls, timers, dialog: !!body.querySelector('dialog') };
console.log(JSON.stringify(out));
"""

NOW_RUN = 1797000000000          # 2026-12-12 (Almaty) — before any end date of the tests
DAY = 86400000


class TestRowInNode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.node = find_node()
        cls.tmp = tempfile.mkdtemp()
        cls.harness = os.path.join(cls.tmp, 'h.js')
        with open(cls.harness, 'w', encoding='utf-8') as f:
            f.write(HARNESS)
        cls.code = open(promo_file(), encoding='utf-8').read()
        cls.data = seo.promo_ny_data(read('index.html'))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_js(self, code=None, **opt):
        if not self.node:
            self.skipTest('no node')
        opt.setdefault('lang', 'ru')
        opt.setdefault('now', NOW_RUN)
        p = os.path.join(self.tmp, 'promo.js')
        with open(p, 'w', encoding='utf-8') as f:
            f.write(code or self.code)
        r = subprocess.run([self.node, self.harness, p, json.dumps(opt)], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        return json.loads(r.stdout)

    def with_dates(self, start=None, end=None):
        d = dict(self.data, start=start, end=end)
        return self.code.replace(seo.dumps(self.data), seo.dumps(d))

    def test_cards_before_the_grill_in_a_region(self):
        o = self.run_js()
        self.assertEqual(o['order'], ['ny-1', 'ny-2', 'ny-3', 'promo-card grill-promo'])
        self.assertIn(' ny', o['rowClass'])
        self.assertEqual((o['role'], o['tabindex'], o['label']), ('region', '0', 'Новогодние сеты и акции'))
        self.assertEqual(o['dots'], [['1 из 4', 'true'], ['2 из 4', None], ['3 из 4', None], ['4 из 4', None]])

    def test_cards_show_every_item_amount_price_gift(self):
        o = self.run_js()
        for c in o['cards']:
            n = int(c['id'][3:])
            price, items = OWNER_SETS[n]
            want = [[name, q.replace(' ', '\u00a0') + ('\u00a0в подарок' if name.startswith('Торт') else '')] for name, q in items]
            self.assertEqual(c['items'], want, n)
            self.assertEqual(c['price'], '{:,}'.format(price).replace(',', '\u00a0') + '\u00a0₸')
            self.assertEqual(c['h'], 'Новогодний сет %d' % n)
            self.assertEqual(c['over'], 1, 'only the picture: its texts are drawn in it')
            self.assertEqual(c['img']['alt'], '', 'the list below says the same in the page language')
            self.assertEqual(c['img']['width'], '540')
            self.assertEqual(c['img']['height'], '675', 'space reserved: the page does not jump when the picture comes')
            self.assertRegex(c['img']['srcset'], r' 540w,/img/promo/ny-set%d-2x\.[0-9a-f]{8}\.webp 1080w$' % n)
            self.assertEqual(c['img']['loading'], 'lazy')

    def test_no_moving_by_itself(self):
        o = self.run_js(hash='#novyi-god', steps=[])
        self.assertEqual(o['after']['timers'], [], 'no timers: the row never moves by itself (owner 17.12)')
        self.assertEqual(o['after']['rowScrolls'], [])
        self.assertNotRegex(self.code, r'setInterval|setTimeout|\.animate\(|scrollBy\(')

    def test_keyboard_and_dots(self):
        o = self.run_js(steps=['right', 'dot3'])
        self.assertEqual(o['after']['rowScrolls'], [320, 640])

    def test_ad_link_lands_on_promo_first_set(self):
        o = self.run_js(hash='#novyi-god')
        self.assertGreaterEqual(o['winScroll'], 1, 'scrolled to «акции»')
        self.assertEqual(o['cards'][0]['img'].get('fetchpriority'), 'high')
        self.assertNotIn('loading', o['cards'][0]['img'])
        o = self.run_js()
        self.assertEqual(o['winScroll'], 0, 'no jump without the hash')

    def test_hash_set_again_on_the_open_page(self):
        """the ad link opened in a tab that already shows the site: lands again; another hash does not move the page"""
        o = self.run_js(steps=['otherhash', 'rehash'])
        self.assertEqual(o['otherhash'], 0)
        self.assertEqual(o['rehash'], 1)
        self.assertIsNone(o['note2'])
        o = self.run_js(self.with_dates(end='2026-12-31'), now=1798743599000 + 2000, steps=['rehash'])
        self.assertEqual((o['rehash'], o['note2']), (1, 'Новогодняя акция завершена'), 'after the end: «акции» with the note')

    def test_saved_branch_link(self):
        o = self.run_js(store={'dc_point': '04'}, steps=['order1'])
        text = 'Здравствуйте! Хочу заказать новогодний сет №1 (24\u00a0000\u00a0₸)'
        from urllib.parse import quote
        self.assertEqual(o['after']['hrefs'][0], 'https://wa.me/77769079070?text=' + quote(text, safe="-_.!~*'()"))
        self.assertFalse(o['prevented'], 'a known branch: the link itself opens WhatsApp')
        self.assertEqual(o['after']['tracked'], [['ny_order', {'set': 1, 'branch': '04', 'via': 'saved'}]])
        self.assertIn('Толе Би, 64', o['cards'][0]['br'])
        self.assertEqual(o['located0'], 0)

    def test_geo_only_on_the_tap_then_nearest(self):
        o = self.run_js(here=[43.2402, 76.925], steps=['order1'])
        self.assertEqual(o['located0'], 0, 'no geolocation on load')
        self.assertTrue(o['prevented'])
        self.assertEqual(o['after']['located'], 1)
        self.assertTrue(o['after']['opened'][0].startswith('https://wa.me/77770355617?text='), 'Абая, 44А is the nearest')
        self.assertNotIn('dc_point', o['after']['store'], 'the nearest is not saved (as near.js)')
        self.assertEqual(o['after']['tracked'][0][1]['via'], 'geo')

    def test_geo_refused_then_list(self):
        o = self.run_js(here=None, steps=['order1', 'list03'])
        self.assertTrue(o['dialog'])
        self.assertTrue(o['after']['opened'][0].startswith('https://wa.me/77770355617?text='))
        self.assertEqual(o['after']['store'].get('dc_point'), '03', 'a list choice is saved, like the point pill')
        self.assertEqual(o['after']['tracked'][0][1]['via'], 'list')

    def test_change_branch(self):
        o = self.run_js(store={'dc_point': '04'}, steps=['change', 'list03'])
        self.assertEqual(o['after']['opened'], [], 'changing the branch does not open WhatsApp')
        self.assertTrue(o['after']['hrefs'][0].startswith('https://wa.me/77770355617?text='))
        self.assertIn('Абая, 44А', o['after']['br'])

    def test_kazakh_and_english(self):
        for lang, title, order in (('kk', 'Жаңа жылдық сет 2', 'Сәлеметсіз бе! Жаңа жылдық №2 сетке'),
                                   ('en', 'New Year set 2', "Hello! I'd like to order New Year set No. 2")):
            o = self.run_js(lang=lang, store={'dc_point': '01'})
            self.assertEqual(o['cards'][1]['h'], title)
            from urllib.parse import unquote
            self.assertIn(order, unquote(o['after']['hrefs'][1]), lang)

    def test_hides_after_the_end_date(self):
        code = self.with_dates(end='2026-12-31')
        end = 1798743599000          # 2026-12-31 23:59:59 Almaty (UTC+5) = 18:59:59 UTC
        o = self.run_js(code, now=end - 1000, hash='#novyi-god')
        self.assertEqual(len(o['cards']), 3, 'the last day counts')
        o = self.run_js(code, now=end + 2000, hash='#novyi-god')
        self.assertEqual(o['cards'], [])
        self.assertEqual(o['order'], ['promo-card grill-promo'], 'the grill card stays')
        self.assertNotIn('ny', o['rowClass'].split())
        self.assertEqual(o['note'], 'Новогодняя акция завершена', '/#novyi-god after the end: the note, not a blank spot')
        self.assertGreaterEqual(o['winScroll'], 1, 'and still lands on «акции»')
        o = self.run_js(code, now=end + 2000)
        self.assertIsNone(o['note'], 'no note without the ad link')

    def test_not_before_the_start(self):
        o = self.run_js(self.with_dates(start='2026-12-20'), now=NOW_RUN)
        self.assertEqual(o['cards'], [])


class TestSizes(unittest.TestCase):
    def test_code_file(self):
        p = promo_file()
        with open(p, encoding='utf-8') as f:
            text = f.read()
        self.assertEqual((p, text), seo.promo_js(read('index.html')), 'python3 tools/seo_jsonld.py')
        self.assertLessEqual(len(gzip.compress(text.encode('utf-8'), 9)), PROMO_GZIP_LIMIT)
        node = find_node()
        if node:
            r = subprocess.run([node, '--check', p], capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_kk_still_under_its_old_limit(self):
        self.assertLessEqual(len(read('kk/index.html').encode('utf-8')), 80 * 1024)
