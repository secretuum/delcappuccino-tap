"""Проверка производительности главной страницы без браузера.

Запуск из корня репозитория:
    python3 -m unittest tests.test_perf -v          # проверки
    python3 tests/test_perf.py [путь/к/странице]     # отчёт о весе первого экрана (по умолчанию все PAGES)

Что считаем «первым экраном»: HTML (в gzip, как отдаёт GitHub Pages) + файлы из <link rel=preload>
+ внешние render-blocking CSS/скрипты в <head> (чужой домен — вес неизвестен, считаем по справочнику ниже)
+ все <img> без loading="lazy" — для каждого берётся кандидат из srcset, который выбрал бы браузер
при заданной ширине окна и плотности (sizes разбирается упрощённо: (max|min-width:Npx) → Npx | Nvw | calc(100vw - Npx)).
Два сценария: телефон 390px @2x и десктоп 1366px @1x.

Остальные проверки: у каждого статического <img> есть width/height и файлы из src/srcset существуют;
sw.js разбирается как JavaScript (esprima, если установлен, иначе проверка скобок/строк);
manifest.webmanifest — валидный JSON с существующими иконками; есть .nojekyll;
версия кэша в sw.js соответствует хэшу index.html (tools/sw_version.py) — иначе предупреждение.
Стратегия sw.js (TestServiceWorkerStrategy): страницы, HTML и menu/cards.json — сначала сеть с тайм-аутом, офлайн — из
кэша; картинки — из кэша с обновлением в фоне; ассеты с хэшем — только кэш. Поведение гоняется в node (если он есть).
Код страниц (TestCodeFiles, 11.11.2026): assets/home.<хэш>.js и assets/site.<хэш>.js — пределы gzip, теги defer, оболочка SW,
ранний клик до выполнения кода. as_run(html) — страница, как её исполняет браузер (для прогонов на заглушке DOM в других тестах).
"""
import glob, gzip, hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
PAGES = ['index.html', '404.html', 'ugolok/index.html']   # все страницы сайта с одинаковым критическим путём
FIRST_SCREEN_LIMIT = 300 * 1024          # цель: первый экран ≤ 300 КБ

# Вес внешних render-blocking ресурсов, которые нельзя измерить локально (типичные значения, gzip).
EXTERNAL_WEIGHT = {
    'fonts.googleapis.com': 4 * 1024 + 9 * 14 * 1024,   # CSS + ~9 woff2 (latin+cyrillic для первого экрана)
    'googletagmanager.com': 110 * 1024,
}

SCENARIOS = {'mobile 390px @2x': (390, 2.0), 'desktop 1366px @1x': (1366, 1.0)}


