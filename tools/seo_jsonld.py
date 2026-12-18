#!/usr/bin/env python3
"""Собирает из данных главной всё, что читают поисковики и ИИ-боты без JavaScript: разметку schema.org (JSON-LD)
в <head> index.html, раздел «Частые вопросы» на главной, страницу меню текстом /menyu, /llms.txt и lastmod в sitemap.xml.

Запуск из корня репозитория после правки меню (массивы MENU_* / TOGO_*), точек (BRANCHES) или tools/faq.json:
    python3 tools/seo_jsonld.py && python3 tools/sw_version.py      # порядок важен: sw_version хэширует index.html
С ключом --check только сравнивает и выходит с кодом 1, если что-то устарело (tests/test_seo.py).

Источники — только сама страница и tools/faq.json, ничего не придумывается:
- JSON-LD: организация Del Cappuccino (sameAs — Instagram, YouTube, Threads из SOCIAL, они же значками на странице, заказ онлайн — OrderAction),
  5 точек из BRANCHES — 01–04 CafeOrCoffeeShop, 05 Bakery; адрес, координаты, телефон и часы — только из BRANCHES
  (город и страна — «5 точек в Алматы» из текста сайта). Юрлиц, ИП и имён людей в разметке нет и быть не должно.
  Меню кофеен с ценами в тенге — по разделам; у позиции с несколькими ценами — Offer на каждый объём из vol,
  если объёмов столько же, сколько цен, иначе AggregateOffer (от и до); позиция с only:[…] (есть не во всех
  кофейнях) — availableAtOrFrom на эти точки. sameAs точки — поле maps в BRANCHES (карточки фирмы в 2ГИС и Яндекс
  Картах, сверенные по адресу, часам и телефону); поисковые ссылки 2GIS (route, …/search/…) — не карточки, их не кладём.
  FAQPage — из tools/faq.json.
- Карточки точек на главной (#loc-grid): та же разметка, что раньше рисовал renderLocations, но в HTML — без JS их видят
  поисковики и ИИ; кнопки (звонок, маршрут, меню, WhatsApp) работают через onclick, перерисовки нет.
- «Частые вопросы» (#faq): <details> без JS, тот же текст, что в FAQPage. В ответах можно {часы}, {адреса}, {точек} —
  подставляются из BRANCHES; {детские}, {намазхана} и ответы «по точкам» ({доставка} {парковка} {wifi} {бронь} {залы}
  {работа} {животные}) — из tools/branch_facts.json (факты владельца 23.10.2026); карточка «Детская зона» на главной
  сверяется с ними. Допустимый HTML в ответах: <a href>, <ul>, <li>.
- Главная в стиле приложения (owner 16.12: app style): hero с видео налива латте, карточка акции «Курица гриль»
  (promo_card), полка «хиты меню» (hits_block — позиции с пометкой «хит» и фото), «о нас», адреса, вопросы, подвал;
  кнопка «Заказать в приложении» пока неактивна (ORDER_ON). Подписи — tools/pages_i18n.json (home у ru/kk/en).
  /kk/ и /en/ собираются по тому же макету, что главная (lang_page); стили — правила <style> главной (токены, шрифт —
  --font-display и --font-body её :root). Подписку не продаём (владелец 16.12) — её плитки нет.
- /menyu (menyu/index.html): всё меню текстом — кофейни (вкладки MENU_TABS) и Bakery to go (вкладки режима togo),
  разделы, объёмы, цены ₸, «только: …», старая цена зачёркнута. Путь не /menu/: там папка данных карточек menu/.
- /llms.txt: короткая справка для ИИ (ru + en) — точки, часы, ссылки; английские названия — из словаря MENU_TR.en.
- На /menyu — Google Analytics как на /ugolok (загрузка после load, ID — константа GA_ID): видно переходы из ИИ.
- Аналитика (блок в <head> всех страниц, включая /ugolok): gtag и единая track() — все события в Google Analytics;
  цели YM_GOALS (18 событий → 13 целей, одна цель на одно действие) ещё и в Яндекс Метрику; на /ugolok trackLinks:false;
  404.html — тот же блок и при загрузке событие page_not_found {path} (цель not_found). Включить Метрику: YM_ID = <номер счётчика> ниже,
  затем python3 tools/seo_jsonld.py && python3 tools/sw_version.py — на всех 9 собираемых страницах (с 404.html и /otzyv) появится ym init (вебвизор,
  карта кликов, ссылки), tag.js грузится после load. Пока YM_ID = None, кода Метрики на страницах нет (тест).
- /otzyv — «Для жалоб и предложений» (11.11.2026): собирает tools/feedback_page.py — филиалы из BRANCHES и новая точка из
  его EXTRA_POINTS (только там), тексты — pages_i18n.json (otzyv); кнопка в подвале /, /kk/, /en/ — над рядом ссылок
  с «Уголком потребителя», событие feedback_open.
- Язык — один выбор на весь сайт (владелец 11.11.2026): скрипт LANG_JS в <head> всех 9 страниц, сразу за блоком аналитики
  и переходом (HEAD_JS), ключ localStorage dc_lang. Выбор — переключатель в шапке, кнопки языка в меню, /ugolok и /otzyv,
  явная метка в адресе и открытие /, /kk/, /en/ (и текстовых меню); следуют — меню, /ugolok, /otzyv, а главные и текстовые
  меню с другим сохранённым языком сразу уходят на свою версию (location.replace). Подробно — у LANG_JS ниже.
- Ближайшая точка — сверху (владелец 11.11.2026): общий файл assets/near.<хэш>.js из tools/near.js (там же подробно) —
  бывшие dist() и запрос геолокации окна выбора филиала плюс сортировка карточек #locations (/, /kk/, /en/) и /otzyv по
  близости; координаты точек — из BRANCHES и feedback_page.EXTRA_POINTS, в страницах — только <script src=… defer>.
- Код — отдельными файлами с хэшем (11.11.2026, запас веса главной и /kk/ без подъёма пределов): код главной (меню, карточка
  блюда, окно филиалов, поиск) — исходник tools/home.js → assets/home.<хэш>.js (данные меню и точек остаются в index.html);
  общий код /, /kk/, /en/ (появление при прокрутке, параллакс, видео hero и акции, загрузка gtag.js после load) — из MOTION_JS,
  VIDEO_JS, GA_LOADER ниже → assets/site.<хэш>.js. В страницах — <script src=… defer>; ранние скрипты <head> (аналитика
  gtag/track, переход, язык, заставка) — встроенные, как были. Старые файлы с хэшем генератор не удаляет — --check их назовёт.
Разбор не по шаблону (позиций меньше, чем {n:'…} в массиве; точка без адреса) — выход с ошибкой, а не тихий пропуск.
lastmod в sitemap.xml: дата последнего коммита страницы, а если в ней есть незакоммиченные правки — сегодня.
Только stdlib.
"""
import datetime, hashlib, html as H, json, os, re, subprocess, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feature_icons  # noqa: E402  значки «Формата»
import feedback_page  # noqa: E402  /otzyv — «Для жалоб и предложений» (11.11.2026): адрес SLUG, новая точка, сборка страницы

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
SITEMAP = os.path.join(ROOT, 'sitemap.xml')
FAQ_JSON = os.path.join(ROOT, 'tools', 'faq.json')
MENU_PAGE = os.path.join(ROOT, 'menyu', 'index.html')
LLMS = os.path.join(ROOT, 'llms.txt')
SITE = 'https://tap.delcappuccino.kz/'
MENU_URL = SITE + 'menyu'
ORDER_URL = 'https://delcappuccino.kz/'      # заказ онлайн и приложение
# превью ссылки в мессенджерах и соцсетях — та же картинка, что у главной (assets/photo_01.jpg, 1200×767)
OG_IMAGE = ('<meta property="og:image" content="%sassets/photo_01.jpg">\n<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="767">\n<meta name="twitter:card" content="summary_large_image">' % SITE)
MENU_ARRAYS = ('MENU_KITCHEN', 'MENU_BAR', 'MENU_DESSERT')
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MARK = '<!-- schema.org: организация, точки из BRANCHES и меню с ценами — tools/seo_jsonld.py, руками не править -->'
BLOCK_RE = re.compile(re.escape(MARK) + r'\n<script type="application/ld\+json">\n(.*?)\n</script>\n', re.S)
FAQ_MARK = '<!-- Частые вопросы: данные tools/faq.json, собирает tools/seo_jsonld.py (тот же текст — FAQPage в JSON-LD), руками не править -->'
FAQ_RE = re.compile(re.escape(FAQ_MARK) + r'\n.*?<!-- /faq -->\n', re.S)
FAQ_BEFORE = '<footer id="contacts">'
I18N_JSON = os.path.join(ROOT, 'tools', 'pages_i18n.json')
FACTS_JSON = os.path.join(ROOT, 'tools', 'branch_facts.json')     # факты по точкам от владельца (23.10.2026)
GA_ID = 'G-D50YPM8RMK'
YM_ID = None   # номер счётчика Яндекс Метрики (число) — пришлёт владелец; пока None, кода Метрики на страницах нет
# событие track() → цель Метрики (ym reachGoal); в Google Analytics уходят все события как есть (план владельца 23.10.2026).
# Одна цель на одно действие: menu_open шлёт само открытие меню (openMenu), поэтому кнопки «Меню» (cta_menu, loc_menu,
# modal_menu) целью не считаются; cta_wa_contact и cta_route только открывают окно выбора филиала — цель ставят modal_wa
# и modal_route (главный, 23.10.2026)
YM_GOALS = {'cta_order': 'order_app', 'cta_book': 'book_open',
            'loc_wa': 'whatsapp', 'modal_wa': 'whatsapp',
            'loc_call': 'call', 'modal_call': 'call',
            'loc_route': 'route', 'modal_route': 'route',
            'menu_open': 'menu_open',
            'menu_card': 'dish_card', 'cta_grill': 'grill_promo', 'cta_instagram': 'instagram',
            'lang_switch': 'lang_switch', 'menu_lang': 'lang_switch', 'faq_open': 'faq_open',
            'cta_ugolok': 'ugolok', 'ugolok_talon': 'ugolok',
            'page_not_found': 'not_found'}     # 404: один раз при загрузке, параметр path — путь без строки запроса
# /otzyv (11.11.2026): feedback_open (кнопка в подвале), feedback_wa и feedback_call {branch:'01'…'05'|'sputnik'} — пока только
# в Google Analytics: в плане целей владельца их нет; нужна цель — одна строка здесь и в PLAN tests/test_analytics.py
NOT_FOUND_JS = "track('page_not_found',{path:location.pathname})"

AN_MARK = '<!-- аналитика: Google Analytics и цели Яндекс Метрики — собирает tools/seo_jsonld.py, руками не править -->'
AN_RE = re.compile(r'<!-- аналитика: Google Analytics[^\n]*-->\n.*?<!-- /аналитика -->\n(?:<!-- переход между страницами[^\n]*-->\n<script>.*?</script>\n)?'
                   r'(?:<script>var dcLang;.*?</script>\n)?', re.S)
# Переход между страницами (владелец 11.11) там, где браузер не умеет view transitions между документами (Firefox и старые):
# новая страница проявляется (класс vt-in), клик по ссылке на другую страницу сайта — страница гаснет 160 мс (vt-out),
# потом переход; не трогаем: #метки, target, Ctrl/⌘/Shift/Alt, среднюю кнопку, download, tel:/wa.me (другой origin),
# ссылки, чьё нажатие уже обработано (preventDefault); «Назад» из bfcache — снять vt-out; запас — вернуть страницу через 3 с;
# reduced-motion — ничего. Где есть CSSViewTransitionRule — работает @view-transition, скрипт выходит сразу
VT_JS = ("(function(){var d=document.documentElement;if('CSSViewTransitionRule'in window||matchMedia('(prefers-reduced-motion: reduce)').matches)return;"
         "d.classList.add('vt-in');addEventListener('pageshow',function(e){if(e.persisted)d.classList.remove('vt-out')});"
         "addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||e.defaultPrevented||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey"
         "||a.target||a.hasAttribute('download')||a.origin!==location.origin||a.pathname===location.pathname)return;"
         "e.preventDefault();d.classList.add('vt-out');setTimeout(function(){location.href=a.href},160);setTimeout(function(){d.classList.remove('vt-out')},3000)})})();")
VT_HEAD = '<!-- переход между страницами без view transitions — собирает tools/seo_jsonld.py -->\n<script>' + VT_JS + '</script>\n'
# Язык — один выбор на весь сайт (владелец 11.11: «если выбран в одном любом месте язык, то он автоматически везде меняется»).
# Ключ localStorage dc_lang = ru | kk | en; чтение и запись — в try (нет хранилища — всё по-старому, по умолчанию). Скрипт —
# в <head> всех 9 страниц сразу за переходом (LANG_HEAD), до заставки и до скриптов страницы:
# - глобальные dcLang (текущий выбор или undefined) и dcSave(l) — запомнить выбор; ими пользуются меню главной, /ugolok, /otzyv;
# - явная метка языка в адресе (#kk, #menu-kk, #menu-togo-en, #menu-grill-kk; /otzyv/#en) важнее хранилища и сама становится
#   выбором; #menu без языка — меню на сохранённом языке, страницу не трогаем; the dish link of the hits on /kk/ and /en/
#   (#menu-kk/<name>[/<section>], owner 16.12: app style) is a language mark too;
# - страница с версиями по языкам (есть <link rel=alternate hreflang>: /, /kk/, /en/ и три текстовых меню): открыли без выбора
#   или на выбранном языке — это выбор, запомнить <html lang>; выбран другой — сразу location.replace на версию этого языка
#   (путь из <link hreflang> без домена SITE, с ?query и #меткой), страница скрыта (html[hidden]) — без вспышки, без анимации ухода и без
#   заставки; на тот же путь не переходим (офлайн service worker отдаёт главную вместо /kk/ — цикла нет);
# - клик по ссылке с hreflang (переключатель языка в шапке главных и текстовых меню) — выбор до перехода, иначе / вернул бы
#   на /kk/. У поисковых роботов и новых посетителей хранилище пустое — для них ничего не меняется.
LANG_JS = (r"var dcLang;function dcSave(l){dcLang=l;try{localStorage.setItem('dc_lang',l)}catch(e){}}"
           r"(function(){var d=document.documentElement,o=location,m=/^#(menu(-togo|-grill)?-?)?(kk|ru|en)?(\/|$)/.exec(o.hash),a;"
           r"addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[hreflang]');a&&dcSave(a.hreflang)});"
           r"try{dcLang=/^(kk|ru|en)$/.exec(localStorage.getItem('dc_lang'))[1]}catch(e){}"
           r"if(m)m[3]&&dcSave(m[3]);else if(document.querySelector('link[hreflang]'))if(!dcLang||dcLang==d.lang)dcSave(d.lang);"
           r"else try{a=document.querySelector('link[hreflang='+dcLang+']').href.replace('%s','');"
           r"a!=o.pathname&&(d.hidden=1,o.replace(a+o.search+o.hash))}catch(e){}})();") % SITE[:-1]
LANG_HEAD = '<script>' + LANG_JS + '</script>\n'
HEAD_JS = VT_HEAD + LANG_HEAD       # за блоком аналитики на всех страницах: переход между страницами и язык
GA_LINE_RE = re.compile(r"<script>window\.dataLayer=window\.dataLayer\|\|\[\];function gtag\(\)\{dataLayer\.push\(arguments\)\}"
                        r"gtag\('js',new Date\(\)\);gtag\('config','G-[A-Z0-9]+'\);(?:function track\(n,p\)\{[^<]*\})?</script>\n")
UGOLOK = os.path.join(ROOT, 'ugolok', 'index.html')
NOT_FOUND = os.path.join(ROOT, '404.html')
FACT_TOPICS = ('tags', 'about', 'delivery', 'parking', 'wifi', 'booking', 'halls', 'business', 'pets')
KK_REVIEW = os.path.join(ROOT, 'menu', 'kk_review.md')
LANGS = ('ru', 'kk', 'en')
HOME = {'ru': SITE, 'kk': SITE + 'kk/', 'en': SITE + 'en/'}
MENU = {'ru': MENU_URL, 'kk': SITE + 'kk/menyu', 'en': SITE + 'en/menu'}
MENU_HASH = {'ru': '#menu', 'kk': '#menu-kk', 'en': '#menu-en'}      # глубокие ссылки: меню главной сразу на этом языке
GRILL_HASH = '#menu-grill'      # + '-kk' / '-en': меню главной сразу на «Блюда на гриле» (плитка «Курицы гриль» на /kk/ и /en/)
LOCALE = {'ru': 'ru_RU', 'kk': 'kk_KZ', 'en': 'en_GB'}       # английский — британское написание (flavour, favourite)
HREF_MARK = '<!-- hreflang: версии главной на ru/kk/en — tools/seo_jsonld.py -->'
HREF_RE = re.compile(re.escape(HREF_MARK) + r'\n.*?<!-- /hreflang -->\n', re.S)
PAGES = {SITE: 'index.html', SITE + 'ugolok': 'ugolok/index.html', MENU_URL: 'menyu/index.html',
         HOME['kk']: 'kk/index.html', HOME['en']: 'en/index.html', MENU['kk']: 'kk/menyu/index.html', MENU['en']: 'en/menu/index.html',
         SITE + feedback_page.SLUG: feedback_page.SLUG + '/index.html'}       # /otzyv — как /ugolok: canonical без слэша


def js_array(html, name):
    """Текст литерала const NAME = [ … ]; (до парной скобки)"""
    i = html.index('const %s = [' % name) + len('const %s = ' % name)
    depth, j = 0, i
    while True:
        depth += (html[j] == '[') - (html[j] == ']')
        j += 1
        if not depth:
            return html[i:j]


def unq(s):
    return s.replace("\\'", "'")


def field(obj, key):
    m = re.search(r"\b%s:'((?:[^'\\]|\\.)*)'" % key, obj)
    return unq(m.group(1)) if m else None


def num_or_str(obj, key):
    m = re.search(r"\b%s:(?:'([^']*)'|(\d+))" % key, obj)
    return (m.group(1) or m.group(2)) if m else None


def str_list(obj, key):
    m = re.search(r"\b%s:\[([^\]]*)\]" % key, obj)
    return re.findall(r"'([^']*)'", m.group(1)) if m else []


def branches(html):
    out, src = [], js_array(html, 'BRANCHES')
    for m in re.finditer(r"\{n:'(?:[^'\\]|\\.)*'[^\n]*\}", src):
        b = m.group(0)
        geo = re.search(r"geo:\[([-\d.]+),\s*([-\d.]+)\]", b)
        out.append({'n': field(b, 'n'), 'addr': field(b, 'addr'), 'phone': field(b, 'phone'), 'hours': field(b, 'hours'),
                    'menu': field(b, 'menu'), 'route': field(b, 'route'), 'note': field(b, 'note'), 'wa': field(b, 'wa'),
                    'maps': [u for u in (field(b, 'gis'), field(b, 'yandex')) if u],
                    'geo': (float(geo.group(1)), float(geo.group(2))) if geo else None})
    if len(out) != src.count("{n:'") or not all(b['geo'] and b['addr'] and b['phone'] for b in out):
        sys.exit('seo_jsonld: BRANCHES разобран не целиком (точка в несколько строк или без geo/addr/phone) — допишите разбор')
    return out


