"""Redesign in the app style, task redesign-pages (owner 16.12.2026: the whole site like the del Cappuccino coffee app; draft
approved). Guards for /ugolok, /otzyv (tools/feedback_page.py), 404.html and legal/style.css — the same system as the drafts:
- white page, content on surface cards / tiles, radius 20–28, no borders and no shadows on content;
- top bar as an app screen header: back circle 44 (surface), caption and title 22/28 600 lowercase, languages — the segmented
  control of the home page (.seg / .seg-btn); on a phone the languages are a second row, full width; the bar stays sticky;
- buttons — pills; 404: one primary «на главную» and a secondary «меню»; /ugolok documents and contacts — list rows on
  radius 20 with a chevron; /otzyv — white cards on a surface sheet, WhatsApp accent, «Позвонить» light;
- base classes and button layers are the home page rules word for word (the copies in 404 and /ugolok are checked here,
  /otzyv copies them in the generator);
- legal/style.css (the HTML comes from kofe-app byte for byte): column 720, body 16/24, headings lowercase 600, languages as
  a segmented control, documents as chips, tables as rows on surface, «← на главную» pill.
Texts, languages, analytics and links stay as they were (tests/test_ugolok.py, test_otzyv.py, test_analytics.py, test_lang.py).
No browser: markup by html.parser, CSS by regular expressions. Run from the repo root:
python3 -m unittest tests.test_redesign_pages -v"""
import os, re, sys, unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402

UGOLOK, OTZYV, NOT_FOUND, LEGAL_CSS = 'ugolok/index.html', 'otzyv/index.html', '404.html', 'legal/style.css'
BARS = (UGOLOK, OTZYV)
# base classes of the home page (redesign-base) each page uses — copied word for word
BASE = {NOT_FOUND: ('.btn', '.btn.secondary', '.sticker'),
        UGOLOK: ('.seg', '.seg-btn', '.seg-btn::after', '.seg-btn.on', '.card'),
        OTZYV: ('.seg', '.seg-btn', '.seg-btn::after', '.seg-btn.on')}
LAYER_SELS = {NOT_FOUND: ['.btn'], UGOLOK: ['.seg-btn', '.tb-back'], OTZYV: ['.fb-btn', '.seg-btn', '.tb-back']}
RUNNER = '.seg-btn.on,.seg-btn[aria-current],.seg-btn[aria-pressed="true"]'


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def css_of(p):
    text = read(p)
    if not p.endswith('.css'):
        text = text[text.index('<style>') + 7:text.index('</style>')]
    css = re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', text, flags=re.S))
    # legal/style.css is written with spaces («prop: value; »): squeeze them so all pages read the same way
    return re.sub(r'\s*([;{}])\s*', r'\1', re.sub(r'(?<=[\w-]):\s+', ':', css)) if p.endswith('.css') else css


def rules(css, media=''):
    """(media, selector, body) — every rule, @media and @supports walked into"""
    out = []
    for r in seo.css_rules(css):
        pre, body = r.split('{', 1)
        pre = pre.strip()
        if pre.startswith(('@media', '@supports')):
            out += rules(body[:-1], (media + ' ' + pre).strip())
        elif not pre.startswith('@'):
            out.append((media, re.sub(r'\s*,\s*', ',', pre), body[:-1].strip().rstrip(';')))
    return out


def body(css, sel, media=''):
    hit = [b for m, p, b in rules(css) if p == sel and m == media]
    return hit[-1] if hit else None


def decl(b, prop):
    m = re.search(r'(?:^|;)\s*' + re.escape(prop) + r'\s*:\s*([^;]+)', b or '')
    return m.group(1).strip() if m else None


def combined(css, sel):
    """bodies of all top-level rules (not :where, not @media) whose selector list names sel, in cascade order"""
    return ';'.join(b for m, p, b in rules(css) if not m and not p.startswith(':where') and sel in p.split(','))


