"""/ugolok — «Уголок потребителя» (31.10.2026, решение владельца): ссылка «← На главную» вверху, в липкой шапке слева,
рядом с переключателем ҚАЗ/РУС/ENG; подпись — та же строка back из словаря I18N страницы, что у кнопки внизу (она остаётся).
owner 16.12: app style — the top bar is an app screen header: a back circle 44 (the label back stays, visually hidden, for screen
readers and the language switch), caption and title 22/28, languages as the segmented control of the home page; on a phone the
languages go to a second row, full width. Logo in the bar — no more (it stays in the footer).
Проверка без браузера: разбор разметки (заглушка DOM на html.parser), правила CSS и запас ширины шапки на 320–1024 px
с завышенной шириной букв (подпись ≈0.6 em на букву, қаз/рус/eng ≈0.6 em, берём 0.66).
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import os, re, unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'ugolok', 'index.html')
BACK = {'kk': 'Басты бетке', 'ru': 'На главную', 'en': 'Back to home'}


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
    VOID = {'meta', 'link', 'img', 'br', 'input', 'source', 'path', 'hr'}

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


def read():
    with open(PAGE, encoding='utf-8') as f:
        return f.read()


class TestUgolokTopBack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read()
        cls.dom = Dom(cls.html)
        cls.css = cls.html[cls.html.index('<style>'):cls.html.index('</style>')]
        bars = cls.dom.find(lambda n: n.tag == 'div' and 'topbar' in n.cls())
        assert len(bars) == 1, 'на странице одна шапка .topbar'
        cls.bar = bars[0]

    def test_link_first_in_topbar(self):
        kids = [n for n in self.bar.children]
        self.assertEqual(kids[0].tag, 'a', 'первым в шапке — ссылка на главную')
        self.assertEqual(kids[0].cls(), ['tb-back'])
        self.assertEqual(kids[0].attrs.get('href'), '/')
        # owner 16.12: app style — back circle · caption and title · languages (no logo in the bar)
        self.assertEqual([k.cls()[0] for k in kids], ['tb-back', 'tb-head', 'lang-switch'], 'ссылка · заголовок · языки')
        self.assertIn('seg', kids[2].cls(), 'языки — сегменты главной (.seg)')
        h1 = [n for n in kids[1].walk() if n.tag == 'h1']
        self.assertEqual([n.attrs.get('data-i18n') for n in h1], ['title'], 'заголовок страницы — в шапке')
        self.assertEqual(len(self.dom.find(lambda n: n.tag == 'h1')), 1)

    def test_label_from_i18n_back(self):
        a = self.bar.children[0]
        self.assertNotIn('data-i18n', a.attrs, 'data-i18n на <a> стёр бы стрелку при смене языка (textContent)')
        spans = [n for n in a.walk() if n.attrs.get('data-i18n')]
        self.assertEqual([s.attrs['data-i18n'] for s in spans], ['back'], 'подпись — строка back словаря')
        self.assertEqual(spans[0].all_text().strip(), BACK['kk'], 'страница открывается на казахском')
        svg = [n for n in a.walk() if n.tag == 'svg']
        self.assertEqual(len(svg), 1, 'стрелка «←» — та же svg, что у кнопки внизу')
        self.assertEqual(svg[0].attrs.get('aria-hidden'), 'true')
        # словарь: back на трёх языках
        for lang, text in BACK.items():
            block = re.search(r'\b%s:\s*\{(.*?)\n  \}' % lang, self.html, re.S)
            self.assertIsNotNone(block, 'нет словаря %s' % lang)
            self.assertIn('back:"%s"' % text, block.group(1), lang)

    def test_set_lang_switches_both_links(self):
        # заглушка setLang: те же правила, что в скрипте страницы — каждый [data-i18n] получает dict[k]
        self.assertIn("document.querySelectorAll('[data-i18n]')", self.html)
        backs = self.dom.find(lambda n: n.attrs.get('data-i18n') == 'back')
        self.assertEqual(len(backs), 2, 'back — вверху и внизу')
        for lang, text in BACK.items():
            for n in backs:
                n.text = text            # как el.textContent = dict[k]
            self.assertEqual({n.all_text() for n in backs}, {text}, lang)

    def test_bottom_back_kept(self):
        foot = self.dom.find(lambda n: n.tag == 'footer')
        self.assertEqual(len(foot), 1)
        self.assertTrue([n for n in foot[0].walk() if n.tag == 'a' and 'back' in n.cls() and n.attrs.get('href') == '/'],
                        'кнопка «На главную» внизу остаётся')

    def test_css_no_wrap_no_overflow(self):
        css = self.css
        rule = lambda sel: re.search(r'\n' + re.escape(sel) + r'\{([^}]*)\}', css).group(1)
        for prop in ('width:44px', 'height:44px', 'flex:none', 'display:inline-flex'):
            self.assertIn(prop, rule('.tb-back'), 'круг «назад» 44')
        self.assertIn('vh', [c for n in self.bar.children[0].walk() for c in n.cls()], 'подпись back — скрыта, но читается')
        self.assertIn('min-width:0', rule('.tb-head'))
        self.assertIn('overflow-wrap:anywhere', rule('.tb-head h1'), 'длинное слово заголовка не раздвигает шапку')
        self.assertIn('flex-wrap:wrap', rule('.topbar'))
        self.assertIn('.lang-switch{flex:none}', css)
        self.assertIn('overflow-x:hidden', re.search(r'\nbody\{([^}]*)\}', css).group(1))
        self.assertRegex(css, r'@media\(max-width:720px\)\{[^@]*\.lang-switch\{display:flex;flex:1 1 100%\}',
                         'телефон: языки — второй строкой во всю ширину')
        self.assertNotIn('tb-brand', css, 'логотипа в шапке нет')

    def test_width_budget(self):
        # шапка с завышенными буквами: строка 1 — круг 44 + заголовок (переносится, не шире остатка); на телефоне строка 2 —
        # языки во всю ширину; с 721 px всё в одну строку: круг + заголовок (сжимается) + языки
        seg = lambda: 4 + 3 * (2 * 16 + 3 * 0.66 * 15) + 4          # .seg: поля 4, три кнопки: поля 16 + «қаз» 15 px
        for vw in (320, 360, 375, 390, 414, 721, 1024):
            pad = 16 if vw <= 720 else max(24, vw / 2 - 456)
            inner = vw - 2 * pad
            self.assertLessEqual(seg(), inner, '%d px: языки не помещаются' % vw)
            if vw > 720:
                self.assertGreaterEqual(inner - 44 - 12 - seg() - 12, 120, '%d px: заголовку остаётся мало места' % vw)
            else:
                self.assertGreaterEqual(inner - 44 - 12, 200, '%d px: заголовку рядом с кругом мало места' % vw)


if __name__ == '__main__':
    unittest.main()
