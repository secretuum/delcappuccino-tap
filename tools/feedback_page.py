#!/usr/bin/env python3
"""Страница «Для жалоб и предложений» (задача владельца 11.11.2026): контакты каждого филиала, у каждого две кнопки —
«WhatsApp» и «Позвонить». Один файл с переключателем РУС / ҚАЗ / ENG, как /ugolok; без JS — русский текст и рабочие ссылки.

Собирает tools/seo_jsonld.py (вместе с остальными страницами; там же --check для tests/test_seo.py):
    python3 tools/seo_jsonld.py && python3 tools/sw_version.py
- филиалы 01–05 — из BRANCHES главной: название, адрес, телефон (руками не дублируются); названия и адреса на kk/en —
  из словаря MENU_TR главной, как на /kk/ и /en/;
- новая точка — список EXTRA_POINTS ниже: её нет в BRANCHES, поэтому нет и в JSON-LD, #locations, окне выбора филиала,
  sitemap и llms.txt — только на этой странице; её geo — только для сортировки карточек здесь по близости;
- ближайшая точка — сверху (владелец 11.11.2026): при открытии страница спрашивает место и ставит карточки по близости,
  на каждой — расстояние; делает общий файл assets/near.<хэш>.js (исходник tools/near.js, тот же, что у #locations главной),
  тег — за карточками; отказ или ошибка — порядок прежний и одна спокойная строка .fb-geo (otzyv.geo; без JS скрыта);
- тексты — tools/pages_i18n.json, раздел otzyv у ru / kk / en (казахские уходят на вычитку в menu/kk_review.md);
- вид (owner 16.12: app style — the whole site in the style of the coffee app, draft approved): tokens — the home page :root,
  fonts — its @font-face, the flat button layer and the base classes .seg / .seg-btn — its rules (base_css, copied, not retyped);
  top bar as an app screen header: back circle 44 · caption and title 22/28 · languages as a segmented control (on a phone —
  a second row, full width); the branch list — white cards on a surface sheet (as «адреса» in the approved draft);
  WhatsApp — the main action of a card, accent (the draft: WhatsApp in the accent); «Позвонить» — the light tone (.btn.secondary);
- аналитика — блок analytics_head, события feedback_wa / feedback_call {branch:'01'…'05'|'sputnik'}, без номеров телефонов;
  открытие страницы с подвала /, /kk/, /en/ — feedback_open (кнопка рядом с «Уголком потребителя»).
Адрес страницы — SLUG (выбор главного; владелец может сменить): поменять здесь, переименовать папку, поправить ссылку
в подвале index.html (tests/test_otzyv.py сверяет) и <loc> в sitemap.xml. Язык при заходе — общий выбор сайта (dcLang,
seo_jsonld.LANG_JS): метка #kk / #en в адресе (подвалы /kk/ и /en/ ведут сразу на свой язык), иначе выбранный раньше на любой
странице, иначе русский; переключатель здесь — тоже выбор на весь сайт (dcSave), «на главную» — главная этого языка.
Только stdlib."""
import html as H, json, os, re, sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'otzyv'                                   # адрес страницы: /otzyv/, canonical — без слэша, как /ugolok
PATH = '/%s/' % SLUG                             # ссылки на страницу (подвал главной, /kk/, /en/)
FILE = os.path.join(ROOT, SLUG, 'index.html')
LANGS = ('ru', 'kk', 'en')
LANG_BTN = {'kk': 'ҚАЗ', 'ru': 'РУС', 'en': 'ENG'}
HOME = {'ru': '/', 'kk': '/kk/', 'en': '/en/'}  # «← на главную» — на главную своего языка