def root_vars(css):
    return dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+?)\s*;', re.search(r':root\s*\{(.*?)\}', css, re.S).group(1)))


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children, self.text = tag, dict(attrs), parent, [], ''

    def cls(self):
        return (self.attrs.get('class') or '').split()

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def all_text(self):
        return self.text + ''.join(c.all_text() for c in self.children)


class Dom(HTMLParser):
    VOID = {'meta', 'link', 'img', 'br', 'input', 'source', 'path', 'hr', 'use', 'circle', 'rect'}

    def __init__(self, html):
        super().__init__()
        self.root = self.cur = Node('#root', [], None)
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in self.VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.text += data

    def find(self, pred):
        return [n for n in self.root.walk() if pred(n)]


class TestSameAsHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = css_of('index.html')

    def test_base_classes_word_for_word(self):
        for p, sels in BASE.items():
            css = css_of(p)
            for sel in sels:
                self.assertEqual(combined(css, sel), combined(self.home, sel), '%s: %s — the home page rule word for word' % (p, sel))
            if '.seg-btn.on' in sels:
                self.assertIn(RUNNER, [s for _, s, _ in rules(css)], '%s: the runner keeps the home selector list' % p)

    def test_button_layer_word_for_word(self):
        home = {key: b for m, p, b in rules(self.home) for key in [re.match(r':where\(.*\)(:\w+)?$', p)] if key}
        want = {(m, re.match(r':where\(.*\)(:\w+)?$', p).group(1) or ''): b for m, p, b in rules(self.home) if p.startswith(':where(')}
        self.assertTrue(home)
        for p, sels in LAYER_SELS.items():
            got = {(m, re.match(r':where\(.*\)(:\w+)?$', s).group(1) or ''): (s, b) for m, s, b in rules(css_of(p)) if s.startswith(':where(')}
            self.assertEqual(sorted(got), sorted(want), p)
            for k, (s, b) in got.items():
                self.assertEqual(s.split(')')[0][len(':where('):].split(','), sels, '%s: layer selectors' % p)
                self.assertEqual(b, want[k], '%s: layer %s word for word' % (p, k))

    def test_token_copies_cover_use(self):
        # every var(--x) the page uses is in its :root copy (a missing token would silently fall back to nothing)
        for p in (NOT_FOUND, UGOLOK, OTZYV):
            css = css_of(p)
            v = root_vars(css)
            used = set(re.findall(r'var\((--[\w-]+)\)', css))
            local = set(re.findall(r'(?:^|[;{])(--[\w-]+):', css))      # --tone-bg / --tone-p — set by the rules themselves
            self.assertEqual(used - set(v) - local, set(), '%s: tokens used but not copied' % p)

    def test_legal_runner_shadow_is_home_token(self):
        # legal/style.css has its own short token names and no shadow token: the literal must equal --shadow-runner
        home = root_vars(self.home)
        lit = decl(body(css_of(LEGAL_CSS), '.langs a[aria-current="page"]'), 'box-shadow')
        self.assertEqual(lit.replace(' ', ''), home['--shadow-runner'].replace(' ', ''))