def sections(html, name):
    """[{t, p, badge, note, items:[{n, p, old, vol, note, m, only}]}] массива меню; p — число или строка «1400/1500»,
    only — номера точек, где позиция есть (['04', '02']), m — пометки (['new', 'hit'])"""
    s, out, found = js_array(html, name), [], 0
    for m in re.finditer(r"\{t:'((?:[^'\\]|\\.)*)'([^\[\]]*?)items:\[", s):
        head, i, depth, j = m.group(2), m.end(), 1, m.end()
        while depth:
            depth += (s[j] == '[') - (s[j] == ']')
            j += 1
        items = [{'n': unq(im.group(1)), 'p': num_or_str(im.group(2), 'p'), 'old': num_or_str(im.group(2), 'old'),
                  'vol': field(im.group(2), 'vol'), 'note': field(im.group(2), 'note'),
                  'm': str_list(im.group(2), 'm'), 'only': str_list(im.group(2), 'only')}
                 for im in re.finditer(r"\{n:'((?:[^'\\]|\\.)*)'([^{}]*)\}", s[i:j - 1])]
        found += len(items)
        out.append({'t': unq(m.group(1)), 'p': num_or_str(head, 'p'), 'badge': field(head, 'badge'),
                    'note': field(head, 'note'), 'items': items})
    if found != s.count("{n:'"):
        sys.exit('seo_jsonld: в %s разобрано %d позиций из %d — раздел или позиция не по шаблону, допишите разбор'
                 % (name, found, s.count("{n:'")))
    return out


def menu_sections(html):
    """[(раздел, [(название, p, vol, only)])] меню кофеен для JSON-LD: MENU_KITCHEN / MENU_BAR / MENU_DESSERT"""
    return [(s['t'], [(it['n'], it['p'], it['vol'], it['only']) for it in s['items']])
            for name in MENU_ARRAYS for s in sections(html, name)]


def obj_block(html, start, stop):
    i = html.index(start)
    return html[i:html.index(stop, i)]


def ui_ru(html):
    return ui_dict(html, 'ru')


def tr_en(html):
    return tr_dict(html, 'en')


def mode_tabs(html):
    """{'cafe': [(вкладка, массив)], 'togo': [...]} — как в MENU_TABS и MENU_MODES.togo"""
    cafe = re.search(r'const MENU_TABS = \{([^}]*)\}', html).group(1)
    togo = re.search(r'togo:\{tabs:\{([^}]*)\}', html).group(1)
    return {'cafe': re.findall(r'(\w+):(\w+)', cafe), 'togo': re.findall(r'(\w+):(\w+)', togo)}


def mark_names(html, c=None):
    """пометка → слово из легенды: new → «новинка» / «жаңа» / «new item» (MK + LEGEND, переводы — MENU_TR)"""
    mk = dict(re.findall(r"(\w+):'<[^>]*>([^<]*)</[^>]*>'", obj_block(html, 'const MK = {', '};')))
    entries = re.findall(r"'(\S+ — [^']*)'", obj_block(html, 'const LEGEND = {', '};'))
    legend = dict(T(c, x).split(' — ', 1) if c else x.split(' — ', 1) for x in entries)
    return {k: legend[sym] for k, sym in mk.items() if sym in legend}


# ── точки: подписи и часы ──

def place(b):
    """«ЖК Вавилон (Розыбакиева, 247/8)» — как всплывашка «Только:» в меню (branchLabel)"""
    return '%s (%s)' % (re.sub(r'^\d+\s*·\s*', '', b['n']), b['addr'])


def hours_ru(h):
    return 'круглосуточно (24/7)' if h == '24/7' else h


def plural(n, one, few, many):
    n10, n100 = n % 10, n % 100
    return one if n10 == 1 and n100 != 11 else few if 2 <= n10 <= 4 and not 12 <= n100 <= 14 else many


def hours_text(bs):
    """(«4 кофейни работают круглосуточно, 24/7: …», [«Bakery to go · ЖК Rams City (Жандосова, 94/12) — ежедневно 07:00–22:00»])"""
    cafes = [b for b in bs if b['hours'] == '24/7']
    first = '%d %s %s круглосуточно, 24/7: %s' % (len(cafes), plural(len(cafes), 'кофейня', 'кофейни', 'кофеен'),
                                                  'работает' if len(cafes) == 1 else 'работают', ', '.join(place(b) for b in cafes))
    return first, ['%s — %s' % (place(b), b['hours']) for b in bs if b['hours'] != '24/7']


def facts():
    with open(FACTS_JSON, encoding='utf-8') as f:
        return json.load(f)


def point_facts(html):
    """{номер точки: факты} из tools/branch_facts.json — с проверкой, что номера есть в BRANCHES, а метки — в labels"""
    data, nums = facts(), [re.match(r'\d+', b['n']).group(0) for b in branches(html)]
    for num, pf in data['points'].items():
        if num not in nums:
            sys.exit('seo_jsonld: в branch_facts.json точка %s, а в BRANCHES такой нет' % num)
        unknown = [t for t in pf.get('tags', []) if t not in data['labels']]
        if unknown:
            sys.exit('seo_jsonld: у точки %s в branch_facts.json нет подписи для меток %s (labels)' % (num, ', '.join(unknown)))
        bad = [k for k in pf if k not in FACT_TOPICS]          # опечатка в теме («parkng») иначе молча выкинет факт с сайта
        if bad:
            sys.exit('seo_jsonld: у точки %s в branch_facts.json неизвестные поля %s — есть: %s' % (num, ', '.join(bad), ', '.join(FACT_TOPICS)))
        for k, v in pf.items():
            if isinstance(v, dict) and set(v) != set(LANGS):
                sys.exit('seo_jsonld: точка %s, %s — нужны ru, kk и en (есть: %s)' % (num, k, ', '.join(sorted(v))))
    for key, lab in data['labels'].items():
        if set(lab) != set(LANGS) | {'schema'}:
            sys.exit('seo_jsonld: метка %s в branch_facts.json — нужны ru, kk, en и schema' % key)
    return {n: data['points'].get(n, {}) for n in nums}


def bnum(b):
    return re.match(r'\d+', b['n']).group(0)


def tag_labels(html, b, lang):
    """короткая строка удобств точки: «детская зона · VIP-залы · Wi-Fi · парковка»"""
    labels = facts()['labels']
    return [labels[t][lang] for t in point_facts(html)[bnum(b)].get('tags', [])]


def topic_list(html, c, topic):
    """ответ «по точкам»: <ul><li>ЖК Вавилон (Розыбакиева, 247/8): через все агрегаторы доставки</li>…</ul>"""
    e = lambda s: H.escape(s, quote=False)
    pf = point_facts(html)
    rows = ['<li>%s: %s</li>' % (e(place_l(c, b)), e(pf[bnum(b)][topic][c['lang']])) for b in branches(html) if topic in pf[bnum(b)]]
    return '<ul>' + ''.join(rows) + '</ul>'


def tag_places(html, tag):
    """точки с меткой (детская зона, намазхана) — короткие названия из BRANCHES"""
    pf = point_facts(html)
    return [b for b in branches(html) if tag in pf[bnum(b)].get('tags', [])]


def kids_places(html):
    """где детская зона — из tools/branch_facts.json (метка kids); карточка «Детская зона» в «Формате» главной должна
    говорить то же самое, иначе выход с ошибкой (владелец 23.10: детская только в ЖК Вавилон, в Комфорт Сити её нет)"""
    places = [short(b) for b in tag_places(html, 'kids')]
    m = re.search(r'<h3>Детская зона</h3><p>Игровая зона в ([^<]+?)\.</p>', html)
    if not m or re.split(r',\s*|\s+и\s+', m.group(1)) != places:
        sys.exit('seo_jsonld: карточка «Детская зона» в «Формате» главной (%s) расходится с tools/branch_facts.json (%s)'
                 % (m.group(1) if m else 'не найдена', ', '.join(places)))
    return places


def and_join(xs, conj='и'):
    return xs[0] if len(xs) == 1 else '%s %s %s' % (', '.join(xs[:-1]), conj, xs[-1])


def faq_vars(html, lang='ru'):
    """подстановки в тексты: {часы} {адреса} {точек} {детские} {кофеен} {точек_n} {часы_togo} — из BRANCHES и главной"""
    e = lambda s: H.escape(s, quote=False)
    bs = branches(html)
    cafes, rest = [b for b in bs if b['hours'] == '24/7'], [b for b in bs if b['hours'] != '24/7']
    togo_h = [m.group(0) for m in (re.search(r'\d\d:\d\d\s*[–-]\s*\d\d:\d\d', b['hours']) for b in rest) if m]
    v = {'кофеен': str(len(cafes)), 'точек_n': str(len(bs)), 'часы_togo': togo_h[0] if togo_h else ''}
    c0 = lang_ctx(html, lang)
    # ответы «по точкам» из tools/branch_facts.json: {доставка} {парковка} {wifi} {бронь} {залы} {работа} {животные} {намазхана}
    for key, topic in (('доставка', 'delivery'), ('парковка', 'parking'), ('wifi', 'wifi'), ('бронь', 'booking'),
                       ('залы', 'halls'), ('работа', 'business'), ('животные', 'pets')):
        v[key] = topic_list(html, c0, topic)
    v['намазхана'] = e(and_join([place_l(c0, b) for b in tag_places(html, 'namaz')],
                                'и' if lang == 'ru' else c0['d']['phrases']['and']))
    if lang == 'ru':
        first, rest_t = hours_text(bs)
        v.update({'часы': ' '.join(e(x) + '.' for x in [first] + rest_t),
                  'детские': e(and_join(kids_places(html))),
                  'адреса': '<ul>' + ''.join('<li>%s — %s</li>' % (e(place(b)), e(hours_ru(b['hours']))) for b in bs) + '</ul>',
                  'точек': '%d %s' % (len(bs), plural(len(bs), 'точка', 'точки', 'точек'))})
        return v
    c = lang_ctx(html, lang)
    ph, kids = c['d']['phrases'], kids_places(html)
    need(c, kids)
    v.update({'часы': e(ph['cafes'].format(n=len(cafes), list=', '.join(place_l(c, b) for b in cafes)))
                      + ''.join(' %s.' % e('%s — %s' % (place_l(c, b), hours_l(c, b['hours']))) for b in rest),
              'детские': e(and_join([T(c, k) for k in kids], ph['and'])),
              'адреса': '<ul>' + ''.join('<li>%s — %s</li>' % (e(place_l(c, b)), e(hours_l(c, b['hours']))) for b in bs) + '</ul>',
              'точек': e(ph['points'].format(n=len(bs)))})
    return v


def faq(html, lang='ru'):
    """[(вопрос, ответ-HTML)] — русские из tools/faq.json, казахские и английские из tools/pages_i18n.json (те же вопросы)"""
    with open(FAQ_JSON, encoding='utf-8') as f:
        data = json.load(f)
    if lang != 'ru':
        ru_n, data = len(data), i18n()[lang]['faq']
        if len(data) != ru_n:
            sys.exit('seo_jsonld: в pages_i18n.json %s.faq %d вопросов, а в tools/faq.json %d — переведите те же вопросы' % (lang, len(data), ru_n))
    v = faq_vars(html, lang)
    out = []
    for e in data:
        a = fill(e['a'], v, 'FAQ %s: %s' % (lang, e['q']))
        bad = re.sub(r'</?(a|ul|li)\b[^>]*>', '', a)
        if '<' in bad:
            sys.exit('seo_jsonld: в ответе FAQ «%s» недопустимый тег (можно <a href>, <ul>, <li>)' % e['q'])
        out.append((e['q'], a))
    return out


FAQ_SHOWN = 5        # видно сразу; остальные — под «все вопросы» (владелец 31.10: длинный список не раскрывать целиком)


def faq_block(items, head=None):
    """раздел «Частые вопросы» (owner 16.12: app style): строки-аккордеон на surface — первые FAQ_SHOWN видны, остальные
    в <details class="faq-all"> «все вопросы» (его раскрытие — событие faq_list). Каждый вопрос — свой <details>, без JS,
    тексты в HTML (тот же текст — FAQPage в JSON-LD). Ссылка на меню текстом — под списком.
    head — (заголовок, строка со ссылкой, «все вопросы») для /kk/ и /en/"""
    h2, p, more = head or ('Частые <span>вопросы</span>', 'Всё меню с ценами текстом — <a href="/menyu">на отдельной странице</a>.',
                           i18n()['ru']['home']['faq_all'])
    rows = ['    <details ontoggle="if(this.open)track(\'faq_open\',{q:%d})"><summary>%s</summary><div class="faq-a">%s</div></details>'
            % (i + 1, H.escape(q, quote=False), a) for i, (q, a) in enumerate(items)]
    return (('' if head else FAQ_MARK + '\n') + '<section class="faq sec shell" id="faq">\n  <h2>%s</h2>\n  <div class="faq-list">\n' % h2
            + '\n'.join(rows[:FAQ_SHOWN]) + '\n    <details class="faq-all" ontoggle="if(this.open)track(\'faq_list\')"><summary>%s</summary>'
            '<div class="faq-list">\n' % H.escape(more, quote=False) + '\n'.join(rows[FAQ_SHOWN:]) + '\n    </div></details>\n  </div>\n'
            '  <p class="faq-more">%s</p>\n</section>\n' % p + ('' if head else '<!-- /faq -->\n'))


def ui_dict(html, lang):
    """MENU_UI[lang]: подписи вкладок, сервисный сбор, аллергия, «Только:»"""
    i = html.index('  %s:{to_togo' % lang)
    ends = [j for j in (html.find(x, i + 1) for x in ('\n  ru:{', '\n  kk:{', '\n  en:{', '\n};')) if j > 0]
    return {k: unq(v) for k, v in re.findall(r"(\w+):'((?:[^'\\]|\\.)*)'", html[i:min(ends)])}


def tr_dict(html, lang):
    """MENU_TR[lang]: русская строка → перевод (названия, адреса, разделы, позиции, легенда)"""
    return {unq(a): unq(b) for a, b in re.findall(r"'((?:[^'\\]|\\.)*)':'((?:[^'\\]|\\.)*)'",
                                                   obj_block(html, '\n %s:{' % lang, '\n },'))}


def i18n():
    with open(I18N_JSON, encoding='utf-8') as f:
        return json.load(f)


def lang_ctx(html, lang):
    """всё, что нужно странице на языке lang: тексты из pages_i18n.json, словари MENU_TR и MENU_UI"""
    return {'lang': lang, 'd': i18n()[lang], 'tr': {} if lang == 'ru' else tr_dict(html, lang), 'ui': ui_dict(html, lang)}


def tr_units(s, lang):
    """как trUnits на странице: единицы в объёмах, которых нет в словаре"""
    if lang == 'en':
        s = re.sub(r'(\d) шт', r'\1 pcs', re.sub(r'\b1 шт', '1 pc', re.sub(r'(\d) л(?![а-яё])', r'\1 L',
                   re.sub(r'(\d) гр', r'\1 g', s.replace('мл', 'ml')))))
    elif lang == 'kk':
        s = re.sub(r'(\d) шт', r'\1 дана', re.sub(r'(\d) гр', r'\1 г', s))
    return s


def T(c, s):
    """как T() на странице: перевод из MENU_TR, иначе — единицы; по-русски — как есть"""
    if c['lang'] == 'ru' or not s:
        return s
    return c['tr'][s] if s in c['tr'] else tr_units(str(s), c['lang'])


def need(c, words):
    """факты (точки, адреса) без перевода не выводим по-русски молча — пусть допишут словарь"""
    missing = [w for w in words if c['lang'] != 'ru' and w not in c['tr']]
    if missing:
        sys.exit('seo_jsonld: нет перевода в MENU_TR.%s для %s — допишите словарь' % (c['lang'], ', '.join(missing)))


def short(b):
    return re.sub(r'^\d+\s*·\s*', '', b['n'])


def place_l(c, b):
    need(c, [short(b), b['addr']])
    return '%s (%s)' % (T(c, short(b)), T(c, b['addr']))


def hours_l(c, h):
    """часы в тексте: «круглосуточно (24/7)» / «тәулік бойы (24/7)» / «open 24/7»; «ежедневно» → «күн сайын» / «daily»"""
    ph = c['d']['phrases']
    return ph['hours_24'] if h == '24/7' else h.replace('ежедневно', ph['daily'])


def hours_card(c, h):
    """часы на карточке точки — как на русской: «24/7», «ежедневно 07:00–22:00» → «daily 07:00–22:00»"""
    return h if h == '24/7' else h.replace('ежедневно', c['d']['phrases']['daily'])


def fill(text, v, where):
    """{подстановка} → значение; неизвестная — выход с ошибкой, а не текст с фигурными скобками на сайте"""
    unknown = set(re.findall(r'\{(\w+)\}', text)) - set(v)
    if unknown:
        sys.exit('seo_jsonld: в «%s» неизвестная подстановка {%s} — есть: %s' % (where, ', '.join(sorted(unknown)), ', '.join(sorted(v))))
    return re.sub(r'\{(\w+)\}', lambda m: v[m.group(1)], text)


# ── JSON-LD ──

def offers(p, vol, only=()):
    """only — позиция есть не во всех кофейнях: availableAtOrFrom со ссылками на эти точки"""
    at = {'availableAtOrFrom': [{'@id': SITE + '#branch-' + n} for n in only]} if only else {}
    prices = [int(x.strip()) for x in str(p).split('/')]
    if len(prices) == 1:
        return dict({'@type': 'Offer', 'price': prices[0], 'priceCurrency': 'KZT'}, **at)
    sizes = [x.strip() for x in (vol or '').split('/')]
    unit = re.match(r'[\d.,]+\s*(.*)$', sizes[-1]) if len(sizes) == len(prices) else None
    if unit and all(re.fullmatch(r'[\d.,]+', x) for x in sizes[:-1]):
        names = [x + (' ' + unit.group(1) if unit.group(1) else '') for x in sizes[:-1]] + [sizes[-1]]
        return [dict({'@type': 'Offer', 'name': n, 'price': pr, 'priceCurrency': 'KZT'}, **at) for n, pr in zip(names, prices)]
    return dict({'@type': 'AggregateOffer', 'lowPrice': min(prices), 'highPrice': max(prices), 'offerCount': len(prices),
                 'priceCurrency': 'KZT'}, **at)


def hours_spec(hours):
    if hours == '24/7':
        opens, closes = '00:00', '23:59'
    else:
        m = re.fullmatch(r'ежедневно (\d\d:\d\d)\s*[–-]\s*(\d\d:\d\d)', hours or '')
        if not m:
            sys.exit('seo_jsonld: не понимаю часы точки %r — допишите разбор, не угадывайте' % hours)
        opens, closes = m.groups()
    return {'@type': 'OpeningHoursSpecification', 'dayOfWeek': DAYS, 'opens': opens, 'closes': closes}


def branch_name(b):
    """«01 · ЖК Вавилон» → «Del Cappuccino · ЖК Вавилон»; точка с названием «Del Cappuccino» — по адресу"""
    rest = re.sub(r'^\d+\s*·\s*', '', b['n'])
    return 'Del Cappuccino · ' + (b['addr'] if rest == 'Del Cappuccino' else rest)


def instagram(html):
    return sorted(set(re.findall(r'href="(https://(?:www\.)?instagram\.com/[^"?#]+)"', html)))


