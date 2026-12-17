"""Redesign in the app style, task redesign-base (owner 16.12.2026): the shared look of every page as in the del Cappuccino
coffee app (kofe-app, the store build: v5.ts layout in the «Ұшқын» colours, font Onest). Guards for the foundation only —
section layouts are the next tasks (redesign-home, redesign-menu, redesign-pages).

What is pinned here:
- token copies: 404.html, /ugolok and legal/style.css (its own names) carry the same values as the home page :root;
- the app values that are not pinned elsewhere: flavour colours, glass, stickers, segmented control, button sizes;
- one font: Onest 300–600, self-hosted, on every page; no weight above 600 (700 is not loaded; no exceptions since the
  running strip of the promo went with the home task); lemon is only a fill, never text;
- contrast of the app pairs (WCAG 2.1 AA for text, 3:1 for the focus ring).
No browser: CSS by regular expressions. Run from the repo root: python3 -m unittest tests.test_redesign_base -v"""
import glob, os, re, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_polish_pages import contrast, rgb  # noqa: E402  WCAG 2.1 formula (checked there on known pairs)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = ['index.html', 'kk/index.html', 'en/index.html']
TEXT_MENUS = ['menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html']
OTHER = ['404.html', 'ugolok/index.html', 'otzyv/index.html']
LEGAL_CSS = 'legal/style.css'
# legal/style.css keeps its own short names; each maps to a home page token
LEGAL_NAMES = {'--bg': '--c-bg', '--surface': '--c-surface', '--raised': '--c-raised', '--text': '--c-text', '--muted': '--c-muted',
               '--line': '--c-border', '--accent': '--c-accent', '--accent-dk': '--c-accent-dk', '--on-accent': '--c-on-accent',
               '--r-md': '--r-md', '--r-lg': '--r-lg', '--r-pill': '--r-pill'}
# kofe-app ushkyn.json → flavour: fill / soft / ink
FLAVOURS = {'coffee': ('#B85418', '#FFEBDD', '#8A3D12'), 'matcha': ('#4F7A17', '#EEF5DF', '#3E5A12'),
            'special': ('#C8326B', '#FBE3EC', '#8E1E49'), 'tea': ('#9A6508', '#FFF3D6', '#6E4705'),
            'dessert': ('#8A3FB0', '#F3E8FA', '#5E2A7A'), 'kitchen': ('#17706F', '#DDF2F1', '#0F4F4E')}
GLASS = {'--c-glass-photo': 'rgba(245,245,243,.6)', '--c-glass-lightphoto': 'rgba(245,245,243,.7)',
         '--c-glass-plain': 'rgba(245,245,243,.94)', '--c-glass-dark': 'rgba(255,255,255,.12)',
         '--c-glass-dark-line': 'rgba(255,255,255,.32)'}
HEAVY_OK = set()   # owner 16.12: app style — the running strip of the promo (800) is gone with the redesign of the home page


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def css_of(p):
    text = read(p)
    if not p.endswith('.css'):
        text = '\n'.join(re.findall(r'<style>(.*?)</style>', text, re.S))
    return re.sub(r'/\*.*?\*/', '', text, flags=re.S)


def root_vars(css):
    m = re.search(r':root\s*\{(.*?)\}', css, re.S)
    return {k: re.sub(r'\s+', '', v) for k, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+?)\s*;', m.group(1))}


def resolve(v, value):
    while True:
        m = re.fullmatch(r'var\((--[\w-]+)\)', value)
        if not m:
            return value
        value = v[m.group(1)]


def rules(css):
    """(selector, body) of plain rules, @media bodies flattened"""
    css = re.sub(r'@(?:media|supports)[^{]*\{', '', css)
    return [(re.sub(r'\s+', ' ', s).strip(), b) for s, b in re.findall(r'([^{}@]+)\{([^{}]*)\}', css)]


def rule(css, sel):
    hit = [b for s, b in rules(css) if s == sel]
    assert hit, sel
    return hit[-1]