class TestTopBar(unittest.TestCase):
    def test_bar_like_an_app_screen(self):
        for p in BARS:
            html, css = read(p), css_of(p)
            dom = Dom(html)
            bars = dom.find(lambda n: 'topbar' in n.cls())
            self.assertEqual(len(bars), 1, p)
            kids = bars[0].children
            self.assertEqual([k.cls()[0] for k in kids], ['tb-back', 'tb-head', 'lang-switch'], p)
            back, head, langs = kids
            self.assertEqual((back.tag, back.attrs.get('href'), 'data-home' in back.attrs), ('a', '/', True), p)
            label = [n for n in back.walk() if n.attrs.get('data-i18n') == 'back']
            self.assertEqual([n.cls() for n in label], [['vh']], '%s: the label of the circle — hidden, still read aloud' % p)
            svg = [n for n in back.walk() if n.tag == 'svg']
            self.assertEqual(len(svg), 1, p)
            self.assertEqual(svg[0].attrs.get('aria-hidden'), 'true', p)
            self.assertEqual([n.attrs.get('d', '').lower() for n in back.walk() if n.tag == 'path'], ['m15 18-6-6 6-6'], '%s: chevron to the left' % p)
            self.assertEqual([n.tag for n in head.children], ['p', 'h1'], '%s: caption, then the title' % p)
            self.assertIn('eyebrow', head.children[0].cls(), p)
            self.assertEqual(len(dom.find(lambda n: n.tag == 'h1')), 1, '%s: one h1 — in the bar' % p)
            self.assertIn('seg', langs.cls(), p)
            btns = [n for n in langs.children if n.tag == 'button']
            self.assertEqual([b.attrs['data-lang'] for b in btns], ['kk', 'ru', 'en'], p)
            for b in btns:
                self.assertEqual(b.cls()[:2], ['seg-btn', 'lang-btn'], p)
                self.assertEqual((b.attrs.get('type'), b.attrs.get('lang')), ('button', b.attrs['data-lang']), p)
                self.assertEqual(b.attrs.get('aria-pressed'), 'true' if 'on' in b.cls() else 'false', p)
            self.assertEqual(sum('on' in b.cls() for b in btns), 1, p)
            # CSS: sticky, circle 44 on the light tone, title 22/28 600 lowercase, languages lowercase; phone — second row
            bar = body(css, '.topbar')
            for need in ('position:sticky', 'top:0', 'flex-wrap:wrap', 'background:var(--c-bg)', 'border-bottom:1px solid var(--c-border)'):
                self.assertIn(need, bar, p)
            tb = combined(css, '.tb-back')
            for need in ('width:44px', 'height:44px', 'border-radius:var(--r-pill)', '--tone-bg:var(--btn-light)'):
                self.assertIn(need, tb, p)
            h1 = body(css, '.tb-head h1')
            self.assertEqual((decl(h1, 'font-size'), decl(h1, 'line-height')), ('var(--fs-title)', 'var(--lh-title)'), p)
            self.assertIn('text-transform:lowercase', body(css, 'h1') or combined(css, 'h1'), p)
            self.assertEqual(decl(combined(css, 'h1'), 'font-weight'), '600', p)
            self.assertEqual(body(css, '.lang-btn'), 'text-transform:lowercase', p)
            self.assertEqual(body(css, '.lang-switch', '@media(max-width:720px)'), 'display:flex;flex:1 1 100%', '%s: phone — languages full width' % p)
            self.assertNotIn('tb-brand', html, '%s: no logo in the bar (it is in the footer)' % p)

    def test_title_from_dictionary(self):
        # the title in the bar switches with the language: a data-i18n key of the page dictionary
        self.assertRegex(read(UGOLOK), r'<h1 data-i18n="title">')
        self.assertRegex(read(OTZYV), r'<h1 data-i18n="h1">')