class Page(HTMLParser):
    """Собирает <img>, <link>, <script> из HTML (всё, что внутри <script>/<style>, не разбирается)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.imgs, self.links, self.scripts, self.videos, self.sources = [], [], [], [], []
        self.in_head = False
        self._skip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'head':
            self.in_head = True
        elif tag == 'img':
            a['_line'] = self.getpos()[0]
            self.imgs.append(a)
        elif tag == 'link':
            a['_head'] = self.in_head
            self.links.append(a)
        elif tag == 'script':
            a['_head'] = self.in_head
            self.scripts.append(a)
        elif tag == 'video':
            a['_line'] = self.getpos()[0]
            self.videos.append(a)
        elif tag == 'source':
            self.sources.append(a)

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False


def parse(path=INDEX):
    with open(path, encoding='utf-8') as f:
        html = f.read()
    p = Page()
    p.feed(html)
    return html, p


def local(url):
    """Локальный путь для относительного URL страницы (или None для внешних/data:)."""
    if not url or re.match(r'^(https?:)?//|^data:|^mailto:|^tel:', url):
        return None
    url = url.split('?')[0].split('#')[0]
    return os.path.join(ROOT, url.lstrip('/'))


def size_of(url):
    path = local(url)
    return os.path.getsize(path) if path and os.path.isfile(path) else None


def parse_srcset(srcset):
    out = []
    for part in srcset.split(','):
        bits = part.strip().split()
        if not bits:
            continue
        w = None
        if len(bits) > 1 and bits[1].endswith('w'):
            w = int(bits[1][:-1])
        out.append((bits[0], w))
    return out


def eval_length(expr, vw):
    expr = expr.strip()
    m = re.match(r'^calc\(\s*100vw\s*-\s*(\d+(?:\.\d+)?)px\s*\)$', expr)
    if m:
        return vw - float(m.group(1))
    m = re.match(r'^(\d+(?:\.\d+)?)px$', expr)
    if m:
        return float(m.group(1))
    m = re.match(r'^(\d+(?:\.\d+)?)vw$', expr)
    if m:
        return vw * float(m.group(1)) / 100
    return vw  # неизвестная запись — считаем во всю ширину


def eval_sizes(sizes, vw):
    """Ширина отображения в CSS-пикселях по атрибуту sizes для окна шириной vw."""
    if not sizes:
        return vw
    for item in sizes.split(','):
        item = item.strip()
        m = re.match(r'^\((.*?)\)\s+(.+)$', item)
        if not m:
            return eval_length(item, vw)
        cond_ok = True
        for cond in re.split(r'\)\s*and\s*\(', m.group(1)):
            cm = re.match(r'^(max|min)-width:\s*(\d+(?:\.\d+)?)px$', cond.strip())
            if not cm:
                cond_ok = False
                break
            if cm.group(1) == 'max' and vw > float(cm.group(2)):
                cond_ok = False
            if cm.group(1) == 'min' and vw < float(cm.group(2)):
                cond_ok = False
        if cond_ok:
            return eval_length(m.group(2), vw)
    return vw


def pick_candidate(img, vw, dpr):
    """Файл, который выберет браузер: наименьший кандидат с шириной ≥ ширина отображения × dpr."""
    srcset = img.get('srcset')
    if not srcset:
        return img.get('src')
    cands = parse_srcset(srcset)
    if any(w is None for _, w in cands):
        return cands[0][0]
    need = eval_sizes(img.get('sizes'), vw) * dpr
    fitting = [c for c in cands if c[1] >= need]
    return (min(fitting, key=lambda c: c[1]) if fitting else max(cands, key=lambda c: c[1]))[0]


def first_screen(html, page, vw, dpr):
    """Список (описание, байты) ресурсов первого экрана."""
    items = [('index.html (gzip)', len(gzip.compress(html.encode('utf-8'), 9)))]
    for l in page.links:
        rel = (l.get('rel') or '').lower()
        href = l.get('href', '')
        if rel == 'preload':
            s = size_of(href)
            items.append(('preload ' + href, s if s is not None else 0))
        elif rel == 'stylesheet' and local(href) is None:
            host = re.sub(r'^(https?:)?//', '', href).split('/')[0]
            items.append(('external css ' + host, EXTERNAL_WEIGHT.get(host, 50 * 1024)))
    for s in page.scripts:
        src = s.get('src')
        if src and s.get('_head') and local(src) is None and 'defer' not in s:
            host = re.sub(r'^(https?:)?//', '', src).split('/')[0]
            items.append(('head script ' + host, EXTERNAL_WEIGHT.get(host, 50 * 1024)))
    for img in page.imgs:
        if (img.get('loading') or '').lower() == 'lazy':
            continue
        url = pick_candidate(img, vw, dpr)
        s = size_of(url)
        items.append(('img ' + (url or '?'), s if s is not None else 0))
    return items


def report(path=INDEX):
    html, page = parse(path)
    print('Страница:', os.path.relpath(path, ROOT), '—', len(html.encode('utf-8')) // 1024, 'КБ raw')
    for name, (vw, dpr) in SCENARIOS.items():
        items = first_screen(html, page, vw, dpr)
        total = sum(b for _, b in items)
        print(f'\n[{name}] первый экран: {total / 1024:.0f} КБ')
        for d, b in items:
            print(f'  {b / 1024:7.1f} КБ  {d}')
    print()


def js_syntax_error(src):
    """None, если sw.js разбирается; иначе строка с ошибкой. esprima — если установлен, иначе баланс скобок."""
    try:
        import esprima  # type: ignore
        try:
            esprima.parseScript(src)
            return None
        except Exception as e:  # esprima.Error
            return 'esprima: %s' % e
    except ImportError:
        pass
    # Запасной вариант: снимаем строки и комментарии, проверяем парность скобок.
    i, n, stack = 0, len(src), []
    pairs = {')': '(', ']': '[', '}': '{'}
    line = 1
    while i < n:
        c = src[i]
        if c == '\n':
            line += 1
        if c in '\'"`':
            q, j = c, i + 1
            while j < n and src[j] != q:
                if src[j] == '\\':
                    j += 1
                if src[j] == '\n':
                    if q != '`':
                        return 'незакрытая строка, строка %d' % line
                    line += 1
                j += 1
            if j >= n:
                return 'незакрытая строка, строка %d' % line
            i = j + 1
            continue
        if src.startswith('//', i):
            i = src.find('\n', i)
            i = n if i < 0 else i
            continue
        if src.startswith('/*', i):
            j = src.find('*/', i + 2)
            if j < 0:
                return 'незакрытый комментарий, строка %d' % line
            line += src.count('\n', i, j)
            i = j + 2
            continue
        if c in '([{':
            stack.append((c, line))
        elif c in ')]}':
            if not stack or stack[-1][0] != pairs[c]:
                return 'лишняя %r, строка %d' % (c, line)
            stack.pop()
        i += 1
    if stack:
        return 'незакрытая %r со строки %d' % stack[-1]
    return None


def index_hash(path=INDEX):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


class TestFirstScreen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {name: parse(os.path.join(ROOT, name)) for name in PAGES}
        cls.html, cls.page = cls.pages['index.html']

    def each(self):
        for name, (html, page) in self.pages.items():
            with self.subTest(page=name):
                yield html, page

    def test_first_screen_under_limit(self):
        for html, page in self.each():
            for name, (vw, dpr) in SCENARIOS.items():
                items = first_screen(html, page, vw, dpr)
                total = sum(b for _, b in items)
                self.assertLessEqual(total, FIRST_SCREEN_LIMIT,
                                     f'{name}: {total // 1024} КБ > {FIRST_SCREEN_LIMIT // 1024} КБ\n' +
                                     '\n'.join(f'  {b // 1024} КБ {d}' for d, b in items))

    def test_img_have_dimensions(self):
        for _, page in self.each():
            bad = [f"строка {i['_line']}: {i.get('src')}" for i in page.imgs
                   if not (i.get('width') and i.get('height'))]
            self.assertEqual(bad, [], 'у <img> нет width/height:\n' + '\n'.join(bad))

    def test_img_files_exist(self):
        for _, page in self.each():
            missing = []
            for img in page.imgs:
                urls = [img.get('src')] + [u for u, _ in parse_srcset(img.get('srcset', ''))]
                for u in urls:
                    p = local(u)
                    if p and not os.path.isfile(p):
                        missing.append(f"строка {img['_line']}: {u}")
            self.assertEqual(missing, [], 'файлов нет:\n' + '\n'.join(missing))

    def test_below_fold_imgs_lazy(self):
        # всё после героя — lazy + async; герой и шапка — без lazy
        lazy = [i for i in self.page.imgs if (i.get('loading') or '').lower() == 'lazy']
        self.assertTrue(lazy, 'ни одной lazy-картинки')
        for i in lazy:
            self.assertEqual((i.get('decoding') or '').lower(), 'async', f"строка {i['_line']}: lazy без decoding=async")
        # owner 16.12: app style — герой теперь видео с постером: постер — preload с fetchpriority=high (картинки <img> в hero нет)
        hero = re.search(r'<video class="hero-video" poster="([^"]+)"', self.html).group(1)
        self.assertTrue(any((i.get('fetchpriority') or '').lower() == 'high' for i in self.page.imgs) or
                        any(l.get('href') == hero and (l.get('fetchpriority') or '').lower() == 'high' for l in self.page.links),
                        'у героя нет fetchpriority=high')

    def test_preloads_exist(self):
        for _, page in self.each():
            for l in page.links:
                if (l.get('rel') or '').lower() == 'preload':
                    p = local(l.get('href'))
                    self.assertTrue(p and os.path.isfile(p), 'preload без файла: %s' % l.get('href'))

    def test_no_render_blocking_external(self):
        for html, page in self.each():
            for l in page.links:
                if (l.get('rel') or '').lower() == 'stylesheet':
                    self.assertIsNotNone(local(l.get('href')), 'внешний render-blocking CSS: %s' % l.get('href'))
            for s in page.scripts:
                if s.get('src') and s.get('_head') and local(s['src']) is None:
                    self.fail('внешний скрипт в <head>: %s' % s['src'])
            self.assertNotIn('fonts.googleapis.com', html, 'остались Google Fonts')
            self.assertIn('serviceWorker', html, 'нет регистрации service worker')

    def test_head_order(self):
        head = self.html.split('</head>')[0]
        pos = lambda pat: head.find(pat)
        self.assertLess(pos('charset'), pos('viewport'))
        self.assertLess(pos('viewport'), pos('rel="preload"'))
        self.assertLess(pos('rel="preload"'), pos('<style>'))
        self.assertIn('theme-color', head)
        self.assertIn('rel="manifest"', head)


class TestGrillPromo(unittest.TestCase):
    """Акция «Курица гриль»: видео не тяжелит первый экран (владелец, 19.10); с 16.12 — карточка приложения без огня"""

    @classmethod
    def setUpClass(cls):
        cls.html, cls.page = parse()
        cls.video = next((v for v in cls.page.videos if 'grill-video' in (v.get('class') or '')), None)

    def test_video_not_on_first_screen(self):
        v = self.video
        self.assertIsNotNone(v, 'нет <video class="grill-video">')
        self.assertIn(v.get('preload'), ('none', 'metadata'), 'видео должно быть preload=none|metadata')
        self.assertNotIn('autoplay', v, 'autoplay заставит грузить видео сразу — запуск через IntersectionObserver')
        for attr in ('muted', 'loop', 'playsinline', 'poster', 'width', 'height'):
            self.assertIn(attr, v, 'у видео нет ' + attr)
        poster = local(v['poster'])
        self.assertTrue(poster and os.path.isfile(poster), 'постера нет')
        self.assertLessEqual(os.path.getsize(poster), 40 * 1024, 'постер > 40 КБ')
        srcs = [x['src'] for x in self.page.sources if (x.get('src') or '').endswith('.mp4')]
        self.assertTrue(srcs, 'нет <source> mp4')
        for u in srcs:
            self.assertTrue(os.path.isfile(local(u)), 'видео нет: ' + u)
            self.assertRegex(u, r'\.[0-9a-f]{8}\.mp4$', 'имя видео без хэша')
        for l in self.page.links:
            if (l.get('rel') or '').lower() == 'preload':
                self.assertNotIn('.mp4', l.get('href', ''), 'видео в preload')
        with open(os.path.join(ROOT, 'sw.js'), encoding='utf-8') as f:
            sw = f.read()
        m = re.search(r'PRECACHE\s*=\s*\[(.*?)\]', sw, re.S)
        self.assertNotIn('.mp4', m.group(1), 'видео в PRECACHE sw.js')
        self.assertIn('mp4', sw.split('addEventListener(\'fetch\'')[1], 'sw.js должен пропускать видео мимо кэша')
        # 11.11: загрузчик видео — в общем файле assets/site.<хэш>.js (seo.VIDEO_JS с 16.12: hero и акция)
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import seo_jsonld as seo
        self.assertIn('IntersectionObserver', seo.site_js()[1])
        self.assertIn(seo.site_tag(), self.html)
        self.assertIn('prefers-reduced-motion', self.html)

    def test_fire_and_ticker_gone(self):
        """owner 16.12: app style — карточка акции как в приложении: без огненной рамки и бегущей строки «ВНИМАНИЕ»; видео —
        во всю карточку под тенью, подпись и цена — поверх. Скрипт рамки tools/flame_frame.py остаётся (вдруг вернём)"""
        for gone in ('grill-fire', 'grill-win', 'grill-frame', 'grill-ticker', 'grill-run'):
            self.assertNotIn(gone, self.html, gone)   # redesign-polish: the pause rule .ovl .grill-ticker span is gone too
        self.assertNotIn('ВНИМАНИЕ', self.html.split('</head>')[1])
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'tools', 'flame_frame.py')))
        card = re.search(r'<a class="promo-card grill-promo"[^>]*>(.*?)</a>', self.html, re.S).group(1)
        self.assertLess(card.index('<video class="grill-video"'), card.index('<span class="pc-cap"'), 'подпись — поверх видео')
        self.assertIn('<span class="sticker">акция</span>', card)
        self.assertRegex(self.html, r'\n\.promo-card::after\{[^}]*background:var\(--shade-bottom\)', 'тень снизу — под подписью')


class TestServiceWorker(unittest.TestCase):
    SW = os.path.join(ROOT, 'sw.js')
    MANIFEST = os.path.join(ROOT, 'manifest.webmanifest')

    def test_sw_syntax(self):
        with open(self.SW, encoding='utf-8') as f:
            src = f.read()
        self.assertIsNone(js_syntax_error(src))

    def test_sw_precache_files_exist(self):
        with open(self.SW, encoding='utf-8') as f:
            src = f.read()
        m = re.search(r'PRECACHE\s*=\s*\[(.*?)\]', src, re.S)
        self.assertIsNotNone(m, 'в sw.js нет списка PRECACHE')
        urls = re.findall(r'[\'"]([^\'"]+)[\'"]', m.group(1))
        self.assertTrue(urls)
        for u in urls:
            if u in ('./', '/'):
                continue
            p = local(u)
            self.assertTrue(p and os.path.isfile(p), 'precache без файла: %s' % u)

    def test_sw_version_matches_index(self):
        with open(self.SW, encoding='utf-8') as f:
            src = f.read()
        m = re.search(r'VERSION\s*=\s*[\'"]([^\'"]+)[\'"]', src)
        self.assertIsNotNone(m, 'в sw.js нет VERSION')
        if m.group(1) != index_hash():
            sys.stderr.write('\nПРЕДУПРЕЖДЕНИЕ: VERSION в sw.js (%s) не совпадает с хэшем index.html (%s) — '
                             'запусти python3 tools/sw_version.py\n' % (m.group(1), index_hash()))

    def test_sw_registered(self):
        html, _ = parse()
        self.assertIn('serviceWorker', html)
        self.assertIn("register('sw.js')", html)

    def test_manifest(self):
        with open(self.MANIFEST, encoding='utf-8') as f:
            m = json.load(f)
        for k in ('name', 'short_name', 'start_url', 'display', 'theme_color', 'background_color', 'icons'):
            self.assertIn(k, m)
        self.assertEqual(m['display'], 'browser')
        sizes = set()
        for ic in m['icons']:
            p = local(ic['src'])
            self.assertTrue(p and os.path.isfile(p), 'иконки нет: %s' % ic['src'])
            sizes.add(ic['sizes'])
        self.assertTrue({'192x192', '512x512'} <= sizes, 'нужны иконки 192 и 512')
        html, _ = parse()
        # owner 16.12: app style — theme_color is the brand forest (as the app icon and splash), token --c-brand (the accent is cobalt)
        theme = re.search(r'--c-brand:\s*(#[0-9A-Fa-f]{6})', html).group(1)
        self.assertEqual(m['theme_color'].lower(), theme.lower(), 'theme_color ≠ --c-brand из :root')
        self.assertIn('<meta name="theme-color" content="%s">' % theme, html)

    def test_nojekyll(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, '.nojekyll')))


def find_node():
    """node из PATH или из ~/.nvm (на ноутбуке владельца node только там); нет — тест поведения SW пропускается"""
    ver = lambda p: [int(x) for x in re.findall(r'\d+', p.split('/node/')[-1].split('/')[0])]   # v9 < v24 по числам, не по строке
    return shutil.which('node') or (sorted(glob.glob(os.path.expanduser('~/.nvm/versions/node/*/bin/node')), key=ver) or [None])[-1]


# Код страниц — файлы с хэшем (11.11.2026, tools/seo_jsonld.py): assets/home.<хэш>.js — код главной, assets/site.<хэш>.js —
# общий код /, /kk/, /en/; в страницах — <script src="/assets/…" defer>. near.*.js тесты грузят сами (tests/test_near.py).
CODE_TAG_RE = re.compile(r'<script src="/assets/((?:home|site)\.[0-9a-f]{8}\.js)" defer></script>')


def deferred_js(html):
    """тексты файлов кода страницы (home, site) — по порядку тегов"""
    out = []
    for name in CODE_TAG_RE.findall(html):
        with open(os.path.join(ROOT, 'assets', name), encoding='utf-8') as f:
            out.append(f.read())
    return out


def as_run(html):
    """страница, как её исполняет браузер: встроенные скрипты по ходу разбора, затем файлы defer по порядку тегов — они
    встают встроенными в конец <body> (для прогонов на заглушке DOM и поиска кода страницы)"""
    return html.replace('</body>', ''.join('<script>%s</script>\n' % t for t in deferred_js(html)) + '</body>', 1)


# Прогон sw.js в node с подставными caches / fetch / таймерами: какой ответ получает страница и что остаётся в кэше.
SW_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const ORIGIN = 'https://tap.delcappuccino.kz';
const tick = () => new Promise(r => setImmediate(r));
class Res { constructor(body, status) { this.body = body; this.status = status || 200; this.ok = this.status >= 200 && this.status < 300; }
  clone() { return new Res(this.body, this.status); } static error() { return { error: true }; } }
function setup(state) {
  const store = {}, handlers = {}, timers = [], fetches = [];
  const norm = k => new URL(k, ORIGIN + '/').href;               // как Cache API: './' и ORIGIN + '/' — один ключ
  const cacheObj = name => (store[name] = store[name] || new Map(), {
    match: k => Promise.resolve(store[name].get(norm(k))), put: (k, r) => (store[name].set(norm(k), r), Promise.resolve()) });
  const ctx = { console, URL, Promise, Response: Res, Request: function (u, o) { return { url: new URL(u, ORIGIN).href, mode: 'cors' }; },
    setTimeout: fn => timers.push(fn), caches: { open: n => Promise.resolve(cacheObj(n)), keys: () => Promise.resolve(Object.keys(store)),
      delete: n => Promise.resolve(delete store[n]) },
    fetch: req => { fetches.push(req.url); return state.net(req.url); } };
  ctx.self = { location: { origin: ORIGIN }, addEventListener: (t, f) => handlers[t] = f, skipWaiting() {}, clients: { claim() {} } };
  vm.createContext(ctx); vm.runInContext(fs.readFileSync(process.argv[2], 'utf8'), ctx);
  const SHELL = vm.runInContext('SHELL', ctx), RT = vm.runInContext('RT', ctx);
  return { store, handlers, timers, fetches, SHELL, RT, put: (n, k, body) => cacheObj(n).put(k, new Res(body)) };
}
async function run(name, { url, mode, cache, net, slow }) {   // net: {body, status} | 'offline'; slow — сеть ответит после тайм-аута
  let release;
  const state = { net: () => net === 'offline' ? Promise.reject(new TypeError('offline'))
    : slow ? new Promise(r => release = () => r(new Res(net.body, net.status))) : Promise.resolve(new Res(net.body, net.status)) };
  const sw = setup(state);
  for (const [n, k, body] of cache) await sw.put(n === 'SHELL' ? sw.SHELL : sw.RT, k, body);
  // как в браузере: waitUntil после того, как ответ отдан и других ожиданий нет, — InvalidStateError
  const ev = { request: { url: ORIGIN + url, mode, method: 'GET', headers: { get: () => null } }, waits: [], pending: 0, settled: false,
    respondWith(p) { this.resp = p; this.pending++; p.finally(() => { this.pending--; this.settled = true; }); },
    waitUntil(p) { if (this.settled && !this.pending) throw new Error('InvalidStateError'); this.pending++; this.waits.push(p);
                   p.finally(() => this.pending--); } };
  sw.handlers.fetch(ev);
  if (!ev.resp) return { name, passthrough: true, fetched: sw.fetches.length, waits: ev.waits.length };   // мимо SW — в сеть сам браузер
  let answered = null; ev.resp.then(r => answered = r);
  for (let i = 0; i < 20; i++) await tick();
  const beforeTimer = answered;
  sw.timers.forEach(f => f());                                   // прошло NET_TIMEOUT
  for (let i = 0; i < 20; i++) await tick();
  if (!answered && release) release();                           // в кэше не было — сеть отвечает позже
  const res = await ev.resp;
  if (release) release();
  await Promise.all(ev.waits.map(p => p.catch(() => {})));       // кэш снимаем сразу после ожиданий, без лишних тактов:
  const dump = {}; for (const n of [sw.SHELL, sw.RT]) for (const [k, v] of (sw.store[n] || new Map())) dump[k] = v.body;
  return { name, body: res && res.body, status: res && res.status, error: !!(res && res.error), fetched: sw.fetches.length,
           answered_before_timeout: !!beforeTimer, waits: ev.waits.length, cache: dump };
}
(async () => {
  const S = 'SHELL', R = 'RT', fresh = { body: 'new' };
  const out = await Promise.all([
    run('nav_fresh', { url: '/', mode: 'navigate', cache: [[S, './', 'old']], net: fresh }),
    run('nav_offline', { url: '/', mode: 'navigate', cache: [[S, './', 'old']], net: 'offline' }),
    run('nav_slow', { url: '/kk/', mode: 'navigate', cache: [[S, ORIGIN + '/kk/', 'old']], net: fresh, slow: true }),
    run('nav_offline_uncached', { url: '/en/', mode: 'navigate', cache: [[S, './', 'home']], net: 'offline' }),
    run('nav_404', { url: '/nope', mode: 'navigate', cache: [], net: { body: 'nf', status: 404 } }),
    run('nav_5xx_cached', { url: '/kk/', mode: 'navigate', cache: [[S, ORIGIN + '/kk/', 'old']], net: { body: 'bad', status: 502 } }),
    run('nav_5xx_uncached', { url: '/x', mode: 'navigate', cache: [], net: { body: 'bad', status: 502 } }),
    run('nav_slow_uncached', { url: '/en/', mode: 'navigate', cache: [], net: fresh, slow: true }),
    run('json_offline_uncached', { url: '/menu/cards.json', mode: 'cors', cache: [], net: 'offline' }),
    run('cards_json', { url: '/menu/cards.json', mode: 'cors', cache: [[S, ORIGIN + '/menu/cards.json', 'old']], net: fresh }),
    run('image_swr', { url: '/img/menu/a.webp', mode: 'no-cors', cache: [[R, ORIGIN + '/img/menu/a.webp', 'old']], net: fresh }),
    run('hashed', { url: '/assets/x.1a2b3c4d.webp', mode: 'no-cors', cache: [[R, ORIGIN + '/assets/x.1a2b3c4d.webp', 'old']], net: fresh }),
    run('legal_nav', { url: '/legal/offer.html', mode: 'navigate', cache: [[S, ORIGIN + '/legal/offer.html', 'old']], net: fresh }),
    run('legal_css', { url: '/legal/style.css', mode: 'no-cors', cache: [[R, ORIGIN + '/legal/style.css', 'old']], net: fresh }),
    run('app_mp4', { url: '/media/app/menu-par.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/menu-par.mp4', 'old']], net: fresh }),
    run('app_nav', { url: '/media/app/napitok-moloko.mp4', mode: 'navigate', cache: [], net: fresh }),
    run('app_other', { url: '/media/app/poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/poster.jpg', 'old']], net: fresh }),
    run('app_v2_mp4', { url: '/media/app/v2/latte.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v2/latte.mp4', 'old']], net: fresh }),
    run('app_v2_nav', { url: '/media/app/v2/espresso.mp4', mode: 'navigate', cache: [], net: fresh }),
    run('app_v3_mp4', { url: '/media/app/v3/latte.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v3/latte.mp4', 'old']], net: fresh }),
    run('app_v3_poster', { url: '/media/app/v3/latte-poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v3/latte-poster.jpg', 'old']], net: fresh }),
    run('app_v3_json', { url: '/media/app/v3/manifest.json', mode: 'cors', cache: [[S, ORIGIN + '/media/app/v3/manifest.json', 'old']], net: fresh }),
    run('app_v4_mp4', { url: '/media/app/v4/latte.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v4/latte.mp4', 'old']], net: fresh }),
    run('app_v4_poster', { url: '/media/app/v4/latte-poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v4/latte-poster.jpg', 'old']], net: fresh }),
    run('app_v4_json', { url: '/media/app/v4/manifest.json', mode: 'cors', cache: [[S, ORIGIN + '/media/app/v4/manifest.json', 'old']], net: fresh }),
    run('app_v5_mp4', { url: '/media/app/v5/latte.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v5/latte.mp4', 'old']], net: fresh }),
    run('app_v5_poster', { url: '/media/app/v5/latte-poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v5/latte-poster.jpg', 'old']], net: fresh }),
    run('app_v9_mp4', { url: '/media/app/v9/kapuchino.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v9/kapuchino.mp4', 'old']], net: fresh }),
    run('app_v9_poster', { url: '/media/app/v9/kapuchino-poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v9/kapuchino-poster.jpg', 'old']], net: fresh }),
    run('app_v10_mp4', { url: '/media/app/v10/kapuchino.mp4', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v10/kapuchino.mp4', 'old']], net: fresh }),
    run('app_v10_poster', { url: '/media/app/v10/kapuchino-poster.jpg', mode: 'no-cors', cache: [[R, ORIGIN + '/media/app/v10/kapuchino-poster.jpg', 'old']], net: fresh }),
    run('app_menu_media', { url: '/media/app/menu-media.json', mode: 'cors', cache: [[S, ORIGIN + '/media/app/menu-media.json', 'old']], net: fresh }),
  ]);
  console.log(JSON.stringify(out));
})();
"""