def graph(html):
    org = {'@type': 'Organization', '@id': SITE + '#org', 'name': 'Del Cappuccino', 'url': SITE,
           'logo': SITE + 'assets/icon-192.png', 'sameAs': [u for _, _, u, _ in SOCIAL],
           'potentialAction': {'@type': 'OrderAction', 'target': ORDER_URL}}
    nodes = [org]
    for b in branches(html):
        num = re.match(r'\d+', b['n']).group(0)
        togo = b['menu'] == 'togo'
        node = {'@type': 'Bakery' if togo else 'CafeOrCoffeeShop', '@id': SITE + '#branch-' + num, 'name': branch_name(b),
                'url': SITE, 'telephone': b['phone'],
                'address': {'@type': 'PostalAddress', 'streetAddress': b['addr'], 'addressLocality': 'Алматы',
                            'addressCountry': 'KZ'},
                'geo': {'@type': 'GeoCoordinates', 'latitude': b['geo'][0], 'longitude': b['geo'][1]},
                'openingHoursSpecification': hours_spec(b['hours']),
                'hasMenu': SITE + '#menu-togo' if togo else {'@id': SITE + '#menu'},
                'parentOrganization': {'@id': SITE + '#org'}}
        if b['maps']:
            node['sameAs'] = b['maps']
        pf, labels = point_facts(html)[num], facts()['labels']
        amen = [labels[t]['ru'] for t in pf.get('tags', []) if labels[t]['schema']]
        if amen:
            node['amenityFeature'] = [{'@type': 'LocationFeatureSpecification', 'name': x[:1].upper() + x[1:], 'value': True} for x in amen]
        if 'about' in pf:
            node['description'] = pf['about']['ru']
        if 'booking' in pf:
            node['acceptsReservations'] = True
        nodes.append(node)
    nodes.append({'@type': 'Menu', '@id': SITE + '#menu', 'url': SITE + '#menu', 'name': 'Меню кофеен Del Cappuccino',
                  'inLanguage': 'ru',
                  'hasMenuSection': [{'@type': 'MenuSection', 'name': t,
                                      'hasMenuItem': [dict({'@type': 'MenuItem', 'name': n},
                                                           **({'offers': offers(p, vol, only)} if p else {}))
                                                      for n, p, vol, only in items]}
                                     for t, items in menu_sections(html)]})
    nodes.append({'@type': 'FAQPage', '@id': SITE + '#faq', 'inLanguage': 'ru',
                  'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                                 for q, a in faq(html)]})
    return {'@context': 'https://schema.org', '@graph': nodes}


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def render(data):
    """Компактный JSON, но строка на узел, раздел и позицию меню — чтобы смена цены была видна в diff одной строкой"""
    parts = []
    for node in data['@graph']:
        if node['@type'] != 'Menu':
            parts.append(dumps(node))
            continue
        head = dict(node)
        secs = head.pop('hasMenuSection')
        body = []
        for s in secs:
            sec = dict(s)
            items = sec.pop('hasMenuItem')
            body.append(dumps(sec)[:-1] + ',"hasMenuItem":[\n' + ',\n'.join(dumps(i) for i in items) + ']}')
        parts.append(dumps(head)[:-1] + ',"hasMenuSection":[\n' + ',\n'.join(body) + ']}')
    text = '{"@context":"https://schema.org","@graph":[\n' + ',\n'.join(parts) + '\n]}'
    assert json.loads(text) == data
    return text.replace('</', '<\\/')


def block(html):
    return MARK + '\n<script type="application/ld+json">\n' + render(graph(html)) + '\n</script>\n'


# ── /menyu: меню текстом ──

def fmt_p(p):
    """«1400/1500» → «1 400 / 1 500» (неразрывный пробел в тысячах, как fmtP на странице)"""
    return ' / '.join('{:,}'.format(int(x.strip())).replace(',', '\u00a0') for x in str(p).split('/'))


def tokens_css(html):
    """:root главной (токены v5, шрифты) без комментариев — текстовые меню на тех же токенах"""
    css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>') + 7:html.index('</style>')], flags=re.S)
    return re.sub(r'\s*\n\s*', '', re.search(r':root\{.*?\}', css, re.S).group(0))


def btn_css(html, sel, light=''):
    """слои плоских кнопок главной (:where(…) — заливка тона, нажатие, наведение) для своих селекторов sel;
    light — селекторы светлого тона (тело правила тона светлых кнопок главной). Один источник вида — правила главной"""
    css = re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', html[html.index('<style>') + 7:html.index('</style>')], flags=re.S))
    w = ':where(%s)' % sel
    rules = [w + '{' + re.search(r':where\([^)]*\)\{(--tone-bg[^}]*)\}', css).group(1) + '}',
             w + ':active{' + re.search(r':where\([^)]*\):active\{([^}]*)\}', css).group(1) + '}',
             '@media(hover:hover){%s:hover{%s}}' % (w, re.search(r':where\([^)]*\):hover\{([^}]*)\}', css).group(1))]
    if light:
        rules.append(light + '{' + re.search(r'(?:^|\})\.btn\.secondary,[^{]*\{([^}]*)\}', css).group(1) + '}')
    return '\n'.join(rules)


def rule_css(html, sel, as_sel=None):
    """правило главной с селектором sel как есть (тело без комментариев), под своим селектором as_sel — базовые классы
    в текстовых меню из того же источника, что btn_css"""
    css = re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', html[html.index('<style>') + 7:html.index('</style>')], flags=re.S))
    return '%s{%s}' % (as_sel or sel, re.search(r'(?:^|\})%s\{([^}]*)\}' % re.escape(sel), css).group(1))


def social_sprite():
    """спрайт только со значками соцсетей — для текстовых меню (вся страница без JS и фото)"""
    syms = re.findall(r'<symbol id="i-(?:ig|yt|th)".*?</symbol>', ICONS)
    return '<svg class="icons" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">%s</svg>' % ''.join(syms)


def menu_social():
    return ''.join('<a href="%s" target="_blank" rel="noopener" onclick="track(\'cta_instagram\',{net:\'%s\',src:\'menu_page\'})" '
                   'aria-label="%s" title="%s"><svg aria-hidden="true" focusable="false"><use href="#i-%s"/></svg></a>'
                   % (url, key, name, name, ic) for key, name, url, ic in SOCIAL)


def menu_lang_switch(lang):
    return ''.join('<a href="%s" lang="%s"%s>%s</a>' % (MENU[l][len(SITE) - 1:], l, ' aria-current="page"' if l == lang else
                                                      ' hreflang="%s" onclick="track(\'lang_switch\',{lang:\'%s\',src:\'menu_page\'})"' % (l, l),
                                                      {'ru': 'РУС', 'kk': 'ҚАЗ', 'en': 'ENG'}[l]) for l in LANGS)


# вкус вкладки меню (owner 16.12: app style), как в оверлее главной (tools/home.js fl): бар — coffee, полуфабрикаты — base
MENU_FL = {'kitchen': 'kitchen', 'bar': 'coffee', 'dessert': 'dessert', 'frozen': 'base'}


def menu_page(html, lang='ru'):
    """/menyu, /kk/menyu, /en/menu — всё меню текстом: кофейни (вкладки MENU_TABS) и Bakery to go (вкладки togo)"""
    e = lambda s: H.escape(s, quote=False)
    c = lang_ctx(html, lang)
    ui, ui0, marks, bs, mp = c['ui'], ui_ru(html), mark_names(html, c if lang != 'ru' else None), branches(html), c['d']['menu_page']
    by_num = {re.match(r'\d+', b['n']).group(0): b for b in bs}
    fonts = font_faces(html)                  # шрифты главной: --font-display (заголовки) и --font-body (текст)
    allergy = re.sub(r'\s*<br>\s*', ' ', ui['allergy']).rstrip('.') + '.'
    tt = lambda s: T(c, s)
    home = '/' if lang == 'ru' else '/%s/' % lang
    menu_link = '/' + MENU_HASH[lang]

    def items_html(items):
        rows = []
        for it in items:
            extra = ''.join(' <small>%s</small>' % e(tt(x)) for x in [it['vol']] if x)
            words = [marks[k] for k in it['m'] if k in marks]
            if words:
                extra += ' <i>· %s</i>' % e(', '.join(words))
            if it['only']:
                extra += ' <em>· %s %s</em>' % (e(ui['only'].lower()), e(', '.join(place_l(c, by_num[n]) for n in it['only'])))
            if it['note']:
                extra += ' <small>· %s</small>' % e(tt(it['note']))
            price = ''
            if it['p']:
                # старая цена словами («вместо»), а не только <s>: бот, вырезающий теги, иначе прочтёт «6 000 3 990 ₸»
                price = '<b class="p">%s\u00a0₸%s</b>' % (fmt_p(it['p']), ' <small>%s</small>' % mp['instead'].format(old='<s>%s</s>' % fmt_p(it['old'])) if it['old'] else '')
            rows.append('<li><span class="n">%s%s</span>%s</li>' % (e(tt(it['n'])), extra, price))
        return '<ul>\n' + '\n'.join(rows) + '\n</ul>'

    def tab_html(mode, tab, arr):
        out = ['<h3 id="%s">%s</h3>' % (tab if mode == 'cafe' else 'togo-' + tab, e(ui['tab_' + tab]))]
        for s in sections(html, arr):
            head = e(tt(s['t'])) + (' <small>%s</small>' % e(tt(s['badge'])) if s['badge'] else '')
            # раздел с тем же названием, что вкладка («Десерты» → «Десерты»), без своего заголовка — как dupT на главной
            sec = []                                          # раздел — на своей мягкой подложке, как в меню главной
            if not (s['t'] == ui0['tab_' + tab] and not s['badge'] and not s['p']):
                sec.append('<h4><span>%s</span>%s</h4>' % (head, '<b class="p">%s\u00a0₸</b>' % fmt_p(s['p']) if s['p'] else ''))
            if s['note']:
                sec.append('<p class="note">%s</p>' % e(tt(s['note'])))
            sec.append(items_html(s['items']))
            out.append('<section class="sec">\n%s\n</section>' % '\n'.join(sec))
        return '<div class="fl-%s">\n%s\n</div>' % (MENU_FL.get(tab, 'base'), '\n'.join(out))

    tabs = mode_tabs(html)
    togo = [b for b in bs if b['menu'] == 'togo']
    toc = ' '.join('<a class="fl-%s" href="#%s">%s</a>' % (MENU_FL.get(t, 'base'), t, e(ui['tab_' + t])) for t, _ in tabs['cafe'])
    toc += ' <a href="#togo">%s</a>' % e(ui['mode_togo'])
    cafes_note = (e(hours_text(bs)[0]) + '.' if lang == 'ru' else
                  e(c['d']['phrases']['cafes'].format(n=len([b for b in bs if b['hours'] == '24/7']),
                                                     list=', '.join(place_l(c, b) for b in bs if b['hours'] == '24/7'))))
    body = [
        '<h2 id="cafe">%s</h2>' % e(mp['cafe_h2']),
        '<p class="note">%s</p>' % cafes_note,
        '<p class="note">%s %s</p>' % (e(ui['fee']), e(allergy)),
    ] + [tab_html('cafe', t, arr) for t, arr in tabs['cafe']] + [
        '<h2 id="togo">%s</h2>' % e(tt(short(togo[0]))) if togo else '',
        ''.join('<p class="note">%s — %s</p>' % (e(tt(b['addr'])), e(hours_card(c, b['hours']) if lang != 'ru' else b['hours'])) for b in togo),
        '<p class="note">%s</p>' % e(allergy),
    ] + [tab_html('togo', t, arr) for t, arr in tabs['togo']]
    return '''<!DOCTYPE html>
<html lang="%(lang)s">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(description)s">
<meta name="robots" content="index, follow">
<link rel="canonical" href="%(url)s">
%(hreflang)s
<meta name="theme-color" content="#426349">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
<meta property="og:title" content="%(og_title)s">
<meta property="og:description" content="%(og_description)s">
<meta property="og:locale" content="%(locale)s">
%(og_image)s
%(analytics)s<!-- Страница собрана tools/seo_jsonld.py из массивов меню главной — руками не править, правьте index.html и пересоберите -->
<style>
%(fonts)s
%(tokens)s
/* меню текстом (этап 2 редизайна): токены :root главной (owner 16.12: app style — Onest, cobalt), фон белый; без JS и фото */
*{box-sizing:border-box;margin:0;padding:0;scrollbar-width:none}
::-webkit-scrollbar{display:none}   /* полос прокрутки нет нигде (11.11), прокрутка работает */
body{background:var(--c-bg);color:var(--c-text);font:15px/1.5 var(--font-body);-webkit-font-smoothing:antialiased}
/* переход между страницами сайта (владелец 11.11): плавная смена без JS; браузер не умеет или reduced-motion — сразу */
@media(prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}
::view-transition-old(root){animation-duration:.18s;animation-timing-function:var(--ez-out)}
::view-transition-new(root){animation-duration:.24s;animation-timing-function:var(--ez-in)}
.vt-in body{animation:vt-in .22s var(--ez-in)}
.vt-out body{opacity:0;transition:opacity .16s var(--ez-out)}
@keyframes vt-in{from{opacity:0}}
.wrap{max-width:860px;margin:0 auto;padding:0 16px}
a{color:var(--c-accent);font-weight:600}
header{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:12px 0}
.logo{display:inline-flex;margin-right:4px}
.logo img{display:block;height:36px;width:auto;border-radius:8px}
/* чипы как в приложении (Chip.tsx): 40, поля 16, Onest 500 14px; касание 48 — псевдоэлементом по 4px сверху и снизу;
   плоские, светлый тон — слои и тон из правил главной (btn_css), выбранный язык — акцент. Вкладки в оглавлении — пилюли
   своего вкуса, как в оверлее главной (owner 16.12: app style): мягкая заливка и тёмный текст вкуса */
%(btn)s
/* заказ в приложении — неактивная кнопка, как на главной (owner 16.12: inactive until the iPhone app): .btn, .btn.secondary и
   .btn:disabled — правила главной как есть */
%(btn_base)s
.pill,.toc a,.lang a{position:relative;display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:0 16px;border-radius:var(--r-pill);color:var(--c-text);font-size:var(--fs-small);font-weight:500;text-decoration:none;white-space:nowrap}
.pill::after,.toc a::after,.lang a::after{content:'';position:absolute;inset:-4px 0}
.lang{display:flex;gap:4px;margin-left:auto}
.lang a{min-width:44px;padding:0 8px;font-size:var(--fs-caption)}
.lang a[aria-current]{--tone-bg:var(--btn-accent);--tone-p:var(--btn-accent-p);color:var(--c-on-accent)}
.fl-kitchen{--mf-s:var(--fl-kitchen-soft);--mf-i:var(--fl-kitchen-ink)}
.fl-coffee{--mf-s:var(--fl-coffee-soft);--mf-i:var(--fl-coffee-ink)}
.fl-dessert{--mf-s:var(--fl-dessert-soft);--mf-i:var(--fl-dessert-ink)}
.fl-base{--mf-s:var(--fl-base-soft);--mf-i:var(--fl-base-ink)}
.toc a[class]{--tone-bg:var(--mf-s);--tone-p:var(--mf-s);color:var(--mf-i);font-weight:600}
h1,h2,h3,h4{font-family:var(--font-display);font-weight:600;text-transform:lowercase;line-height:1.2}
h1{font-size:var(--fs-heading);margin:16px 0 8px}
.lead{color:var(--c-muted)}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 8px}
h2{font-size:24px;margin:32px 0 8px;padding-top:16px;border-top:1px solid var(--c-border)}
/* вкладка — заголовок тёмным цветом своего вкуса; раздел — без подложки, строки с тонкой линией, значок («330 мл») —
   мягкой пилюлей вкуса, как в оверлее главной (owner 16.12: app style) */
h3{font-size:var(--fs-heading);line-height:var(--lh-heading);color:var(--mf-i,var(--c-accent));margin:32px 0 0}
h4{display:flex;justify-content:space-between;align-items:baseline;gap:12px;font-size:var(--fs-title);line-height:var(--lh-title);margin:0 0 4px}
.sec{margin:24px 0 0}
h4 small{display:inline-flex;align-items:center;min-height:20px;margin-left:6px;padding:0 10px;border-radius:var(--r-pill);background:var(--mf-s,var(--c-surface));color:var(--mf-i,var(--c-muted));font-family:var(--font-body);font-weight:600;text-transform:none;vertical-align:2px}
.note{font-size:13px;color:var(--c-muted);margin:2px 0}
ul{list-style:none}
li{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:14px 0;border-bottom:1px solid var(--c-border);font-size:15px;line-height:20px}
li .n{font-weight:500}
small,li i,li em{font-size:13px;color:var(--c-muted);font-style:normal;font-weight:400}
.p{white-space:nowrap;font-family:var(--font-body);font-weight:600;text-transform:none;font-variant-numeric:tabular-nums}
.p s{font-weight:400;color:var(--c-muted)}
footer.wrap{margin-top:40px;margin-bottom:28px;padding-top:16px}   /* margin и padding .wrap сильнее footer{…} */
footer{border-top:1px solid var(--c-border);font-size:13px;color:var(--c-muted);line-height:1.9;text-align:center}
.social{display:flex;justify-content:center;gap:12px;margin:12px 0}
footer .btn{margin:4px 0 8px}
.social a{display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%%;background:var(--c-surface);color:var(--c-text)}
.social svg{display:block;width:22px;height:22px}
.icons{position:absolute;width:0;height:0;overflow:hidden}
@media(min-width:700px){h1{font-size:34px}}
</style>
</head>
<body>
%(icons)s
<header class="wrap"><a class="logo" href="%(home)s" aria-label="Del Cappuccino"><img src="/assets/logo-lockup-128.webp" width="128" height="63" alt="Del Cappuccino"></a><a class="pill" href="%(home)s">%(back)s</a><a class="pill" href="%(menu_link)s" onclick="track('cta_menu',{src:'menu_page'})">%(photo_menu)s</a><nav class="lang" aria-label="%(lang_label)s">%(sw)s</nav></header>
<main class="wrap">
<h1>%(h1)s</h1>
<p class="lead">%(lead)s</p>
<nav class="toc">%(toc)s</nav>
%(body)s
</main>
<footer class="wrap">
<div class="social">%(social)s</div>
<button type="button" class="btn secondary" disabled>%(f_order)s <small>%(f_soon)s</small></button><br>
<a href="%(home)s">%(f_home)s</a> · <a href="%(home)s#faq">%(f_faq)s</a> · © 2026 Del Cappuccino</footer>
%(ga_loader)s
</body>
</html>
''' % {'lang': lang, 'url': MENU[lang], 'hreflang': hreflang(MENU), 'locale': LOCALE[lang], 'fonts': fonts, 'toc': toc,
       'font_body': font_var(html, 'body'),
       'body': '\n'.join(x for x in body if x), 'home': home, 'menu_link': menu_link,
       'title': e(mp['title']), 'description': H.escape(mp['description']), 'og_title': H.escape(mp['og_title']),
       'og_description': H.escape(mp['og_description']), 'back': e(mp['back']), 'photo_menu': e(mp['photo_menu']),
       'h1': e(mp['h1']), 'lead': mp['lead'].replace('{menu_link}', menu_link),
       'f_home': e(mp['home']), 'f_faq': e(mp['faq']), 'f_order': e(mp['order']), 'f_soon': e(mp['soon']),
       'tokens': tokens_css(html), 'btn': btn_css(html, '.pill,.toc a,.lang a,.btn', '.pill,.toc a,.lang a,.btn.secondary'),
       'btn_base': '\n'.join(rule_css(html, *r) for r in (('.btn',), ('.btn,.fab-menu', '.btn'), ('.btn.secondary',), ('.btn:disabled',))), 'icons': social_sprite(), 'social': menu_social(), 'sw': menu_lang_switch(lang),
       'lang_label': H.escape(i18n()['kk' if lang == 'kk' else 'en']['page']['lang_label']) if lang != 'ru' else 'Язык',
       'analytics': analytics_head(YM_ID) + HEAD_JS, 'ga_loader': GA_LOADER % GA_ID, 'og_image': OG_IMAGE}


# селекторы главной, которые нужны облегчённым /kk/ и /en/ (owner 16.12: app style): токены, шапка, заставка, hero, акция,
# хиты меню, «о нас», адреса (кнопки), вопросы, подвал (без оверлея меню и окна выбора филиала)
CSS_KEEP = re.compile(r'^(?::root|:focus-visible|::-webkit-scrollbar|::view-transition-(?:old|new)\(root\)|\*|html|body|main|a|h1|h2|h3|header|nav|footer|\.(?:shell|hbar|brand|logo-d|pill-point|pp-pin|pp-t|top-nav|'
                      r'lang-sw|lang-dd|lang-list|btn|fab-menu|intro|intro-on|logo-art|logo-art-text|logo-art-moped|lead|actions|'
                      r'halal|hero|hero-zone|hero-media|hero-video|hero-bars|hero-nav|hero-cap|hero-text|hero-intro|sec|row-head|more|promo|promo-card|pc-cap|grill-video|grill-price|sale|'
                      r'hits|hit-row|hit|icons|ic|ib|pill|social|rv|rv-in|rv-fast|px-on|about|about-p|stats|f-grid|f-ic|'
                      r'locations|loc-p|near-tag|loc-grid|loc-card|lc-head|lc-hrs|loc-meta|loc-about|loc-amen|loc-links|faq|faq-list|faq-all|faq-a|faq-more|'
                      r'f-in|f-lang|f-btns|f-legal|f-co|vt-in|vt-out|fio|'
                      r'glass|glass-dark|sticker|seg|seg-btn|card|ph|t-name|t-price|t-big))(?![\w-])')   # app pieces (owner 16.12: app style)
CSS_KEYFRAMES = ('moped-in', 'fade-in', 'intro-out', 'drop', 'vt-in')     # анимации заставки, списка языков, смены страницы


def hreflang(urls):
    """<link rel=alternate hreflang> на все версии + x-default (русская)"""
    return '\n'.join(['<link rel="alternate" hreflang="%s" href="%s">' % (l, urls[l]) for l in LANGS] +
                     ['<link rel="alternate" hreflang="x-default" href="%s">' % urls['ru']])


def analytics_head(ym_id=None, track_links=True, on_load=None):
    """<head>: gtag и track(); с номером Метрики — ещё ym init (вебвизор, карта кликов, ссылки) и цели reachGoal по YM_GOALS,
    сам tag.js — после load, в простое (как gtag). Без номера — ни строчки Метрики."""
    js = ("window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());"
          "gtag('config','%s');" % GA_ID)
    if not ym_id:
        js += "\nfunction track(n,p){if(typeof gtag!=='undefined')gtag('event',n,p||{})}"
    else:
        js += ("\nvar YM_ID=%d,YM_GOALS=%s;\n" % (int(ym_id), dumps(YM_GOALS)) +
               "window.ym=window.ym||function(){(ym.a=ym.a||[]).push(arguments)};ym.l=+new Date;\n"
               "ym(YM_ID,'init',{clickmap:true,trackLinks:%s,accurateTrackBounce:true,webvisor:true});\n" % ('true' if track_links else 'false') +
               "function track(n,p){if(typeof gtag!=='undefined')gtag('event',n,p||{});var g=YM_GOALS[n];if(g)ym(YM_ID,'reachGoal',g,p||{})}\n"
               "(function(){function load(){var s=document.createElement('script');s.async=true;s.src='https://mc.yandex.ru/metrika/tag.js';"
               "document.head.appendChild(s)}\nfunction idle(){('requestIdleCallback'in window)?requestIdleCallback(load,{timeout:4000}):setTimeout(load,1500)}\n"
               "if(document.readyState==='complete')idle();else addEventListener('load',idle)})();")
    if on_load:
        js += '\n' + on_load + ';'                  # событие страницы при загрузке (404 — page_not_found)
    return AN_MARK + '\n<script>' + js + '</script>\n<!-- /аналитика -->\n'


def with_analytics(html, track_links=True, on_load=None):
    """заменить блок аналитики (или прежнюю строку gtag в <head>) на analytics_head(YM_ID); track_links=False — /ugolok:
    адреса PDF-талонов с именами ИП не уходят в Метрику (главный, 23.10.2026)"""
    new, head = analytics_head(YM_ID, track_links, on_load) + HEAD_JS, html.split('</head>')[0]
    m = AN_RE.search(head) or GA_LINE_RE.search(head)
    if not m:
        sys.exit('seo_jsonld: в <head> нет блока аналитики и строки gtag — некуда поставить analytics_head')
    return html[:m.start()] + new + html[m.end():]


GA_LOADER = '''<script>
/* Аналитика — после load, в простое, как на /ugolok: видно переходы на меню из поиска и ИИ-ассистентов */
(function(){
  function loadGtag(){var s=document.createElement('script');s.src='https://www.googletagmanager.com/gtag/js?id=%s';s.async=true;document.head.appendChild(s)}
  function idle(){('requestIdleCallback'in window)?requestIdleCallback(loadGtag,{timeout:4000}):setTimeout(loadGtag,1500)}
  if(document.readyState==='complete')idle();else addEventListener('load',idle);
})();
</script>'''


def css_rules(css):
    out, depth, start = [], 0, 0
    for i, ch in enumerate(css):
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if not depth:
                out.append(css[start:i + 1].strip())
                start = i + 1
    return out


def keep_rule(rule):
    pre, body = rule.split('{', 1)
    pre = pre.strip()
    if pre.startswith(('@media', '@supports')):     # @media — телефон, hover (наведение кнопок), reduced-motion; @supports — на будущее
        inner = [r for r in (keep_rule(x) for x in css_rules(body[:-1])) if r]
        return pre + '{\n' + '\n'.join(inner) + '\n}' if inner else None
    if pre.startswith('@keyframes'):
        return rule if pre.split()[1] in CSS_KEYFRAMES else None
    if pre.startswith('@view-transition'):          # переход между страницами — как на главной
        return rule
    if pre.startswith('@'):
        return None
    w = re.match(r':where\((.*)\)(:[\w-]+)?$', pre)     # слои кнопок: :where(список) — в списке только нужное странице
    if w:
        sels = [s for s in w.group(1).split(',') if CSS_KEEP.match(s.strip())]
        return ':where(%s)%s{%s' % (','.join(sels), w.group(2) or '', body) if sels else None
    if not any(CSS_KEEP.match(s.strip()) for s in pre.split(',')):
        return None
    if body.startswith('--tone-'):                         # тона кнопок: из общего списка — только нужное странице
        return ','.join(s for s in pre.split(',') if CSS_KEEP.match(s.strip())) + '{' + body
    return rule


def css_subset(html):
    """стили облегчённых страниц — правила из <style> главной (один источник вида: токены v5 в :root), без меню, модалок и акций"""
    css = re.sub(r'/\*.*?\*/', '', html[html.index('<style>') + 7:html.index('</style>')], flags=re.S)
    return '\n'.join(r for r in (keep_rule(x) for x in css_rules(css)) if r)


def css_min(css):
    """the inline CSS of /kk/ and /en/ without whitespace that means nothing (owner 17.12: hero pills scroll — room on /kk/
    under the 80 KB limit): trailing spaces, indents and blank lines; spaces after ; { , and before { } — outside strings
    only; the :root tokens on one line. One rule per line stays (tests read rules by line); spaces inside values (0 var(…), calc(a - b)), selectors
    (header :is(…)) and @media (… and …) are untouched. Guard: tests/test_redesign_home.py TestHeroPillsScroll"""
    parts = re.split(r'("[^"]*"|\'[^\']*\')', css)
    for i in range(0, len(parts), 2):
        x = re.sub(r'[ \t]*\n\s*', '\n', parts[i])
        x = re.sub(r'([;{,])[ \t]+', r'\1', x)
        parts[i] = re.sub(r'[ \t]+([{}])', r'\1', x)
    return re.sub(r':root\{[^}]*\}', lambda m: m.group(0).replace('\n', ''), ''.join(parts))     # tokens: one line


def img_tag(html, pattern, alt, extra=''):
    """<img> с главной (srcset, размеры) с путями от корня и подписью на языке страницы"""
    m = re.search(pattern, html)
    if not m:
        sys.exit('seo_jsonld: на главной не нашёл картинку по шаблону %s — поправьте img_tag' % pattern)
    tag = m.group(0)
    tag = re.sub(r'(?<=["\s,])assets/', '/assets/', tag)
    tag = re.sub(r'alt="[^"]*"', 'alt="%s"' % H.escape(alt), tag)
    return tag.replace('<img ', '<img %s' % extra, 1) if extra else tag


def lang_jsonld(html, lang, P, items):
    data = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': HOME[lang] + '#webpage', 'url': HOME[lang], 'name': P['title'], 'description': P['description'],
         'inLanguage': lang, 'about': {'@id': SITE + '#org'},
         'isPartOf': {'@type': 'WebSite', '@id': SITE + '#website', 'url': SITE, 'name': 'Del Cappuccino'}},
        {'@type': 'Organization', '@id': SITE + '#org', 'name': 'Del Cappuccino', 'url': SITE, 'sameAs': [u for _, _, u, _ in SOCIAL]},
        {'@type': 'FAQPage', '@id': HOME[lang] + '#faq', 'inLanguage': lang,
         'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}]}
    return dumps(data).replace('</', '<\\/')


def font_faces(html, which=('display', 'body')):
    """@font-face главной для семейств из переменных --font-display / --font-body её :root (пути — от корня сайта).
    Шрифт меняется в одном месте — в :root главной; /kk/, /en/ и текстовые меню берут его оттуда."""
    root = re.search(r':root\{(.*?)\}', html, re.S).group(1)
    fams = [re.search(r"--font-%s:'([^']+)'" % w, root).group(1) for w in which]
    faces = re.findall(r"@font-face\{font-family:'(?:%s)'[^\n]*" % '|'.join(re.escape(f) for f in fams), html)
    if not faces:
        sys.exit('seo_jsonld: в <style> главной нет @font-face для %s — шрифт из :root не подключён' % ', '.join(fams))
    return '\n'.join(root_paths(l) for l in faces)


def font_var(html, which):
    """значение переменной --font-<which> из :root главной: «'Onest',system-ui,…»"""
    return re.search(r'--font-%s:([^;]+);' % which, re.search(r':root\{(.*?)\}', html, re.S).group(1)).group(1).strip()


def root_paths(s):
    """assets/… и img/… главной → /assets/…, /img/… (страницы в подпапках)"""
    return re.sub(r'(?<=["\s,(])(assets|img)/', r'/\1/', s)


INTRO_RE = re.compile(r"<script>\(function\(\)\{try\{if\(matchMedia\('\(prefers-reduced-motion: reduce\)'\).*?</script>")


def intro_js(html):
    """скрипт заставки из <head> главной — тот же на /kk/ и /en/ (раз за сессию: общий ключ sessionStorage); за ним — FIO_JS"""
    head = html.split('</head>')[0]
    m = INTRO_RE.search(head)
    if not m:
        sys.exit('seo_jsonld: в <head> главной нет скрипта заставки (intro-on)')
    if FIO_JS not in head:
        sys.exit('seo_jsonld: в <head> главной нет FIO_JS (класс fio для «меню» внизу) — см. FAB_JS')
    return m.group(0) + '\n' + FIO_JS + '\n'


def light(page):
    """/kk/ и /en/ облегчённые (11.11.2026, запас веса /kk/ ≥ 5 КБ — выноса кода не хватило: встроенного кода там было ~3,6 КБ):
    в спрайте значков — только те, на которые ссылается сама страница (как css_subset для стилей; лупа и фото меню — только на
    главной, кода, который рисует значки, на этих страницах нет); в <body> — без отступов перед тегами (перевод строки остаётся,
    пробелы между тегами браузер и так схлопывает, white-space:pre на этих страницах нет — вид тот же)"""
    head, body = page.split('</head>', 1)
    m = re.search(r'<svg class="icons"[^>]*>.*?</svg>', body, re.S)
    rest = body[:m.start()] + body[m.end():]
    sprite = re.sub(r'<symbol id="([\w-]+)".*?</symbol>', lambda s: s.group(0) if 'href="#%s"' % s.group(1) in rest else '', m.group(0), flags=re.S)
    body = re.sub(r'(?m)^[ \t]+(?=<)', '', body[:m.start()] + sprite + body[m.end():])
    return head + '</head>' + body


def lang_seg(lang, cls='seg', tag='span', label=''):
    """язык сегментами (owner 16.12: app style): қаз · рус · eng; текущий — aria-current, остальные — hreflang (выбор dc_lang
    до перехода, LANG_JS) и событие lang_switch"""
    url = {'ru': '/', 'kk': '/kk/', 'en': '/en/'}
    links = ''.join('<a class="seg-btn" href="%s" lang="%s"%s>%s</a>' % (
        url[l], l, ' aria-current="page"' if l == lang else ' hreflang="%s" onclick="track(\'lang_switch\',{lang:\'%s\'})"' % (l, l),
        {'ru': 'рус', 'kk': 'қаз', 'en': 'eng'}[l]) for l in ('kk', 'ru', 'en'))
    return '<%s class="%s"%s>%s</%s>' % (tag, cls, ' aria-label="%s"' % label if label else '', links, tag)


def lang_page(html, lang):
    """/kk/ и /en/ — облегчённая главная на своём языке (owner 16.12: app style — тот же макет, что главная): текст в HTML
    без JS, вид — стили главной; меню, бронь и маршрут — ссылками (меню главной на языке страницы, адреса ниже)"""
    c = lang_ctx(html, lang)
    v = faq_vars(html, lang)
    P = {k: (fill(x, v, '%s.page.%s' % (lang, k)) if isinstance(x, str) else x) for k, x in c['d']['page'].items()}
    D = c['d']['home']
    feats = [(fill(h, v, '%s.features' % lang), fill(p, v, '%s.features' % lang)) for h, p in P['features']]
    items = faq(html, lang)
    e = lambda s: H.escape(s, quote=False)
    bs = branches(html)
    home, menu_link = '/%s/' % lang, '/' + MENU_HASH[lang]
    fonts = font_faces(html)        # казахские буквы и ₸ — в cyrillic, cyrillic-ext и tenge Onest (tests/test_redesign.py), отдельный шрифт для kk не нужен
    cur = {'ru': 'РУС', 'kk': 'ҚАЗ', 'en': 'ENG'}[lang]
    sw = '\n'.join('      <a href="%s" lang="%s"%s>%s</a>' % ('/' if l == 'ru' else '/%s/' % l, l,
                                                    ' aria-current="page"' if l == lang else
                                                    ' hreflang="%s" onclick="track(\'lang_switch\',{lang:\'%s\'})"' % (l, l),
                                                    {'ru': 'РУС', 'kk': 'ҚАЗ', 'en': 'ENG'}[l]) for l in LANGS)
    logo_d = img_tag(html, r'<img class="logo-d"[^>]*>', 'Del Cappuccino')
    intro = root_paths(re.search(r'<div class="intro" aria-hidden="true">.*?</div></div>', html).group(0))
    preload = '\n'.join(root_paths(l) for l in re.findall(r'<link rel="preload" href="assets/[^>]*>', html))
    # без комментария-источника (был нужен для лицензии Mixkit; с fixes-1612 клип свой — источник на главной и в docs/LICENSES-media.md)
    video = root_paths(re.search(r'<!-- видео: [^\n]*-->\s*(<div class="hero-media">.*?</video>\s*</div>)', html, re.S).group(1))
    halal_img = img_tag(html, r'<img class="halal"[^>]*>', P['halal_alt'])
    grill = tr_dict(html, lang)[GRILL]
    pin = '<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-pin"/></svg>'
    stats = ('<div><b>24/7</b><span>%s</span></div>\n  <div><b>%d</b><span>%s</span></div>\n  <div><b%s>all day</b><span>%s</span></div>'
             % (P['stat_cafes'], len(bs), P['stat_points'], '' if lang == 'en' else ' lang="en"', P['stat_breakfast']))
    faq_html = faq_block(items, (P['faq_h2'], P['faq_p'], D['faq_all']))
    return light('''<!DOCTYPE html>
<html lang="%(lang)s">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(description)s">
<meta name="robots" content="index, follow">
<link rel="canonical" href="%(url)s">
%(hreflang)s
%(preload)s
<meta name="theme-color" content="#426349">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(description)s">
<meta property="og:locale" content="%(locale)s">
%(og_image)s
%(analytics)s%(intro_js)s
<!-- Built by tools/seo_jsonld.py: texts tools/pages_i18n.json, facts and styles from the home page. Do not edit -->
<style>
%(fonts)s
%(css)s
</style>
<script type="application/ld+json">
%(jsonld)s
</script>
</head>
<body>

%(intro)s
%(icons)s

<header>
  <div class="hbar">
    <a class="brand" href="%(home)s" aria-label="%(home_label)s">
      %(logo_d)s
    </a>
    <a class="pill-point" href="#locations" onclick="track('cta_route',{src:'pill'})"><span class="pp-pin">%(pin)s</span><span class="pp-t"><b>Del Cappuccino</b><small>%(pill_b)s · %(pill_s)s</small></span><i aria-hidden="true">›</i></a>
    <nav class="top-nav">
      <a href="%(menu_link)s" onclick="track('cta_menu',{src:'nav'})">%(nav_menu)s</a>
      <a href="#promo">%(promo_h2)s</a>
      <a href="#locations">%(nav_locations)s</a>
      <a href="#about">%(nav_about)s</a>
      <a href="#faq">%(nav_faq)s</a>
    </nav>
    <nav class="lang-sw" aria-label="%(lang_label)s">
      <details class="lang-dd"><summary aria-label="%(lang_label)s">%(cur)s</summary><div class="lang-list">
%(sw)s
      </div></details>
      %(seg)s
    </nav>
    %(order_btn)s
  </div>
</header>

<main id="top">
  <section class="hero">
    <div class="hero-zone">
      %(video)s
      <nav class="hero-nav" aria-label="%(nav_menu)s">
        <a class="pill glass-dark" href="%(menu_link)s" onclick="track('cta_menu',{src:'hero'})">%(nav_menu)s</a>
        <a class="pill glass-dark" href="/#menu-togo-%(lang)s" onclick="track('cta_menu',{src:'hero_togo'})">bakery to go</a>
        <a class="pill glass-dark" href="/%(grill_hash)s-%(lang)s" onclick="track('cta_grill')">%(grill)s</a>
      </nav>
    </div>
    <div class="hero-cap">
      <h1>%(hero_h1)s</h1>
    </div>
    <div class="hero-text">
      <div class="hero-intro">
        <p class="lead">%(hero_lead)s</p>
        %(halal_img)s
      </div>
      <div class="actions">
        <a class="btn" href="#locations" onclick="track('cta_book')">%(book)s</a>
        <a class="btn secondary" href="#locations" onclick="track('cta_route')">%(pin)s%(route)s</a>
        %(order_btn)s
      </div>
    </div>
  </section>

  <section class="promo sec shell" id="promo" aria-labelledby="promo-h">
    <h2 id="promo-h">%(promo_h2)s</h2>
%(promo)s  </section>

%(hits)s
  <section class="about sec shell" id="about">
    <div>
      <h2>%(about_h2)s</h2>
      <p class="about-p">%(about_p)s</p>
      <div class="stats">
  %(stats)s
      </div>
    </div>
    <div class="f-grid" id="features">
%(features)s
    </div>
  </section>
</main>

<section class="locations sec" id="locations">
  <div class="shell">
    <h2>%(nav_locations)s</h2>
    <p class="loc-p">%(loc_p)s</p>
    <p class="near-tag" hidden>%(near_tag)s</p>
    <div class="loc-grid">
%(cards)s
    </div>
  </div>
</section>
%(near)s
%(faq)s
<footer id="contacts">
  <div class="shell f-in">
    %(seg_foot)s
    <div class="f-btns"><a class="btn secondary" href="%(otzyv)s" onclick="track('feedback_open')">%(footer_otzyv)s</a><a class="btn secondary f-ugolok" href="/ugolok/" onclick="track('cta_ugolok')">%(footer_ugolok)s</a></div>
%(social)s    <p class="f-legal"><a href="/legal/offer.%(lang)s.html" onclick="track('legal_open',{doc:'offer'})">%(footer_offer)s</a> · <a href="/legal/privacy.%(lang)s.html" onclick="track('legal_open',{doc:'privacy'})">%(footer_privacy)s</a> · <a href="/legal/contacts.%(lang)s.html" onclick="track('legal_open',{doc:'contacts'})">%(footer_contacts)s</a></p>
    <p class="f-co">© 2026 Del Cappuccino · %(footer_app)s</p>
  </div>
</footer>
<a class="fab-menu" href="%(menu_link)s" onclick="track('cta_menu',{src:'hbar_m'})"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-menu"/></svg>%(nav_menu)s</a>
%(hero)s
%(site)s
</body>
</html>
''' % dict({k: P[k] for k in ('hero_h1', 'hero_lead', 'book', 'route', 'about_h2', 'about_p', 'loc_p',
                               'footer_ugolok', 'footer_otzyv', 'footer_offer', 'footer_privacy', 'footer_contacts', 'footer_app',
                               'nav_menu', 'nav_about', 'nav_locations', 'nav_faq', 'pill_b', 'pill_s')},
           lang=lang, title=H.escape(P['title']), description=H.escape(P['description']), url=HOME[lang], hreflang=hreflang(HOME),
           locale=LOCALE[lang], og_image=OG_IMAGE, analytics=analytics_head(YM_ID) + HEAD_JS, fonts=fonts, css=css_min(css_subset(html)),
           jsonld=lang_jsonld(html, lang, P, items), home=home, home_label=H.escape(P['home_label']),
           lang_label=H.escape(P['lang_label']), logo_d=logo_d, menu_link=menu_link, sw=sw, cur=cur,
           seg=lang_seg(lang), seg_foot=lang_seg(lang, 'seg f-lang', 'nav', H.escape(P['lang_label'])),
           preload=preload, intro_js=intro_js(html), intro=intro, video=video, pin=pin, grill=e(grill), grill_hash=GRILL_HASH,
           promo=promo_card(html, lang), hits=hits_block(html, lang), icons=ICONS, hero=hero_tag(), site=site_tag(), promo_h2=e(D['promo_h2']),
           order_btn=order_btn(lang), halal_img=halal_img, stats=stats, near_tag=e(D['near']),
           features='\n'.join('        <article>%s<h3>%s</h3><p>%s</p></article>' % (feature_icon(i), h, p) for i, (h, p) in enumerate(feats)),
           cards='\n'.join(loc_card(html, b, c) for b in bs), faq=faq_html, menu_page='/' + MENU[lang][len(SITE):],
           otzyv=feedback_page.PATH + '#' + lang,          # «Для жалоб и предложений» — сразу на языке страницы
           near=near_tag(html),                            # ближайшая точка — сверху: общий файл, за блоком точек
           social=social_row()))


# новые строки MENU_UI.kk — тоже на вычитку: поиск по меню (1.11), карточка блюда в виде DC Bakery (19.11.2026)
KK_REVIEW_UI = {'search': 'поиск в меню главной (ҚАЗ)', 'search_none': 'поиск в меню главной (ҚАЗ)',
                'card_per': 'карточка блюда (ҚАЗ): подпись у цены, % — порция', 'card_est': 'карточка блюда (ҚАЗ): пометка под КБЖУ «ориентировочно»',
                'card_nut': 'карточка блюда (ҚАЗ): заголовок раздела «КБЖУ»', 'card_cal': 'карточка блюда (ҚАЗ): строка «Калорийность — … ккал» в КБЖУ',
                # owner 16.12: app style — menu tiles and the dish card
                'order': 'карточка блюда (ҚАЗ): кнопка «заказать в приложении» (пока неактивна)', 'soon': 'карточка блюда (ҚАЗ): «скоро» на неактивной кнопке заказа', 'from': 'цена плитки меню (ҚАЗ): «от 1 400 ₸», % — цена',
                'hit': 'наклейка на фото в меню (ҚАЗ): «хит»', 'new': 'наклейка на фото в меню (ҚАЗ): «новинка»',
                'est': 'карточка блюда (ҚАЗ): подпись под КБЖУ «по оценке»', 'size': 'карточка блюда (ҚАЗ): подпись для экранного диктора у выбора объёма'}
KK_REVIEW_SECTIONS = ('Выпечка',)               # новые разделы меню: название раздела и позиции из MENU_TR.kk — на вычитку (13.11.2026)
# выпечка: казахские названия — из каталога DC Bakery как есть (products.ts → nameKk, раздел — их kk.json; решение владельца 13.11.2026);
# здесь — то, чего в каталоге нет и что переведено у нас
KK_REVIEW_OWN = ()
KK_REVIEW_LEGEND = ('▲ — содержит арахис',)     # новые строки легенды меню (MENU_TR.kk) — на вычитку (13.11.2026)


def kk_review(html):
    """menu/kk_review.md — все казахские строки из pages_i18n.json со своим местом на сайте, для вычитки носителем"""
    where = {'phrases': 'подстановки в тексты (часы, точки, «и»)', 'branch_note': 'карточка точки 05 на /kk/',
             'wa_book': 'текст сообщения WhatsApp из карточек кофеен /kk/', 'wa_togo': 'текст сообщения WhatsApp из карточки bakery to go /kk/',
             'page': 'страница /kk/', 'home': 'главная /kk/: кнопка заказа, акция, хиты меню, «все вопросы», «ближайшая к вам»', 'faq': 'частые вопросы на /kk/ (и FAQPage в разметке)', 'menu_page': 'текстовое меню /kk/menyu',
             'otzyv': 'страница %s (ҚАЗ): «Для жалоб и предложений»' % feedback_page.PATH,
             }
    rows = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, y in x.items():
                walk(y, path + [k])
        elif isinstance(x, list):
            for i, y in enumerate(x):
                walk(y, path + [str(i + 1)])
        else:
            rows.append('| `%s` | %s | %s |' % ('.'.join(path), where.get(path[0], path[0]), str(x).replace('|', '\\|')))
    walk(i18n()['kk'], [])
    # строки интерфейса меню главной, добавленные при редизайне (поиск по меню, 1.11) — живут в MENU_UI.kk в index.html
    ui_kk = ui_dict(html, 'kk')
    for key, where_ui in KK_REVIEW_UI.items():
        rows.append('| `MENU_UI.kk.%s` | %s | %s |' % (key, where_ui, ui_kk[key].replace('|', '\\|')))
    tr_kk = tr_dict(html, 'kk')
    for sec, items in menu_sections(html):
        if sec in KK_REVIEW_SECTIONS:
            for ru in [sec] + [it[0] for it in items]:
                src = 'свой перевод — товара в каталоге DC Bakery нет' if ru in KK_REVIEW_OWN else 'из DC Bakery'
                rows.append('| `MENU_TR.kk.%s` | меню главной и /kk/menyu, раздел «%s» (ҚАЗ) — %s | %s |' % (ru, sec, src, tr_kk[ru].replace('|', '\\|')))
    for ru in KK_REVIEW_LEGEND:
        rows.append('| `MENU_TR.kk.%s` | легенда меню главной и пометка в /kk/menyu (ҚАЗ) — свой перевод | %s |' % (ru, tr_kk[ru].replace('|', '\\|')))
    rows += feedback_page.kk_review_rows()          # адрес новой точки на /otzyv/ — живёт в генераторе, не в pages_i18n.json
    fw = {'labels': 'метка удобства на карточке точки /kk/', 'about': 'описание точки на карточке /kk/'}
    for key, lab in facts()['labels'].items():
        rows.append('| `branch_facts.labels.%s` | %s | %s |' % (key, fw['labels'], lab['kk']))
    for num, pf in facts()['points'].items():
        for topic, val in pf.items():
            if isinstance(val, dict):
                rows.append('| `branch_facts.points.%s.%s` | %s | %s |' % (num, topic, fw.get(topic, 'ответ «по точкам» в частых вопросах /kk/'), val['kk']))
    return ('# Казахские строки на вычитку носителем\n\n'
            'Собрано `tools/seo_jsonld.py` из `tools/pages_i18n.json` (раздел `kk`) и `tools/branch_facts.json` (поля `kk`).\n'
            'Правки вносить туда и пересобрать:\n'
            '`python3 tools/seo_jsonld.py && python3 tools/sw_version.py`.\n\n'
            '- `{…}` — подстановки из данных сайта, их не переводить: `{часы}` — часы точек, `{адреса}` — список адресов,\n'
            '  `{точек}` / `{точек_n}` — число точек, `{кофеен}` — число кофеен 24/7, `{часы_togo}` — часы bakery to go,\n'
            '  `{детские}` — где детская зона, `{намазхана}` — где намазхана, `{доставка}` `{парковка}` `{wifi}` `{бронь}`\n'
            '  `{залы}` `{работа}` `{животные}` — списки «по точкам» из branch_facts.json, `{n}` / `{list}` / `{old}` — число,\n'
            '  список, старая цена.\n'
            '- `<br>`, `<span>`, `<a href>` — разметка, её оставить.\n'
            '- Названия блюд, разделов меню и адреса точек берутся из прежнего словаря меню (`MENU_TR.kk` в `index.html`), '
            'в этот список не входят — кроме новых разделов (`KK_REVIEW_SECTIONS`: %s), их правят прямо в `MENU_TR.kk`.\n\n' % ', '.join('«%s»' % x for x in KK_REVIEW_SECTIONS) +
            '| Ключ | Где на сайте | Текст |\n|---|---|---|\n' + '\n'.join(rows) + '\n')


def with_hreflang(html):
    new = HREF_MARK + '\n' + hreflang(HOME) + '\n<!-- /hreflang -->\n'
    m = HREF_RE.search(html)
    if m:
        return html[:m.start()] + new + html[m.end():]
    anchor = '<link rel="canonical" href="%s">\n' % SITE
    if anchor not in html:
        sys.exit('seo_jsonld: нет <link rel="canonical"> главной — некуда поставить hreflang')
    return html.replace(anchor, anchor + new, 1)


# ── /llms.txt ──

def llms(html):
    bs, en, insta = branches(html), tr_en(html), instagram(html)
    short = lambda b: re.sub(r'^\d+\s*·\s*', '', b['n'])
    hours_en = lambda h: 'open 24/7' if h == '24/7' else h.replace('ежедневно', 'daily')
    cafes = [b for b in bs if b['hours'] == '24/7']
    rest = [b for b in bs if b['hours'] != '24/7']
    amen = lambda b, l: ''.join('; ' + ', '.join(x) for x in [tag_labels(html, b, l)] if x)
    namaz = [short(b) for b in tag_places(html, 'namaz')]
    ru_points = '\n'.join('- %s — %s, Алматы — %s%s' % (short(b), b['addr'], hours_ru(b['hours']), amen(b, 'ru')) for b in bs)
    kids = kids_places(html)
    missing = [x for x in [y for b in bs for y in (short(b), b['addr'])] + kids if x not in en]
    missing += [short(b) for b in tag_places(html, 'namaz') if short(b) not in en]
    if missing:
        sys.exit('seo_jsonld: нет английского перевода в MENU_TR.en для %s — допишите словарь' % ', '.join(missing))
    en_points = '\n'.join('- %s — %s, Almaty — %s%s' % (en[short(b)], en[b['addr']], hours_en(b['hours']), amen(b, 'en'))
                          for b in bs)
    links_ru = '\n'.join([
        '- [Сайт](%s): адреса точек, бронь столика в WhatsApp или по телефону, меню с фото и составом блюд' % SITE,
        '- [Меню и цены текстом](%s): кофейни и bakery to go, цены в тенге' % MENU_URL,
        '- [Частые вопросы](%s#faq)' % SITE,
        '- [Сайт на казахском](%s) и [меню на казахском](%s)' % (HOME['kk'], MENU['kk']),
        '- [Сайт на английском](%s) и [меню на английском](%s)' % (HOME['en'], MENU['en']),
        '- [Заказ онлайн и приложение](%s)' % ORDER_URL] + ['- [Instagram](%s)' % u for u in insta])
    links_en = '\n'.join([
        '- [Website in English](%s): locations, table booking via WhatsApp or phone, FAQ' % HOME['en'],
        '- [Menu with prices](%s): cafés and bakery to go, prices in KZT' % MENU['en'],
        '- [Menu with photos](%s%s): interactive menu on the main site, in English' % (SITE, MENU_HASH['en']),
        '- Also in [Kazakh](%s) and [Russian](%s)' % (HOME['kk'], SITE),
        '- [Order online / app](%s)' % ORDER_URL] + ['- [Instagram](%s)' % u for u in insta])
    rest_ru = ''.join(', %s — %s' % (short(b).split(' · ')[0], b['hours']) for b in rest)
    rest_en = ''.join(', %s — %s' % (short(b).split(' · ')[0], hours_en(b['hours'])) for b in rest)
    return '''# Del Cappuccino

> Кофейни Del Cappuccino в Алматы: %(cafes)s круглосуточно (24/7)%(rest_ru)s. Завтраки весь день, продукция сертифицирована КМДБ Halal (halaldamu.kz).

Детская зона — в %(kids_ru)s. Для спокойных встреч — VIP-залы и кабинки, намазхана — в %(namaz_ru)s. Банкеты — для компании до 40 человек. Меню на сайте — на казахском, русском и английском.

## Точки

%(ru_points)s

## Ссылки

%(links_ru)s

## English

> Del Cappuccino cafés in Almaty: %(cafes_en)d open 24/7%(rest_en)s. Breakfast all day; products certified halal by KMDB (halaldamu.kz).

Kids' area at %(kids_en)s. VIP rooms and booths for quiet meetings; a prayer room (namazkhana) at %(namaz_en)s. Banquets for groups of up to 40 guests. The menu on the website is available in Kazakh, Russian and English.

### Locations

%(en_points)s

### Links

%(links_en)s
''' % {'cafes': '%d %s' % (len(cafes), plural(len(cafes), 'кофейня', 'кофейни', 'кофеен')), 'rest_ru': rest_ru,
       'ru_points': ru_points, 'links_ru': links_ru, 'cafes_en': len(cafes), 'rest_en': rest_en,
       'en_points': en_points, 'links_en': links_en,
       'kids_ru': and_join(kids), 'kids_en': and_join([en[k] for k in kids], 'and'),
       'namaz_ru': and_join(namaz), 'namaz_en': and_join([en[k] for k in namaz], 'and')}


# ── запись ──

def with_faq(html):
    new = faq_block(faq(html))
    m = FAQ_RE.search(html)
    if m:
        return html[:m.start()] + new + html[m.end():]
    if FAQ_BEFORE not in html:
        sys.exit('seo_jsonld: нет якоря %s — некуда вставить «Частые вопросы»' % FAQ_BEFORE)
    return html.replace(FAQ_BEFORE, new + '\n' + FAQ_BEFORE, 1)


def card_extra(html, b, lang):
    """строки карточки точки из tools/branch_facts.json: описание (у Promenade) и удобства через «·»"""
    e = lambda s: H.escape(s, quote=False)
    pf = point_facts(html)[bnum(b)]
    out = ''
    if 'about' in pf:
        out += '      <p class="loc-about">%s</p>\n' % e(pf['about'][lang])
    tags = tag_labels(html, b, lang)
    if tags:
        out += '      <p class="loc-amen">%s</p>\n' % ' · '.join('<span>%s</span>' % e(x) for x in tags)   # перенос только между метками
    return out


def js_str(s):
    """строка внутри '…' в JS: обратная косая и апостроф экранируются (название точки с ' не сломает onclick)"""
    return s.replace('\\', '\\\\').replace("'", "\\'")


def js_attr(s):
    """то же для вставки прямо в атрибут onclick="…": JS-экранирование, потом HTML (& < > ")"""
    return H.escape(js_str(s), quote=False).replace('"', '&quot;')


# Значки кнопок карточки точки (правки владельца 31.10, вторая порция): метка на карте и трубка — Lucide 0.460.0 (ISC),
# WhatsApp — Simple Icons 13.21.0 (CC0); один спрайт на страницу, кнопки ссылаются <use href="#i-…">. Лицензии — docs/LICENSES-media.md
ICONS_MARK = '<!-- значки кнопок (SVG-спрайт: Lucide ISC, Simple Icons CC0) — собирает tools/seo_jsonld.py, руками не править -->'
# Соцсети (правки владельца 31.10, третья порция): ряд круглых значков в блоке «загляните на кофе» на /, /kk/, /en/ и sameAs
# организации в JSON-LD. Событие — как у прежней ссылки на Instagram (cta_instagram) с параметром сети net.
SOCIAL = (('instagram', 'Instagram', 'https://instagram.com/del.cappuccino', 'ig'),
          ('youtube', 'YouTube', 'https://www.youtube.com/@DelCappuccino', 'yt'),
          ('threads', 'Threads', 'https://www.threads.com/@del.cappuccino', 'th'))
SOCIAL_MARK = '<!-- соцсети: значки (Simple Icons CC0) — собирает tools/seo_jsonld.py из SOCIAL, руками не править -->'
SOCIAL_RE = re.compile(re.escape(SOCIAL_MARK) + r'\n.*?<!-- /соцсети -->\n', re.S)
ICONS_RE = re.compile(re.escape(ICONS_MARK) + r'\n.*?<!-- /значки -->\n', re.S)
IG_D = 'M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077'
YT_D = 'M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z'
TH_D = 'M12.186 24h-.007c-3.581-.024-6.334-1.205-8.184-3.509C2.35 18.44 1.5 15.586 1.472 12.01v-.017c.03-3.579.879-6.43 2.525-8.482C5.845 1.205 8.6.024 12.18 0h.014c2.746.02 5.043.725 6.826 2.098 1.677 1.29 2.858 3.13 3.509 5.467l-2.04.569c-1.104-3.96-3.898-5.984-8.304-6.015-2.91.022-5.11.936-6.54 2.717C4.307 6.504 3.616 8.914 3.589 12c.027 3.086.718 5.496 2.057 7.164 1.43 1.783 3.631 2.698 6.54 2.717 2.623-.02 4.358-.631 5.8-2.045 1.647-1.613 1.618-3.593 1.09-4.798-.31-.71-.873-1.3-1.634-1.75-.192 1.352-.622 2.446-1.284 3.272-.886 1.102-2.14 1.704-3.73 1.79-1.202.065-2.361-.218-3.259-.801-1.063-.689-1.685-1.74-1.752-2.964-.065-1.19.408-2.285 1.33-3.082.88-.76 2.119-1.207 3.583-1.291a13.853 13.853 0 0 1 3.02.142c-.126-.742-.375-1.332-.75-1.757-.513-.586-1.308-.883-2.359-.89h-.029c-.844 0-1.992.232-2.721 1.32L7.734 7.847c.98-1.454 2.568-2.256 4.478-2.256h.044c3.194.02 5.097 1.975 5.287 5.388.108.046.216.094.321.142 1.49.7 2.58 1.761 3.154 3.07.797 1.82.871 4.79-1.548 7.158-1.85 1.81-4.094 2.628-7.277 2.65Zm1.003-11.69c-.242 0-.487.007-.739.021-1.836.103-2.98.946-2.916 2.143.067 1.256 1.452 1.839 2.784 1.767 1.224-.065 2.818-.543 3.086-3.71a10.5 10.5 0 0 0-2.215-.221z'
_LUCIDE = ' viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
ICONS = ('<svg class="icons" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
         '<symbol id="i-pin"%s><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/>'
         '<circle cx="12" cy="10" r="3"/></symbol>'
         '<symbol id="i-phone"%s><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 '
         '4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 '
         '2.81.7A2 2 0 0 1 22 16.92z"/></symbol>'
         '<symbol id="i-wa" viewBox="0 0 24 24" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 '
         '1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 '
         '0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 '
         '1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 '
         '9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 '
         '11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 '
         '11.821 0 00-3.48-8.413Z"/></symbol>'
         # Instagram, YouTube, Threads — Simple Icons 13.21.0 (CC0), ряд соцсетей в блоке «загляните на кофе»
         '<symbol id="i-ig" viewBox="0 0 24 24" fill="currentColor"><path d="%s"/></symbol>'
         '<symbol id="i-yt" viewBox="0 0 24 24" fill="currentColor"><path d="%s"/></symbol>'
         '<symbol id="i-th" viewBox="0 0 24 24" fill="currentColor"><path d="%s"/></symbol></svg>') % (_LUCIDE, _LUCIDE, IG_D, YT_D, TH_D)
# значки карточек «Место для ваших планов» — свой набор (tools/feature_icons.py), в тот же спрайт
ICONS = ICONS.replace('</svg>', feature_icons.symbols() + '</svg>')
# «три полоски» для плавающей кнопки «меню» на телефоне (свой, три линии)
ICONS = ICONS.replace('</svg>', '<symbol id="i-menu"%s><path d="M4 7h16M4 12h16M4 17h16"/></symbol></svg>' % _LUCIDE)
# лупа (поиск по меню) — своя, линиями. owner 16.12: app style — no «photo» mark at menu rows any more, symbol i-photo removed
ICONS = ICONS.replace('</svg>', '<symbol id="i-search"%s><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 20 20"/></symbol></svg>' % _LUCIDE)


def icon_link(cls, href, label, onclick, icon, blank=True):
    """круглая кнопка-значок карточки точки: aria-label и title на языке страницы, значок — <use> из спрайта ICONS"""
    a = lambda x: H.escape(x, quote=False).replace('"', '&quot;')
    return ('<a class="%s" href="%s"%s%s aria-label="%s" title="%s"><svg class="ic" aria-hidden="true" focusable="false"><use href="#i-%s"/></svg></a>'
            % (cls, a(href), ' target="_blank" rel="noopener"' if blank else '', onclick, a(label), a(label), icon))


def feature_icon(i):
    """значок i-й карточки «Формата» (порядок — как карточки: 24/7, завтраки, детская, VIP, банкеты, намазхана)"""
    return '<svg class="f-ic" aria-hidden="true" focusable="false"><use href="#%s"/></svg>' % feature_icons.FEATURE_IDS[i]


def social_row():
    """ряд круглых значков соцсетей: aria-label и title — название сети, новая вкладка, событие cta_instagram {net}"""
    return ('  <div class="social">\n' + '\n'.join(
        '    ' + icon_link('ib so', url, name, ' onclick="track(\'cta_instagram\',{net:\'%s\'})"' % key, ic) for key, name, url, ic in SOCIAL)
            + '\n  </div>\n')


def with_social(html):
    m = SOCIAL_RE.search(html)
    if not m:
        sys.exit('seo_jsonld: в блоке «загляните на кофе» нет маркеров «%s … <!-- /соцсети -->»' % SOCIAL_MARK[:40])
    return html[:m.start()] + SOCIAL_MARK + '\n' + social_row() + '<!-- /соцсети -->\n' + html[m.end():]


def with_icons(html):
    m = ICONS_RE.search(html)
    if not m:
        sys.exit('seo_jsonld: на главной нет маркеров спрайта значков «%s … <!-- /значки -->»' % ICONS_MARK[:40])
    return html[:m.start()] + ICONS_MARK + '\n' + ICONS + '\n<!-- /значки -->\n' + html[m.end():]


LOC_MARK = '<!-- Точки: из BRANCHES собирает tools/seo_jsonld.py — видны без JS поисковикам и ИИ, руками не править -->'
LOC_RE = re.compile(re.escape(LOC_MARK) + r'\n.*?<!-- /точки -->\n', re.S)


def wa_link(html, b):
    """как branchWa/waLink окна выбора филиала (код главной — tools/home.js): wa.me/<цифры телефона>?text=<encodeURIComponent(b.wa
    || текст по умолчанию + адрес)>; html — главная (параметр — для прежних вызовов)"""
    m = re.search(r"function branchWa\(b\)\{return waLink\(b\.phone,\(b\.wa\|\|'((?:[^'\\]|\\.)*)'\)\+b\.addr\)\}", read(HOME_SRC) or '')
    if not m:
        sys.exit('seo_jsonld: branchWa в tools/home.js записан иначе — обновите wa_link, чтобы ссылки WhatsApp в карточках совпадали с окном')
    default = unq(m.group(1))
    return 'https://wa.me/%s?text=%s' % (re.sub(r'\D', '', b['phone']), quote((b['wa'] or default) + b['addr'], safe="-_.!~*'()"))


def loc_card(html, b, c):
    """карточка точки (owner 16.12: app style): название и часы пилюлей («24/7» или «07:00–22:00»), адрес (h3), строка
    bakery, описание и удобства из tools/branch_facts.json, кнопки — позвонить, WhatsApp, маршрут; у bakery ещё «Меню».
    Точку карточки скрипты находят по ссылке tel:. c — lang_ctx: подписи и перевод на языке страницы"""
    lang, e = c['lang'], lambda s: H.escape(s, quote=False)
    a = lambda s: e(s).replace('"', '&quot;')       # атрибут в "…": одинарные кавычки onclick оставляем как есть
    if lang == 'ru':
        call, route, menu, note = 'Позвонить', 'Маршрут', 'Меню', b['note']
        wa = wa_link(html, b)
    else:
        P = c['d']['page']
        need(c, [short(b), b['addr']] + ([b['note']] if b['note'] and b['note'] not in c['d']['branch_note'] else []))
        call, route, menu = P['call'], P['route'], P['card_menu']
        note = c['d']['branch_note'].get(b['note'], T(c, b['note'])) if b['note'] else ''
        wa = 'https://wa.me/%s?text=%s' % (re.sub(r'\D', '', b['phone']),
                                           quote((c['d']['wa_togo'] if b['wa'] else c['d']['wa_book']) + T(c, b['addr']), safe="-_.!~*'()"))
    ev = lambda name: ' onclick="track(\'%s\',{branch:\'%s\'})"' % (name, js_attr(b['n']))
    btn = lambda cls, href, name, icon, label, blank: ('<a class="btn xs secondary%s" href="%s"%s%s><svg class="ic" aria-hidden="true" focusable="false">'
                                                       '<use href="#i-%s"/></svg>%s</a>' % (cls, a(href), ' target="_blank" rel="noopener"' if blank else '',
                                                                                          ev(name), icon, e(label)))
    links = [btn('', 'tel:' + b['phone'], 'loc_call', 'phone', call, False), btn(' wa', wa, 'loc_wa', 'wa', 'WhatsApp', True),
             btn('', b['route'], 'loc_route', 'pin', route, True)]
    if b['menu']:
        hash_ = '#menu-togo' if b['menu'] == 'togo' else '#menu'
        links.append('<a class="btn xs" href="%s"%s>%s</a>' % (
            (hash_, ' onclick="%s"' % a("event.preventDefault();track('loc_menu',{branch:'%s'});openMenu('%s')" % (js_str(b['n']), b['menu'])), e(menu))
            if lang == 'ru' else ('/%s-%s' % (hash_, lang), ev('loc_menu'), e(menu))))
    hrs = re.search(r'\d\d:\d\d\s*[–-]\s*\d\d:\d\d', b['hours'])
    return ('    <div class="loc-card">\n      <div class="lc-head"><small>%s</small><span class="lc-hrs">%s</span></div>\n      <h3>%s</h3>\n'
            '%s%s      <div class="loc-links">\n        %s\n      </div>\n    </div>'
            % (e(T(c, short(b))), hrs.group(0) if hrs else e(b['hours']), e(T(c, b['addr'])),
               '      <p class="loc-meta">%s</p>\n' % e(note) if note else '', card_extra(html, b, lang), '\n        '.join(links)))


def loc_cards(html):
    """карточки точек главной — из BRANCHES, видны без JS поисковикам и ИИ"""
    c = lang_ctx(html, 'ru')
    return LOC_MARK + '\n' + '\n'.join(loc_card(html, b, c) for b in branches(html)) + '\n<!-- /точки -->\n'


def with_loc(html):
    m = LOC_RE.search(html)
    if not m:
        sys.exit('seo_jsonld: в #loc-grid нет маркеров «%s … <!-- /точки -->»' % LOC_MARK)
    return html[:m.start()] + loc_cards(html) + html[m.end():]


# ── Кнопка «Заказать в приложении» (owner 16.12: inactive until the iPhone app). Приложение пока только на Android — кнопка
# видна, но неактивна: <button disabled> с «скоро», без ссылки и без track('cta_order'). Включить, когда выйдет версия для
# iPhone: ORDER_ON = True (одна правка) и пересобрать — на /, /kk/, /en/ встанет ссылка ORDER_URL с событием cta_order.
# Одна форма с текстовыми меню (главный, 16.12): <button type="button" class="btn secondary" disabled>Заказать в приложении
# <small>скоро</small></button>. Кнопки главной находит по подписи и пересобирает with_order; /kk/ и /en/ — lang_page.
ORDER_ON = False
ORDER_RE = re.compile(r'<(a|button)\b[^>]*>Заказать в приложении(?: <small>[^<]*</small>)?</\1>')


def order_btn(lang):
    """кнопка заказа: неактивная (ORDER_ON = False) — «Заказать в приложении скоро», активная — ссылка на ORDER_URL"""
    d = i18n()[lang]['home']
    if ORDER_ON:
        return ('<a class="btn secondary" href="%s" target="_blank" rel="noopener" onclick="track(\'cta_order\')">%s</a>'
                % (ORDER_URL, d['order']))
    return '<button type="button" class="btn secondary" disabled>%s <small>%s</small></button>' % (d['order'], d['soon'])


def with_order(html):
    if not ORDER_RE.search(html):
        sys.exit('seo_jsonld: на главной нет кнопки «Заказать в приложении» — with_order находит её по подписи')
    return ORDER_RE.sub(lambda m: order_btn('ru'), html)


# ── Акция «Курица гриль» в блоке «акции» на /, /kk/, /en/ — карточка приложения (owner 16.12: app style): видео, затемнение
# снизу, лимонная наклейка, название, «смотреть в меню», старая цена зачёркнута, новая — в лимонной пилюле. Цены — из
# MENU_KITCHEN (p и old), название на kk/en — MENU_TR, подписи — tools/pages_i18n.json (home у ru/kk/en). Вся карточка —
# ссылка на гриль в меню главной: на / — openGrill(), на /kk/ и /en/ — /#menu-grill-<язык>. Видео — по видимости (VIDEO_JS),
# без JS и при reduced-motion — постер.
# Подписку не продаём (владелец 16.12: «кофейную подписку не продаем еще»): плитки подписки и её кода больше нет; клип налива
# кофе (tools/build_sub_video.py, файлы в assets/) был в hero главных; с 16.12 (fixes-1612) hero — вертикальный клип из
# приложения (tools/build_hero_video.py), старые файлы налива остаются в assets/.
PROMO_MARK = '<!-- Акция «Курица гриль» — карточка приложения; собирает tools/seo_jsonld.py (цены — из MENU_KITCHEN), руками не править -->'
PROMO_RE = re.compile(re.escape(PROMO_MARK) + r'\n.*?<!-- /акция -->\n', re.S)
GRILL = 'Курица гриль'
GRILL_VIDEO = {'mp4': 'assets/grill-closeup.701739c2.mp4', 'poster': 'assets/grill-poster.29bffe58.webp', 'w': 910, 'h': 512}   # poster 1280×720 (fixes-1612): tools/build_hero_video.py --grill-poster


def price_t(p):
    """цена на карточке: «3 990 ₸»; у нескольких объёмов — первая"""
    return fmt_p(str(p).split('/')[0]) + ' ₸'


def promo_card(html, lang):
    it = next((x for sec in sections(html, 'MENU_KITCHEN') for x in sec['items'] if x['n'] == GRILL), None)
    if not it:
        sys.exit('seo_jsonld: в MENU_KITCHEN нет «%s» — карточку акции не собрать' % GRILL)
    d, e = i18n()[lang]['home'], lambda s: H.escape(s, quote=False)
    name = GRILL if lang == 'ru' else tr_dict(html, lang)[GRILL]
    new, old = price_t(it['p']), price_t(it['old']) if it['old'] else ''
    label = (d['promo_label'] if old else '{name}, {new} — {more}').format(name=name, new=new, old=old, more=d['more'])
    root = '' if lang == 'ru' else '/'
    href, click = ('%s-%s' % ('/' + GRILL_HASH, lang), "track('cta_grill')") if lang != 'ru' else (GRILL_HASH, 'event.preventDefault();openGrill()')
    V = GRILL_VIDEO
    return ('    <div id="%s">\n' % PROMO_NY_ID +
            '    <a class="promo-card grill-promo" href="%s" onclick="%s" aria-label="%s">\n'
            '      <video class="grill-video" poster="%s%s" width="%d" height="%d" muted loop playsinline preload="none" tabindex="-1" aria-hidden="true">'
            '<source src="%s%s" type="video/mp4"></video>\n'
            '      <span class="sticker">%s</span>\n'
            '      <span class="pc-cap" aria-hidden="true"><span><b class="t-big">%s</b><small>%s</small></span>'
            '<span class="grill-price">%s<span class="sale">%s</span></span></span>\n'
            '    </a>\n'
            '    </div>\n'
            '%s\n'
            % (href, click, H.escape(label), root, V['poster'], V['w'], V['h'], root, V['mp4'], e(d['sticker']), e(name), e(d['more']),
               '<s>%s</s>' % old if old else '', new, promo_tag(html)))


def with_promo(html):
    m = PROMO_RE.search(html)
    if not m:
        sys.exit('seo_jsonld: в блоке «акции» главной нет маркеров «%s … <!-- /акция -->»' % PROMO_MARK[:40])
    return html[:m.start()] + PROMO_MARK + '\n' + promo_card(html, 'ru') + '<!-- /акция -->\n' + html[m.end():]


# ── New Year sets in «акции» (owner 18.12.2026) — data tools/promo_ny.json, pictures tools/build_promo_ny.py, code tools/promo.js
# The page gets only the row <div id="novyi-god"> around the grill card and the tag of assets/promo.<hash>.js right after it
# (/kk/ has ~200 B left): the cards, their CSS and the dates live in that file and appear only while the promo runs. The id is
# the direct link https://tap.delcappuccino.kz/#novyi-god (owner 18.12: it runs in paid ads — frozen, never rename it): it
# lands on «акции» with or without JS, before, during and after the promo. The build refuses while a set has no price or
# items, an item has no name or amount, or a picture is not built (python3 tools/build_promo_ny.py).
PROMO_NY_JSON = os.path.join(ROOT, 'tools', 'promo_ny.json')
PROMO_NY_SRC = os.path.join(ROOT, 'tools', 'promo.js')
PROMO_NY_ID = 'novyi-god'
PROMO_NY_CSS = (
    '#novyi-god.ny{display:flex;gap:var(--s-12);overflow-x:auto;scroll-snap-type:x mandatory;margin:var(--s-12) calc(-1 * var(--s-24)) 0;'
    'padding:0 var(--s-24) var(--s-4);scroll-padding:0 var(--s-24);scrollbar-width:none;overscroll-behavior-x:contain}'
    '#novyi-god.ny::-webkit-scrollbar{display:none}'
    '#novyi-god.ny>*{flex:0 0 min(86%,380px);margin-top:0;scroll-snap-align:start}'
    '#novyi-god.ny .promo-card{height:auto;min-height:240px}'
    '.ny-card{display:flex;flex-direction:column;overflow:hidden;border-radius:var(--r-lg);background:var(--c-surface)}'
    '.ny-pic{position:relative;aspect-ratio:4/5;background:#5A0C12}'
    '.ny-pic img{position:absolute;inset:0;width:100%;height:100%;display:block}'
    '.ny-b{flex:1;display:flex;flex-direction:column;padding:var(--s-16)}'
    '.ny-b h3{display:flex;align-items:center;gap:var(--s-8);font-size:var(--fs-title);line-height:var(--lh-title)}'
    '.ny-sf{flex:none;width:20px;height:20px;fill:none;stroke:var(--c-danger);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}'
    '.ny-by{color:var(--c-muted);font-size:var(--fs-small);line-height:var(--lh-small)}'
    '.ny-list{margin:var(--s-8) 0 0;padding:0;list-style:none;font-size:var(--fs-small);line-height:var(--lh-small)}'
    '.ny-list li{display:inline}'
    ".ny-list li+li::before{content:' · ';color:var(--c-muted)}"
    '.ny-list b{font-weight:500;color:var(--c-muted);white-space:nowrap}'
    '.ny-list .g b{color:var(--c-danger)}'
    '.ny-pr{margin-top:auto;padding-top:var(--s-16)}'
    '.ny-pr b{display:inline-flex;align-items:center;height:40px;padding:0 14px;border-radius:var(--r-pill);background:var(--c-highlight);'
    'color:var(--c-on-highlight);font-size:var(--fs-price);line-height:var(--lh-price);font-weight:600}'
    '.ny-wa{width:100%;margin-top:var(--s-12);text-transform:none}'
    '.ny-br{min-height:var(--h-touch);display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:0 var(--s-4);'
    'color:var(--c-muted);font-size:var(--fs-small);line-height:var(--lh-small);text-align:center}'
    '.ny-br b{color:var(--c-text);font-weight:500}'
    '.ny-ch{min-height:var(--h-touch);padding:0 var(--s-4);border:0;background:none;color:var(--c-accent);font:inherit;font-weight:500;cursor:pointer}'
    '.ny-dots{display:flex;justify-content:center;margin-top:var(--s-4)}'
    '.ny-dots button{display:grid;place-items:center;width:28px;height:28px;padding:0;border:0;background:none;cursor:pointer}'
    ".ny-dots button::after{content:'';width:8px;height:8px;border-radius:var(--r-pill);background:var(--c-text-disabled)}"
    '.ny-dots button[aria-current]::after{width:20px;background:var(--c-accent)}'
    '.ny-dlg{width:100%;max-width:480px;margin:auto auto 0;padding:0;border:0;border-radius:var(--r-sheet) var(--r-sheet) 0 0;'
    'background:var(--c-bg);color:var(--c-text)}'
    '.ny-dlg::backdrop{background:var(--c-scrim)}'
    '.ny-dlg>div{display:grid;gap:var(--s-8);padding:var(--s-24) var(--s-16) calc(var(--s-16) + env(safe-area-inset-bottom))}'
    '.ny-dlg h3{margin-bottom:var(--s-8);font-size:var(--fs-title);line-height:var(--lh-title)}'
    '.ny-dlg .btn.secondary{flex-direction:column;align-items:flex-start;gap:0;text-align:left;text-transform:none}'
    '.ny-dlg small{color:var(--c-muted);font-size:var(--fs-small);line-height:var(--lh-small)}'
    '@media(max-width:680px){#novyi-god.ny{margin:var(--s-12) calc(-1 * var(--s-16)) 0;padding:0 var(--s-16) var(--s-4);scroll-padding:0 var(--s-16)}}'
    '@media(min-width:640px){.ny-dlg{margin:auto;border-radius:var(--r-sheet)}}'
    '@media(min-width:1024px){#novyi-god.ny{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s-16);overflow:visible;'
    'margin:var(--s-16) 0 0;padding:0}#novyi-god.ny .promo-card{grid-column:1/-1;height:380px}.ny-dots{display:none}}')
PROMO_NY_CSS_END = ('.ny-end{margin:var(--s-12) 0 0;padding:var(--s-12) var(--s-16);border-radius:var(--r-md);background:var(--c-surface);'
                    'color:var(--c-muted);font-size:var(--fs-small);line-height:var(--lh-small)}')


def promo_ny():
    """tools/promo_ny.json, checked: exit while a set has no price or items, an item has no name or amount, a picture is missing"""
    import build_promo_ny as bp
    with open(PROMO_NY_JSON, encoding='utf-8') as f:
        data = json.load(f)
    bad = bp.problems(data)
    for s in data.get('sets') or []:
        b = s.get('built') or {}
        for k in ('img', 'img2x'):
            if not b.get(k) or not os.path.isfile(os.path.join(ROOT, b[k])):
                bad.append('set %s: picture %s is not built — python3 tools/build_promo_ny.py' % (s.get('n'), k))
    for k in ('start', 'end'):
        if data.get(k) is not None and not re.fullmatch(r'20\d\d-[01]\d-[0-3]\d', str(data[k])):
            bad.append('%s: «YYYY-MM-DD» or null, not %r' % (k, data[k]))
    if data.get('id') != PROMO_NY_ID:
        bad.append('id: the direct link /#%s is frozen (paid ads) — not %r' % (PROMO_NY_ID, data.get('id')))
    for l in LANGS:
        for k, v in ((data.get('ui') or {}).get(l) or {'ui': None}).items():
            if not v:
                bad.append('ui.%s.%s is empty' % (l, k))
    if bad:
        sys.exit('seo_jsonld: the New Year promo is not ready to publish (tools/promo_ny.json):\n  ' + '\n  '.join(bad))
    return data


def promo_ny_data(html):
    """the data of assets/promo.<hash>.js: texts in ru/kk/en, the set pictures and their size, branches with addresses on the
    three languages (MENU_TR), phone and geo (BRANCHES)"""
    data = promo_ny()
    bs = {bnum(b): b for b in branches(html)}
    ctx = {l: lang_ctx(html, l) for l in LANGS}
    br = []
    for n in data['branches']:
        b = bs.get(n)
        if not b:
            sys.exit('seo_jsonld: tools/promo_ny.json branches: no branch %r in BRANCHES' % n)
        for l in LANGS:
            need(ctx[l], [short(b), b['addr']])
        br.append([n, b['phone'], {l: T(ctx[l], b['addr']) for l in LANGS}, {l: T(ctx[l], short(b)) for l in LANGS}, b['geo']])
    sets = [{'n': s['n'], 'p': s['price'], 'by': s['by'], 'img': s['built']['img'], 'img2x': s['built']['img2x'], 'w': s['built']['w'],
             'h': s['built']['h'], 'it': [[it['id'], it['qty'], it['unit'], 1 if it.get('gift') else 0] for it in s['items']]}
            for s in data['sets']]
    used = {it[0] for s in sets for it in s['it']}
    items = {k: {l: v[l] for l in LANGS} for k, v in data['items'].items() if k in used}
    return {'id': data['id'], 'start': data['start'], 'end': data['end'], 'ui': data['ui'], 't': data['title'], 'o': data['order'],
            'u': data['units'], 'it': items, 's': sets, 'br': br, 'css': PROMO_NY_CSS, 'css_end': PROMO_NY_CSS_END}


def promo_js(html):
    """(path, text) of assets/promo.<hash>.js: tools/promo.js without comments and indents, the data instead of __NY__"""
    body = simple_js(read(PROMO_NY_SRC), 'tools/promo.js')
    if body.count('__NY__') != 1:
        sys.exit('seo_jsonld: tools/promo.js needs one place for the data __NY__')
    data = promo_ny_data(html)
    texts = [v for k, v in data.items() if k in ('ui', 't', 'o', 'it', 'br')]
    for t in re.findall(r'"((?:[^"\\]|\\.)*)"', dumps(texts)):
        if re.search(r'[<>&]', t):
            sys.exit('seo_jsonld: tools/promo_ny.json — no <, > or & in texts (they go into the page as HTML): %r' % t)
    return js_asset('promo', '/* New Year sets in «акции». Built by tools/seo_jsonld.py from tools/promo.js and tools/promo_ny.json — do not edit */\n'
                    + body.replace('__NY__', dumps(data)) + '\n')


def promo_tag(html):
    return js_tag(promo_js(html)[0])


# ── Хиты меню (owner 16.12: app style): полка на /, /kk/, /en/ — позиции с пометкой «хит» (m:['hit'] в MENU_*), у которых
# в menu/cards.json есть фото (img480, файл на месте). Без ручного списка: пометку ставят в меню — полка меняется при сборке.
# По одной позиции из раздела, разделы бара и кухни по очереди (бар → кухня → десерты), не больше HITS_MAX. Нажатие: на / —
# карточка блюда в меню (openDish в tools/home.js). On /kk/ and /en/ — the same dish card in the page language: a link to
# the home page /#menu-<lang>/<name>[/<section>] (dish_href below, DISH_HASH in tools/home.js; owner 16.12: app style).
HITS_MARK = '<!-- Хиты меню: позиции с пометкой «хит» и фото — собирает tools/seo_jsonld.py из MENU_* и menu/cards.json, руками не править -->'
HITS_RE = re.compile(re.escape(HITS_MARK) + r'\n.*?<!-- /хиты -->\n', re.S)
HITS_MAX = 10
CARDS_JSON = os.path.join(ROOT, 'menu', 'cards.json')


def hits(html):
    """[(раздел, позиция, карточка)] полки «хиты меню»"""
    with open(CARDS_JSON, encoding='utf-8') as f:
        cards = json.load(f)
    per = []
    for name in ('MENU_BAR', 'MENU_KITCHEN', 'MENU_DESSERT'):
        got = []
        for sec in sections(html, name):
            for it in sec['items']:
                card = cards.get(it['n'] + ' @ ' + sec['t']) or cards.get(it['n']) or {}
                if 'hit' in it['m'] and card.get('img480') and os.path.isfile(os.path.join(ROOT, card['img480'])):
                    got.append((sec['t'], it, card))
                    break
        per.append(got)
    out = [x for row in zip(*[g + [None] * (max(map(len, per)) - len(g)) for g in per]) for x in row if x]
    return out[:HITS_MAX]


def hash_part(s):
    """a part of the mark #menu-kk/<…>: ASCII outside the unreserved set — %XX (so «/», «%», quotes, spaces), other letters
    as they are (the browser percent-encodes them in location.hash; home.js decodes with decodeURIComponent)"""
    return ''.join(c if ord(c) > 127 or c.isalnum() or c in '-._~' else quote(c, safe='') for c in s)


def dish_href(lang, name, sec, card_keys):
    """link of a hit tile on /kk/ and /en/: the home page menu in that language with the dish card open; the section only
    when the card key is «name @ section» (as cardKey in tools/home.js)"""
    tail = '/' + hash_part(sec) if (name + ' @ ' + sec) in card_keys else ''
    return '/%s/%s%s' % (MENU_HASH[lang], hash_part(name), tail)


def hits_block(html, lang):
    c, d, e = lang_ctx(html, lang), i18n()[lang]['home'], lambda s: H.escape(s, quote=False)
    menu = MENU_HASH['ru'] if lang == 'ru' else '/' + MENU_HASH[lang]
    with open(CARDS_JSON, encoding='utf-8') as f:
        keys = set(json.load(f))
    tiles = []
    for sec, it, card in hits(html):
        need(c, [it['n']])
        p = str(it['p'])
        price = d['from'].format(p=price_t(p)) if '/' in p else price_t(p)
        w, h = card['ar']
        click = ("event.preventDefault();track('cta_menu',{src:'hit'});openDish('%s','%s',this)" % (js_attr(it['n']), js_attr(sec))
                 if lang == 'ru' else "track('cta_menu',{src:'hit'})")
        # owner 16.12 «картинки стали слишком пережаты»: the tile (148×185 CSS, a square photo covers it at 185 px) needs ~555 px
        # on a DPR-3 phone — more than the 480 file. Full photo as the 2x candidate (src stays the 1x one): 1x screens keep 480,
        # high-DPR screens take the full one. x-form, not «480w, 899w» + sizes: /kk/ has ~700 B left, that form costs 1.4 KB
        root = '' if lang == 'ru' else '/'
        tiles.append('    <a class="hit" href="%s" onclick="%s"><span class="ph"><img src="%s%s" srcset="%s%s 2x" width="480" height="%d" loading="lazy" decoding="async" alt=""></span>'
                     '<span class="t-name">%s</span><b class="t-price">%s</b></a>'
                     % (menu if lang == 'ru' else dish_href(lang, it['n'], sec, keys), click, root, card['img480'], root, card['img'], round(480 * h / w), e(T(c, it['n'])), price))
    more = ("event.preventDefault();track('cta_menu',{src:'hits'});openMenu()" if lang == 'ru' else "track('cta_menu',{src:'hits'})")
    return ('<section class="hits sec" id="hits" aria-labelledby="hits-h">\n'
            '  <div class="row-head shell"><h2 id="hits-h">%s</h2><a class="more" href="%s" onclick="%s">%s ›</a></div>\n'
            '  <div class="hit-row">\n%s\n  </div>\n</section>\n' % (e(d['hits_h2']), menu, more, e(d['hits_all']), '\n'.join(tiles)))


def with_hits(html):
    m = HITS_RE.search(html)
    if not m:
        sys.exit('seo_jsonld: на главной нет маркеров «%s … <!-- /хиты -->»' % HITS_MARK[:40])
    return html[:m.start()] + HITS_MARK + '\n' + hits_block(html, 'ru') + '<!-- /хиты -->\n' + html[m.end():]


# ── Видео «Курица гриль» на главных. Без autoplay и preload: после load, по IntersectionObserver — play, вне экрана — pause;
# reduced-motion или нет IO — постер; в preload и PRECACHE sw.js видео нет (sw.js пропускает mp4/webm). Общий файл
# assets/site.<хэш>.js (site_js). The hero video is not here since 17.12 (hero-carousel-1712): the hero slideshow plays it
# (assets/hero.<hash>.js — HERO_SRC below).
VIDEO_JS = ("<script>(function(){var vs=[].slice.call(document.querySelectorAll('.grill-video'));"
            "if(!vs.length||!('IntersectionObserver'in window))return;"
            "try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return}catch(e){return;}"
            "function start(){var io=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;"
            "if(e.isIntersecting){var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()})},{threshold:.25});"
            "vs.forEach(function(v){v.muted=true;io.observe(v)})}"
            "if(document.readyState==='complete')start();else addEventListener('load',start)})();</script>")


# ── «меню» внизу справа на телефоне (owner 11.11: bottom right; owner 16.12, fixes-1612: on the first screen it covered the
# intro text and the KMDB badge): with JS the button waits until the whole hero (photo, KMDB badge, actions) has left the
# screen — one IntersectionObserver on .hero, no scroll handler; class on = shown. The hidden state needs class fio on <html>,
# set in <head> by the end of the intro script (only when IntersectionObserver exists), so the button never flashes on load.
# No JS or no IntersectionObserver — the button is always there, as before. Fade/slide in CSS; reduced-motion — at once.
FIO_JS = "<script>'IntersectionObserver'in window&&document.documentElement.classList.add('fio')</script>"   # in <head>, after the intro
# owner 17.12 (hero-carousel-1712): the same observer also tells the hero slideshow (assets/hero.<hash>.js, window.dcHs)
# whether the hero is on screen: off screen the slides and their video stop. The section pills do not move by themselves
# any more (owner 17.12: pills do not move by themselves; the hero media do) — the row is a normal row to swipe.
FAB_JS = ("<script>(function(){var f=document.querySelector('.fab-menu'),h=document.querySelector('.hero');"
          "if(!f||!('IntersectionObserver'in window))return;if(!h)return f.classList.add('on');"
          "new IntersectionObserver(function(es){var v=es[es.length-1].isIntersecting;f.classList.toggle('on',!v);"
          "window.dcHs&&dcHs(v)}).observe(h)})();</script>")


# ── Движение на главных (владелец 1.11: «чтобы карточки немного двигались, когда двигаешься по экрану») ──
# Появление при прокрутке: карточки ниже первого экрана получают класс rv (снизу 20 px и прозрачность), при входе в экран
# (IntersectionObserver, threshold .15, rootMargin снизу −10 %) — rv-in: 600 мс cubic-bezier(.2,.7,.2,1), лесенка по 75 мс
# в ряду (не длиннее 4); после — классы снимаются (наведение работает как обычно). Уже видимые при загрузке не прячутся.
# Параллакс (только ширина > 900 px): видео hero смещается на ±6 % высоты рамки (owner 16.12: app style; было — логотип и фото «О нас»;
# 17.12, hero-carousel-1712: the box of all slides .hero-media moves, so every slide is in the same place),
# requestAnimationFrame + translate3d, scroll passive, только пока блок на экране. Меню-оверлей: подложки разделов —
# так же, но 16 px и 350 мс, лесенка не длиннее 3 (window.revealMenu, вызывает renderFeed).
# reduced-motion или нет IntersectionObserver — ничего не делает; без JS всё видно (класс скрытия ставит только скрипт).
# Снятие классов — без пустого имени: classList.remove('') бросает DOMException, и rv / rv-in оставались на карточках (до 11.11).
# Код — в общем файле assets/site.<хэш>.js (site_js ниже) на /, /kk/, /en/; в <script>…</script> — только для сборки и тестов.
MOTION_SEL = '.promo,.hit,.stats>div,.f-grid article,.loc-card,.faq-list'
MOTION_JS = ("<script>(function(){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return}catch(e){return;}"
             "if(!('IntersectionObserver'in window))return;var d=document,SEL='" + MOTION_SEL + "';"
             "function prep(els,cls,root,step,max){var vh=(root?root.clientHeight:window.innerHeight)||0,io=new IntersectionObserver(function(es){"
             "es.forEach(function(e){if(!e.isIntersecting)return;var el=e.target;io.unobserve(el);el.classList.add('rv-in');"
             "setTimeout(function(){el.classList.remove('rv','rv-in');if(cls)el.classList.remove(cls);el.style.removeProperty('--rv-d')},1000)})},"
             "{root:root||null,threshold:.15,rootMargin:'0px 0px -10% 0px'});"
             "els.forEach(function(el){var r=el.getBoundingClientRect();if(r.top<vh*.9)return;var i=0,s=el.previousElementSibling;"
             "while(s){if(s.matches&&s.matches(el.parentNode&&el.parentNode.matches&&el.parentNode.matches('.mm-cols')?'.mm-sec':SEL))i++;s=s.previousElementSibling}"
             "el.style.setProperty('--rv-d',(i%max)*step+'ms');el.classList.add('rv');if(cls)el.classList.add(cls);io.observe(el)})}"
             "prep([].slice.call(d.querySelectorAll(SEL)),'',null,75,4);"
             "window.revealMenu=function(){var m=d.getElementById('menu-modal');if(!m)return;"
             "prep([].slice.call(m.querySelectorAll('.mm-sec')),'rv-fast',m,60,3)};"
             "if(!matchMedia('(min-width:901px)').matches)return;"
             "var px=[].slice.call(d.querySelectorAll('.hero-media')),on=[],tick=false;if(!px.length)return;"
             "d.documentElement.classList.add('px-on');"
             "function upd(){tick=false;px.forEach(function(el,k){if(!on[k])return;var f=el.parentNode.getBoundingClientRect();"
             "var p=Math.max(-1,Math.min(1,(f.top+f.height/2-window.innerHeight/2)/window.innerHeight));el.style.setProperty('--py',(p*-.06*f.height).toFixed(1)+'px')})}"
             "var pio=new IntersectionObserver(function(es){es.forEach(function(e){on[px.indexOf(e.target)]=e.isIntersecting})});"
             "px.forEach(function(el){pio.observe(el)});"
             "addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(upd)}},{passive:true});upd()})();</script>")


# ── Код — отдельными файлами с хэшем (11.11.2026: запас веса главной и /kk/ без подъёма пределов) ──
# Образец — near.js ниже: имя файла по хэшу содержимого (sw.js держит такие файлы в кэше навсегда), в страницах — только
# <script src="/assets/<имя>.<хэш>.js" defer>; содержимое поменялось — новое имя, ссылки генератор переставит сам, старый файл
# не удаляет (правило владельца: без удалений без согласия) — --check назовёт его, убрать: git rm.
# defer выполняется после разбора страницы, до DOMContentLoaded — разметка уже есть, порядок файлов — порядок тегов.
# home — код главной из исходника tools/home.js (там же подробно; данные меню и точек остаются в index.html — их правят там
#   и читают генераторы); копия байт в байт с заголовком. Тег — сразу за встроенными данными. Ранний клик до выполнения
#   файла: заглушки goHome / openModal / openMenu / openGrill перед <header> главной складывают вызов в window.dcQ.
# site — общий код /, /kk/, /en/: MOTION_JS (появление, параллакс, revealMenu), видео hero и акции (VIDEO_JS), загрузка
#   gtag.js после load (GA_LOADER; gtag() и track() — в <head>, встроенные, как были). Тег — в конце <body>.
HOME_SRC = os.path.join(ROOT, 'tools', 'home.js')
HASHED_JS = ('near', 'home', 'site', 'hero', 'promo')    # файлы кода с хэшем, которые собирает генератор


def js_asset(name, text):
    """(путь assets/<name>.<хэш8>.js, текст): имя — по sha256 содержимого"""
    return os.path.join(ROOT, 'assets', '%s.%s.js' % (name, hashlib.sha256(text.encode('utf-8')).hexdigest()[:8])), text


def js_tag(path):
    return '<script src="/assets/%s" defer></script>' % os.path.basename(path)


def with_js_tag(html, name, path, where):
    """единственный тег <script src="/assets/<name>.<хэш>.js" defer> страницы — на текущее имя файла"""
    rx = re.compile(r'<script src="/assets/%s\.[0-9a-f]{8}\.js" defer></script>' % name)
    if len(rx.findall(html)) != 1:
        sys.exit('seo_jsonld: на главной нужен ровно один <script src="/assets/%s.<хэш>.js" defer> — %s' % (name, where))
    tag = js_tag(path)
    return rx.sub(lambda m: tag, html)


# ── Код главной без комментариев (owner 16.12: app style — запас веса JS без подъёма предела CODE_GZIP_LIMIT) ──
# В assets/home.<хэш>.js не попадают только комментарии целыми строками: строка из одного // …, блок /* … */, который
# начинается в начале строки (после пробелов) и кончается в конце строки. Где комментарий — решает разбор JS (строки '…' и
# "…", шаблонные `…${…}…` с вложенностью, регулярные выражения), поэтому // и /* внутри строк, шаблонов и регулярок не
# трогаются; комментарий после кода на той же строке тоже остаётся. Исходник tools/home.js — с комментариями, как был.
JS_KEYWORDS_BEFORE_REGEX = {'return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new', 'delete', 'void', 'throw', 'instanceof', 'yield', 'await'}


def js_comment_spans(src):
    """[(начало, конец)] комментариев кода src — разбор строк, шаблонов (с ${…}), регулярок; ошибка разбора — ValueError"""
    spans, tpl, i, n, last = [], [], 0, len(src), ''

    def template(j):                     # от символа после ` или после } закрывающего ${…}: до ` или до ${
        while j < n:
            ch = src[j]
            if ch == '\\':
                j += 2
            elif ch == '`':
                return j + 1, 'a'
            elif ch == '$' and src[j + 1:j + 2] == '{':
                tpl.append(0)
                return j + 2, '{'
            else:
                j += 1
        raise ValueError('незакрытый шаблон `…`')

    while i < n:
        c = src[i]
        if c in ' \t\r\n':
            i += 1
        elif c in '\'"':
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == '\n':
                    raise ValueError('строка %d: незакрытая строка' % (src.count('\n', 0, i) + 1))
                j += 2 if src[j] == '\\' else 1
            i, last = j + 1, 'a'
        elif c == '`':
            i, last = template(i + 1)
        elif c == '/' and src[i + 1:i + 2] == '/':
            j = src.find('\n', i)
            j = n if j < 0 else j
            spans.append((i, j))
            i = j
        elif c == '/' and src[i + 1:i + 2] == '*':
            j = src.find('*/', i + 2)
            if j < 0:
                raise ValueError('незакрытый /* …')
            spans.append((i, j + 2))
            i = j + 2
        elif c == '/' and (last == '' or last in '(,=:[!&|?{};+-*%<>~^' or last in JS_KEYWORDS_BEFORE_REGEX):
            j, cls = i + 1, False        # регулярка: до / вне [...], с флагами
            while j < n and (cls or src[j] != '/'):
                if src[j] == '\n':
                    raise ValueError('строка %d: незакрытая регулярка' % (src.count('\n', 0, i) + 1))
                if src[j] == '\\':
                    j += 1
                elif src[j] == '[':
                    cls = True
                elif src[j] == ']':
                    cls = False
                j += 1
            j += 1
            while j < n and (src[j].isalnum() or src[j] == '_'):
                j += 1
            i, last = j, 'a'
        elif c.isalnum() or c in '_$':
            j = i
            while j < n and (src[j].isalnum() or src[j] in '_$'):
                j += 1
            w = src[i:j]
            i, last = j, (w if w in JS_KEYWORDS_BEFORE_REGEX else 'a')
        elif c == '{':
            if tpl:
                tpl[-1] += 1
            i, last = i + 1, '{'
        elif c == '}':
            if tpl and tpl[-1] == 0:
                tpl.pop()
                i, last = template(i + 1)
            else:
                if tpl:
                    tpl[-1] -= 1
                i, last = i + 1, '}'
        elif c in ')]':
            i, last = i + 1, 'a'          # после ) и ] — деление, не регулярка
        else:
            i, last = i + 1, c
    if tpl:
        raise ValueError('незакрытый ${…} в шаблоне')
    return spans


def strip_line_comments(src, where='tools/home.js'):
    """src без комментариев, занимающих строки целиком (вместе с их строками); остальное — байт в байт"""
    try:
        spans = js_comment_spans(src)
    except ValueError as e:
        sys.exit('seo_jsonld: %s — разбор JS: %s' % (where, e))
    out, pos = [], 0
    for a, b in spans:
        ls = src.rfind('\n', 0, a) + 1                     # начало строки комментария
        le = src.find('\n', b)
        le = len(src) if le < 0 else le                     # конец строки, где комментарий кончился
        if src[ls:a].strip() or src[b:le].strip() or ls < pos:
            continue                                        # после кода или перед кодом на той же строке — остаётся
        out.append(src[pos:ls])
        pos = le + 1
    out.append(src[pos:])
    return ''.join(out)


def home_js():
    """(путь, текст) кода главной: tools/home.js без комментариев целыми строками (strip_line_comments) с заголовком"""
    src = read(HOME_SRC)
    if not src or 'function openMenu(' not in src:
        sys.exit('seo_jsonld: нет tools/home.js с кодом главной (function openMenu…)')
    return js_asset('home', '/* Код главной. Собран tools/seo_jsonld.py из tools/home.js (без комментариев целыми строками), руками не править */\n'
                    + strip_line_comments(src))


def with_home(html):
    return with_js_tag(html, 'home', home_js()[0], 'сразу за встроенными данными меню (BRANCHES, MENU_*)')


def script_body(s):
    return re.fullmatch(r'<script>(.*)</script>', s, re.S).group(1)


def site_js():
    """(путь, текст) общего кода /, /kk/, /en/ — те же скрипты, что раньше стояли в страницах встроенными"""
    ga = re.search(r'\(function\(\)\{\n.*\n\}\)\(\);', GA_LOADER % GA_ID, re.S).group(0)
    return js_asset('site', '/* Shared code of /, /kk/, /en/ (seo_jsonld.py: MOTION_JS, VIDEO_JS, FAB_JS, GA_LOADER). '
                            'Built by tools/seo_jsonld.py, do not edit */\n'
                    + '\n'.join([script_body(MOTION_JS), script_body(VIDEO_JS), script_body(FAB_JS), ga]) + '\n')


def site_tag():
    return js_tag(site_js()[0])


def with_site(html):
    return with_js_tag(html, 'site', site_js()[0], 'в конце <body>')


# ── Hero slideshow of /, /kk/, /en/ (owner 17.12.2026: «надо видео и изображения разные ставить, типа чтобы менялось там
# регулярно»). The one list of slides — tools/hero_slides.json (order, sources, reasons, built file names; the web files
# come from tools/build_hero_video.py --slides). Slide 1 stays in the markup of / (with_hero writes its poster, webm and mp4
# there and into the poster <link rel=preload>; /kk/ and /en/ copy that block), slides 2…N are only data in
# assets/hero.<hash>.js (tools/hero.js with the list in place of __SLIDES__): [[poster or photo, ms, webm, mp4], …] with
# paths from the root — no HTML per slide (/kk/ is near its 80 KB limit). Tag: right before the site tag at the end of
# <body> (defer, in this order: window.dcHs exists before the FAB observer of site.js reports the hero).
HERO_SRC = os.path.join(ROOT, 'tools', 'hero.js')
HERO_SLIDES = os.path.join(ROOT, 'tools', 'hero_slides.json')
HERO_VIDEO_RE = re.compile(r'(<div class="hero-media">\s*<video class="hero-video" poster=")[^"]*("[^>]*>\s*<source src=")[^"]*'
                           r'(" type="video/webm">\s*<source src=")[^"]*(" type="video/mp4">\s*</video>\s*</div>)')


def hero_slides():
    """slides of tools/hero_slides.json: video ({src .mp4, poster, webm, mp4, ms}) or photo ({src .jpg, img}); slide 1 — a video"""
    with open(HERO_SLIDES, encoding='utf-8') as f:
        data = json.load(f)
    out = []
    for k, s in enumerate(data['slides']):
        video = s['src'].lower().endswith('.mp4')
        keys = ('poster', 'webm', 'mp4', 'ms') if video else ('img',)
        miss = [x for x in keys if x not in s] + [s[x] for x in keys if x != 'ms' and x in s and not os.path.isfile(os.path.join(ROOT, s[x]))]
        if miss:
            sys.exit('seo_jsonld: слайд %s (%s) не собран: %s — python3 tools/build_hero_video.py --slides' % (k + 1, s['id'], ', '.join(miss)))
        if k == 0 and not video:
            sys.exit('seo_jsonld: слайд 1 — видео (его постер — первая картинка страницы, разметка hero — <video>)')
        out.append(dict(s, video=video, ms=s['ms'] if video else data['photo_ms']))
    if len(out) < 2:
        sys.exit('seo_jsonld: в tools/hero_slides.json меньше двух слайдов')
    return out


def hero_data():
    """[[poster or photo, ms, webm, mp4], …] — paths from the root (/kk/, /en/ live in folders)"""
    return [['/' + s['poster'], s['ms'], '/' + s['webm'], '/' + s['mp4']] if s['video'] else ['/' + s['img'], s['ms']] for s in hero_slides()]


def hero_photo_ms():
    """photo_ms of tools/hero_slides.json: how long a photo stays — and a video slide that shows only its picture"""
    with open(HERO_SLIDES, encoding='utf-8') as f:
        return int(json.load(f)['photo_ms'])


def hero_js():
    """(путь, текст) of assets/hero.<hash>.js: tools/hero.js without whole-line comments, the slide list in place of
    __SLIDES__, photo_ms in place of __PHOTO_MS__"""
    code = strip_line_comments(read(HERO_SRC) or '', 'tools/hero.js')
    for k in ('__SLIDES__', '__PHOTO_MS__'):
        if code.count(k) != 1:
            sys.exit('seo_jsonld: в коде tools/hero.js нужно одно место для %s' % k)
    return js_asset('hero', '/* Hero slideshow. Built by tools/seo_jsonld.py from tools/hero.js and tools/hero_slides.json, do not edit */\n'
                    + code.replace('__SLIDES__', dumps(hero_data())).replace('__PHOTO_MS__', str(hero_photo_ms())))


def hero_tag():
    return js_tag(hero_js()[0])


def with_hero(html):
    """slide 1 of the list → the hero markup of / and its poster preload; the tag of assets/hero.<hash>.js before the site tag"""
    s = hero_slides()[0]
    if len(HERO_VIDEO_RE.findall(html)) != 1:
        sys.exit('seo_jsonld: на главной нужен ровно один <div class="hero-media"><video class="hero-video" poster=…> с webm и mp4')
    html = HERO_VIDEO_RE.sub(lambda m: m.group(1) + s['poster'] + m.group(2) + s['webm'] + m.group(3) + s['mp4'] + m.group(4), html)
    pre = re.findall(r'<link rel="preload" href="assets/[^"]*\.webp" as="image" fetchpriority="high">', html)
    if len(pre) != 1:
        sys.exit('seo_jsonld: на главной нужен ровно один <link rel="preload" … as="image" fetchpriority="high"> (постер hero)')
    html = html.replace(pre[0], '<link rel="preload" href="%s" as="image" fetchpriority="high">' % s['poster'])
    if not re.search(r'<script src="/assets/hero\.[0-9a-f]{8}\.js" defer></script>', html):
        html = html.replace(site_tag(), hero_tag() + '\n' + site_tag(), 1)
    return with_js_tag(html, 'hero', hero_js()[0], 'перед общим кодом в конце <body>')


# ── Ближайшая точка — сверху (владелец 11.11.2026): общий файл assets/near.<хэш>.js из исходника tools/near.js ──
# В нём — бывшие dist() и запрос геолокации окна выбора филиала (window.dcNear: окно на главной зовёт их оттуда) и сортировка
# карточек #locations на /, /kk/, /en/ и /otzyv по близости. В страницы — только <script src=… defer> (вес главной и /kk/
# на пределе tests/test_perf.py / test_redesign.py): за блоком #locations и за карточками /otzyv. Координаты точек — в самом
# файле, ключ — телефон (ссылка tel: есть в каждой карточке), источник — BRANCHES и feedback_page.EXTRA_POINTS (у кого есть geo).
# Имя — по хэшу содержимого: точки или код поменялись — новое имя, ссылки на всех страницах генератор переставит сам; старый
# файл генератор не удаляет (правило владельца: без удалений без согласия) — --check назовёт его, убрать: git rm.
NEAR_SRC = os.path.join(ROOT, 'tools', 'near.js')


def near_points(html):
    """{телефон: [широта, долгота]} — точки BRANCHES и EXTRA_POINTS с geo (без geo — карточка просто встанет в конец)"""
    pts = [(b['phone'], b['geo']) for b in branches(html)]
    pts += [(x['phone'], x['geo']) for x in feedback_page.EXTRA_POINTS if x.get('geo')]
    if len({p for p, _ in pts}) != len(pts):
        sys.exit('seo_jsonld: у двух точек один телефон — карточки для сортировки по близости различаются по tel:')
    for p, (lat, lon) in pts:
        if not (40 < lat < 56 and 46 < lon < 88):        # Казахстан: широта и долгота не перепутаны
            sys.exit('seo_jsonld: координаты %s (%s, %s) — не Казахстан: geo — [широта, долгота]' % (p, lat, lon))
    return {p: [lat, lon] for p, (lat, lon) in pts}


def simple_js(src, where):
    """src without block comments, whole // lines and indents. No JS parsing, so in the source /* only starts a line, */ only
    ends a line, // only as a whole line — else exit (a string 'assets/*' or a trailing // … would eat code silently)"""
    for n, l in enumerate((src or '').split('\n'), 1):
        if ('/*' in l and not l.lstrip().startswith('/*')) or ('*/' in l and not l.rstrip().endswith('*/')):
            sys.exit('seo_jsonld: %s:%d — /* … */ только целыми строками (сборка снимает их регуляркой)' % (where, n))
    lines = [l.strip() for l in re.sub(r'/\*.*?\*/', '', src or '', flags=re.S).split('\n')]
    for l in lines:
        if '//' in l and not l.startswith('//'):
            sys.exit('seo_jsonld: %s — // только целой строкой: «%s»' % (where, l[:60]))
    return '\n'.join(l for l in lines if l and not l.startswith('//'))


def near_js(html, src=None):
    """(путь, текст) общего файла: tools/near.js без комментариев-блоков, целых строк // и отступов, точки — вместо __POINTS__
    (simple_js: /* только в начале строки, */ только в конце, // только целой строкой)"""
    src = read(NEAR_SRC) if src is None else src
    body = simple_js(src, 'tools/near.js')
    if body.count('__POINTS__') != 1:
        sys.exit('seo_jsonld: в коде tools/near.js нужно одно место для точек __POINTS__')
    text = ('/* Ближайшая точка — сверху. Собран tools/seo_jsonld.py из tools/near.js, руками не править */\n'
            + body.replace('__POINTS__', dumps(near_points(html))) + '\n')
    return js_asset('near', text)


def near_tag(html):
    return js_tag(near_js(html)[0])


def with_near(html):
    return with_js_tag(html, 'near', near_js(html)[0], 'за блоком #locations')


def stale_js(want):
    """прежние assets/{near,home,site}.<хэш>.js, на которые больше никто не ссылается (генератор их не удаляет)"""
    d = os.path.join(ROOT, 'assets')
    return sorted(os.path.join(d, f) for f in os.listdir(d)
                  if re.fullmatch(r'(?:%s)\.[0-9a-f]{8}\.js' % '|'.join(HASHED_JS), f) and os.path.join(d, f) not in want)


def with_jsonld(html):
    new = block(html)
    m = BLOCK_RE.search(html)
    return html[:m.start()] + new + html[m.end():] if m else html.replace('</head>', new + '</head>', 1)


def outputs(html):
    """{путь: ожидаемый текст} — всё, что собирает генератор"""
    page = with_hero(with_site(with_home(with_near(with_analytics(with_hreflang(with_jsonld(with_loc(with_social(with_icons(with_order(with_hits(with_promo(with_faq(html))))))))))))))
    near_path, near_text = near_js(page)
    out = {INDEX: page, LLMS: llms(page), KK_REVIEW: kk_review(page), UGOLOK: with_analytics(read(UGOLOK), track_links=False),
           near_path: near_text,                                  # общий файл «ближайшая точка — сверху»
           **dict([home_js(), site_js(), hero_js(), promo_js(page)]),   # код главной, общий код /, /kk/, /en/, слайды hero, новогодние сеты
           NOT_FOUND: with_analytics(read(NOT_FOUND), on_load=NOT_FOUND_JS),
           feedback_page.FILE: feedback_page.page(page)}         # /otzyv: филиалы из BRANCHES + новая точка, кнопки главной
    for lang in LANGS:
        out[os.path.join(ROOT, PAGES[MENU[lang]])] = menu_page(page, lang)
        if lang != 'ru':
            out[os.path.join(ROOT, PAGES[HOME[lang]])] = lang_page(page, lang)
    return out


def lastmod(path):
    """дата последнего коммита файла; есть незакоммиченные правки (или файл не в git) — сегодня"""
    try:
        dirty = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', path], cwd=ROOT,
                               capture_output=True).returncode != 0
        date = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], cwd=ROOT,
                              capture_output=True, text=True).stdout.strip()
    except OSError:
        dirty, date = True, ''
    return datetime.date.today().isoformat() if dirty or not date else date


