"""Редизайн под мобильное приложение del Cappuccino (тема v5), этап 1 — главные /, /kk/, /en/ (решение владельца 31.10.2026).
Токены в одном :root (owner 16.12: app style — the store build of the app, «Ұшқын» colours); шрифт — только через
--font-display и --font-body, обе — Onest 300–600; прежние шрифты главные не грузят; заставка «мопед въезжает в логотип» — раз за сессию, не при
reduced-motion, без JS страница видна сразу; для поиска и аналитики всё на месте (h1, JSON-LD, hreflang, .f-legal).
Правки владельца 31.10: без чипов и лент блюд, «Формат» без цифр; в блоке «акция» — карточка «кофейная подписка — скоро,
в приложении» (с 1.11 — видео налива кофе, лениво, без JS — постер); шапка оверлея меню — одна строка и пилюли.
owner 16.12: app style — подписки нет (видео налива кофе — в hero), «акции» — одна карточка «Курица гриль»; стражи новых
блоков главной — tests/test_redesign_home.py.
Поведение скриптов (заставка, загрузчик видео, пилюля точки, заметка меню) гоняется в node на заглушке DOM, если node есть.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import glob, gzip, html as H, json, os, re, shutil, struct, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_perf import as_run  # noqa: E402  страница с кодом из assets/{home,site}.<хэш>.js, как её исполняет браузер

PAGES = {'ru': 'index.html', 'kk': 'kk/index.html', 'en': 'en/index.html'}
# owner 16.12: app style — the store build of kofe-app: v5.ts layout and sizes in the «Ұшқын» colours (ushkyn.json, flag
# EXPO_PUBLIC_USHKYN=1), font Onest. (Before 16.12 — v5 forest/olive with Geologica + Montserrat, 31.10.) The name V5 stays:
# other tests import it
V5 = {
    '--c-bg': '#FFFFFF', '--c-surface': '#F5F5F3', '--c-raised': '#ECEBE8', '--c-disabled': '#E5E3DF', '--c-text-disabled': '#9F9C9E',
    '--c-border': 'rgba(22,22,40,.12)', '--c-input-border': '#7D7B80', '--c-brand': '#426349', '--c-brand-cream': '#FEF1E7',
    '--c-text': '#161628', '--c-muted': '#68676F', '--c-accent': '#170EB2', '--c-accent-dk': '#0E0C82', '--c-on-accent': '#FFFFFF',
    '--c-accent-soft': '#E5EDFF', '--c-highlight': '#F5C842', '--c-on-highlight': '#161628',
    '--c-success': '#21763C', '--c-warning': '#8A5300', '--c-danger': '#C2140F', '--c-scrim': 'rgba(22,22,40,.4)',
    '--r-sm': '12px', '--r-md': '20px', '--r-card': '24px', '--r-lg': '28px', '--r-sheet': '40px', '--r-pill': '999px',
    '--s-2': '2px', '--s-4': '4px', '--s-8': '8px', '--s-12': '12px', '--s-16': '16px', '--s-24': '24px', '--s-32': '32px',
    '--fs-caption': '12px', '--fs-small': '14px', '--fs-body': '16px', '--fs-title': '22px', '--fs-heading': '28px', '--fs-price': '22px',
    '--lh-caption': '16px', '--lh-small': '20px', '--lh-body': '22px', '--lh-title': '28px', '--lh-heading': '34px', '--lh-price': '28px',
    '--h-button': '56px', '--h-touch': '48px',
    '--shadow-floating': '0 8px 24px rgba(20,24,20,.16)', '--shadow-runner': '0 2px 6px rgba(20,24,20,.1)',
}
OLD_FONTS = r'Comfortaa|Golos|Cormorant|Geologica|Montserrat'   # owner 16.12: app style — only Onest
KAZAKH = 'әғқңөұүһіӘҒҚҢӨҰҮҺІ'


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def style(html):
    """текст <style> без переводов строк (на /kk/ и /en/ генератор раскладывает @media по строкам)"""
    return re.sub(r'\s*\n\s*', '', re.search(r'<style>\n(.*?)</style>', html, re.S).group(1))


def root_vars(html):
    return dict(re.findall(r'(--[\w-]+):\s*([^;]+?)\s*;', re.search(r':root\{(.*?)\}', style(html), re.S).group(1)))


def css_flat(html):
    """<style> страницы без комментариев и переводов строк (для разбора правил)"""
    css = html[html.index('<style>') + 7:html.index('</style>')]
    return re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', css, flags=re.S))


def split_vals(v):
    """значения сокращения по пробелам, не разрывая calc(…) и env(…)"""
    out, depth, cur = [], 0, ''
    for ch in v.strip():
        depth += (ch == '(') - (ch == ')')
        if ch == ' ' and not depth:
            out, cur = (out + [cur]) if cur else out, ''
        else:
            cur += ch
    return out + [cur] if cur else out


def cascade(css, tag, classes, width):
    """итоговые padding-*/margin-* у элемента <tag class="classes"> (сам по себе, без предков и состояний) при ширине окна
    width: правила верхнего уровня и @media с max-/min-width, победитель — по специфичности, затем по порядку в файле;
    сокращения padding/margin/padding-block раскладываются по сторонам. Так видно, что .shell перебивает footer{…}"""
    sides = ('top', 'right', 'bottom', 'left')

    def walk(css, ok=True):
        for r in seo.css_rules(css):
            pre, body = r.split('{', 1)
            pre = pre.strip()
            if pre.startswith('@media'):
                conds = re.findall(r'\(([^)]*)\)', pre)
                fits = bool(conds) and 'print' not in pre and all(re.match(r'(max|min)-width:\d+px$', c) for c in conds) and all(
                    (width <= int(c.split(':')[1][:-2])) if c.startswith('max') else (width >= int(c.split(':')[1][:-2])) for c in conds)
                yield from walk(body[:-1], ok and fits)
            elif not pre.startswith('@') and ok:
                yield pre, body[:-1]

    hits = []
    for i, (pre, body) in enumerate(walk(css)):
        for sel in (x.strip() for x in pre.split(',')):
            m = re.match(r'^(\*|[a-z][a-z0-9]*)?((?:\.[\w-]+)*)$', sel)
            if not m or not sel:
                continue
            t, cls = m.group(1), [c for c in m.group(2).split('.') if c]
            if t not in (None, '*', tag) or not set(cls) <= set(classes):
                continue
            hits.append(((len(cls), int(t not in (None, '*'))), i, body))
    got = {}
    for _, _, body in sorted(hits, key=lambda h: (h[0], h[1])):
        for decl in filter(None, body.split(';')):
            prop, val = (x.strip() for x in decl.split(':', 1))
            if prop in ('padding', 'margin'):
                v = split_vals(val)
                v = {1: v * 4, 2: v * 2, 3: v + v[1:2], 4: v}[len(v)]
                got.update({'%s-%s' % (prop, side): x for side, x in zip(sides, v)})
            elif prop == 'padding-block':
                v = split_vals(val)
                got.update({'padding-top': v[0], 'padding-bottom': v[-1]})
            elif re.match(r'(padding|margin)-(top|right|bottom|left)$', prop):
                got[prop] = val
    return got


def find_node():
    ver = lambda p: [int(x) for x in re.findall(r'\d+', p.split('/node/')[-1].split('/')[0])]
    return shutil.which('node') or (sorted(glob.glob(os.path.expanduser('~/.nvm/versions/node/*/bin/node')), key=ver) or [None])[-1]


class TestTokensAndFonts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {l: read(p) for l, p in PAGES.items()}

    def test_v5_tokens_on_all_three(self):
        for l, html in self.pages.items():
            v = root_vars(html)
            for k, want in V5.items():
                self.assertEqual(v.get(k), want, '%s: токен %s' % (l, k))
            self.assertEqual(style(html).count(':root{'), 1, '%s: токены — в одном :root' % l)
            # owner 16.12: app style — one set of names: the old aliases (--forest, --sale, olive…) are gone, not kept in parallel
            for old in ('--forest', '--forest-dk', '--cream', '--olive', '--sale', '--ink', '--line', '--c-olive', '--c-olive-text', '--btn-green', '--btn-olive'):
                self.assertNotIn(old, v, '%s: прежнее имя %s' % (l, old))

    def test_no_cream_in_interface(self):
        """владелец 31.10: крем (#FEF1E7, #F7E7D8) — только цвет бренда (--c-brand-cream: логотип, мопед, светлое на зелёном),
        в токенах интерфейса и в правилах его нет; manifest — белый фон"""
        cream = r'(?i)#FEF1E7|#F7E7D8|#F7EFE2|#E9DDD0|254,\s*241,\s*231'
        for l, html in self.pages.items():
            v = root_vars(html)
            ui = {k: x for k, x in v.items() if k != '--c-brand-cream'}
            self.assertEqual([k for k, x in ui.items() if re.search(cream, x)], [], '%s: крем в токенах интерфейса' % l)
            rules = re.sub(r':root\{.*?\}', '', style(html), count=1, flags=re.S)
            self.assertNotRegex(rules, cream, '%s: крем числом в правилах' % l)
            for use in re.findall(r'[^;{}]*var\(--c-brand-cream\)[^;{}]*', rules):
                sel = re.search(r'([^{}]*)\{[^{}]*' + re.escape(use), rules).group(1)
                self.assertRegex(sel, r'hero-zone|tile-cap', '%s: крем — только на зелёном (видеозона, плитка подписки): %s' % (l, use))
        self.assertEqual(json.loads(read('manifest.webmanifest'))['background_color'], '#FFFFFF')

    def test_font_only_through_two_variables(self):
        for l, html in self.pages.items():
            v = root_vars(html)
            self.assertTrue(v['--font-display'].startswith("'Onest'"), l)      # owner 16.12: app style
            self.assertTrue(v['--font-body'].startswith("'Onest'"), l)
            css = re.sub(r'@font-face\{[^}]*\}', '', re.sub(r'/\*.*?\*/', '', style(html), flags=re.S))
            fams = re.findall(r'font-family:\s*([^;}]+)', css)
            self.assertTrue(fams)
            self.assertEqual(v['--btn-font'], 'var(--font-display)', '%s: подпись кнопок — шрифтом заголовков' % l)
            for f in fams:
                self.assertIn(f.strip(), ('var(--font-display)', 'var(--font-body)', 'var(--btn-font)'), '%s: font-family:%s — только через переменные' % (l, f))
            for f in re.findall(r'(?<![\w-])font:\s*([^;}]+)', css):
                self.assertRegex(f, r'^(inherit|[\d./a-z ]+var\(--font-body\))$', '%s: font:%s' % (l, f))
            self.assertEqual(sorted(set(re.findall(r"@font-face\{font-family:'([^']+)'", html))), ['Onest'], l)

    def test_old_fonts_not_loaded(self):
        for l, html in self.pages.items():
            self.assertNotRegex(html, OLD_FONTS, '%s: прежние шрифты главные не грузят (owner 16.12: app style — только Onest)' % l)
        head = self.pages['ru'].split('</head>')[0]
        pre = re.findall(r'<link rel="preload" href="([^"]+)"', head)
        # owner 16.12: app style — второй preload — постер видео hero (картинка первого экрана), шрифт — по-прежнему один
        self.assertEqual([os.path.basename(p).split('.')[0] for p in pre], ['onest-300-600-cyrillic', 'latte-hero-poster'],
                         'one font preload (Onest cyrillic) + the hero poster')
        for p in pre:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, p)), p)
        sw = read('sw.js')
        self.assertNotRegex(re.search(r'PRECACHE\s*=\s*\[(.*?)\]', sw, re.S).group(1), OLD_FONTS, 'sw.js не тянет старые шрифты')

    def test_kazakh_and_tenge_subsets(self):
        for l, html in self.pages.items():
            for fam in ('Onest',):
                faces = re.findall(r"@font-face\{font-family:'%s'[^}]*\}" % fam, html)
                ranges = ' '.join(re.findall(r'unicode-range:([^;}]+)', ' '.join(faces)))
                for need in ('U+0460-052F', 'U+0400-045F', 'U+20B8'):     # cyrillic-ext (ә ғ қ ң ө ү һ), cyrillic (і ұ), ₸
                    self.assertIn(need, ranges, '%s: %s без %s' % (l, fam, need))
                for src in re.findall(r'url\(([^)]+)\)', ' '.join(faces)):
                    self.assertTrue(os.path.isfile(os.path.join(ROOT, src.lstrip('/'))), src)

    def test_font_files_have_kazakh_letters_and_tenge(self):
        try:
            import brotli  # noqa: F401
        except ImportError:
            self.skipTest('нет модуля brotli — woff2 не распаковать')
        html = self.pages['kk']
        for fam in ('Onest',):
            files = [os.path.join(ROOT, u.lstrip('/')) for u in re.findall(r"@font-face\{font-family:'%s'[^}]*url\(([^)]+)\)" % fam, html)]
            have = set()
            for f in files:
                have |= woff2_cmap(f, [ord(ch) for ch in KAZAKH + '₸'])
            missing = ''.join(ch for ch in KAZAKH + '₸' if ord(ch) not in have)
            self.assertEqual(missing, '', '%s: нет глифов %s' % (fam, missing))


def woff2_cmap(path, cps):
    """кодовые точки из cps, которые есть в cmap woff2-файла (таблица cmap в woff2 не преобразуется — только сжата brotli)"""
    import brotli
    tags = ['cmap', 'head', 'hhea', 'hmtx', 'maxp', 'name', 'OS/2', 'post', 'cvt ', 'fpgm', 'glyf', 'loca', 'prep', 'CFF ', 'VORG', 'EBDT',
            'EBLC', 'gasp', 'hdmx', 'kern', 'LTSH', 'PCLT', 'VDMX', 'vhea', 'vmtx', 'BASE', 'GDEF', 'GPOS', 'GSUB', 'EBSC', 'JSTF', 'MATH',
            'CBDT', 'CBLC', 'COLR', 'CPAL', 'SVG ', 'sbix', 'acnt', 'avar', 'bdat', 'bloc', 'bsln', 'cvar', 'fdsc', 'feat', 'fmtx', 'fvar',
            'gvar', 'hsty', 'just', 'lcar', 'mort', 'morx', 'opbd', 'prop', 'trak', 'Zapf', 'Silf', 'Glat', 'Gloc', 'Feat', 'Sill']
    with open(path, 'rb') as f:
        d = f.read()

    def b128(o):
        v = 0
        for i in range(5):
            c = d[o + i]
            v = (v << 7) | (c & 0x7f)
            if not c & 0x80:
                return v, o + i + 1
    n, comp = struct.unpack('>H', d[12:14])[0], struct.unpack('>I', d[20:24])[0]
    o, tables = 48, []
    for _ in range(n):
        flags = d[o]
        o += 1
        tag = tags[flags & 0x3f] if flags & 0x3f != 63 else d[o:o + 4].decode('latin1')
        o += 4 if flags & 0x3f == 63 else 0
        ln, o = b128(o)
        tv, tr = (flags >> 6) & 3, ln
        if (tag in ('glyf', 'loca') and tv == 0) or (tag not in ('glyf', 'loca') and tv != 0):
            tr, o = b128(o)
        tables.append((tag, tr))
    data, off = brotli.decompress(d[o:o + comp]), 0
    for tag, tr in tables:
        if tag == 'cmap':
            cm = data[off:off + tr]
            break
        off += tr
    found = set()
    for i in range(struct.unpack('>H', cm[2:4])[0]):
        _, _, so = struct.unpack('>HHI', cm[4 + 8 * i:12 + 8 * i])
        fmt = struct.unpack('>H', cm[so:so + 2])[0]
        if fmt == 4:
            seg = struct.unpack('>H', cm[so + 6:so + 8])[0] // 2
            ends = struct.unpack('>%dH' % seg, cm[so + 14:so + 14 + 2 * seg])
            starts = struct.unpack('>%dH' % seg, cm[so + 16 + 2 * seg:so + 16 + 4 * seg])
            found |= {cp for cp in cps for a, b in zip(starts, ends) if a <= cp <= b}
        elif fmt == 12:
            for g in range(struct.unpack('>I', cm[so + 12:so + 16])[0]):
                a, b, _ = struct.unpack('>III', cm[so + 16 + 12 * g:so + 28 + 12 * g])
                found |= {cp for cp in cps if a <= cp <= b}
    return found


class TestIntro(unittest.TestCase):
    """заставка: мопед въезжает в логотип — раз за сессию, ≤ 1,5 с, не при reduced-motion, без JS её нет"""

    @classmethod
    def setUpClass(cls):
        cls.pages = {l: read(p) for l, p in PAGES.items()}
        cls.js = seo.INTRO_RE.search(cls.pages['ru'].split('</head>')[0]).group(0)

    def test_same_script_in_head_of_three(self):
        for l, html in self.pages.items():
            head = html.split('</head>')[0]
            self.assertEqual(head.count(self.js), 1, l)
            self.assertLess(head.index(self.js), head.index('<style>'), '%s: класс ставится до отрисовки — без мелькания' % l)

    def test_reduced_motion_and_storage_in_try(self):
        js = self.js
        self.assertRegex(js, r"^<script>\(function\(\)\{try\{.*\}catch\(e\)\{\}\}\)\(\);</script>$", 'всё — внутри try/catch')
        self.assertIn("matchMedia('(prefers-reduced-motion: reduce)').matches", js)
        self.assertIn("sessionStorage.getItem('dc_intro')", js)
        self.assertLess(js.index('reduced-motion'), js.index("classList.add('intro-on')"))
        delay = int(re.search(r"classList\.remove\('intro-on'\)\},(\d+)\)", js).group(1))
        self.assertLessEqual(delay, 1500, 'заставка не дольше 1,5 с')

    def test_css_hidden_without_js_and_on_reduced_motion(self):
        for l, html in self.pages.items():
            css = style(html)
            self.assertIn('.intro{display:none}', css, '%s: без класса (нет JS, повторный заход) заставки нет' % l)
            self.assertIn('@media(prefers-reduced-motion:reduce){.intro{display:none!important}}', css, l)
            self.assertIn('pointer-events:none', re.search(r'\.intro-on \.intro\{([^}]*)\}', css).group(1), '%s: клики проходят' % l)
            out = re.search(r'animation:intro-out ([\d.]+)s ease ([\d.]+)s', css)
            self.assertLessEqual(float(out.group(1)) + float(out.group(2)), 1.5, l)
            for kf in ('moped-in', 'fade-in', 'intro-out'):
                self.assertIn('@keyframes %s{' % kf, css, l)
            # мопед и надпись — файлами с хэшем (кэш навечно), не инлайном; оба есть и не тяжёлые
            for name in ('logo-text', 'moped-side'):
                srcs = set(re.findall(r'src="/?(assets/%s\.[0-9a-f]{8}\.svg)"' % name, html))
                self.assertEqual(len(srcs), 1, '%s: %s' % (l, name))
                self.assertLessEqual(os.path.getsize(os.path.join(ROOT, srcs.pop())), 40 * 1024)
            # fixes-1612: + the flat waves beside the desktop menu (≤ 1 KB, colours from tokens — TestMenuWaves)
            body = re.sub(r'<svg class="(?:grill-fire|icons|mm-waves)".*?</svg>', '', html.split('</head>')[1], flags=re.S)
            self.assertNotIn('<path', body, '%s: большие SVG не инлайним (кроме огня акции, спрайта значков кнопок и волн меню)' % l)

    def test_intro_behaviour_in_node(self):
        node = find_node()
        if not node:
            self.skipTest('нет node')
        js = re.search(r'<script>(.*)</script>', self.js, re.S).group(1)
        harness = r"""
const vm = require('vm'); const js = %s; const out = {};
function run(name, opts) {
  const cls = new Set(), timers = [], store = {};
  const ctx = { document: { documentElement: { classList: { add: c => cls.add(c), remove: c => cls.delete(c) } } },
    matchMedia: () => ({ matches: !!opts.reduce }), setTimeout: (f, ms) => timers.push([f, ms]),
    location: { hash: opts.hash || '' } };   // owner 18.12 (promo-ny-1812): no intro on the ad link /#novyi-god
  if (opts.storage !== 'none') ctx.sessionStorage = opts.storage === 'throw'
    ? { getItem() { throw new Error('SecurityError'); }, setItem() { throw new Error('SecurityError'); } }
    : { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; } };
  vm.createContext(ctx);
  const res = [];
  for (let i = 0; i < (opts.times || 1); i++) {
    vm.runInContext(js, ctx); const shown = cls.has('intro-on');
    const t = timers.splice(0); t.forEach(([f]) => f());
    res.push({ shown, timers: t.map(x => x[1]), after: cls.has('intro-on') });
  }
  out[name] = res;
}
run('first_then_second', { times: 2 });
run('reduce', { reduce: true });
run('storage_throws', { storage: 'throw' });
run('no_storage', { storage: 'none' });
run('ad_link', { hash: '#novyi-god' });
run('other_hash', { hash: '#menu' });
console.log(JSON.stringify(out));
""" % json.dumps(js)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'intro.js')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(harness)
            r = subprocess.run([node, f], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        got = json.loads(r.stdout)
        first, second = got['first_then_second']
        self.assertTrue(first['shown'] and not first['after'] and first['timers'] == [1500], first)
        self.assertFalse(second['shown'], 'второй заход за сессию — без заставки')
        for k in ('reduce', 'storage_throws', 'no_storage', 'ad_link'):
            self.assertEqual(got[k], [{'shown': False, 'timers': [], 'after': False}], k)
        self.assertTrue(got['other_hash'][0]['shown'], 'other links keep the intro')


class TestPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {l: read(p) for l, p in PAGES.items()}
        cls.live = {l: as_run(h) for l, h in cls.pages.items()}      # + файлы кода defer (11.11: код главной вынесен)
        cls.i18n = seo.i18n()

    def test_seo_and_analytics_kept(self):
        for l, html in self.pages.items():
            self.assertEqual(len(re.findall(r'<h1>', html)), 1, l)
            self.assertIn('<script type="application/ld+json">', html.split('</head>')[0], l)
            self.assertEqual(len(re.findall(r'<link rel="alternate" hreflang="(?:ru|kk|en|x-default)"', html)), 4, l)
            self.assertEqual(len(re.findall(r'<link rel="canonical"', html)), 1, l)
            self.assertIn('<meta property="og:title"', html, l)
            self.assertIn(seo.AN_MARK, html.split('</head>')[0], l)
            foot = re.search(r'<footer\b.*?</footer>', html, re.S).group(0)
            self.assertIn('<a class="btn secondary f-ugolok" href="/ugolok/" onclick="track(\'cta_ugolok\')">', foot, l)   # owner 16.12: app style
        self.assertIn('<h1>Вкус,<br>который<br>собирает <span>близких</span></h1>', self.pages['ru'], 'h1 главной — прежний текст (без точки — 1.11)')

    def test_headings_without_trailing_period(self):
        """владелец 1.11: «точки в заголовках убери» — ни один видимый h1/h2/h3 на трёх главных (и заголовок окна выбора
        филиала) не кончается точкой; текст абзацев не трогаем"""
        import html as H
        for l, html in self.pages.items():
            body = html.split('</head>')[1]
            heads = [(m.group(1), H.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip())
                     for m in re.finditer(r'<h([123])\b[^>]*>(.*?)</h\1>', body, re.S)]
            self.assertGreaterEqual(len(heads), 15, l)
            self.assertEqual([t for _, t in heads if t.endswith('.')], [], '%s: заголовки с точкой в конце' % l)
        self.assertIn('<h3 id="modal-h">Выберите филиал</h3>', self.pages['ru'], 'заголовок окна выбора филиала (имя диалога — aria-labelledby)')

    def test_owner_cuts_31_10(self):
        """правки владельца 31.10: без чипов и лент блюд, «Формат» без цифр и надзаголовка; кнопки hero остаются"""
        for l, html in self.pages.items():
            self.assertNotRegex(html, r'class="(?:chips?|rail[^"]*|dish|feed[^"]*)"', '%s: чипов и лент блюд нет' % l)
            self.assertNotRegex(html, r'openMenuAt|[?&]at=|menu_chip|menu_pick', l)
            feats = re.search(r'<div class="f-grid" id="features">(.*?)\n *</div>', html, re.S).group(1)   # owner 16.12: app style — плитки в «о нас»
            self.assertNotIn('<p class="tag">', feats, '%s: без надзаголовка «больше, чем кофейня»' % l)
            self.assertNotRegex(feats, r'<b>\d+</b>', '%s: без цифр 01–06' % l)
            self.assertEqual(len(re.findall(r'<article><svg class="f-ic"[^>]*><use href="#f-[\w-]+"/></svg><h3>', feats)), 6, l)   # 1.11: со значком
            actions = re.search(r'<div class="actions">(.*?)</div>', html, re.S).group(1)
            # owner 16.12: бронь — главная кнопка, маршрут, заказ в приложении — неактивен (без события); меню — чипы на фото
            for ev in ('cta_book', 'cta_route'):
                self.assertIn("track('%s'" % ev, actions, l)
            self.assertNotIn('cta_order', actions, l)
            self.assertIn("track('cta_menu',{src:'hero'})", html, l)
        self.assertNotIn('больше, чем кофейня', self.pages['ru'])

    # owner 16.12 («кофейную подписку не продаем еще»): плитки подписки нет — страж «подписки нет ни на одной главной»
    # перенесён в tests/test_redesign_home.py (TestNoSubscription); видео налива кофе теперь в hero (test_hero_video_files_and_credits)

    def test_promo_card(self):
        """owner 16.12: app style — «акции» — одна карточка приложения «Курица гриль» (радиус 28, видео во всю карточку,
        тень снизу, лимонная наклейка «акция», название, старая цена зачёркнута, новая — в лимонной пилюле); подписки нет"""
        for l, html in self.pages.items():
            promo = re.search(r'<section class="promo sec shell" id="promo"[^>]*>(.*?)</section>', html, re.S).group(1)
            self.assertIn('<h2 id="promo-h">%s</h2>' % self.i18n[l]['home']['promo_h2'], promo, '%s: «акции» — множественное' % l)
            self.assertEqual(re.findall(r'<a class="(promo-card[^"]*)"', promo), ['promo-card grill-promo'], l)
            self.assertNotRegex(promo, r'promo-tile|sub-tile|grill-frame', l)
        self.assertEqual([self.i18n[l]['home']['promo_h2'] for l in ('ru', 'kk', 'en')], ['акции', 'акциялар', 'offers'])
        css = re.sub(r'/\*.*?\*/', '', style(self.pages['ru']), flags=re.S)
        rule = lambda sel: re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
        self.assertIn('border-radius:var(--r-lg)', rule('.promo-card'))
        self.assertEqual(root_vars(self.pages['ru'])['--r-lg'], '28px')
        self.assertIn('background:var(--c-highlight);color:var(--c-on-highlight)', rule('.grill-price .sale'))

    def test_grill_tile_price_only_and_link(self):
        """карточка «Курицы гриль» (владелец 11.11: «само видео кликабельное»; owner 16.12: app style — подпись и цена поверх
        видео): вся карточка — ссылка: на главной открывает меню на «Блюда на гриле» (openGrill, событие cta_grill), на /kk/ и
        /en/ — меню главной на своём языке сразу на гриле; имя для экранного диктора — название и цены (подпись aria-hidden);
        внутри нет других элементов управления. «Курица гриль» — во всех кофейнях (11.11)"""
        hash_re = re.search(r'const MENU_HASH=/(.*?)/;', self.live['ru']).group(1)
        nb = '\u00a0'
        # owner 16.12: grill price 4 500 (6 000 struck out)
        labels = {'ru': 'Курица гриль за 4%s500%s₸ вместо 6%s000%s₸ — смотреть в меню' % (nb, nb, nb, nb),
                  'kk': 'Грильдегі тауық, 4%s500%s₸ — Мәзірді қарау' % (nb, nb),
                  'en': 'Grilled chicken: 4%s500%s₸ instead of 6%s000%s₸ — See the menu' % (nb, nb, nb, nb)}
        for l, html in self.pages.items():
            tile = re.search(r'\n *<a class="promo-card grill-promo" ([^>]*)>\n(.*?)\n *</a>\n', html, re.S)
            self.assertIsNotNone(tile, '%s: карточка «Курицы гриль» — ссылка' % l)
            attrs, body = dict(re.findall(r'([\w-]+)="([^"]*)"', tile.group(1))), tile.group(2)
            self.assertEqual(attrs['aria-label'], labels[l], l)
            self.assertRegex(attrs['href'].lstrip('/'), hash_re, '%s: ссылка проходит через MENU_HASH главной' % l)
            self.assertIn('-grill', attrs['href'], l)
            self.assertIn("track('cta_grill')" if l != 'ru' else 'openGrill()', attrs['onclick'], l)
            self.assertNotRegex(body, r'<(?:a|button|input)\b|tabindex="0"', '%s: внутри ссылки нет других элементов управления' % l)
            self.assertIn('<span class="pc-cap" aria-hidden="true">', body, '%s: подпись — для глаз, диктор читает aria-label' % l)
            self.assertRegex(body, r'<span class="grill-price"><s>6%s000%s₸</s><span class="sale">4%s500%s₸</span></span>' % (nb, nb, nb, nb), l)
            self.assertIn('<video class="grill-video"', body)
            self.assertIn('<span class="sticker">%s</span>' % self.i18n[l]['home']['sticker'], body, l)
        flat = lambda x: re.sub(r'(?m)^[ \t]+(?=<)', '', x)     # на /kk/ и /en/ отступов в <body> нет (seo.light) — сравниваем без них
        vid = lambda h: re.search(r'<video class="grill-video".*?</video>', h, re.S).group(0)
        self.assertEqual(vid(self.pages['kk']).replace('"/assets/', '"assets/'), flat(vid(self.pages['ru'])), 'на /kk/ — то же видео, что на главной')
        html = self.pages['ru']
        # во всех кофейнях: у позиции нет only, в разметке — нет availableAtOrFrom, в текстовых меню — нет «только: …»
        self.assertRegex(html, r"\{n:'Курица гриль', p:4500, old:6000, m:\['new'\]\}")   # owner 16.12: grill price 4 500
        ld = json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', html, re.S).group(1))
        menu = next(n for n in ld['@graph'] if n.get('@id', '').endswith('#menu'))
        it = [i for s in menu['hasMenuSection'] for i in s['hasMenuItem'] if i['name'] == 'Курица гриль']
        self.assertEqual(len(it), 1)
        self.assertNotIn('availableAtOrFrom', json.dumps(it[0]), 'курица — во всех кофейнях')
        for path, name in (('menyu/index.html', 'Курица гриль'), ('kk/menyu/index.html', 'Грильдегі тауық'), ('en/menu/index.html', 'Grilled chicken')):
            row = re.search(r'<li><span class="n">%s\b(.*?)</li>' % re.escape(name), read(path)).group(1)
            self.assertNotRegex(row, r'(?i)только|тек мына|only at|<em>', '%s: у курицы нет «только: …»' % path)

    def test_attention_strip_gone(self):
        """owner 16.12: app style — полосы «ВНИМАНИЕ» под акцией больше нет (была 11.11); блок акций появляется целиком"""
        for l, html in self.pages.items():
            self.assertNotIn('promo-run', html, l)
            self.assertNotIn('ВНИМАНИЕ', html.split('</head>')[1], l)
        self.assertIn('.promo,', seo.MOTION_SEL)
        self.assertNotIn('.promo-card', seo.MOTION_SEL, 'карточка не въезжает отдельно от заголовка')

    def test_branches_large(self):
        """размеры точек (владелец 11.11: «крупно»; owner 16.12: app style — одобренный макет приложения): нижний лист —
        заголовок 22, строка точки: название 15 жирно, адрес и часы 13, «ближайшая» 12, кнопки 44 (касание ≥ 44) по 15;
        карточки точек /, /kk/, /en/: название 16 жирно, часы пилюлей 12, адрес 14, кнопки 36 + поле касания; /otzyv — как было;
        текст — тёмный или приглушённый на белом (≥ 4,5:1)"""
        sizes = lambda css, sel: dict(re.findall(r'(font-size|line-height|width|height|min-height):([^;}]+)', re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)))
        css = css_flat(self.pages['ru'])
        want = {'.sheet h3': {'font-size': 'var(--fs-title)'}, '.sheet .status': {'font-size': 'var(--fs-small)'},
                '.bn b': {'font-size': '15px', 'line-height': '20px'}, '.bn small': {'font-size': '13px'},
                '.bn i': {'font-size': 'var(--fs-caption)'}, '.br-pick': {'min-height': '64px'},
                '.br-acts .btn': {'min-height': 'var(--h-btn-sm)', 'font-size': '15px'}}
        for sel, need in want.items():
            got = sizes(css, sel)
            for k, v in need.items():
                self.assertEqual(got.get(k), v, 'ru: %s %s' % (sel, k))
        for l, html in self.pages.items():
            c = css_flat(html)
            loc = {'.lc-head small': {'font-size': 'var(--fs-body)'}, '.lc-hrs': {'font-size': 'var(--fs-caption)'},
                   '.loc-card h3': {'font-size': 'var(--fs-small)'}, '.loc-meta,.loc-about,.loc-amen': {'font-size': 'var(--fs-caption)'}}
            for sel, need in loc.items():
                got = sizes(c, sel)
                for k, v in need.items():
                    self.assertEqual(got.get(k), v, '%s: %s %s' % (l, sel, k))
        v = root_vars(self.pages['ru'])
        self.assertEqual((v['--fs-title'], v['--fs-body'], v['--fs-small'], v['--fs-caption'], v['--h-btn-sm'], v['--h-btn-xs']),
                         ('22px', '16px', '14px', '12px', '44px', '36px'))
        self.assertIn(".btn.xs::after{content:'';position:absolute;inset:-4px 0}", style(self.pages['ru']), 'маленькая кнопка — поле касания 44')
        oz = css_flat(read('otzyv/index.html'))
        # owner 16.12: app style — the name is the title of the type scale (--fs-title = 22px, checked above)
        for sel, need in {'.fb-card h2': {'font-size': 'var(--fs-title)'}, '.fb-addr': {'font-size': '18px'}, '.fb-phone': {'font-size': '15px'},
                          '.fb-btn': {'min-height': '56px', 'font-size': '17px'}, '.fb-btn .ic': {'width': '22px', 'height': '22px'}}.items():
            got = sizes(oz, sel)
            for k, val in need.items():
                self.assertEqual(got.get(k), val, '/otzyv: %s %s' % (sel, k))
        # текст карточек — --c-text / --c-muted / --c-accent на белом, часы — accent-dk на accent-soft: ≥ 4,5:1
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import test_polish_main as pm
        for tok in ('--c-text', '--c-muted', '--c-accent'):
            self.assertGreaterEqual(pm.contrast(pm.hexrgb(v[tok]), pm.hexrgb(v['--c-bg'])), 4.5, tok)
        self.assertGreaterEqual(pm.contrast(pm.hexrgb(v['--c-accent-dk']), pm.hexrgb(v['--c-accent-soft'])), 4.5, 'часы на пилюле')

    def test_grill_deep_link_in_node(self):
        """плитка на /kk/ и /en/ ведёт на /#menu-grill-kk|-en: меню главной открывается на этом языке сразу на «Блюда на гриле»
        (раздел ищется по русскому ключу s.t в данных, перевод — только при показе); событие cta_grill — один раз, при нажатии
        на плитку, а не при переходе по ссылке. Скрипты главной целиком, на заглушке DOM из tests/test_polish_main.py"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # заглушка DOM — из соседнего теста, как бы ни запускали
        import test_polish_main as pm
        harness = pm.FOCUS_HARNESS.split('ctx.window = ctx;')[0]
        harness = harness.replace('requestAnimationFrame: () => 0', 'requestAnimationFrame: f => (f(), 0)')
        harness = harness.replace("location: { hash: '', pathname: '/', search: '' }", "location: { hash: process.argv[3], pathname: '/', search: '' }")
        harness += """ctx.window = ctx; vm.createContext(ctx); scripts.forEach(s => vm.runInContext(s, ctx));
const R = c => vm.runInContext(c, ctx);
const ev = R('dataLayer').map(a => [...a]).filter(a => a[0] === 'event');
console.log(JSON.stringify({lang: R('menuLang'), open: els['menu-modal'].classList.contains('open'), tab: R('menuTab'), cat: R('menuCat'),
  grill: R("MENU_KITCHEN.findIndex(s=>s.t==='Блюда на гриле')"), events: ev.map(e => e[1])}));
"""
        with tempfile.TemporaryDirectory() as d:
            h = os.path.join(d, 'g.js')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            for hsh, lang in (('#menu-grill-kk', 'kk'), ('#menu-grill-en', 'en'), ('#menu-grill', 'ru')):
                r = subprocess.run([node, h, pm.main_file(d), hsh], capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr[-1500:])
                got = json.loads(r.stdout.strip().splitlines()[-1])
                self.assertEqual((got['lang'], got['open'], got['tab']), (lang, True, 'kitchen'), hsh)
                self.assertGreaterEqual(got['grill'], 0)
                self.assertEqual(got['cat'], got['grill'], '%s: меню — на «Блюда на гриле»' % hsh)
                self.assertNotIn('cta_grill', got['events'], '%s: переход по ссылке — не нажатие на плитку' % hsh)

    def test_grill_opens_the_card_in_node(self):
        """owner 17.12: «нажал на рекламную курицу гриль и попадаю в отдел блюда на гриле, надо чтобы сразу на курицу шло» —
        the promo tile and the hero pill on / (their own onclick, run as is), /#menu-grill(-kk|-en) from outside and «Курица
        гриль» pressed while the menu is already open: the card «Курица гриль» (menu/cards.json) opens over the menu at
        «Блюда на гриле», in the menu language; one menu_open, cta_grill only on a tap; closing the card leaves the grill
        section; cards.json not loaded — the menu still stays at the grill section. One place: showGrill() in tools/home.js"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import test_polish_main as pm
        harness = pm.FOCUS_HARNESS.split('ctx.window = ctx;')[0]
        harness = harness.replace('requestAnimationFrame: () => 0', 'requestAnimationFrame: f => (f(), 0)')
        harness = harness.replace("location: { hash: '', pathname: '/', search: '' }", "location: { hash: process.argv[3], pathname: '/', search: '' }")
        # cards.json: the file; 'fail' — not loaded; 'late:<file>' — comes only after the tap (release())
        harness = harness.replace('fetch: () => new Promise(() => {})', "fetch: () => { const a = process.argv[4], ok = { ok: true, json: () => "
                                  "Promise.resolve(JSON.parse(fs.readFileSync(a.replace(/^late:/, ''), 'utf8'))) }; return a === 'fail' ? "
                                  "Promise.reject(new Error('offline')) : /^late:/.test(a) ? new Promise(r => { ctx.release = () => r(ok); }) : Promise.resolve(ok); }")
        harness += r"""ctx.window = ctx; vm.createContext(ctx); scripts.forEach(s => vm.runInContext(s, ctx));
