"""SEO-минимум (22.10.2026): JSON-LD в <head> совпадает с BRANCHES и массивами меню (иначе — python3 tools/seo_jsonld.py),
кнопка «Заказать в приложении» в hero, глубокие ссылки #menu / #menu-togo, canonical и lastmod в sitemap.xml.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import datetime, json, os, re, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import seo_jsonld as seo  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_perf import as_run  # noqa: E402  главная с кодом из assets/{home,site}.<хэш>.js

SITE = 'https://tap.delcappuccino.kz/'


def read(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8') as f:
        return f.read()


with open(os.path.join(ROOT, 'tools', 'branch_facts.json'), encoding='utf-8') as _f:
    FACTS = json.load(_f)


def visible_text(s):
    body = re.sub(r'<(script|style)\b.*?</\1>', ' ', s.split('</head>')[-1], flags=re.S)
    return re.sub(r'<[^>]+>', ' ', body)


def ld_text(html):
    m = re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', html.split('</head>')[0], re.S)
    return m.group(1) if m else None


class TestJsonLd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.text = ld_text(cls.html)
        cls.data = json.loads(cls.text) if cls.text else None
        cls.nodes = {n['@id']: n for n in cls.data['@graph']} if cls.data else {}
        # BRANCHES — своим разбором, независимо от генератора
        arr = re.search(r'const BRANCHES = \[(.*?)\n\];', cls.html, re.S).group(1)
        cls.branches = []
        for line in re.findall(r"\{n:'.*\}", arr):
            g = lambda k: (re.search(r"\b%s:'([^']*)'" % k, line) or [None, None])[1]
            geo = re.search(r'geo:\[([-\d.]+),\s*([-\d.]+)\]', line)
            cls.branches.append({'n': g('n'), 'addr': g('addr'), 'phone': g('phone'), 'hours': g('hours'),
                                 'menu': g('menu'), 'route': g('route'), 'geo': [float(geo.group(1)), float(geo.group(2))],
                                 'maps': [u for u in (g('gis'), g('yandex')) if u]})

    def test_valid_json_in_head(self):
        self.assertIsNotNone(self.text, 'нет <script type="application/ld+json"> в <head>')
        self.assertEqual(self.data['@context'], 'https://schema.org')

    def test_up_to_date(self):
        stale = [os.path.relpath(p, ROOT) for p, text in seo.outputs(self.html).items() if seo.read(p) != text]
        self.assertEqual(stale, [], 'JSON-LD / FAQ / menyu / llms.txt разошлись с BRANCHES, меню или tools/faq.json — '
                                    'запустите python3 tools/seo_jsonld.py && python3 tools/sw_version.py')

    def test_price_change_is_caught(self):
        # первая позиция кухни с числовой ценой: +1000 ₸ в массиве → блок устарел, в пересобранном — новая цена
        kitchen = self.html.index('const MENU_KITCHEN = [')
        m = re.compile(r"\{n:'((?:[^'\\]|\\.)*)'[^{}]*?\bp:(\d+)").search(self.html, kitchen)
        name, price = m.group(1), int(m.group(2))
        changed = self.html[:m.start(2)] + str(price + 1000) + self.html[m.end(2):]
        self.assertNotIn(seo.block(changed), changed, 'смена цены в массиве должна делать блок устаревшим')
        self.assertIn('"name":"%s","offers":{"@type":"Offer","price":%d,' % (name, price + 1000), seo.block(changed))
        page = seo.menu_page(changed)
        self.assertNotEqual(page, read('menyu', 'index.html'), 'смена цены должна делать /menyu устаревшей')
        import html as H
        row = next(l for l in page.split('\n') if l.startswith('<li><span class="n">%s' % H.escape(name, quote=False)))
        self.assertIn('<b class="p">%s\u00a0₸' % seo.fmt_p(price + 1000), row)

    def test_five_branches_from_BRANCHES(self):
        self.assertEqual(len(self.branches), 5)
        for b in self.branches:
            num = b['n'][:2]
            node = self.nodes.get(SITE + '#branch-' + num)
            self.assertIsNotNone(node, num)
            self.assertEqual(node['@type'], 'Bakery' if b['menu'] == 'togo' else 'CafeOrCoffeeShop', num)
            self.assertEqual(node['address']['streetAddress'], b['addr'], num)
            self.assertEqual(node['telephone'], b['phone'], num)
            self.assertEqual([node['geo']['latitude'], node['geo']['longitude']], b['geo'], num)
            h = node['openingHoursSpecification']
            self.assertEqual(len(h['dayOfWeek']), 7, num)
            want = ('00:00', '23:59') if b['hours'] == '24/7' else re.search(r'(\d\d:\d\d)–(\d\d:\d\d)', b['hours']).groups()
            self.assertEqual((h['opens'], h['closes']), want, num)
            self.assertEqual(node['parentOrganization'], {'@id': SITE + '#org'}, num)
        self.assertEqual(sorted(n['@type'] for n in self.data['@graph'] if n['@type'] in ('Bakery', 'CafeOrCoffeeShop')),
                         ['Bakery'] + ['CafeOrCoffeeShop'] * 4)

    def test_geo_by_yandex_pins(self):
        # 31.10: координаты 01–04 сверены по меткам Яндекс Карт (ссылки maps.yandex у точек), 05 — сверена раньше (~30 м)
        want = {'01': [43.20471, 76.893091], '02': [43.201349, 76.899537], '03': [43.240193, 76.924982],
                '04': [43.254679, 76.945854], '05': [43.220416, 76.885263]}
        self.assertEqual({b['n'][:2]: b['geo'] for b in self.branches}, want)

    def test_no_legal_entities_or_people(self):
        for key in ('legalName', 'taxID', 'vatID', 'founder', 'employee', 'member', 'contactPoint', 'email'):
            self.assertNotIn('"%s"' % key, self.text, key)
        for word in ('ИП ', 'ТОО', 'ИИН', 'БИН'):
            self.assertNotIn(word, self.text, word)

    def test_same_as(self):
        org = self.nodes[SITE + '#org']
        # 31.10: Instagram, YouTube и Threads (владелец) — все три значками на странице
        self.assertTrue(org['sameAs'] and all(re.match(r'https://(www\.)?(instagram\.com|youtube\.com|threads\.com)/', u) for u in org['sameAs']))
        self.assertIn('https://www.youtube.com/@DelCappuccino', org['sameAs'])
        self.assertIn('https://www.threads.com/@del.cappuccino', org['sameAs'])
        for u in org['sameAs']:
            self.assertIn('href="%s"' % u, self.html, 'sameAs только со страницы')
        self.assertNotIn('2gis.kz/almaty/search', self.text, 'поисковые ссылки 2GIS — не sameAs')
        for b in self.branches:
            # sameAs точки = maps из BRANCHES: только карточки фирмы (2ГИС …/firm/<id>, Яндекс …/org/…/<id>/)
            node = self.nodes[SITE + '#branch-' + b['n'][:2]]
            self.assertEqual(node.get('sameAs', []), b['maps'], b['n'])
            for u in b['maps']:
                self.assertRegex(u, r'^https://(2gis\.kz/almaty/firm/\d+|yandex\.com/maps/org/del_cappuccino/\d+/)$')
        self.assertTrue(any(b['maps'] for b in self.branches), 'ни у одной точки нет maps — проверка пустая')

    def test_order_and_menu_links(self):
        self.assertEqual(self.nodes[SITE + '#org']['potentialAction'], {'@type': 'OrderAction', 'target': 'https://delcappuccino.kz/'})
        menu = self.nodes[SITE + '#menu']
        self.assertEqual((menu['@type'], menu['url']), ('Menu', SITE + '#menu'))
        for b in self.branches:
            node = self.nodes[SITE + '#branch-' + b['n'][:2]]
            self.assertEqual(node['hasMenu'], SITE + '#menu-togo' if b['menu'] == 'togo' else {'@id': SITE + '#menu'})

    def test_menu_matches_arrays(self):
        # своим разбором массивов: (название, цены, точки only) по порядку — против того, что в разметке
        want = []
        for name in ('MENU_KITCHEN', 'MENU_BAR', 'MENU_DESSERT'):
            arr = re.search(r'const %s = \[(.*?)\n\];' % name, self.html, re.S).group(1)
            for m in re.finditer(r"\{n:'((?:[^'\\]|\\.)*)'([^{}]*)\}", arr):
                p = re.search(r"\bp:(?:'([^']*)'|(\d+))", m.group(2))
                only = re.search(r"\bonly:\[([^\]]*)\]", m.group(2))
                want.append((m.group(1).replace("\\'", "'"), sorted(int(x) for x in (p.group(1) or p.group(2)).split('/')),
                             sorted(re.findall(r"'(\d+)'", only.group(1))) if only else []))
        got = []
        for s in self.nodes[SITE + '#menu']['hasMenuSection']:
            for it in s['hasMenuItem']:
                offs = it['offers'] if isinstance(it['offers'], list) else [it['offers']]
                prices = sorted(x for o in offs for x in ((o['lowPrice'], o['highPrice']) if o['@type'] == 'AggregateOffer' else (o['price'],)))
                at = sorted({a['@id'].rsplit('-', 1)[1] for o in offs for a in o.get('availableAtOrFrom', [])})
                for o in offs:
                    self.assertEqual(o['priceCurrency'], 'KZT', it['name'])
                got.append((it['name'], prices, at))
        self.assertEqual(len(got), len(want), 'число позиций в разметке и в массивах')
        # у AggregateOffer в разметке только «от и до» — сверяем с крайними ценами массива
        want = [(n, ps if len(ps) <= 2 or len(ps) == len(g[1]) else [ps[0], ps[-1]], at) for (n, ps, at), g in zip(want, got)]
        self.assertEqual(got, want)
        self.assertTrue(any(at for _, _, at in got), 'нет ни одной позиции «только в …» — проверка availableAtOrFrom пустая')


class TestPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')

    def test_order_button_in_hero(self):
        # owner 16.12: inactive until the iPhone app (приложение пока только для Android) — главная кнопка — «Бронь столика»,
        # за ней «Маршрут», последней — неактивная «Заказать в приложении · скоро»: не ссылка, без href и без события
        actions = re.search(r'<div class="actions">(.*?)</div>', self.html, re.S).group(1)
        btns = re.findall(r'<(?:a|button)\b[^>]*>.*?</(?:a|button)>', actions)
        self.assertEqual(len(btns), 3, actions)
        self.assertRegex(btns[0], r'^<button class="btn" type="button" onclick="track\(\'cta_book\'\);openModal\(\'book\'\)">Бронь столика</button>$')
        self.assertRegex(btns[1], r'^<button class="btn secondary" [^>]*track\(\'cta_route\'\)')
        self.assertEqual(btns[2], '<button type="button" class="btn secondary" disabled>Заказать в приложении <small>скоро</small></button>')

    def test_city_in_titles_and_tag(self):
        # согласовано владельцем 22.10: «в Алматы» в title/og/twitter; H1 и lead не меняются.
        # owner 17.12: hero caption removed — the small line «кофейни в Алматы · coffee & food» above the h1 is gone (the city
        # stays in title/og/twitter); the h1 is the first line of the hero caption block
        title = 'Del Cappuccino — кофейни 24/7 в Алматы и bakery to go'
        self.assertIn('<title>%s</title>' % title, self.html)
        self.assertIn('<meta property="og:title" content="%s">' % title, self.html)
        self.assertIn('<meta name="twitter:title" content="%s">' % title, self.html)
        self.assertNotIn('class="tag"', self.html)
        self.assertIn('<div class="hero-cap">\n      <h1>', self.html)

    def test_menu_deep_link(self):
        # /#menu, /#menu-togo, /#menu-grill и с языком в конце (/#menu-kk, /#menu-togo-en, /#menu-grill-kk) — при загрузке и по hashchange
        html = as_run(self.html)          # код меню — assets/home.<хэш>.js (tools/home.js)
        self.assertIn("const MENU_HASH=/^#menu(-togo|-grill)?(?:-(kk|ru|en))?$/;", html)
        f = re.search(r'function menuFromHash\(\)\{(.*?)\n\}', html, re.S)
        self.assertIsNotNone(f)
        self.assertIn("openMenu(m[1]?'togo':undefined)", f.group(1))
        self.assertIn("if(m[1]==='-grill'){ showGrill(); return; }", f.group(1), '«Курица гриль» с /kk/ и /en/ — меню сразу на гриле')
        self.assertIn('function openGrill(){ track(\'cta_grill\'); showGrill(); }', html, 'событие — только при нажатии, не при переходе по ссылке')
        # 11.11: язык из адреса — общий выбор сайта (dcSave, seo.LANG_JS), а не отдельная память меню dc_menu_lang
        self.assertIn("if(m[2]) dcSave(menuLang=m[2]);", f.group(1))
        self.assertNotIn('dc_menu_lang', html)
        self.assertIn("menuFromHash(); addEventListener('hashchange',menuFromHash);", html)

    def test_canonical_and_sitemap(self):
        canon = {}
        for path in ('index.html', 'ugolok/index.html', 'menyu/index.html', 'kk/index.html', 'en/index.html',
                     'kk/menyu/index.html', 'en/menu/index.html', 'otzyv/index.html'):
            links = re.findall(r'<link rel="canonical" href="([^"]+)">', read(path).split('</head>')[0])
            self.assertEqual(len(links), 1, path)
            canon[path] = links[0]
        self.assertEqual(canon, {'index.html': SITE, 'ugolok/index.html': SITE + 'ugolok', 'menyu/index.html': SITE + 'menyu',
                                 'kk/index.html': SITE + 'kk/', 'en/index.html': SITE + 'en/',
                                 'kk/menyu/index.html': SITE + 'kk/menyu', 'en/menu/index.html': SITE + 'en/menu',
                                 'otzyv/index.html': SITE + 'otzyv'})     # «Для жалоб и предложений», 11.11.2026
        sm = read('sitemap.xml')
        urls = re.findall(r'<url>(.*?)</url>', sm, re.S)
        self.assertEqual(sorted(re.search(r'<loc>([^<]*)</loc>', u).group(1) for u in urls), sorted(canon.values()))
        for u in urls:
            d = re.search(r'<lastmod>(\d{4}-\d\d-\d\d)</lastmod>', u)
            self.assertIsNotNone(d, u)
            # +1 день: дата коммита в поясе Алматы (+05), машина может жить в UTC
            self.assertLessEqual(datetime.date.fromisoformat(d.group(1)), datetime.date.today() + datetime.timedelta(days=1))


def menu_arrays(html):
    """{массив: [(название, цена-строка|None, old|None)]} — своим разбором, для сверки со страницей /menyu"""
    out = {}
    for name in re.findall(r'const ((?:MENU|TOGO)_[A-Z]+) = \[\n \{t:', html):
        arr = re.search(r'const %s = \[(.*?)\n\];' % name, html, re.S).group(1)
        out[name] = []
        for m in re.finditer(r"\{n:'((?:[^'\\]|\\.)*)'([^{}]*)\}", arr):
            p = re.search(r"\bp:(?:'([^']*)'|(\d+))", m.group(2))
            old = re.search(r"\bold:(\d+)", m.group(2))
            out[name].append((m.group(1).replace("\\'", "'"), (p.group(1) or p.group(2)) if p else None, old.group(1) if old else None))
    return out


class TestFaq(unittest.TestCase):
    """Видимый раздел «Частые вопросы» (<details> без JS) и FAQPage в JSON-LD — один и тот же текст из tools/faq.json"""

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.body = cls.html.split('</head>')[1]
        cls.shown = re.findall(r'<details[^>]*><summary>(.*?)</summary><div class="faq-a">(.*?)</div></details>', cls.body)
        data = json.loads(ld_text(cls.html))
        cls.ld = next(n for n in data['@graph'] if n['@type'] == 'FAQPage')

    def test_section_visible_without_js(self):
        sec = re.search(r'<section class="faq[^"]*" id="faq">(.*?)</section>', self.body, re.S)
        self.assertIsNotNone(sec, 'нет <section id="faq"> в разметке страницы')
        self.assertLess(self.body.index('id="faq"'), self.body.index('id="contacts"'))
        self.assertEqual(len(self.shown), len(json.loads(read('tools', 'faq.json'))))
        self.assertNotIn('<script', sec.group(1))

    def test_faq_equals_jsonld(self):
        import html as H
        self.assertEqual([(H.unescape(q), H.unescape(a)) for q, a in self.shown],
                         [(e['name'], e['acceptedAnswer']['text']) for e in self.ld['mainEntity']])

    def test_answers_from_branches(self):
        text = ' '.join(a for _, a in self.shown)
        self.assertNotRegex(text, r'\{\w+\}', 'неподставленная переменная в ответе')
        for addr in re.findall(r"addr:'([^']*)'", re.search(r'const BRANCHES = \[(.*?)\n\];', self.html, re.S).group(1)):
            self.assertIn(addr, text)
        for hours in re.findall(r"hours:'([^']*)'", self.html):
            self.assertIn(re.sub(r'^ежедневно ', '', hours), text)
        for fact in ('КМДБ', 'весь день', 'детская зона', 'VIP-залы', 'Намазхана', 'Wi-Fi', 'парковка', 'предоплат',
                     'https://delcappuccino.kz/', 'ҚАЗ'):
            self.assertIn(fact, text)
        # owner 16.12: inactive until the iPhone app — ответы не ведут к кнопке «Заказать в приложении» (заказ онлайн на сайте —
        # пока как был, его уточняет главный терминал у владельца)
        self.assertNotIn('Заказать в приложении', text)

    def test_kids_area_only_where_owner_says(self):
        # владелец 23.10: детская зона только в ЖК Вавилон, в ЖК Комфорт Сити её нет — карточка «Формат», FAQ, llms.txt
        self.assertEqual([n for n, b in FACTS['points'].items() if 'kids' in b.get('tags', [])], ['01'])
        card = re.search(r'<h3>Детская зона</h3><p>Игровая зона в ([^<]+?)\.</p>', self.html)
        self.assertIsNotNone(card, 'карточка «Детская зона» в «Формате»')
        self.assertEqual(card.group(1), 'ЖК Вавилон')
        answer = next(a for q, a in self.shown if 'детская зона' in q)
        self.assertIn('ЖК Вавилон', answer)
        self.assertNotIn('Комфорт Сити', answer)
        llms = read('llms.txt')
        kids_line = next(x for l in llms.split('\n') for x in l.split('. ') if x.startswith('Детская зона'))
        self.assertNotIn('Комфорт Сити', kids_line)
        self.assertIn('Для семейных визитов в ЖК Вавилон есть детская зона', self.html, '«О нас» — с местом детской зоны')
        old = r"(?i)детские комнаты|игровые пространства|балалар бөлмелері|ойын кеңістіктері|kids' rooms|play areas"
        for path in ('index.html', 'llms.txt', 'tools/faq.json', 'tools/pages_i18n.json', 'menu/kk_review.md',
                     'kk/index.html', 'en/index.html'):
            text = read(path)
            self.assertNotRegex(visible_text(text) if path.endswith('.html') else text, old, '%s: старая формулировка про две детские' % path)

    def test_visible_link_to_menu_page(self):
        # owner 16.12: app style — вопросы строками-аккордеоном (первые 5, остальные под «все вопросы»); ссылка — строкой под
        # списком, видна без раскрытия
        sec = re.search(r'<section class="faq[^"]*" id="faq">(.*?)</section>', self.body, re.S).group(1)
        more = re.search(r'</details>\n\s*</div>\n\s*<p class="faq-more">(.*?)</p>\n$', sec, re.S)
        self.assertIsNotNone(more, 'строка со ссылкой — после плашки, вне <details>')
        self.assertIn('<a href="/menyu">', more.group(1), 'ссылка на /menyu должна быть видна без раскрытия вопросов')


class TestLocations(unittest.TestCase):
    """Карточки точек (#loc-grid) лежат в HTML — их видно без JS; JS их не перерисовывает, только кнопки работают (onclick)"""

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        grid = re.search(r'<div class="loc-grid" id="loc-grid">(.*?)\n    </div>\n  </div>\n</section>', cls.html, re.S)
        cls.grid = grid.group(1) if grid else ''
        cls.cards = re.findall(r'<div class="loc-card">(.*?)\n    </div>', cls.grid, re.S)
        arr = re.search(r'const BRANCHES = \[(.*?)\n\];', cls.html, re.S).group(1)
        cls.branches = re.findall(r"\{n:'.*\}", arr)

    def test_cards_static(self):
        self.assertEqual(len(self.cards), len(self.branches), 'карточка на каждую точку из BRANCHES')
        for card, line in zip(self.cards, self.branches):
            g = lambda k: re.search(r"\b%s:'([^']*)'" % k, line).group(1)
            # видимое название — без номера точки (владелец 31.10: «жк вавилон», а не «01 · жк вавилон»); номер — только в данных
            self.assertIn('<small>%s</small>' % re.sub(r'^\d+\s*·\s*', '', g('n')), card)
            self.assertIn('<h3>%s</h3>' % g('addr'), card)
            # owner 16.12: app style (одобренный макет) — часы пилюлей на каждой карточке: «24/7» или «07:00–22:00»
            # (было 31.10: «24/7» в карточке не писали)
            self.assertIn('<span class="lc-hrs">%s</span>' % re.sub(r'^ежедневно ', '', g('hours')), card)
            self.assertIn('href="tel:%s"' % g('phone'), card)
            self.assertIn('href="%s"' % g('route'), card)
            self.assertIn('href="https://wa.me/%s?text=' % re.sub(r'\D', '', g('phone')), card)
            self.assertEqual("openMenu('" in card, "menu:'" in line, g('n'))

    def test_js_does_not_redraw(self):
        scripts = ' '.join(re.findall(r'<script>(.*?)</script>', self.html, re.S))
        self.assertNotRegex(scripts, r"['\"]#?loc-grid['\"]", 'карточки точек собирает tools/seo_jsonld.py, JS их не перерисовывает')
        self.assertNotIn('renderLocations', self.html)


class TestBranchFacts(unittest.TestCase):
    """Факты по точкам от владельца (tools/branch_facts.json, 23.10.2026): строка удобств на карточках, ответы «по точкам»
    в частых вопросах, amenityFeature в разметке — один источник; чего нет в фактах, того нет и на сайте"""

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.cards = re.findall(r'<div class="loc-card">(.*?)\n    </div>', cls.html, re.S)
        cls.nums = re.findall(r"\{n:'(\d+) · ", re.search(r'const BRANCHES = \[(.*?)\n\];', cls.html, re.S).group(1))
        cls.shown = {q: a for q, a in re.findall(r'<details[^>]*><summary>(.*?)</summary><div class="faq-a">(.*?)</div></details>', cls.html)}
        data = json.loads(ld_text(cls.html))
        cls.ld = {n['@id'].rsplit('-', 1)[1]: n for n in data['@graph'] if '#branch-' in n.get('@id', '')}

    def test_amenity_line_on_cards(self):
        self.assertEqual(len(self.cards), len(self.nums))
        for num, card in zip(self.nums, self.cards):
            pf = FACTS['points'].get(num, {})
            labels = [FACTS['labels'][t]['ru'] for t in pf.get('tags', [])]
            line = re.search(r'<p class="loc-amen">(.*?)</p>', card)
            self.assertEqual(re.findall(r'<span>(.*?)</span>', line.group(1)) if line else [], labels, num)
            about = re.search(r'<p class="loc-about">(.*?)</p>', card)
            self.assertEqual(about.group(1) if about else None, pf.get('about', {}).get('ru'), num)

    def test_topics_by_point(self):
        topics = {'Есть ли доставка?': 'delivery', 'Есть ли парковка?': 'parking', 'Есть ли Wi-Fi?': 'wifi',
                  'Нужна ли предоплата за бронь?': 'booking', 'Какие есть VIP-залы и залы для банкетов?': 'halls',
                  'Где можно поработать или провести деловую встречу?': 'business', 'Можно ли прийти с животными?': 'pets'}
        addr = dict(re.findall(r"\{n:'(\d+) · [^\n]*?addr:'([^']*)'", self.html))
        for q, topic in topics.items():
            self.assertIn(q, self.shown)
            items = re.findall(r'<li>(.*?)</li>', self.shown[q])
            want = [n for n in self.nums if topic in FACTS['points'].get(n, {})]
            self.assertEqual(len(items), len(want), q)
            for n, item in zip(want, items):
                self.assertIn('(%s): %s' % (addr[n], FACTS['points'][n][topic]['ru']), item, q)
        # про животных у ЖК Комфорт Сити не пишем (просьба владельца)
        self.assertNotIn('pets', FACTS['points']['02'])
        self.assertNotIn('Серкебаева', self.shown['Можно ли прийти с животными?'])
        # ЖК точки 05 — «Rams City» (владелец 23.10); старого «ЖК City» без «Rams» нигде нет; про санузел не пишем
        self.assertIn("{n:'05 · Bakery to go · ЖК Rams City'", self.html)
        # «Komfort/Comfort City» — это точка 02, её не трогаем
        old = r'ЖК City|«City» ТК|(?<!Rams )(?<!Komfort )City Residential|(?<!Rams )City ТК|(?<!Rams )(?<!Comfort )City RC'
        for path in ('index.html', 'llms.txt', 'kk/index.html', 'en/index.html', 'menyu/index.html', 'kk/menyu/index.html',
                     'en/menu/index.html', 'ugolok/index.html', 'tools/branch_facts.json', 'tools/pages_i18n.json'):
            self.assertNotRegex(read(path), old, '%s: старое название ЖК точки 05' % path)
            self.assertNotRegex(read(path), r'(?i)санузел|туалет|toilet|restroom|дәретхана', path)
        self.assertEqual(FACTS['points']['05']['tags'][0], 'takeaway', 'у bakery первым пунктом — «навынос»')
        # банкеты до 40 человек — прежний ответ не меняли
        self.assertIn('до 40 человек', self.shown['Можно ли провести у вас банкет?'])

    def test_jsonld_amenities(self):
        for num in self.nums:
            pf, node = FACTS['points'].get(num, {}), self.ld[num]
            want = [FACTS['labels'][t]['ru'] for t in pf.get('tags', []) if FACTS['labels'][t]['schema']]
            got = [a['name'].lower() for a in node.get('amenityFeature', [])]
            self.assertEqual(got, [w.lower() for w in want], num)
            self.assertTrue(all(a['@type'] == 'LocationFeatureSpecification' and a['value'] is True for a in node.get('amenityFeature', [])))
            self.assertEqual(node.get('acceptsReservations'), True if 'booking' in pf else None, num)
            self.assertEqual(node.get('description'), pf.get('about', {}).get('ru'), num)


class TestMenuPage(unittest.TestCase):
    """/menyu — всё меню текстом из массивов главной (кофейни + Bakery to go)"""

    @classmethod
    def setUpClass(cls):
        cls.html = read('index.html')
        cls.page = read('menyu', 'index.html')
        cls.rows = re.findall(r'<li><span class="n">(.*?)</span>(?:<b class="p">(.*?)</b>)?</li>', cls.page)

    def test_head(self):
        self.assertTrue(self.page.startswith('<!DOCTYPE html>\n<html lang="ru">'))
        head = self.page.split('</head>')[0]
        for tag in ('<meta charset="UTF-8">', 'name="viewport"', '<title>', 'name="description"'):
            self.assertIn(tag, head)
        # JS только аналитика (как на /ugolok, тот же ID, что на главной); меню — текстом, без скриптов
        scripts = re.findall(r'<script>(.*?)</script>', self.page, re.S)
        self.assertEqual(len(scripts), 4)
        self.assertIn(seo.VT_JS, scripts, '11.11: запасной переход между страницами (без view transitions)')
        self.assertEqual(len(re.findall(r'<script\b', self.page)), 4, 'других скриптов на /menyu нет')
        ga = re.search(r"gtag\('config','(G-[A-Z0-9]+)'\)", self.html.split('</head>')[0]).group(1)
        self.assertIn("gtag('config','%s')" % ga, scripts[0])
        self.assertEqual(scripts[1], seo.VT_JS, 'в <head> — сразу за аналитикой')
        self.assertEqual(scripts[2], seo.LANG_JS, '11.11: язык — один выбор на весь сайт, в <head> за переходом')
        self.assertIn('googletagmanager.com/gtag/js?id=%s' % ga, scripts[3])
        self.assertIn("addEventListener('load'", scripts[3])
        self.assertNotRegex(self.page, r'(src|href)="(?!/|https://|#)', 'пути только от корня: /menyu отдаётся без слэша')

    def test_all_items_with_prices(self):
        import html as H
        arrays = menu_arrays(self.html)
        # порядок — как вкладки на главной: MENU_TABS, затем вкладки режима togo
        order = [a for block in (re.search(r'const MENU_TABS = \{([^}]*)\}', self.html).group(1),
                                 re.search(r'togo:\{tabs:\{([^}]*)\}', self.html).group(1))
                 for a in re.findall(r'\w+:(\w+)', block)]
        self.assertEqual(sorted(arrays), sorted(order), 'на /menyu — все массивы меню обоих режимов')
        want = [it for name in order for it in arrays[name]]
        self.assertEqual(len(self.rows), len(want), 'число позиций на /menyu и в массивах')
        for (n, p, old), (cell, price) in zip(want, self.rows):
            self.assertTrue(H.unescape(cell).startswith(n), n)
            if p is None:
                self.assertEqual(price, '', n)
                continue
            digits = re.sub(r'\D', ' ', price.replace('\u00a0', '')).split()
            self.assertEqual(digits, [x.strip() for x in p.split('/')] + ([old] if old else []), n)
            if old:
                self.assertIn('вместо <s>', price, n)

    def test_only_and_sections(self):
        import html as H
        only = re.search(r"\{n:'((?:[^'\\]|\\.)*)'[^{}]*\bonly:\['(\d+)'", self.html)
        self.assertIsNotNone(only, 'в меню нет позиции с only — проверка «только: …» пустая')
        addr = re.search(r"\{n:'%s · [^\n]*addr:'([^']*)'" % only.group(2), self.html).group(1)
        row = next(c for c, _ in self.rows if H.unescape(c).startswith(only.group(1).replace("\\'", "'")))
        self.assertIn('только:', row)
        self.assertIn(addr, row)
        self.assertIn('<h2 id="togo">', self.page)
        self.assertIn('Сервисный сбор 10%', self.page)


class TestRootFiles(unittest.TestCase):
    def test_llms_txt(self):
        txt = read('llms.txt')
        self.assertTrue(txt.startswith('# Del Cappuccino\n\n> '))
        self.assertIn('\n## English\n', txt)
        for addr in re.findall(r"addr:'([^']*)'", re.search(r'const BRANCHES = \[(.*?)\n\];', read('index.html'), re.S).group(1)):
            self.assertIn(addr, txt)
        for url in (SITE, SITE + 'menyu', 'https://delcappuccino.kz/', 'https://instagram.com/'):
            self.assertIn('](' + url, txt)

    def test_robots_allows_ai_bots(self):
        robots = read('robots.txt')
        self.assertNotIn('Disallow', robots)
        groups = [g for g in re.split(r'\n\s*\n', robots) if 'User-agent' in g]
        agents = {}
        for g in groups:
            allow = re.findall(r'^Allow: (\S+)', g, re.M)
            for a in re.findall(r'^User-agent: (\S+)', g, re.M):
                agents[a] = allow
        for bot in ('*', 'GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'ClaudeBot', 'Claude-SearchBot',
                    'Google-Extended', 'Applebot-Extended', 'YandexBot', 'Bingbot'):
            self.assertEqual(agents.get(bot), ['/'], bot)
        self.assertIn('Sitemap: %ssitemap.xml' % SITE, robots)

    def test_indexnow_key_and_payload(self):
        import indexnow  # без сети: только сборка запроса
        keys = [f for f in os.listdir(ROOT) if re.fullmatch(r'[0-9a-f]{32}\.txt', f)]
        self.assertEqual(len(keys), 1)
        self.assertEqual(read(keys[0]).strip(), keys[0][:-4])
        body = indexnow.payload()
        self.assertEqual(body['host'], 'tap.delcappuccino.kz')
        self.assertEqual(body['keyLocation'], SITE + keys[0])
        self.assertEqual(body['urlList'], re.findall(r'<loc>([^<]+)</loc>', read('sitemap.xml')))


if __name__ == '__main__':
    unittest.main()