def update_sitemap():
    with open(SITEMAP, encoding='utf-8') as f:
        src = f.read()

    def one(m):
        url = m.group(0)
        loc = re.search(r'<loc>([^<]*)</loc>', url).group(1)
        if loc not in PAGES:
            return url
        tag = '<lastmod>%s</lastmod>' % lastmod(PAGES[loc])
        if '<lastmod>' in url:
            return re.sub(r'<lastmod>[^<]*</lastmod>', tag, url)
        return url.replace('</loc>', '</loc>\n    ' + tag, 1)
    new = re.sub(r'<url>.*?</url>', one, src, flags=re.S)
    if new != src:
        with open(SITEMAP, 'w', encoding='utf-8') as f:
            f.write(new)
        print('sitemap.xml: lastmod обновлён')


def read(path):
    try:
        with open(path, encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return None


def main():
    want = outputs(read(INDEX))
    stale = [os.path.relpath(p, ROOT) for p, text in want.items() if read(p) != text]
    old_js = [os.path.relpath(p, ROOT) for p in stale_js(want)]
    if old_js:
        print('seo_jsonld: прежние файлы кода больше не нужны (страницы ссылаются на новые) — убрать: git rm %s' % ' '.join(old_js))
        stale += old_js
    if '--check' in sys.argv:
        print('seo_jsonld:', 'ok' if not stale else 'УСТАРЕЛО: %s — запустите python3 tools/seo_jsonld.py' % ', '.join(stale))
        sys.exit(1 if stale else 0)
    for p, text in want.items():
        if read(p) != text:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(text)
            print('%s: пересобран (%d байт)' % (os.path.relpath(p, ROOT), len(text.encode('utf-8'))))
    if not stale:
        print('всё уже актуально')
    update_sitemap()


if __name__ == '__main__':
    main()
