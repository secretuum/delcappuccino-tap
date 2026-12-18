#!/usr/bin/env python3
"""Site menu items ↔ the app menu photos (the app list menu-media.json) → menu/app_photo_map.json + menu/app_photo_report.md.
(The literal path of the app media folder is not written in site files: tests/test_app_media.py, test_no_links_from_site.)

Owner 17.12.2026: «мы с тобой всё меню отгенерили, так что наши новые изображения поставь» — the dish photos made for the
coffee app (AI, 9:16, folders v11–v13 of the app media) become the photos of the site menu. menu/build_cards.py takes the app photo
first for every key in the map (crop 4:5 → img/app/<slug>.webp); items without an app photo keep their current photo.

Matching, per card key («name» or «name @ section», match_names.site_keys), the first rule that gives exactly one app item:
  exact    — the same name after norm(): case, ё/е, quotes, dashes, slashes, colons, brackets, spaces;
  rule     — the same name after one small change: «Ice» = «айс»; the part before a colon («Колд-брю: цитрус, вишня-лайм»);
             without the bracket part («Чай по-казахски (нават, иримшик)»); the section word before or after the name
             (SECTION_WORD: «Маргарита» in «Пицца» = «пицца маргарита», «Сырный» in «Соусы» = «сырный соус»);
  words    — the same set of words in another order or with a repeated «с» («Маракуйя-ананас-апельсин» = «чай
             ананас-маракуйя-апельсин», «Блины с бананом и с шоколадом» = «блины с бананом и шоколадом»);
  manual   — menu/app_photo_overrides.json {key: app item | null}: on top of the rules; null — no app photo for the key.
Sections in SKIP_SECTIONS (whole cakes, frozen semi-finished goods, raw meat) get no app photo by the rules: the app photo
shows a plated portion (a slice, a cooked dish), not the product sold there. Near misses (a shared word or a similar name)
are not applied — the report lists them for the owner.

Run from the repo root: python3 menu/match_app_photos.py [--dry-run]. Only the standard library.
"""
import argparse, difflib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import match_names as mn  # noqa: E402

MEDIA = os.path.join(ROOT, 'media', 'app', 'menu-media.json')
OVERRIDES = os.path.join(HERE, 'app_photo_overrides.json')
OUT = os.path.join(HERE, 'app_photo_map.json')
REPORT = os.path.join(HERE, 'app_photo_report.md')
SECTION_WORD = {'Пицца': 'пицца', 'Листовые чаи': 'чай', 'Авторские чаи': 'чай', 'Глинтвейн б/а': 'глинтвейн', 'Раф': 'раф',
                'Соусы': 'соус'}
SKIP_SECTIONS = ('Торты (целиком)', 'Полуфабрикаты', 'Мясо')
STOP = {'с', 'со', 'и', 'в', 'на'}


def norm(s):
    s = str(s or '').lower().replace('ё', 'е')
    s = re.sub(r'[«»"\'`’‘“”]', '', s)
    s = re.sub(r'[\s\-–—/:,.()+]+', ' ', s)
    return s.strip()


def words(s):
    return frozenset(norm(s).split())