class TestServiceWorkerStrategy(unittest.TestCase):
    """sw.js: страницы, HTML и menu/cards.json — сначала сеть (тайм-аут NET_TIMEOUT), офлайн — из кэша; картинки — из кэша
    с обновлением в фоне; ассеты с хэшем — только кэш. Раньше страницы шли stale-while-revalidate: после выкладки все,
    кто уже заходил, видели прошлую версию (23.10.2026)."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, 'sw.js'), encoding='utf-8') as f:
            cls.src = f.read()
        node = find_node()
        cls.res = None
        if node:
            with tempfile.TemporaryDirectory() as d:
                h = os.path.join(d, 'harness.js')
                with open(h, 'w', encoding='utf-8') as f:
                    f.write(SW_HARNESS)
                out = subprocess.run([node, h, os.path.join(ROOT, 'sw.js')], capture_output=True, text=True, timeout=60)
                if out.returncode or not out.stdout.strip():
                    raise AssertionError('стенд sw.js упал или завис (ответ не пришёл ни из сети, ни из кэша): '
                                         + (out.stderr[-2000:] or 'пустой вывод'))
                cls.res = {r['name']: r for r in json.loads(out.stdout)}

    def test_navigation_routed_network_first(self):
        # без node: в обработчике fetch навигация и оболочка идут в networkFirst, а он начинает с fetch(req)
        fetch_handler = self.src[self.src.index("self.addEventListener('fetch'"):]
        self.assertRegex(fetch_handler, r"req\.mode === 'navigate' \|\| isShell\(url\)[^}]*networkFirst\(")
        nf = re.search(r'function networkFirst\([^)]*\) \{(.*?)\n\}', self.src, re.S)
        self.assertIsNotNone(nf, 'в sw.js нет function networkFirst(...)')
        nf = nf.group(1)
        self.assertLess(nf.index('fetch(req)'), nf.index('c.match(key)'), 'networkFirst: сначала сеть, потом кэш')
        self.assertRegex(self.src, r'var NET_TIMEOUT = \d{3,5};')

    def need(self):
        if self.res is None:
            self.skipTest('нет node — поведение sw.js не прогнать (статическая проверка выше всё равно идёт)')

    def test_navigation_network_first(self):
        self.need()
        r = self.res['nav_fresh']
        self.assertEqual((r['body'], r['fetched']), ('new', 1), 'страница — свежая из сети, не прошлая из кэша')
        self.assertEqual(r['cache']['https://tap.delcappuccino.kz/'], 'new', 'свежая страница записана в кэш')
        self.assertTrue(r['answered_before_timeout'])

    def test_offline_from_cache(self):
        self.need()
        self.assertEqual(self.res['nav_offline']['body'], 'old', 'без сети — страница из кэша')
        self.assertEqual(self.res['nav_offline_uncached']['body'], 'home', 'страницы нет в кэше — главная из кэша')

    def test_slow_network_falls_back_after_timeout(self):
        self.need()
        r = self.res['nav_slow']
        self.assertFalse(r['answered_before_timeout'], 'до тайм-аута ждём сеть')
        self.assertEqual(r['body'], 'old', 'после тайм-аута — из кэша')
        self.assertEqual(r['cache']['https://tap.delcappuccino.kz/kk/'], 'new', 'запоздавший ответ сети дописан в кэш')
        self.assertGreater(r['waits'], 0, 'запись в кэш продлевает жизнь события (waitUntil)')
        r = self.res['nav_slow_uncached']
        self.assertEqual(r['body'], 'new', 'в кэше нет — ждём сеть и после тайм-аута')

    def test_errors_not_cached(self):
        self.need()
        r = self.res['nav_404']
        self.assertEqual(r['status'], 404)
        self.assertEqual(r['cache'], {}, 'ответы не 2xx в кэш не попадают')
        self.assertEqual(self.res['nav_5xx_cached']['body'], 'old', 'сбой хостинга (5xx) при живом кэше — из кэша')
        r = self.res['nav_5xx_uncached']
        self.assertEqual((r['status'], r['cache']), (502, {}), '5xx без кэша — как есть, и не в кэш')
        self.assertTrue(self.res['json_offline_uncached']['error'], 'офлайн, не страница и нет в кэше — сетевая ошибка')

    def test_cards_json_network_first(self):
        self.need()
        self.assertEqual(self.res['cards_json']['body'], 'new', 'menu/cards.json — свежий из сети')

    def test_images_and_hashed_unchanged(self):
        self.need()
        r = self.res['image_swr']
        self.assertEqual((r['body'], r['fetched']), ('old', 1), 'картинка — из кэша, обновление в фоне')
        self.assertEqual(r['cache']['https://tap.delcappuccino.kz/img/menu/a.webp'], 'new')
        r = self.res['hashed']
        self.assertEqual((r['body'], r['fetched']), ('old', 0), 'файл с хэшем в имени — только кэш, без сети')

    def test_legal_not_intercepted(self):
        # /legal/ (оферта, политика, контакты приложения, 30.10.2026) — мимо SW: без respondWith, не из кэша и не в кэш
        self.need()
        for name in ('legal_nav', 'legal_css'):
            r = self.res[name]
            self.assertTrue(r.get('passthrough'), '%s: /legal/ не перехватывается (fetch-обработчик выходит без respondWith)' % name)
            self.assertEqual((r['fetched'], r['waits']), (0, 0), '%s: SW сам не ходит в сеть и не пишет в кэш' % name)
        self.assertFalse(self.res['nav_fresh'].get('passthrough'), 'обычные страницы SW по-прежнему перехватывает')

    def test_app_media_not_intercepted(self):
        # /media/app/ (ролики мобильного приложения, 31.10.2026) — мимо SW целиком, не только *.mp4: Range через SW ломает iPhone
        self.need()
        # v2/–v5/, v9/, v10/ — подпапки, тот же префикс; у v3–v5, v9, v10 ещё обложки .jpg, у v3 и v4 manifest.json — их SW тоже не трогает;
        # menu-media.json (список медиа меню, 06.11.2026) — в корне /media/app/, тоже мимо SW: иначе .json шёл бы «сначала сеть» в кэш
        for name in ('app_mp4', 'app_nav', 'app_other', 'app_v2_mp4', 'app_v2_nav', 'app_v3_mp4', 'app_v3_poster', 'app_v3_json',
                     'app_v4_mp4', 'app_v4_poster', 'app_v4_json', 'app_v5_mp4', 'app_v5_poster', 'app_v9_mp4',
                     'app_v9_poster', 'app_v10_mp4', 'app_v10_poster', 'app_menu_media'):
            r = self.res[name]
            self.assertTrue(r.get('passthrough'), '%s: /media/app/ не перехватывается (fetch-обработчик выходит без respondWith)' % name)
            self.assertEqual((r['fetched'], r['waits']), (0, 0), '%s: SW сам не ходит в сеть и не пишет в кэш' % name)
        self.assertFalse(self.res['image_swr'].get('passthrough'), 'картинки вне /media/app/ SW по-прежнему перехватывает')


# ── Код страниц — файлы с хэшем (11.11.2026: запас веса главной и /kk/ — выносом, пределы test_weight не поднимали) ──
# Предел — gzip -9, как у страниц: вес не должен бесконтрольно переехать в файлы. Было при выносе: home 12,5 КБ, site 1,5 КБ.
# 17.12 (hero-carousel-1712): + hero — the hero slideshow of /, /kk/, /en/ (tools/hero.js with the slide list): its own small
# file instead of site (2 KB, no room) or home (only on /); about 2.0 KB gzip at the start
CODE_GZIP_LIMIT = {'home': 14 * 1024, 'site': 2 * 1024, 'hero': 2.5 * 1024}
CODE_PAGES = {'home': ['index.html'], 'site': ['index.html', 'kk/index.html', 'en/index.html'],
              'hero': ['index.html', 'kk/index.html', 'en/index.html']}
NO_CODE_PAGES = ['404.html', 'ugolok/index.html', 'menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html', 'otzyv/index.html']

# Ранний клик: встроенные скрипты главной без файлов кода, нажатия (onclick из разметки), потом код главной — на заглушке DOM
# из tests/test_polish_main.py (FOCUS_HARNESS до ctx.window; requestAnimationFrame — сразу, location.replace записывается);
# argv: страница, код главной, нажатия (JSON), адрес #…
EARLY_TAIL = r"""
ctx.window = ctx; vm.createContext(ctx); scripts.forEach(s => vm.runInContext(s, ctx));
const home = fs.readFileSync(process.argv[3], 'utf8'), clicks = JSON.parse(process.argv[4]);
const R = c => vm.runInContext(c, ctx), out = { errors: [] };
for (const h of clicks) { try { R('(function(event){' + h + '}).call(null, { preventDefault() {} })'); } catch (e) { out.errors.push(String(e).split('\n')[0]); } }
out.queued = R('(window.dcQ || []).map(c => c[0] + "(" + [...c[1]].join(",") + ")")');
vm.runInContext(home, ctx);
out.menu = els['menu-modal'].classList.contains('open');
out.modal = els['modal'].classList.contains('open');
out.dcQ = R('window.dcQ');
out.events = R('dataLayer').map(a => [...a]).filter(a => a[0] === 'event').map(a => a[1]);
out.real = R('[openMenu, openModal, openGrill, goHome, openDish].map(f => String(f).indexOf("dcQ") < 0)');
out.mode = R('menuMode'); out.tab = R('menuTab'); out.cat = R('menuCat'); out.grill = R("MENU_KITCHEN.findIndex(s => s.t === 'Блюда на гриле')");
out.went = ctx.__went || null;
console.log(JSON.stringify(out));
"""


class TestCodeFiles(unittest.TestCase):
    """код главной (tools/home.js → assets/home.<хэш>.js) и общий код /, /kk/, /en/ (assets/site.<хэш>.js): в страницах —
    <script src defer>, имя по хэшу, вес под пределом, sw.js кладёт их в оболочку; ранний клик до выполнения кода не ломается"""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import seo_jsonld as seo
        cls.seo = seo
        cls.files = {'home': seo.home_js(), 'site': seo.site_js(), 'hero': seo.hero_js()}
        cls.read = staticmethod(lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read())
        cls.main = cls.read('index.html')

    def test_files_from_generator(self):
        for name, (path, text) in self.files.items():
            self.assertRegex(os.path.basename(path), r'^%s\.[0-9a-f]{8}\.js$' % name, 'имя с хэшем — sw.js держит файл в кэше навсегда')
            with open(path, encoding='utf-8') as f:
                self.assertEqual(f.read(), text, '%s: python3 tools/seo_jsonld.py' % name)
            self.assertEqual(glob.glob(os.path.join(ROOT, 'assets', '%s.*.js' % name)), [path], '%s: один файл (старый — git rm)' % name)
            node = find_node()           # разбор JS — самим node (регулярки и шаблонные строки запасной проверке не по зубам)
            if node:
                r = subprocess.run([node, '--check', path], capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, '%s: %s' % (name, r.stderr[-800:]))
        # owner 16.12: app style — запас веса JS: в файл идёт tools/home.js без комментариев целыми строками (было — байт в байт)
        self.assertEqual(self.files['home'][1].split('\n', 1)[1], self.seo.strip_line_comments(self.read('tools/home.js')),
                         'код главной — tools/home.js без комментариев целыми строками')

    def test_home_asset_is_source_minus_comment_lines(self):
        """сборка снимает только строки-комментарии: строки файла — те же строки исходника в том же порядке; каждая снятая —
        часть комментария (// … или /* … */ целиком на строках); каждая функция исходника — в файле; node разбирает файл, и
        главная с ним выполняется (test_early_click_in_node, tests/test_analytics.py — через as_run)"""
        src = self.read('tools/home.js').split('\n')
        out = self.files['home'][1].split('\n', 1)[1].split('\n')
        removed, k = [], 0
        for line in src:                                  # out — подпоследовательность src
            if k < len(out) and out[k] == line:
                k += 1
            else:
                removed.append(line)
        self.assertEqual(k, len(out), 'в файле нет строк, которых нет в исходнике (и порядок тот же)')
        self.assertGreater(len(removed), 20)
        inside = False
        for line in removed:
            s = line.strip()
            if inside:
                inside = not s.endswith('*/')
                continue
            self.assertTrue(s.startswith('//') or s.startswith('/*'), 'снята строка кода: %r' % line[:80])
            inside = s.startswith('/*') and not (s.endswith('*/') and len(s) > 3)
        self.assertFalse(inside, 'блок /* … */ снят не до конца')
        names = re.findall(r'(?m)^\s*(?:async\s+)?function\s+(\w+)\(', self.read('tools/home.js'))
        self.assertGreater(len(names), 30)
        for n in names:
            self.assertRegex(self.files['home'][1], r'(?m)^\s*(?:async\s+)?function\s+%s\(' % n, n)

    def test_strip_keeps_strings_templates_regex(self):
        strip = self.seo.strip_line_comments
        src = ("const a='// not a comment';\n"
               "// gone\n"
               "  /* gone\n     too */\n"
               "const t=`\n// stays: template text\n/* stays */\n${x /* in expr */}${`${'//'}`}`;\n"
               "let r=/\\/\\/ not a comment/g, q=a/2/3;\n"
               "f(); // after code — stays\n"
               "/* before code */ g();\n"
               "const s=\"/* not */\";\n")
        want = ("const a='// not a comment';\n"
                "const t=`\n// stays: template text\n/* stays */\n${x /* in expr */}${`${'//'}`}`;\n"
                "let r=/\\/\\/ not a comment/g, q=a/2/3;\n"
                "f(); // after code — stays\n"
                "/* before code */ g();\n"
                "const s=\"/* not */\";\n")
        self.assertEqual(strip(src), want)
        with self.assertRaises(SystemExit):
            strip("const t=`open\n")

    def test_gzip_limits(self):
        for name, (path, text) in self.files.items():
            gz = len(gzip.compress(text.encode('utf-8'), 9))
            self.assertLessEqual(gz, CODE_GZIP_LIMIT[name], '%s: %d байт gzip > %d — вес переехал в файл кода' % (name, gz, CODE_GZIP_LIMIT[name]))

    def test_tags_defer_on_their_pages(self):
        for name, (path, _) in self.files.items():
            tag = '<script src="/assets/%s" defer></script>' % os.path.basename(path)
            for p in CODE_PAGES[name]:
                html = self.read(p)
                self.assertEqual(html.count('/assets/%s.' % name), 1, p)
                self.assertEqual(html.count(tag), 1, '%s: %s — тег с defer на текущее имя' % (p, name))
            for p in NO_CODE_PAGES:
                self.assertNotIn('/assets/%s.' % name, self.read(p), p)
        site = '<script src="/assets/%s" defer></script>' % os.path.basename(self.files['site'][0])
        for p in CODE_PAGES['site']:
            self.assertTrue(self.read(p).endswith('\n%s\n</body>\n</html>\n' % site), '%s: общий код — в конце <body>' % p)
        home = os.path.basename(self.files['home'][0])
        self.assertRegex(self.main, r"\n\};\n</script>\n<script src=\"/assets/%s\" defer></script>\n" % re.escape(home),
                         'код главной — сразу за встроенными данными меню')

    def test_main_keeps_data_not_code(self):
        """в index.html — данные (их правят там и читают генераторы), ранние скрипты <head>, заглушки раннего клика и пилюля
        точки (текст в шапке — до отрисовки); кода меню, окна, карточки, поиска, движения и видео в странице нет"""
        inline = re.findall(r'<script>([\s\S]*?)</script>', self.main)
        data = [s for s in inline if 'const MENU_KITCHEN = [' in s]
        self.assertEqual(len(data), 1)
        self.assertNotRegex(data[0], r'\bfunction\b|=>', 'в скрипте данных — только данные')
        for name in ('BRANCHES', 'MENU_KITCHEN', 'MENU_BAR', 'MENU_DESSERT', 'MENU_FROZEN', 'TOGO_DESSERT', 'TOGO_FROZEN', 'TOGO_BAR'):
            self.assertIn('const %s = [' % name, data[0], name)
        code = '\n'.join(inline)
        for sig in ('function openMenu(', 'function openModal(', 'function openCard(', 'function renderFeed(', 'function menuSearch(',
                    'function openGrill(', 'function openDish(', 'function goHome(', 'function waLink(', "querySelectorAll('.grill-video')", 'loadGtag'):
            self.assertNotIn(sig, code, 'в странице: ' + sig)
            self.assertIn(sig, as_run(self.main), 'в файлах кода: ' + sig)
        for js in (self.seo.MOTION_JS, self.seo.VIDEO_JS):
            self.assertNotIn(self.seo.script_body(js), code)
        self.assertIn("register('sw.js')", code, 'service worker — регистрируется, как раньше')

    def test_sw_precaches_code(self):
        sw = self.read('sw.js')
        pre = re.search(r'PRECACHE\s*=\s*\[(.*?)\]', sw, re.S).group(1)
        for name, (path, _) in self.files.items():
            self.assertIn("'assets/%s'" % os.path.basename(path), pre, '%s: в оболочке — меню офлайн, как с кодом в странице' % name)
            self.assertRegex('/assets/' + os.path.basename(path), re.search(r"var HASHED = new RegExp\('(.*)'\);", sw).group(1).replace('\\\\', '\\'))
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'sw_version.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_stubs_cover_early_buttons(self):
        """кнопки, которые видны до кода главной (всё до окон): их функции — заглушки перед <header> (вызов ждёт кода в dcQ)"""
        html = self.main
        stub = re.search(r"\[((?:'\w+',?)+)\]\.forEach\(function\(n\)\{w\[n\]=function\(\)\{q\.push\(\[n,\[\]\.slice\.call\(arguments\)\]\)\}\}\)", html)
        self.assertIsNotNone(stub, 'заглушки раннего клика')
        self.assertLess(stub.start(), html.index('<header>'), 'заглушки — до первой кнопки')
        names = set(re.findall(r"'(\w+)'", stub.group(1)))
        markup = re.sub(r'<script\b.*?</script>', '', html.split('<div class="modal" id="modal"')[0], flags=re.S)
        called = set()
        for h in re.findall(r'\son(?:click|input|toggle)="([^"]*)"', markup):
            called |= set(re.findall(r'(?<![\w.])([A-Za-z_]\w*)\(', h))
        self.assertEqual(called - {'track', 'if'}, names, 'у каждой функции из onclick видимых кнопок — заглушка, и лишних нет')
        home = self.files['home'][1]
        for n in names:
            self.assertRegex(home, r'\nfunction %s\(' % n, n)
        for h in re.findall(r'\son(?:click|input)="([^"]*)"', html.split('<div class="modal" id="modal"')[1].split('</body>')[0]):
            for n in set(re.findall(r'(?<![\w.])([A-Za-z_]\w*)\(', h)) - {'track'}:
                self.assertRegex(home, r'\nfunction %s\(' % n, 'окна открываются только кодом — их кнопки зовут его функции: ' + n)

    def test_early_click_in_node(self):
        node = find_node()
        if not node:
            self.skipTest('нет node')
        import test_polish_main as pm
        harness = pm.FOCUS_HARNESS.split('ctx.window = ctx;')[0].replace(
            "location: { hash: '', pathname: '/', search: '' }",
            "location: { hash: process.argv[5], pathname: '/', search: '', replace: u => { ctx.__went = u; } }")
        harness = harness.replace('requestAnimationFrame: () => 0', 'requestAnimationFrame: f => (f(), 0)')
        self.assertIn('process.argv[5]', harness)
        self.assertIn('requestAnimationFrame: f => (f(), 0)', harness)
        on = lambda rx: re.search(rx + r'[^>]*onclick="([^"]*)"', self.main).group(1)
        fab, pill = on(r'<button class="fab-menu"'), on(r'<button class="pill-point" id="pill-point"')
        grill, brand = on(r'<a class="promo-card grill-promo"'), on(r'<a class="brand"')   # owner 16.12: app style — карточка акции
        with tempfile.TemporaryDirectory() as d:
            h, home = os.path.join(d, 'e.js'), self.files['home'][0]
            with open(h, 'w', encoding='utf-8') as f:
                f.write(harness + EARLY_TAIL)

            def run(clicks, hsh=''):
                r = subprocess.run([node, h, INDEX, home, json.dumps(clicks), hsh], capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr[-1500:])
                return json.loads(r.stdout.strip().splitlines()[-1])
            got = run([fab])
            self.assertEqual((got['errors'], got['queued']), ([], ['openMenu()']), 'нажатие до кода — без ошибки, вызов ждёт')
            self.assertEqual((got['menu'], got['modal'], got['dcQ']), (True, False, None), 'код загрузился — меню открылось')
            self.assertEqual(got['events'], ['cta_menu', 'menu_open'], 'события те же: нажатие и открытие — по разу')
            self.assertEqual(got['real'], [True] * 5, 'заглушки заменены функциями кода (с 16.12 и openDish — хиты меню)')
            got = run([pill, fab])
            self.assertEqual((got['errors'], got['queued']), ([], ['openModal(route)', 'openMenu()']))
            self.assertEqual((got['menu'], got['modal']), (True, False), 'выполняется последнее нажатие, окна не громоздятся')
            self.assertEqual(got['events'], ['cta_route', 'cta_menu', 'menu_open'])
            got = run([fab], '#menu')
            self.assertEqual((got['menu'], got['events']), (True, ['cta_menu', 'menu_open']), 'меню уже открыто по #menu — второго открытия нет')
            got = run([grill])
            self.assertEqual((got['errors'], got['menu'], got['events']), ([], True, ['cta_grill', 'menu_open', 'menu_cat']), '«Курица гриль» — тоже ждёт кода')
            self.assertEqual((got['tab'], got['cat']), ('kitchen', got['grill']))
            # клик — последнее намерение, важнее метки #menu (меню по ней открылось раньше, чем выполнился повтор клика)
            got = run([brand], '#menu')
            self.assertEqual((got['errors'], got['queued'], got['menu'], got['events']), ([], ['goHome()'], False, ['menu_open']),
                             '/#menu + логотип до кода — меню закрыто')
            got = run([grill], '#menu')
            self.assertEqual((got['menu'], got['mode'], got['tab'], got['cat']), (True, 'cafe', 'kitchen', got['grill']), '/#menu + «Курица гриль» — раздел гриля')
            self.assertEqual(got['events'], ['menu_open', 'cta_grill', 'menu_cat'], 'без второго menu_open')
            got = run([grill], '#menu-togo')
            self.assertEqual((got['menu'], got['mode'], got['cat'], got['events'].count('menu_open')), (True, 'cafe', got['grill'], 1),
                             '/#menu-togo + «Курица гриль» — меню кофеен на гриле, menu_open один')
            got = run([pill], '#menu')
            self.assertEqual((got['errors'], got['menu'], got['modal']), ([], False, True), '/#menu + выбор филиала — окно не под меню')
            got = run([brand], '#menu-kk')
            self.assertEqual(got['went'], '/kk/', '/#menu-kk + логотип — меню на ҚАЗ закрывается, как обычно: на /kk/')
            got = run([brand])
            self.assertEqual((got['errors'], got['queued'], got['menu']), ([], ['goHome()'], False))
            got = run([])
            self.assertEqual((got['errors'], got['menu'], got['modal'], got['events']), ([], False, False, []), 'без нажатий — ничего не открылось')


if __name__ == '__main__':
    for arg in (sys.argv[1:] or PAGES):
        report(os.path.join(ROOT, arg) if not os.path.isabs(arg) else arg)