const R = c => vm.runInContext(c, ctx), tick = () => new Promise(r => setImmediate(r));
const st = () => ({ lang: R('menuLang'), open: els['menu-modal'].classList.contains('open'), tab: R('menuTab'), cat: R('menuCat'),
  card: !els['mm-card'].hidden && R('cardName'), box: els['mm-card-box'].innerHTML, active: active && active.id });
(async () => {
  await tick(); await tick();
  const act = process.argv[5];
  if (act !== '-') R('(function (event) {' + act + '})({ preventDefault() {} })');
  if (ctx.release) ctx.release();
  await tick(); await tick();
  const out = st();
  out.events = R('dataLayer').map(a => [...a]).filter(a => a[0] === 'event').map(e => [e[1], (e[2] || {}).name || '']);
  out.grill = R("MENU_KITCHEN.findIndex(s => s.t === 'Блюда на гриле')");
  R('closeCard()'); out.closed = st();
  console.log(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
"""
        html = read('index.html')
        onclick = lambda rx: H.unescape(re.search(rx, html).group(1))
        tile = onclick(r'<a class="promo-card grill-promo" href="#menu-grill" onclick="([^"]+)"')
        pill = onclick(r'<a class="pill glass-dark" href="#menu-grill" onclick="([^"]+)">курица гриль</a>')
        cards = os.path.join(ROOT, 'menu', 'cards.json')
        with open(cards, encoding='utf-8') as f:
            desc = json.load(f)['Курица гриль']['d']
        runs = [('tile', '', tile, cards, 'ru'), ('pill', '', pill, cards, 'ru'), ('#menu-grill', '#menu-grill', '-', cards, 'ru'),
                ('#menu-grill-kk', '#menu-grill-kk', '-', cards, 'kk'), ('#menu-grill-en', '#menu-grill-en', '-', cards, 'en'),
                ('menu already open', '#menu', 'openGrill()', cards, 'ru'), ('no cards.json', '#menu-grill-kk', '-', 'fail', 'kk'),
                ('menu closed before the cards came', '#menu-grill', 'closeMenu()', 'late:' + cards, 'ru')]
        with tempfile.TemporaryDirectory() as d:
            h = os.path.join(d, 'g.js')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            page = pm.main_file(d)
            for name, hsh, act, src, lang in runs:
                r = subprocess.run([node, h, page, hsh, src, act], capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, '%s: %s' % (name, r.stderr[-1500:]))
                got = json.loads(r.stdout.strip().splitlines()[-1])
                if act == 'closeMenu()':
                    self.assertEqual((got['open'], got['card']), (False, False), '%s: no card over a closed page' % name)
                    continue
                self.assertGreaterEqual(got['grill'], 0)
                self.assertEqual((got['lang'], got['open'], got['tab'], got['cat']), (lang, True, 'kitchen', got['grill']),
                                 '%s: the menu at «Блюда на гриле»' % name)
                ev = [e for e, _ in got['events']]
                self.assertEqual(ev.count('menu_open'), 1, '%s: one menu_open' % name)
                self.assertEqual(ev.count('cta_grill'), 0 if act == '-' else 1, '%s: cta_grill only on a tap' % name)
                if src == 'fail':
                    self.assertFalse(got['card'], '%s: no card data — no card' % name)
                    self.assertNotIn('menu_card', ev)
                else:
                    self.assertEqual(got['card'], 'Курица гриль', '%s: the card «Курица гриль» at once' % name)
                    self.assertIn(desc[lang], got['box'], '%s: the card in the menu language' % name)
                    self.assertIn(['menu_card', 'Курица гриль'], got['events'], name)
                    self.assertEqual(got['active'], 'mm-card-box', '%s: focus in the card' % name)
                c = got['closed']
                self.assertEqual((c['open'], c['card'], c['tab'], c['cat']), (True, False, 'kitchen', got['grill']),
                                 '%s: closing the card leaves the grill section' % name)

    def test_no_247_and_numbers_in_cards_and_modal(self):
        """номера точек — только в данных и событиях (владелец 31.10); owner 16.12: app style — часы пилюлей на каждой
        карточке («24/7» или «07:00–22:00», как в одобренном макете), белые карточки без рамки на полосе surface"""
        for l, html in self.pages.items():
            loc = re.search(r'<section class="locations sec" id="locations">(.*?)</section>', html, re.S).group(1)
            self.assertNotIn('<p class="tag">', loc, '%s: без надзаголовка «алматы · 5 точек»' % l)
            cards = loc.split('<div class="loc-card">')[1:]          # карточка — до следующей (на /kk/, /en/ отступов нет, seo.light)
            self.assertEqual(len(cards), 5)
            for c in cards:
                self.assertNotRegex(re.search(r'<small>([^<]*)</small>', c).group(1), r'^\d')
            self.assertEqual(re.findall(r'<span class="lc-hrs">([^<]*)</span>', loc), ['24/7'] * 4 + ['07:00–22:00'], l)
        css = style(self.pages['ru'])
        self.assertIn('background:var(--c-surface)', re.search(r'\.locations\{([^}]*)\}', css).group(1), 'фон раздела — surface')
        card = re.search(r'\.loc-card\{([^}]*)\}', css).group(1)
        self.assertIn('background:var(--c-bg)', card)
        self.assertNotRegex(card, r'border:|box-shadow', 'белая карточка на surface — без рамки и тени')
        draw = re.search(r'function draw\(arr,showDist\)\{(.*?)\n  \}\n', self.live['ru'], re.S).group(1)
        self.assertIn("<b>${b.n.replace(/^\\d+\\s*·\\s*/,'')}</b>", draw, 'нижний лист — без номеров')
        for ev, ic in (('modal_route', 'pin'), ('modal_call', 'phone'), ('modal_wa', 'wa')):
            self.assertRegex(self.live['ru'], r'<a class="btn small[^"]*" [^>]*onclick="track\(\'%s\'[^>]*>\$\{ic\(\'%s\'\)\}' % (ev, ic))
        self.assertNotIn('br-btn', self.live['ru'], 'старых кнопок окна нет')

    def test_whatsapp_green(self):
        css = style(self.pages['ru'])
        self.assertEqual(root_vars(self.pages['ru'])['--c-whatsapp'], '#25D366', 'цвет WhatsApp — фирменный (владелец 31.10; 09.11 вернул после пробы #128C7E)')
        for l, html in self.pages.items():
            # owner 16.12: app style (redesign-polish) — WhatsApp buttons are app buttons now (.btn … wa: light on the cards,
            # accent in the sheet); the green rule .ib.wa had no element and is gone. The green tokens stay in :root
            # (--btn-wa = --c-whatsapp, tests/test_glass.py) — the owner may ask for the green button back
            self.assertNotIn('.ib.wa', style(html), l)
            self.assertEqual(root_vars(html)['--btn-wa'], 'var(--c-whatsapp)', l)
            self.assertNotRegex(html, r'class="btn[^"]*"[^>]*>WhatsApp<', '%s: текстовых кнопок WhatsApp нет' % l)

    def test_contacts_social_icons(self):
        """соцсети — круглыми значками (owner 16.12: app style — в подвале; блока «загляните на кофе» больше нет)"""
        want = [('instagram', 'Instagram', 'https://instagram.com/del.cappuccino', 'ig'),
                ('youtube', 'YouTube', 'https://www.youtube.com/@DelCappuccino', 'yt'),
                ('threads', 'Threads', 'https://www.threads.com/@del.cappuccino', 'th')]
        for l, html in self.pages.items():
            self.assertNotIn('class="contact shell"', html, l)
            sec = re.search(r'<footer\b.*?</footer>', html, re.S).group(0)
            self.assertNotRegex(sec, r'WhatsApp|cta_wa_contact', '%s: без кнопки WhatsApp' % l)
            got = re.findall(r'<a class="ib so" href="([^"]+)" target="_blank" rel="noopener" onclick="track\(\'cta_instagram\',\{net:\'(\w+)\'\}\)" '
                             r'aria-label="([^"]+)" title="([^"]+)"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-(\w+)"/></svg></a>', sec)
            self.assertEqual([(net, lab, url, ic) for url, net, lab, tit, ic in got], want, l)
            self.assertTrue(all(lab == tit for _, _, lab, tit, _ in got))
            self.assertNotIn('?hl=', sec)
            for _, _, _, ic in want:
                self.assertIn('<symbol id="i-%s"' % ic, html)
            ld = json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', html, re.S).group(1))
            org = next(n for n in ld['@graph'] if n['@type'] == 'Organization')
            self.assertEqual(org['sameAs'], [u for _, _, u, _ in want], '%s: sameAs — Instagram, YouTube, Threads' % l)
        lic = read('docs/LICENSES-media.md')
        for need in ('instagram', 'youtube', 'threads', 'CC0'):
            self.assertIn(need, lic)

    def test_feature_icons_and_large_type(self):
        """плитки «о нас» (владелец 1.11 — свой линейный значок у каждой из 6, без эмодзи; owner 16.12: app style — плитка
        surface радиус 20, значок в белом круге 40 цвета акцента, заголовок 15, текст 13; компьютер — 16 / 14, три колонки)"""
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import feature_icons as fi
        self.assertEqual(fi.FEATURE_IDS, ['f-247', 'f-breakfast', 'f-kids', 'f-vip', 'f-banquet', 'f-namaz'])
        emoji = re.compile('[\U0001F300-\U0001FAFF☀-➿]')
        for l, html in self.pages.items():
            feats = re.search(r'<div class="f-grid" id="features">(.*?)\n *</div>', html, re.S).group(1)
            arts = re.findall(r'<article>(.*?)</article>', feats, re.S)
            self.assertEqual(len(arts), 6, l)
            got = [re.match(r'<svg class="f-ic" aria-hidden="true" focusable="false"><use href="#([\w-]+)"/></svg><h3>', a) for a in arts]
            self.assertTrue(all(got), '%s: значок над заголовком в каждой карточке' % l)
            self.assertEqual([g.group(1) for g in got], fi.FEATURE_IDS, l)
            self.assertNotRegex(feats, emoji, '%s: без эмодзи' % l)
            for sid in fi.FEATURE_IDS:
                sym = re.search(r'<symbol id="%s" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" '
                                r'stroke-linecap="round" stroke-linejoin="round">(.*?)</symbol>' % sid, html)
                self.assertIsNotNone(sym, '%s: %s в спрайте' % (l, sid))
                self.assertNotRegex(sym.group(1), r'#[0-9A-Fa-f]{3,6}|<image|<text', 'только линии в currentColor')
            css = re.sub(r'/\*.*?\*/', '', style(html), flags=re.S)
            ic = re.search(r'\.f-ic\{([^}]*)\}', css).group(1)
            for need in ('width:40px;height:40px', 'border-radius:50%', 'background:var(--c-bg)', 'color:var(--c-accent)'):
                self.assertIn(need, ic, l)
            art = re.search(r'\.f-grid article\{([^}]*)\}', css).group(1)
            self.assertIn('border-radius:var(--r-md)', art, l)
            self.assertIn('background:var(--c-surface)', art, l)
            self.assertIn('font-size:15px', re.search(r'\.f-grid h3\{([^}]*)\}', css).group(1), l)
            self.assertIn('font-size:13px', re.search(r'\.f-grid p\{([^}]*)\}', css).group(1), l)
            desk = re.search(r'@media\(min-width:1024px\)\{(.*?)\}\}', css, re.S).group(1)
            self.assertIn('.f-grid{grid-template-columns:repeat(3,minmax(0,1fr))', desk, l)

    def test_fab_menu_right_corner(self):
        """плавающая «меню» на телефоне: зелёная таблетка (02.11), плоская (11.11; тон — из общего слоя кнопок, tests/test_glass.py),
        справа внизу (владелец 11.11: «повесим справа»): 16 от правого и нижнего края плюс вырез экрана (safe-area), без прежней
        центровки left:50% и сдвига; текст белый, высота 44, длиннее (≥ 160). Не перекрывает: прочее с position:fixed — окна
        и подсказка меню поверх неё (z-index выше), а подвал на телефоне снизу оставляет под ней место"""
        for l, html in self.pages.items():
            css = re.sub(r'/\*.*?\*/', '', style(html), flags=re.S)
            fab = re.search(r'(?:^|\})\.fab-menu\{([^}]*)\}', css).group(1)
            self.assertIn('height:var(--h-btn-sm)', fab, l)
            self.assertEqual(root_vars(html)['--h-btn-sm'], '44px', l)
            self.assertGreaterEqual(int(re.search(r'min-width:(\d+)px', fab).group(1)), 160)
            for need in ('position:fixed', 'right:calc(var(--s-16) + env(safe-area-inset-right))',
                         'bottom:calc(var(--s-16) + env(safe-area-inset-bottom))', 'font-weight:500', 'font-size:16px',
                         'box-shadow:var(--shadow-floating)'):     # owner 16.12: app style — button 500, floating shadow
                self.assertIn(need, fab, l)
            self.assertNotRegex(fab, r'(?:^|;)(?:left|transform|--tone-)', '%s: без центровки, сдвига и своего тона' % l)
            z = int(re.search(r'z-index:(\d+)', fab).group(1))
            # .mm-waves (fixes-1612): a layer inside the menu overlay (#menu-modal, z-index 120 > «меню»); its z-index −1 counts only
            # inside the overlay, under the sheet
            if '.mm-waves{' in css:
                self.assertRegex(html, r'<div class="menu-modal" id="menu-modal"[^>]*>\n(?: <!--[^\n]*-->\n)? <svg class="mm-waves"', l)
            others = [(sel, body) for sel, body in re.findall(r'([^{}]+)\{([^{}]*position:fixed[^{}]*)\}', css)
                      if '.fab-menu' not in sel and sel.strip() != '.mm-waves']
            self.assertTrue(others or l != 'ru', l)
            for sel, body in others:
                self.assertGreater(int(re.search(r'z-index:(\d+)', body).group(1)), z, '%s: %s — закреплено и не поверх «меню»' % (l, sel))
            # owner 16.12: app style — «меню» на телефоне и планшете (< 1024; на компьютере — кнопки в шапке)
            mob = ''.join(re.findall(r'@media\(max-width:1023px\)\{(.*?\})\}', css))
            self.assertIn('.fab-menu{display:inline-flex}', mob, l)
            # итоговый нижний отступ подвала на телефоне — по каскаду (с 16.12 контейнер .shell — внутри подвала)
            bottom = cascade(css_flat(html), 'footer', [], 375)['padding-bottom']
            room = int(re.match(r'calc\((\d+)px \+ env\(safe-area-inset-bottom\)\)$', bottom).group(1))
            self.assertGreaterEqual(room, 16 + 44 + 8, '%s: последние строки подвала — над «меню», не под ней' % l)
            shared = re.search(r'(?:^|\})\.btn,\.fab-menu\{([^}]*)\}', css).group(1)
            self.assertIn('color:var(--c-on-accent)', shared, 'текст белый')
            self.assertIn('font-family:var(--btn-font)', shared)
            self.assertNotIn('@supports', css, '%s: прежнего светлого матового стекла нет' % l)
            self.assertRegex(html, r'class="fab-menu"[^>]*onclick="track\(\'cta_menu\',\{src:\'hbar_m\'\}\)[^"]*"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-menu"/></svg>', l)
            self.assertIn('<symbol id="i-menu"', html, l)

    def test_footer_spacing_survives_shell(self):
        """подвал — <footer class="shell"> (на /ugolok и /otzyv тоже, в текстовых меню — class="wrap"): padding:0 … у .shell и .wrap
        по специфичности сильнее footer{…}, и отступы подвала пропадали — кнопка «Для жалоб и предложений» прилипала к линии
        (владелец 11.11: «чуть отсоедини от полосы»), а 88 px под «меню» на телефоне не применялись. Проверка — по итоговому
        каскаду на ширине компьютера и телефона, не по тексту правила; горизонтальные поля .shell / .wrap не тронуты"""
        want = {   # страница: (классы подвала, {ширина: ожидаемые стороны})
            # owner 16.12: app style — подвал главных — полоса surface во всю ширину, поля — у .shell внутри (<footer id="contacts">)
            'index.html': ([], {1200: {'padding-top': '40px', 'padding-bottom': '40px', 'padding-left': '0', 'padding-right': '0'},
                                # owner 17.12: footer clears the button — 120 → 176 px (a floating browser bar; TestFooterClearsFab)
                                375: {'padding-top': 'var(--s-24)', 'padding-bottom': 'calc(176px + env(safe-area-inset-bottom))',
                                      'padding-left': '0', 'padding-right': '0'}}),
            # owner 16.12: app style — /ugolok and /otzyv: a full-width surface footer, the row inside is the container (.f-row.shell)
            'ugolok/index.html': ([], {w: {'padding-top': 'var(--s-24)', 'padding-bottom': 'var(--s-32)', 'margin-top': 'var(--s-32)',
                                           'padding-left': '0', 'padding-right': '0'} for w in (1200, 375)}),
            'otzyv/index.html': ([], {w: {'padding-top': 'var(--s-8)', 'padding-bottom': 'var(--s-32)'} for w in (1200, 375)}),
            'menyu/index.html': (['wrap'], {w: {'padding-top': '16px', 'margin-top': '40px', 'margin-bottom': '28px', 'margin-left': 'auto', 'padding-left': '16px'}
                                            for w in (1200, 375)}),
            '404.html': ([], {w: {'padding-top': 'var(--s-24)', 'padding-bottom': 'var(--s-24)'} for w in (1200, 375)}),
        }
        for twin, of in (('kk/index.html', 'index.html'), ('en/index.html', 'index.html'), ('kk/menyu/index.html', 'menyu/index.html'),
                         ('en/menu/index.html', 'menyu/index.html')):
            want[twin] = want[of]
        for p, (cls, by_width) in want.items():
            html = read(p)
            self.assertIn('<footer%s>' % (' class="%s"' % ' '.join(cls) if cls else ' id="contacts"' if p in PAGES.values() else ''), html, p)
            for w, sides in by_width.items():
                got = cascade(css_flat(html), 'footer', cls, w)
                for side, val in sides.items():
                    self.assertEqual(got.get(side), val, '%s, %d px: %s подвала' % (p, w, side))

    def test_shell_side_padding_everywhere(self):
        """боковые поля контейнера — у каждого элемента с ним на всех 9 страницах: на /otzyv <header class="fb-hero shell">
        с .fb-hero{padding:32px 0 8px} после .shell{…;padding:0 24px} (та же специфичность, позже в файле) обнулял боковые 24 / 16 px,
        и «обратная связь · жалобы и предложения» прилипали к краю экрана, а карточки ниже стояли с отступом (владелец 11.11, iPhone).
        Итоговые padding-left/right и margin-left/right каждого такого элемента при 1200 и 375 px — как у самого контейнера
        (.shell, в текстовых меню — .wrap), сам контейнер — 24 / 16 px (меню — 16 px). Своим классам — только padding-top/bottom"""
        boxes = {   # страница: (класс контейнера, {ширина: боковое поле контейнера})
            'index.html': ('shell', {1200: 'var(--s-24)', 375: 'var(--s-16)'}),
            'ugolok/index.html': ('shell', {1200: '24px', 375: '16px'}),
            'otzyv/index.html': ('shell', {1200: '24px', 375: '16px'}),
            'menyu/index.html': ('wrap', {1200: '16px', 375: '16px'}),
            '404.html': (None, {}),   # контейнеров нет; появятся — впишите сюда класс и поля
        }
        for twin, of in (('kk/index.html', 'index.html'), ('en/index.html', 'index.html'), ('kk/menyu/index.html', 'menyu/index.html'),
                         ('en/menu/index.html', 'menyu/index.html')):
            boxes[twin] = boxes[of]
        self.assertEqual(len(boxes), 9)
        for p, (box, by_width) in boxes.items():
            html = read(p)
            markup = re.sub(r'<script\b.*?</script>', '', html[html.index('</style>'):], flags=re.S)
            found = set()
            for tag, attrs in re.findall(r'<([a-z][a-z0-9]*)\b([^>]*)>', markup):
                c = re.search(r'\bclass="([^"]*)"', attrs)
                cls = tuple(c.group(1).split()) if c else ()
                if {'shell', 'wrap'} & set(cls):
                    found.add((tag, cls))
            if box is None:
                self.assertEqual(found, set(), '%s: появился контейнер — впишите его поля в тест' % p)
                continue
            self.assertTrue(found, '%s: нет ни одного .%s' % (p, box))
            css = css_flat(html)
            for w, x in by_width.items():
                own = cascade(css, None, [box], w)
                self.assertEqual((own.get('padding-left'), own.get('padding-right')), (x, x), '%s, %d px: поля .%s' % (p, w, box))
                for tag, cls in sorted(found):
                    self.assertIn(box, cls, '%s: <%s class="%s"> — контейнер не того класса' % (p, tag, ' '.join(cls)))
                    got = cascade(css, tag, list(cls), w)
                    for side in ('padding-left', 'padding-right', 'margin-left', 'margin-right'):
                        self.assertEqual(got.get(side), own.get(side), '%s, %d px: %s у <%s class="%s"> не как у .%s' % (
                            p, w, side, tag, ' '.join(cls), box))

    def test_menu_overlay_in_node(self):
        """этап 2: оверлей меню на заглушке DOM — открыть, плитки с фото и строки без фото, вкладки своего вкуса, режим togo, язык kk/en,
        карточка блюда в стиле приложения (owner 16.12): фото с наклейками, чипы, объёмы, КБЖУ плитками, состав, цена и неактивный заказ;
        все карточки на трёх языках — без ошибок и без undefined/null/NaN"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        html = self.live['ru']
        cards = json.loads(read('menu/cards.json'))
        harness = r"""
const fs = require('fs'), vm = require('vm');
const { html, cards } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const els = {};
const el = id => ({ id, innerHTML: '', textContent: '', hidden: true, style: { setProperty() {}, removeProperty() {} }, dataset: {}, scrollTop: 0,
  offsetHeight: 0, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {}, removeEventListener() {},
  appendChild(x) { return x; }, insertAdjacentHTML() {}, contains() { return false; }, getAttribute() { return null; }, scrollIntoView() {},
  querySelector(sel) { return (this._q = this._q || {})[sel] || (this._q[sel] = el(sel)); }, querySelectorAll() { return []; },
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }, scrollTo() {}, setAttribute() {}, removeAttribute() {}, focus() {},
  closest() { return null; }, play() { return Promise.resolve(); }, pause() {} });
const document = { getElementById: id => els[id] || (els[id] = el(id)), querySelector: () => el('q'), querySelectorAll: () => [],
  addEventListener() {}, createElement: () => el('x'), body: el('body'), documentElement: el('html'), head: el('head'), readyState: 'loading', activeElement: null };
const log = [];
const ctx = { document, console, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: () => 0, requestIdleCallback: () => 0,
  matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), IntersectionObserver: function () { return { observe() {} }; },
  fetch: () => new Promise(() => {}), localStorage: { getItem() { return null; }, setItem() {} }, navigator: {},
  location: { hash: '', pathname: '/', search: '' }, history: { replaceState() {} }, addEventListener() {}, scrollTo() {}, Image: function () {} };
ctx.window = ctx; vm.createContext(ctx);
scripts.forEach(s => vm.runInContext(s, ctx));
ctx.__cards = cards;
const R = code => vm.runInContext(code, ctx);
const out = {};
R("openMenu()");
out.noCards = els['mm-cols'].innerHTML;
R("CARDS = __cards; renderFeed()");
out.cafe = els['mm-cols'].innerHTML;
R("switchMenuMode('togo')");
out.togo = els['mm-cols'].innerHTML;
R("switchMenuMode('cafe'); switchMenuLang('kk')");
out.kk = els['mm-cols'].innerHTML;
R("switchMenuLang('en')");
out.en = els['mm-cols'].innerHTML;
R("switchMenuLang('ru')");
out.cardOk = R("openCard('Рибай на кости', null, 'Блюда на гриле')");
out.card = els['mm-card-box'].innerHTML;
out.cardHidden = els['mm-card'].hidden;
R("closeCard()");
out.cap = R("openCard('Капучино', null, 'Классический кофе')") && els['mm-card-box'].innerHTML;
out.togoCard = R("switchMenuMode('togo'); openCard('Капучино', null, 'Классический кофе')") && els['mm-card-box'].innerHTML;
R("closeCard(); switchMenuMode('cafe')");
out.noPic = R("openCard('Декаф')") && els['mm-card-box'].innerHTML;
R("closeCard()");
R("openCard('Рибай на кости', null, 'Блюда на гриле'); switchMenuLang('kk')"); out.kkCard = els['mm-card-box'].innerHTML;
R("switchMenuLang('en')"); out.enCard = els['mm-card-box'].innerHTML;
R("switchMenuLang('ru'); closeCard()");
out.sweep = { n: 0, bad: [] };
for (const lang of ['ru', 'kk', 'en']) {
  R(`switchMenuLang('${lang}')`);
  for (const key of Object.keys(cards)) {
    const [name, sec] = key.split(' @ ');
    try {
      if (!R(`openCard(${JSON.stringify(name)}, null, ${JSON.stringify(sec || '')})`)) { out.sweep.bad.push(lang + ': не открылась ' + key); continue; }
      const h = els['mm-card-box'].innerHTML; out.sweep.n++;
      if (/undefined|null|NaN|\$\{/.test(h)) out.sweep.bad.push(lang + ': мусор в ' + key);
      if (/<details|<summary/.test(h)) out.sweep.bad.push(lang + ': сворачивается ' + key);
      R('closeCard()');
    } catch (e) { out.sweep.bad.push(lang + ': ' + key + ': ' + String(e).split('\n')[0]); }
  }
}
R("switchMenuLang('ru')");
console.log(JSON.stringify(out));
"""
        with tempfile.TemporaryDirectory() as d:
            h, data = os.path.join(d, 'm.js'), os.path.join(d, 'data.json')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            with open(data, 'w', encoding='utf-8') as f:
                json.dump({'html': html, 'cards': cards}, f)
            r = subprocess.run([node, h, data], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout)
        # owner 16.12: app style (approved draft) — items with a photo in menu/cards.json are photo tiles (the section hit —
        # a big card), items without a photo — plain rows «name … price»; before cards.json arrives — all rows, no pictures
        self.assertNotRegex(got['noCards'], r'<img|mm-grid"><div|#i-photo', 'до загрузки cards.json — только строки')
        self.assertGreater(got['noCards'].count('<div class="mm-it'), 150)
        cafe = got['cafe']
        tiles = re.findall(r'<div class="mm-(pc|hit)" data-n="([^"]+)" data-sec="[^"]*"><div class="ph"><img src="img/(?:menu|app)/[^"]+-480\.webp"', cafe)
        self.assertGreater(len(tiles), 150, 'плитки с фото')
        self.assertGreater(len([t for t in tiles if t[0] == 'hit']), 5, 'хиты разделов — большие карточки')
        self.assertTrue(all(cards.get(n, {}).get('img') or any(k.startswith(n + ' @ ') and cards[k].get('img') for k in cards) for _, n in tiles),
                        'плитка — только у позиции с фото: фото не придумываем')
        rows = re.findall(r'<div class="mm-it( has-card)?"[^>]*>(.*?)<span class="sp"></span>', cafe, re.S)
        self.assertTrue(rows, 'позиции без фото — строками')
        self.assertFalse(any('<img' in r[1] or '#i-photo' in r[1] for r in rows), 'в строках нет картинок и значка фото')
        for tab, fl in (('kitchen', 'kitchen'), ('bar', 'coffee'), ('dessert', 'dessert'), ('frozen', 'base')):
            self.assertIn('<section class="mm-part mm-fl-%s" id="mm-part-%s" data-tab="%s">' % (fl, tab, tab), cafe, tab)
        self.assertIn('<h3 class="mm-part-h">Кухня</h3>', cafe)
        nb = '\u00a0'                                                        # fmtP: toLocaleString('ru-RU') — неразрывный пробел
        self.assertIn('<span class="old">7%s200</span> <span class="sale">3%s990</span>' % (nb, nb), cafe, 'скидка — зачёркнутая старая цена')
        self.assertIn('<span class="sticker">хит</span>', cafe)
        self.assertIn('<span class="sticker">новинка</span>', cafe, 'NEW на фото — лимонной наклейкой')
        self.assertIn('class="mm-only"', cafe, '«!» с адресами остался')
        self.assertIn('<h3 class="mm-part-h">Полуфабрикаты</h3>', got['togo'])
        self.assertNotIn('<h3 class="mm-part-h">Кухня</h3>', got['togo'], 'togo — свои вкладки')
        self.assertIn('<h3 class="mm-part-h">Тағамдар</h3>', got['kk'])
        self.assertIn('<h3 class="mm-part-h">Kitchen</h3>', got['en'])
        self.assertEqual(got['sweep']['bad'], [], 'все карточки на ru/kk/en')
        self.assertEqual(got['sweep']['n'], 3 * len(cards))
        self.assertTrue(got['cardOk'])
        self.assertFalse(got['cardHidden'])
        # owner 16.12: app style (draft Dish): × in light glass over the photo, «хит» / «новинка» — stickers on the photo, title,
        # description, mark chips (legend text), size segment, KBJU tiles only from the data, composition, a bottom bar: price of
        # the chosen size and the order button — inactive until the iPhone app (owner 16.12). Nothing folds (owner 19.11)
        card = got['card']
        self.assertRegex(card, r'^<button type="button" class="mm-card-x glass" aria-label="[^"]+">×</button><div class="mm-card-sc">'
                               r'<div class="mm-card-pic"><img class="mm-card-img"')
        self.assertIn('<span class="mm-st"><span class="sticker">хит</span></span></div><div class="mm-card-info">'
                      '<h3 class="mm-card-t" id="mm-card-t">Рибай на кости</h3>', card)
        self.assertIn('<div class="mm-card-chips"><span class="mm-chip">⏱ время ожидания от 30 минут</span></div>', card,
                      'чипы: пометки меню текстом легенды; «хит» — наклейкой на фото, не чипом')
        self.assertRegex(card, r'<div id="mm-card-k"><div class="mm-card-k"><div><b>932</b><span>ккал</span></div><div><b>\d+ г</b><span>белки</span></div>'
                               r'<div><b>\d+ г</b><span>жиры</span></div><div><b>\d+ г</b><span>углеводы</span></div></div><p class="mm-card-kn">за 300 г</p></div>')
        self.assertRegex(card, r'<div class="mm-card-sec"><h4>Состав</h4><p>[^<]+</p></div></div></div>')
        self.assertTrue(card.endswith('<div class="mm-card-bar"><span class="mm-card-p" id="mm-card-pr"><s>7%s200</s> <b>3%s990&nbsp;₸</b></span>'
                                      '<button type="button" class="btn secondary mm-buy" disabled>Заказать в приложении <small>скоро</small></button></div>' % (nb, nb)), card[-400:])
        for c_ in (card, got['cap'], got['kkCard'], got['enCard'], got['noPic']):
            self.assertNotRegex(c_, r'<details|<summary|mm-card-more', 'ничего не сворачивается')
            self.assertNotRegex(c_, r'<a [^>]*mm-buy|cta_order|href=', 'заказ в приложении неактивен (owner 16.12): не ссылка, без цели')
        # фото: 480 и полное с настоящей шириной; на компьютере показ до 640 px — берётся полное, а не 480 (было «440px» — пиксели)
        self.assertRegex(card, r'srcset="img/(?:menu|app)/[^" ]+-480\.webp 480w, img/(?:menu|app)/[^" ]+\.webp (\d+)w" sizes="\(max-width:680px\) 100vw, 640px"')
        from test_perf import pick_candidate
        img = dict(re.findall(r'(srcset|sizes)="([^"]+)"', card))
        full = re.search(r' src="([^"]+)"', card).group(1)
        self.assertEqual(int(re.search(r'(\d+)w$', img['srcset']).group(1)), cards['Рибай на кости']['ar'][0], 'w — настоящая ширина файла')
        self.assertEqual(pick_candidate(img, 1280, 1), full, 'компьютер 1280: полное фото, не 480')
        self.assertEqual(pick_candidate(img, 1920, 1), full)
        self.assertEqual(pick_candidate(img, 390, 3), full, 'телефон 390@3x: полное')
        self.assertTrue(pick_candidate(img, 360, 1).endswith('-480.webp'), 'телефон 1x: 480 хватает')
        self.assertNotRegex(card, r'корзин|В корзину|★', 'корзины и избранного у нас нет')
        cap = got['cap']
        self.assertIn('<div class="seg mm-sizes" role="group" aria-label="Объём"><button type="button" class="seg-btn on" aria-pressed="true" data-size="0">200 мл</button>'
                      '<button type="button" class="seg-btn" aria-pressed="false" data-size="1">300 мл</button>'
                      '<button type="button" class="seg-btn" aria-pressed="false" data-size="2">400 мл</button></div>', cap, 'объёмы — сегментом из ярусов цены')
        self.assertIn('<p class="mm-card-kn">за 200 мл · по оценке</p>', cap, 'КБЖУ — для своего объёма; оценка — подписью')
        self.assertIn('<span class="mm-card-p" id="mm-card-pr"><b>1%s400&nbsp;₸</b></span>' % nb, cap, 'цена выбранного объёма')
        self.assertIn('<span class="mm-card-p" id="mm-card-pr">', got['togoCard'], 'карточка в режиме togo — цена из меню bakery')
        no_pic = got['noPic']
        self.assertNotIn('mm-card-pic', no_pic, 'без фото — без колонки фото и наклеек')
        self.assertTrue(no_pic.startswith('<button type="button" class="mm-card-x" aria-label='), 'без фото — крестик без стекла')
        self.assertIn('<div class="mm-card-info"><h3 class="mm-card-t" id="mm-card-t">Декаф</h3>', no_pic)
        self.assertIn('<h4>Құрамы</h4>', got['kkCard'])
        self.assertIn('<div><b>932</b><span>ккал</span></div><div><b>48%sг</b><span>ақуыз</span></div>' % nb, got['kkCard'], 'граммы — с неразрывным пробелом')
        self.assertIn('<span class="mm-chip">⏱ дайындалу уақыты 30 минуттан бастап</span>', got['kkCard'], 'чипы пометок — переводом легенды')
        self.assertIn('<p class="mm-card-kn">300 г үшін</p>', got['kkCard'])
        self.assertIn('disabled>Қосымшада тапсырыс беру <small>жақында</small></button>', got['kkCard'])
        self.assertIn('<h4>Ingredients</h4>', got['enCard'])
        self.assertRegex(got['enCard'], r'<div><b>932</b><span>kcal</span></div><div><b>\d+ g</b><span>protein</span></div>')
        self.assertIn('<span class="mm-chip">⏱ cooking time from 30 min</span>', got['enCard'])
        self.assertIn('<p class="mm-card-kn">per 300 g</p>', got['enCard'])
        self.assertIn('disabled>Order in the app <small>soon</small></button>', got['enCard'])

    def test_menu_search_in_node(self):
        """поиск по меню (владелец 1.11; owner 16.12: app style — лупа кружком в шапке меню, не в ряду вкладок): поле вместо вкладок; по всем вкладкам текущего режима, по
        названию на текущем языке и по-русски, без учёта регистра и ё/е; результаты — те же строки с подписью раздела;
        пусто — «ничего не нашлось»; Esc/крестик — назад к вкладкам; в аналитику — длина запроса, без текста"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        html = self.live['ru']
        harness = r"""
const fs = require('fs'), vm = require('vm');
const { html, cards } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const els = {};
const el = id => ({ id, innerHTML: '', textContent: '', hidden: false, style: { setProperty() {}, removeProperty() {} }, dataset: {}, scrollTop: 0,
  offsetHeight: 0, classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {}, removeEventListener() {},
  appendChild(x) { return x; }, insertAdjacentHTML() {}, contains() { return false; }, getAttribute() { return null; }, scrollIntoView() {},
  querySelector(sel) { return (this._q = this._q || {})[sel] || (this._q[sel] = el(sel)); }, querySelectorAll() { return []; },
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }, scrollTo() {}, setAttribute() {}, removeAttribute() {},
  focus() { log.push(['focus', id]); }, closest() { return null; } });
const log = [], keyL = [];
const document = { getElementById: id => els[id] || (els[id] = el(id)), querySelector: () => el('q'), querySelectorAll: () => [],
  addEventListener() {}, createElement: () => el('x'), body: el('body'), documentElement: el('html'), head: el('head'), readyState: 'loading' };
const timers = [];
const ctx = { document, console, setTimeout: f => { timers.push(f); return timers.length; }, clearTimeout() {}, requestAnimationFrame: () => 0,
  requestIdleCallback: () => 0, matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
  IntersectionObserver: function () { return { observe() {} }; }, fetch: () => new Promise(() => {}), localStorage: { getItem() { return null; }, setItem() {} },
  navigator: {}, location: { hash: '', pathname: '/', search: '' }, history: { replaceState() {} }, scrollTo() {},
  addEventListener: (t, f, c) => { if (t === 'keydown') keyL.push(f); }, removeEventListener() {} };
ctx.window = ctx; vm.createContext(ctx);
scripts.forEach(s => vm.runInContext(s, ctx));
ctx.__cards = cards;
const R = code => vm.runInContext(code, ctx);
R("gtag=function(){__ga.push(Array.from(arguments))}"); ctx.__ga = [];
const out = {};
R("openMenu(); CARDS = __cards; renderFeed()");
out.tabs = els['mm-tabs'].innerHTML;
R("openSearch()");
out.bar = els['mm-tabs'].innerHTML; out.catsHidden = els['mm-cats'].hidden; out.focus = log.filter(x => x[0] === 'focus').map(x => x[1]);
out.empty = els['mm-cols'].innerHTML;
for (const q of ['капу', 'КАПУ', 'капучино', 'ёжик-нет', 'ЧЁРН', 'семгой', 'Тепл']) { R("menuSearch(" + JSON.stringify(q) + ")"); out['q_' + q] = els['mm-cols'].innerHTML; }
timers.splice(0).forEach(f => f());
out.ga = ctx.__ga.filter(a => a[1] === 'menu_search');
R("menuSearch('десерт')"); out.cafeDessert = els['mm-cols'].innerHTML;
R("switchMenuMode('togo'); menuSearch('капучино')"); out.togoMeat = els['mm-cols'].innerHTML;
R("menuSearch('рибай на кости')"); out.togoRibeye = els['mm-cols'].innerHTML;
R("switchMenuMode('cafe'); switchMenuLang('en'); menuSearch('cappuccino')"); out.en = els['mm-cols'].innerHTML;
R("menuSearch('капучино')"); out.enRu = els['mm-cols'].innerHTML;
R("switchMenuLang('kk'); menuSearch('нон')"); out.kkNone = els['mm-cols'].innerHTML;
R("switchMenuLang('ru')");
out.closed = R("closeSearch()"); timers.splice(0).forEach(f => f());   // 11.11: вкладки возвращаются, когда поле ушло (таймер)
out.tabsBack = els['mm-tabs'].innerHTML; out.catsBack = els['mm-cats'].hidden; out.feedBack = els['mm-cols'].innerHTML;
R("openSearch(); menuSearch('капу')");
els['menu-modal'].classList.contains = c => c === 'open';               // меню открыто — Esc сначала закрывает поиск
els['mm-card'].hidden = true; els['mm-pop'].hidden = true;             // карточки и попапа «!» нет
keyL.forEach(f => f({ key: 'Escape', stopPropagation() {} })); timers.splice(0).forEach(f => f());
out.escTabs = els['mm-tabs'].innerHTML; out.escQ = R("menuQ");
console.log(JSON.stringify(out));
"""
        with tempfile.TemporaryDirectory() as d:
            h, data = os.path.join(d, 's.js'), os.path.join(d, 'data.json')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            with open(data, 'w', encoding='utf-8') as f:
                json.dump({'html': html, 'cards': json.loads(read('menu/cards.json'))}, f)
            r = subprocess.run([node, h, data], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout)
        tabs = re.findall(r'<button class="mm-tab[^"]*"[^>]*>([^<]+)</button>', got['tabs'])
        self.assertEqual(tabs, ['Кухня', 'Бар', 'Десерты', 'Полуфабрикаты'])
        # owner 16.12: app style — tabs in their flavour; the lens is a static circle in the head (#mm-sbtn), not in the tab row
        self.assertEqual(re.findall(r'<button class="mm-tab (mm-fl-\w+)', got['tabs']), ['mm-fl-kitchen', 'mm-fl-coffee', 'mm-fl-dessert', 'mm-fl-base'])
        self.assertTrue(got['tabs'].endswith('Полуфабрикаты</button>'), 'в ряду вкладок лупы нет')
        self.assertIn('<button class="mm-search-btn" type="button" id="mm-sbtn" onclick="openSearch()" aria-label="Поиск по меню">'
                      '<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-search"/></svg></button>', html, 'лупа — в шапке меню')
        self.assertIn('<input id="mm-q" type="search"', got['bar'])
        self.assertIn('placeholder="Поиск по меню"', got['bar'])
        self.assertIn('class="mm-search-x"', got['bar'])
        self.assertNotIn('mm-tab', got['bar'], 'вкладки заменены полем')
        self.assertTrue(got['catsHidden'])
        self.assertIn('mm-q', got['focus'], 'фокус в поле')
        self.assertEqual(got['empty'], '', 'пустой запрос — пусто')
        names = lambda h: re.findall(r'class="nm-t[^"]*"[^>]*>([^<]+)</span>', h)
        for q in ('капу', 'КАПУ', 'капучино'):
            self.assertIn('Капучино', names(got['q_' + q]), q)
        self.assertIn('<span class="mm-it-sec">Классический кофе</span>', got['q_капу'], 'подпись раздела')
        self.assertIn('<p class="mm-search-none">Ничего не нашлось</p>', got['q_ёжик-нет'])
        self.assertIn('Черника-банан', names(got['q_ЧЁРН']), 'ё = е, регистр не важен')
        self.assertIn('Салат с запечённой сёмгой в соусе терияки', names(got['q_семгой']), 'е в запросе находит ё в названии')
        self.assertIn('Тёплый салат из баклажана с соусом Ассай', names(got['q_Тепл']))
        self.assertTrue(got['ga'], 'событие menu_search')
        for a in got['ga']:
            self.assertEqual(sorted(a[2]), ['found', 'len'], 'только длина и число найденного')
            self.assertNotRegex(json.dumps(a, ensure_ascii=False), r'(?i)капу|ёжик|черн|чёрн|семг|тепл', 'текст запроса не уходит в аналитику')
        self.assertIn('Капучино', names(got['togoMeat']), 'в togo ищет по меню bakery')
        self.assertIn('<p class="mm-search-none">Ничего не нашлось</p>', got['togoRibeye'], 'в togo — только меню bakery (рибай на кости — в кофейнях)')
        self.assertIn('Cappuccino', names(got['en']), 'на en — по переводу')
        self.assertIn('Cappuccino', names(got['enRu']), 'и по-русски')
        self.assertIn('<p class="mm-search-none">Ештеңе табылмады</p>', got['kkNone'])
        self.assertTrue(got['closed'])
        self.assertIn('<button class="mm-tab mm-fl-kitchen on"', got['tabsBack'], 'вкладки вернулись')
        self.assertFalse(got['catsBack'])
        self.assertIn('<h3 class="mm-part-h">Кухня</h3>', got['feedBack'])
        self.assertIn('<button class="mm-tab mm-fl-kitchen on"', got['escTabs'], 'Esc закрывает поиск')
        self.assertIsNone(got['escQ'])
        ui = {l: re.search(r"  %s:\{to_togo.*?search:'([^']+)', search_none:'([^']+)'" % l, html, re.S).groups() for l in ('ru', 'kk', 'en')}
        self.assertEqual(ui, {'ru': ('Поиск по меню', 'Ничего не нашлось'), 'kk': ('Мәзірден іздеу', 'Ештеңе табылмады'),
                              'en': ('Search the menu', 'Nothing found')})

    def test_search_button_visible_on_phone(self):
        """лупа видна всегда: на 360–390 px ряд вкладок шире экрана (расчёт: Onest 600 15 px ≈ 0,62 em на букву, поля 18+18,
        зазор 8) — с 16.12 (owner: app style, approved draft) лупа не в этом ряду, а кружком 44 в шапке меню («× · меню · лупа»),
        шапка липкая; до 16.12 лупа прилипала к правому краю ряда (sticky right:0)"""
        html = self.pages['ru']
        css = re.sub(r'/\*.*?\*/', '', style(html), flags=re.S)
        top = re.search(r'(?:^|\})\.mm-top\{([^}]*)\}', css).group(1)
        self.assertIn('grid-template-areas:"x t t s" "m m l l"', top, 'телефон: «× · меню · лупа», ниже режим и язык')
        lens = ';'.join(re.findall(r'(?:^|\})\.mm-search-btn\{([^}]*)\}', css))
        self.assertIn('grid-area:s', lens)
        self.assertIn('width:44px;height:44px', lens)
        self.assertNotRegex(css, r'\.mm-search-btn\{[^}]*sticky', 'липкая лупа в ряду вкладок больше не нужна')
        ui = {l: re.search(r"  %s:\{to_togo.*?tab_frozen:'([^']+)'.*?tab_kitchen:'([^']+)', tab_bar:'([^']+)', tab_dessert:'([^']+)'" % l, html, re.S).groups()
              for l in ('ru', 'kk', 'en')}
        for l, (frozen, kitchen, bar, dessert) in ui.items():
            tabs = [kitchen, bar, dessert, frozen]
            row = sum(len(x) * 15 * .62 + 36 for x in tabs) + 8 * len(tabs) + 2 * 16
            if l in ('ru', 'kk'):
                for vw in (360, 390):
                    self.assertGreater(row, vw, '%s: на %d px ряд шире экрана — лупа в ряду уехала бы за край' % (l, vw))
        head = re.search(r'<div class="mm-top">(.*?)</div>', html, re.S).group(1)
        self.assertIn('id="mm-sbtn" onclick="openSearch()"', head, 'лупа — в шапке меню, не в коде ряда вкладок')
        self.assertNotIn('class="mm-search-btn"', re.search(r'function renderTabs\(\)\{.*?\n\}', self.live['ru'], re.S).group(0))

    def test_kk_review_has_search_strings(self):
        review = read('menu/kk_review.md')
        for k, v in (('search', 'Мәзірден іздеу'), ('search_none', 'Ештеңе табылмады')):
            self.assertIn('| `MENU_UI.kk.%s` | поиск в меню главной (ҚАЗ) | %s |' % (k, v), review)

    def test_section_plates(self):
        """владелец 1.11: каждый раздел меню был на мягкой подложке; owner 16.12: app style (approved draft) — подложек нет:
        раздел — строчный заголовок 22/28, серая строка-примечание, значки — мягкими пилюлями вкуса; позиции без фото — строки
        с тонкой линией; заголовок части — цветом вкуса; результаты поиска — одна колонка строк; текстовые меню — так же"""
        css = re.sub(r'/\*.*?\*/', '', style(self.pages['ru']), flags=re.S)
        rule = lambda sel: re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
        sec = rule('.mm-sec')
        self.assertNotRegex(sec, r'background|border-radius|box-shadow', 'без подложки')
        h4 = rule('.mm-sec h4')
        for need in ('font-size:var(--fs-title)', 'line-height:var(--lh-title)', 'text-transform:lowercase'):
            self.assertIn(need, h4)
        self.assertIn('color:var(--c-muted)', rule('.mm-note'))
        self.assertIn('background:var(--mf-s);color:var(--mf-i)', rule('.mm-badge'))
        self.assertIn('border-bottom:1px solid var(--c-border)', rule('.mm-it'))
        self.assertIn('color:var(--mf-i)', rule('.mm-part-h'), 'заголовок части — цветом вкуса')
        self.assertNotIn('background', rule('.mm-part-h'))
        html = self.live['ru']
        self.assertIn('<section class="mm-sec${dupT?', html, 'каждый раздел — секция')
        self.assertIn('<section class="mm-sec mm-results">', html, 'результаты поиска — одна секция')
        self.assertIn('max-width:640px', rule('.mm-results'))
        for path in ('menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html'):
            page = read(path)
            secs = re.findall(r'<section class="sec">\n(.*?)\n</section>', page, re.S)
            self.assertGreater(len(secs), 40, path)
            self.assertTrue(all('<ul>' in s_ for s_ in secs), path)
            self.assertEqual(sum(s_.count('<li>') for s_ in secs), page.count('<li>'), '%s: все строки — внутри разделов' % path)
            mcss = style(page)
            self.assertIn('.sec{margin:24px 0 0}', mcss, '%s: без подложки' % path)
            self.assertIn('border-bottom:1px solid var(--c-border)', re.search(r'(?:^|\})li\{([^}]*)\}', mcss).group(1))
            for fl in ('kitchen', 'coffee', 'dessert', 'base'):
                self.assertIn('<div class="fl-%s">' % fl, page, '%s: вкладка %s — своим вкусом' % (path, fl))

    def test_motion_in_node(self):
        """движение (владелец 1.11): карточки ниже экрана получают rv и лесенку --rv-d, при входе в экран — rv-in, потом
        классы снимаются; видимые при загрузке не прячутся; reduced-motion и без IntersectionObserver — ничего; параллакс
        только > 900 px, scroll passive, translate через --py; подложки меню — rv-fast, лесенка ≤ 3"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        js = re.search(r'<script>(.*)</script>', seo.MOTION_JS, re.S).group(1)
        harness = r"""
const vm = require('vm'); const js = %s; const SEL = %s; const out = {};
// как в браузере: пустое имя класса — DOMException (SyntaxError), ничего не меняется (11.11: rv / rv-in оставались на карточках)
function tok(c) { if (c.some(x => x === '' || /\s/.test(x))) throw new Error("SyntaxError: Failed to execute on 'DOMTokenList': The token provided must not be empty."); return c; }
function mk(name, top, parent, ref) {
  const cls = new Set(), props = {};
  const el = { name, parentNode: parent, previousElementSibling: ref || null, clientHeight: 800,
    classList: { add: (...c) => tok(c).forEach(x => cls.add(x)), remove: (...c) => tok(c).forEach(x => cls.delete(x)), contains: c => cls.has(c) },
    style: { setProperty: (k, v) => { props[k] = v; }, removeProperty: k => { delete props[k]; } },
    getBoundingClientRect: () => ({ top, height: 300 }), matches: s => s.split(',').some(x => x.trim() === name || x.trim().endsWith(' ' + name)),
    _cls: cls, _props: props };
  return el;
}
function run(opts) {
  const grid = mk('.f-grid', 0, null); grid.matches = s => s === '.f-grid';
  const a = mk('article', 2000, grid), b = mk('article', 2000, grid, a), c = mk('article', 2000, grid, b);
  const seen = mk('.loc-card', 100, grid);             // уже в экране при загрузке
  // owner 16.12: app style — параллакс у видео hero; 17.12 (hero-carousel-1712): у коробки всех слайдов .hero-media
  const photo = mk('.hero-media', 1500, mk('.hero-zone', 1500, null));
  const menu = mk('#menu-modal', 0, null), feed = mk('.mm-feed', 0, menu);       // меню-оверлей: подложки разделов
  const s1 = mk('.mm-sec', 2000, feed), s2 = mk('.mm-sec', 2000, feed, s1);
  menu.querySelectorAll = s => s === '.mm-sec' ? [s1, s2] : [];
  const timers = [], ios = [], scroll = [], errs = [];
  const tick = () => timers.splice(0).forEach(f => { try { f(); } catch (e) { errs.push(String(e)); } });
  const ctx = { document: { querySelectorAll: s => s === SEL ? [a, b, c, seen] : (s === '.hero-media' ? [photo] : []),
      getElementById: id => id === 'menu-modal' ? menu : null, documentElement: mk('html', 0, null) },
    innerHeight: 800, matchMedia: q => ({ matches: q.indexOf('reduce') >= 0 ? !!opts.reduce : (q.indexOf('901') >= 0 ? !!opts.desk : false) }),
    setTimeout: f => timers.push(f), requestAnimationFrame: f => f(),
    addEventListener: (t, f, o) => scroll.push([t, o, f]) };
  if (!opts.noIO) ctx.IntersectionObserver = function (cb, o) { this.o = o; this.cb = cb; this.list = []; this.observe = el => this.list.push(el); this.unobserve = () => {}; ios.push(this); };
  ctx.window = ctx; vm.createContext(ctx); vm.runInContext(js, ctx);
  const st = () => [a, b, c, seen].map(e => [...e._cls].sort().join(' ') + '|' + (e._props['--rv-d'] || ''));
  const r = { before: st(), ios: ios.map(i => [(i.o || {}).threshold, (i.o || {}).rootMargin, i.list.length]), menu: typeof ctx.revealMenu };
  if (ios[0]) { ios[0].cb([{ isIntersecting: true, target: a }]); r.inView = st(); tick(); r.after = st(); }
  r.px = ctx.document.documentElement._cls.has('px-on'); r.scroll = scroll.filter(x => x[0] === 'scroll').map(x => x[1]);
  if (opts.desk && ios[1]) { ios[1].cb([{ isIntersecting: true, target: photo }]); scroll.filter(x => x[0] === 'scroll').forEach(x => x[2]()); r.py = photo._props['--py']; }
  const ms = () => [s1, s2].map(e => [...e._cls].sort().join(' ') + '|' + (e._props['--rv-d'] || ''));
  if (typeof ctx.revealMenu === 'function') {
    const n = ios.length; ctx.revealMenu(); r.mBefore = ms();
    if (ios[n]) { ios[n].cb([{ isIntersecting: true, target: s1 }]); r.mIn = ms(); tick(); r.mAfter = ms(); }
  }
  r.errs = errs;
  return r;
}
out.mobile = run({}); out.desk = run({ desk: true }); out.reduce = run({ reduce: true }); out.noIO = run({ noIO: true });
console.log(JSON.stringify(out));
""" % (json.dumps(js), json.dumps(seo.MOTION_SEL))
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'mo.js')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(harness)
            r = subprocess.run([node, f], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout)
        m = got['mobile']
        self.assertEqual(m['before'], ['rv|0ms', 'rv|75ms', 'rv|150ms', '|'], 'ниже экрана — rv лесенкой по 75 мс; видимая при загрузке не прячется')
        self.assertEqual(m['ios'][0], [0.15, '0px 0px -10% 0px', 3])
        self.assertEqual(m['inView'][0], 'rv rv-in|0ms')
        self.assertEqual(m['after'][0], '|', 'после появления классы сняты')
        # 11.11: classList.remove('rv','rv-in','') бросал DOMException (как в браузере) — классы оставались; теперь без пустого имени
        for k in ('mobile', 'desk', 'reduce', 'noIO'):
            self.assertEqual(got[k]['errs'], [], '%s: снятие классов без исключений' % k)
        self.assertEqual(m['mBefore'], ['rv rv-fast|0ms', 'rv rv-fast|0ms'], 'подложки меню — rv и rv-fast')
        self.assertEqual(m['mIn'][0], 'rv rv-fast rv-in|0ms')
        self.assertEqual(m['mAfter'], ['|', 'rv rv-fast|0ms'], 'после появления подложки — без rv, rv-in, rv-fast и --rv-d')
        self.assertEqual(m['menu'], 'function')
        self.assertFalse(m['px'], 'на телефоне параллакса нет')
        self.assertTrue(got['desk']['px'])
        self.assertEqual(got['desk']['scroll'], [{'passive': True}])
        self.assertRegex(got['desk']['py'] or '', r'^-?\d+(\.\d)?px$', 'параллакс — сдвиг в px через --py')
        for k in ('reduce', 'noIO'):
            self.assertEqual(got[k]['before'], ['|', '|', '|', '|'], '%s: всё видно сразу' % k)
            self.assertEqual(got[k]['ios'], [])
            self.assertFalse(got[k]['px'])
        css = re.sub(r'/\*.*?\*/', '', style(self.pages['ru']), flags=re.S)
        self.assertIn('.rv{opacity:0;transform:translate3d(0,20px,0)}', css)
        self.assertIn('transition:opacity .6s cubic-bezier(.2,.7,.2,1) var(--rv-d,0ms),transform .6s cubic-bezier(.2,.7,.2,1) var(--rv-d,0ms)', css)
        self.assertIn('.rv-fast.rv-in{transition-duration:.35s}', css)
        self.assertIn('@media(prefers-reduced-motion:reduce){.rv{opacity:1!important;transform:none!important}', css)
        hov = re.search(r'@media\(hover:hover\)\{(.*?)\}\}', css, re.S).group(1)
        # 11.11 (владелец: «все плоским»): при наведении ни подъёма, ни тени, ни увеличения — только цвет кнопок
        self.assertNotRegex(hov, r'transform|translate|scale|shadow')
        self.assertNotRegex(re.search(r'\.rv\.rv-in\{([^}]*)\}', css).group(1), r'(?:^|;)(?:top|margin|height|width):', 'только transform и opacity')
        site = seo.site_js()[1]
        self.assertEqual(site.count(seo.script_body(seo.MOTION_JS)), 1, 'движение — в общем файле assets/site.<хэш>.js')
        for l, html in self.pages.items():
            self.assertNotIn(seo.MOTION_JS, html, '%s: встроенного скрипта движения нет' % l)
            self.assertEqual(html.count(seo.site_tag()), 1, l)
            self.assertTrue(html.rstrip().endswith(seo.site_tag() + '\n</body>\n</html>'), '%s: общий файл — в конце <body>' % l)
        self.assertIn('if(window.revealMenu) revealMenu();', self.live['ru'], 'подложки меню появляются при прокрутке')

    def test_menu_overlay_css(self):
        """owner 16.12: app style (approved draft Menu, MenuDesktop, Dish): строчные заголовки шрифтом заголовков, ничего капсом,
        названия без подчёркиваний, NEW лимонный, легенда одной строкой; плитки с фото на surface (4:5, 24), хит раздела —
        большая карточка 28 с тенью снизу; строки без фото на тонкой линии; карточка блюда: телефон — шторка 40 с ручкой, фото 28
        на surface (крема нет), КБЖУ плитками, внизу цена и кнопка; компьютер — окно постоянной высоты (owner 19.11: фото не
        меняется с длиной текста), фото слева 46 %, правая колонка листается сама"""
        css = re.sub(r'/\*.*?\*/', '', style(self.pages['ru']), flags=re.S)
        rule = lambda sel: re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
        media = lambda q, first: re.search(r'@media\(%s\)\{%s\{.*?\}\s*\}' % (re.escape(q), re.escape(first)), css, re.S).group(0)
        for need in ('font-family:var(--font-display)', 'text-transform:lowercase'):     # .mm-part-h, .mm-card-t, .mm-title — h2/h3
            self.assertIn(need, rule('h1,h2,h3'))
            self.assertIn(need, rule('.mm-sec h4'))
        self.assertNotRegex(css, r'\.mm-[\w-]+[^{}]*\{[^}]*text-transform:uppercase', 'в меню ничего капсом')
        self.assertNotRegex(rule('.nm-t.has-card'), r'underline', 'без подчёркиваний')
        self.assertIn('text-transform:lowercase', rule('.nm-t'), 'названия строчными, как в приложении')
        self.assertIn('border-radius:var(--r-pill);background:var(--c-highlight);color:var(--c-on-highlight)', rule('.mk-new'))
        legend = rule('.mm-legend-row')
        self.assertIn('flex-wrap:nowrap', legend, 'легенда — одной строкой')
        self.assertIn('font-size:var(--fs-caption)', legend)
        self.assertNotIn('background', rule('.mm-notice'), 'аллергия и сбор — тонкой строкой без плашки')
        self.assertIn('font-size:13px', rule('.mm-notice'))
        it = rule('.mm-it')
        for need in ('min-height:52px', 'font-size:15px', 'border-bottom:1px solid var(--c-border)'):
            self.assertIn(need, it)
        self.assertNotIn('background', it, 'без плиток')
        self.assertIn('font-weight:500', rule('.mm-it .nm'))
        pr = rule('.mm-it .pr')
        for need in ('font-weight:600', 'font-variant-numeric:tabular-nums'):
            self.assertIn(need, pr)
        self.assertIn('font-size:13px', rule('.mm-it .vol,.mm-it .itnote'))
        self.assertNotRegex(css, r'\.mm-(?:th|ph)\b', 'превью-картинок и значка фото в строках нет')
        # плитки: 2 колонки на телефоне, 4 на компьютере; фото 4:5 на surface; хит — на всю ширину, на компьютере 2 × 2
        self.assertIn('grid-template-columns:repeat(2,minmax(0,1fr))', rule('.mm-grid'))
        self.assertIn('aspect-ratio:4/5', rule('.mm-pc .ph'))
        self.assertIn('background:var(--c-surface)', rule('.mm-grid .ph'))
        self.assertIn('border-radius:var(--r-card)', rule('.ph'), 'фото плитки — 24 (база .ph)')
        hit = rule('.mm-hit')
        for need in ('grid-column:1/-1', 'border-radius:var(--r-lg)', 'overflow:hidden'):
            self.assertIn(need, hit)
        self.assertIn('background:var(--shade-bottom)', rule('.mm-hit .ph::after'))
        self.assertIn('border-radius:var(--r-pill);background:var(--c-bg)', rule('.mm-hit .pr'), 'белая пилюля цены')
        wide = media('min-width:681px', '.menu-modal')
        for need in ('.menu-modal{background:var(--c-scrim)}', '.mm-sheet{max-width:1120px;', 'grid-template-columns:repeat(4,minmax(0,1fr))',
                     '.mm-hit{grid-column:span 2;grid-row:span 2;'):
            self.assertIn(need, wide)
        # карточка блюда
        box = rule('.mm-card-box')
        for need in ('background:var(--c-bg)', 'border-radius:var(--r-sheet) var(--r-sheet) 0 0', 'max-height:calc(100dvh - 44px)', 'overflow:hidden'):
            self.assertIn(need, box, 'телефон: шторка снизу')
        self.assertIn('width:36px;height:5px', rule('.mm-card-box::before'), 'ручка шторки')
        self.assertIn('overflow-y:auto', rule('.mm-card-sc'))
        self.assertIn('border-radius:50%', rule('.mm-card-x'))
        pic = rule('.mm-card-pic')
        # owner 17.12: full width, a fixed height instead of aspect-ratio:1 + max-height (test_redesign_menu.TestCardFixes1712)
        for need in ('border-radius:var(--r-lg)', 'background:var(--c-surface)', 'height:min(calc(100vw - 32px),528px,48dvh)'):
            self.assertIn(need, pic)
        self.assertIn('object-fit:cover', rule('.mm-card-img'))
        self.assertIn('grid-template-columns:repeat(4,minmax(0,1fr))', rule('.mm-card-k'), 'КБЖУ — 4 плитки')
        self.assertIn('background:var(--c-surface)', rule('.mm-card-k div'))
        self.assertIn('border-top:1px solid var(--c-border)', rule('.mm-card-bar'))
        self.assertIn('scrollbar-width:none', rule('*'), 'полос прокрутки нет (колонка листается без полосы)')
        self.assertIn('.mm-card-box.pic{display:grid;grid-template-columns:46% minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;'
                      'max-width:1040px;height:min(88vh,640px)}', wide, 'компьютер: окно постоянной высоты — длина текста фото не меняет')
        self.assertNotRegex(wide, r'\.mm-card-box\.pic\{[^}]*max-height', 'не max-height: с ним окно растёт вместе с текстом')
        self.assertIn('.mm-card-box.pic .mm-card-pic{grid-row:1/3;', wide, 'фото слева во всю высоту окна')
        self.assertIn('.mm-card-box.pic .mm-card-info{min-height:0;overflow-y:auto;', wide, 'правая колонка листается сама')
        self.assertNotRegex(css.replace('--c-brand-cream:#FEF1E7', ''), r'(?i)#FEF1E7|#F7E7D8|#F7EFE2|#EDE4D4|254,\s*241,\s*231', 'крема в меню нет (кроме токена бренда)')
        self.assertNotRegex(self.live['ru'], OLD_FONTS)
        self.assertIn('<span class="old">${fmtP(it.old)}</span> <span class="sale">${fmtP(it.p)}</span>', self.live['ru'])
        for sig in ('function openMenu(mode){', 'function openCard(name, opener, sec){'):
            self.assertIn(sig, self.live['ru'], 'сигнатура прежняя')

    def test_text_menus_on_tokens(self):
        """этап 2: /menyu, /kk/menyu, /en/menu — токены главной, Onest (owner 16.12: app style), фон белый, без крема; шапка —
        логотип, «← на главную» пилюлей, язык; соцсети значками внизу; SEO на месте; без JS, кроме аналитики"""
        main_root = root_vars(self.pages['ru'])
        back = {'ru': '← на главную', 'kk': '← басты бет', 'en': '← home'}
        for l, path in (('ru', 'menyu/index.html'), ('kk', 'kk/menyu/index.html'), ('en', 'en/menu/index.html')):
            page = read(path)
            css = style(page)
            v = root_vars(page)
            for k in ('--c-bg', '--c-surface', '--c-text', '--c-accent', '--font-display', '--font-body', '--r-pill'):
                self.assertEqual(v.get(k), main_root[k], '%s: %s' % (l, k))
            self.assertIn('body{background:var(--c-bg);color:var(--c-text);font:15px/1.5 var(--font-body)', css)
            self.assertIn('h1,h2,h3,h4{font-family:var(--font-display);font-weight:600;text-transform:lowercase', css)   # owner 16.12: app style
            self.assertNotRegex(page.replace('--c-brand-cream:#FEF1E7', ''), r'(?i)#FEF1E7|#F7E7D8|' + OLD_FONTS, '%s: без крема и старых шрифтов' % l)
            self.assertNotIn('var(--c-brand-cream)', css, '%s: крем бренда в текстовом меню не используется' % l)
            self.assertEqual(sorted(set(re.findall(r"@font-face\{font-family:'([^']+)'", page))), ['Onest'], l)
            head = re.search(r'<header class="wrap">(.*?)</header>', page).group(1)
            self.assertIn('<img src="/assets/logo-lockup-128.webp"', head)
            self.assertIn('<a class="pill" href="%s">%s</a>' % ('/' if l == 'ru' else '/%s/' % l, back[l]), head)
            self.assertIn('<nav class="lang"', head)
            self.assertEqual(re.findall(r'<a href="([^"]+)" lang="(\w+)"', head), [('/menyu', 'ru'), ('/kk/menyu', 'kk'), ('/en/menu', 'en')])
            foot = re.search(r'<footer class="wrap">(.*?)</footer>', page, re.S).group(1)
            self.assertEqual(re.findall(r'<a href="([^"]+)" target="_blank" rel="noopener" onclick="track\(\'cta_instagram\',\{net:\'(\w+)\'', foot),
                             [(u, k) for k, _, u, _ in seo.SOCIAL])
            for sym in ('i-ig', 'i-yt', 'i-th'):
                self.assertIn('<symbol id="%s"' % sym, page)
            self.assertNotIn('<img class="mm-th"', page, 'без фото')
            # 11.11: + запасной переход между страницами (там, где нет view transitions) и язык (seo.LANG_JS); меню — текстом без JS
            self.assertEqual(len(re.findall(r'<script\b', page)), 4, '%s: аналитика (2), переход между страницами и язык' % l)
            self.assertIn('<script>%s</script>' % seo.VT_JS, page, l)
            self.assertIn('<script>%s</script>' % seo.LANG_JS, page, l)
            self.assertIn('<link rel="canonical"', page)
            self.assertEqual(len(re.findall(r'hreflang="(?:ru|kk|en|x-default)" href=', page)), 4)
            # 13.11.2026: +выпечка, 46 строк; решение владельца (было 64 КБ)
            self.assertLessEqual(len(page.encode('utf-8')), 72 * 1024, '%s: лёгкая' % l)

    def test_location_names_without_numbers(self):
        for l, html in self.pages.items():
            names = re.findall(r'<div class="loc-card">\n *<div class="lc-head"><small>([^<]+)</small>', html)   # owner 16.12: app style
            self.assertEqual(len(names), 5, l)
            for n in names:
                self.assertNotRegex(n, r'^\d', '%s: номер в видимом названии точки: %s' % (l, n))
        self.assertIn("track('loc_call',{branch:'01 · ЖК Вавилон'})", self.pages['ru'], 'события — с номером, как были')

    def test_location_icon_buttons(self):
        """owner 16.12: app style — кнопки карточки точки текстом со значком (маленькие светлые пилюли, как в приложении):
        позвонить, WhatsApp, маршрут; у bakery — ещё «Меню» акцентом; значки — из спрайта, без эмодзи"""
        emoji = re.compile('[\U0001F300-\U0001FAFF☀-➿☎\U0001F4DE\U0001F4CD]')
        P_ = lambda l: self.i18n[l]['page']
        labels = {'ru': ('Позвонить', 'Маршрут', 'Меню'), 'kk': (P_('kk')['call'], P_('kk')['route'], P_('kk')['card_menu']),
                  'en': (P_('en')['call'], P_('en')['route'], P_('en')['card_menu'])}
        for l, html in self.pages.items():
            self.assertEqual(html.count('<svg class="icons"'), 1, '%s: один спрайт значков' % l)
            for sym in ('i-pin', 'i-phone', 'i-wa'):
                self.assertIn('<symbol id="%s"' % sym, html, l)
            cards = re.findall(r'<div class="loc-card">(.*?)\n *</div>\n *</div>', html, re.S)
            self.assertEqual(len(cards), 5, l)
            for c in cards:
                links = re.search(r'<div class="loc-links">(.*?)$', c, re.S).group(1)
                self.assertNotRegex(links, emoji, '%s: без эмодзи' % l)
                btns = re.findall(r'<a class="btn xs secondary( wa)?" href="([^"]+)"[^>]*onclick="track\(\'(loc_\w+)\'[^"]*">'
                                  r'<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-(\w+)"/></svg>([^<]+)</a>', links)
                self.assertEqual([(cl, ev, ic, lab) for cl, _, ev, ic, lab in btns],
                                 [('', 'loc_call', 'phone', labels[l][0]), (' wa', 'loc_wa', 'wa', 'WhatsApp'), ('', 'loc_route', 'pin', labels[l][1])], l)
                self.assertTrue(btns[0][1].startswith('tel:') and btns[1][1].startswith('https://wa.me/'))
            self.assertEqual(re.findall(r'<a class="btn xs" [^>]*>([^<]+)</a>', html), [labels[l][2]], '%s: «Меню» у bakery' % l)
        css = style(self.pages['ru'])
        self.assertIn('.btn.wa{text-transform:none}', css, 'WhatsApp — имя собственное, не строчными')
        lic = read('docs/LICENSES-media.md')
        for need in ('Lucide', 'ISC', 'Simple Icons', 'CC0', 'map-pin', 'phone', 'whatsapp'):
            self.assertIn(need, lic)

    def test_faq_collapsed_details(self):
        """owner 16.12: app style — вопросы строками-аккордеоном на surface (радиус 20): первые seo.FAQ_SHOWN видны свёрнутыми,
        остальные — под «все вопросы» (тоже <details>, по умолчанию закрыт, раскрытие — событие faq_list); без JS"""
        faq = json.loads(read('tools/faq.json'))
        for l, html in self.pages.items():
            sec = re.search(r'<section class="faq sec shell" id="faq">(.*?)</section>', html, re.S).group(1)
            self.assertNotRegex(sec, r'<details[^>]*\sopen\b', '%s: по умолчанию свёрнуто' % l)
            rows = re.findall(r'<details ontoggle="if\(this\.open\)track\(\'faq_open\',\{q:(\d+)\}\)"><summary>', sec)
            self.assertEqual([int(x) for x in rows], list(range(1, len(faq) + 1)), l)
            head, rest = sec.split('<details class="faq-all"')
            self.assertEqual(len(re.findall(r"track\('faq_open'", head)), seo.FAQ_SHOWN, '%s: видно сразу' % l)
            self.assertRegex(rest, r'^ ontoggle="if\(this\.open\)track\(\'faq_list\'\)"><summary>%s</summary><div class="faq-list">'
                             % re.escape(self.i18n[l]['home']['faq_all']), l)
            self.assertNotIn('<script', sec)
        self.assertEqual(seo.FAQ_SHOWN, 5)
        css = style(self.pages['ru'])
        self.assertIn('border-radius:var(--r-md);background:var(--c-surface)', re.search(r'\.faq-list details\{([^}]*)\}', css).group(1))
        self.assertEqual(root_vars(self.pages['ru'])['--r-md'], '20px')

    def test_hero_video_files_and_credits(self):
        """видео первого экрана (владелец 1.11 — видео; owner 16.12: app style — первый экран; owner 16.12 «видео и картинки
        стали слишком пережаты», fixes-1612 — вертикальный клип «латте печенье» из приложения вместо горизонтального Mixkit
        960×654): файлы с хэшем, webm первым, постер ≤ 30 КБ и в preload (картинка первого экрана), источник в разметке и
        docs; само видео — без autoplay и preload, играет только на экране (seo.VIDEO_JS в общем файле)"""
        for l, html in self.pages.items():
            zone = re.search(r'<div class="hero-zone">(.*?)<nav class="hero-nav"', html, re.S).group(1)
            if l == 'ru':     # /kk/ /en/ — без комментария (свой клип, лицензия не нужна; /kk/ на пределе веса)
                self.assertIn('<!-- видео: своё, клип приложения «латте печенье» (создано ИИ); tools/build_hero_video.py; docs/LICENSES-media.md -->', zone, l)
            vid = re.search(r'<video class="hero-video" ([^>]*)>\s*<source src="([^"]+)" type="video/webm">\s*<source src="([^"]+)" type="video/mp4">\s*</video>', zone)
            self.assertIsNotNone(vid, '%s: видео во весь первый экран, webm первым' % l)
            attrs, webm, mp4 = vid.groups()
            poster = re.search(r'poster="([^"]+)"', attrs).group(1)
            for f, rx in ((webm, r'latte-hero\.[0-9a-f]{8}\.webm$'), (mp4, r'latte-hero\.[0-9a-f]{8}\.mp4$'), (poster, r'latte-hero-poster\.[0-9a-f]{8}\.webp$')):
                self.assertRegex(f, rx, l)
                self.assertTrue(os.path.isfile(os.path.join(ROOT, f.lstrip('/'))), f)
            for a in ('muted', 'loop', 'playsinline', 'preload="none"', 'aria-hidden="true"', 'width="720" height="1280"'):
                self.assertIn(a, attrs, l)
            self.assertNotIn('autoplay', attrs, '%s: играет только на экране — через IntersectionObserver' % l)
            self.assertIn('<link rel="preload" href="%s" as="image" fetchpriority="high">' % poster, html.split('</head>')[0], l)
            self.assertNotRegex(html, r'<link[^>]+latte-(?:pour|hero)\.[0-9a-f]{8}\.(?:mp4|webm)', '%s: видео не в preload' % l)
            self.assertNotIn('latte-pour', html, '%s: старый горизонтальный клип больше не на странице (файлы остаются)' % l)
            self.assertIn(seo.site_tag(), html, l)
            self.assertNotRegex(html, r'(?i)lottie|brewing-coffee|sub-anim|sub-video', '%s: от Lottie и плитки подписки ничего не осталось' % l)
        # owner 17.12 («старое да убери»): the old horizontal clip, its poster and the old grill poster are deleted
        for f in ('latte-pour.0aa34e2d.webm', 'latte-pour.eaff9eed.mp4', 'latte-pour-poster.eace987c.webp', 'grill-poster.e74142ba.webp'):
            self.assertFalse(os.path.exists(os.path.join(ROOT, 'assets', f)), 'удалено: ' + f)
        # fixes-1612: vertical 720×1280, about 1.5 Mbit/s H.264 / 0.8 Mbit/s VP9; ≤ 2.5 MB each (main terminal 16.12); poster
        # 1080×1920 — still ≤ 30 KB, like the old one; the mp4 carries the XMP mark «создано ИИ» like the app media (07.12)
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import xmp_ai
        hero = re.search(r'<video class="hero-video" poster="([^"]+)".*?<source src="([^"]+)" type="video/webm">\s*<source src="([^"]+)"', self.pages['ru'], re.S).groups()
        for f in hero[1:]:
            self.assertLessEqual(os.path.getsize(os.path.join(ROOT, f)), 2.5 * 1024 * 1024, f)
        self.assertLessEqual(os.path.getsize(os.path.join(ROOT, hero[0])), 30 * 1024, 'постер маленький')
        with open(os.path.join(ROOT, hero[0]), 'rb') as fh:
            head = fh.read(30)                                       # lossy webp: RIFF, «VP8 », frame header, 14-bit width/height
        self.assertEqual(head[12:16], b'VP8 ')
        self.assertEqual(tuple(v & 0x3FFF for v in struct.unpack('<HH', head[26:30])), (1080, 1920), 'постер 1080×1920')
        with open(os.path.join(ROOT, hero[2]), 'rb') as fh:
            self.assertEqual(xmp_ai.source_type(fh.read()), xmp_ai.SOURCE_TYPE, 'hero mp4: XMP «создано ИИ»')
        self.assertIn(seo.script_body(seo.VIDEO_JS), seo.site_js()[1], 'загрузчик — в общем файле assets/site.<хэш>.js')
        css = style(self.pages['ru'])
        self.assertIn('.hero-video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover', css)
        self.assertNotRegex(re.search(r'PRECACHE\s*=\s*\[(.*?)\]', read('sw.js'), re.S).group(1), r'latte-(?:pour|hero)\.', 'видео не в PRECACHE')
        for gone in ('assets/lottie_light.23cd2c01.js', 'assets/brewing-coffee.df6fc172.json', 'assets/brewing-coffee-poster.b7411dfe.webp',
                     'assets/brewing-coffee.2e74c5d9.json', 'assets/brewing-coffee-poster.f762aef7.webp', 'tools/lottie_brand.py'):
            self.assertFalse(os.path.exists(os.path.join(ROOT, gone)), 'удалено: ' + gone)
        lic = read('docs/LICENSES-media.md')
        for need in ('Mixkit', 'Mixkit Stock Video Free License', 'https://mixkit.co/free-stock-video/latte-art-810/', 'tools/build_sub_video.py',
                     'media/app/v11/latte-pechenye.mp4', 'tools/build_hero_video.py') + tuple(hero):
            self.assertIn(need, lic)
        for name in ('build_sub_video', 'build_hero_video'):
            tool = read('tools/%s.py' % name)
            self.assertIn('xfade', tool, '%s: петля без рывка' % name)
            self.assertIn("'-an'", tool, '%s: без звука' % name)

    def test_video_loader_in_node(self):
        """общий загрузчик видео (seo.VIDEO_JS, owner 16.12: app style — карточка акции; the hero video moved to the hero
        slideshow on 17.12, hero-carousel-1712 — tests/test_hero_slides.py): после load видео под IntersectionObserver-
        наблюдением: на экране — play (muted), вне экрана — pause; reduced-motion и без IntersectionObserver — только постер"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        js = re.search(r'<script>(.*)</script>', seo.VIDEO_JS, re.S).group(1)
        harness = r"""
const vm = require('vm'); const js = %s; const out = {};
function run(opts) {
  const log = [], loadL = [];
  const mk = n => ({ n, muted: false, play() { log.push(['play', n, this.muted]); return Promise.resolve(); }, pause() { log.push(['pause', n]); } });
  const vs = [mk('grill')];
  const ctx = { document: { querySelectorAll: s => s === '.grill-video' ? vs : [], readyState: opts.ready || 'complete' },
    matchMedia: () => ({ matches: !!opts.reduce }), addEventListener: (t, f) => loadL.push([t, f]) };
  if (!opts.noIO) ctx.IntersectionObserver = function (cb, o) { this.observe = el => log.push(['observe', el.n, o.threshold]); ctx.__cb = cb; };
  ctx.window = ctx; vm.createContext(ctx); vm.runInContext(js, ctx);
  if (opts.ready === 'loading') { log.push(['before load']); loadL.forEach(([t, f]) => t === 'load' && f()); }
  const fire = (v, on) => ctx.__cb && ctx.__cb([{ isIntersecting: on, target: v }]);
  fire(vs[0], true); fire(vs[0], false); fire(vs[0], true);
  return log;
}
out.normal = run({}); out.before_load = run({ ready: 'loading' }); out.reduce = run({ reduce: true }); out.no_io = run({ noIO: true });
console.log(JSON.stringify(out));
""" % json.dumps(js)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'v.js')
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(harness)
            r = subprocess.run([node, f], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        got = json.loads(r.stdout)
        want = [['observe', 'grill', .25], ['play', 'grill', True], ['pause', 'grill'], ['play', 'grill', True]]
        self.assertEqual(got['normal'], want, 'на экране — play (muted), вне экрана — pause')
        self.assertEqual(got['before_load'], [['before load']] + want, 'до load ничего не грузим')
        self.assertEqual(got['reduce'], [], 'reduced-motion — только постер')
        self.assertEqual(got['no_io'], [])

    def test_menu_overlay_header(self):
        """шапка меню (owner 16.12: app style, approved draft): «× · меню · лупа», ниже «кофейни / bakery to go» и язык сегментами
        (.seg), вкладки — пилюлями своего вкуса, разделы — строкой ссылок; кнопки «Меню Жандосова» и блока «ME / NU» с адресами нет;
        аллергия и сервисный сбор — одной строкой"""
        html = self.live['ru']
        head = re.search(r'<div class="mm-head">(.*?)\n  </div>\n  <div class="mm-body">', html, re.S).group(1)
        top = re.search(r'<div class="mm-top">(.*?)\n    </div>\n', head, re.S).group(1)
        self.assertEqual(re.findall(r'\n      <(?:div|button|h2) class="([\w -]+)"', top), ['mm-x', 'mm-title', 'mm-search-btn', 'mm-mode seg', 'mm-lang-wrap'])
        self.assertIn('<h2 class="mm-title" data-mm="dialog">Меню</h2>', top)
        self.assertLess(head.index('id="mm-tabs"'), head.index('id="mm-cats"'))
        self.assertGreater(head.index('id="mm-tabs"'), head.index('class="mm-lang-wrap"'), 'вкладки — под верхними строками')
        self.assertIn('<div class="mm-sheet">', html, 'на компьютере — белый лист поверх затемнённой страницы')
        self.assertNotRegex(html, r'mm-where|whereHTML|mm-mark|ME<br>NU|mm-logo|to_togo\}|to_cafe\}')
        self.assertIn("function openMenu(mode){", html, 'сигнатура openMenu(mode) — прежняя')
        css = re.sub(r'/\*.*?\*/', '', style(html), flags=re.S)
        rule = lambda sel: re.search(r'(?:^|\})' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
        # вкладки: мягкая заливка вкуса и тёмный текст, выбранная — заливка вкуса и белый текст; разделы — текст, активный — цветом
        # вкуса с линией 2 px (тона и слои — tests/test_glass.py, вкус по вкладке — tests/test_redesign_menu.py)
        self.assertIn('--tone-bg:var(--mf);--tone-p:var(--mf-i);color:var(--c-on-accent)', rule('.mm-tab.on'))
        self.assertIn('--tone-bg:var(--mf-s);', rule('.mm-tab'))
        self.assertIn('height:2px', rule('.mm-cat.on::before'))
        self.assertIn('background:var(--mf)', rule('.mm-cat.on::before'))
        both = rule('.mm-tab,.mm-cat')
        self.assertNotIn('background', both)
        self.assertNotRegex(both, r'width:\d', 'по ширине текста')
        self.assertNotRegex(css, r'\.mm-(?:tab|cat)[^{]*\{[^}]*(?:olive|border:1)', 'без оливы и обводок у вкладок и разделов')
        self.assertIn('position:sticky;top:0', rule('.mm-head'), 'шапка липкая')

    def test_weight(self):
        sizes = {l: len(html.encode('utf-8')) for l, html in self.pages.items()}
        # 1.11: +4 КБ — свой набор значков «Формата»; этап 2 — поиск по меню и стиль списка, +5 КБ; предел 250 КБ (было 230)
        # 2.11 glass-2: все кнопки — стекло (тона, общий набор слоёв): +2,3 КБ, было 254,6 из 250 КБ — предел 253 КБ
        self.assertLessEqual(sizes['ru'], 253 * 1024, 'главная была ~215 КБ — не раздувать')
        # этап 2 (меню): +1,5 КБ CSS, было 56; 2.11 стекло кнопок (токены glass.ts в :root, правила .btn/.fab-menu): +0,9 КБ, было 60
        self.assertLessEqual(len(gzip.compress(self.pages['ru'].encode('utf-8'), 9)), 61 * 1024)
        for l in ('kk', 'en'):
            self.assertLessEqual(sizes[l], 80 * 1024, l)   # 1.11: +4 КБ значков, было 70; 2.11: +2,4 КБ стекла кнопок, было 75; glass-2: +1,7 КБ, было 78

    def test_scripts_in_node(self):
        """пилюля точки и заметка меню — на заглушке DOM: скрипты главной целиком"""
        node = find_node()
        if not node:
            self.skipTest('нет node')
        html = self.live['ru']
        harness = r"""
const fs = require('fs'), vm = require('vm');
const { html } = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const scripts = [...html.matchAll(/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
function page(opts) {
  const els = {}, raf = [], listeners = {}, log = [], store = Object.assign({}, opts.store || {});
  const el = id => ({ id, innerHTML: '', textContent: '', style: { setProperty() {}, removeProperty() {} }, dataset: {}, scrollTop: 0, offsetHeight: 0,
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }, addEventListener() {}, removeEventListener() {},
    appendChild(x) { return x; }, insertAdjacentHTML() {}, contains() { return false; }, getAttribute() { return null; }, scrollIntoView() {},
    querySelector(sel) { return (this._q = this._q || {})[sel] || (this._q[sel] = el(sel)); }, querySelectorAll() { return []; },
    getBoundingClientRect() { return { top: 0, bottom: 0 }; }, scrollTo() {}, setAttribute() {}, removeAttribute() {}, focus() {},
    closest() { return null; }, play() { return Promise.resolve(); }, pause() {} });
  const document = { getElementById: id => els[id] || (els[id] = el(id)), querySelector: () => el('q'), querySelectorAll: () => [],
    addEventListener: (t, f) => { (listeners[t] = listeners[t] || []).push(f); }, createElement: () => el('x'),
    body: el('body'), documentElement: el('html'), head: el('head'), readyState: 'loading' };
  const H = opts.utcHour == null ? 12 : opts.utcHour;
  class FakeDate extends Date { getUTCHours() { return H; } getUTCMinutes() { return 0; } }
  const ctx = { document, console, Date: FakeDate, setTimeout: () => 0, clearTimeout() {}, requestAnimationFrame: f => raf.push(f),
    requestIdleCallback: () => 0, matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    IntersectionObserver: function () { return { observe() {} }; }, fetch: () => new Promise(() => {}),
    localStorage: { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; } }, navigator: {},
    location: { hash: opts.hash || '', pathname: '/', search: opts.search || '' },
    history: { replaceState: (a, b, u) => log.push(['replaceState', u]) }, addEventListener() {}, scrollTo() {} };
  ctx.window = ctx; vm.createContext(ctx);
  scripts.forEach(s => vm.runInContext(s, ctx));
  return { ctx, els, raf, listeners, log, store };
}
const out = {};
let p;
for (const [name, h] of [['open', 10], ['closed', 20]]) {     // UTC 10:00 = 15:00 в Алматы, UTC 20:00 = 01:00
  p = page({ store: { dc_point: '05' }, utcHour: h }); const pill = p.els['pill-point'];
  out['pill_' + name] = [pill.querySelector('b').textContent, pill.querySelector('small').textContent];
}
// owner 16.12: app style — точку строки листа или карточки узнаём по её ссылке tel:
p = page({});
const tel = { getAttribute: k => k === 'href' ? 'tel:+77770355617' : null }, card = { querySelector: s => s === 'a[href^="tel:"]' ? tel : null };
const target = { closest: s => s === 'a,button' ? {} : (s === '.branch-row,.loc-card' ? card : null) };
p.listeners.click.forEach(f => f({ target }));
out.pill_click = [p.store.dc_point, p.els['pill-point'].querySelector('b').textContent, p.els['pill-point'].querySelector('small').textContent];
// ближайшая от tools/near.js — показывается, но не запоминается; выбранная человеком важнее
p = page({}); p.ctx.dcPick('+77773278566');
out.pill_near = [p.store.dc_point || null, p.els['pill-point'].querySelector('b').textContent];
p = page({ store: { dc_point: '01' } }); p.ctx.dcPick('+77773278566');
out.pill_near_saved = p.els['pill-point'].querySelector('b').textContent;
for (const mode of ['cafe', 'togo']) {
  p = page({}); vm.runInContext("openMenu(" + (mode === 'togo' ? "'togo'" : '') + ")", p.ctx);
  out['menu_' + mode] = (p.els['mm-cols'].innerHTML.match(/<div class="mm-intro">(.*?)<\/div>/) || [])[1];
}
console.log(JSON.stringify(out));
"""
        with tempfile.TemporaryDirectory() as d:
            h, data = os.path.join(d, 'h.js'), os.path.join(d, 'data.json')
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness)
            with open(data, 'w', encoding='utf-8') as f:
                json.dump({'html': html}, f)
            r = subprocess.run([node, h, data], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        got = json.loads(r.stdout)
        # owner 16.12: app style — пилюля: адрес жирным, под ним статус
        self.assertEqual(got['pill_open'], ['Жандосова, 94/12', 'открыто до 22:00'])
        self.assertEqual(got['pill_closed'], ['Жандосова, 94/12', 'откроется в 07:00'])
        self.assertEqual(got['pill_click'], ['03', 'Абая, 44А', 'открыто 24/7'])
        self.assertEqual(got['pill_near'], [None, 'Жандосова, 94/12'], 'ближайшую не запоминаем')
        self.assertEqual(got['pill_near_saved'], 'Розыбакиева, 247/8', 'выбранная точка важнее ближайшей')
        self.assertEqual(got['menu_cafe'], '<p class="mm-notice">Предупредите официанта об аллергии на продукты · Сервисный сбор 10% добавляется к счёту.</p>')
        self.assertEqual(got['menu_togo'], '<p class="mm-notice">Предупредите официанта об аллергии на продукты</p>', 'bakery — без сервисного сбора')


class TestMenuWaves(unittest.TestCase):
    """owner 16.12 (fixes-1612): «давай туда волны цветные поставим, типа красный и кобальтовый» — on a computer (≥ 1024) the
    sides of the open menu are flat colour waves of the app palette instead of the dim. Tokens only (no new colours), no
    shadow, blur or gradient; an inline SVG under the sheet that clicks go through — a click on the side still closes the menu;
    a very slow drift that never shows an edge, still under reduced motion; phones and tablets unchanged; small."""
    TOKENS = {'--c-accent', '--fl-special', '--c-highlight', '--fl-coffee', '--fl-matcha', '--fl-kitchen'}

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.svg = re.search(r'<svg class="mm-waves"[^>]*>.*?</svg>', cls.html, re.S).group(0)
        cls.rules = []                                   # (media, selector, body)

        def walk(css, media):
            for r in seo.css_rules(css):
                pre, body = r.split('{', 1)
                pre = pre.strip()
                if pre.startswith('@media'):
                    walk(body[:-1], pre)
                elif not pre.startswith('@'):
                    cls.rules.append((media, pre, body[:-1]))
        walk(css_flat(cls.html), '')
        cls.waves = [(m, sel, b) for m, sel, b in cls.rules if 'mm-waves' in sel]

    def test_markup_under_the_sheet(self):
        self.assertEqual(self.html.count('class="mm-waves"'), 1)
        m = re.search(r'<div class="menu-modal" id="menu-modal"[^>]*>\n(?: <!--[^\n]*-->\n)? (<svg class="mm-waves".*?</svg>)\n <div class="mm-sheet">',
                      self.html, re.S)
        self.assertIsNotNone(m, 'first child of #menu-modal, before the sheet')
        self.assertIn('aria-hidden="true" focusable="false"', self.svg)
        self.assertIn('preserveAspectRatio="none"', self.svg)
        self.assertNotRegex(self.svg, r'fill=|style=|#[0-9a-fA-F]{3}|rgb|<(?:image|use|filter|linearGradient|radialGradient)',
                            'colours only from CSS tokens, nothing but paths')
        for p in ('kk/index.html', 'en/index.html'):
            self.assertNotIn('mm-waves', read(p), '%s: no menu overlay there' % p)

    def test_flat_token_colours(self):
        base = [b for m, sel, b in self.waves if not m and sel == '.mm-waves'][0]
        self.assertIn('background:var(--c-accent)', base, 'top band — cobalt')
        fills = {int(n): t for m, n, t in ((m, *re.fullmatch(r'\.mm-waves>:nth-child\((\d)\)', sel).groups(),
                                              re.fullmatch(r'fill:var\((--[\w-]+)\)', b).group(1))
                                             for m, sel, b in self.waves if 'nth-child' in sel)}
        paths = re.findall(r'<path d="([^"]+)"/>', self.svg)
        self.assertEqual(sorted(fills), list(range(1, len(paths) + 1)), 'every band has a token fill')
        self.assertGreaterEqual(len(paths), 4)
        used = set(fills.values()) | {'--c-accent'}
        self.assertLessEqual(used, self.TOKENS, 'app palette only')
        self.assertLessEqual({'--c-accent', '--fl-special', '--c-highlight'}, used, 'cobalt, raspberry, lemon')
        self.assertTrue(set(fills.values()) & {'--fl-coffee', '--fl-matcha', '--fl-kitchen'})
        self.assertLessEqual(used, set(root_vars(self.html)), 'existing tokens')
        for m, sel, b in self.waves:
            self.assertNotRegex(b, r'#[0-9a-fA-F]{3}|rgba?\(|gradient|shadow|blur|filter|opacity', sel)

    def test_bands_never_touch(self):
        """each band: a wave edge from x 0 past x 1600, then down to the bottom; the next band starts ≥ 40 units lower"""
        edges = []
        for d in re.findall(r'<path d="([^"]+)"/>', self.svg):
            self.assertTrue(d.startswith('M0 ') and d.endswith('V900H0Z'), d)
            nums = [int(x) for x in re.findall(r'\d+', d[:-len('V900H0Z')])]
            pts = list(zip(nums[0::2], nums[1::2]))
            self.assertGreaterEqual(max(x for x, _ in pts), 1600, 'the edge reaches the right side')
            ys = [y for _, y in pts]
            edges.append((min(ys), max(ys)))
            self.assertLessEqual(max(ys) - min(ys), 90, 'calm: a soft wave, not a zigzag')
        for (_, low), (high, _) in zip(edges, edges[1:]):
            self.assertGreaterEqual(high - low, 40, 'bands stay apart')

    def test_desktop_only_behind_and_click_through(self):
        shown = [(m, sel, b) for m, sel, b in self.waves if 'display:block' in b]
        self.assertEqual(shown, [('@media(min-width:1024px)', '.mm-waves', 'display:block')], 'only ≥ 1024; phones unchanged')
        base = [b for m, sel, b in self.waves if not m and sel == '.mm-waves'][0]
        for need in ('display:none', 'position:fixed', 'z-index:-1', 'pointer-events:none', 'top:0', 'height:100%'):
            self.assertIn(need, base)
        for m, sel, b in self.rules:
            if sel == '.mm-sheet':
                self.assertNotIn('position', b, 'the sheet stays an in-flow block above the z-index −1 layer')
        self.assertIn('if(e.target===modal) closeMenu();', read('tools/home.js'), 'a click on the side closes the menu')
        self.assertIn(('@media(min-width:681px)', '.menu-modal', 'background:var(--c-scrim)'), self.rules, 'tablet: the dim as before')

    def test_slow_drift_never_shows_an_edge(self):
        base = [b for m, sel, b in self.waves if not m and sel == '.mm-waves'][0]
        left = float(re.search(r'left:(-?[\d.]+)%', base).group(1))
        width = float(re.search(r'width:([\d.]+)%', base).group(1))
        anim = [(m, b) for m, sel, b in self.waves if 'animation' in b]
        self.assertEqual(len(anim), 1)
        m, b = anim[0]
        self.assertEqual(m, '@media(min-width:1024px) and (prefers-reduced-motion:no-preference)', 'still under reduced motion')
        name, secs = re.fullmatch(r'animation:([\w-]+) (\d+)s ease-in-out infinite alternate', b).groups()
        self.assertGreaterEqual(int(secs), 60, 'very slow')
        kf = re.search(r'@keyframes %s\{(.*?\})\}' % name, css_flat(self.html)).group(1)
        moves = [float(x) for x in re.findall(r'translateX\((-?[\d.]+)%\)', kf)]
        self.assertTrue(moves and set(re.findall(r'([\w-]+):', re.sub(r'\([^)]*\)', '', kf))) == {'transform'})
        for t in moves:
            self.assertLessEqual(left + t * width / 100, 0, 'left edge covered')
            self.assertGreaterEqual(left + width + t * width / 100, 100, 'right edge covered')

    def test_small(self):
        self.assertLessEqual(len(self.svg.encode('utf-8')), 1024, 'a small inline SVG (test_css_hidden_without_js_and_on_reduced_motion)')
        css = '\n'.join('%s{%s}' % (sel, b) for m, sel, b in self.waves)
        self.assertLessEqual(len(gzip.compress((self.svg + css).encode('utf-8'), 9)), 1536, '≤ 1.5 KB gzip')


if __name__ == '__main__':
    unittest.main()