# новая точка, данных о филиале пока нет (владелец 11.11.2026): «как филиал пока ничего неизвестно, но номер уже нужно
# добавить». Поэтому в BRANCHES её нет, номера 06 нет, часов нет; только эта страница. Телефон — мобильный номер точки.
# geo [широта, долгота] — только чтобы карточки здесь вставали по близости (задача владельца 11.11.2026): метка ТРЦ
# на Яндекс Картах — организация 1085318890 «Спутник Молл, торговый центр, Алматы, микрорайон Мамыр-1, 8А»
# (https://yandex.kz/maps/org/sputnik_moll/1085318890/, первые "coordinates":[долгота,широта] страницы, curl 11.11.2026),
# как брали 01–04 (PR #47): метка всего ТРЦ, не самой кофейни внутри. Без geo карточка встала бы последней.
# Когда точка станет филиалом (появится в BRANCHES) — убрать её отсюда: генератор остановится, если номер или название
# окажутся в обоих местах.
EXTRA_POINTS = (
    {'id': 'sputnik', 'phone': '+77478839057', 'geo': (43.21216, 76.842353),
     'name': {'ru': 'Sputnik Mall', 'kk': 'Sputnik Mall', 'en': 'Sputnik Mall'},
     'addr': {'ru': 'мкр. Мамыр-1, 8а, 1 этаж', 'kk': 'Мамыр-1 шағын ауданы, 8а, 1-қабат',
              'en': '8a Mamyr-1 microdistrict, ground floor'}},
)

# «назад» — a chevron to the left, as the back button of the app (owner 16.12: app style); 20 px in the top circle, 16 in the footer
ARROW = ('<svg width="%(s)d" height="%(s)d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg>')
# base classes of the home page (redesign-base) used here: (selector on this page, the class looked up on the home page)
BASE = (('.seg', '.seg'), ('.seg-btn', '.seg-btn'), ('.seg-btn::after', '.seg-btn::after'),
        ('.seg-btn.on,.seg-btn[aria-current],.seg-btn[aria-pressed="true"]', '.seg-btn.on'))


def phone_text(p):
    """+77025672332 → «+7 702 567 23 32» (как на /ugolok); другой формат — ошибка, а не догадка"""
    m = re.fullmatch(r'\+7(\d{3})(\d{3})(\d{2})(\d{2})', p or '')
    if not m:
        sys.exit('feedback_page: телефон %r не в формате +7XXXXXXXXXX — допишите разбор' % p)
    return '+7 %s %s %s %s' % m.groups()


def wa_url(phone, text):
    """как waLink() главной: wa.me/<цифры>?text=<encodeURIComponent(text)>"""
    return 'https://wa.me/%s?text=%s' % (re.sub(r'\D', '', phone), quote(text, safe="-_.!~*'()"))


def texts():
    import seo_jsonld as S
    d = S.i18n()
    out = {l: d[l].get('otzyv') for l in LANGS}
    keys = set(out['ru'] or ())
    for l, t in out.items():
        if not t or set(t) != keys:
            sys.exit('feedback_page: в tools/pages_i18n.json у %s.otzyv нужны те же ключи, что у ru.otzyv (%s)' % (l, ', '.join(sorted(keys))))
        if '{place}' not in t['wa_text']:
            sys.exit('feedback_page: %s.otzyv.wa_text без {place} — в сообщении не будет филиала' % l)
    return out


def points(html):
    """[{id, phone, name{l}, addr{l}, place{l}}] — филиалы из BRANCHES по порядку, затем EXTRA_POINTS"""
    import seo_jsonld as S
    bs, out = S.branches(html), []
    for x in EXTRA_POINTS:                             # до переводов: иначе ошибка была бы про словарь, а не про дубль
        if x['phone'] in [b['phone'] for b in bs] or any(x['name']['ru'] in b['n'] for b in bs):
            sys.exit('feedback_page: точка %s уже есть в BRANCHES — уберите её из EXTRA_POINTS' % x['name']['ru'])
    ctx = {l: S.lang_ctx(html, l) for l in LANGS if l != 'ru'}
    for b in bs:
        p = {'id': S.bnum(b), 'phone': b['phone'], 'name': {'ru': S.short(b)}, 'addr': {'ru': b['addr']}, 'place': {'ru': S.place(b)}}
        for l, c in ctx.items():
            p['place'][l] = S.place_l(c, b)            # нет перевода в MENU_TR — place_l остановит сборку (need)
            p['name'][l], p['addr'][l] = S.T(c, S.short(b)), S.T(c, b['addr'])
        out.append(p)
    for x in EXTRA_POINTS:
        out.append(dict(x, place={l: '%s (%s)' % (x['name'][l], x['addr'][l]) for l in LANGS}))
    ids = [p['id'] for p in out]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r'\d\d|[a-z]+', i) for i in ids):
        sys.exit('feedback_page: id точек должны быть разными: номер из BRANCHES (01…) или латиница (%s)' % ', '.join(ids))
    for p in out:
        phone_text(p['phone'])
    return out


