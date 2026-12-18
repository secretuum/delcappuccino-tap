# Координация — Taplink del Cappuccino

Журнал главного терминала части (`taplink-del-cappuccino-tap-site`).
Главная ветка — `master`. Задачи живут в копиях `.claude/worktrees/<задача>` на ветках `worktree-<задача>`.
Принятые пул-реквесты сливает главный терминал (решение владельца 22.10: «мерджишь всегда сам»). Слияние в `master` —
это сразу выкладка: сайт — статический сайт Render (аккаунт владельца) за Cloudflare, собирается из `master` за 1–5 мин;
кэш Cloudflare `s-maxage=300`. Прямой push в `master` и force push — никто. Задачи от других терминалов (kofe-app и др.)
начинаются после «да» владельца в окне главного: «да», данное в другом окне, сюда не переносится.

## Зоны в `index.html`

Почти весь сайт — один файл, поэтому параллельные задачи делят его по зонам. Чужую зону не правим: нужна правка — пишем её хозяину.

| Задача | Ветка | Зона |
|---|---|---|
| `menu-i18n` — меню на ҚАЗ/ENG | `worktree-menu-i18n` | оверлей меню: разметка `#menu-modal`, массивы `MENU_KITCHEN` / `MENU_BAR` / `MENU_DESSERT`, `MK`, `LEGEND`, `MENU_TABS` и функции отрисовки меню; стили `.mm-*`. Переключатель языка — только внутри оверлея меню. |
| `to-go` — 5-я точка bakery to go | `worktree-to-go` | `BRANCHES` (карточки точек `#loc-grid` из него собирает `tools/seo_jsonld.py` с 22.10.2026, `renderLocations` удалён), модалка выбора филиала (`#modal`), секции hero / strip / about / features / locations / contacts, `<head>` (title, description, og/twitter) — тексты про «4 кофейни» и «24/7». |
| `perf` — оптимизация загрузки | `worktree-perf` | `<head>` (preload, шрифты, иконки, manifest), картинки и ресурсы главной, `assets/`, `sw.js`, `manifest.webmanifest`, `tools/`, `tests/test_perf.py`. После любой правки `index.html` — `python3 tools/sw_version.py`. |
| `glass`, `glass-2` — «стекло» всех кнопок своего цвета и чипы по приложению (решения владельца 02.11; источник — kofe-app 9206813, `glass.ts`, `Button.tsx`, `Chip.tsx`) | `worktree-agent-aedb5e0b769597913` | на время работы: `:root` (токены стекла `--glass-*` всех тонов, `--h-glass*`, `--btn-font`), общий набор слоёв `:where(…)` и тона `--tone-*`; все кнопки главной: `.btn`, `.fab-menu`, `.ib`, `.pill`, `.pill-point`, `.lang-dd summary`; оверлей меню целиком по кнопкам (`.mm-tab`, `.mm-cat`, `.mm-mode-btn`, `.mm-lang-btn`, `.mm-search-btn`, `.mm-search-x`, `.mm-x`, `.mm-card-x`, `.mm-only`, поля рядов `.mm-tabs`/`.mm-cats`); модалки по кнопкам (`.sheet .x`); `404.html` (`a.btn`), `/ugolok` по кнопкам (`.pass-btn`, `.lang-btn`, `.tb-back`) — копии токенов; чипы текстовых меню и отбор правил стекла для /kk/ /en/ в `tools/seo_jsonld.py`. Закрыта 02.11 (#54, #55). |
| `polish-main` — шлифовка мелочей главной (владелец 09.11: «допиливай все детали мелкие») | `worktree-polish-main` | с 09.11: `index.html` целиком, `kk/`, `en/`, `menyu/`, `tools/`, генерируемые `sitemap.xml` и `llms.txt`, `sw.js` (только версия через `tools/sw_version.py`), `manifest.webmanifest`, `robots.txt`; токены `:root` и слои стекла — и их копии в `404.html` и `ugolok/` (тест сверяет дословно). |
| `polish-pages` — шлифовка мелочей остальных страниц (там же) | `worktree-polish-pages` | с 09.11: `ugolok/`, `404.html`, `legal/style.css` — всё, **кроме** `:root`-токенов и слоёв стекла (это `polish-main`). HTML в `/legal/` — от kofe-app байт в байт, не трогаем. Тесты — только `tests/test_ugolok.py`, `tests/test_legal.py` и новый `tests/test_polish_pages.py`. |

Из прежних задач (to-go, menu-i18n, perf, glass) активных исполнителей нет; их строки — кто чем владел последним.

Общие стили (`:root`, базовые классы) — предупредить второго исполнителя перед правкой.

## Redesign in the app style (16.12.2026)

Owner 16.12: redo the whole site in the style of the coffee app (kofe-app), «так же, как приложение»; draft approved
(«окей, всё супер», then «всё, делаем»). Draft canvas: https://claude.ai/artifact/HbKVk1qa3m8meXj7nTZwZg (private to the
owner). Source of the look: design system «del Cappuccino — дизайн-код приложения»
(https://claude.ai/artifact/9ubaD9t8sCEfnGtaZ76CS2) and kofe-app `app/src/theme/` (v5 layout, store-build colours «Ұшқын»).
Owner fixes 16.12: no coffee subscription on the site (not sold yet; the tile goes with the redesign); KMDB halal — the
badge, not a text line. The «Курица гриль» promo (6000 → 3990 ₸) stays; owner 16.12 later: new price 4 500 ₸, 6 000 struck out (`fixes-1612`).

Flow: integration branch `redesign` (from master `2d2be3d`). Each worker branches from `origin/redesign` and opens a PR
into `redesign`; the main terminal reviews and merges it there. `redesign` → `master` is one PR at the very end, after all
zones are in and checked — merging into master is the live deploy, so nothing half-done goes live.

| Task | When | Zone |
|---|---|---|
| `redesign-base` | first, alone | the shared look of every page: `:root` tokens and their copies (`404.html`, `ugolok/`, `tools/feedback_page.py`, `legal/style.css`, `/kk/` `/en/` via `tools/seo_jsonld.py`); fonts (`assets/fonts/`, `tools/fetch_fonts.py`, `@font-face`); base classes of buttons, pills, chips, stickers, segmented controls, cards; tests that pin tokens. No section layout changes. |
| `redesign-home` | after base | home sections of `index.html` (hero, actions, promo, hits shelf, about/features, locations, FAQ, footer, branch modal `#modal`); home code in `tools/home.js`; `tools/near.js`; home generation in `tools/seo_jsonld.py`; `tools/pages_i18n.json`, `tools/faq.json`, `tools/branch_facts.json`, `tools/feature_icons.py`, `tools/flame_frame.py`. |
| `redesign-menu` | after base, parallel to home | menu overlay `#menu-modal` and `.mm-*`, menu code in `tools/home.js`, the dish card; `menyu/`, `kk/menyu/`, `en/menu/`. Menu data (`MENU_*`, prices, names) — no content changes. |
| `redesign-pages` | after base, parallel | `ugolok/`, `otzyv/` (`tools/feedback_page.py`), `404.html`, `legal/style.css`. The HTML in `legal/` comes from kofe-app byte for byte — not touched. |

After `redesign-base` is merged, `:root` changes go only through the main terminal. `sw.js` — only its version, only via
`tools/sw_version.py`. Each later task keeps its own test file `tests/test_redesign_<zone>.py`.

## Медиа мобильного приложения — `/media/app/`

Ролики для kofe-app по фиксированным прямым адресам (имена без хэша — их вписывает приложение). С 06.11.2026 медиафайл
под тем же именем не перезаписывается — правило ниже, раздел «Правило: медиа не перезаписывать».
Исходники — стоковые ролики Mixkit (`~/kofe-design-export/media/video/`), [лицензия Mixkit](https://mixkit.co/license/):
коммерческое использование можно, раздавать как сток нельзя. Поэтому на страницах сайта, в `sitemap.xml`, `llms.txt` и
JSON-LD ссылок на них нет; service worker их не перехватывает. Охраняет `tests/test_app_media.py`.

| Адрес | Исходник Mixkit | Что сделано |
|---|---|---|
| `/media/app/menu-par.mp4` | 43935 steaming cup | перекодирован целиком, 10,4 с |
| `/media/app/napitok-kapuchino.mp4` | 41858 cappuccino pour | перекодирован целиком, 13,8 с |
| `/media/app/napitok-moloko.mp4` | 810 latte art pour | петля 6 с из 10,25–17,25 с исходника (24 к/с): 1-я секунда — кроссфейд кадров 390–413 в 246–269, дальше 270–389; последний кадр (389) стыкуется с первым (390) без рывка |

Все три: H.264 High, yuv420p, 1280×720, без звука, `+faststart`, CRF 20.

### v2 — ролики напитков и групп, `/media/app/v2/` (01.11.2026)

Заказ kofe-app. Готовые файлы «дизайна» (`~/kofe-design-export/media/video-v2/`, там же `manifest.json` со ссылками на
исходники и авторами) скопированы байт в байт, без перекодирования; постеры, json, `_staroe`, `zapas` не брали.
Исходники — стоковые ролики Pexels ([лицензия Pexels](https://www.pexels.com/license/): коммерция можно, раздавать как
сток нельзя), кроме `latte.mp4`. Правила те же, что для трёх выше: ссылок со страниц, `sitemap.xml`, `llms.txt` и JSON-LD
нет, service worker не перехватывает (выход по префиксу `/media/app/`). Все: H.264 High, yuv420p, 720×1280 (вертикаль),
без звука, `+faststart`, ≤ ~1,5 МБ. Охраняет `tests/test_app_media.py`.

| Адрес | Что | Длит. |
|---|---|---|
| `/media/app/v2/espresso.mp4` | эспрессо | 7 с |
| `/media/app/v2/espresso-dvoinoi.mp4` | двойной эспрессо — тот же файл, что `espresso.mp4` (решение заказчика) | 7 с |
| `/media/app/v2/amerikano.mp4` | американо | 7 с |
| `/media/app/v2/kapuchino.mp4` | капучино | 7 с |
| `/media/app/v2/latte.mp4` | латте — **файл владельца, см. ниже** | 7 с |
| `/media/app/v2/flet-uait.mp4` | флэт уайт | 7 с |
| `/media/app/v2/raf-klassicheskii.mp4` | раф классический | 5 с |
| `/media/app/v2/raf-medovyi.mp4` | раф медовый (монтаж: фото чашки + ковш с мёдом из ролика) | 2,4 с |
| `/media/app/v2/gruppa-moloko.mp4` | группа «Молоко» | 7 с |
| `/media/app/v2/gruppa-siropy.mp4` | группа «Сиропы» | 7 с |
| `/media/app/v2/gruppa-mod-kofe.mp4` | группа «Мод кофе» | 7 с |
| `/media/app/v2/gruppa-dopolnitelno.mp4` | группа «Дополнительно» | 7 с |
| `/media/app/v2/gruppa-podacha.mp4` | группа «Подача» | 5,2 с |

**`latte.mp4` — файл владельца, права не проверены.** Нарезка из ролика из «Загрузок» владельца, источник и лицензия
не выяснены. Лежит только на время тестов приложения; к релизу заказчик заменит его на том же адресе.
С 06.11 на том же адресе не заменяем (правило ниже): латте из стока Mixkit уже лежит новым файлом — `v3/latte.mp4`.

### v3 — `/media/app/v3/` (05.11.2026)

Заказ kofe-app. Готовые файлы «дизайна» (`~/kofe-design-export/media/video-v3/`) скопированы байт в байт, без
перекодирования (sha256 источника и копии сверены): 10 роликов, 10 обложек `*-poster.jpg` (первый кадр ролика, JPEG
720×1280) и `manifest.json`. На сайте — урезанный публичный manifest (`manifest.public.json` kofe-app под именем
`manifest.json`; замена 05.11 по их просьбе): `{"files": [...]}`, по записи на ролик — `file`, `poster`, `license`
(название лицензии + ссылка на её текст). Полный manifest (исходники, отрезки, кроп, авторы стоков, внутренние заметки)
остаётся у kofe-app локально. Не брали `contact-sheet.png`, `EXPO_PUBLIC_DRINK_VIDEOS.json`, `MENU_HERO.md`,
`README.md`. Стадия — альфа/MVP: временные стоки, потом своя съёмка (решение владельца 01.11).

Лицензии разные, по файлу (подтверждено kofe-app 05.11, совпадает с полем `license` в `manifest.json`):
[Mixkit Free License](https://mixkit.co/license/#videoFree) (Free, не Restricted), [Coverr License](https://coverr.co/license),
[Pexels License](https://www.pexels.com/license/). У всех трёх: коммерция и приложения можно, атрибуция не нужна,
раздавать или перезаливать файл как сток нельзя. Обложка — кадр своего ролика, лицензия та же. Правила те же, что для
v1/v2: ссылок со страниц, `sitemap.xml`, `llms.txt` и JSON-LD нет; service worker не перехватывает (выход по префиксу
`/media/app/` — и для обложек `.jpg`, и для `manifest.json`). Ролики: H.264 High, yuv420p, 720×1280, 30 к/с, без звука,
`+faststart`, 0,23–0,47 МБ (≤ ~1 МБ); обложки 34–111 КБ (≤ ~200 КБ); всего 21 файл, 4 020 077 байт (с публичным
manifest). `menu-par.mp4` и соседи (v1) и `v2/` не трогали — на них ссылаются установленные сборки. Охраняет
`tests/test_app_media.py` (+ `test_perf`, прогоны `app_v3_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v3/espresso.mp4` | Mixkit Free License | эспрессо **и** эспрессо двойной — один файл (решение владельца); застабилизирован; 6,5 с |
| `/media/app/v3/espresso-poster.jpg` | Mixkit Free License | обложка эспрессо и эспрессо двойного |
| `/media/app/v3/amerikano.mp4` | Coverr License | американо; кроп растянут ×1,9 — мягче остальных; 5 с |
| `/media/app/v3/amerikano-poster.jpg` | Coverr License | обложка американо |
| `/media/app/v3/kapuchino.mp4` | Mixkit Free License | капучино, макро «лист», почти неподвижно; 6,5 с |
| `/media/app/v3/kapuchino-poster.jpg` | Mixkit Free License | обложка капучино |
| `/media/app/v3/latte.mp4` | Mixkit Free License | латте; **теперь сток Mixkit** — в v2 `latte.mp4` был файл владельца с непроверенными правами; 6,5 с |
| `/media/app/v3/latte-poster.jpg` | Mixkit Free License | обложка латте |
| `/media/app/v3/flet-uait.mp4` | Mixkit Free License | флэт уайт, макро розетты, почти неподвижно; 6 с |
| `/media/app/v3/flet-uait-poster.jpg` | Mixkit Free License | обложка флэт уайта |
| `/media/app/v3/raf-klassicheskii.mp4` | Pexels License | раф классический — тот же ролик, что `v2/raf-klassicheskii.mp4` (sha256 совпадает); 5 с |
| `/media/app/v3/raf-klassicheskii-poster.jpg` | Pexels License | **новая** обложка: снята с кадра 0 (обложка v2 была другим кадром — ролик «прыгал» бы на старте) |
| `/media/app/v3/raf-medovyi.mp4` | Mixkit Free License | раф медовый: мёд стекает с ложки, замедлено до 0,75×; самого рафа в кадре нет; 5,1 с |
| `/media/app/v3/raf-medovyi-poster.jpg` | Mixkit Free License | обложка рафа медового |
| `/media/app/v3/glavnaya.mp4` | Coverr License | главная, основной: молоко закручивается в тёмный кофе; 6 с |
| `/media/app/v3/glavnaya-poster.jpg` | Coverr License | обложка главной (основной) |
| `/media/app/v3/glavnaya-207.mp4` | Mixkit Free License | главная, запасной 1: завитки сливок, тёмный; 6 с |
| `/media/app/v3/glavnaya-207-poster.jpg` | Mixkit Free License | обложка главной (запасной 1) |
| `/media/app/v3/glavnaya-7517.mp4` | Coverr License | главная, запасной 2: зёрна в молоке, **светлый** (статус-бар над ним — на стороне kofe-app); 6 с |
| `/media/app/v3/glavnaya-7517-poster.jpg` | Coverr License | обложка главной (запасной 2) |
| `/media/app/v3/manifest.json` | — (описание, не медиа) | публичный: `{"files": [...]}`, 10 записей по одной на ролик, только `file`, `poster`, `license` (со ссылкой на текст); полный — у kofe-app; тест сверяет записи с папкой и лицензиями таблицы, следит, что нет авторов, исходников и заметок |

### v4 — `/media/app/v4/` (09.11.2026)

Заказ kofe-app, «да» владельца 09.11. Причина — владелец о v3: «слишком сжатые, пиксельные». «Дизайн» пересобрал те же
10 роликов из оригиналов со страниц стоков (отрезки, кроп, петли, стабилизация и замедление — как в v3; три источника в 4K,
семь в 1080p — больше бесплатно не отдают) и сжал мягче. Готовые файлы (`~/kofe-design-export/media/video-v4/`) скопированы
байт в байт, без перекодирования (sha256 источника и копии сверены): 10 роликов, 10 обложек `*-poster.jpg` (кадр 0 ролика,
JPEG 1080×1920) и публичный `manifest.public.json` под именем `manifest.json`, как в v3. Не брали полный `manifest.json`
(авторы, исходники, заметки), `README.md`, `contact-sheet.png`, `comparison.png`.

Стоки, страницы исходников и лицензии — те же, что у v3 (сверено по manifest и README kofe-app; лицензии перепроверены
kofe-app на страницах 09.11). Правила те же, что для v1–v3: ссылок со страниц, `sitemap.xml`, `llms.txt` и JSON-LD нет;
service worker не перехватывает (выход по префиксу `/media/app/`). Ролики: H.264 High@4.0, yuv420p, **1080×1920**, 30 к/с,
без звука, `+faststart`, CRF 21 (латте 22), 1,01–2,59 МБ (≤ 3,2 МБ, как в check.py «дизайна»); обложки 66–212 КБ
(≤ 500 КБ); всего 21 файл, 17 748 516 байт — в ~4,4 раза тяжелее v3 (design просит проверить загрузку по мобильной сети).
`menu-par.mp4` и соседи (v1), `v2/`, `v3/` и `menu-media.json` не трогали — на них ссылаются установленные сборки; список
`menu-media.json` переводится на v4 отдельным шагом после выкладки этих файлов (`check.py --online` смотрит живой сайт).
Охраняет `tests/test_app_media.py` (+ `test_perf`, прогоны `app_v4_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v4/espresso.mp4` | Mixkit Free License | эспрессо **и** эспрессо двойной — один файл; источник вертикальный 1080×1920, без кропа, застабилизирован; 6,5 с, 1,01 МБ |
| `/media/app/v4/espresso-poster.jpg` | Mixkit Free License | обложка эспрессо и эспрессо двойного |
| `/media/app/v4/amerikano.mp4` | Coverr License | американо; источник 1920×1012, кроп растянут ×1,9; 5 с, 1,26 МБ |
| `/media/app/v4/amerikano-poster.jpg` | Coverr License | обложка американо |
| `/media/app/v4/kapuchino.mp4` | Mixkit Free License | капучино; из 4K (кроп уменьшен, не растянут); 6,5 с, 1,20 МБ |
| `/media/app/v4/kapuchino-poster.jpg` | Mixkit Free License | обложка капучино |
| `/media/app/v4/latte.mp4` | Mixkit Free License | латте; из 4K, CRF 22 — самый тяжёлый; 6,5 с, 2,59 МБ |
| `/media/app/v4/latte-poster.jpg` | Mixkit Free License | обложка латте |
| `/media/app/v4/flet-uait.mp4` | Mixkit Free License | флэт уайт; источник 1080p, кроп растянут ×1,78; 6 с, 1,04 МБ |
| `/media/app/v4/flet-uait-poster.jpg` | Mixkit Free License | обложка флэт уайта |
| `/media/app/v4/raf-klassicheskii.mp4` | Pexels License | раф классический — **собран заново** из оригинала 1080×1920 (в v3 — ролик v2 байт в байт); кадр 0 — тот же момент, что обложка v3; 5 с, 1,66 МБ |
| `/media/app/v4/raf-klassicheskii-poster.jpg` | Pexels License | обложка рафа классического (кадр 0 нового ролика) |
| `/media/app/v4/raf-medovyi.mp4` | Mixkit Free License | раф медовый; из 4K, замедлено до 0,75×; 5,1 с, 1,83 МБ |
| `/media/app/v4/raf-medovyi-poster.jpg` | Mixkit Free License | обложка рафа медового |
| `/media/app/v4/glavnaya.mp4` | Coverr License | главная, основной; источник 1080p, кроп растянут ×1,78; 6 с, 2,43 МБ |
| `/media/app/v4/glavnaya-poster.jpg` | Coverr License | обложка главной (основной) |
| `/media/app/v4/glavnaya-207.mp4` | Mixkit Free License | главная, запасной 1, тёмный; источник 1080p, ×1,78; 6 с, 2,15 МБ |
| `/media/app/v4/glavnaya-207-poster.jpg` | Mixkit Free License | обложка главной (запасной 1) |
| `/media/app/v4/glavnaya-7517.mp4` | Coverr License | главная, запасной 2, **светлый**; источник 1080p, ×1,78; 6 с, 1,47 МБ |
| `/media/app/v4/glavnaya-7517-poster.jpg` | Coverr License | обложка главной (запасной 2) |
| `/media/app/v4/manifest.json` | — (описание, не медиа) | публичный, как в v3: `{"files": [...]}`, 10 записей, только `file`, `poster`, `license`; байт в байт совпадает с `v3/manifest.json` (имена и лицензии не менялись); полный — у kofe-app |

### v5 — `/media/app/v5/` (25.11.2026)

Заказ kofe-app (prilozhenie-kofe-main), «да» владельца 25.11: «на новые видео обнови». Это **свои ролики владельца**, не
сток: «дизайн» перекодировал их (`~/kofe-design-export/media/video-v5/`), файлы скопированы байт в байт, без
перекодирования (sha256 источника и копии сверены): 8 роликов и 8 обложек `*-poster.jpg` (кадр 0 ролика, JPEG 1080×1920),
16 файлов, 8 697 011 байт. `manifest.json` не выкладываем (лицензия одна — владелец; полный
manifest и `README.md` остаются у дизайна). `neizvestnyi-okno.mp4` не выложен: владелец его не использует (нужен
однотонный фон). Ролики: H.264 High@4.0, yuv420p, 1080×1920, 24 к/с, без звука, `+faststart`, CRF 21, 0,71–1,37 МБ;
обложки 34–123 КБ — в пределах v4 (≤ 3,2 МБ / ≤ 500 КБ). Петли «кадр в кадр» нет (на стыке возможен скачок).
v1–v4 и `menu-media.json` не трогали; список переводится на v5 отдельным шагом после выкладки (`check.py --online`).
Правила те же: ссылок со страниц нет, service worker не перехватывает. Охраняет `tests/test_app_media.py`
(+ `test_perf`, прогоны `app_v5_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v5/amerikano.mp4` | свой ролик владельца | американо; 5 с, 1,37 МБ |
| `/media/app/v5/amerikano-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/doppio.mp4` | свой ролик владельца | доппио (в черновике списка — «эспрессо двойной»); 5 с, 0,71 МБ |
| `/media/app/v5/doppio-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/espresso.mp4` | свой ролик владельца | эспрессо; 5 с, 0,89 МБ |
| `/media/app/v5/espresso-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/kofeinyi-glintvein.mp4` | свой ролик владельца | кофейный глинтвейн (позиции в iiko пока нет); 5 с, 1,02 МБ |
| `/media/app/v5/kofeinyi-glintvein-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/latte.mp4` | свой ролик владельца | латте; 5 с, 1,06 МБ |
| `/media/app/v5/latte-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/latte-steklo.mp4` | свой ролик владельца | латте в стекле (какой из двух латте — решает владелец); 5 с, 0,91 МБ |
| `/media/app/v5/latte-steklo-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/neizvestnyi.mp4` | свой ролик владельца | напиток, название пока неизвестно; в список не внесён; 5 с, 1,33 МБ |
| `/media/app/v5/neizvestnyi-poster.jpg` | свой ролик владельца | обложка (кадр 0) |
| `/media/app/v5/speshl.mp4` | свой ролик владельца | спешл (названия позиции пока нет); 5 с, 0,84 МБ |
| `/media/app/v5/speshl-poster.jpg` | свой ролик владельца | обложка (кадр 0) |

### v7 — `/media/app/v7/` (30.11.2026)

**Удалено 30.11.2026, PR #85** (с «да» владельца; список на `v9/`) — папки в репозитории нет, ниже история.

Задача «медиа v7» (kofe-app), «да» владельца 30.11. Новые ролики напитков — **свои ролики владельца**, сделаны ИИ по
его заказу (Google Flow, Higgsfield, Adobe Firefly; промпты и вердикты — у дизайна, `video-v7/PROMPTY.json`), апскейл
до 1080×1920 и 48 к/с (`~/kofe-design-export/media/video-v7/1080p48/`, CRF 16, 5–14 МБ — мастер-копии, не меняются).
На сайт — облегчённые копии для мобильной сети: H.264 High@4.2, yuv420p, 1080×1920, 48 к/с (все кадры мастера), без
звука, `+faststart`, CRF 25, maxrate 2,8 Мбит/с (preset medium); 25 роликов 1,16–2,77 МБ и 25 обложек `*-poster.jpg`
(JPEG 1080×1920, 79–203 КБ), 50 файлов, 49 252 740 байт — в пределах v4 (≤ 3,2 МБ / ≤ 500 КБ). Ролик **заканчивается
обложкой** (старт — пустой стол или заготовка, финал — кадр-обложка), поэтому обложка здесь — последний кадр ролика,
а не кадр 0. У айс капучино и айс клубничного капучино — по два варианта; в список внесён один (v2), второй выложен для
замены одной правкой списка. Папки `v6/` нет (список v6 был только на `v5/`). v1–v5 не трогали. Правила те же: ссылок со
страниц нет, service worker не перехватывает. Охраняет `tests/test_app_media.py` (+ `test_perf`, прогоны `app_v7_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v7/ays-amerikano.mp4` | свой ролик владельца | «айс американо»; 8,0 с, 2,68 МБ |
| `/media/app/v7/ays-amerikano-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-kapuchino-v1.mp4` | свой ролик владельца | айс капучино, вариант v1 (пена сверху); в список не внесён; 8,0 с, 1,41 МБ |
| `/media/app/v7/ays-kapuchino-v1-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-kapuchino-v2.mp4` | свой ролик владельца | «айс капучино» (вариант v2: эспрессо на дне, льют молоко); 8,0 с, 1,93 МБ |
| `/media/app/v7/ays-kapuchino-v2-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-klubnichnyi-kapuchino-v1-oblet.mp4` | свой ролик владельца | айс клубничный капучино, вариант v1 (облёт); в список не внесён; 8,0 с, 1,27 МБ |
| `/media/app/v7/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-klubnichnyi-kapuchino-v2-sifon.mp4` | свой ролик владельца | «айс клубничный капучино» (вариант v2: сифон); 8,0 с, 1,33 МБ |
| `/media/app/v7/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-latte.mp4` | свой ролик владельца | «айс латте»; 8,0 с, 1,29 МБ |
| `/media/app/v7/ays-latte-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ays-matcha-malina-tonik.mp4` | свой ролик владельца | «айс матча малина тоник»; 8,0 с, 1,42 МБ |
| `/media/app/v7/ays-matcha-malina-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/bambl-kofe.mp4` | свой ролик владельца | «бамбл кофе»; 8,0 с, 1,63 МБ |
| `/media/app/v7/bambl-kofe-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/batch-bryu.mp4` | свой ролик владельца | «батч брю»; 8,0 с, 2,77 МБ |
| `/media/app/v7/batch-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/espresso-tonik.mp4` | свой ролик владельца | «эспрессо-тоник»; 8,0 с, 2,02 МБ |
| `/media/app/v7/espresso-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/flat-uayt.mp4` | свой ролик владельца | «флэт уайт»; 8,0 с, 2,24 МБ |
| `/media/app/v7/flat-uayt-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/frappuchino.mp4` | свой ролик владельца | «фраппучино»; 8,0 с, 1,87 МБ |
| `/media/app/v7/frappuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ginger-tonik.mp4` | свой ролик владельца | «ginger тоник»; 8,0 с, 2,64 МБ |
| `/media/app/v7/ginger-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/ice-cream-cola.mp4` | свой ролик владельца | «ice cream cola»; 8,0 с, 2,11 МБ |
| `/media/app/v7/ice-cream-cola-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/kapuchino.mp4` | свой ролик владельца | «капучино»; 8,0 с, 2,27 МБ |
| `/media/app/v7/kapuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/kiwi-tonik.mp4` | свой ролик владельца | «киви тоник»; 8,0 с, 1,80 МБ |
| `/media/app/v7/kiwi-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/kold-bryu.mp4` | свой ролик владельца | «колд-брю»; 8,0 с, 1,90 МБ |
| `/media/app/v7/kold-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/latte-pechenye.mp4` | свой ролик владельца | «латте печенье»; 8,0 с, 1,62 МБ |
| `/media/app/v7/latte-pechenye-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/matcha-latte-400.mp4` | свой ролик владельца | «матча латте»; 8,0 с, 2,24 МБ |
| `/media/app/v7/matcha-latte-400-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/matcha-plombir.mp4` | свой ролик владельца | «матча пломбир»; 8,0 с, 1,52 МБ |
| `/media/app/v7/matcha-plombir-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/mokkachino.mp4` | свой ролик владельца | «моккачино»; 8,0 с, 1,32 МБ |
| `/media/app/v7/mokkachino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/purover-v60.mp4` | свой ролик владельца | «пуровер v60»; 8,0 с, 2,30 МБ |
| `/media/app/v7/purover-v60-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/raf-klassicheskii.mp4` | свой ролик владельца | «раф классический»; 8,0 с, 1,28 МБ |
| `/media/app/v7/raf-klassicheskii-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/raf-medovyi.mp4` | свой ролик владельца | «раф медовый»; 8,0 с, 1,99 МБ |
| `/media/app/v7/raf-medovyi-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |
| `/media/app/v7/raf-solenaya-karamel.mp4` | свой ролик владельца | «раф солёная карамель»; 5,2 с, 1,16 МБ |
| `/media/app/v7/raf-solenaya-karamel-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика) |

### v8 — `/media/app/v8/` (30.11.2026)

**Удалено 30.11.2026, PR #85** (с «да» владельца; список на `v9/`) — папки в репозитории нет, ниже история.

Задача «медиа v8» (kofe-app), «да» владельца 30.11. Те же 25 роликов v7 из тех же мастер-копий
(`~/kofe-design-export/media/video-v7/1080p48/`), пережаты бережнее: v7 (CRF 25, maxrate 2,8 Мбит/с) владелец оценил
«качество такое себе», «пусть будет тяжелее». Параметры: H.264 High, `-preset slow -crf 20`, **без maxrate**, yuv420p,
1080×1920, 48 к/с (все кадры мастера), без звука, `+faststart`. SSIM к мастеру: айс латте 0,994, раф медовый 0,986,
капучино 0,981, батч брю 0,979 (самый «шумный» кадр). 25 роликов 3,11–8,15 МБ и 25 обложек, 50 файлов, 126 436 266 байт.
**Предел веса ролика v8 — 10 МБ** (`MAX_BYTES_V8`; v1–v7 — прежние пределы): с CRF 20 самый тяжёлый ролик 8,15 МБ
(капучино), запас ~20 %; check.py «дизайна» поднят до того же предела (`MM_MAX` в тестах = check.py). Обложки — копии
`v7/` байт в байт (тот же последний кадр того же мастера), лежат в `v8/`, чтобы версия была целиком в одной папке;
исключение — **капучино**: мастер заменён (владелец выбрал вариант «рука ставит чашку»), ролик и обложка (последний кадр
нового мастера, JPEG q3) новые. Новая папка, а не новые имена в `v7/` — обход кэша Cloudflare и телефонов (правило ниже).
Список `menu-media.json` переведён на `v8/` теми же 23 позициями (см. «Список медиа меню»). v1–v7 не трогали, файлы
`v7/` остаются (на них ссылаются установленные сборки и кэш). Охраняет `tests/test_app_media.py` (+ `test_perf`,
прогоны `app_v8_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v8/ays-amerikano.mp4` | свой ролик владельца | «айс американо»; 8,0 с, 6,80 МБ |
| `/media/app/v8/ays-amerikano-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-kapuchino-v1.mp4` | свой ролик владельца | айс капучино, вариант v1 (пена сверху); в список не внесён; 8,0 с, 3,22 МБ |
| `/media/app/v8/ays-kapuchino-v1-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-kapuchino-v2.mp4` | свой ролик владельца | «айс капучино» (вариант v2: эспрессо на дне, льют молоко); 8,0 с, 4,15 МБ |
| `/media/app/v8/ays-kapuchino-v2-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-klubnichnyi-kapuchino-v1-oblet.mp4` | свой ролик владельца | айс клубничный капучино, вариант v1 (облёт); в список не внесён; 8,0 с, 3,37 МБ |
| `/media/app/v8/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-klubnichnyi-kapuchino-v2-sifon.mp4` | свой ролик владельца | «айс клубничный капучино» (вариант v2: сифон); 8,0 с, 3,22 МБ |
| `/media/app/v8/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-latte.mp4` | свой ролик владельца | «айс латте»; 8,0 с, 3,11 МБ |
| `/media/app/v8/ays-latte-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ays-matcha-malina-tonik.mp4` | свой ролик владельца | «айс матча малина тоник»; 8,0 с, 3,75 МБ |
| `/media/app/v8/ays-matcha-malina-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/bambl-kofe.mp4` | свой ролик владельца | «бамбл кофе»; 8,0 с, 3,92 МБ |
| `/media/app/v8/bambl-kofe-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/batch-bryu.mp4` | свой ролик владельца | «батч брю»; 8,0 с, 7,72 МБ |
| `/media/app/v8/batch-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/espresso-tonik.mp4` | свой ролик владельца | «эспрессо-тоник»; 8,0 с, 5,13 МБ |
| `/media/app/v8/espresso-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/flat-uayt.mp4` | свой ролик владельца | «флэт уайт»; 8,0 с, 6,66 МБ |
| `/media/app/v8/flat-uayt-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/frappuchino.mp4` | свой ролик владельца | «фраппучино»; 8,0 с, 5,29 МБ |
| `/media/app/v8/frappuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ginger-tonik.mp4` | свой ролик владельца | «ginger тоник»; 8,0 с, 6,88 МБ |
| `/media/app/v8/ginger-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/ice-cream-cola.mp4` | свой ролик владельца | «ice cream cola»; 8,0 с, 5,03 МБ |
| `/media/app/v8/ice-cream-cola-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/kapuchino.mp4` | свой ролик владельца | «капучино» — новый мастер «рука ставит чашку» (выбор владельца 30.11); 7,9 с, 8,15 МБ |
| `/media/app/v8/kapuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), новая |
| `/media/app/v8/kiwi-tonik.mp4` | свой ролик владельца | «киви тоник»; 8,0 с, 4,23 МБ |
| `/media/app/v8/kiwi-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/kold-bryu.mp4` | свой ролик владельца | «колд-брю»; 8,0 с, 4,71 МБ |
| `/media/app/v8/kold-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/latte-pechenye.mp4` | свой ролик владельца | «латте печенье»; 8,0 с, 5,11 МБ |
| `/media/app/v8/latte-pechenye-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/matcha-latte-400.mp4` | свой ролик владельца | «матча латте»; 8,0 с, 6,82 МБ |
| `/media/app/v8/matcha-latte-400-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/matcha-plombir.mp4` | свой ролик владельца | «матча пломбир»; 8,0 с, 3,45 МБ |
| `/media/app/v8/matcha-plombir-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/mokkachino.mp4` | свой ролик владельца | «моккачино»; 8,0 с, 3,52 МБ |
| `/media/app/v8/mokkachino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/purover-v60.mp4` | свой ролик владельца | «пуровер v60»; 8,0 с, 6,35 МБ |
| `/media/app/v8/purover-v60-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/raf-klassicheskii.mp4` | свой ролик владельца | «раф классический»; 8,0 с, 3,60 МБ |
| `/media/app/v8/raf-klassicheskii-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/raf-medovyi.mp4` | свой ролик владельца | «раф медовый»; 8,0 с, 5,61 МБ |
| `/media/app/v8/raf-medovyi-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |
| `/media/app/v8/raf-solenaya-karamel.mp4` | свой ролик владельца | «раф солёная карамель»; 5,2 с, 3,22 МБ |
| `/media/app/v8/raf-solenaya-karamel-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), копия `v7/` байт в байт |

### v9 — `/media/app/v9/` (30.11.2026)

Задача «медиа v9» (kofe-app), «да» владельца 30.11: «добавим плёночное зерно, сила 9.9». Те же 25 роликов из тех же
мастер-копий (`~/kofe-design-export/media/video-v7/1080p48/`) + зерно: фильтр ffmpeg `noise=c0s=10:c0f=t+u` (временное
равномерное зерно по яркости), дальше как v8 — H.264 High CRF 20 (`-preset slow -crf 20`), без maxrate, yuv420p, 1080×1920,
48 к/с (все кадры мастера), без звука, `+faststart`. Зерно сжимается плохо: 25 роликов 5,86–11,72 МБ (v8 — 3,11–8,15),
вместе с 25 обложками 50 файлов, 201 065 760 байт. **Предел веса ролика v9 — 15 МБ** (`MAX_BYTES_V9`, владелец согласен на
тяжёлые; v1–v8 — прежние пределы); check.py «дизайна» поднят до того же предела (`MM_MAX` = check.py). Обложки — без
зерна: копии `v8/` байт в байт, кроме **капучино** — мастер снова заменён (вариант «рука ставит чашку, держа за блюдце»),
ролик и обложка (последний кадр нового мастера) новые. Список `menu-media.json` переведён на `v9/` теми же 23 позициями.
v1–v8 не трогали. Охраняет `tests/test_app_media.py` (+ `test_perf`, прогоны `app_v9_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v9/ays-amerikano.mp4` | свой ролик владельца | «айс американо»; 8,0 с, 10,17 МБ |
| `/media/app/v9/ays-amerikano-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-kapuchino-v1.mp4` | свой ролик владельца | айс капучино, вариант v1 (пена сверху); в список не внесён; 8,0 с, 5,96 МБ |
| `/media/app/v9/ays-kapuchino-v1-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-kapuchino-v2.mp4` | свой ролик владельца | «айс капучино» (вариант v2: эспрессо на дне, льют молоко); 8,0 с, 6,90 МБ |
| `/media/app/v9/ays-kapuchino-v2-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-klubnichnyi-kapuchino-v1-oblet.mp4` | свой ролик владельца | айс клубничный капучино, вариант v1 (облёт); в список не внесён; 8,0 с, 6,30 МБ |
| `/media/app/v9/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-klubnichnyi-kapuchino-v2-sifon.mp4` | свой ролик владельца | «айс клубничный капучино» (вариант v2: сифон); 8,0 с, 5,86 МБ |
| `/media/app/v9/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-latte.mp4` | свой ролик владельца | «айс латте»; 8,0 с, 6,12 МБ |
| `/media/app/v9/ays-latte-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ays-matcha-malina-tonik.mp4` | свой ролик владельца | «айс матча малина тоник»; 8,0 с, 6,66 МБ |
| `/media/app/v9/ays-matcha-malina-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/bambl-kofe.mp4` | свой ролик владельца | «бамбл кофе»; 8,0 с, 6,22 МБ |
| `/media/app/v9/bambl-kofe-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/batch-bryu.mp4` | свой ролик владельца | «батч брю»; 8,0 с, 11,72 МБ |
| `/media/app/v9/batch-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/espresso-tonik.mp4` | свой ролик владельца | «эспрессо-тоник»; 8,0 с, 8,60 МБ |
| `/media/app/v9/espresso-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/flat-uayt.mp4` | свой ролик владельца | «флэт уайт»; 8,0 с, 9,51 МБ |
| `/media/app/v9/flat-uayt-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/frappuchino.mp4` | свой ролик владельца | «фраппучино»; 8,0 с, 8,15 МБ |
| `/media/app/v9/frappuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ginger-tonik.mp4` | свой ролик владельца | «ginger тоник»; 8,0 с, 10,93 МБ |
| `/media/app/v9/ginger-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/ice-cream-cola.mp4` | свой ролик владельца | «ice cream cola»; 8,0 с, 8,42 МБ |
| `/media/app/v9/ice-cream-cola-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/kapuchino.mp4` | свой ролик владельца | «капучино» — новый мастер «рука ставит чашку, держа за блюдце» (30.11); 8,0 с, 9,35 МБ |
| `/media/app/v9/kapuchino-poster.jpg` | свой ролик владельца | обложка (последний кадр нового мастера, без зерна), новая |
| `/media/app/v9/kiwi-tonik.mp4` | свой ролик владельца | «киви тоник»; 8,0 с, 7,10 МБ |
| `/media/app/v9/kiwi-tonik-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/kold-bryu.mp4` | свой ролик владельца | «колд-брю»; 8,0 с, 8,65 МБ |
| `/media/app/v9/kold-bryu-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/latte-pechenye.mp4` | свой ролик владельца | «латте печенье»; 8,0 с, 8,90 МБ |
| `/media/app/v9/latte-pechenye-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/matcha-latte-400.mp4` | свой ролик владельца | «матча латте»; 8,0 с, 10,03 МБ |
| `/media/app/v9/matcha-latte-400-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/matcha-plombir.mp4` | свой ролик владельца | «матча пломбир»; 8,0 с, 6,13 МБ |
| `/media/app/v9/matcha-plombir-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/mokkachino.mp4` | свой ролик владельца | «моккачино»; 8,0 с, 5,91 МБ |
| `/media/app/v9/mokkachino-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/purover-v60.mp4` | свой ролик владельца | «пуровер v60»; 8,0 с, 9,48 МБ |
| `/media/app/v9/purover-v60-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/raf-klassicheskii.mp4` | свой ролик владельца | «раф классический»; 8,0 с, 6,42 МБ |
| `/media/app/v9/raf-klassicheskii-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/raf-medovyi.mp4` | свой ролик владельца | «раф медовый»; 8,0 с, 8,43 МБ |
| `/media/app/v9/raf-medovyi-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |
| `/media/app/v9/raf-solenaya-karamel.mp4` | свой ролик владельца | «раф солёная карамель»; 5,2 с, 5,92 МБ |
| `/media/app/v9/raf-solenaya-karamel-poster.jpg` | свой ролик владельца | обложка (последний кадр ролика), без зерна, копия `v8/` байт в байт |

### v10 — `/media/app/v10/` (01.12.2026)

Задача «медиа v10, 2K» (kofe-app), «делай» владельца 01.12. Те же 25 роликов в **2K — 1440×2560**, 48 к/с: мастер-копии
дизайна `~/kofe-design-export/media/video-v7/2k48/` (апскейл SeedVR2 до 2K + 48 к/с), то же зерно `noise=c0s=10:c0f=t+u` и
то же сжатие — H.264 High CRF 20 (`-preset slow -crf 20`), yuv420p, без звука, `+faststart`. Готовые файлы дизайна
`<имя>_2k48_zerno.mp4` скопированы байт в байт под именами v9. Плюс **3 новых напитка** (`kakao-3011/` дизайна):
`marshmallow-flame`, `matcha-smores` — байт в байт; `hodzicha-vanil-kardamon` — замедленный вариант (принят владельцем),
готовый файл 21,56 МБ не проходил предел, поэтому перекодирован из него же `-crf 21` без фильтров (зерно второй раз не
накладывали; SSIM к готовому 0,982). Этих трёх напитков **в iiko ещё нет**: названия в списке временные, со слов владельца —
**сверить с iiko после заведения** (ключ списка должен совпасть с названием позиции). Четвёртый ролик дизайна
(`kakao-morozhenoe`) не выкладывали. Обложки — 1440×2560, последний кадр мастера 2K без зерна (`ffmpeg -sseof -0.5 … -q:v 2`,
как обложка капучино в v9); у двух какао — готовые `oblozhka_2k.jpg` дизайна (тот же способ, байт в байт).
28 роликов 11,29–19,43 МБ, 29 обложек 54–493 КБ (28 к роликам 2K + `amerikano-poster.jpg` 1080×1920 — последний кадр
`v5/amerikano.mp4`, 01.12), 57 файлов, 395 955 024 байт. **Предел веса ролика v10 — 20 МБ**
(`MAX_BYTES_V10`; v1–v9 — прежние пределы); check.py «дизайна» поднят до того же предела (`MM_MAX` = check.py). Предел
обложки прежний — 500 КБ. Список `menu-media.json` переведён на `v10/` (23 позиции) + 3 новых + обложка «американо». v1–v9 не трогали.
Охраняет `tests/test_app_media.py` (+ `test_perf`, прогоны `app_v10_*`).

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v10/amerikano-poster.jpg` | свой ролик владельца | обложка «американо» 1080×1920 (последний кадр `v5/amerikano.mp4`, 54 КБ; старая обложка `v5/` — слишком крупный план) |
| `/media/app/v10/ays-amerikano.mp4` | свой ролик владельца | «айс американо»; 8,0 с, 16,40 МБ |
| `/media/app/v10/ays-amerikano-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-kapuchino-v1.mp4` | свой ролик владельца | айс капучино, вариант v1 (пена сверху); в список не внесён; 8,0 с, 12,25 МБ |
| `/media/app/v10/ays-kapuchino-v1-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-kapuchino-v2.mp4` | свой ролик владельца | «айс капучино» (вариант v2: эспрессо на дне, льют молоко); 8,0 с, 12,85 МБ |
| `/media/app/v10/ays-kapuchino-v2-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-klubnichnyi-kapuchino-v1-oblet.mp4` | свой ролик владельца | айс клубничный капучино, вариант v1 (облёт); в список не внесён; 8,0 с, 11,93 МБ |
| `/media/app/v10/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-klubnichnyi-kapuchino-v2-sifon.mp4` | свой ролик владельца | «айс клубничный капучино» (вариант v2: сифон); 8,0 с, 12,18 МБ |
| `/media/app/v10/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-latte.mp4` | свой ролик владельца | «айс латте»; 8,0 с, 12,46 МБ |
| `/media/app/v10/ays-latte-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ays-matcha-malina-tonik.mp4` | свой ролик владельца | «айс матча малина тоник»; 8,0 с, 13,35 МБ |
| `/media/app/v10/ays-matcha-malina-tonik-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/bambl-kofe.mp4` | свой ролик владельца | «бамбл кофе»; 8,0 с, 11,83 МБ |
| `/media/app/v10/bambl-kofe-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/batch-bryu.mp4` | свой ролик владельца | «батч брю»; 8,0 с, 19,43 МБ |
| `/media/app/v10/batch-bryu-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/espresso-tonik.mp4` | свой ролик владельца | «эспрессо-тоник»; 8,0 с, 15,33 МБ |
| `/media/app/v10/espresso-tonik-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/flat-uayt.mp4` | свой ролик владельца | «флэт уайт»; 8,0 с, 11,29 МБ |
| `/media/app/v10/flat-uayt-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/frappuchino.mp4` | свой ролик владельца | «фраппучино»; 8,0 с, 13,13 МБ |
| `/media/app/v10/frappuchino-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ginger-tonik.mp4` | свой ролик владельца | «ginger тоник»; 8,0 с, 16,81 МБ |
| `/media/app/v10/ginger-tonik-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/hodzicha-vanil-kardamon.mp4` | свой ролик владельца | «ходзича ваниль кардамон» — новый напиток, замедленный вариант (принят владельцем), перекодирован из готового ролика с зерном CRF 21 без фильтров (21,56 → 13,10 МБ); в iiko ещё нет, название временное — сверить с iiko; 14,9 с, 13,10 МБ |
| `/media/app/v10/hodzicha-vanil-kardamon-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/ice-cream-cola.mp4` | свой ролик владельца | «ice cream cola»; 8,0 с, 14,45 МБ |
| `/media/app/v10/ice-cream-cola-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/kapuchino.mp4` | свой ролик владельца | «капучино» (мастер «рука ставит чашку, держа за блюдце») (30.11); 8,0 с, 13,03 МБ |
| `/media/app/v10/kapuchino-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/kiwi-tonik.mp4` | свой ролик владельца | «киви тоник»; 8,0 с, 12,65 МБ |
| `/media/app/v10/kiwi-tonik-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/kold-bryu.mp4` | свой ролик владельца | «колд-брю»; 8,0 с, 16,09 МБ |
| `/media/app/v10/kold-bryu-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/latte-pechenye.mp4` | свой ролик владельца | «латте печенье»; 8,0 с, 12,81 МБ |
| `/media/app/v10/latte-pechenye-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/marshmallow-flame.mp4` | свой ролик владельца | «marshmallow flame» — новый напиток (какао с обожжённым маршмеллоу); в iiko ещё нет, название временное — сверить с iiko; 10,0 с, 15,46 МБ |
| `/media/app/v10/marshmallow-flame-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/matcha-latte-400.mp4` | свой ролик владельца | «матча латте»; 8,0 с, 12,53 МБ |
| `/media/app/v10/matcha-latte-400-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/matcha-plombir.mp4` | свой ролик владельца | «матча пломбир»; 8,0 с, 11,82 МБ |
| `/media/app/v10/matcha-plombir-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/matcha-smores.mp4` | свой ролик владельца | «matcha s'mores» — новый напиток (какао + матча, маршмеллоу); в iiko ещё нет, название временное — сверить с iiko; 10,0 с, 16,18 МБ |
| `/media/app/v10/matcha-smores-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/mokkachino.mp4` | свой ролик владельца | «моккачино»; 8,0 с, 12,39 МБ |
| `/media/app/v10/mokkachino-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/purover-v60.mp4` | свой ролик владельца | «пуровер v60»; 8,0 с, 18,56 МБ |
| `/media/app/v10/purover-v60-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/raf-klassicheskii.mp4` | свой ролик владельца | «раф классический»; 8,0 с, 12,74 МБ |
| `/media/app/v10/raf-klassicheskii-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/raf-medovyi.mp4` | свой ролик владельца | «раф медовый»; 8,0 с, 13,26 МБ |
| `/media/app/v10/raf-medovyi-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |
| `/media/app/v10/raf-solenaya-karamel.mp4` | свой ролик владельца | «раф солёная карамель»; 5,2 с, 15,05 МБ |
| `/media/app/v10/raf-solenaya-karamel-poster.jpg` | свой ролик владельца | обложка 1440×2560 (последний кадр мастера 2K, без зерна) |

### v11 — `/media/app/v11/` (07.12.2026)

Задача `ai-pometka-0712` (kofe-app), решение владельца 07.12: все фото и ролики меню сейчас сделаны ИИ; закон РК «Об
искусственном интеллекте», ст. 21 — у такого содержимого машиночитаемая и видимая пометка, закон о рекламе — не вводить
в заблуждение. В `v11/` — **33 ролика и 33 обложки, на которые ссылался список** (из `v5/` и `v10/`), с меткой XMP
`Iptc4xmpExt:DigitalSourceType` = `http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia` (словарь IPTC
Digital Source Type). Метку ставит `tools/xmp_ai.py` (только stdlib; exiftool на машине нет) **без перекодирования**: JPEG —
сегмент APP1 XMP сразу после SOI, пиксели те же; MP4 — блок `uuid` XMP (BE7ACFCB-97A9-42E8-9C71-999491E3AFAC) в конце
файла, байты исходника целиком в начале, `moov` до `mdat` (+faststart) и дорожки те же (ffprobe совпадает). Новая папка —
по правилу «не перезаписывать под тем же именем» (кэш Cloudflare и телефонов). 66 файлов, 379 019 560 байт; пределы — как у v10.
Список `menu-media.json` переведён на `v11/`, у каждой из 33 записей `"ai": true` — по нему сервер kofe-app отдаёт
`media_ai`, приложение ставит пометку «AI». Придут свои фото — у их записей `ai` снимают, код не трогают. Метку в файле
проверка: `python3 -I tools/xmp_ai.py --check <файл>`; после выкладки — то же на скачанной с сайта обложке: Cloudflare
Polish может срезать XMP у jpg (решение владельца — отключить Polish для `/media/app/*`). v1–v10 не трогали.
Охраняет `tests/test_app_media.py`: `test_v11_present_marked_ai`, `test_xmp_tool`, `test_ai_flag_matches_files`.

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v11/amerikano-poster.jpg` | свой ролик владельца, создано ИИ | обложка «американо»; копия `v10/amerikano-poster.jpg` + XMP; 54 КБ |
| `/media/app/v11/amerikano.mp4` | свой ролик владельца, создано ИИ | ролик «американо»; копия `v5/amerikano.mp4` + XMP; 1,38 МБ |
| `/media/app/v11/ays-amerikano-poster.jpg` | свой ролик владельца, создано ИИ | обложка «айс американо»; копия `v10/ays-amerikano-poster.jpg` + XMP; 401 КБ |
| `/media/app/v11/ays-amerikano.mp4` | свой ролик владельца, создано ИИ | ролик «айс американо»; копия `v10/ays-amerikano.mp4` + XMP; 16,40 МБ |
| `/media/app/v11/ays-kapuchino-v2-poster.jpg` | свой ролик владельца, создано ИИ | обложка «айс капучино»; копия `v10/ays-kapuchino-v2-poster.jpg` + XMP; 169 КБ |
| `/media/app/v11/ays-kapuchino-v2.mp4` | свой ролик владельца, создано ИИ | ролик «айс капучино»; копия `v10/ays-kapuchino-v2.mp4` + XMP; 12,85 МБ |
| `/media/app/v11/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` | свой ролик владельца, создано ИИ | обложка «айс клубничный капучино»; копия `v10/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg` + XMP; 157 КБ |
| `/media/app/v11/ays-klubnichnyi-kapuchino-v2-sifon.mp4` | свой ролик владельца, создано ИИ | ролик «айс клубничный капучино»; копия `v10/ays-klubnichnyi-kapuchino-v2-sifon.mp4` + XMP; 12,18 МБ |
| `/media/app/v11/ays-latte-poster.jpg` | свой ролик владельца, создано ИИ | обложка «айс латте»; копия `v10/ays-latte-poster.jpg` + XMP; 161 КБ |
| `/media/app/v11/ays-latte.mp4` | свой ролик владельца, создано ИИ | ролик «айс латте»; копия `v10/ays-latte.mp4` + XMP; 12,46 МБ |
| `/media/app/v11/ays-matcha-malina-tonik-poster.jpg` | свой ролик владельца, создано ИИ | обложка «айс матча малина тоник»; копия `v10/ays-matcha-malina-tonik-poster.jpg` + XMP; 218 КБ |
| `/media/app/v11/ays-matcha-malina-tonik.mp4` | свой ролик владельца, создано ИИ | ролик «айс матча малина тоник»; копия `v10/ays-matcha-malina-tonik.mp4` + XMP; 13,35 МБ |
| `/media/app/v11/bambl-kofe-poster.jpg` | свой ролик владельца, создано ИИ | обложка «бамбл кофе»; копия `v10/bambl-kofe-poster.jpg` + XMP; 189 КБ |
| `/media/app/v11/bambl-kofe.mp4` | свой ролик владельца, создано ИИ | ролик «бамбл кофе»; копия `v10/bambl-kofe.mp4` + XMP; 11,83 МБ |
| `/media/app/v11/batch-bryu-poster.jpg` | свой ролик владельца, создано ИИ | обложка «батч брю»; копия `v10/batch-bryu-poster.jpg` + XMP; 482 КБ |
| `/media/app/v11/batch-bryu.mp4` | свой ролик владельца, создано ИИ | ролик «батч брю»; копия `v10/batch-bryu.mp4` + XMP; 19,43 МБ |
| `/media/app/v11/doppio-poster.jpg` | свой ролик владельца, создано ИИ | обложка «эспрессо двойной»; копия `v5/doppio-poster.jpg` + XMP; 54 КБ |
| `/media/app/v11/doppio.mp4` | свой ролик владельца, создано ИИ | ролик «эспрессо двойной»; копия `v5/doppio.mp4` + XMP; 692 КБ |
| `/media/app/v11/espresso-poster.jpg` | свой ролик владельца, создано ИИ | обложка «эспрессо»; копия `v5/espresso-poster.jpg` + XMP; 55 КБ |
| `/media/app/v11/espresso-tonik-poster.jpg` | свой ролик владельца, создано ИИ | обложка «эспрессо-тоник»; копия `v10/espresso-tonik-poster.jpg` + XMP; 281 КБ |
| `/media/app/v11/espresso-tonik.mp4` | свой ролик владельца, создано ИИ | ролик «эспрессо-тоник»; копия `v10/espresso-tonik.mp4` + XMP; 15,33 МБ |
| `/media/app/v11/espresso.mp4` | свой ролик владельца, создано ИИ | ролик «эспрессо»; копия `v5/espresso.mp4` + XMP; 868 КБ |
| `/media/app/v11/flat-uayt-poster.jpg` | свой ролик владельца, создано ИИ | обложка «флэт уайт»; копия `v10/flat-uayt-poster.jpg` + XMP; 192 КБ |
| `/media/app/v11/flat-uayt.mp4` | свой ролик владельца, создано ИИ | ролик «флэт уайт»; копия `v10/flat-uayt.mp4` + XMP; 11,29 МБ |
| `/media/app/v11/frappuchino-poster.jpg` | свой ролик владельца, создано ИИ | обложка «фраппучино»; копия `v10/frappuchino-poster.jpg` + XMP; 195 КБ |
| `/media/app/v11/frappuchino.mp4` | свой ролик владельца, создано ИИ | ролик «фраппучино»; копия `v10/frappuchino.mp4` + XMP; 13,13 МБ |
| `/media/app/v11/ginger-tonik-poster.jpg` | свой ролик владельца, создано ИИ | обложка «ginger тоник»; копия `v10/ginger-tonik-poster.jpg` + XMP; 291 КБ |
| `/media/app/v11/ginger-tonik.mp4` | свой ролик владельца, создано ИИ | ролик «ginger тоник»; копия `v10/ginger-tonik.mp4` + XMP; 16,81 МБ |
| `/media/app/v11/hodzicha-vanil-kardamon-poster.jpg` | свой ролик владельца, создано ИИ | обложка «ходзича ваниль кардамон»; копия `v10/hodzicha-vanil-kardamon-poster.jpg` + XMP; 199 КБ |
| `/media/app/v11/hodzicha-vanil-kardamon.mp4` | свой ролик владельца, создано ИИ | ролик «ходзича ваниль кардамон»; копия `v10/hodzicha-vanil-kardamon.mp4` + XMP; 13,11 МБ |
| `/media/app/v11/ice-cream-cola-poster.jpg` | свой ролик владельца, создано ИИ | обложка «ice cream cola»; копия `v10/ice-cream-cola-poster.jpg` + XMP; 257 КБ |
| `/media/app/v11/ice-cream-cola.mp4` | свой ролик владельца, создано ИИ | ролик «ice cream cola»; копия `v10/ice-cream-cola.mp4` + XMP; 14,45 МБ |
| `/media/app/v11/kapuchino-poster.jpg` | свой ролик владельца, создано ИИ | обложка «капучино»; копия `v10/kapuchino-poster.jpg` + XMP; 241 КБ |
| `/media/app/v11/kapuchino.mp4` | свой ролик владельца, создано ИИ | ролик «капучино»; копия `v10/kapuchino.mp4` + XMP; 13,03 МБ |
| `/media/app/v11/kiwi-tonik-poster.jpg` | свой ролик владельца, создано ИИ | обложка «киви тоник»; копия `v10/kiwi-tonik-poster.jpg` + XMP; 229 КБ |
| `/media/app/v11/kiwi-tonik.mp4` | свой ролик владельца, создано ИИ | ролик «киви тоник»; копия `v10/kiwi-tonik.mp4` + XMP; 12,65 МБ |
| `/media/app/v11/kofeinyi-glintvein-poster.jpg` | свой ролик владельца, создано ИИ | обложка «кофейный глинтвейн»; копия `v5/kofeinyi-glintvein-poster.jpg` + XMP; 121 КБ |
| `/media/app/v11/kofeinyi-glintvein.mp4` | свой ролик владельца, создано ИИ | ролик «кофейный глинтвейн»; копия `v5/kofeinyi-glintvein.mp4` + XMP; 1,02 МБ |
| `/media/app/v11/kold-bryu-poster.jpg` | свой ролик владельца, создано ИИ | обложка «колд-брю»; копия `v10/kold-bryu-poster.jpg` + XMP; 203 КБ |
| `/media/app/v11/kold-bryu.mp4` | свой ролик владельца, создано ИИ | ролик «колд-брю»; копия `v10/kold-bryu.mp4` + XMP; 16,09 МБ |
| `/media/app/v11/latte-pechenye-poster.jpg` | свой ролик владельца, создано ИИ | обложка «латте печенье»; копия `v10/latte-pechenye-poster.jpg` + XMP; 196 КБ |
| `/media/app/v11/latte-pechenye.mp4` | свой ролик владельца, создано ИИ | ролик «латте печенье»; копия `v10/latte-pechenye.mp4` + XMP; 12,81 МБ |
| `/media/app/v11/latte-steklo-poster.jpg` | свой ролик владельца, создано ИИ | обложка «латте»; копия `v5/latte-steklo-poster.jpg` + XMP; 59 КБ |
| `/media/app/v11/latte-steklo.mp4` | свой ролик владельца, создано ИИ | ролик «латте»; копия `v5/latte-steklo.mp4` + XMP; 888 КБ |
| `/media/app/v11/marshmallow-flame-poster.jpg` | свой ролик владельца, создано ИИ | обложка «marshmallow flame»; копия `v10/marshmallow-flame-poster.jpg` + XMP; 199 КБ |
| `/media/app/v11/marshmallow-flame.mp4` | свой ролик владельца, создано ИИ | ролик «marshmallow flame»; копия `v10/marshmallow-flame.mp4` + XMP; 15,47 МБ |
| `/media/app/v11/matcha-latte-400-poster.jpg` | свой ролик владельца, создано ИИ | обложка «матча латте»; копия `v10/matcha-latte-400-poster.jpg` + XMP; 210 КБ |
| `/media/app/v11/matcha-latte-400.mp4` | свой ролик владельца, создано ИИ | ролик «матча латте»; копия `v10/matcha-latte-400.mp4` + XMP; 12,53 МБ |
| `/media/app/v11/matcha-plombir-poster.jpg` | свой ролик владельца, создано ИИ | обложка «матча пломбир»; копия `v10/matcha-plombir-poster.jpg` + XMP; 157 КБ |
| `/media/app/v11/matcha-plombir.mp4` | свой ролик владельца, создано ИИ | ролик «матча пломбир»; копия `v10/matcha-plombir.mp4` + XMP; 11,82 МБ |
| `/media/app/v11/matcha-smores-poster.jpg` | свой ролик владельца, создано ИИ | обложка «matcha s'mores»; копия `v10/matcha-smores-poster.jpg` + XMP; 182 КБ |
| `/media/app/v11/matcha-smores.mp4` | свой ролик владельца, создано ИИ | ролик «matcha s'mores»; копия `v10/matcha-smores.mp4` + XMP; 16,18 МБ |
| `/media/app/v11/mokkachino-poster.jpg` | свой ролик владельца, создано ИИ | обложка «моккачино»; копия `v10/mokkachino-poster.jpg` + XMP; 188 КБ |
| `/media/app/v11/mokkachino.mp4` | свой ролик владельца, создано ИИ | ролик «моккачино»; копия `v10/mokkachino.mp4` + XMP; 12,39 МБ |
| `/media/app/v11/neizvestnyi-poster.jpg` | свой ролик владельца, создано ИИ | обложка «ходзича банан»; копия `v5/neizvestnyi-poster.jpg` + XMP; 93 КБ |
| `/media/app/v11/neizvestnyi.mp4` | свой ролик владельца, создано ИИ | ролик «ходзича банан»; копия `v5/neizvestnyi.mp4` + XMP; 1,33 МБ |
| `/media/app/v11/purover-v60-poster.jpg` | свой ролик владельца, создано ИИ | обложка «пуровер v60»; копия `v10/purover-v60-poster.jpg` + XMP; 365 КБ |
| `/media/app/v11/purover-v60.mp4` | свой ролик владельца, создано ИИ | ролик «пуровер v60»; копия `v10/purover-v60.mp4` + XMP; 18,56 МБ |
| `/media/app/v11/raf-klassicheskii-poster.jpg` | свой ролик владельца, создано ИИ | обложка «раф классический»; копия `v10/raf-klassicheskii-poster.jpg` + XMP; 181 КБ |
| `/media/app/v11/raf-klassicheskii.mp4` | свой ролик владельца, создано ИИ | ролик «раф классический»; копия `v10/raf-klassicheskii.mp4` + XMP; 12,74 МБ |
| `/media/app/v11/raf-medovyi-poster.jpg` | свой ролик владельца, создано ИИ | обложка «раф медовый»; копия `v10/raf-medovyi-poster.jpg` + XMP; 195 КБ |
| `/media/app/v11/raf-medovyi.mp4` | свой ролик владельца, создано ИИ | ролик «раф медовый»; копия `v10/raf-medovyi.mp4` + XMP; 13,26 МБ |
| `/media/app/v11/raf-solenaya-karamel-poster.jpg` | свой ролик владельца, создано ИИ | обложка «раф солёная карамель»; копия `v10/raf-solenaya-karamel-poster.jpg` + XMP; 313 КБ |
| `/media/app/v11/raf-solenaya-karamel.mp4` | свой ролик владельца, создано ИИ | ролик «раф солёная карамель»; копия `v10/raf-solenaya-karamel.mp4` + XMP; 15,05 МБ |
| `/media/app/v11/speshl-poster.jpg` | свой ролик владельца, создано ИИ | обложка «тыквенная матча»; копия `v5/speshl-poster.jpg` + XMP; 98 КБ |
| `/media/app/v11/speshl.mp4` | свой ролик владельца, создано ИИ | ролик «тыквенная матча»; копия `v5/speshl.mp4` + XMP; 825 КБ |

### v12 — `/media/app/v12/` (07.12.2026)

Задача `kadry-0712` (kofe-app), решение владельца 07.12 («фото окей», «пр делай»): горячие чаи, сезонные напитки и
десерты с витрины получают свои фото раньше роликов. В `v12/` — **27 фото** (26 от 07.12 + капучино 14.12) `*-poster.jpg` 1440×2560 (как v10/v11),
JPEG q90 4:2:0, 222–390 КБ: ★-кадры задачи `kadry-0712` (Gemini, 1536×2752 → ширина 1440, обрезка по 10 px сверху и снизу),
с той же меткой XMP `trainedAlgorithmicMedia` (`tools/xmp_ai.py`). Источник — `~/kofe-design-export/media/kadry-0712/v12-foto/`,
байт в байт. Роликов пока нет: придут — лягут сюда же как `<имя>.mp4`; другая обложка — только под новым именем.
В `menu-media.json` — 26 записей «только фото» с `"ai": true`; ключи — имена позиций живого меню (сверено 07.12 с
`api.delcappuccino.kz/api/v1/points/p1…p5/menu`: все 26 есть во всех пяти точках). `dark` false у всех (яркость верхних
25 % кадра 0,84–0,89). v1–v11 не трогали. Охраняет `tests/test_app_media.py`: `test_v12_present_marked_ai`,
`test_documented_v12`, `test_ai_flag_matches_files`.

| Адрес | Лицензия | Заметка |
|---|---|---|
| `/media/app/v12/chai-ananas-marakuiya-apelsin-poster.jpg` | своё фото владельца, создано ИИ | фото «чай ананас-маракуйя-апельсин»; ★-кадр `kadry-0712/ananas-marakuiya-apelsin-a.jpg` (Gemini) → 1440×2560 + XMP; 270 КБ |
| `/media/app/v12/chai-assam-poster.jpg` | своё фото владельца, создано ИИ | фото «чай ассам»; ★-кадр `kadry-0712/assam-c.jpg` (Gemini) → 1440×2560 + XMP; 379 КБ |
| `/media/app/v12/chai-grusha-myata-poster.jpg` | своё фото владельца, создано ИИ | фото «чай груша-мята»; ★-кадр `kadry-0712/grusha-myata-a.jpg` (Gemini) → 1440×2560 + XMP; 297 КБ |
| `/media/app/v12/chai-imbir-citrus-med-poster.jpg` | своё фото владельца, создано ИИ | фото «чай имбирь-цитрус-мёд»; ★-кадр `kadry-0712/imbir-citrus-med-a.jpg` (Gemini) → 1440×2560 + XMP; 285 КБ |
| `/media/app/v12/chai-malina-rozmarin-limon-poster.jpg` | своё фото владельца, создано ИИ | фото «чай малина-розмарин-лимон»; ★-кадр `kadry-0712/malina-rozmarin-limon-a.jpg` (Gemini) → 1440×2560 + XMP; 294 КБ |
| `/media/app/v12/chai-marokkanskii-poster.jpg` | своё фото владельца, создано ИИ | фото «чай марокканский»; ★-кадр `kadry-0712/marokkanskii-a.jpg` (Gemini) → 1440×2560 + XMP; 301 КБ |
| `/media/app/v12/chai-molochnyi-ulun-poster.jpg` | своё фото владельца, создано ИИ | фото «чай молочный улун»; ★-кадр `kadry-0712/molochnyi-ulun-b.jpg` (Gemini) → 1440×2560 + XMP; 351 КБ |
| `/media/app/v12/chai-oblepikha-med-apelsin-poster.jpg` | своё фото владельца, создано ИИ | фото «чай облепиха-мёд-апельсин»; ★-кадр `kadry-0712/oblepikha-med-apelsin-b-steklo.jpg` (Gemini) → 1440×2560 + XMP; 222 КБ |
| `/media/app/v12/chai-po-kazakhski-poster.jpg` | своё фото владельца, создано ИИ | фото «чай по-казахски»; ★-кадр `kadry-0712/chai-po-kazakhski-a.jpg` (Gemini) → 1440×2560 + XMP; 279 КБ |
| `/media/app/v12/chai-tashkentskii-poster.jpg` | своё фото владельца, создано ИИ | фото «чай ташкентский»; ★-кадр `kadry-0712/tashkentskii-a.jpg` (Gemini) → 1440×2560 + XMP; 261 КБ |
| `/media/app/v12/chai-zhasmin-poster.jpg` | своё фото владельца, создано ИИ | фото «чай жасмин»; ★-кадр `kadry-0712/zhasmin-b.jpg` (Gemini) → 1440×2560 + XMP; 257 КБ |
| `/media/app/v12/chizkeik-po-kazakhski-poster.jpg` | своё фото владельца, создано ИИ | фото «чизкейк по-казахски»; ★-кадр `kadry-0712/chizkeik-po-kazakhski-a.jpg` (Gemini) → 1440×2560 + XMP; 273 КБ |
| `/media/app/v12/fistashka-malina-poster.jpg` | своё фото владельца, создано ИИ | фото «фисташка-малина»; ★-кадр `kadry-0712/fistashka-malina-b.jpg` (Gemini) → 1440×2560 + XMP; 307 КБ |
| `/media/app/v12/glintvein-apelsin-oblepikha-poster.jpg` | своё фото владельца, создано ИИ | фото «глинтвейн апельсин-облепиха»; ★-кадр `kadry-0712/glintvein-apelsin-oblepikha-b.jpg` (Gemini) → 1440×2560 + XMP; 337 КБ |
| `/media/app/v12/glintvein-vishnevyi-poster.jpg` | своё фото владельца, создано ИИ | фото «глинтвейн вишнёвый»; ★-кадр `kadry-0712/glintvein-vishnevyi-b.jpg` (Gemini) → 1440×2560 + XMP; 364 КБ |
| `/media/app/v12/glintvein-yablochnyi-poster.jpg` | своё фото владельца, создано ИИ | фото «глинтвейн яблочный»; ★-кадр `kadry-0712/glintvein-yablochnyi-b.jpg` (Gemini) → 1440×2560 + XMP; 390 КБ |
| `/media/app/v12/goryachii-shokolad-poster.jpg` | своё фото владельца, создано ИИ | фото «горячий шоколад»; ★-кадр `kadry-0712/goryachii-shokolad-a.jpg` (Gemini) → 1440×2560 + XMP; 254 КБ |
| `/media/app/v12/ispanskii-chizkeik-poster.jpg` | своё фото владельца, создано ИИ | фото «испанский чизкейк»; ★-кадр `kadry-0712/ispanskii-chizkeik-a.jpg` (Gemini) → 1440×2560 + XMP; 300 КБ |
| `/media/app/v12/kapuchino-c-poster.jpg` | фото, создано ИИ (14.12) | фото «капучино» вместо `v11/kapuchino-poster.jpg` и без ролика (владелец 14.12 выбрал вариант C: прежнее «слишком ИИшное»); Gemini → 1440×2560 + XMP; 376 КБ |
| `/media/app/v12/kartoshka-poster.jpg` | своё фото владельца, создано ИИ | фото «картошка»; ★-кадр `kadry-0712/kartoshka-b.jpg` (Gemini) → 1440×2560 + XMP; 324 КБ |
| `/media/app/v12/maffin-poster.jpg` | своё фото владельца, создано ИИ | фото «маффин»; ★-кадр `kadry-0712/maffin-a.jpg` (Gemini) → 1440×2560 + XMP; 318 КБ |
| `/media/app/v12/medovik-poster.jpg` | своё фото владельца, создано ИИ | фото «медовик»; ★-кадр `kadry-0712/medovik-a-tarelka.jpg` (Gemini) → 1440×2560 + XMP; 323 КБ |
| `/media/app/v12/merengovyi-rulet-poster.jpg` | своё фото владельца, создано ИИ | фото «меренговый рулет»; ★-кадр `kadry-0712/merengovyi-rulet-a.jpg` (Gemini) → 1440×2560 + XMP; 314 КБ |
| `/media/app/v12/molochnaya-devochka-poster.jpg` | своё фото владельца, создано ИИ | фото «молочная девочка»; ★-кадр `kadry-0712/molochnaya-devochka-b.jpg` (Gemini) → 1440×2560 + XMP; 296 КБ |
| `/media/app/v12/napoleon-poster.jpg` | своё фото владельца, создано ИИ | фото «наполеон»; ★-кадр `kadry-0712/napoleon-a.jpg` (Gemini) → 1440×2560 + XMP; 353 КБ |
| `/media/app/v12/sinnabon-klassicheskii-poster.jpg` | своё фото владельца, создано ИИ | фото «синнабон классический»; ★-кадр `kadry-0712/sinnabon-klassicheskii-a.jpg` (Gemini) → 1440×2560 + XMP; 318 КБ |
| `/media/app/v12/snikers-poster.jpg` | своё фото владельца, создано ИИ | фото «сникерс»; ★-кадр `kadry-0712/snikers-d.jpg` (Gemini) → 1440×2560 + XMP; 328 КБ |

### v13 — `/media/app/v13/` (15.12.2026)

Фото блюд кухни (задача kuhnya-foto-1512 kofe-app). 92 файла `<слаг блюда>.jpg` (91 от 15.12 + `ribaj-na-kosti` позже в тот же день, владелец одобрил), JPEG 1440×2560, прогрессивный, до ~475 КБ,
с XMP `trainedAlgorithmicMedia` (`tools/xmp_ai.py`); источник — ИИ-фото `~/Загрузки/kuhnya-foto-1412/v2/` (PNG 1530×2720, 9:16),
без `mini-samsa-iz-pelmenej` (фото нет). В `menu-media.json` — 92 записи «только фото»
(`photo`, `dark`: false, `ai`: true); ключ записи — гостевое имя блюда из `backend/app/menu_info.json` (его сервер сравнивает с
записью после `menu_info.mix`), не имя из iiko. Блок `default` в списке пуст, поэтому блюдо без ролика не получает чужой ролик.
v1–v12 не трогали. Охраняет `tests/test_app_media.py`: `test_v13_present_marked_ai`, `PINNED`, `ROOT_LIST`.

Owner 16.12.2026 (`fixes-1612`): the two porridge photos were swapped. New byte copies under the right names:
`v13/kasha-ovsyanaya-s-granoloj-i-persikom-2.jpg` (banana slices; same bytes as `kasha-risovaya-s-granoloj-i-bananom.jpg`) and
`v13/kasha-risovaya-s-granoloj-i-bananom-2.jpg` (orange slices; same bytes as `kasha-ovsyanaya-s-granoloj-i-persikom.jpg`).
The list points to the `-2` files. The two old files stay on the site unused (`V13_RETIRED`; removal only with the owner's yes).
The AI sources in `~/Загрузки/kuhnya-foto-1412/v2/` carry the same swap. Guard: `test_v13_porridge_swap`.

### Список медиа меню — `/media/app/menu-media.json` (06.11.2026)

Задача M3 kofe-app («медиа приложения без iiko», «да» владельца 06.11: «пусть на сайте лежит»). Один файл-список:
какое фото и какой ролик у какой позиции меню, плюс ролик главной (`home`) и ролик по умолчанию (`default`). Сервер
kofe-app (№M1) будет перечитывать его раз в 5 мин и подставлять в меню; фото из iiko не показывать никогда (решение
владельца 06.11).

- **Адрес постоянный:** `https://tap.delcappuccino.kz/media/app/menu-media.json`. Имя и место не меняются никогда,
  **содержимое меняется** — в этом смысл списка. Новая версия списка ложится поверх старой на том же адресе.
- **Откуда:** `~/kofe-design-export/media/menu-media/menu-media.json` — список ведёт терминал design (№M4), на сайт
  выкладывает tap-site, байт в байт (sha256 источника и копии сверяем). `check.py` и `README.md` оттуда в репозиторий не кладём.
- **Перед выкладкой:** `python3 -I ~/kofe-design-export/media/menu-media/check.py media/app/menu-media.json --online` —
  формат, повторы названий и HEAD каждого упомянутого файла на живом сайте (200, тип, размер); нужен выход 0, «можно
  выкладывать». Ошибки — не правим JSON сами, возвращаем design. `--online` смотрит живой сайт: файлы, на которые
  ссылается список, должны быть выложены раньше него.
- **Формат 1:** `format`, `updated` (ГГГГ-ММ-ДД), `base` = `https://tap.delcappuccino.kz/media/app/`, `home` {`video`,
  `poster`, `dark`, `drink`}, `default` {`video`, `dark`} или `null`, `items` «название позиции → {`photo`, `video`, `dark`}»;
  у записи и `home` — необязательное `"ai": true` (фото и ролик созданы ИИ, 07.12; у `default` формат его допускает, сервер не читает).
  Пути — относительно `base`, латиницей, без `..`, только `.mp4` / `.jpg`. Описание полей — README design.
- **Тесты:** `tests/test_app_media.py`, `TestMenuMedia` — формат 1 своим кодом (те же правила, что check.py; сам
  check.py из тестов не вызывается — он вне репозитория) и офлайн-аналог `--online`: каждый упомянутый файл лежит в
  `media/app/`, это JPEG/MP4 в пределах размера и он закреплён хэшем. Service worker пропускает (`test_perf`, `app_menu_media`).
- **Ссылок со страниц нет** (та же проверка `REF`, что для роликов); сам список лежит в `media/`, страницей не считается.
- Первый список (06.11): 8 позиций, 16 файлов — всё из `v3/` (эспрессо двойной — файлы эспрессо).
- С 09.11 (#65) — те же 8 позиций, все пути на `v4/` (ролики 1080×1920); прежний список на `v3/` лежит у дизайна как `menu-media.v3.json` — для отката.
- С 25.11 — список на `v5/` (свои ролики владельца, «да» владельца 25.11): 6 позиций, 12 файлов — эспрессо, эспрессо двойной
  (`doppio`), американо, латте, ходзича банан (`neizvestnyi`), тыквенная матча (`speshl`); ролики v4 больше не используются
  (файлы на сайте остаются); `default` — `null`; `home.video` — `null`, на главной напиток `home.drink` «латте». Формат
  тот же: check.py «дизайна» с 25.11 разрешает `home.video: null` при заданном `home.drink`, `TestMenuMedia` повторяет это правило.
- С 28.11 (#81, `menu-media-v6`) — 7 позиций, 14 файлов, всё ещё из `v5/`: латте → `v5/latte-steklo` (`dark` true — на главной
  статус-бар станет светлым), + кофейный глинтвейн (`v5/kofeinyi-glintvein`); прежний список лежит у дизайна как `menu-media.v5-draft.json` — для отката.
- С 30.11 (`menu-media-v7`) — 30 позиций, 60 файлов: прежние 7 без изменений (`v5/`), + 23 напитка из `v7/` (капучино,
  флэт уайт, рафы, айс-напитки, тоники, матча и др.); `dark` новых — по правилу README design (яркость верхних 25 % кадра < 0,45);
  ключи — названия позиций iiko в нижнем регистре; прежний список лежит у дизайна как `menu-media.v6-draft.json` — для отката.
- С 30.11 (`menu-media-v8`) — те же 30 позиций и 60 файлов, 23 напитка переведены с `v7/` на `v8/` (ролики CRF 20,
  обложки — копии v7, капучино — новый мастер), `dark` не менялись; `updated` 2026-11-30. Источник — `menu-media.v8-draft.json`
  дизайна; прежний список — `menu-media.v7-draft.json` — для отката.
- С 30.11 (`menu-media-v9`) — те же 30 позиций и 60 файлов, 23 напитка переведены с `v8/` на `v9/` (ролики с плёночным
  зерном, обложки без зерна, капучино — новый мастер «за блюдце»), `dark` не менялись. Источник — `menu-media.v9-draft.json`
  дизайна; прежний список — `menu-media.v8-draft.json` — для отката (с PR #85 не годится: `v7/` и `v8/` удалены).
- С 01.12 (`menu-media-v10`) — 33 позиции, 66 файлов: 23 напитка переведены с `v9/` на `v10/` (те же ролики в 2K,
  1440×2560; обложки 2K), `dark` не менялись; + 3 новых напитка из `v10/` — «marshmallow flame», «matcha s'mores»,
  «ходзича ваниль кардамон» (`dark` false по правилу README design). Этих трёх в iiko ещё нет, ключи временные —
  **сверить с iiko после заведения**; пока названия не совпадут, записи просто не используются. `updated` 2026-12-01.
  Источник — `menu-media.v10-draft.json` дизайна; прежний список — `menu-media.v9-draft.json` — для отката.
- С 01.12 (`amerikano-poster`) — у «американо» `photo` переведён с `v5/amerikano-poster.jpg` на `v10/amerikano-poster.jpg`
  (последний кадр `v5/amerikano.mp4`, 1080×1920, 54 КБ; чашка видна целиком); `video` остаётся `v5/amerikano.mp4`,
  `dark` false (средняя яркость верхних 25 % кадра 0,73), `updated` 2026-12-01.
- С 07.12 (`ai-pometka-0712`) — те же 33 позиции, 66 файлов переведены с `v5/` и `v10/` на `v11/` (те же файлы + XMP-метка
  «создано ИИ»), у каждой записи `"ai": true` (признак «сделано ИИ»: `true` или поля нет; так же у `home`, у `default` сервер его не читает),
  `dark` не менялись, `updated` 2026-12-07. Прежний список — `menu-media.json` до PR (пути `v5/`, `v10/`) — для отката.
- С 07.12 (`media-v12-foto-0712`) — +26 позиций «только фото» из `v12/` (чаи, сезонное, десерты; ключи сверены с живым
  меню p1–p5), у каждой `"ai": true`, `dark` false; прежние 33 записи не менялись, `updated` 2026-12-07. Всего 59 позиций.
  Прежний список — `menu-media.json` до PR — для отката.
- Since 16.12 (`fixes-1612`, owner: porridge photos swapped) — «каша овсяная с гранолой и персиком» and «каша рисовая с
  гранолой и бананом» point to the new `v13/…-2.jpg` files (see v13 above); nothing else changed, `updated` 2026-12-16.

### Правило: медиа не перезаписывать (06.11.2026)

Правило kofe-app: **медиафайл (`*.mp4`, `*.jpg`) в `/media/app/` под тем же именем никогда не перезаписывается.**
Новая версия — новое имя (`latte-2.mp4`) или новая папка (`v4/latte.mp4`); иначе телефоны и Cloudflare продолжают
показывать старое. Старые файлы не удаляем: на них ссылаются установленные сборки и кэш — удаление только с «да» владельца.
Неизменяемы только jpg и mp4; JSON-списки (`menu-media.json`, `v3/manifest.json`, `v4/manifest.json`) меняются на своём
постоянном адресе.

Сторож — `tests/test_app_media.py`, `TestAppMediaImmutable`: словарь `PINNED` (sha256, первые 16 hex) для каждого
mp4/jpg под `media/app/` (сейчас 271 файл: v1, v2, v3, v4, v5, v9, v10, v11, v12; v7 и v8 удалены 30.11, PR #85). Тест падает, если закреплённый файл изменился или пропал и если
в папке есть mp4/jpg без хэша — новый файл добавляем в `PINNED` в том же PR. Состав корня `media/app/` — `ROOT_LIST`
(`v4/` дописана 09.11, `v5/` — 25.11, `v9/` — 30.11, `v10/` — 01.12, `v11/` и `v12/` — 07.12; новая папка `v13/` — дописать туда).

**Cloudflare Polish для `/media/app/*` — решение владельца, не трогаем.** Сейчас Polish пережимает обложки на лету
(README design: `cf-polished: ok`, 90 335 → 62 980 байт), поэтому размер на сайте меньше, чем в репозитории, и кадр 0
может чуть отличаться от ролика; design просит отключить — это настройка Cloudflare владельца, не задача сайта.

### Site menu photos from the app — `img/app/` (17.12.2026)

Owner 17.12.2026: «мы с тобой всё меню отгенерили, так что наши новые изображения поставь». The site menu takes the dish
photos of the app list (`menu-media.json`, v11–v13, AI) first:
- `menu/match_app_photos.py` — card key → app item (exact name, small rules, `menu/app_photo_overrides.json` on top) →
  `menu/app_photo_map.json` + `menu/app_photo_report.md` (doubtful pairs, items without an app photo, unused app items).
  Whole cakes, frozen goods and raw meat get no app photo by the rules (the app shows a plated portion) — only by hand.
- `menu/build_cards.py` — a key in the map gets `img/app/<slug>.webp` 960×1200 and `-480.webp` 480×600: crop 4:5 at the
  full width around the dish (rows with edges), webp q85, XMP «made by AI» (`tools/xmp_ai.py --check` reads WebP too);
  manifest `img/app/sources.json` (`app:<photo>:<bytes>:a1+ap1 [960, 1200]`). Other keys keep `img/menu/` as before.
- `img/app/*` is never re-encoded under the same name: a changed app photo of a dish is a build error — new photos need a
  new folder (phones, the SW and Cloudflare keep images). Old `img/menu/*` files of these dishes stay, unused.
- After a menu or `menu-media.json` change: `python3 menu/match_app_photos.py`, `python3 menu/build_cards.py`, then
  `tools/seo_jsonld.py` and `tools/sw_version.py`. Guard: `tests/test_app_photos.py` (+ `test_photo_pins`, `test_menu_photos`).

## Журнал приёмки

| Дата | Задача | Ветка | PR | Итог |
|---|---|---|---|---|
| 2026-10-06 | заведён журнал координации | `worktree-coordination` | #1 | слит 06.10 (merge по поручению владельца) |
| 2026-10-06 | `to-go` — 5-я точка bakery to go (заявка 71742) | `worktree-to-go` | #2 | слит 06.10 главным (по поручению владельца) |
| 2026-10-06 | `menu-i18n` — меню ҚАЗ/ENG (заявка 71909) | `worktree-menu-i18n` | #3 | слит 06.10 главным; доводка переводов — отдельной заявкой |
| 2026-10-06 | `to-go` — 5-я точка в /ugolok (заявка 72256) | `worktree-to-go` | #4 | принято; + кнопка «Меню» у точки 05 (bebae10); слит 06.10 вместе с #5 |
| 2026-10-06 | `menu-i18n` — новое меню из Excel, режим Bakery to go, доводка переводов (заявка 74370) | `worktree-menu-i18n` | #5 | принято, слит 06.10 вместе с #4 |
| 2026-10-06 | `menu-i18n` — без зачёркнутых цен, «!» у батч брю, мобильная шапка, адреса у ME/NU (заявка 75222) | `worktree-menu-i18n` | #6 | принято, слит 06.10 |
| 2026-10-06 | `to-go` — мобильная версия главной (заявка 76374) | `worktree-to-go` | #7 | принято, слит 06.10 |
| 2026-10-07 | `menu-i18n` — всё меню одной лентой, полуфабрикаты отдельно (заявка 77488) | `worktree-menu-i18n` | #8 | принято, слит 07.10 |
| 2026-10-19 | `menu-i18n` — «Курица гриль» 6000 в «Блюда на гриле», только 04 Толе Би и 02 Серкебаева, переводы ҚАЗ/ENG (заявка 88929) | `worktree-menu-i18n` | #9 | принято, слит 19.10 главным (отмашка владельца «мерджи сам») |
| 2026-10-19 | `menu-i18n` — казахский от носителя: Датский и Деревенский завтраки, чебуреки (заявка 89256) | `worktree-menu-i18n` | #10 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — карточки блюд по тапу: фото, описание, состав, КБЖУ, данные в `menu/cards.json` (заявка 90016) | `worktree-menu-i18n` | #11 | принято, слит 19.10 с 4 заглушками по решению владельца; КБЖУ считать по составу, Капучино — заглушка |
| 2026-10-19 | `menu-i18n` — build_cards.py: сборка cards.json из выгрузок iiko и ТТК, расчёт КБЖУ по справочнику (заявка 91145) | `worktree-menu-i18n` | #12 | принято, слит 19.10; сайт не меняет, ждёт выгрузок |
| 2026-10-19 | `menu-i18n` — сопоставление названий с iiko, первая сборка: 58 карточек с фото и описанием (заявка 93094) | `worktree-menu-i18n` | #13 | принято, слит 19.10 |
| 2026-10-19 | `perf` — первый экран 1240 → 104 КБ: webp/srcset, self-host шрифты, gtag после load, sw.js (заявка 95840) | `worktree-perf` | #14 | принято, слит 19.10 |
| 2026-10-19 | `perf` — 404 и /ugolok: свои шрифты, webp, gtag после load, SW (заявка 96085) | `worktree-perf` | #15 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — фото с Google Диска для 167 позиций, iiko v2: 174 карточки (заявка 96292) | `worktree-menu-i18n` | #16 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — 26 ручных пар фото, overrides: 196 карточек (заявка 96558) | `worktree-menu-i18n` | #17 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — крестики по центру, подвал без оферты, дениши убраны, без двойного «Полуфабрикаты» (заявка 96741) | `worktree-menu-i18n` | #18 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — аллергия и сервисный сбор наверх, в блок ME/NU; подвал меню убран (заявка 97619) | `worktree-menu-i18n` | #19 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — состав и КБЖУ у всех 219 позиций, оценочные составы с пометкой (заявка 97781) | `worktree-menu-i18n` | #20 | принято, слит 19.10; список на вычитку — menu/recipes_report.md |
| 2026-10-19 | `menu-i18n` — описания блюд ru/kk/en для 206 позиций (заявка 98736) | `worktree-menu-i18n` | #21 | принято, слит 19.10; на вычитку — menu/descriptions_report.md |
| 2026-10-19 | `menu-i18n` — мобильный аудит оверлея: перенос длинных объёмов и слов (заявка 98894) | `worktree-menu-i18n` | #22 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — вычитка описаний и составов, 38 правок (заявка 1104) | `worktree-menu-i18n` | #23 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — карточки по разделам (16 дублей), фото DC Bakery, без пометок, синнабон черника снят (заявка 1965) | `worktree-menu-i18n` | #24 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — фото карточек: два размера webp, префетч, контейнер по пропорции без обрезки (заявка 2322) | `worktree-menu-i18n` | #25 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — составы и КБЖУ по техкартам iiko (перевыгрузка v3 с menus): 201 карточка по ТТК, 20 оценочных, 13 по этикетке; вес согласован с составом, напитки по объёму сайта (заявка 13167) | `worktree-menu-i18n` | #26 | принято после одного возврата (вес и КБЖУ из разных источников), слит 19.10; казахские имена 47 полуфабрикатов (menu/pf_names.json) — на вычитку носителю |
| 2026-10-19 | `menu-i18n` — доводка после #26: «кофе зерновой» в составе 16 напитков, Стейк-омлет 422 г точечным исключением, граница усушки 0,6 (заявка 13853) | `worktree-menu-i18n` | #27 | принято, слит 19.10 |
| 2026-10-19 | `menu-i18n` — подвал главной на телефоне: колонка по центру, кнопка «Уголок потребителя» своей строкой (заявка 14610; зона подвала отдана menu-i18n, to-go не активен) | `worktree-menu-i18n` | #28 | принято, слит 19.10 |
| 2026-10-19 | `perf` — акция «Курица гриль» в hero: видео в огненной SVG-рамке (18,7% площади), бегущая строка «ВНИМАНИЕ», подпись с переходом в меню; preload=none, SW не кэширует (заявка 20346; зона hero отдана perf, to-go не активен) | `worktree-perf` | #29 | принято, слит 19.10 |
| 2026-10-19 | `perf` — огонёк-рамка акции как эмодзи 🔥, видео в окне над пламенем, тикер жирнее и ярче; пометка NEW у «Курица гриль» в меню (заявка 20992; правка массива меню отдана perf, новый терминал menu-i18n не поднялся) | `worktree-perf` | #30 | принято после одного возврата (видео было скрыто под сердцевиной), слит 19.10 |
| 2026-10-19 | `perf` — акция: видео крупнее (окно 84% бокса), огонь тонкой каймой с языками сверху (заявка 21777) | `worktree-perf` | #31 | принято, слит 19.10 |
| 2026-10-22 | `menu-i18n` — скидка на гриле: «Курица гриль», «Рибай на кости», «Ти-бон стейк» по 3990, старая цена зачёркнута, новая подчёркнута красным (класс `.sale`, тон `--sale` в `:root`); подпись акции в hero (зона perf/to-go) правлена с разрешения главного — оба терминала не активны (заявка 66348) | `worktree-menu-i18n` | #32 | принято, слит 22.10 |
| 2026-10-22 | `menu-i18n` — SEO-минимум: JSON-LD в `<head>` (организация, 5 точек из BRANCHES — 01–04 CafeOrCoffeeShop, 05 Bakery, меню кофеен с ценами ₸), генератор `tools/seo_jsonld.py` + `tests/test_seo.py` (после правки меню/BRANCHES — `python3 tools/seo_jsonld.py`, затем `tools/sw_version.py`); кнопка «Заказать в приложении» в hero; глубокие ссылки `#menu` / `#menu-togo`; canonical на главной и /ugolok, lastmod в sitemap; «в Алматы» в title/og/twitter и в p.tag над H1 (вариант А, согласован владельцем). `<head>` и hero (зоны perf/to-go) отданы menu-i18n на эту задачу главным — оба терминала не активны | `worktree-menu-i18n` | #33 | принято, слит 22.10 |
| 2026-10-22 | `menu-i18n` — видимость в ИИ-поиске, А1: раздел «Частые вопросы» (`<details>` без JS, данные `tools/faq.json`) + FAQPage в JSON-LD; страница меню текстом `/menyu` (путь не `/menu/` — там папка данных карточек); `/llms.txt` (ru + en); всё собирает `tools/seo_jsonld.py` (после правки меню/BRANCHES/faq.json — он, затем `tools/sw_version.py`, тест подскажет); robots.txt с явным списком ИИ-ботов; IndexNow — ключ `<32 hex>.txt` в корне и `tools/indexnow.py` (запуск после деплоя). Секции главной (to-go) и корень сайта отданы menu-i18n на эту задачу главным — to-go не активен | `worktree-menu-i18n` | #34 | принято после одного возврата (детские комнаты — по точкам с сайта, аналитика на /menyu), слит 22.10 |
| 2026-10-22 | `menu-i18n` — карточки 5 точек на главной статичным HTML (собирает `tools/seo_jsonld.py` из BRANCHES, разметка 1:1 с бывшим `renderLocations` — сверено стабом DOM; JS только кнопки через onclick, `renderLocations` удалён — вызов был один); `maps` в BRANCHES — карточки фирмы 2ГИС (5) и Яндекс Карт (4), сверены по адресу, часам и телефону точки, → sameAs точек; Яндекс 221316768782 (Жандосова, «94А блок 43», без телефона и часов) не подтверждён. BRANCHES и renderLocations (зона to-go) отданы menu-i18n на эту задачу главным — to-go не активен | `worktree-menu-i18n` | #35 | принято, слит 22.10; Яндекс-карточку Bakery в sameAs не ставим, пока там адрес «94А» |
| 2026-10-22 | `menu-i18n` — А2: казахская и английская версии `/kk/`, `/en/` (облегчённые: текст в HTML без JS, стили — правила из `<style>` главной) и текстовые меню `/kk/menyu`, `/en/menu`; тексты — `tools/pages_i18n.json`, факты — BRANCHES и главная, собирает `tools/seo_jsonld.py`; hreflang ru/kk/en + x-default и свой canonical на всех версиях, FAQPage на своём языке, все URL в sitemap, ссылки в llms.txt; переключатель РУС / ҚАЗ / ENG в шапке главной; глубокие ссылки `/#menu-kk`, `/#menu-togo-en`; казахские строки — `menu/kk_review.md` на вычитку. Шапка и секции главной (зоны perf/to-go) отданы menu-i18n на эту задачу главным — оба не активны | `worktree-menu-i18n` | #37 | принято, слит 22.10; казахские строки — menu/kk_review.md на вычитку носителю |
| 2026-10-22 | `kurica-grill` — карточка «Курица гриль» по решению владельца: состав ru/kk/en из четырёх пунктов (курица целая, масло растительное, сахар, соль), описание под целую курицу на гриле; вес и КБЖУ не публикуем (по ТТК курица — штука, граммовок нет), пометки est нет. Сборщик: запись `recipes_est` с `src: owner` — `ing` текстом (сильнее ТТК), `no_w`, `no_kbju`; исключение в тестах — список `OWNER_FIXED`. Зона — `menu/` и тесты карточек; `index.html` не тронут (занят menu-i18n, А2) | `worktree-kurica-grill` | #36 | принято после ответа владельца («курица целая», масло растительное), слит 23.10 |
| 2026-10-23 | `menu-i18n` — факты по точкам от владельца: `tools/branch_facts.json` (один источник) → строка удобств на карточках точек (у Promenade — описание), 9 новых частых вопросов «по точкам» (сводный «детская комната, VIP-зал и намазхана» убран) (предоплата брони, доставка, парковка, Wi-Fi, детская зона, VIP-залы и банкеты, работа и деловые встречи, намазхана, животные; ответ «банкеты до 40» не менялся), `amenityFeature` / `acceptsReservations` / `description` в JSON-LD точек, llms.txt, /kk/ и /en/, kk_review.md. ИСПРАВЛЕНО: детская зона только в ЖК Вавилон (в Комфорт Сити её нет) — «Формат», «О нас», FAQ, llms.txt, kk/en; про животных у 02 не пишем. Зоны BRANCHES, секции главной и страницы языков отданы menu-i18n главным | `worktree-menu-i18n` | #38 | принято, слит 23.10 |
| 2026-10-23 | `menu-i18n` — точка 05: «ЖК City» → «ЖК Rams City» (BRANCHES, переводы kk «Rams City» ТК / en Rams City Residential Complex, карточка, FAQ, JSON-LD, llms.txt, /kk/, /en/, текстовые меню, /ugolok на трёх языках); у bakery в удобствах первым — «навынос»; тест на старое название по всем страницам | `worktree-menu-i18n` | #39 | принято, слит 23.10 |
| 2026-10-23 | `menu-i18n` — service worker: страницы (навигация, *.html, /kk/, /en/, /menyu, /ugolok) и menu/cards.json — network-first с тайм-аутом 3 с (свежий ответ — в кэш; долго или офлайн — из кэша, страницы нет — главная из кэша); картинки — stale-while-revalidate, ассеты с хэшем — cache-first, как было. Раньше страницы шли stale-while-revalidate, и после выкладки все, кто уже заходил, видели прошлую версию. Тест поведения sw.js в node (`TestServiceWorkerStrategy`, 7 тестов). `sw.js` и `tests/test_perf.py` (зона perf, не активен) отданы menu-i18n на эту задачу главным | `worktree-menu-i18n` | #40 | принято, слит 23.10 |
| 2026-10-23 | `menu-i18n` — аналитика: единая `track()` в блоке `<head>` всех 7 страниц (главная, /ugolok, /kk/, /en/, три меню), собирает `tools/seo_jsonld.py`: все события — в Google Analytics, 17 событий → 12 целей (одна цель на одно действие: кнопки «Меню» и открытие окна выбора филиала целью не считаются) — ещё и в Яндекс Метрику (`ym reachGoal`); на /ugolok `trackLinks:false` (адреса PDF с именами ИП не уходят в Метрику); Метрика подготовлена, но ВЫКЛЮЧЕНА: включить — `YM_ID = <номер>` в `tools/seo_jsonld.py`, пересобрать (вебвизор, карта кликов, ссылки, tag.js после load); без номера кода Метрики на страницах нет (тест). Новое событие `faq_open` (раскрытие вопроса), `lang_switch` (переключатель РУС/ҚАЗ/ENG); на /kk/, /en/ и текстовых меню — те же события, что на главной. /ugolok: в `ugolok_talon` вместо имён ИП — номера точек 01–05 (PDF-талоны не переименовываем — решение главного). Главная, страницы языков, /ugolok и генератор отданы menu-i18n главным | `worktree-menu-i18n` | #41 | принято после одного возврата (удвоение целей, trackLinks на /ugolok), слит 23.10 |
| 2026-10-23 | `menu-i18n` — 404.html собирается генератором с тем же блоком аналитики (gtag + track); при загрузке — событие `page_not_found` {path: путь без строки запроса} в GA, при включённой Метрике — 13-я цель `not_found` (один раз); пока YM_ID = None, ym на странице нет (тест) | `worktree-menu-i18n` | #42 | принято, слит 23.10 |
| 2026-10-30 | `legal` — юр. страницы мобильного приложения по просьбе главного kofe-app и «да» владельца: `legal/offer.html`, `privacy.html`, `contacts.html`, `style.css` как есть, байт в байт из сборки kofe-app (итоговая редакция 30.10 16:54, sha256 сверены; тексты правит только kofe-app — замена тем же путём). Вне сайта: noindex в страницах, ссылок с сайта нет, нет в sitemap/llms.txt, robots.txt не закрывает (иначе noindex не прочесть), `sw.js` пропускает `/legal/` мимо кэша; `tests/test_legal.py` + случай в `TestServiceWorkerStrategy`. Исполнитель — подагент главного в копии `worktree-legal` | `worktree-legal` | #43 | принято, слит 30.10 |
| 2026-10-31 | `legal` — по решению владельца (31.10, в окне главного): новая редакция `/legal/` от kofe-app (31.10 10:49, «← На главную» и ссылки между документами; sha256 сверены, как есть); ссылки «Публичная оферта» / «Политика конфиденциальности» / «Контакты и реквизиты» в подвале главной, /kk/ и /en/ рядом с «Уголком потребителя» (подписи kk/en — `tools/pages_i18n.json`, kk — на вычитку в kk_review.md; тексты по ссылкам — на русском), событие `legal_open {doc}` — не цель Метрики; noindex на страницах остаётся, в sitemap/llms.txt их нет; /ugolok — «← На главную» в липкой шапке слева (строка `back` словаря), на ≤560 px название в шапке скрыто, кнопка внизу осталась; `tests/test_ugolok.py`. Подвал главной (зона menu-i18n) и /ugolok (зона to-go) отданы задаче `legal` главным — оба не активны | `worktree-legal` | #44 | принято, слит 31.10 |
| 2026-10-31 | `legal` — по просьбе владельца лично главному (скриншот: кнопка «Уголок потребителя» выбивалась): «Уголок» — первой обычной ссылкой в одном ряду с офертой, политикой и контактами (без рамки-«таблетки») в подвале главной, /kk/, /en/ (шаблон в `tools/seo_jsonld.py`); на телефоне ряд — первым в колонке; тест — «Уголок» не кнопка. Правил главный сам | `worktree-legal` | #45 | принято, слит 31.10 |
| 2026-10-31 | `legal` — выбор языка в документах приложения (просьба владельца лично главному; тексты и переводы — kofe-app, черновой юр. перевод с пометкой «при расхождении действует русский текст»): в `/legal/` 9 страниц (`offer`/`privacy`/`contacts` + `.kk.html` / `.en.html`, переключатель РУС/ҚАЗ/ENG, noindex везде) и style.css — как есть, sha256 сверены; подвал /kk/ и /en/ ведёт на свою языковую версию (шаблон `tools/seo_jsonld.py`), главная — на русскую. Правил главный сам | `worktree-legal` | #46 | принято, слит 31.10 |
| 2026-10-31 | `geo` — координаты точек 01–04 в BRANCHES исправлены по меткам Яндекс Карт (карточки из ссылок maps.yandex, адрес на метке совпадает): расхождение было 300 м – 4,2 км (02 Серкебаева стояла в другом районе); 05 сверена (~30 м), не менялась. Нашёл главный kofe-app при сверке с iiko; 2ГИС без браузера не читается. JSON-LD главной пересобран, тест `test_geo_by_yandex_pins`. BRANCHES (зона to-go) отдан задаче главным — to-go не активен | `worktree-geo` | #47 | принято, слит 31.10 |
| 2026-10-31 | `legal` — новая редакция политики конфиденциальности от kofe-app (геолокация только на телефоне) на трёх языках: `privacy.html` / `.kk.html` / `.en.html` как есть, sha256 сверены (99ef9230 / 29af3a61 / ea27af1d); остальные файлы /legal/ без изменений. Замена тем же путём, правил главный | `worktree-legal` | #48 | принято, слит 31.10 |
| 2026-10-31 | `legal` — оферта от kofe-app (31.10, по «да» владельца в окне kofe-app): п. 8.6 объём подписки «300 мл» вместо «0,3 л» на трёх языках; `offer.html` / `.kk.html` / `.en.html` как есть, sha256 сверены (36f9c4d1 / 3ef39c5d / d8d3a234), остальные файлы /legal/ без изменений. Правил главный | `worktree-legal` | #50 | принято, слит 31.10 |
| 2026-11-01 | `app-media` — три ролика для kofe-app по прямым адресам `/media/app/` (menu-par, napitok-kapuchino, napitok-moloko — петля 6 с): Mixkit, H.264 High 720p без звука, +faststart, 1,2–2,1 МБ; sha256 108f640f / 06ff2f9a / 9e7958ab; ссылок со страниц нет, sw.js обходит `/media/app/`, тест `test_app_media.py`. Заказ prilozhenie-kofe-main, «да» владельца главному лично | `worktree-app-media` | #51 | принято, слит 01.11 |
| 2026-11-01 | `app-media-v2` — 13 роликов напитков и групп для kofe-app в `/media/app/v2/` (готовые файлы «дизайна», байт в байт, 720×1280 H.264 без звука, faststart, 0,14–0,8 МБ, всего 6,1 МБ); espresso = espresso-dvoinoi (решение владельца); latte.mp4 — файл владельца, права не проверены, только на время тестов. Прежние три ролика не тронуты; тест `test_app_media.py` расширен. Заказ prilozhenie-kofe-main | `worktree-app-media-v2` | #52 | принято, слит 01.11 |
| 2026-10-31 | `redesign` — этап 1 редизайна под приложение (решение владельца 31.10, «да, делай всё»; план согласован с prilozhenie-kofe-main): токены темы v5 в одном `:root`, шрифты Geologica 700 / Montserrat 400–700 (выбор владельца через терминал «дизайн», OFL, локально, с cyrillic-ext и ₸) двумя переменными `--font-display` / `--font-body`; главные /, /kk/, /en/ — пилюля точки, видеозона с логотипом (видео не утверждено — не кладём), заставка «мопед въезжает в логотип» раз за сессию и не при reduced-motion, чипы Кофе/Не кофе/Еда, «популярное», плашка подписки «скоро в App Store и Google Play» (ссылки — `APP_LINKS` в `tools/seo_jsonld.py`), подборки, точки карточками, FAQ и подвал прежние по смыслу; `tests/test_redesign.py`. Задача на время редизайна владеет всеми зонами `index.html` (to-go, menu-i18n, perf не активны); этап 2 — меню, этап 3 — /ugolok и 404; /legal/ — зона kofe-app | `worktree-redesign` | #49 | принято, слит 01.11: главные, меню, 219 фото (цвет, q85, апскейл <960, дорисовка 29, упаковки без вырезки), движение; 186/0, оба --check ok |
| 2026-11-01 | `pages-style` — этап 3 редизайна по просьбе владельца «всё под один стиль»: `/ugolok` и `404.html` в стиле главной (тема v5, Geologica + Montserrat, шапка и подвал), тексты и талоны не менялись; `/legal/` — только `style.css` (HTML kofe-app байт в байт, sha256 style.css 95ba85af), запасной системный шрифт, `@media print`; style.css передаётся kofe-app (терминал oferta) | `worktree-pages-style` | #53 | принято, слит 01.11 |
| 2026-11-02 | `glass` — зелёное «стекло» кнопок по приложению (решение владельца 02.11, заказ prilozhenie-kofe-main; значения — kofe-app 9206813 `glass.ts`, как есть): токены `--glass-*` в `:root`, `--glass-base-photo: 0.74` и `--btn-font` (Geologica) — одно место для смены; `.btn` — вариант plain 0,94 (кнопки сайта на белом), блик, низ, кромка, тени, нажатие 0,97 с пружиной, без backdrop-filter; заготовки `.btn.on-photo` / `.on-light-photo`; ghost и olive плоские, как в приложении; плавающая «меню» — зелёное стекло (основа photo), светлое матовое убрано; чипы по Chip.tsx (40, Montserrat 500, касание 48); 404 — те же токены (тест сверяет с главной); выбор объёма в меню не менялся (владелец «нет»); `tests/test_glass.py`, пределы веса +1 КБ (главная) и +3 КБ (/kk/, /en/) | `worktree-agent-aedb5e0b769597913` | #54 | принято, 199/0, оба --check ok; вид — посмотреть владельцу на телефоне |
| 2026-11-02 | `glass-2` — все кнопки сайта объёмным стеклом своего тона (владелец 02.11 после #54: «многие всё ещё плоские»; «стеклянно и объёмно, не просто прозрачно»; кнопки и переключатели меню — тоже): общий слой `:where(…)` (основа, блик, низ, тень + inset, кромка кольцом тени, нажатие 0,97 с пружиной, без backdrop-filter), кнопка задаёт только `--tone-*`; тона в `:root`: зелёное (главная, маршрут, «меню», выбранные чипы, талон /ugolok), олива («Забронировать»), WhatsApp (#25D366 — белый логотип ~1,9:1, вопрос владельцу), светлое (ghost, звонок, «Меню» у точек, пилюля точки, невыбранные чипы, режим/язык меню, лупа, крестики) — значения светлого свои (в kofe-app объёмного светлого нет); главная, /kk/, /en/, текстовые меню (`glass_css` в генераторе), 404 и /ugolok — копии слоёв, тест сверяет дословно; пределы веса: главная сырой 250→253 КБ, /kk/ 78→80 КБ | `worktree-agent-aedb5e0b769597913` | #55 | принято, 200/0, оба --check ok; вид — владельцу на телефоне |
| 2026-11-05 | `app-media-v3` — ролики v3 для kofe-app в `/media/app/v3/` (заказ prilozhenie-kofe-main, «да» владельца главному 05.11; заявка 76617): 10 роликов + 10 обложек `*-poster.jpg` + `manifest.json` байт в байт, 21 файл, 4 034 610 байт; H.264 720×1280 без звука, faststart; лицензии по файлу — Mixkit Free 6, Coverr 3, Pexels 1 (raf-klassicheskii = v2, новая обложка); latte теперь Mixkit; espresso в manifest дважды намеренно; manifest публичен (авторы стоков, внутренние заметки — kofe-app предупреждён); v1/v2 не тронуты; SW пропускает и .jpg, и .json (`test_perf` app_v3_*) | `worktree-app-media-v3` | #56 | принято, 203/0, оба --check ok |
| 2026-11-05 | `app-media-v3-manifest` — доводка #56 по просьбе kofe-app: `media/app/v3/manifest.json` тем же путём заменён на их публичный `manifest.public.json` (байт в байт, sha256 a0d04e25…): `{"files": [...]}`, 10 записей, только `file` / `poster` / `license` со ссылкой; авторов стоков, путей исходников и заметок на сайте больше нет, полный manifest — у kofe-app; тест запрещает `author` / `kandidaty` / `source` / `note`; ролики, обложки, v1/v2 не тронуты (заявка 77074) | `worktree-app-media-v3-manifest` | #57 | принято, 203/0, оба --check ok |
| 2026-11-06 | `menu-media` — задача M3 kofe-app (prilozhenie-kofe-main 06.11): `media/app/menu-media.json` — список «позиция меню → фото / ролик» для сервера kofe-app, постоянный адрес, содержимое будет меняться; байт в байт из `~/kofe-design-export/media/menu-media/` (sha256 e6802e6e…), 8 позиций, 16 файлов — все из `v3/`; `check.py --online` design — «можно выкладывать». Правило kofe-app «медиа (mp4/jpg) под тем же именем не перезаписывать» закреплено сторожем `PINNED` (36 файлов v1–v3), JSON не закрепляется; `TestMenuMedia` — формат 1 своим кодом; SW пропускает (`app_menu_media`) (заявка 68046) | `worktree-menu-media` | #58 | принято, 210/0, оба --check ok, check.py ok; слит 09.11 после «да» владельца в окне главного |
| 2026-11-09 | журнал: шапка (Render за Cloudflare, принятые PR сливает главный, «да» на задачи других терминалов — только в окне главного), глава glass закрыта, зоны шлифовки `polish-main` / `polish-pages` (владелец 09.11: «делай сам всё что нужно», «допиливай все детали мелкие») | `worktree-coord-0911` | #59 | правил главный, слит |
| 2026-11-09 | `polish-pages` — шлифовка /ugolok, 404 и `legal/style.css`: контраст мелких подписей и фокуса ≥4,5:1 / ≥3:1 (`color-mix` с цветом текста, без него — прежняя олива), касание 44, `aria-pressed` / `lang` / `type` у языков /ugolok, `aria-hidden` у значков, неразрывное «Талон №», телефоны без переноса, `ugolok_lang` только при выборе языка (не при открытии), `og:image` /ugolok, печать /ugolok и документов без шапки, подвала и кнопок, 404 — `noindex` и `100dvh`; тексты, реквизиты, токены и слои стекла не тронуты; `tests/test_polish_pages.py` (23); sha256 `legal/style.css` теперь 488f97b8 — kofe-app сообщено (заявка 12164) | `worktree-polish-pages` | #60 | принято, 233/0, оба --check ok |
| 2026-11-09 | `polish-main` — шлифовка главной, /kk/, /en/ и текстовых меню: WhatsApp `#25D366` → `#128C7E` (решение главного по «делай сам» владельца 09.11; белый логотип 3,3–4,4:1, откат — `--c-whatsapp`); окно филиалов и меню — диалоги (`aria-modal`, фокус внутрь и обратно, Tab по кругу), `type` у кнопок, рамка фокуса токеном `--c-olive-text` 5,0–5,4:1 (и в 404 / /ugolok вместо `color-mix`), фокус у поиска, касание 44, reduced-motion; `&nbsp;` перед ₸ везде, `lang="en"`; og:image и twitter:card на /kk/ /en/ и текстовых меню; «Меню» → `#menu`; ResourceWarning в тестах убран; сторожа `tests/test_polish_main.py` (12). **Запас gzip главной — 24 байта**: следующая правка главной упрётся в предел `test_perf` (заявка 12876) | `worktree-polish-main` | #61 | принято, 245/0, оба --check ok |
| 2026-11-09 | `legal-0911` — /legal/ от kofe-app по замечаниям шлифовки (app-v30, kofe-app main d8b1b95, PR #194, принят главным kofe-app): 9 страниц как есть, байт в байт из `~/kofe-legal/site-0911/` — только кавычки «диси трейд», «ForteBank» вместо `&quot;`, телефон поддержки «+7 NNN NNN NN NN», часы «ЧЧ:ММ–ЧЧ:ММ»; текст построчно тот же; title «— del Cappuccino» оставлен (решение kofe-app: так называется приложение); `style.css` не менялся (488f97b8). Правил главный | `worktree-legal-0911` | #62 | принято, 245/0, оба --check ok |
| 2026-11-09 | `wa-revert` — по просьбе владельца («кнопка ватсапа стала неестественной, цвет лучше оставить тот который был») тон WhatsApp вернули к фирменному `#25D366` со стеклом как до #61 (`--glass-wa-*`); главная, /kk/, /en/, текстовые меню (генератор); тест `TestWhatsAppTone` закрепляет #25D366 как решение владельца, проверка контраста логотипа снята. Правил главный по просьбе владельца лично | `worktree-wa-revert` | #63 | принято, 245/0, оба --check ok |
| 2026-11-09 | `app-media-v4` — ролики v4 для kofe-app в `/media/app/v4/` (заказ prilozhenie-kofe-design, «да» владельца главному 09.11; причина — v3 «слишком сжатые, пиксельные»): 10 роликов 1080×1920 + 10 обложек + публичный `manifest.json` байт в байт, 21 файл, 17 748 516 байт; лицензии как в v3; v1–v3 и `menu-media.json` не тронуты — список на v4 следующим PR после выкладки; `PINNED` 56; `MM_MAX` = пределы check.py (3,2 МБ / 500 КБ) (заявка 16438) | `worktree-app-media-v4` | #64 | принято, 248/0, оба --check ok |
| 2026-11-09 | `menu-media-v4` — шаг 2 к #64: `media/app/menu-media.json` байт в байт из `~/kofe-design-export/media/menu-media/` — пути `v3/` → `v4/` у всех роликов и обложек, `updated` 2026-11-09, формат и `dark` прежние; `check.py --online` — «можно выкладывать». Правил главный (одобренный владельцем план v4) | `worktree-menu-media-v4` | #65 | принято, 248/0, оба --check ok |
| 2026-11-11 | `otzyv` — страница «Для жалоб и предложений» `/otzyv/` (владелец 11.11): карточки 01–05 из `BRANCHES` генератором `tools/feedback_page.py` + Sputnik Mall (мкр. Мамыр-1, 8а) в `EXTRA_POINTS` — только на этой странице, не филиал («как филиал пока ничего неизвестно»); WhatsApp с готовым текстом и «Позвонить», ru/kk/en (kk — на вычитку, `menu/kk_review.md`); кнопка в подвале /, /kk/, /en/; события `feedback_*`; QR владельца `~/Загрузки/qr-otzyv-delcappuccino.svg` → /otzyv/ (kofe-app расшифровал независимо) (заявка 72570) | `worktree-agent-a2a685483cde10bf9` → влита в `worktree-agent-a8c5507736c804507` | #66 | принято, сливает главный после «выкладываем» владельца 11.11 |
| 2026-11-11 | `flat-buttons` — плоский сайт (отменяет стекло 02.11): кнопки, чипы, шапки, карточки, меню, списки, «Курица гриль», подписи — без теней, градиентов, размытия, `test_flat.py`; «меню» справа внизу; подвал `footer.shell` (раньше `.shell` съедал отступы); «Курица гриль» во всех кофейнях (снято `only`), плитка — только цена, ссылка в меню на гриль, и на /kk/, /en/; полоса «ВНИМАНИЕ» вплотную к плиткам и цвета огня `--c-flame`; анимации входа и выхода + переходы страниц (`@view-transition` + запасной JS), `test_anim.py`; полос прокрутки нет; филиалы крупно. Замер headless Chrome (CPU ×4, «да» владельца 11.11): открытие меню — 0 рывков из 15 (было 2 кадра по 250 мс). Главный: pytest 295/0, `--check` ok. Запас веса мал: главная gzip 62 127 / 62 464, /kk/ 80 905 / 81 920 (заявка 72671) | `worktree-agent-a8c5507736c804507` | #66 | принято, сливает главный после «выкладываем» владельца 11.11 |
| 2026-11-11 | `lang-one` — язык: один выбор на весь сайт (владелец 11.11: «выбрал русский на главной, а в меню английский, в уголке — казахский»). Ключ `dc_lang` в localStorage, `LANG_JS` в `<head>` всех 9 страниц из `tools/seo_jsonld.py`; последний явный выбор побеждает; главные и текстовые меню уходят на свою языковую версию по `<link hreflang>` (`location.replace`, без вспышки, без цикла); меню на ҚАЗ/ENG после закрытия → `/kk/` или `/en/`; `dc_menu_lang` больше не читается; пустое хранилище — как раньше. Главный: pytest 308/0, `--check` ok; исполнитель: headless Chrome 30/30. Запас gzip главной ~50 байт — следующая правка главной упрётся в предел (заявка 87599) | `worktree-agent-a8bfc726ac2a20fc9` | #67 | принято, слито главным по «давай выпускаем» владельца 11.11 |
| 2026-11-11 | `otzyv-hero-padding` — ошибка на бою (скриншот владельца): на /otzyv шапка прижата к левому краю — `.fb-hero{padding:… 0 …}` перебивал боковые поля `.shell`. В генераторе `tools/feedback_page.py` только `padding-top/bottom`; сторож `test_shell_side_padding_everywhere` на 9 страницах (1200/375 px). Найдено и НЕ правилось (меняет вид, нужно решение): `.shell`/`.wrap` обнуляют вертикальные отступы `main` на /otzyv и /ugolok и `header.wrap` в текстовых меню. Главный: pytest 309/0 (заявка 88915) | `worktree-agent-af26fb2cb2a3bbb73` | #68 | принято, слито главным (ошибка на бою, CLAUDE.md 10.11) |
| 2026-11-11 | `geo-near` — ближайшая точка сверху (владелец 11.11; выкладка сразу после проверки главным — его решение): общий `assets/near.<хэш>.js` из `tools/near.js` (перенесены существующие `dist()` и геолокация окна выбора, окно — через `window.dcNear`); /otzyv спрашивает место при открытии, #locations на /, /kk/, /en/ — когда блок в экране (при разрешении сразу); «N,N км»; отказ — прежний порядок; Sputnik Mall — координаты метки ТРЦ на Яндексе (org 1085318890) только в `EXTRA_POINTS`. Координаты человека не хранятся и не отправляются, `geo_sort` — только `{result}`. Найдено, не правилось: в `MOTION_JS` вызов `classList.remove('rv','rv-in','')` с пустым классом бросает DOMException (есть и на master). Главный: pytest 330/0 (заявка 90852) | `worktree-agent-a7f82f422a24c46e9` | #69 | принято, слито главным |
| 2026-11-11 | `weight-headroom` — «да, на все» владельца 11.11: (1) `MOTION_JS` — `classList.remove(…,'')` бросал DOMException (14–21 ошибка консоли на страницу → 0); (2) код главной в `tools/home.js` → `assets/home.<хэш>.js`, общий код /, /kk/, /en/ → `assets/site.<хэш>.js` (defer, PRECACHE, ранние клики через `dcQ`), данные остаются в `index.html`; (3) /kk/ /en/ облегчены; (4) по Codex (подтверждено главным, круг 1): ранний клик важнее метки `#menu`. Пределы не поднимались: главная gzip 62 341 → 49 979, /kk/ 81 702 → 76 554. С этого PR код меню правится в `tools/home.js`. Главный: pytest 338/0 (заявка 304) | `worktree-agent-a3ec54044a15b8de3` | #70 | принято, слито главным |
| 2026-11-13 | `vypechka` — раздел «Выпечка» во вкладке десертов (владелец 13.11): 23 позиции после «Десертов» в `MENU_DESSERT` и `TOGO_DESSERT` (все филиалы), розничные цены из списка владельца (оптовые DC Bakery не брались), NEW у трёх мини-кишей; kk-названия и описания — из каталога DC Bakery как есть (`menu/kk_review.md`), en — свои (в файлах DC Bakery их нет); фото: 15 из DC Bakery, 7 из папки Drive владельца (кадры DC обрезаны), «яблоко-слива с шоколадом» без фото; составы и КБЖУ всех 23 — оценочные (`recipes_est`, est), ТТК нет; у мини-кишей снята оптовая фраза «Мини-формат для витрины.»; предел текстового меню 64 → 72 КБ несжатых (решение владельца 13.11; /menyu 67 042, /kk/menyu 69 098, gzip ~13 КБ); `tests/test_vypechka.py`. Не правилось: повторный `match_photos.py` на master меняет фото у двух старых позиций (см. `menu/photo_map_report.md`). Главный: pytest 341/0, оба `--check` ok (заявка 72351) | `worktree-agent-ac6db827004682acb` | #71 | принято, слито главным |
| 2026-11-13 | `vypechka-2` — доводка #71 по решениям владельца 13.11: «Мини пирог яблоко-слива с шоколадом» снят из меню совсем (нет фото; «не вноси в меню») — в «Выпечке» 22 позиции; закреплены в `menu/name_map_overrides.json` фото «Крок Мадам с копчёной индейкой» и отсутствие файла с Диска у «Salam Premium Cola can» (иначе повторный `match_photos.py` их менял), полный прогон конвейера — пустой `git status`, сторож `tests/test_photo_pins.py`; «Мини круассан с соленой карамелью» — значок `alrg` и строка легенды «▲ — содержит арахис» (ru/kk/en, kk на вычитку), легенда десертов теперь и в режиме togo; название из прайса не менялось; `tools/home.js` не тронут. Главный: pytest 345/0, оба `--check` ok, чужие карточки не изменились (заявка 73196) | `vypechka-2` | #72 | принято, слито главным |
| 2026-11-19 | `kaspi-photos` — фото меню из Drive «KASPI QR PHOTO DC» «как есть» (владелец 19.11: «как есть… принимаю»): 197 из 256 карточек на фото Kaspi — квадрат во всю высоту кадра по центру блюда (`build_cards.kaspi_square`), webp q85, отметка `+kp1` в `img/menu/sources.json`, без вырезки; проход Kaspi в `menu/match_photos.py` + ручные пары `menu/kaspi_overrides.json`; выпечка/торты/ПФ — Kaspi вместо DC Bakery (решение владельца), «Крок Мадам» и Salam — закреплённые фото; 59 позиций без Kaspi остаются со старым фото (список — `menu/kaspi_photo_report.md`), спорные пары — там же, владелец посмотрит позже. Исходники `menu/menu_photos/kaspi/` (gitignored) — в главной копии. Вес 960-px: 12,0 → 6,9 МБ. Главный: pytest 350/0, `cards.json` кроме img/img480/ar без изменений (скрипт), ПДн нет (заявка 74937) | `worktree-agent-a40e0e98e44a31562` | #73 | принято, слито главным |
| 2026-11-19 | Зоны 19.11 (два исполнителя одновременно): `card-dcbakery` — tools/*.js, index.html, assets/, sw.js, тесты вида; `cream-bg` — img/menu/*, menu/*.py, cards.json (только img/ar), тесты фото. Пересечений не было, совместная сборка #74+#75 у главного — 356/0 | — | — | зоны разведены главным |
| 2026-11-19 | `card-dcbakery` — карточка блюда как у DC Bakery (владелец 19.11: «сделать такие же»): компьютер — две колонки, фото слева вплотную во всю высоту, крестик поверх фото, белые плашки «порция» и «ккал»; справа название, чипы (пометки меню, объёмы у многоценовых, «КБЖУ ориентировочно»), крупная цена + «за 300 г», описание, «Состав и КБЖУ» свёрнут; телефон — шторка, фото сверху на всю ширину. Решения владельца: ровный край без градиента (`test_flat` не тронут), две плашки, без чипа порции; корзины/избранного нет. `tools/home.js` → `assets/home.9301bd24.js` (gzip 13 797 / 14 336 — запас ~540 Б), три строки `MENU_UI` ru/kk/en (kk на вычитку). Главный: снимки headless — вид близок к образцу, pytest 350/0, ПДн нет (заявка 77134) | `worktree-agent-a063aa228b86da0b3` | #74 | принято, слито главным |
| 2026-11-19 | `cream-bg` — кремовый фон у всех фото карточек, «как у новых» (владелец 19.11): CREAM (237,228,212) — медиана краёв 168 кремовых фото Kaspi, `menu/cream_bg.py` (Pillow), отметка `+cr1` в `img/menu/sources.json`; 76 перекрашено — 40 вырезок положены на крем с масштабом как у Kaspi раздела, 5 фолбэков и 31 Kaspi на белом — перекраска по светлоте (заливка от краёв затекала в белую посуду; посуда теплеет, как у Kaspi); `tartaletka-banofi-paj` оставлено (`KEEP`). Прозрачные вырезки — только в истории git. `img/menu` 16,0 → 14,1 МБ. Главный: пары до/после глазами, совместная сборка с #74 — 356/0, ПДн нет (заявка 77189) | `worktree-agent-aeee79a287c554d8f` | #75 | принято, слито главным |
| 2026-11-19 | `card-dcbakery-2` — доводка #74 по жалобе владельца («при раскрытии КБЖУ и состава фото растёт и мылится, сделано не как в DC Bakery»): высота панели постоянная, прокручивается только колонка с текстом, фото не меняет размер; `sizes` → 640px — на компьютере грузится 960-версия; телефон как у DC Bakery — шторка во весь экран, фото 52dvh, белая часть наезжает со скруглением; «Состав» и «КБЖУ» всегда видны (владелец 19.11), КБЖУ — строки с линиями; пометка «КБЖУ ориентировочно» — подписью под строками (≈ на плашке остался). `assets/home.8188ffd8.js` (gzip 13 980 / 14 336). Главный: снимки headless компьютер/телефон, в т. ч. пролистанные, — фото стабильно; pytest 356/0, ПДн нет; «да» владельца (заявка 78461) | `worktree-agent-aed8b1b2fb788ee18` | #76 | принято, слито главным |
| 2026-11-23 | `google-site-verification` — файл подтверждения сайта для Google Search Console / Play Console (`google954095a099fa7efd.html` в корне; владелец 23.11 поручил главному kofe-app: регистрация Google Play на ТОО для приложения). Страниц не меняет, в sitemap/llms не входит. Тесты 356/0. Не удалять, пока сайт привязан к аккаунту разработчика. |
| 2026-11-27 | `kofe-politika-2711` — политика конфиденциальности приложения, редакция 27.11.2026 (ru/en/kk): комментарий к заказу, отчёты о сбоях (Sentry, 30 дней), push-уведомления (Expo). Владелец 27.11 в окне главного kofe-app: «даю отмашку про политику», затем «открой сам и сделай» — главный сайта не был запущен, PR сделал и влил главный kofe-app. Файлы собраны `site/legal/publish.py` kofe-app (main e962406) с реквизитами владельца; изменены только `legal/privacy*.html`, оферта, контакты и `legal/style.css` не тронуты. Тесты 358/0. |
| 2026-11-28 | `menu-media-v6` — «Список медиа меню»: с 28.11 — 7 позиций, 14 файлов, все из `v5/` (новых медиафайлов нет): латте → `v5/latte-steklo` (`dark` true; первый кадр `v5/latte` — пустое блюдце, владелец: «надо с напитком»), на главной (`home.drink` «латте») статус-бар станет светлым; + кофейный глинтвейн → `v5/kofeinyi-glintvein` (`dark` false); `updated` 2026-11-28. `media/app/menu-media.json` байт в байт из `menu-media.v6-draft.json` дизайна, sha256 4b62f647…; check.py — 0 без и с `--online`. Откат — положить `menu-media.v5-draft.json` (313e1145…). «Да» владельца 28.11; тесты 358/0, оба --check ok | `menu-media-v6` | #81 | принято, слито главным (358/0, check.py --online 0) |
| 2026-11-30 | `menu-media-v7` — ролики напитков v7 (ИИ по заказу владельца, 1080×1920, 48 к/с): 25 роликов + 25 обложек (последний кадр) в `/media/app/v7/`, облегчены из мастер-копий дизайна (CRF 25, maxrate 2,8 Мбит/с, все кадры, без звука, faststart; 1,16–2,77 МБ, обложки 79–203 КБ); `menu-media.json` = `menu-media.v7-draft.json` дизайна байт в байт: 30 позиций, 60 файлов — прежние 7 без изменений, + 23 напитка из `v7/` (айс капучино и айс клубничный — вариант v2, v1 выложены, в список не внесены). Откат списка — `menu-media.v6-draft.json`. «Да» владельца 30.11 | `menu-media-v7` | — | сдано, ждёт приёмки главным |
| 2026-11-30 | `menu-media-v8` — ролики v8 в `/media/app/v8/`: те же 25 роликов v7 из мастер-копий дизайна, пережаты бережнее (H.264 High CRF 20 preset slow, без maxrate, все кадры 48 к/с, без звука, faststart; 3,11–8,15 МБ; SSIM к мастеру 0,979–0,994); капучино — новый мастер «рука ставит чашку», новая обложка; остальные 24 обложки — копии v7; предел ролика v8 — 10 МБ (`MAX_BYTES_V8`, `MM_MAX`, check.py дизайна); `menu-media.json` = `menu-media.v8-draft.json` дизайна байт в байт (23 позиции `v7/` → `v8/`). Откат списка — `menu-media.v7-draft.json`. «Да» владельца 30.11 | `menu-media-v8` | — | сдано, ждёт приёмки главным |
| 2026-11-30 | `media-cleanup-v7-v8` — удалены устаревшие папки роликов `/media/app/v7/` и `/media/app/v8/` (по 50 файлов: 25 роликов + 25 обложек; 49 252 740 + 126 436 266 = 175 689 006 байт ≈ 176 МБ), «да» владельца 30.11; `menu-media.json` уже на `v9/`, ссылок на v7/v8 нет. Тесты: из `test_app_media` убраны наборы/хэши PINNED/проверки v7–v8, из `test_perf` — прогоны `app_v7_*`, `app_v8_*`; разделы v7/v8 выше оставлены как история с пометкой «удалено» | `media-cleanup-v7-v8` | #85 | сдано, ждёт приёмки главным |
| 2026-12-01 | `menu-media-v10` — ролики меню приложения в 2K: `/media/app/v10/`, 28 роликов 1440×2560, 48 к/с, зерно, CRF 20 (25 имён v9 из мастер-копий 2K дизайна байт в байт + 3 новых напитка: `marshmallow-flame`, `matcha-smores`, `hodzicha-vanil-kardamon` — последний перекодирован CRF 21, 21,56 → 13,10 МБ) и 28 обложек 1440×2560 (последний кадр мастера, без зерна); 11,29–19,43 МБ, 56 файлов, 395 899 709 байт; предел ролика v10 — 20 МБ (`MAX_BYTES_V10`, `MM_MAX`, check.py дизайна); `menu-media.json` = `menu-media.v10-draft.json` дизайна: 33 позиции, 66 файлов — 23 напитка `v9/` → `v10/`, + 3 новых (в iiko их ещё нет, названия временные — сверить с iiko после заведения); v1–v9 не тронуты | `menu-media-v10` | #86 | сдано, ждёт приёмки главным |
| 2026-12-01 | `amerikano-poster` — новая обложка для «американо» (владелец 01.12: старая `v5/` — слишком крупный план, чашку не видно): `/media/app/v10/amerikano-poster.jpg` — последний кадр `v5/amerikano.mp4`, 1080×1920, 55 315 байт (~54 КБ), sha256 `a419e69cbc3625f9`, чашка видна целиком; в `menu-media.json` у «американо» `photo` → `v10/amerikano-poster.jpg` (`video` прежний `v5/amerikano.mp4`, `dark` false — яркость верха 0,73, `updated` 2026-12-01); `PINNED` 179, `POSTERS_V10` 29; v5 не тронут | `amerikano-poster` | — | сдано, ждёт приёмки главным |
| 2026-12-03 | `podval-too` — строка с юрлицом приложения в подвале /, /kk/, /en/: «Приложение — ТОО «диси трейд» (DISI TREID, TOO)» (владелец 03.12 «да»: Google Pay вернул заявку — сайт должен быть связан с компанией). kk/en — ключ `page.footer_app` в tools/pages_i18n.json, генератор и kk_review пересобраны; JSON-LD не менялся (юрлиц в разметке нет). Тесты 362/0, вид проверен на 390 и 1100 px | `podval-too-0312` | — | главный kofe-app по поручению владельца |
| 2026-12-07 | `ai-pometka-0712` — метка «создано ИИ» (решение владельца 07.12, закон РК «Об ИИ», ст. 21): `/media/app/v11/` — 33 ролика и 33 обложки из списка (копии `v5/`, `v10/`) с XMP DigitalSourceType = trainedAlgorithmicMedia без перекодирования (`tools/xmp_ai.py`), список на `v11/` и `"ai": true` у 33 записей; оферта приложения, редакция 07.12.2026 (владелец 07.12 «ок»): п. 4.6 об иллюстрациях ИИ на трёх языках — `legal/offer.html` / `.kk.html` / `.en.html` собраны `site/legal/publish.py` kofe-app (main 9c4e171) с реквизитами владельца, sha256 77697af7 / ec4b12b4 / 2aa83ae4; политика, контакты и `legal/style.css` не тронуты; тесты 366/0. Merge = выкладка, вливает главный | `ai-pometka-0712` | #89 | сдано, ждёт приёмки главным |
| 2026-12-07 | `media-v12-foto-0712` — фото 26 новых позиций меню приложения до роликов (задача `kadry-0712` kofe-app, владелец 07.12 «фото окей», «пр делай»): `/media/app/v12/` — 26 `*-poster.jpg` 1440×2560, 222–390 КБ, ★-кадры дизайна (ИИ) с XMP «создано ИИ»; в `menu-media.json` +26 записей «только фото» с `"ai": true` (ключи сверены с живым меню p1–p5), всего 59; тест v12 (ROOT_LIST, PINNED, предел 500 КБ, таблица); тесты 368/0. Merge = выкладка, вливает главный | `media-v12-foto-0712` | #90 | сдано, ждёт приёмки главным |
| 2026-12-08 | `oferta-karta-0812` — оферта приложения п. 5.5 (сохранённая карта: оплата одной кнопкой, хранит Банк, у Продавца — условный идентификатор и последние 4 цифры шифром, удаление в профиле) и политика конфиденциальности (что храним о сохранённой карте), ru/kk/en, редакция 08.12.2026; собрано `site/legal/publish.py` kofe-app (main a2fbc37), владелец 08.12: «да» пункту оферты, «делай все». Остальное в страницах не менялось. |
| 2026-12-08 | `oferta-813-0812` — оферта приложения п. 8.13 (ru/kk/en): вместо «данные карты не сохраняются» — «карта, которой оплачена подписка, может быть сохранена по правилам п. 5.5» (согласование с п. 5.5 сохранённой карты); редакция та же — 08.12.2026; собрано `site/legal/publish.py` kofe-app (main c1bce0f, PR #386). |
| 2026-12-08 | `oferta-podpiska-0812` — оферта приложения: подписка-конструктор (раздел 8 и определение в «Терминах», ru/kk/en): гость выбирает напитки, дни недели, срок 1/2/4 недели и 1–3 чашки в день; стоимость = дни × в день × цена самого дорогого напитка; невзятые за день чашки сгорают; отказ = цена чашки × что ещё можно получить; подписки до редакции — прежние условия. Редакция 08.12.2026; собрано `site/legal/publish.py` kofe-app (main a393dc1, PR #385); владелец 08.12 «да». |
| 2026-12-16 | `redesign-base` — the shared app look for all pages (owner 16.12: app style): `:root` tokens as the store build of the app (cobalt accent #170EB2, lemon highlight, ink text, menu flavours `--fl-*`, glass, radii 12/20/24/28/40, type scale, buttons 56/52/44/36), Onest 300–600 self-hosted instead of Geologica/Montserrat, base classes `.btn.secondary/.highlight/.ghost/.small/.xs`, `.glass`, `.glass-dark`, `.sticker`, `.seg`, `.card`; token copies in 404, /ugolok, /otzyv, /legal/style.css, /kk/, /en/, text menus (request 16961) | `redesign-base` → `redesign` | #98 | accepted, merged into `redesign` 16.12 (`9d4c9ad`); tests 389/0 re-run by the main terminal on 710693b; not live (goes to master with the whole redesign). Old fonts left in `assets/fonts/` unused — removal needs the owner's yes |
| 2026-12-16 | `redesign-pages` — the other pages in the app style (owner 16.12: app style): /ugolok — app top bar (back circle, title, languages as `.seg`), branch blocks as `.card`, talons and contacts as list rows; /otzyv (tools/feedback_page.py) — same top bar, white branch cards on a surface sheet, WhatsApp as the accent button (was green #25D366 — owner to confirm), «Позвонить» light; 404 — lemon sticker, «на главную» + new «Меню» → `/#menu`; legal/style.css — 720 column, 16/24 text, `.seg` languages, tables as rows on phone; legal HTML untouched; texts of /ugolok and /otzyv unchanged (checked) (request 18531) | `redesign-pages` → `redesign` | #99 | accepted, merged into `redesign` 16.12 (`d2b7a5a`); tests 407/0, seo_jsonld and sw_version checks re-run by the main terminal on 2b981e5; not live |
| 2026-12-16 | `redesign-menu` — menu overlay, dish card and text menus in the app style (owner 16.12: app style): head × / «меню» / search, mode and language as `.seg`, flavour tab pills (kitchen, bar → coffee, desserts → dessert, frozen → base), photo tiles 4:5 only for items with a photo and a big «хит» card per section, rows for the rest; dish card as a bottom sheet with a size `.seg` and KBJU tiles only when there is data for the size; desktop sheet max 1120; text menus with flavour pills; content unchanged. Order button inactive (owner 16.12: inactive until the iPhone app): `<button class="btn secondary" disabled>… <small>скоро</small>`, switch `ORDER_ON` / `ORDER_APP` in tools/home.js, shared `.btn:disabled` in index.html; long Russian comments in the menu part of home.js shortened to English (comment-only commit c670f8f, code checked identical) to fit the 14 KB JS budget — 14,307 / 14,336 B gzip (request 19445) | `redesign-menu` → `redesign` | #100 | accepted, merged into `redesign` 16.12 (`a0db4d1`); tests 417/0, seo_jsonld and sw_version checks re-run by the main terminal on 349ce51; not live |
| 2026-12-16 | `redesign-home` — home pages /, /kk/, /en/ in the app style (owner 16.12: app style): photo hero (latte video, rounded bottom), glass point pill and language control, dark-glass section pills; KMDB badge as an image; «Бронь столика» primary, «Маршрут», order button inactive (owner 16.12: inactive until the iPhone app; switch `ORDER_ON` in tools/seo_jsonld.py); «акции» = only the «Курица гриль» card — coffee subscription, fire frame and «ВНИМАНИЕ» strip removed from the page (tools and media kept); «хиты меню» shelf from cards.json (`openDish`); about, addresses (nearest first via near.js), FAQ (first 5 + «все вопросы»), footer with `.seg`; branch modal as a bottom sheet; desktop layout. FAQ q5/q7/q8 (ru/kk/en): app-button wording removed, website order line kept. Build: assets/home.*.js without whole-line comments (commit 640bf78; JS 14,503 → 10,706 B gzip, limit unchanged) (request 20111) | `redesign-home` → `redesign` | #101 | accepted, merged into `redesign` 16.12 (`af6bf1a`); tests 425/0 and generator checks re-run by the main terminal on 640bf78; strip checked by the main terminal (removed lines all comments, functions all kept, `node --check`); Codex second opinion timed out (10 min, no output); not live |
| 2026-12-16 | `redesign` → master — the whole site in the app style, owner «да» 16.12 («путь B — сразу на бой»): base #98, pages #99, menu #100, home #101 (rows above). Order button inactive (owner 16.12). Polish (hero text contrast, dead leftovers, kk/en hits) comes as a separate PR into master. Open owner questions: website ordering on delcappuccino.kz, WhatsApp blue or green, «Уголок потребителя» button or link, branch sheet sizes, 404 «Меню» and logo in top bars, tea/lemonade KBJU, latte poster quality | `redesign` → `master` | (this PR) | merged by the main terminal 16.12 after full tests 425/0 on the branch tip; = live deploy (Render) |
| 2026-12-16 | `redesign-polish` — tails after the live redesign (owner 16.12: app style): hero text contrast — caption shade `.hero-cap::before` with new tokens `--shade-hero` and `--shadow-text`, measured on the poster and all video frames at 320–1280 px: caption 1.36 → 4.86, h1 1.60 → 5.27, phone section pills 3.30 → 5.32, desktop chips 2.78 → 4.74 (photo-independent guard: white text over a white pixel under the shade ≥ 4.9); dead leftovers removed (`--c-flame`, `.ovl .grill-ticker span`, `.mm-mode-btn`/`.mm-lang-btn` in tone lists, `.ib.route`, `.ib.wa`, `.disp`, sprite `#i-photo`; green `--btn-wa*` kept for the owner WhatsApp choice); hits on /kk/ and /en/ open the dish card in that language (`/#menu-<lang>/<name>[/<section>]`, `DISH_HASH`) (request 22968) | `redesign-polish` → master | #103 | accepted, merged 16.12 = live; tests 428/0 and generator checks re-run by the main terminal on 88e3d30; /kk/ raw 81,220 of 81,920 B — ~700 B left |
| 2026-12-16 | `legal-1612` — new legal edition 16.12.2026 from kofe-app (main 286cf76, PR #488 there), copied byte for byte, all 10 sha256 checked: support hours «ежедневно 09:00–18:00 (время Астаны)» / kk / en in the offer (requisites line) and contacts (was 09:00–21:00), edition dates in all 9 files; style.css unchanged (= ffdb661). Owner confirmed every day 9–18 Astana time. Guard test_legal_html_untouched pinned to the redesign range (2d2be3d → 8424221) so later editions pass | `legal-1612` → master | (this PR) | merged by the main terminal 16.12 (owner asked for the change personally); tests 428/0; = live |
| 2026-12-16 | `fixes-1612` — owner fixes after the live redesign (owner 16.12): (1) the two porridge photos were swapped — cross pairs in `menu/kaspi_overrides.json`, rebuilt `img/menu/kasha-*` (same paths, the SW shows the new photo on the next visit), app: new byte copies `media/app/v13/kasha-*-2.jpg` in `menu-media.json`, old two files kept unused; (2) «Курица гриль» 4 500 ₸, 6 000 struck out (menu data, promo card + aria on / /kk/ /en/, JSON-LD, text menus; rib-eye and T-bone untouched); (3) phone «меню» button waits until the hero is gone (one IntersectionObserver on `.hero` in `assets/site.<hash>.js`, class `fio` set in `<head>`, no JS — as before); (4) desktop menu (≥ 1024): flat colour waves of the app palette instead of the dim, tokens only, click on the side still closes; (5) sharper media: hero video from the app clip «латте печенье» 720×1280 (`tools/build_hero_video.py`, mp4 1.39 MB / webm 0.68 MB, poster 1080×1920), grill poster 1280×720 from the same 910×512 clip (a better grill source is needed from the owner), hits tiles with a 2x full photo. Old media files kept. Guards: test_photo_pins, test_app_media, test_prices, test_redesign(_home) TestFabAfterHero, TestMenuWaves. |
| 2026-12-17 | `cleanup-old-1712` — owner «старое да убери» (17.12): deleted files nothing uses any more — old fonts (Comfortaa, Cormorant, Geologica, Golos, Montserrat; only Onest left), the old hero clip `assets/latte-pour.*` and its poster, the old grill poster `grill-poster.e74142ba.webp`, the two retired porridge originals in `media/app/v13/` (kofe-app code does not name them; the app reads only menu-media.json). Guards turned from «kept» to «deleted»; LICENSES keeps the Mixkit source note for tools/build_sub_video.py | `cleanup-old-1712` → master | (this PR) | merged by the main terminal 17.12 (owner yes); tests 439/0, check.py ok; = live |
| 2026-12-17 | `menu-photos-app-1712` — (1) dish card on phones (owner 17.12, screenshot): photo full width of the sheet (radius 28), small light-glass × (36 px circle, 44 px touch) on the photo top-right, desktop two-column card kept; inactive «Заказать в приложении» on one line, «скоро» small under it, both centred, still disabled; (2) site menu photos from the app (owner 17.12 «наши новые изображения поставь»): 144 of 256 card keys take the app photo — `menu/match_app_photos.py` (+ `menu/app_photo_overrides.json`, 4 hand pairs) → `menu/app_photo_map.json`, `menu/build_cards.py` → `img/app/<slug>.webp` 960×1200 + `-480.webp` 480×600, crop 4:5 around the dish, q85, XMP «AI»; new paths, old `img/menu/*` kept (143 photos no longer used); hits shelf rebuilt (4:5, 2x). Guards: test_app_photos, test_photo_pins (Крок Мадам and porridges on app photos on purpose), test_menu_photos, test_redesign_menu TestCardFixes1712 | `menu-photos-app-1712` | — | submitted, waiting for the chief |
| 2026-12-17 | `hero-pills-1712` — owner notes 17.12 (phone screenshots): (1) the section pills at the bottom of the hero did not swipe and the last one was cut off: the scroller `.top-nav` inherited pointer-events:none from `<header>` (only a, button, details had auto) — iOS WebKit does not pan such a scroller (WebKit bug 183870); now `header :is(…,.top-nav){pointer-events:auto}`; the row also scrolls by itself on phones and tablets (< 1024): one Web Animations transform on the track `.tn`, 35 px/s, endless, over the pills and a static copy (`<span aria-hidden="true">`, links tabindex -1, built by `with_tn` in tools/seo_jsonld.py on /, /kk/, /en/); class `mq` (TN_JS in assets/site.<hash>.js) shows the copy only with JS, no reduced motion and a row that does not fit; pause: finger, mouse over, keyboard focus, hero off screen (the FAB observer calls `window.dcTn`); resume 0.8 s after the last touch or scroll, from where the finger left it; computer unchanged (`.tn{display:contents}`). Room: /kk/ /en/ inline CSS without meaningless whitespace (`css_min`, guarded token by token), their head comment in English, site.js header shorter. (A) hero caption «кофейни в Алматы · coffee & food» removed (+ kk/en strings, `.tag` rules); (B) floating «меню» label optically centred (Onest typo 970/305, x-height 527 of 1000: x-height centre was 1.1 px low; padding-bottom 2.2 px + icon margin-top 2.2 px); (C) footer room under the last line 120 → 176 px + safe area (the owner's browser bar covers ~97 px of the page end). Sizes against master after #107: / 240,969 → 243,332 B, /kk/ 81,717 → 81,645 B (limit 81,920), /en/ 72,502 → 72,401 B, site.js gzip 1,544 → 2,010 B (limit 2,048). Guards: test_redesign_home TestHeroPillsScroll, TestFabOptical, TestFooterClearsFab | `hero-pills-1712` → master | (this PR) | submitted |
| 2026-12-17 | `cleanup-menu-1712` — owner «да» 17.12 (after #107): deleted the 143 old menu photos the cards no longer use (286 files `img/menu/<slug>.webp` + `-480.webp`, ~7.4 MB; their dishes show `img/app/` since #107) and their 143 lines in `img/menu/sources.json`; every one of the 200 webp left in `img/menu` is used by a card. Owner 17.12: «Крок Мадам» keeps the app photo. The pins in `name_map_overrides.json` / `kaspi_overrides.json` stay: a rebuild without the app photo makes the right Drive photo again. `tests/test_photo_pins.py` changed on purpose (old Крок Мадам and porridge webp must be absent). Note: the build counts an img/menu photo «live» while its dish is on the menu, so it never removes one that an app photo replaced — next time this needs the owner's yes again. Tests 466/0. Done by the main terminal (owner's own request) | `cleanup-menu-1712` → master | (this PR) | merged by the main terminal 17.12 (owner yes); tests 466/0; = live |
| 2026-12-17 | `hero-carousel-1712` — owner 17.12 «ты сделал бегущую строку кнопок, а надо видео и изображения разные ставить, типа чтобы менялось там регулярно»: (1) the hero media of /, /kk/, /en/ became a slideshow — 6 slides of the owner's app media (latte clip kept as slide 1, breakfast photo, matcha video, salmon steak photo, coffee mulled wine video (December), medovik photo); one list `tools/hero_slides.json` (source, reason, built names); `tools/build_hero_video.py --slides` → `assets/hero-<id>.<hash>.{mp4,webm,webp}` (720×1280 H.264 CRF 18 ≤ 1.8 Mbit/s faststart + VP9 CRF 30, no audio, ≤ 0.85 MB; posters and photos webp 1080×1920 q80 ≤ 100 KB; XMP «AI»); code `tools/hero.js` → `assets/hero.<hash>.js` (slide 1 stays in the markup, slides 2…N only as data in the file): slides move sideways in a loop, a photo 5 s, a video once (its length), story bars (3 px, white on white .32) between the h1 and the pills; swipe > 40 px; only the current video plays, only the next slide is made, the next video loads 3 s before its turn; pause: finger, mouse over, hero off screen (the FAB observer calls `window.dcHs`), hidden tab, menu or branch sheet (`bg()` in home.js calls `window.dcHold`); reduced motion: no auto-advance, no video, swipe at once; Save-Data / 2g: posters and photos only; without JS: slide 1 poster as before; desktop the same in the right media box; parallax moved to `.hero-media`. (2) the moving pill row of #108 removed (TN_JS, the aria-hidden copy, `.tn`/`.mq` CSS) — owner 17.12: pills do not move by themselves; the hero media do; `header :is(…,.top-nav){pointer-events:auto}` kept, the row swipes by hand. Sizes against master after #108: / 243,332 → 243,354 B, /kk/ 81,645 → 81,693 B (limit 81,920), /en/ 72,401 → 72,505 B, site.js gzip 2,010 → 1,433 B, new hero.js gzip 1,998 B (new limit 2.5 KB). Guards: tests/test_hero_slides.py (list in one place, media, behaviour on a stub DOM, contrast on every slide frame: h1 ≥ 4.84, pills ≥ 5.14, desktop chips ≥ 4.55), TestHeroPillsScroll rewritten on purpose. (3) Separate commit, owner 17.12 «нажал на рекламную курицу гриль и попадаю в отдел блюда на гриле, надо чтобы сразу на курицу шло»: showGrill() (tools/home.js, one place for the tile, the hero pill and /#menu-grill(-kk|-en)) now opens the «Курица гриль» card over the menu at «Блюда на гриле»; one menu_open, cta_grill only on a tap, no cards.json — just the section; no HTML bytes; guard test_redesign test_grill_opens_the_card_in_node | `hero-carousel-1712` → master | (this PR) | submitted |
| 2026-12-17 | `hero-video-white-1712` — owner 17.12 «3 изображение чисто белое … и 5 тоже чисто белое» and «надо просто картинку тогда показывать, а не пустой экран»: on his iPhone (DuckDuckGo = WKWebView, Low Power Mode on; slide 1 was only a still too) the two script-made hero videos (matcha, coffee mulled wine) painted nothing — pure white. Cause: video playback refused (owner's facts; not reproduced on a real iPhone — headless Chrome and desktop WebKit (WPE) play both videos). Fix in `tools/hero.js` (no HTML bytes): (1) a video slide is a box — its poster as an <img> (the kind of element the photo slides use, which showed fine) and the video over it at opacity 0; the video fades in (.2 s) only when its time moves (timeupdate, currentTime > 0), not on `playing`; slide 1 of the markup gets the same box at once (its <img> under the <video>); (2) play() only when the slide is in place (transitionend of the slide; a 600 ms timer came too early in WebKit), once more on canplay; (3) play() refused (NotAllowedError / NotSupportedError) — the slide is a photo at once (photo_ms via `effect.updateTiming`), and no other video plays or loads in this visit; a file error or no start within 2 s — this slide stays a photo; (4) one file per video as src: webm only if canPlayType('video/webm; codecs="vp9"') is 'probably' (Chrome/Android), else H.264 mp4 (iPhone); (5) Save-Data / 2g: video slides now change as photos (5 s), not by the clip length. `__PHOTO_MS__` filled by `tools/seo_jsonld.py` (`hero_photo_ms()`). Real engines (numbers only): Chrome and WPE — matcha play() at x=0 after the slide-in, <img> shows until time moves, then video (readyState 4, time grows); forced NotAllowedError — 1 play() in all, posters of slides 1/3/5 show, 5 s each, 0 video requests. Sizes: hero.js gzip 2,015 → 2,448 B (limit 2,560), pages unchanged (/kk/ 81,693 B). Guards: tests/test_hero_slides.py (picture at every change, slide 1 box, play only in place, photo on no start / error, refused play, one file per video; mutation-checked) | `hero-video-white-1712` → master | (this PR) | submitted |
| 2026-12-18 | `promo-ny-1812` — owner 18.12 «в блоке акции добавить новогоднюю акцию, которая будет пролистываться», «ссылка вела сразу на этот блок … цены … гео и кнопка … в ватсап этой точки»; the link https://tap.delcappuccino.kz/#novyi-god runs in paid ads (frozen, guarded): the id is the row `<div id="novyi-god">` around the grill card in «акции» of /, /kk/, /en/; it lands on «акции» (+8 px, no intro) on a cold load and on a hash change, and after an end date the cards hide and it shows «Новогодняя акция завершена» over the grill card. One data file `tools/promo_ny.json` (3 sets 24 000 / 30 000 / 30 000 ₸, the cake «Молочная девочка» 1 kg as the gift, all branches, dates null); dishes cut out of our photos as they are (`tools/cut_promo_ny.py`, isnet-general-use, plates put back by a fitted ellipse); `tools/build_promo_ny.py` lays them on the owner's festive AI background with Onest text (XMP «AI», «Изображения созданы ИИ»), refuses text over a dish; `--poster` → 3 sets × 4:5 + 9:16 ad posters outside the repo; code `tools/promo.js` → `assets/promo.<hash>.js` (three swipe cards with lists, prices, WhatsApp to the saved / nearest / listed branch). /kk/ 81,806 of 81,920 B; promo file 6.4 KB gzip (own limit 7 KB). Guards: tests/test_promo_ny.py | `promo-ny-1812` → master | #112 | merged 18.12 (7bfdec9), live |
| 2026-12-18 | `promo-ny-hero-1812` — owner 18.12 on the live #112 «на весь блок надо поставить картинку и одну кнопку которая ведет в ватсап точки, которая ближайшая по местоположению», pointing at the hero: «надо как это сделать». The three cards became ONE box like the hero: the three set pictures slide in a loop (the hero's pieces from tools/hero.js: put/go/start, one Web Animations clock per `.hero-bars` bar at the top, photo_ms 5 s, swipe > 40 px, arrows; pause on a finger, mouse over, off screen, hidden tab, the branch sheet; reduced motion: no auto-advance, swipe works); one button «Заказать в WhatsApp» over the bottom: the NEAREST branch (near.js already knows it via dcPick — the link opens itself; else geolocation asked only on this tap), the text names the set on screen; refused / failed / 4 s: the saved dc_point, else the branch list; ny_order {set, branch, via}. Lists, price chips, three buttons, branch lines, dots, «сменить» removed; each slide's alt = set, items with amounts, price in the page language. Site pictures rebuilt as format «site» 3:4 1080×1440 (the whole background; same dishes, labels, title, prices, moved up; the band under y 1225 kept clear for the button, checked by the build) ≤ 150 KB, XMP «AI»; the 4:5 and 9:16 posters unchanged. Desktop: the box 435×580 (the hero height), centred. Headless Chrome (numbers): 390×844 and 1280×900 — «акции» at +8 px, box in view, button below the AI note below the price plate, bars above the title, the tap opens wa.me of the nearest with «сет №N (price)»; landing also fixed for a late near.js pill change and a resize. promo file 6.4 → 5.8 KB gzip; /kk/ unchanged 81,806 B. Guards: tests/test_promo_ny.py rewritten for the box | `promo-ny-hero-1812` → master | (this PR) | submitted |
| 2026-12-18 | `syrniki-foto-1812` — (1) owner 18.12: the site photo of «Сырники классические» (sweet breakfasts) is poor quality → the new AI photo in the app style (caramel sauce, strawberries, mint, pistachio, as the card text says; XMP «AI» mark). The app list `menu-media.json` is not changed (the app window held this photo back from the app: the iiko text there says cherry sauce), so the site got a small site-only layer on the #107 path: `menu/site_photo_map.json` {card key: {photo, ai}}, the source JPEG in `img/app/src/`; `menu/build_cards.py` takes it before the app photo, the same way (crop 4:5 around the dish, 960×1200 + 480×600, webp q85, XMP «AI»), and the webp name carries the first 8 hex of the source sha256 → `img/app/syrniki-klassicheskie-sladkie-zavtraki-11533712.webp` (65 KB) + `-480.webp` (22 KB), «site:» line in `img/app/sources.json`; only `menu/cards.json` changes for the pages (/, /kk/, /en/ read it), no HTML bytes, sw VERSION unchanged. Old `img/menu/syrniki-klassicheskie-sladkie-zavtraki(.webp, -480)` kept, no users (delete only with the owner's yes). (2) master a6d53e1 was red after #114 (app window, media/app/v15): guards for v15 added (ROOT_LIST, PINNED with the a6d53e1 bytes), and the site map rebuilt — the three v15 app photos (samsa with chicken, samsa with beef, vareniki in «Домашние блюда») now on their site cards, as every other app photo since #107 (old img/menu files of those three kept, no users). Guards: test_app_photos TestSitePhotos + test_site_photo_new_name_per_source, map 147 | `syrniki-foto-1812` → master | (this PR) | submitted |
