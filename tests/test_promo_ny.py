"""New Year sets in «акции» (promo-ny-1812, owner 18.12.2026): tools/promo_ny.json → tools/cut_promo_ny.py (cut-outs, once)
→ tools/build_promo_ny.py (card pictures and ad posters) → tools/seo_jsonld.py (assets/promo.<hash>.js, the row <div id="novyi-god"> on /, /kk/, /en/).

Guards:
- the data: the three sets exactly as the owner gave them (items, amounts, prices, the gift cake); the build refuses while a
  price, an item, a name, an amount, a place or a picture is missing; the pictures: every dish cut out of our photo, on the
  festive background, no text over a dish or over other text, 3:4 with a clear band for the button, ≤ 150 KB, the XMP «AI» mark;
- the direct link https://tap.delcappuccino.kz/#novyi-god (owner 18.12: in paid ads now — frozen): the id is on the Russian
  home page inside «акции», with and without JS, during and after the promo; no other hash logic of the site takes it;
- the box on a stub DOM (node; owner 18.12, promo-ny-hero-1812: «картинку и одну кнопку … как это сделать» — the hero): the
  set pictures slide like the hero (one bar clock, swipe, hold, paused off screen, no auto-advance on reduced motion), the
  alt says the set in the page language, one button opens WhatsApp of the NEAREST branch (near.js knows it, else geolocation
  asked only on the tap) with the set on screen, else the saved branch, else the list; after the end date the box hides by
  itself and /#novyi-god shows the «ended» note;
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
            self.assertEqual((b['w'], b['h']), (540, 720), 'the «site» format: 3:4, the bottom band clear for the button')
            for k, size in (('img', (540, 720)), ('img2x', (1080, 1440))):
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
        self.assertEqual(sorted(bp.FORMATS), ['4x5', '9x16', 'site'])
        self.assertEqual(bp.FORMATS['site']['size'], (1080, 1440))
        self.assertEqual(bp.FORMATS['4x5']['size'], (1080, 1350))
        self.assertEqual(bp.FORMATS['9x16']['size'], (1080, 1920))

    def test_layout_text_never_on_a_dish(self):
        """every set in all formats: no label over a dish or other text, nothing under the title or the price plate; on the site
        picture the price plate and the AI note end above the band of the order button (y 1225 of 1440)"""
        data = bp.load()
        warn = []
        for s in data['sets']:
            for fmt in bp.FORMATS:
                im = bp.compose(data, s, fmt, check=warn, url=fmt != 'site')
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
const anims = [], ios = [], dls = {};
El.prototype.animate = function (kf, o) { const a = { el: this, duration: o.duration, state: 'idle', onfinish: null,
  play() { this.state = 'running'; }, pause() { this.state = 'paused'; }, cancel() { this.state = 'cancelled'; } }; anims.push(a); return a; };
Object.defineProperty(El.prototype, 'offsetWidth', { get() { return 360; } });
const html = new El('html'); html.attrs.lang = opt.lang;
const head = new El('head'), body = new El('body'); html.appendChild(head); html.appendChild(body);
body.innerHTML = '<section class="promo sec shell" id="promo"><h2 id="promo-h">акции</h2><div id="novyi-god"><a class="promo-card grill-promo" href="#menu-grill">grill</a></div></section>';
const timers = [], opened = [], tracked = [], winScroll = [], wls = {}, store = Object.assign({}, opt.store || {}), located = [];
let pending = null;
const NOW = opt.now;
class D0 extends Date { constructor(...a) { if (a.length) super(...a); else super(NOW); } static now() { return NOW; } }
const document = { documentElement: html, head, body, createElement: t => new El(t), fonts: undefined, readyState: 'complete', hidden: false,
  addEventListener: (t, f) => { (dls[t] = dls[t] || []).push(f); },
  getElementById: id => html.querySelectorAll('[id="' + id + '"]')[0] || null, querySelector: s => html.querySelector(s) };
const ctx = { document, Date: D0, console, JSON, Math, String, Number, Object, Array, encodeURIComponent, Infinity,
  location: { hash: opt.hash || '', href: 'https://tap.delcappuccino.kz/' },
  localStorage: { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); } },
  navigator: opt.nogeo ? {} : { geolocation: {} },
  matchMedia: () => ({ matches: !!opt.reduce }),
  setTimeout: f => { timers.push('setTimeout'); }, setInterval: f => { timers.push('setInterval'); },
  requestAnimationFrame: f => f(),
  IntersectionObserver: class { constructor(cb) { ios.push(cb); } observe() {} },
  addEventListener: (t, f) => { (wls[t] = wls[t] || []).push(f); },
  scrollTo: (a, b) => { winScroll.push(typeof a === 'object' ? a.top : b); },
  open: (u, t) => { opened.push(u); return {}; },
  track: (n, p) => tracked.push([n, p]),
  dcPick: t => {},
  dcNear: { dist: (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]),
    locate: (cb, ms) => { located.push(ms); const f = () => cb(opt.here || null, opt.here ? undefined : 'denied'); if (opt.async) pending = f; else f(); } },
};
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx);
const row = document.getElementById('novyi-god'), sec = document.getElementById('promo'), z = row.querySelector('.ny-box');
function snap() {
  if (!z) return null;
  const btn = z.querySelector('.ny-wa');
  return { cur: z.querySelector('.ny-m').children.filter(i => !('aria-hidden' in i.attrs)).map(i => +/ny-set(\d)/.exec(i.attrs.src)[1]),
    made: z.querySelector('.ny-m').children.length,
    anims: anims.map(a => [z.querySelectorAll('.hero-bars b').indexOf(a.el), a.duration, a.state]),
    label: btn.querySelector('span').textContent, busy: btn.getAttribute('aria-busy'), href: btn.getAttribute('href') };
}
const out = {};
out.order = row.children.map(c => c.className);
out.box = z && { role: z.getAttribute('role'), label: z.getAttribute('aria-label'), tabindex: z.getAttribute('tabindex'),
  bars: z.querySelectorAll('.hero-bars i').length, barsHidden: z.querySelector('.hero-bars').getAttribute('aria-hidden'),
  links: z.querySelectorAll('a').length, buttons: z.querySelectorAll('button').length,
  btn: [z.querySelector('.ny-wa').localName, z.querySelector('.ny-wa').className, z.querySelector('.ny-wa').getAttribute('target')],
  imgs: z.querySelectorAll('img').map(i => i.attrs), text: z.querySelectorAll('h3,ul,li,p,dialog').length };
out.old = ['.ny-card', '.ny-list', '.ny-dots', '.ny-br', '.ny-pr', '.ny-ch'].map(c => sec.querySelectorAll(c).length);
out.note = (sec.querySelector('.ny-end') || { textContent: null }).textContent;
out.located0 = located.length;
out.winScroll = winScroll.length;
out.s0 = snap();
const touch = (x0, x1, dy) => { fire(z, 'touchstart', { touches: [{ clientX: x0, clientY: 300 }] }); fire(z, 'touchend', { changedTouches: [{ clientX: x1, clientY: 300 + (dy || 0) }] }); };
out.steps = [];
for (const step of opt.steps || []) {
  if (step === 'seen') ios.forEach(cb => cb([{ isIntersecting: true }]));
  if (step === 'unseen') ios.forEach(cb => cb([{ isIntersecting: false }]));
  if (step === 'hide') { document.hidden = true; (dls.visibilitychange || []).forEach(f => f({})); }
  if (step === 'finish') anims.filter(a => a.state === 'running' || a.state === 'paused' || a.state === 'idle').slice(-1).forEach(a => a.onfinish());
  if (step === 'swipeL') touch(300, 200);
  if (step === 'swipeR') touch(200, 300);
  if (step === 'nudge') touch(300, 270);
  if (step === 'diag') touch(300, 240, 120);
  if (step === 'down') fire(z, 'touchstart', { touches: [{ clientX: 300, clientY: 300 }] });
  if (step === 'up') fire(z, 'touchend', { changedTouches: [{ clientX: 300, clientY: 300 }] });
  if (step === 'key') fire(z, 'keydown', { key: 'ArrowRight' });
  if (step === 'order') { const ev = fire(z.querySelector('.ny-wa'), 'click'); out.prevented = (out.prevented || []).concat([ev.defaultPrevented]); }
  if (step === 'pick') ctx.dcPick(opt.pick);
  if (step === 'resolve') { const f = pending; pending = null; f && f(); }
  if (step === 'list03') { const dlg = body.querySelector('dialog'); out.dialog = dlg && dlg.modal; fire(dlg.querySelector('[data-b="03"]'), 'click'); }
  if (step === 'rehash') { winScroll.length = 0; ctx.location.hash = '#novyi-god'; (wls.hashchange || []).forEach(f => f({})); out.rehash = winScroll.length; out.note2 = (sec.querySelector('.ny-end') || { textContent: null }).textContent; }
  if (step === 'otherhash') { winScroll.length = 0; ctx.location.hash = '#menu'; (wls.hashchange || []).forEach(f => f({})); out.otherhash = winScroll.length; }
  out.steps.push(snap());
}
out.after = { opened, tracked, store, located: located.length, timers, dialog: !!body.querySelector('dialog') };
console.log(JSON.stringify(out));
"""