class TestCardsAndLists(unittest.TestCase):
    CONTENT = {UGOLOK: ('.card', '.pass', '.info', '.note', '.lrow', '.perechen'), OTZYV: ('.fb-card', 'main'),
               NOT_FOUND: ('.box',)}

    def test_no_borders_no_shadows_on_content(self):
        for p, sels in self.CONTENT.items():
            css = css_of(p)
            for m, s, b in rules(css):
                if 'print' in m:
                    continue
                if any(x in sels for x in s.split(',')):
                    self.assertNotRegex(b, r'(?:^|;)(?:border(?:-(?:top|right|bottom|left|width|style|color))?|outline|box-shadow)\s*:',
                                        '%s: %s — content without frames or shadows' % (p, s))

    def test_radii_20_to_28(self):
        ok = {'var(--r-md)', 'var(--r-card)', 'var(--r-lg)', 'var(--r-lg) var(--r-lg) 0 0'}
        for p, sel in ((UGOLOK, '.card'), (UGOLOK, '.lrow'), (UGOLOK, '.perechen'), (OTZYV, '.fb-card'), (OTZYV, 'main')):
            self.assertIn(decl(combined(css_of(p), sel), 'border-radius'), ok, '%s: %s' % (p, sel))

    def test_ugolok_cards_and_rows(self):
        html, css = read(UGOLOK), css_of(UGOLOK)
        dom = Dom(html)
        passes = dom.find(lambda n: n.tag == 'article')
        self.assertEqual(len(passes), 5)
        for a in passes:
            self.assertEqual(a.cls(), ['card', 'pass'], 'passport — the base .card')
        self.assertEqual(len(dom.find(lambda n: 'info' in n.cls() and 'card' in n.cls())), 3)
        docs = dom.find(lambda n: 'pass-doc' in n.cls())
        self.assertEqual(len(docs), 5, 'a talon row in each passport')
        for i, d in enumerate(docs, 1):
            self.assertEqual(d.cls(), ['lrow', 'pass-doc'])
            self.assertRegex(d.attrs['href'], r'^/ugolok/talon-[\w-]+\.pdf$')
            self.assertEqual((d.attrs.get('target'), d.attrs.get('rel')), ('_blank', 'noopener'))
            self.assertEqual(d.attrs.get('onclick'), "track('ugolok_talon',{branch:'%02d'})" % i, 'events — as before')
            self.assertEqual([n.attrs.get('data-i18n') for n in d.walk() if n.attrs.get('data-i18n')], ['btn_talon'])
            self.assertEqual([s.cls() for s in d.children if s.tag == 'svg'], [['doc'], ['chev']], 'icon · label · chevron')
            self.assertTrue(all(s.attrs.get('aria-hidden') == 'true' for s in d.walk() if s.tag == 'svg'))
        rows = dom.find(lambda n: n.cls() == ['lrow'])
        self.assertEqual([r.attrs['href'] for r in rows], ['tel:+77273922154', 'https://e-tutynushy.kz', 'https://eotinish.kz'],
                         'contacts with one link — rows with a chevron')
        for r in rows:
            self.assertEqual([s.cls() for s in r.walk() if s.tag == 'svg'], [['chev']])
            self.assertEqual([n.cls() for n in r.walk() if n.tag == 'span' and 'k' in n.cls()], [['k']], 'small muted caption')
        lrow = body(css, '.lrow')
        for need in ('min-height:var(--h-btn)', 'border-radius:var(--r-md)', 'background:var(--c-bg)'):
            self.assertIn(need, lrow)
        self.assertEqual(decl(body(css, '.lrow .lt .k'), 'color'), 'var(--c-muted)')
        self.assertEqual(decl(body(css, '.row .k'), 'color'), 'var(--c-muted)', 'labels — small muted captions (no uppercase accent)')
        self.assertNotIn('uppercase', css)
        self.assertEqual(decl(body(css, '.shell'), 'max-width'), '960px', 'desktop — a centred column of 960 for lists')
        self.assertEqual(body(css, '.pass-doc', '@media print'), None)
        self.assertIn('display:none', [b for m, s, b in rules(css) if m == '@media print' and '.pass-doc' in s.split(',')][0])

    def test_otzyv_sheet_and_buttons(self):
        html, css = read(OTZYV), css_of(OTZYV)
        dom = Dom(html)
        main = dom.find(lambda n: n.tag == 'main')[0]
        grid = [n for n in main.children if 'fb-grid' in n.cls()]
        self.assertEqual([g.cls() for g in grid], [['fb-grid', 'shell']], 'the grid is the container inside the full-width sheet')
        self.assertEqual(decl(body(css, 'main'), 'background'), 'var(--c-surface)')
        self.assertEqual(decl(body(css, '.fb-card'), 'background'), 'var(--c-bg)')
        self.assertEqual(decl(body(css, '.fb-btn'), 'color'), 'var(--c-on-accent)', 'WhatsApp — white on the accent of the layer')
        self.assertEqual(decl(body(css, '.fb-btn.call'), 'color'), 'var(--c-text)')
        self.assertEqual(body(css, '.fb-btn.call,.tb-back'), '--tone-bg:var(--btn-light);--tone-p:var(--btn-light-p)')
        self.assertNotIn('--btn-wa', ''.join(b for _, s, b in rules(css) if s != ':root'), 'WhatsApp is not green any more (the draft: accent)')
        for c in dom.find(lambda n: 'fb-card' in n.cls()):
            self.assertEqual([h.tag for h in c.walk() if re.fullmatch(r'h\d', h.tag)], ['h2'])
        self.assertNotRegex(combined(css, 'h2'), r'text-transform', 'branch names — as written (only the page title is lowercase)')


