"""Плоско везде, не только кнопки (владелец 11.11.2026 на список «объёмного вне кнопок»: «да, делай все плоским»).
Сторожат на всех страницах сайта (главная, /kk/, /en/, три текстовых меню, 404, /ugolok, /otzyv):
- ни одно правило — ни в @media любой ширины, ни при наведении, ни в печати — не задаёт тень (box-shadow, text-shadow,
  filter: drop-shadow), размытие (backdrop-filter), фильтр или градиент (фона, маски, SVG): раз объявления нет нигде,
  в каскаде его не получит ни один элемент. Исключение одно — маска у лупы меню (tests/test_glass.py, LUPA);
- при наведении ничего не поднимается и не увеличивается (без transform), тень не появляется;
- шапки (главная, /kk/, /en/, 404, /ugolok, /otzyv, шапка меню) — сплошной белый фон и линия 1px снизу;
- карточки точек — белые с рамкой 1px вместо тени (/otzyv — owner 16.12: белые на листе surface, без рамки); разделы меню — подложка surface без тени; выпадающий
  список языков, язык меню на телефоне и подсказка «!» — рамка 1px вместо тени;
- «Курица гриль»: огненная рамка — те же контуры, но сплошные заливки; без свечения окна, тени рамки и свечения строки;
  полоса «ВНИМАНИЕ» — сплошной --c-danger, жёлтый на нём ≥ 4,5:1;
- подписи плиток — ровная полупрозрачная плашка, текст ≥ 4,5:1 даже над белым кадром видео; на видеозоне нет узора
  точками, плашка первого экрана — сплошная.
owner 16.12: app style — as in the app: shadows only on floating things (FLOATING: the «меню» button — --shadow-floating, the
runner of the segmented control — --shadow-runner), gradients only to darken a photo under text (tokens --shade-top/-bottom/-hero,
only as a background); the hero caption — the one text shadow, the token --shadow-text (redesign-polish). Glass over photos is a flat translucent fill (--c-glass-*), no blur.
Фото и видео не трогаем — это содержимое, не оформление.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import os, re, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402

PAGES = ['index.html', 'kk/index.html', 'en/index.html', 'menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html',
         '404.html', 'ugolok/index.html', 'otzyv/index.html']
HOMES = ['index.html', 'kk/index.html', 'en/index.html']
LUPA = ('@media(max-width:680px)', '.mm-search-btn', 'box-shadow:var(--s-12) 0 0 var(--c-bg)')
FLOATING = {'.fab-menu': 'box-shadow:var(--shadow-floating)',
            '.seg-btn.on,.seg-btn[aria-current],.seg-btn[aria-pressed="true"]': 'box-shadow:var(--shadow-runner)'}
SHADE = r'(?:^|;)background(?:-image)?:var\(--shade-(?:top|bottom|hero)\)(?:;|$)'
# owner 16.12: app style — подпись hero белым поверх фото: мягкая тень текста, как в одобренном макете (единственная на сайте);
# на компьютере подпись на белом — тень снята. owner 16.12: app style — the shadow is a token now (--shadow-text, as videoTextShadow
# of the app), the shade under the caption — --shade-hero (tests/test_redesign_home.py, TestHeroContrast)
HERO_TEXT = {('', '.hero-cap'): 'text-shadow:var(--shadow-text)', ('@media(min-width:1024px)', '.hero-cap'): 'text-shadow:none'}
APP_SHADY = {'--shade-top', '--shade-bottom', '--shade-hero', '--shadow-floating', '--shadow-runner', '--shadow-text'}

VOLUME = r'box-shadow|text-shadow|drop-shadow|backdrop-filter|(?:^|;)-?(?:webkit-)?filter:|gradient\(|var\(--shadow-floating\)|var\(--c-glass\)'


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def css_of(html):
    css = html[html.index('<style>') + 7:html.index('</style>')]
    return re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', css, flags=re.S))


def rules(css, media=''):
    """(media, селектор, тело) — все правила, с заходом во все @media/@supports"""
    out = []
    for r in seo.css_rules(css):
        pre, body = r.split('{', 1)
        pre = pre.strip()
        if pre.startswith(('@media', '@supports')):
            out += rules(body[:-1], (media + ' ' + pre).strip())
        elif not pre.startswith('@'):
            out.append((media, pre, body[:-1]))
    return out


def rule(css, sel, media=''):
    hit = [b for m, p, b in rules(css) if p == sel and m == media]
    return hit[-1] if hit else None


def root_vars(html):
    return dict(re.findall(r'(--[\w-]+):\s*([^;]+?)\s*;', re.search(r':root\{(.*?)\}', css_of(html)).group(1)))


def color(v, s):
    """'#RRGGBB' | 'rgba(r,g,b,a)' | 'var(--x)' → ((r, g, b), a)"""
    for _ in range(5):
        s = re.sub(r'var\((--[\w-]+)\)', lambda m: v[m.group(1)], s.strip())
    if s.startswith('#'):
        return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)), 1.0
    m = re.match(r'rgba\((\d+),(\d+),(\d+),([\d.]+)\)$', s.replace(' ', ''))
    return tuple(int(x) for x in m.groups()[:3]), float(m.group(4))


def over(top, under):
    (c, a), b = top, under
    return tuple(x * a + y * (1 - a) for x, y in zip(c, b))


def contrast(a, b):
    def lum(rgb):
        lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        r, g, b_ = (lin(x / 255) for x in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def decl(body, prop):
    m = re.search(r'(?:^|;)' + re.escape(prop) + r':([^;]+)', body or '')
    return m.group(1) if m else None


class TestNothingVolumetric(unittest.TestCase):
    def test_no_shadow_blur_filter_gradient_anywhere(self):
        for p in PAGES:
            html = read(p)
            for media, pre, body in rules(css_of(html)):
                if pre == ':root':
                    shady = {k for k, v in re.findall(r'(--[\w-]+):([^;]+)', body) if re.search(r'gradient\(|\d+px \d+px rgba', v)}
                    self.assertLessEqual(shady, APP_SHADY, '%s: gradient and shadow tokens — only the app ones' % p)
                    continue
                if (media, pre) == LUPA[:2]:
                    self.assertIn(LUPA[2], body, p)
                    body = body.replace(LUPA[2], '')
                if not media and pre in FLOATING and FLOATING[pre] in body:
                    body = body.replace(FLOATING[pre], '')
                if p in HOMES and (media, pre) in HERO_TEXT:
                    self.assertIn(HERO_TEXT[(media, pre)], body, p)
                    body = body.replace(HERO_TEXT[(media, pre)], '')
                self.assertNotRegex(body, VOLUME, '%s: %s %s' % (p, media, pre))
                self.assertNotIn('var(--shadow-', body, '%s: %s %s — shadow token off a floating thing' % (p, media, pre))
                if 'var(--shade-' in body:
                    self.assertRegex(body, SHADE, '%s: %s — photo shade only as a background' % (p, pre))
            self.assertNotRegex(html, r'<(?:linear|radial)Gradient|<filter\b|<feGaussianBlur', '%s: градиент или фильтр в SVG' % p)
            self.assertNotRegex(html, r'style="[^"]*(?:shadow|blur|gradient)', '%s: тень в атрибуте style' % p)
            js = ''.join(re.findall(r'<script\b[^>]*>(.*?)</script>', html, re.S))
            self.assertNotRegex(js, r'\.style\.(?:boxShadow|textShadow|filter|backdropFilter|backgroundImage)\b', '%s: тень из скрипта' % p)

    def test_no_scrollbars_anywhere(self):
        """владелец 11.11: «эту полосу листания надо убрать вообще и не только отсюда» — на каждой странице одно правило на все
        элементы и саму страницу (scrollbar-width для Firefox, ::-webkit-scrollbar для Chrome и Safari), без точечных; прокрутка
        колесом, пальцем и клавиатурой остаётся (overflow не трогаем)"""
        for p in PAGES:
            rs = rules(css_of(read(p)))
            star = [b for m, pre, b in rs if pre == '*' and not m]
            self.assertTrue(star and 'scrollbar-width:none' in star[-1], '%s: * { scrollbar-width:none }' % p)
            self.assertIn(('', '::-webkit-scrollbar', 'display:none'), rs, p)
            extra = [pre for m, pre, b in rs if ('scrollbar' in pre or 'scrollbar-width' in b) and pre not in ('*', '::-webkit-scrollbar')]
            self.assertEqual(extra, [], '%s: точечные правила полос — свести в одно' % p)
        legal = re.sub(r'\s+', ' ', read('legal/style.css'))
        self.assertIn('* { box-sizing: border-box; scrollbar-width: none; }', legal)
        self.assertIn('::-webkit-scrollbar { display: none; }', legal)

    def test_no_lift_on_hover(self):
        """наведение — только цвет (кнопки, ссылки, строки меню): без подъёма, увеличения и тени"""
        for p in PAGES:
            for media, pre, body in rules(css_of(read(p))):
                if ':hover' in pre:
                    self.assertNotRegex(body, r'transform|translate|scale|shadow|filter', '%s: %s' % (p, pre))
                self.assertNotRegex(decl(body, 'transition') or '', r'box-shadow|filter', '%s: %s — переход тени' % (p, pre))

    def test_bars_solid_with_line(self):
        # owner 16.12: app style — на главных шапка на телефоне лежит поверх фото hero (без фона и линии: пилюли — светлое
        # стекло), на компьютере — сплошной белый без линии, как в макете
        for p in HOMES:
            css = css_of(read(p))
            self.assertIsNone(decl(rule(css, 'header'), 'background'), '%s: шапка поверх фото' % p)
            desk = rule(css, 'header', '@media(min-width:1024px)')
            self.assertEqual(decl(desk, 'background'), 'var(--c-bg)', '%s: шапка компьютера — сплошной белый' % p)
            self.assertIsNone(decl(desk, 'border-bottom'), p)
        bars = {'404.html': 'header', 'ugolok/index.html': '.topbar', 'otzyv/index.html': '.topbar'}
        for p, sel in bars.items():
            body = rule(css_of(read(p)), sel)
            self.assertEqual(decl(body, 'background'), 'var(--c-bg)', '%s: шапка — сплошной белый' % p)
            self.assertEqual(decl(body, 'border-bottom'), '1px solid var(--c-border)', p)
        mm = rule(css_of(read('index.html')), '.mm-head')
        self.assertEqual(decl(mm, 'background'), 'var(--c-bg)')
        self.assertEqual(decl(mm, 'border-bottom'), '1px solid var(--c-border)')

    def test_cards_lists_and_tips_framed(self):
        line = '1px solid var(--c-border)'
        for p in HOMES:
            css = css_of(read(p))
            card = rule(css, '.loc-card')
            # owner 16.12: app style — белая карточка без рамки на полосе surface (сам раздел — var(--c-surface))
            self.assertEqual((decl(card, 'background'), decl(card, 'border')), ('var(--c-bg)', None), '%s: карточка точки' % p)
            self.assertEqual(decl(rule(css, '.locations'), 'background'), 'var(--c-surface)', p)
            self.assertEqual(decl(rule(css, '.lang-list'), 'border'), line, '%s: список языков' % p)
        # owner 16.12: app style — /otzyv: white cards on a surface sheet (as «адреса» in the approved draft), no frame, no shadow
        oz = css_of(read('otzyv/index.html'))
        fb = rule(oz, '.fb-card')
        self.assertEqual((decl(fb, 'background'), decl(fb, 'border')), ('var(--c-bg)', None), '/otzyv: карточка точки')
        self.assertEqual(decl(rule(oz, 'main'), 'background'), 'var(--c-surface)', '/otzyv: лист под карточками')
        css = css_of(read('index.html'))
        self.assertEqual(decl(rule(css, '.mm-pop'), 'border'), line, 'подсказка «!»')
        lang = rule(css, '.mm-lang.open,.mm-lang.closing', '@media(max-width:680px)')   # .closing — пока список уходит (11.11)
        self.assertEqual((decl(lang, 'border'), decl(lang, 'margin')), (line, '-1px'), 'язык меню: рамка, кнопки не сдвигаются')
        # owner 16.12: app style — sections without plates (as the approved draft), rows with a hairline; text menus — the same
        self.assertIsNone(decl(rule(css, '.mm-sec'), 'background'))
        self.assertEqual(decl(rule(css, '.mm-it'), 'border-bottom'), line, 'строка меню — тонкая линия')
        for p in ('menyu/index.html', 'kk/menyu/index.html', 'en/menu/index.html'):
            mcss = css_of(read(p))
            self.assertIsNone(decl(rule(mcss, '.sec'), 'background'), p)
            self.assertEqual(decl(rule(mcss, 'li'), 'border-bottom'), line, p)

    def test_search_focus_ring_is_outline(self):
        """кольцо фокуса поля поиска — outline, не тень (рамку фокуса сохраняем: --c-focus = accent, ≥ 4,5:1; owner 16.12: app style)"""
        body = rule(css_of(read('index.html')), '.mm-search:focus-within')
        self.assertEqual(decl(body, 'outline'), '1px solid var(--c-focus)')
        self.assertEqual(decl(body, 'border-color'), 'var(--c-focus)')


class TestPromoAndHero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.css = css_of(cls.html)
        cls.v = root_vars(cls.html)

    def test_flame_and_strip_gone_tool_kept(self):
        """owner 16.12: app style — карточка акции как в приложении: огненной рамки, свечения и полосы «ВНИМАНИЕ» нет; скрипт
        рамки tools/flame_frame.py остался (его цвет — свой OUTER_FILL). redesign-polish: the token --c-flame and the pause rule
        of the strip (.ovl .grill-ticker span) had nothing left to colour — removed on every page"""
        sys.path.insert(0, os.path.join(ROOT, 'tools'))
        import flame_frame as ff
        self.assertEqual(ff.OUTER_FILL, '#F23A10', 'the tool keeps its own colour')
        for p in PAGES:
            html = read(p)
            for gone in ('grill-fire', 'grill-frame', 'grill-glow', 'grill-ticker', 'grill-win', 'promo-run', 'tile-cap', '--c-flame'):
                self.assertNotIn(gone, html, '%s: %s' % (p, gone))

    def test_caption_over_shade(self):
        """подпись карточки акции — белым над затемнением снизу (--shade-bottom во всю карточку, под подписью); кадр «Курицы
        гриль» тёмный, на всякий случай худший — белый кадр: внизу карточки белый над тенью ≥ 4,5:1"""
        self.assertEqual(rule(self.css, '.promo-card::after'), "content:'';position:absolute;inset:0;background:var(--shade-bottom)")
        self.assertEqual(decl(rule(self.css, '.promo-card'), 'color'), '#FFFFFF')
        shade = re.findall(r'rgba\([^)]*\)', self.v['--shade-bottom'])[-1]
        c = contrast((255, 255, 255), over(color(self.v, shade), (255, 255, 255)))
        self.assertGreaterEqual(c, 4.5, 'белый над тенью на белом кадре: %.2f' % c)

    def test_grill_price_tag_solid(self):
        """цена «Курицы гриль»: новая — сплошная лимонная пилюля (токены приложения), текст на ней ≥ 4,5:1; старая — зачёркнута"""
        for p in HOMES:
            css, v = css_of(read(p)), root_vars(read(p))
            tag = rule(css, '.grill-price .sale')
            self.assertEqual((decl(tag, 'background'), decl(tag, 'color')), ('var(--c-highlight)', 'var(--c-on-highlight)'), p)
            c = contrast(color(v, 'var(--c-on-highlight)')[0], color(v, 'var(--c-highlight)')[0])
            self.assertGreaterEqual(c, 4.5, '%s: цена на лимонной пилюле — %.2f' % (p, c))
            self.assertIn('<span class="grill-price"><s>', read(p))

    def test_hero_plain(self):
        for p in HOMES:
            css = css_of(read(p))
            # owner 16.12: app style — сверху и снизу фото только затемнения-токены (узора точками нет), плашки первого экрана нет
            self.assertEqual(decl(rule(css, '.hero-zone::before'), 'background'), 'var(--shade-top)', p)
            # redesign-polish: the shade under the caption is on the caption itself (follows the text in every language and
            # width); the photo's own bottom shade — only on the computer, under the menu chips; both — --shade-hero
            self.assertEqual(decl(rule(css, '.hero-cap::before'), 'background'), 'var(--shade-hero)', p)
            self.assertEqual(decl(rule(css, '.hero-zone::after'), 'background'), 'var(--shade-hero)', p)
            self.assertNotIn('hero-badge', read(p), p)

if __name__ == '__main__':
    unittest.main()