def main_css(html):
    """<style> главной без комментариев, в одну строку на правило — источник токенов и слоя кнопок"""
    return re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', html[html.index('<style>') + 7:html.index('</style>')], flags=re.S))


def tone(html, sel):
    """тон кнопки главной: тела всех её правил (вне :where и @media), где sel в списке селекторов и задаются --tone-*,
    по порядку каскада — «.btn.secondary» = светлый тон (owner 16.12: «Позвонить» и круг «назад»)"""
    import seo_jsonld as S
    bodies = []
    for r in S.css_rules(main_css(html)):
        pre, body = r.split('{', 1)
        if pre.startswith(('@', ':where')):
            continue
        if sel in [s.strip() for s in pre.split(',')] and '--tone-' in body:
            bodies.append(body[:-1].rstrip(';'))
    if not bodies:
        sys.exit('feedback_page: на главной нет тона кнопки %s — поправьте tone()' % sel)
    return ';'.join(bodies)


def base_css(html):
    """base classes of the home page (BASE): one rule each, its body — the bodies of all home rules that name the class
    (outside :where and @media), in cascade order. A changed base class on the home page comes here with the next build"""
    import seo_jsonld as S
    out = []
    for mine, key in BASE:
        bodies = []
        for r in S.css_rules(main_css(html)):
            pre, body = r.split('{', 1)
            if not pre.startswith(('@', ':where')) and key in [s.strip() for s in pre.split(',')]:
                bodies.append(body[:-1].rstrip(';'))
        if not bodies:
            sys.exit('feedback_page: на главной нет базового класса %s (redesign-base) — поправьте BASE' % key)
        out.append('%s{%s}' % (mine, ';'.join(bodies)))
    return '\n'.join(out)


def sprite():
    """значки трубки (Lucide, ISC) и WhatsApp (Simple Icons, CC0) — из спрайта главной"""
    import seo_jsonld as S
    syms = re.findall(r'<symbol id="i-(?:phone|wa)".*?</symbol>', S.ICONS)
    if len(syms) != 2:
        sys.exit('feedback_page: в спрайте ICONS нет i-phone / i-wa')
    return '<svg class="icons" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">%s</svg>' % ''.join(syms)


def dict_js(T, ps):
    """словарь переключателя языка: тексты страницы + названия, адреса и ссылки WhatsApp точек на каждом языке"""
    out = {}
    for l in LANGS:
        t = T[l]
        d = {'pageTitle': t['title'], 'eyebrow': t['eyebrow'], 'h1': t['h1'], 'lead': t['lead'], 'geo': t['geo'], 'call': t['call'],
             'back': t['back'], 'home': HOME[l]}
        for p in ps:
            d['n_' + p['id']], d['a_' + p['id']] = p['name'][l], p['addr'][l]
            d['wa_' + p['id']] = wa_url(p['phone'], t['wa_text'].format(place=p['place'][l]))
        out[l] = d
    return out


def card(T, p):
    e = lambda s: H.escape(s, quote=False)
    a = lambda s: H.escape(s, quote=True)
    i = p['id']
    wa = wa_url(p['phone'], T['ru']['wa_text'].format(place=p['place']['ru']))
    return ('    <article class="fb-card">\n'
            '      <h2 data-i18n="n_%(i)s">%(name)s</h2>\n'
            '      <p class="fb-addr" data-i18n="a_%(i)s">%(addr)s</p>\n'
            '      <p class="fb-phone">%(phone)s</p>\n'
            '      <div class="fb-links">\n'
            '        <a class="fb-btn wa" href="%(wa)s" data-wa="%(i)s" target="_blank" rel="noopener" onclick="track(\'feedback_wa\',{branch:\'%(i)s\'})">'
            '<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-wa"/></svg><span>WhatsApp</span></a>\n'
            '        <a class="fb-btn call" href="tel:%(tel)s" onclick="track(\'feedback_call\',{branch:\'%(i)s\'})">'
            '<svg class="ic" aria-hidden="true" focusable="false"><use href="#i-phone"/></svg><span data-i18n="call">%(call)s</span></a>\n'
            '      </div>\n'
            '    </article>' % {'i': i, 'name': e(p['name']['ru']), 'addr': e(p['addr']['ru']), 'phone': phone_text(p['phone']),
                                'wa': a(wa), 'tel': p['phone'], 'call': e(T['ru']['call'])})