class TestNotFound(unittest.TestCase):
    def test_empty_state(self):
        html, css = read(NOT_FOUND), css_of(NOT_FOUND)
        dom = Dom(html)
        box = dom.find(lambda n: 'box' in n.cls())[0]
        self.assertEqual([(n.tag, n.cls()) for n in box.children],
                         [('span', ['sticker']), ('h1', []), ('p', ['lead']), ('div', ['acts'])])
        self.assertEqual(box.children[0].all_text(), 'ошибка 404')
        self.assertEqual(box.children[1].all_text(), 'Такой страницы нет в меню.', 'short title, one phrase, text as before')
        self.assertEqual(box.children[2].all_text(), 'Возможно, ссылка устарела или была удалена. Зато у нас есть кофе.')
        acts = box.children[3].children
        self.assertEqual([(a.cls(), a.attrs['href'], a.all_text()) for a in acts],
                         [(['btn'], '/', 'На главную'), (['btn', 'secondary'], '/#menu', 'Меню')], 'one primary, one secondary')
        self.assertEqual(acts[1].attrs.get('onclick'), "track('cta_menu',{src:'404'})")
        h1 = body(css, 'h1')
        for need in ('font-size:var(--fs-heading)', 'line-height:var(--lh-heading)', 'font-weight:600', 'text-transform:lowercase'):
            self.assertIn(need, h1)
        self.assertEqual(decl(body(css, '.box'), 'max-width'), '400px')
        self.assertEqual(decl(body(css, '.acts'), 'flex-direction'), 'column', 'buttons — full width, one under the other')
        self.assertIn('<meta name="robots" content="noindex">', html)

    def test_footer_surface(self):
        for p in (NOT_FOUND, UGOLOK, OTZYV):
            f = body(css_of(p), 'footer')
            self.assertEqual(decl(f, 'background'), 'var(--c-surface)', p)
        for p in (NOT_FOUND, UGOLOK):
            self.assertEqual(decl(body(css_of(p), 'footer'), 'border-radius'), 'var(--r-lg) var(--r-lg) 0 0', p)
        for p in (UGOLOK, OTZYV):
            self.assertIn('<footer>\n  <div class="f-row shell">', read(p), '%s: full-width footer, the row is the container' % p)