class TestTokenCopies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = root_vars(css_of('index.html'))

    def test_generated_pages_same_root(self):
        for p in HOME[1:] + ['otzyv/index.html']:
            self.assertEqual(root_vars(css_of(p)), self.main, '%s: :root — word for word the home page' % p)

    def test_404_and_ugolok_copy_values(self):
        # a copy holds only what the page uses, every value equal to the home page (as written and resolved)
        for p in ('404.html', 'ugolok/index.html'):
            v = root_vars(css_of(p))
            self.assertGreaterEqual(len(v), 15, p)
            for k, val in v.items():
                self.assertIn(k, self.main, '%s: %s — not a home page token' % (p, k))
                self.assertEqual(val, self.main[k], '%s: %s' % (p, k))
                self.assertEqual(resolve(v, val), resolve(self.main, self.main[k]), '%s: %s' % (p, k))
            for need in ('--c-bg', '--c-text', '--c-accent', '--c-focus', '--font-display', '--font-body', '--btn-accent', '--h-btn'):
                self.assertIn(need, v, p)

    def test_legal_css_values(self):
        v = root_vars(css_of(LEGAL_CSS))
        self.assertEqual(sorted(k for k in v if k not in ('--font-display', '--font-body')), sorted(LEGAL_NAMES))
        norm = lambda s: s.replace(' ', '').lower()
        for own, main in LEGAL_NAMES.items():
            self.assertEqual(norm(v[own]), norm(resolve(self.main, self.main[main])), '%s ≠ home %s' % (own, main))
        for k in ('--font-display', '--font-body'):
            self.assertTrue(v[k].startswith("'Onest'"), k)


class TestAppValues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = css_of('index.html')
        cls.v = root_vars(cls.css)

    def test_flavours(self):
        v = self.v
        for name, (fill, soft, ink) in FLAVOURS.items():
            self.assertEqual((v['--fl-%s' % name], v['--fl-%s-soft' % name], v['--fl-%s-ink' % name]), (fill, soft, ink), name)
        self.assertEqual((resolve(v, v['--fl-base']), resolve(v, v['--fl-base-soft']), resolve(v, v['--fl-base-ink'])),
                         ('#170EB2', '#E5EDFF', '#0E0C82'), 'base flavour = accent')

    def test_glass_and_radii(self):
        for k, val in GLASS.items():
            self.assertEqual(self.v[k], val, k)
        self.assertEqual([self.v[k] for k in ('--r-sm', '--r-md', '--r-card', '--r-lg', '--r-sheet', '--r-pill')],
                         ['12px', '20px', '24px', '28px', '40px', '999px'])
        self.assertEqual(self.v['--shade-top'].count('gradient('), 1)
        self.assertEqual(self.v['--shade-bottom'].count('gradient('), 1)
        self.assertEqual(self.v['--shade-hero'].count('gradient('), 1, 'redesign-polish: the shade under the hero caption')

    def test_buttons(self):
        css, v = self.css, self.v
        self.assertEqual([resolve(v, v[k]) for k in ('--h-btn', '--h-btn-2', '--h-btn-sm', '--h-btn-xs')], ['56px', '52px', '44px', '36px'])
        shared = rule(css, '.btn,.fab-menu')
        self.assertIn('font-family:var(--btn-font)', shared)
        btn = rule(css, '.btn')
        self.assertIn('font-weight:500', btn)
        self.assertIn('border-radius:var(--r-pill)', btn)
        self.assertIn('min-height:var(--h-btn-sm)', rule(css, '.btn.small'))
        xs = rule(css, '.btn.xs')
        self.assertIn('min-height:var(--h-btn-xs)', xs)
        self.assertIn('inset:-4px 0', rule(css, '.btn.xs::after'), 'extra small: 36 + 2×4 = 44 px of touch')
        self.assertIn('color:var(--c-on-highlight)', rule(css, '.btn.highlight'))

    def test_sticker(self):
        st = rule(self.css, '.sticker')
        for need in ('height:22px', 'padding:0 10px', 'border-radius:var(--r-pill)', 'background:var(--c-highlight)',
                     'color:var(--c-on-highlight)', 'font-size:11px', 'line-height:14px', 'font-weight:600', 'transform:rotate(-4deg)'):
            self.assertIn(need, st)

    def test_segmented_control(self):
        css = self.css
        self.assertIn('background:var(--c-raised)', rule(css, '.seg'))
        self.assertIn('padding:var(--s-4)', rule(css, '.seg'))
        btn = rule(css, '.seg-btn')
        self.assertIn('min-height:40px', btn)
        self.assertIn('inset:-2px 0', rule(css, '.seg-btn::after'), '40 + 2×2 = 44 px of touch')
        on = rule(css, '.seg-btn.on,.seg-btn[aria-current],.seg-btn[aria-pressed="true"]')
        for need in ('--tone-bg:var(--btn-runner)', 'font-weight:600', 'box-shadow:var(--shadow-runner)'):
            self.assertIn(need, on)
        self.assertEqual(resolve(self.v, self.v['--btn-runner']), '#FFFFFF', 'runner — white on the raised track')

    def test_glass_pieces(self):
        css = self.css
        self.assertIn('--tone-bg:var(--btn-glass)', rule(css, '.glass'))
        dark = rule(css, '.glass-dark')
        for need in ('--tone-bg:var(--btn-glass-dark)', 'border:1px solid var(--c-glass-dark-line)', 'color:#FFFFFF'):
            self.assertIn(need, dark)
        self.assertNotRegex(css, r'backdrop-filter', 'glass — a flat translucent fill, no blur')

    def test_cards_and_type(self):
        css = self.css
        self.assertIn('border-radius:var(--r-lg)', rule(css, '.card'))
        self.assertNotRegex(rule(css, '.card'), r'border:|box-shadow', 'cards — no border, no shadow (app design code)')
        self.assertIn('border-radius:var(--r-card)', rule(css, '.ph'))
        for sel, need in (('.t-name', ('font-size:14px', 'line-height:18px', 'font-weight:500')),
                          ('.t-price', ('font-size:15px', 'line-height:20px', 'font-weight:600')),
                          ('.t-big', ('font-size:22px', 'line-height:26px', 'font-weight:600', 'letter-spacing:-.3px'))):
            for n in need:
                self.assertIn(n, rule(css, sel), sel)

    def test_pieces_reach_kk_and_en(self):
        for p in HOME[1:]:
            css = css_of(p)
            for sel in ('.sticker', '.seg', '.seg-btn', '.glass', '.glass-dark', '.card', '.ph', '.t-name', '.t-price', '.t-big',
                        '.btn.secondary', '.btn.highlight', '.btn.ghost', '.btn.small', '.btn.xs'):
                self.assertTrue(any(s == sel or s.startswith(sel + ',') for s, _ in rules(css)), '%s: %s' % (p, sel))