def forms(name, sec):
    """[(form, how)] — the name and its small changes, in order"""
    out = [(norm(name), 'exact')]
    low = name.strip()
    if re.match(r'(?i)ice\s', low):
        out.append((norm('айс ' + low[4:]), 'rule: Ice = айс'))
    if ':' in low:
        out.append((norm(low.split(':', 1)[0]), 'rule: the part before the colon'))
    if '(' in low:
        out.append((norm(re.sub(r'\([^)]*\)', ' ', low)), 'rule: without the bracket part'))
    w = SECTION_WORD.get(sec)
    if w:
        out += [(w + ' ' + norm(name), 'rule: section word «%s» before' % w), (norm(name) + ' ' + w, 'rule: section word «%s» after' % w)]
    return out


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def match(site, app, overrides):
    """site [(key, sec, name)], app {app name: {photo, …}}, overrides {key: app name | None}
    → (pairs {key: (app name, how)}, ambiguous {key: [app names]}, skipped [(key, sec)], bad_overrides [str])"""
    by_form, by_words = {}, {}
    for a in app:
        by_form.setdefault(norm(a), []).append(a)
        by_words.setdefault(words(a) - STOP, []).append(a)
    pairs, ambiguous, skipped, bad = {}, {}, [], []
    for key, sec, name in site:
        if key in pairs or key in ambiguous:
            continue
        if sec in SKIP_SECTIONS:
            skipped.append((key, sec))
            continue
        got = None
        for f, how in forms(name, sec):
            hit = by_form.get(f, [])
            if len(hit) == 1:
                got = (hit[0], how)
                break
            if len(hit) > 1:
                ambiguous[key] = hit
                break
        if got is None and key not in ambiguous:
            cands = {a for f, _ in forms(name, sec) for a in by_words.get(frozenset(f.split()) - STOP, [])}
            if len(cands) == 1:
                got = (cands.pop(), 'words: the same words')
            elif len(cands) > 1:
                ambiguous[key] = sorted(cands)
        if got:
            pairs[key] = got
    keys = {k for k, _, _ in site}
    for key, a in overrides.items():
        if key not in keys:
            bad.append('%s — no such key on the site menu, skipped' % key)
            continue
        if a is None:
            pairs.pop(key, None)
            pairs[key] = (None, 'manual: no app photo')
            continue
        if a not in app:
            bad.append('%s ← %s — no such item in menu-media.json, skipped' % (key, a))
            continue
        was = pairs.get(key)
        pairs[key] = (a, 'manual' + (' (the rules gave: %s)' % was[0] if was and was[0] and was[0] != a else ''))
        ambiguous.pop(key, None)
    skipped = [(k, s) for k, s in skipped if not (pairs.get(k) or (None,))[0]]
    return pairs, ambiguous, skipped, bad


def near_misses(site, app, pairs, used):
    """unmatched site keys with a related app item — two shared words, or every word of the app item is in the site name
    (stop words and the section word aside): «Малина-лимон» ~ «чай малина-розмарин-лимон», «Капучино 0.3 + синнабон» ~
    «капучино». Not applied: listed for the owner"""
    out = []
    for key, sec, name in site:
        if (pairs.get(key) or (None,))[0]:
            continue
        drop = STOP | {SECTION_WORD.get(sec, ''), 'персон', 'только', 'по', 'предзаказу'}
        sig = lambda s: {w for w in norm(s).split() if not w.isdigit()} - drop
        mine = sig(name)
        best = []
        for a in app:
            theirs = sig(a)
            common = mine & theirs
            if len(common) >= 2 or (theirs and theirs <= mine):
                best.append((len(common), difflib.SequenceMatcher(None, norm(name), norm(a)).ratio(), a))
        if best:
            best.sort(reverse=True)
            out.append((key, sec, [a + ('' if a not in used else ' (used by another item)') for _, _, a in best[:2]]))
    return out


def build_map(site, app, pairs):
    order = [k for k, _, _ in site]
    return {k: {'app': pairs[k][0], 'photo': app[pairs[k][0]]['photo'], 'ai': bool(app[pairs[k][0]].get('ai'))}
            for k in sorted((k for k in pairs if pairs[k][0]), key=order.index)}