class TestLegalStyle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = css_of(LEGAL_CSS)

    def test_readable_column(self):
        css = self.css
        b = body(css, 'body')
        self.assertEqual((decl(b, 'font-size'), decl(b, 'line-height')), ('16px', '24px'))
        for sel in ('main', '.top'):
            self.assertEqual(decl(body(css, sel), 'max-width'), '720px', sel)
        h = body(css, 'h1,h2,h3')
        self.assertIn('text-transform:lowercase', h)
        self.assertIn('font-weight:600', h)
        self.assertEqual(decl(body(css, 'h1'), 'font-size'), '28px')
        self.assertEqual(decl(body(css, 'h2'), 'font-size'), '22px')
        self.assertIsNone(decl(body(css, 'h2'), 'border-top'), 'no lines between sections — spacing only')
        self.assertIsNone(decl(body(css, 'main'), 'background'), 'long text on white')

    def test_languages_segmented(self):
        css = self.css
        langs = body(css, '.langs')
        for need in ('background:var(--raised)', 'border-radius:var(--r-pill)', 'padding:4px', 'width:max-content'):
            self.assertIn(need, langs)
        self.assertIsNone(body(css, '.langs::before'), 'no logo in the bar (as the other pages)')
        a = body(css, '.langs a')
        self.assertIn('text-transform:lowercase', a)
        cur = body(css, '.langs a[aria-current="page"]')
        self.assertIn('background:var(--bg)', cur)
        self.assertIn('font-weight:600', cur)

    def test_chips_and_back_pill(self):
        css = self.css
        chip = body(css, '.top a,.bottom a')
        for need in ('min-height:44px', 'border-radius:var(--r-pill)', 'background:var(--surface)', 'text-transform:lowercase'):
            self.assertIn(need, chip)
        cur = body(css, '.top a[aria-current="page"],.bottom a[aria-current="page"]')
        self.assertIn('background:var(--accent)', cur)
        self.assertIn('color:var(--on-accent)', cur)
        self.assertEqual(decl(body(css, '.bottom a'), 'background'), 'var(--bg)', 'white pills on the surface footer')

    def test_tables_lists_phone(self):
        css = self.css
        t = body(css, 'table')
        for need in ('background:var(--surface)', 'border-radius:var(--r-md)', 'overflow:hidden'):
            self.assertIn(need, t)
        self.assertEqual(decl(body(css, 'th,td'), 'border-bottom'), '2px solid var(--bg)', 'rows on surface, white gaps')
        self.assertEqual(decl(body(css, 'li::marker'), 'color'), 'var(--muted)')
        self.assertEqual(body(css, 'th,td', '@media (max-width:560px)'), 'display:block;width:100%', 'phone: caption above value')
        self.assertEqual(decl(body(css, '.notice'), 'border-radius'), 'var(--r-md)')
        f = body(css, 'footer')
        self.assertEqual(decl(f, 'background'), 'var(--surface)')
        self.assertEqual(decl(f, 'border-radius'), 'var(--r-lg) var(--r-lg) 0 0')

    def test_header_fits_320(self):
        # «← на главную» (absolute, left) and the language segments (right) share one row: with letters a bit wider than
        # Onest (0.58 em) the longest label still fits next to the segments on a 320 px phone (≤360: compact paddings)
        import glob
        labels = set()
        for f in glob.glob(os.path.join(ROOT, 'legal', '*.html')):
            labels |= set(re.findall(r'<a class="home"[^>]*>([^<]*)</a>', read(os.path.relpath(f, ROOT))))
        self.assertEqual(len(labels), 3, labels)
        narrow = body(self.css, '.top a.home', '@media (max-width:360px)')
        self.assertEqual((decl(narrow, 'padding'), decl(narrow, 'font-size')), ('0 12px', '14px'))
        self.assertEqual(decl(body(self.css, '.langs a', '@media (max-width:360px)'), 'padding'), '0 10px')
        home = max(len(s) for s in labels) * 0.58 * 14 + 2 * 12
        segs = 4 + 3 * (2 * 10 + 3 * 0.58 * 15) + 4
        self.assertLessEqual(16 + home + 8 + segs + 16, 320, 'legal header does not fit 320 px')

    def test_legal_html_untouched(self):
        # the documents come from kofe-app byte for byte: the redesign (master 2d2be3d → redesign tip 8424221, merged as #102)
        # changed no file of legal/ but style.css. Pinned to that range: new editions from kofe-app (16.12: support hours)
        # arrive later as byte copies with a sha256 check (memory legal-pages) and must not trip this guard.
        import subprocess
        have = lambda sha: subprocess.run(['git', 'cat-file', '-e', sha + '^{commit}'], cwd=ROOT, capture_output=True).returncode == 0
        if not (have('2d2be3d') and have('8424221')):
            self.skipTest('redesign commits not in this clone — nothing to compare with')
        out = subprocess.run(['git', 'diff', '--name-only', '2d2be3d', '8424221', '--', 'legal/'], cwd=ROOT, capture_output=True, text=True).stdout.split()
        self.assertLessEqual(set(out), {'legal/style.css'}, 'legal/*.html are kofe-app files — only style.css is ours')


if __name__ == '__main__':
    unittest.main()