NOW_RUN = 1797000000000          # 2026-12-12 (Almaty) — before any end date of the tests
DAY = 86400000


class TestRowInNode(unittest.TestCase):
    """the box on a stub DOM: made like the hero (owner 18.12, promo-ny-hero-1812) — the set pictures slide, one button"""

    @classmethod
    def setUpClass(cls):
        cls.node = find_node()
        cls.tmp = tempfile.mkdtemp()
        cls.harness = os.path.join(cls.tmp, 'h.js')
        with open(cls.harness, 'w', encoding='utf-8') as f:
            f.write(HARNESS)
        cls.code = open(promo_file(), encoding='utf-8').read()
        cls.data = seo.promo_ny_data(read('index.html'))
        cls.phone = {b[0]: b[1] for b in cls.data['br']}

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

    def wa(self, branch, n, lang='ru'):
        from urllib.parse import quote
        price = {1: '24 000 ₸', 2: '30 000 ₸', 3: '30 000 ₸'}[n]
        text = self.data['o'][lang].replace('{n}', str(n)).replace('{price}', price)
        return 'https://wa.me/%s?text=%s' % (re.sub(r'\D', '', self.phone[branch]), quote(text, safe="-_.!~*'()"))

    def test_one_box_over_the_grill_one_button(self):
        o = self.run_js()
        self.assertEqual(o['order'], ['ny-box', 'promo-card grill-promo'], 'the box, the grill card under it')
        b = o['box']
        self.assertEqual((b['role'], b['label'], b['tabindex']), ('region', 'Новогодние сеты', '0'))
        self.assertEqual((b['links'], b['buttons']), (1, 0), 'one button, nothing else to press')
        self.assertEqual(b['btn'], ['a', 'btn ny-wa', '_blank'])
        self.assertEqual(o['s0']['label'], 'Заказать в WhatsApp')
        self.assertEqual((b['bars'], b['barsHidden']), (3, 'true'), 'the story bars of the hero, one per set')
        self.assertEqual(b['text'], 0, 'no lists, prices, branch lines: the picture says it')
        self.assertEqual(o['old'], [0, 0, 0, 0, 0, 0], 'no cards, lists, dots, branch line, price chips, «сменить»')

    def test_slides_say_the_set_in_the_page_language(self):
        o = self.run_js()
        img = o['box']['imgs'][0]
        self.assertEqual(img['alt'], 'Новогодний сет 1: Курица гриль 1 кг, Картошка 400 г, Оливье 1 кг, Самса с говядиной 8 шт, '
                         'Самса с курицей 8 шт, Морс 2 л, Торт «Молочная девочка» 1 кг в подарок. 24 000 ₸')
        self.assertEqual((img['width'], img['height']), ('540', '720'), 'space reserved')
        self.assertRegex(img['srcset'], r'^/img/promo/ny-set1\.[0-9a-f]{8}\.webp 540w,/img/promo/ny-set1-2x\.[0-9a-f]{8}\.webp 1080w$')
        self.assertNotIn('aria-hidden', img)
        self.assertEqual(o['box']['imgs'][1]['aria-hidden'], 'true', 'only the slide on screen is read')
        self.assertEqual(o['s0']['made'], 2, 'the next slide is made when the current starts (loaded in time)')
        for lang, start in (('kk', 'Жаңа жылдық сет 1: Грильдегі тауық 1 кг, Картоп 400 г'), ('en', 'New Year set 1: Grilled chicken 1 kg, Potatoes 400 g')):
            alt = self.run_js(lang=lang)['box']['imgs'][0]['alt']
            self.assertTrue(alt.startswith(start), alt)
        self.assertTrue(alt.endswith('Milk Girl cake 1 kg free. 24 000 ₸'), alt)

    def test_clock_like_the_hero(self):
        """one Web Animations clock per bar, photo_ms of the hero (5 s); paused until the box is seen and on a hidden tab"""
        o = self.run_js(steps=['seen', 'finish', 'finish', 'finish', 'hide'])
        ms = seo.hero_photo_ms()
        self.assertEqual(o['s0']['anims'], [[0, ms, 'paused']], 'off screen at the start: paused')
        seen, f1, f2, f3, hidden = o['steps']
        self.assertEqual(seen['anims'][-1], [0, ms, 'running'])
        self.assertEqual((f1['cur'], f1['anims'][-1]), ([2], [1, ms, 'running']))
        self.assertEqual(f2['cur'], [3])
        self.assertEqual(f3['cur'], [1], 'a loop')
        self.assertEqual(hidden['anims'][-1][2], 'paused')
        self.assertEqual(o['after']['timers'], [], 'no timers: the bar animation is the clock')
        self.assertNotRegex(self.code, r'setInterval|setTimeout')

    def test_swipe_and_hold(self):
        o = self.run_js(steps=['seen', 'swipeL', 'swipeL', 'swipeR', 'swipeR', 'swipeR', 'nudge', 'diag', 'key', 'down', 'up'])
        cur = [s['cur'] for s in o['steps']]
        self.assertEqual(cur, [[1], [2], [3], [2], [1], [3], [3], [3], [1], [1], [1]], 'more than 40 px sideways: next / previous')
        self.assertEqual(o['steps'][-2]['anims'][-1][2], 'paused', 'a finger down holds, as in the app stories')
        self.assertEqual(o['steps'][-1]['anims'][-1][2], 'running')

    def test_reduced_motion_no_auto_advance(self):
        o = self.run_js(reduce=True, steps=['seen', 'swipeL'])
        self.assertEqual(o['s0']['anims'], [], 'prefers-reduced-motion: no clock')
        self.assertEqual(o['steps'][1]['cur'], [2], 'a swipe still works')

    def test_geo_first_the_set_on_screen(self):
        """the nearest by location even when a branch was chosen before; the text names the set on screen at the tap"""
        o = self.run_js(here=[43.2402, 76.925], store={'dc_point': '04'}, steps=['seen', 'swipeL', 'order'])
        self.assertEqual(o['located0'], 0, 'no geolocation on load')
        self.assertEqual(o['prevented'], [True])
        self.assertEqual(o['after']['located'], 1)
        self.assertEqual(o['after']['opened'], [self.wa('03', 2)], 'Абая, 44А is the nearest; set 2 is on screen')
        self.assertEqual(o['after']['tracked'], [['ny_order', {'set': 2, 'branch': '03', 'via': 'geo'}]])
        self.assertEqual(o['after']['store'], {'dc_point': '04'}, 'the nearest is not saved (as near.js)')

    def test_near_js_already_knows(self):
        o = self.run_js(pick=self.phone['04'], here=[43.2402, 76.925], steps=['pick', 'order'])
        self.assertEqual(o['prevented'], [False], 'the link itself opens WhatsApp')
        self.assertEqual(o['steps'][1]['href'], self.wa('04', 1))
        self.assertEqual(o['after']['located'], 0)
        self.assertEqual(o['after']['tracked'], [['ny_order', {'set': 1, 'branch': '04', 'via': 'near'}]])

    def test_geo_refused_then_saved_then_list(self):
        o = self.run_js(here=None, store={'dc_point': '04'}, steps=['order'])
        self.assertEqual(o['after']['opened'], [self.wa('04', 1)])
        self.assertEqual(o['after']['tracked'][0][1]['via'], 'saved')
        self.assertFalse(o['after']['dialog'])
        o = self.run_js(here=None, steps=['order', 'list03'])
        self.assertTrue(o['dialog'])
        self.assertEqual(o['after']['opened'], [self.wa('03', 1)])
        self.assertEqual(o['after']['store'].get('dc_point'), '03', 'a list choice is saved, like the point pill')
        self.assertEqual(o['after']['tracked'][0][1]['via'], 'list')
        o = self.run_js(nogeo=True, steps=['order', 'list03'])
        self.assertEqual(o['after']['located'], 0)
        self.assertEqual(o['after']['opened'], [self.wa('03', 1)], 'no geolocation in the browser: the list')

    def test_while_locating(self):
        o = self.run_js(here=[43.2402, 76.925], steps=['order'], **{'async': True})
        self.assertEqual((o['steps'][0]['label'], o['steps'][0]['busy']), ('Ищем ближайшую точку…', 'true'))
        o = self.run_js(here=[43.2402, 76.925], steps=['order', 'order', 'resolve'], **{'async': True})
        self.assertEqual(o['after']['located'], 1, 'a second tap while locating does nothing')
        self.assertEqual(o['after']['opened'], [self.wa('03', 1)])
        self.assertEqual((o['steps'][-1]['label'], o['steps'][-1]['busy']), ('Заказать в WhatsApp', None))

    def test_kazakh_and_english(self):
        for lang, label in (('kk', 'WhatsApp арқылы тапсырыс беру'), ('en', 'Order on WhatsApp')):
            o = self.run_js(lang=lang, here=[43.2402, 76.925], steps=['swipeL', 'order'])
            self.assertEqual(o['s0']['label'], label)
            self.assertEqual(o['after']['opened'], [self.wa('03', 2, lang)], lang)

    def test_ad_link_lands_on_promo(self):
        o = self.run_js(hash='#novyi-god')
        self.assertGreaterEqual(o['winScroll'], 1, 'scrolled to «акции»')
        self.assertEqual(o['box']['imgs'][0].get('fetchpriority'), 'high')
        o = self.run_js()
        self.assertEqual(o['winScroll'], 0, 'no jump without the hash')
        self.assertNotIn('fetchpriority', o['box']['imgs'][0])

    def test_hash_set_again_on_the_open_page(self):
        """the ad link opened in a tab that already shows the site: lands again; another hash does not move the page"""
        o = self.run_js(steps=['otherhash', 'rehash'])
        self.assertEqual(o['otherhash'], 0)
        self.assertEqual(o['rehash'], 1)
        self.assertIsNone(o['note2'])
        o = self.run_js(self.with_dates(end='2026-12-31'), now=1798743599000 + 2000, steps=['rehash'])
        self.assertEqual((o['rehash'], o['note2']), (1, 'Новогодняя акция завершена'), 'after the end: «акции» with the note')

    def test_hides_after_the_end_date(self):
        code = self.with_dates(end='2026-12-31')
        end = 1798743599000          # 2026-12-31 23:59:59 Almaty (UTC+5) = 18:59:59 UTC
        o = self.run_js(code, now=end - 1000, hash='#novyi-god')
        self.assertEqual(o['order'], ['ny-box', 'promo-card grill-promo'], 'the last day counts')
        o = self.run_js(code, now=end + 2000, hash='#novyi-god')
        self.assertEqual(o['order'], ['promo-card grill-promo'], 'no box; the grill card stays')
        self.assertEqual(o['note'], 'Новогодняя акция завершена', '/#novyi-god after the end: the note, not a blank spot')
        self.assertGreaterEqual(o['winScroll'], 1, 'and still lands on «акции»')
        o = self.run_js(code, now=end + 2000)
        self.assertIsNone(o['note'], 'no note without the ad link')

    def test_not_before_the_start(self):
        o = self.run_js(self.with_dates(start='2026-12-20'), now=NOW_RUN)
        self.assertEqual(o['order'], ['promo-card grill-promo'])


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