class TestOneFont(unittest.TestCase):
    PAGES = HOME + TEXT_MENUS + OTHER + [LEGAL_CSS]

    def test_only_onest(self):
        for p in self.PAGES:
            text = read(p)
            faces = re.findall(r"@font-face\{font-family:'([^']+)';font-style:normal;font-weight:([\d ]+);font-display:swap;src:url\(([^)]+)\)", text)
            self.assertEqual(len(faces), 4, '%s: latin, cyrillic, cyrillic-ext, tenge' % p)
            for fam, weight, url in faces:
                self.assertEqual((fam, weight), ('Onest', '300 600'), p)
                self.assertTrue(os.path.isfile(os.path.join(ROOT, url.lstrip('/'))), '%s: %s' % (p, url))
            self.assertNotRegex(text, r'(?i)geologica|montserrat|comfortaa|golos|cormorant|fonts\.googleapis|fonts\.gstatic', p)

    def test_preload_onest_cyrillic(self):
        for p in HOME + TEXT_MENUS + OTHER:
            head = read(p).split('</head>')[0]
            pre = re.findall(r'<link rel="preload" href="([^"]+\.woff2)"', head)
            self.assertLessEqual(len(pre), 1, p)
            for url in pre:
                self.assertRegex(os.path.basename(url), r'^onest-300-600-cyrillic\.[0-9a-f]{8}\.woff2$', p)

    def test_no_weight_above_600(self):
        for p in self.PAGES:
            for sel, body in rules(css_of(p)):
                for w in re.findall(r'font-weight:\s*(\w+)', body):
                    if sel in HEAVY_OK:
                        continue
                    self.assertTrue(w.isdigit() and 300 <= int(w) <= 600, '%s: %s — font-weight %s (Onest 300–600 is loaded)' % (p, sel, w))
                m = re.search(r'(?:^|;)\s*font\s*:\s*(\d{3})\b', body)
                if m:
                    self.assertLessEqual(int(m.group(1)), 600, '%s: %s' % (p, sel))

    def test_sw_precache_fonts(self):
        sw = read('sw.js')
        fonts = re.findall(r"'(assets/fonts/[^']+)'", sw)
        self.assertEqual(sorted(re.sub(r'\.[0-9a-f]{8}\.', '.', f) for f in fonts),
                         ['assets/fonts/onest-300-600-cyrillic.woff2', 'assets/fonts/onest-300-600-latin.woff2'])
        for f in fonts:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, f)), f)

    def test_old_font_files_removed(self):
        # owner 17.12 («старое да убери»): the old families are deleted; only Onest is left in assets/fonts/
        woff = sorted(os.path.basename(f) for f in glob.glob(os.path.join(ROOT, 'assets/fonts/*.woff2')))
        self.assertTrue(woff)
        self.assertEqual([f for f in woff if not f.startswith('onest-')], [], 'only Onest font files')