def report_text(site, app, pairs, ambiguous, skipped, bad, near, cards):
    secs = {}
    for k, s, _ in site:
        secs.setdefault(k, s)
    got = [k for k, _, _ in site if (pairs.get(k) or (None,))[0]]
    used = {pairs[k][0] for k in got}
    exact = [k for k in got if pairs[k][1] == 'exact']
    other = [k for k in got if pairs[k][1] != 'exact']
    keys = list(dict.fromkeys(k for k, _, _ in site))
    left = [k for k in keys if k not in got]
    L = ['# App photos ↔ site menu', '',
         'Built by `menu/match_app_photos.py` from the app list `menu-media.json` and `menu/app_photo_overrides.json` (owner 17.12.2026: '
         'the photos made for the app become the site menu photos). `menu/build_cards.py` crops each app photo to 4:5 around '
         'the dish and writes `img/app/<slug>.webp` (960×1200) and `-480.webp` (480×600); items without an app photo keep their '
         'current photo.', '',
         'Site card keys: %d — with an app photo %d (exact %d, by a rule or by hand %d), without %d. App items: %d — used %d, '
         'not used %d.' % (len(keys), len(got), len(exact), len(other), len(left), len(app), len(used), len(app) - len(used)), '']
    L.append('## Matched not literally (%d) — check by eye: site key ← app item (rule)' % len(other))
    L += ['- %s [%s] ← %s (%s)' % (k, secs[k], pairs[k][0], pairs[k][1]) for k in other] or ['- —']
    L += ['', '## Overrides with problems (%d)' % len(bad)] + (['- ' + b for b in bad] or ['- —'])
    L += ['', '## Ambiguous — more than one app item fits, not applied (%d)' % len(ambiguous)]
    L += ['- %s ← %s' % (k, ' / '.join(v)) for k, v in ambiguous.items()] or ['- —']
    same = [(k, s, a) for k, s in skipped for a in app if words(a) - STOP == words(mn.key_name(k)) - STOP]
    L += ['', '## Doubtful pairs — not applied, for the owner (%d)' % (len(near) + len(same)), '',
          'A similar app item exists, but it is not clearly the same product. Add a pair to `menu/app_photo_overrides.json` to use it.', '']
    L += ['- %s [%s] ~ %s' % (k, s, ' / '.join(n)) for k, s, n in near] or ['- —']
    L += ['', 'Sections the rules leave alone (%s): the app photo shows a plated portion, not the product sold there.' % ', '.join(SKIP_SECTIONS), '']
    L += ['- %s [%s] ~ app «%s» (a portion, not the whole product)' % x for x in same] or ['- —']
    rest = [k for k, _ in skipped if k not in {x[0] for x in same}]
    L += ['', 'Other items there, without a similar app item (%d): %s.' % (len(rest), ', '.join(rest))]
    L += ['', '## Site items without an app photo — keep their current photo (%d)' % len(left)]
    for k in left:
        img = (cards.get(k) or {}).get('img')
        site = ' (a site-only photo, menu/site_photo_map.json)' if img and img.startswith('img/app/') else ''
        L.append('- %s [%s] — %s%s' % (k, secs[k], img or 'no photo', site))
    L += ['', '## App items not used on the site (%d)' % (len(app) - len(used))]
    L += ['- %s — %s' % (a, v['photo']) for a, v in app.items() if a not in used] or ['- —']
    L += ['', '<details><summary>Matched exactly (%d)</summary>\n' % len(exact)]
    L += ['- %s ← %s' % (k, pairs[k][0]) for k in exact]
    L.append('\n</details>')
    return '\n'.join(L) + '\n'


def run(menu=os.path.join(ROOT, 'index.html'), media=MEDIA, overrides=OVERRIDES):
    """→ (map, report text); nothing is written"""
    site = mn.site_keys(menu)
    app = load(media)['items']
    over = {k: v for k, v in load(overrides).items() if not k.startswith('_')} if os.path.isfile(overrides) else {}
    pairs, ambiguous, skipped, bad = match(site, app, over)
    used = {p[0] for p in pairs.values() if p[0]}
    near = near_misses([x for x in site if x[1] not in SKIP_SECTIONS and x[0] not in ambiguous], app, pairs, used)
    cards_path = os.path.join(HERE, 'cards.json')
    cards = load(cards_path) if os.path.isfile(cards_path) else {}
    return build_map(site, app, pairs), report_text(site, app, pairs, ambiguous, skipped, bad, near, cards)


def main(argv=None):
    ap = argparse.ArgumentParser(description='site menu ↔ app photos (menu-media.json) → menu/app_photo_map.json')
    ap.add_argument('--menu', default=os.path.join(ROOT, 'index.html'))
    ap.add_argument('--media', default=MEDIA)
    ap.add_argument('--overrides', default=OVERRIDES)
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--report', default=REPORT)
    ap.add_argument('--dry-run', action='store_true', help='print the report, write nothing')
    a = ap.parse_args(argv)
    m, txt = run(a.menu, a.media, a.overrides)
    if not a.dry_run:
        with open(a.out, 'w', encoding='utf-8') as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
            f.write('\n')
        with open(a.report, 'w', encoding='utf-8') as f:
            f.write(txt)
    sys.stdout.write(txt)
    return 0


if __name__ == '__main__':
    sys.exit(main())