def page(html):
    """otzyv/index.html целиком — из главной (BRANCHES, MENU_TR, токены, слой кнопок, шрифты), EXTRA_POINTS и pages_i18n.json"""
    import seo_jsonld as S
    T, ps = texts(), points(html)
    t = T['ru']
    e = lambda s: H.escape(s, quote=False)
    url = S.SITE + SLUG
    preload = '\n'.join(S.root_paths(l) for l in re.findall(r'<link rel="preload" href="assets/fonts/[^>]*>', html))
    btn = '\n'.join([base_css(html), S.btn_css(html, '.fb-btn,.seg-btn,.tb-back'), '.fb-btn.call,.tb-back{%s}' % tone(html, '.btn.secondary')])
    langs = '\n'.join('    <button type="button" class="seg-btn lang-btn%s" data-lang="%s" lang="%s" aria-pressed="%s" onclick="setLang(\'%s\')">%s</button>'
                      % (' on' if l == 'ru' else '', l, l, 'true' if l == 'ru' else 'false', l, LANG_BTN[l]) for l in ('kk', 'ru', 'en'))
    i18n_js = S.dumps(dict_js(T, ps)).replace('</', '<\\/')
    return '''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="format-detection" content="telephone=no">
<title>%(title)s</title>
<meta name="description" content="%(description)s">
<meta name="robots" content="index, follow">
<link rel="canonical" href="%(url)s">
%(analytics)s%(preload)s
<meta name="theme-color" content="#426349">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(description)s">
<meta property="og:locale" content="ru_RU">
%(og_image)s
<!-- Страница собрана tools/feedback_page.py (запуск — python3 tools/seo_jsonld.py): филиалы — BRANCHES главной и новая точка
     из EXTRA_POINTS, тексты — tools/pages_i18n.json (otzyv), токены, кнопки и шрифты — главной. Руками не править -->
<style>
%(fonts)s
%(tokens)s
*{box-sizing:border-box;margin:0;padding:0;scrollbar-width:none}
::-webkit-scrollbar{display:none}   /* полос прокрутки нет нигде (11.11), прокрутка работает */
html{scroll-behavior:smooth}
/* переход между страницами сайта (владелец 11.11): плавная смена без JS; браузер не умеет или reduced-motion — сразу */
@media(prefers-reduced-motion:no-preference){@view-transition{navigation:auto}}
::view-transition-old(root){animation-duration:.18s;animation-timing-function:var(--ez-out)}
::view-transition-new(root){animation-duration:.24s;animation-timing-function:var(--ez-in)}
.vt-in body{animation:vt-in .22s var(--ez-in)}
.vt-out body{opacity:0;transition:opacity .16s var(--ez-out)}
@keyframes vt-in{from{opacity:0}}
/* смена языка (владелец 11.11: «мягкая смена текста»): текст меняется сразу, страница проявляется заново; reduced-motion — без */
@keyframes lang-in{from{opacity:0}}
main.lang-in{animation:lang-in .24s var(--ez-in)}
@media(prefers-reduced-motion:reduce){main.lang-in{animation:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{background:var(--c-bg);color:var(--c-text);font-family:var(--font-body);font-size:var(--fs-body);line-height:var(--lh-body);-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit}
h1,h2{font-family:var(--font-display);font-weight:600;letter-spacing:-.01em}
h1{text-transform:lowercase}   /* заголовок страницы — строчными; названия точек — как написаны (как в приложении) */
.shell{max-width:960px;margin:0 auto;padding:0 24px}
:focus-visible{outline:2px solid var(--c-focus);outline-offset:2px}
.icons{position:absolute;width:0;height:0;overflow:hidden}
.vh{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
/* шапка — как шапка экрана в приложении (owner 16.12: app style), как на /ugolok: круг «назад» 44 · подпись и заголовок 22/28 ·
   языки сегментами; на телефоне языки — второй строкой во всю ширину. Кнопки — плоский слой и базовые классы главной (ниже) */
.topbar{position:sticky;top:0;z-index:100;background:var(--c-bg);border-bottom:1px solid var(--c-border);display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-8) var(--s-12);padding:var(--s-8) max(var(--s-24),calc(50%% - 456px))}
.tb-back{flex:none;display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:var(--r-pill);color:var(--c-text)}
.tb-head{flex:1 1 0;min-width:0}
.tb-head h1{font-size:var(--fs-title);line-height:var(--lh-title);overflow-wrap:anywhere}
.eyebrow{font-size:var(--fs-caption);line-height:var(--lh-caption);text-transform:lowercase;color:var(--c-accent);font-weight:600}
.lang-switch{flex:none}
.lang-btn{text-transform:lowercase}
/* под шапкой — строка о странице и (без места) строка .fb-geo */
.shell.fb-hero{padding-top:var(--s-16);padding-bottom:var(--s-24)}   /* только по вертикали, .shell.… — сильнее полей 0 у .shell (и в @media) */
.fb-lead{max-width:560px;color:var(--c-muted)}
.fb-geo{margin-top:var(--s-8);max-width:560px;font-size:var(--fs-small);line-height:var(--lh-small);color:var(--c-muted)}   /* место не определили — показывает near.js */
/* точки — белые карточки на листе surface, как «адреса» в утверждённом макете; без рамок и теней. Крупно (владелец 11.11):
   название 22, адрес 18, телефон 15, кнопки 56: WhatsApp — акцент (главное действие), «Позвонить» — светлая */
main{background:var(--c-surface);border-radius:var(--r-lg) var(--r-lg) 0 0;padding:var(--s-24) 0}
.fb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:var(--s-12)}
.fb-card{display:flex;flex-direction:column;padding:var(--s-24);border-radius:var(--r-lg);background:var(--c-bg)}
.fb-card h2{font-size:var(--fs-title);line-height:var(--lh-title);color:var(--c-text)}
.fb-addr{margin-top:var(--s-4);font-size:18px;line-height:24px;font-weight:500;color:var(--c-muted)}
.fb-phone{margin-top:var(--s-4);font-size:15px;line-height:20px;color:var(--c-muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.fb-links{display:flex;flex-wrap:wrap;gap:var(--s-8);margin-top:auto;padding-top:var(--s-16)}
.fb-btn{flex:1 1 auto;display:inline-flex;align-items:center;justify-content:center;gap:var(--s-8);min-height:56px;padding:var(--s-8) var(--s-16);border-radius:var(--r-pill);font-family:var(--btn-font);font-size:17px;font-weight:500;line-height:22px;text-transform:lowercase;text-decoration:none;white-space:nowrap;color:var(--c-on-accent)}
.fb-btn.call{color:var(--c-text)}
.fb-btn .ic{width:22px;height:22px;flex:none}
%(btn)s
/* подвал — продолжение листа surface: логотип · «на главную» белой пилюлей · © */
footer{padding:var(--s-8) 0 var(--s-32);background:var(--c-surface)}
.f-row{display:flex;justify-content:space-between;align-items:center;gap:var(--s-12);flex-wrap:wrap;font-size:var(--fs-caption);line-height:var(--lh-caption);color:var(--c-muted)}
.f-row a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px}
.f-row img{height:28px;width:auto;border-radius:6px;display:block}
.f-row a.back{gap:6px;padding:0 var(--s-16) 0 var(--s-12);border-radius:var(--r-pill);background:var(--c-bg);color:var(--c-text);font-size:var(--fs-small);line-height:var(--lh-small);font-weight:500;text-transform:lowercase;text-decoration:none}
.f-row a.back:hover{color:var(--c-accent)}
@media(max-width:720px){
  .shell{padding:0 16px}
  .topbar{padding:var(--s-8) var(--s-16) var(--s-12)}
  .lang-switch{display:flex;flex:1 1 100%%}   /* языки — второй строкой во всю ширину */
  main{padding:var(--s-16) 0}
  .fb-card{padding:20px}
  .f-row{justify-content:center;text-align:center}
}
</style>
</head>
<body>
%(sprite)s

<div class="topbar">
  <a class="tb-back" href="/" data-home>
    %(arrow20)s
    <span class="vh" data-i18n="back">%(back)s</span>
  </a>
  <div class="tb-head">
    <p class="eyebrow" data-i18n="eyebrow">%(eyebrow)s</p>
    <h1 data-i18n="h1">%(h1)s</h1>
  </div>
  <div class="lang-switch seg" role="group" aria-label="Тіл / Язык / Language">
%(langs)s
  </div>
</div>

<header class="fb-hero shell">
  <p class="fb-lead" data-i18n="lead">%(lead)s</p>
  <p class="fb-geo" data-i18n="geo" hidden>%(geo)s</p>
</header>

<main>
  <div class="fb-grid shell">
%(cards)s
  </div>
</main>
%(near)s

<footer>
  <div class="f-row shell">
    <a href="/" data-home aria-label="Del Cappuccino"><img src="/assets/logo-mono-192.webp" width="192" height="192" loading="lazy" decoding="async" alt="dC"></a>
    <a class="back" href="/" data-home>
      %(arrow)s
      <span data-i18n="back">%(back)s</span>
    </a>
    <span>© 2026 Del Cappuccino · coffee &amp; food · Алматы</span>
  </div>
</footer>

<script>
const I18N = %(i18n)s;
/* язык: тексты [data-i18n], ссылки WhatsApp [data-wa] (сообщение на этом языке), «на главную» [data-home] — на главную языка */
function setLang(lang, quiet){
  const d = Object.prototype.hasOwnProperty.call(I18N, lang) ? I18N[lang] : I18N.ru;
  var mn=document.querySelector&&document.querySelector('main');   /* мягкая смена текста: проявить заново */
  if(mn&&mn.classList&&!quiet){mn.classList.remove('lang-in');void mn.offsetWidth;mn.classList.add('lang-in')}
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-i18n]').forEach(function(el){
    const k = el.getAttribute('data-i18n');
    if(d[k] !== undefined) el.textContent = d[k];
  });
  document.querySelectorAll('[data-wa]').forEach(function(a){
    const u = d['wa_' + a.getAttribute('data-wa')];
    if(u) a.href = u;
  });
  document.querySelectorAll('[data-home]').forEach(function(a){ a.href = d.home; });
  document.querySelectorAll('.lang-btn').forEach(function(b){
    const on = b.getAttribute('data-lang') === lang;
    b.classList.toggle('on', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  });
  document.title = d.pageTitle;
  if(!quiet){ dcSave(lang); try{ history.replaceState(null, '', '#' + lang); }catch(e){} }     /* выбор посетителя — на весь сайт */
}
/* язык при заходе — общий выбор сайта dcLang (скрипт языка в <head>): метка #kk / #en в адресе (с подвала /kk/ и /en/) важнее,
   иначе язык, выбранный раньше где угодно на сайте; ничего — русский, как в разметке */
(function(){ if(dcLang && dcLang !== 'ru' && Object.prototype.hasOwnProperty.call(I18N, dcLang)) setLang(dcLang, true); })();
</script>
<script>
/* Аналитика — после load, в простое; service worker общий с главной (правила — в /sw.js) */
(function(){
  function loadGtag(){var s=document.createElement('script');s.src='https://www.googletagmanager.com/gtag/js?id=%(ga)s';s.async=true;document.head.appendChild(s)}
  function idle(){('requestIdleCallback'in window)?requestIdleCallback(loadGtag,{timeout:4000}):setTimeout(loadGtag,1500)}
  if(document.readyState==='complete')idle();else addEventListener('load',idle);
  if('serviceWorker'in navigator)addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();
</script>
</body>
</html>
''' % {'title': H.escape(t['title']), 'description': H.escape(t['description']), 'url': url, 'analytics': S.analytics_head(S.YM_ID) + S.HEAD_JS,
       'preload': preload, 'og_image': S.OG_IMAGE, 'fonts': S.font_faces(html), 'tokens': S.tokens_css(html), 'btn': btn,
       'sprite': sprite(), 'arrow': ARROW % {'s': 16}, 'arrow20': ARROW % {'s': 20}, 'back': e(t['back']), 'langs': langs, 'eyebrow': e(t['eyebrow']), 'h1': e(t['h1']),
       'lead': e(t['lead']), 'geo': e(t['geo']), 'cards': '\n'.join(card(T, p) for p in ps), 'i18n': i18n_js, 'ga': S.GA_ID,
       'near': S.near_tag(html)}


def kk_review_rows():
    """строки для menu/kk_review.md: казахский адрес новой точки (тексты страницы попадают туда из pages_i18n.json сами)"""
    return ['| `feedback_page.EXTRA_POINTS.%s.addr` | адрес новой точки на %s (ҚАЗ) | %s |' % (x['id'], PATH, x['addr']['kk'])
            for x in EXTRA_POINTS]