class TestColourUse(unittest.TestCase):
    PAGES = HOME + TEXT_MENUS + OTHER

    def test_lemon_is_only_a_fill(self):
        for p in self.PAGES + [LEGAL_CSS]:
            for sel, body in rules(css_of(p)):
                self.assertNotRegex(body, r'(?:^|;)\s*(?:color|outline(?:-color)?|border(?:-color)?)\s*:[^;]*--(?:c|btn)-highlight',
                                    '%s: %s — lemon is never text or a line' % (p, sel))

    def test_brand_forest_only_for_intro(self):
        # app design code: brand forest only for the splash/intro and the icon, not instead of the accent.
        # owner 16.12: app style — the home top block is now the latte video with shades (no forest behind the logo)
        for p in HOME:
            used = sorted(sel for sel, body in rules(css_of(p)) if 'var(--c-brand)' in body)
            self.assertEqual(used, ['.intro-on .intro'], p)

    def test_no_old_theme_names(self):
        for p in self.PAGES + [LEGAL_CSS]:
            self.assertNotRegex(css_of(p), r'--(?:c-)?olive|--btn-green|--forest|--sage|--moss|--cream\b|--sale\b', p)

    def test_contrast_pairs(self):
        v = root_vars(css_of('index.html'))
        c = lambda k: rgb(resolve(v, v[k]))
        for fg, bg in (('--c-text', '--c-bg'), ('--c-text', '--c-surface'), ('--c-text', '--c-raised'),
                       ('--c-muted', '--c-bg'), ('--c-muted', '--c-surface'), ('--c-muted', '--c-raised'),
                       ('--c-on-accent', '--c-accent'), ('--c-on-accent', '--c-accent-dk'), ('--c-accent', '--c-accent-soft'),
                       ('--c-on-highlight', '--c-highlight'), ('--c-on-highlight', '--btn-highlight-p'),
                       ('--c-success', '--c-bg'), ('--c-warning', '--c-bg'), ('--c-danger', '--c-bg')):
            self.assertGreaterEqual(contrast(c(fg), c(bg)), 4.5, '%s on %s' % (fg, bg))
        for name in list(FLAVOURS) + ['base']:
            self.assertGreaterEqual(contrast(rgb('#FFFFFF'), c('--fl-%s' % name)), 4.5, 'white on %s' % name)
            self.assertGreaterEqual(contrast(c('--fl-%s-ink' % name), c('--fl-%s-soft' % name)), 4.5, '%s ink on soft' % name)
        for bg in ('--c-bg', '--c-surface', '--c-raised'):
            self.assertGreaterEqual(contrast(c('--c-focus'), c(bg)), 3, 'focus ring on %s' % bg)
        # text on light glass over a white page (the lightest case); over photos the glass sits on the --shade-* darkening
        a = 0.6
        glass = tuple(round(x * a + 255 * (1 - a)) for x in (245, 245, 243))
        self.assertGreaterEqual(contrast(c('--c-text'), glass), 4.5)


if __name__ == '__main__':
    unittest.main()
