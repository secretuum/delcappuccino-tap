"""Ролики мобильного приложения kofe-app (31.10.2026): /media/app/menu-par.mp4, napitok-kapuchino.mp4, napitok-moloko.mp4.
Адреса фиксированные (имена без хэша — их вписывает приложение). Исходники — стоковые ролики Mixkit: коммерческое
использование можно, раздавать как сток нельзя, поэтому на сайте они «невидимы»: ни одна страница, sitemap.xml, llms.txt
и JSON-LD (его собирает tools/seo_jsonld.py) на /media/app/ не ссылаются; service worker их не перехватывает (Range-запросы
видео через SW ломают iPhone). Подробности и точки вырезки — docs/COORDINATION.md, раздел «Медиа мобильного приложения».
Правило test_perf «имя видео с хэшем» касается только <video> на странице — эти файлы туда не попадают (проверка ниже).
v2 (01.11.2026): 13 роликов напитков и групп в /media/app/v2/ — готовые файлы «дизайна» (~/kofe-design-export/media/video-v2/),
скопированы байт в байт; те же правила (без звука, H.264, +faststart, ссылок со страниц нет, SW не трогает), бюджет ~1,5 МБ.
v3 (05.11.2026): 10 роликов + 10 обложек *-poster.jpg + manifest.json в /media/app/v3/ (~/kofe-design-export/media/video-v3/),
байт в байт; стоки Mixkit / Coverr / Pexels (у каждого файла своя лицензия — таблица в COORDINATION и поле license в manifest).
Ролик ≤ ~1 МБ, обложка ≤ ~200 КБ. manifest.json на сайте — публичный (manifest.public.json kofe-app, замена 05.11 по их
просьбе): {"files": [...]}, по записи на ролик, только file / poster / license (название + ссылка на текст лицензии);
полный manifest (авторы, исходники, заметки) — у kofe-app локально. espresso.mp4 — и «эспрессо», и «эспрессо двойной».
v4 (09.11.2026): те же 10 роликов + 10 обложек + публичный manifest.json в /media/app/v4/ (~/kofe-design-export/media/video-v4/),
байт в байт; «дизайн» пересобрал их из оригиналов стоков в 1080×1920 (владелец о v3: «слишком сжатые, пиксельные»). Стоки,
страницы и лицензии те же, что у v3. Ролик ≤ 3,2 МБ, обложка ≤ 500 КБ (как в check.py «дизайна»). v1–v3 не трогаем.
v5 (25.11.2026): свои ролики владельца (не сток) — 8 роликов + 8 обложек в /media/app/v5/ (~/kofe-design-export/media/video-v5/),
байт в байт, без manifest.json (лицензия одна — владелец); neizvestnyi-okno не выкладываем (владелец его не использует).
Пределы те же, что у v4. v1–v4 не трогаем.
v7 (30.11.2026): новые ролики напитков (ИИ по заказу владельца: Flow / Higgsfield / Firefly, апскейл 1080×1920 48 к/с) —
25 роликов + 25 обложек в /media/app/v7/ из ~/kofe-design-export/media/video-v7/1080p48/, облегчены для мобильной сети
(H.264 High CRF 25, все кадры 48 к/с, без звука, faststart); обложка — последний кадр ролика (ролик заканчивается обложкой).
Папки v6/ нет (список v6 был только на v5/). Пределы те же, что у v4. v1–v5 не трогаем.
v8 (30.11.2026): те же 25 роликов v7 из тех же мастер-копий, пережаты бережнее (владелец: v7 «качество такое себе», «пусть будет
тяжелее») — H.264 High CRF 20 preset slow без maxrate, все кадры 48 к/с, без звука, faststart. Своя папка /media/app/v8/
(новая версия — новая папка, обход кэша Cloudflare и телефонов). Обложки — копии v7 (тот же последний кадр мастера), кроме
капучино (новый мастер «рука ставит чашку» — новая обложка). Свой предел MAX_BYTES_V8 = 10 МБ на ролик; v1–v7 не трогаем.
v9 (30.11.2026): те же 25 роликов из тех же мастер-копий + плёночное зерно (владелец: «добавим плёночное зерно, сила 9.9») —
ffmpeg noise=c0s=10:c0f=t+u (временное равномерное зерно по яркости), H.264 High CRF 20 preset slow, все кадры 48 к/с, без
звука, faststart. Своя папка /media/app/v9/. Обложки без зерна — копии v8, кроме капучино (новый мастер «рука ставит чашку,
держа за блюдце» — новая обложка). Свой предел MAX_BYTES_V9 = 15 МБ на ролик (владелец согласен на тяжёлые); v1–v8 не трогаем.
menu-media.json (06.11.2026, задача M3 kofe-app «медиа приложения без iiko»): список «позиция меню → фото / ролик» в корне
/media/app/, байт в байт из ~/kofe-design-export/media/menu-media/. Адрес постоянный, содержимое меняется — его будет читать
сервер kofe-app. Формат 1 проверяется здесь своим кодом (как check.py «дизайна», он лежит вне репозитория и из тестов не
вызывается), плюс каждый упомянутый файл лежит в media/app/ — офлайн-аналог check.py --online.
Правило kofe-app 06.11: медиафайлы (*.mp4, *.jpg) в /media/app/ под тем же именем не перезаписываются — новая версия
получает новое имя или папку v4/ (иначе телефоны и Cloudflare показывают старое). Сторож — PINNED (sha256 каждого файла).
JSON (menu-media.json, v3/manifest.json) не закрепляем: адрес постоянный, содержимое меняется.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import collections, hashlib, json, os, re, struct, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'media', 'app')
FILES = ['menu-par.mp4', 'napitok-kapuchino.mp4', 'napitok-moloko.mp4']
MAX_BYTES = 3500 * 1024          # ~3,5 МБ на файл — для приложения по мобильной сети
V2 = os.path.join(APP, 'v2')
FILES_V2 = ['amerikano.mp4', 'espresso.mp4', 'espresso-dvoinoi.mp4', 'flet-uait.mp4', 'kapuchino.mp4', 'latte.mp4',
            'raf-klassicheskii.mp4', 'raf-medovyi.mp4', 'gruppa-dopolnitelno.mp4', 'gruppa-mod-kofe.mp4',
            'gruppa-moloko.mp4', 'gruppa-podacha.mp4', 'gruppa-siropy.mp4']
MAX_BYTES_V2 = 1536 * 1024       # ~1,5 МБ на ролик v2 (сейчас 0,14–0,8 МБ)
V3 = os.path.join(APP, 'v3')
LICENSE_V3 = {                   # ролик → сток (подтверждено kofe-app 05.11); обложка — кадр того же ролика
    'espresso.mp4': 'Mixkit', 'kapuchino.mp4': 'Mixkit', 'latte.mp4': 'Mixkit', 'flet-uait.mp4': 'Mixkit',
    'raf-medovyi.mp4': 'Mixkit', 'glavnaya-207.mp4': 'Mixkit',
    'amerikano.mp4': 'Coverr', 'glavnaya.mp4': 'Coverr', 'glavnaya-7517.mp4': 'Coverr',
    'raf-klassicheskii.mp4': 'Pexels'}
DOC_LICENSE = {'Mixkit': 'Mixkit Free License', 'Coverr': 'Coverr License', 'Pexels': 'Pexels License'}   # как в таблице COORDINATION
LICENSE_URL = {'Mixkit': 'mixkit.co/license', 'Coverr': 'coverr.co/license', 'Pexels': 'pexels.com/license'}   # текст лицензии
PRIVATE_V3 = ('author', 'kandidaty', 'source', 'note')   # из полного manifest kofe-app — на сайт не выкладываем
FILES_V3 = sorted(LICENSE_V3)
POSTERS_V3 = [f[:-4] + '-poster.jpg' for f in FILES_V3]
MAX_BYTES_V3 = 1024 * 1024       # ~1 МБ на ролик v3 (сейчас 224–464 КБ)
MAX_POSTER_V3 = 200 * 1024       # ~200 КБ на обложку (сейчас 33–109 КБ)
V4 = os.path.join(APP, 'v4')
LICENSE_V4 = dict(LICENSE_V3)    # v4 — те же 10 роликов из тех же стоков (страницы и лицензии сверены с manifest kofe-app 09.11)
FILES_V4 = sorted(LICENSE_V4)
POSTERS_V4 = [f[:-4] + '-poster.jpg' for f in FILES_V4]
MAX_BYTES_V4 = 3_200_000         # байт, как в check.py «дизайна»: ролик v4 1080×1920 до ~3,2 МБ (сейчас 1,01–2,59 МБ)
MAX_POSTER_V4 = 500_000          # байт, обложка 1080×1920 до ~500 КБ (сейчас 66–212 КБ)
V5 = os.path.join(APP, 'v5')
FILES_V5 = ['amerikano.mp4', 'doppio.mp4', 'espresso.mp4', 'kofeinyi-glintvein.mp4', 'latte.mp4', 'latte-steklo.mp4',
            'neizvestnyi.mp4', 'speshl.mp4']   # свои ролики владельца (25.11); neizvestnyi-okno — не используется, не выкладываем
POSTERS_V5 = [f[:-4] + '-poster.jpg' for f in FILES_V5]
V7 = os.path.join(APP, 'v7')
FILES_V7 = ['ays-amerikano.mp4', 'ays-kapuchino-v1.mp4', 'ays-kapuchino-v2.mp4', 'ays-klubnichnyi-kapuchino-v1-oblet.mp4',
            'ays-klubnichnyi-kapuchino-v2-sifon.mp4', 'ays-latte.mp4', 'ays-matcha-malina-tonik.mp4', 'bambl-kofe.mp4',
            'batch-bryu.mp4', 'espresso-tonik.mp4', 'flat-uayt.mp4', 'frappuchino.mp4', 'ginger-tonik.mp4', 'ice-cream-cola.mp4',
            'kapuchino.mp4', 'kiwi-tonik.mp4', 'kold-bryu.mp4', 'latte-pechenye.mp4', 'matcha-latte-400.mp4', 'matcha-plombir.mp4',
            'mokkachino.mp4', 'purover-v60.mp4', 'raf-klassicheskii.mp4', 'raf-medovyi.mp4', 'raf-solenaya-karamel.mp4']
POSTERS_V7 = [f[:-4] + '-poster.jpg' for f in FILES_V7]   # 25 роликов (у айс капучино и айс клубничного — по два варианта)
V8 = os.path.join(APP, 'v8')
FILES_V8 = list(FILES_V7)        # те же 25 роликов v7, пережаты бережнее (CRF 20 вместо 25, без maxrate)
POSTERS_V8 = [f[:-4] + '-poster.jpg' for f in FILES_V8]
MAX_BYTES_V8 = 10_000_000        # байт: ролик v8 до ~10 МБ («пусть будет тяжелее», владелец 30.11; сейчас 3,11–8,15 МБ)
V9 = os.path.join(APP, 'v9')
FILES_V9 = list(FILES_V7)        # те же 25 роликов, с плёночным зерном (noise=c0s=10:c0f=t+u), CRF 20
POSTERS_V9 = [f[:-4] + '-poster.jpg' for f in FILES_V9]
MAX_BYTES_V9 = 15_000_000        # байт: ролик v9 до ~15 МБ (зерно тяжёлое, владелец согласен 30.11; сейчас 5,86–11,72 МБ)
MENU_MEDIA = 'menu-media.json'   # список медиа меню (06.11.2026), адрес https://tap.delcappuccino.kz/media/app/menu-media.json
ROOT_LIST = FILES + [MENU_MEDIA, 'v2', 'v3', 'v4', 'v5', 'v7', 'v8', 'v9']   # состав корня media/app/ (новая папка v10/ — дописать сюда)
# формат 1 menu-media.json — те же правила, что в check.py «дизайна» (~/kofe-design-export/media/menu-media/check.py)
MM_BASE = 'https://tap.delcappuccino.kz/media/app/'
MM_PATH = re.compile(r'^[a-z0-9][a-z0-9/_-]*\.(mp4|jpg)$')    # относительный путь латиницей, без «..», без пробелов
MM_MAX = {'mp4': MAX_BYTES_V9, 'jpg': 500_000}                 # байт, как в check.py (с 30.11, под v9): ролик до ~15 МБ, фото до ~500 КБ
IMMUTABLE = ('.mp4', '.jpg', '.jpeg')   # медиа под тем же именем не перезаписываем; JSON (списки) меняются на месте
# sha256 (первые 16 hex) каждого медиафайла в media/app/ — правило kofe-app 06.11: файл под тем же именем никогда не меняется.
# Новый файл → добавить хэш сюда в том же PR. Удаление старого — только с «да» владельца (на него ссылаются старые сборки).
PINNED = {
    'menu-par.mp4': '108f640f5aeb5cb7',
    'napitok-kapuchino.mp4': '06ff2f9a67597d5e',
    'napitok-moloko.mp4': '9e7958ab2c1979ea',
    'v2/amerikano.mp4': 'd88a2813f6a224d0',
    'v2/espresso-dvoinoi.mp4': 'aa4bf734b593ea1c',
    'v2/espresso.mp4': 'aa4bf734b593ea1c',
    'v2/flet-uait.mp4': '2e56ad7e9b4bfccc',
    'v2/gruppa-dopolnitelno.mp4': '31153ea6daf704f7',
    'v2/gruppa-mod-kofe.mp4': '762cf77ef61b1540',
    'v2/gruppa-moloko.mp4': '89f0f6086e9647e1',
    'v2/gruppa-podacha.mp4': '258c39e2fba689a4',
    'v2/gruppa-siropy.mp4': '899ff525f91a2020',
    'v2/kapuchino.mp4': 'ebbab7f6f1a963b6',
    'v2/latte.mp4': '61ba32a9f6d99d11',
    'v2/raf-klassicheskii.mp4': 'f00500f7e0cc24af',
    'v2/raf-medovyi.mp4': 'f9ab464393aa50a2',
    'v3/amerikano.mp4': '6c3c600c688964f2',
    'v3/amerikano-poster.jpg': '7a2ebfb3ae37f7f8',
    'v3/espresso.mp4': '68bf0373557c7169',
    'v3/espresso-poster.jpg': 'c5273f3c60a96230',
    'v3/flet-uait.mp4': '0476d6d61c057382',
    'v3/flet-uait-poster.jpg': '0f4c6e1fb910d744',
    'v3/glavnaya-207.mp4': 'c05758206a7e0d9b',
    'v3/glavnaya-207-poster.jpg': '6584813b0b2c578b',
    'v3/glavnaya-7517.mp4': '2dd8c3bacde815ba',
    'v3/glavnaya-7517-poster.jpg': 'f164c49be149102b',
    'v3/glavnaya.mp4': '3f49c064dbe395f2',
    'v3/glavnaya-poster.jpg': '61dd7d0711c827cf',
    'v3/kapuchino.mp4': 'b8828b07d66da676',
    'v3/kapuchino-poster.jpg': '8395d8ff54252146',
    'v3/latte.mp4': '9a3c5fdcbfc4f922',
    'v3/latte-poster.jpg': 'a5295a861ad758c1',
    'v3/raf-klassicheskii.mp4': 'f00500f7e0cc24af',
    'v3/raf-klassicheskii-poster.jpg': 'cb01e0195f62b5c0',
    'v3/raf-medovyi.mp4': '733f99c7659c6f9d',
    'v3/raf-medovyi-poster.jpg': '9af4b0279db05066',
    'v4/amerikano.mp4': '9f716482a8a12028',
    'v4/amerikano-poster.jpg': '98efa092a6073c2a',
    'v4/espresso.mp4': '22c6a0d651abe8fe',
    'v4/espresso-poster.jpg': 'ae965177c21bda6e',
    'v4/flet-uait.mp4': '2a299c9b72f77de0',
    'v4/flet-uait-poster.jpg': 'b4cabb5ad45bb9de',
    'v4/glavnaya-207.mp4': '5e185dc84fd73d2a',
    'v4/glavnaya-207-poster.jpg': 'd158840617374922',
    'v4/glavnaya-7517.mp4': '23d0599044adbd89',
    'v4/glavnaya-7517-poster.jpg': 'c491206127ff95eb',
    'v4/glavnaya.mp4': '7f90b71b36879c01',
    'v4/glavnaya-poster.jpg': '2f63ca9b2c53a771',
    'v4/kapuchino.mp4': '5c6f4dd3d933b8d8',
    'v4/kapuchino-poster.jpg': 'db07a10b9f8a5812',
    'v4/latte.mp4': 'f74f792aa08c0a48',
    'v4/latte-poster.jpg': '779bd1d82f5798e7',
    'v4/raf-klassicheskii.mp4': '6e42f0b4d82c74f4',
    'v4/raf-klassicheskii-poster.jpg': 'a265a4eedeaecf4a',
    'v4/raf-medovyi.mp4': 'f02ed37ca2f91418',
    'v4/raf-medovyi-poster.jpg': 'd255b3dc58de14e9',
    'v5/amerikano.mp4': 'f5291a14d9523b9d',
    'v5/amerikano-poster.jpg': '0473e95fa41b48d9',
    'v5/doppio.mp4': 'a987eb1e9c6d539e',
    'v5/doppio-poster.jpg': '11e83a23d881b37a',
    'v5/espresso.mp4': 'eea76a0d9128537e',
    'v5/espresso-poster.jpg': '3e31769f81796a3f',
    'v5/kofeinyi-glintvein.mp4': 'f7675ea7f15f0b4a',
    'v5/kofeinyi-glintvein-poster.jpg': '0c785f2f965f8707',
    'v5/latte.mp4': 'c20071c4ea71a459',
    'v5/latte-poster.jpg': '050fde94a6956b31',
    'v5/latte-steklo.mp4': 'cfe113e11fd81580',
    'v5/latte-steklo-poster.jpg': '40c8f88d3c7fbfb0',
    'v5/neizvestnyi.mp4': 'b20f69e0e7b08133',
    'v5/neizvestnyi-poster.jpg': '76c676148796ea27',
    'v5/speshl.mp4': 'cc2d8d10a2320655',
    'v5/speshl-poster.jpg': '95301d24262d13a4',
    'v7/ays-amerikano.mp4': 'f63dd017ca4fafa4',
    'v7/ays-amerikano-poster.jpg': 'f0c9d7d5f4673190',
    'v7/ays-kapuchino-v1.mp4': '097b7ab06e46abc6',
    'v7/ays-kapuchino-v1-poster.jpg': '14880294cbe58a65',
    'v7/ays-kapuchino-v2.mp4': '786e4f23e3711a40',
    'v7/ays-kapuchino-v2-poster.jpg': '0e7e839f7edabd00',
    'v7/ays-klubnichnyi-kapuchino-v1-oblet.mp4': '816484fff0935d9d',
    'v7/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg': 'e6ee9945ce6cac36',
    'v7/ays-klubnichnyi-kapuchino-v2-sifon.mp4': '494b663626859b66',
    'v7/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg': '982dfa427fffd2bf',
    'v7/ays-latte.mp4': '8fc92b28edab53fe',
    'v7/ays-latte-poster.jpg': 'ec76ee93f06bf21a',
    'v7/ays-matcha-malina-tonik.mp4': 'bac8c10eb34d56bf',
    'v7/ays-matcha-malina-tonik-poster.jpg': '6737d798555892fa',
    'v7/bambl-kofe.mp4': '5475b5886f0ffc4d',
    'v7/bambl-kofe-poster.jpg': '647f8dc598112ef5',
    'v7/batch-bryu.mp4': 'c6223b4c5b5f0fbe',
    'v7/batch-bryu-poster.jpg': '0c9f62c9793eebd7',
    'v7/espresso-tonik.mp4': '68c519b59e93e56c',
    'v7/espresso-tonik-poster.jpg': 'e897d9434cb09ca0',
    'v7/flat-uayt.mp4': '151a562f09ac73c3',
    'v7/flat-uayt-poster.jpg': 'a29208b984010cee',
    'v7/frappuchino.mp4': '61900c921cbd7e3a',
    'v7/frappuchino-poster.jpg': 'd02056819b653401',
    'v7/ginger-tonik.mp4': '4dd3baeb0e3ff012',
    'v7/ginger-tonik-poster.jpg': 'f4aac3a5b969a602',
    'v7/ice-cream-cola.mp4': '064267d250ed1f4c',
    'v7/ice-cream-cola-poster.jpg': '679ff89376733a15',
    'v7/kapuchino.mp4': '7361fb1ac9a978b5',
    'v7/kapuchino-poster.jpg': '9a93c82675d733ca',
    'v7/kiwi-tonik.mp4': 'fa5d13a224852f86',
    'v7/kiwi-tonik-poster.jpg': '3b1fb607402db367',
    'v7/kold-bryu.mp4': '0fbc6d644098d952',
    'v7/kold-bryu-poster.jpg': '1f662b51a8ca7b0c',
    'v7/latte-pechenye.mp4': '950e3dbe11193f04',
    'v7/latte-pechenye-poster.jpg': 'fedc766fac0bc0de',
    'v7/matcha-latte-400.mp4': 'b371ecc2e0389656',
    'v7/matcha-latte-400-poster.jpg': 'b3d29ad514105c11',
    'v7/matcha-plombir.mp4': '020d714176bad00f',
    'v7/matcha-plombir-poster.jpg': 'd2b43a11c7383ab0',
    'v7/mokkachino.mp4': 'a2099c3cfaad9842',
    'v7/mokkachino-poster.jpg': '169d1e41384a7d71',
    'v7/purover-v60.mp4': '8213960bc63d9860',
    'v7/purover-v60-poster.jpg': 'cb6464998ed105a3',
    'v7/raf-klassicheskii.mp4': 'e894b2efcec74d24',
    'v7/raf-klassicheskii-poster.jpg': 'd799fc3a7719e418',
    'v7/raf-medovyi.mp4': '76ff08ba409ae90b',
    'v7/raf-medovyi-poster.jpg': 'd02a3c1ffefd34fb',
    'v7/raf-solenaya-karamel.mp4': 'dcd18be938ddbd3e',
    'v7/raf-solenaya-karamel-poster.jpg': 'ea9ac5ce4a54b229',
    'v8/ays-amerikano.mp4': '800b734046ba40bd',
    'v8/ays-amerikano-poster.jpg': 'f0c9d7d5f4673190',
    'v8/ays-kapuchino-v1.mp4': '8fbaf74101e6c19f',
    'v8/ays-kapuchino-v1-poster.jpg': '14880294cbe58a65',
    'v8/ays-kapuchino-v2.mp4': '6cce2692d2225883',
    'v8/ays-kapuchino-v2-poster.jpg': '0e7e839f7edabd00',
    'v8/ays-klubnichnyi-kapuchino-v1-oblet.mp4': 'b5effa94249965f7',
    'v8/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg': 'e6ee9945ce6cac36',
    'v8/ays-klubnichnyi-kapuchino-v2-sifon.mp4': 'd96b7f9e56c085cd',
    'v8/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg': '982dfa427fffd2bf',
    'v8/ays-latte.mp4': 'db72f5baf9b8f273',
    'v8/ays-latte-poster.jpg': 'ec76ee93f06bf21a',
    'v8/ays-matcha-malina-tonik.mp4': 'b7c473685715c6fa',
    'v8/ays-matcha-malina-tonik-poster.jpg': '6737d798555892fa',
    'v8/bambl-kofe.mp4': '9bcc761b7d405af8',
    'v8/bambl-kofe-poster.jpg': '647f8dc598112ef5',
    'v8/batch-bryu.mp4': '34e01e4900568fd0',
    'v8/batch-bryu-poster.jpg': '0c9f62c9793eebd7',
    'v8/espresso-tonik.mp4': '590c0a7c59ddb054',
    'v8/espresso-tonik-poster.jpg': 'e897d9434cb09ca0',
    'v8/flat-uayt.mp4': 'a98b660d5d380bb8',
    'v8/flat-uayt-poster.jpg': 'a29208b984010cee',
    'v8/frappuchino.mp4': '4c1ae79f67199f1b',
    'v8/frappuchino-poster.jpg': 'd02056819b653401',
    'v8/ginger-tonik.mp4': '4e98858e5a58a9ad',
    'v8/ginger-tonik-poster.jpg': 'f4aac3a5b969a602',
    'v8/ice-cream-cola.mp4': 'aae876ff969e77f9',
    'v8/ice-cream-cola-poster.jpg': '679ff89376733a15',
    'v8/kapuchino.mp4': '3d59ece5232a940a',
    'v8/kapuchino-poster.jpg': 'd938b3bb43cf7baf',
    'v8/kiwi-tonik.mp4': 'd45bddfe7c632b08',
    'v8/kiwi-tonik-poster.jpg': '3b1fb607402db367',
    'v8/kold-bryu.mp4': '67fdf0fb46746fe3',
    'v8/kold-bryu-poster.jpg': '1f662b51a8ca7b0c',
    'v8/latte-pechenye.mp4': 'f9f1a31955dd501c',
    'v8/latte-pechenye-poster.jpg': 'fedc766fac0bc0de',
    'v8/matcha-latte-400.mp4': 'e7ac9f79eff43377',
    'v8/matcha-latte-400-poster.jpg': 'b3d29ad514105c11',
    'v8/matcha-plombir.mp4': 'd7e16e4150f9217e',
    'v8/matcha-plombir-poster.jpg': 'd2b43a11c7383ab0',
    'v8/mokkachino.mp4': '55b08acffa2043c3',
    'v8/mokkachino-poster.jpg': '169d1e41384a7d71',
    'v8/purover-v60.mp4': '53e4ad92b55a4592',
    'v8/purover-v60-poster.jpg': 'cb6464998ed105a3',
    'v8/raf-klassicheskii.mp4': 'eb451e023e8e26ef',
    'v8/raf-klassicheskii-poster.jpg': 'd799fc3a7719e418',
    'v8/raf-medovyi.mp4': 'f5251577b7d98081',
    'v8/raf-medovyi-poster.jpg': 'd02a3c1ffefd34fb',
    'v8/raf-solenaya-karamel.mp4': '00a11752ae0e7d56',
    'v8/raf-solenaya-karamel-poster.jpg': 'ea9ac5ce4a54b229',
    'v9/ays-amerikano.mp4': '098be8780cde5874',
    'v9/ays-amerikano-poster.jpg': 'f0c9d7d5f4673190',
    'v9/ays-kapuchino-v1.mp4': '28e27147010381fd',
    'v9/ays-kapuchino-v1-poster.jpg': '14880294cbe58a65',
    'v9/ays-kapuchino-v2.mp4': '94301f8907c1e126',
    'v9/ays-kapuchino-v2-poster.jpg': '0e7e839f7edabd00',
    'v9/ays-klubnichnyi-kapuchino-v1-oblet.mp4': '78b6068bce6cba25',
    'v9/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg': 'e6ee9945ce6cac36',
    'v9/ays-klubnichnyi-kapuchino-v2-sifon.mp4': 'cd5b8fa72a43f3fe',
    'v9/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg': '982dfa427fffd2bf',
    'v9/ays-latte.mp4': '6414594ee13a63fd',
    'v9/ays-latte-poster.jpg': 'ec76ee93f06bf21a',
    'v9/ays-matcha-malina-tonik.mp4': '6998ae59d815cb24',
    'v9/ays-matcha-malina-tonik-poster.jpg': '6737d798555892fa',
    'v9/bambl-kofe.mp4': '34366aa179413bb9',
    'v9/bambl-kofe-poster.jpg': '647f8dc598112ef5',
    'v9/batch-bryu.mp4': 'ff8f513132b8f278',
    'v9/batch-bryu-poster.jpg': '0c9f62c9793eebd7',
    'v9/espresso-tonik.mp4': '53052ad9ee00a372',
    'v9/espresso-tonik-poster.jpg': 'e897d9434cb09ca0',
    'v9/flat-uayt.mp4': 'dc76638325416473',
    'v9/flat-uayt-poster.jpg': 'a29208b984010cee',
    'v9/frappuchino.mp4': 'ea042ef80a57df5f',
    'v9/frappuchino-poster.jpg': 'd02056819b653401',
    'v9/ginger-tonik.mp4': '65386b936522fe01',
    'v9/ginger-tonik-poster.jpg': 'f4aac3a5b969a602',
    'v9/ice-cream-cola.mp4': 'f0299933b18b024a',
    'v9/ice-cream-cola-poster.jpg': '679ff89376733a15',
    'v9/kapuchino.mp4': '32ac287bb7b32e79',
    'v9/kapuchino-poster.jpg': '411458b9e974d338',
    'v9/kiwi-tonik.mp4': 'd87e58d3bb2217c8',
    'v9/kiwi-tonik-poster.jpg': '3b1fb607402db367',
    'v9/kold-bryu.mp4': 'e74489f1496cf6b8',
    'v9/kold-bryu-poster.jpg': '1f662b51a8ca7b0c',
    'v9/latte-pechenye.mp4': 'bd60ac37a5427234',
    'v9/latte-pechenye-poster.jpg': 'fedc766fac0bc0de',
    'v9/matcha-latte-400.mp4': 'b04f1bf24a62decb',
    'v9/matcha-latte-400-poster.jpg': 'b3d29ad514105c11',
    'v9/matcha-plombir.mp4': 'ba5ceb396501e0ad',
    'v9/matcha-plombir-poster.jpg': 'd2b43a11c7383ab0',
    'v9/mokkachino.mp4': '204791257a97e272',
    'v9/mokkachino-poster.jpg': '169d1e41384a7d71',
    'v9/purover-v60.mp4': '7be3c2e0910fa1de',
    'v9/purover-v60-poster.jpg': 'cb6464998ed105a3',
    'v9/raf-klassicheskii.mp4': '83db06ed2691a230',
    'v9/raf-klassicheskii-poster.jpg': 'd799fc3a7719e418',
    'v9/raf-medovyi.mp4': '8fa2beea7fe2365b',
    'v9/raf-medovyi-poster.jpg': 'd02a3c1ffefd34fb',
    'v9/raf-solenaya-karamel.mp4': 'c7dbd1ce00abdf3a',
    'v9/raf-solenaya-karamel-poster.jpg': 'ea9ac5ce4a54b229',
}
REF = r'media/app'               # подпапки media/app/v2/, v3/, v4/ ловит тот же шаблон
SKIP_DIRS = {'tests', 'docs', 'media', 'node_modules', '__pycache__'}   # не страницы сайта (docs описывает адреса)
SKIP_FILES = {'sw.js'}           # service worker сам называет /media/app/ — чтобы их пропускать (проверка ниже)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding='utf-8') as f:
        return f.read()


def atoms(data):
    """верхние блоки MP4: [(тип, начало, конец)]"""
    out, i = [], 0
    while i + 8 <= len(data):
        size, kind = struct.unpack('>I4s', data[i:i + 8])
        if size == 1:
            size = struct.unpack('>Q', data[i + 8:i + 16])[0]
        elif size == 0:
            size = len(data) - i
        if size < 8:
            break
        out.append((kind.decode('latin-1'), i, i + size))
        i += size
    return out


def mm_norm(name):
    """ключ позиции, как check.py и app/src/domain/covers.ts: нижний регистр, ё/э → е, дефисы → пробел, пробелы схлопнуты"""
    return re.sub(r'\s+', ' ', re.sub(r'[-‐–]', ' ', re.sub(r'[ёэ]', 'е', name.lower()))).strip()


def menu_media_errors(doc):
    """формат 1 menu-media.json (те же правила, что check.py «дизайна»): ([ошибки], [упомянутые файлы])"""
    errors, files = [], []

    def path(where, v, ext, need=True):
        if v is None and not need:
            return
        if not isinstance(v, str) or not MM_PATH.match(v) or '..' in v or not v.endswith('.' + ext):
            errors.append('%s: путь «%s» — нужен относительный путь .%s латиницей (например v3/latte.%s)' % (where, v, ext, ext))
        else:
            files.append(v)

    def dark(where, v):
        if not isinstance(v, bool):
            errors.append('%s.dark: нужно true или false' % where)

    if not isinstance(doc, dict):
        return ['корень: нужен объект'], []
    if doc.get('format') != 1:
        errors.append('format: должно быть 1')
    if doc.get('base') != MM_BASE:
        errors.append('base: должно быть ' + MM_BASE)
    if not isinstance(doc.get('updated'), str) or not re.match(r'^\d{4}-\d{2}-\d{2}$', doc['updated']):
        errors.append('updated: дата ГГГГ-ММ-ДД')
    home = doc.get('home')
    if not isinstance(home, dict):
        errors.append('home: нужен объект')
        home = {}
    else:
        # с 25.11 (как check.py «дизайна»): home.video можно null, если на главной напиток — home.drink с video в items
        path('home.video', home.get('video'), 'mp4', need=False)
        if home.get('video') is None and not home.get('drink'):
            errors.append('home: без home.video нужен home.drink — иначе главная пустая')
        path('home.poster', home.get('poster'), 'jpg', need=False)
        dark('home', home.get('dark'))
        if home.get('drink') is not None and not isinstance(home.get('drink'), str):
            errors.append('home.drink: название напитка строкой или null')
    default = doc.get('default')
    if default is not None:
        if not isinstance(default, dict):
            errors.append('default: объект или null')
        else:
            path('default.video', default.get('video'), 'mp4')
            dark('default', default.get('dark'))
    items = doc.get('items')
    if not isinstance(items, dict) or not items:
        errors.append('items: нужен непустой объект «название → медиа»')
        items = {}
    seen = {}
    for name, m in items.items():
        key = mm_norm(name)
        if key in seen:
            errors.append('items «%s»: совпадает с «%s» после нормализации' % (name, seen[key]))
        seen[key] = name
        if not isinstance(m, dict) or not (m.get('photo') or m.get('video')):
            errors.append('items «%s»: нужен photo и/или video' % name)
            continue
        path('items «%s».photo' % name, m.get('photo'), 'jpg', need=False)
        path('items «%s».video' % name, m.get('video'), 'mp4', need=False)
        dark('items «%s»' % name, m.get('dark'))
        extra = set(m) - {'photo', 'video', 'dark'}
        if extra:
            errors.append('items «%s»: лишние поля %s' % (name, sorted(extra)))
    hd = home.get('drink')
    if isinstance(hd, str):
        rec = items.get(seen.get(mm_norm(hd)))
        if not isinstance(rec, dict) or not rec.get('video'):
            errors.append('home.drink «%s»: у напитка должна быть запись с video в items' % hd)
    return errors, sorted(set(files))


def site_files():
    """все страницы и текстовые файлы сайта и генераторов (tools/ собирает JSON-LD), кроме служебных папок"""
    for d, dirs, files in os.walk(ROOT):
        if d == ROOT:
            dirs[:] = [x for x in dirs if not x.startswith('.') and x not in SKIP_DIRS]
        else:
            dirs[:] = [x for x in dirs if not x.startswith('.')]
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), ROOT)
            if rel not in SKIP_FILES and f.endswith(('.html', '.xml', '.txt', '.webmanifest', '.js', '.json', '.md', '.py')):
                yield rel


class TestAppMediaFiles(unittest.TestCase):
    def test_files_present_and_small(self):
        for f in FILES:
            p = os.path.join(APP, f)
            self.assertTrue(os.path.isfile(p), 'нет media/app/%s' % f)
            size = os.path.getsize(p)
            self.assertGreater(size, 100 * 1024, 'media/app/%s подозрительно мал' % f)
            self.assertLessEqual(size, MAX_BYTES, 'media/app/%s: %d байт > ~3,5 МБ' % (f, size))

    def test_v2_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V2)), sorted(FILES_V2), 'media/app/v2/: только 13 роликов (без постеров, json, _staroe, zapas)')
        for f in FILES_V2:
            p = os.path.join(V2, f)
            size = os.path.getsize(p)
            self.assertGreater(size, 50 * 1024, 'media/app/v2/%s подозрительно мал' % f)
            self.assertLessEqual(size, MAX_BYTES_V2, 'media/app/v2/%s: %d байт > ~1,5 МБ' % (f, size))

    def test_v3_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V3)), sorted(FILES_V3 + POSTERS_V3 + ['manifest.json']),
                         'media/app/v3/: только 10 роликов, 10 обложек и manifest.json (без contact-sheet, README, MENU_HERO, EXPO_*)')
        for f in FILES_V3:
            size = os.path.getsize(os.path.join(V3, f))
            self.assertGreater(size, 50 * 1024, 'media/app/v3/%s подозрительно мал' % f)
            self.assertLessEqual(size, MAX_BYTES_V3, 'media/app/v3/%s: %d байт > ~1 МБ' % (f, size))
        for f in POSTERS_V3:
            with open(os.path.join(V3, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v3/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v3/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v3/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V3, 'media/app/v3/%s: %d байт > ~200 КБ' % (f, len(data)))

    def test_v4_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V4)), sorted(FILES_V4 + POSTERS_V4 + ['manifest.json']),
                         'media/app/v4/: только 10 роликов, 10 обложек и manifest.json (без полного manifest, README, '
                         'contact-sheet, comparison)')
        for f in FILES_V4:
            size = os.path.getsize(os.path.join(V4, f))
            self.assertGreater(size, 300 * 1024, 'media/app/v4/%s подозрительно мал для 1080×1920' % f)
            self.assertLessEqual(size, MAX_BYTES_V4, 'media/app/v4/%s: %d байт > ~3,2 МБ' % (f, size))
        for f in POSTERS_V4:
            with open(os.path.join(V4, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v4/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v4/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v4/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v4/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v5_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V5)), sorted(FILES_V5 + POSTERS_V5),
                         'media/app/v5/: только 8 роликов и 8 обложек (без manifest.json, README, neizvestnyi-okno)')
        for f in FILES_V5:
            size = os.path.getsize(os.path.join(V5, f))
            self.assertGreater(size, 300 * 1024, 'media/app/v5/%s подозрительно мал для 1080×1920' % f)
            self.assertLessEqual(size, MAX_BYTES_V4, 'media/app/v5/%s: %d байт > ~3,2 МБ' % (f, size))
        for f in POSTERS_V5:
            with open(os.path.join(V5, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v5/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v5/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v5/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v5/%s: %d байт > ~500 КБ' % (f, len(data)))

    def check_public_manifest(self, folder, ver, files, licenses):
        # публичный manifest: {"files": [{file, poster, license}]}, по одной записи на ролик (эспрессо и эспрессо
        # двойной — один файл и одна запись); размер и звук проверяются по самим файлам (тесты выше и ниже)
        with open(os.path.join(folder, 'manifest.json'), encoding='utf-8') as fh:
            text = fh.read()
        for word in PRIVATE_V3:   # assertFalse, не assertNotIn: текст файла (с именами авторов) в сообщение не выводим
            self.assertFalse(word in text, 'media/app/%s/manifest.json: «%s» — из полного manifest kofe-app, на сайт не выкладываем' % (ver, word))
        root = json.loads(text)
        self.assertIsInstance(root, dict, 'manifest %s: корень — объект {"files": [...]}' % ver)
        self.assertEqual(sorted(root), ['files'], 'manifest %s: в корне только ключ files' % ver)
        entries = root['files']
        self.assertIsInstance(entries, list)
        counts = collections.Counter(e.get('file') for e in entries)
        self.assertEqual(sorted(counts), files, 'manifest описывает не все ролики %s (или чужие)' % ver)
        self.assertEqual({f: n for f, n in counts.items() if n > 1}, {}, 'manifest %s: ролик записан дважды' % ver)
        for e in entries:
            f = e['file']
            self.assertEqual(sorted(e), ['file', 'license', 'poster'], 'manifest %s: %s — только file, poster, license' % (ver, f))
            self.assertEqual(e['poster'], f[:-4] + '-poster.jpg', 'manifest %s: обложка %s' % (ver, f))
            self.assertTrue(os.path.isfile(os.path.join(folder, e['poster'])), 'manifest %s: обложки %s нет в папке' % (ver, e['poster']))
            stock = licenses[f]
            self.assertIn(stock, e['license'], 'manifest %s: лицензия %s не %s' % (ver, f, stock))
            self.assertIn(LICENSE_URL[stock], e['license'], 'manifest %s: у %s нет ссылки на текст лицензии %s' % (ver, f, LICENSE_URL[stock]))

    def test_v7_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V7)), sorted(FILES_V7 + POSTERS_V7),
                         'media/app/v7/: только 25 роликов и 25 обложек (без README, PROMPTY.json, мастер-копий)')
        for f in FILES_V7:
            size = os.path.getsize(os.path.join(V7, f))
            self.assertGreater(size, 300 * 1024, 'media/app/v7/%s подозрительно мал для 1080×1920' % f)
            self.assertLessEqual(size, MAX_BYTES_V4, 'media/app/v7/%s: %d байт > ~3,2 МБ' % (f, size))
        for f in POSTERS_V7:
            with open(os.path.join(V7, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v7/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v7/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v7/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v7/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v8_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V8)), sorted(FILES_V8 + POSTERS_V8),
                         'media/app/v8/: только 25 роликов и 25 обложек (без мастер-копий)')
        for f in FILES_V8:
            size = os.path.getsize(os.path.join(V8, f))
            self.assertGreater(size, 1024 * 1024, 'media/app/v8/%s подозрительно мал для CRF 20 1080×1920' % f)
            self.assertLessEqual(size, MAX_BYTES_V8, 'media/app/v8/%s: %d байт > ~10 МБ' % (f, size))
        for f in POSTERS_V8:
            with open(os.path.join(V8, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v8/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v8/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v8/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v8/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v9_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V9)), sorted(FILES_V9 + POSTERS_V9),
                         'media/app/v9/: только 25 роликов и 25 обложек (без мастер-копий)')
        for f in FILES_V9:
            size = os.path.getsize(os.path.join(V9, f))
            self.assertGreater(size, 1024 * 1024, 'media/app/v9/%s подозрительно мал для CRF 20 1080×1920 с зерном' % f)
            self.assertLessEqual(size, MAX_BYTES_V9, 'media/app/v9/%s: %d байт > ~15 МБ' % (f, size))
        for f in POSTERS_V9:
            with open(os.path.join(V9, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v9/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v9/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v9/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v9/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v3_manifest(self):
        self.check_public_manifest(V3, 'v3', FILES_V3, LICENSE_V3)

    def test_v4_manifest(self):
        self.check_public_manifest(V4, 'v4', FILES_V4, LICENSE_V4)

    def test_mp4_faststart_video_only(self):
        # moov до mdat (+faststart: iPhone начинает играть, не дожидаясь конца файла); дорожка видео есть, звука нет
        for f in FILES + ['v2/' + x for x in FILES_V2] + ['v3/' + x for x in FILES_V3] + ['v4/' + x for x in FILES_V4] + ['v5/' + x for x in FILES_V5] + ['v7/' + x for x in FILES_V7] + ['v8/' + x for x in FILES_V8] + ['v9/' + x for x in FILES_V9]:
            with open(os.path.join(APP, f), 'rb') as fh:
                data = fh.read()
            top = atoms(data)
            kinds = [k for k, _, _ in top]
            self.assertEqual(kinds[0], 'ftyp', '%s: не MP4' % f)
            self.assertIn('moov', kinds, f)
            self.assertIn('mdat', kinds, f)
            self.assertLess(kinds.index('moov'), kinds.index('mdat'), '%s: moov после mdat — нет +faststart' % f)
            _, a, b = top[kinds.index('moov')]
            handlers = re.findall(rb'hdlr.{8}(.{4})', data[a:b], re.S)
            self.assertIn(b'vide', handlers, '%s: нет видеодорожки' % f)
            self.assertNotIn(b'soun', handlers, '%s: есть звуковая дорожка (нужно -an)' % f)
            self.assertIn(b'avc1', data[a:b], '%s: не H.264 (avc1)' % f)

    def test_root_listing(self):
        self.assertEqual(sorted(os.listdir(APP)), sorted(ROOT_LIST),
                         'media/app/: только три ролика v1, menu-media.json и папки v2/–v5/, v7/–v9/ (новая папка v10/ — дописать в ROOT_LIST)')


class TestAppMediaImmutable(unittest.TestCase):
    """правило kofe-app 06.11.2026: медиафайл в /media/app/ под тем же именем не перезаписывается — телефоны и Cloudflare
    держат старую копию. Новая версия — новое имя (latte-2.mp4) или новая папка (v4/latte.mp4)."""

    def found(self):
        out = {}
        for d, dirs, files in os.walk(APP):
            for f in files:
                if f.lower().endswith(IMMUTABLE):
                    rel = os.path.relpath(os.path.join(d, f), APP).replace(os.sep, '/')
                    with open(os.path.join(d, f), 'rb') as fh:
                        out[rel] = hashlib.sha256(fh.read()).hexdigest()[:16]
        return out

    def test_media_not_overwritten(self):
        found = self.found()
        changed = {f: 'было %s, стало %s' % (PINNED[f], h) for f, h in found.items() if f in PINNED and h != PINNED[f]}
        self.assertEqual(changed, {}, 'media/app/: файл перезаписан под тем же именем — верните прежний; '
                                      'новая версия — новое имя или v4/ (правило kofe-app 06.11)')
        self.assertEqual(sorted(set(found) - set(PINNED)), [],
                         'media/app/: файлы без закреплённого sha256 — добавьте хэш в PINNED в том же PR '
                         '(и проверьте, что это новое имя, а не перезапись: новая версия — новое имя или v4/)')
        self.assertEqual(sorted(set(PINNED) - set(found)), [],
                         'media/app/: пропали закреплённые файлы — на них ссылаются установленные сборки и кэш; '
                         'удалять только с «да» владельца (и тогда убрать из PINNED). Новая версия — новое имя или v4/')

    def test_json_not_pinned(self):
        # списки (menu-media.json, v3/manifest.json) меняются на постоянном адресе — их сторож не держит
        for f in PINNED:
            self.assertTrue(f.endswith(IMMUTABLE), 'PINNED: %s — закрепляем только медиа (mp4/jpg), не JSON' % f)


class TestMenuMedia(unittest.TestCase):
    """menu-media.json — список «позиция меню → фото / ролик» для kofe-app (06.11.2026). Адрес постоянный, содержимое
    меняется; исходник ведёт «дизайн», перед выкладкой — их check.py --online (вручную, из тестов не вызываем)."""

    def doc(self):
        with open(os.path.join(APP, MENU_MEDIA), encoding='utf-8') as fh:
            return json.load(fh)

    def test_format_1(self):
        errors, files = menu_media_errors(self.doc())
        self.assertEqual(errors, [], 'media/app/menu-media.json: формат 1 нарушен')
        self.assertTrue(files, 'menu-media.json: ни одного файла')

    def test_files_in_repo(self):
        # офлайн-аналог check.py --online: каждый упомянутый файл лежит в media/app/, нужного типа, в пределах размера,
        # и закреплён в PINNED (значит, под этим именем уже не поменяется)
        _, files = menu_media_errors(self.doc())
        for f in files:
            p = os.path.join(APP, *f.split('/'))
            self.assertTrue(os.path.isfile(p), 'menu-media.json ссылается на %s — файла нет в media/app/' % f)
            self.assertIn(f, PINNED, 'menu-media.json: %s не закреплён в PINNED' % f)
            ext = f.rsplit('.', 1)[1]
            with open(p, 'rb') as fh:
                head = fh.read(12)
            if ext == 'jpg':
                self.assertTrue(head.startswith(b'\xff\xd8\xff'), '%s: не JPEG' % f)
            else:
                self.assertEqual(head[4:8], b'ftyp', '%s: не MP4' % f)
            self.assertLessEqual(os.path.getsize(p), MM_MAX[ext], '%s: больше, чем пропустит check.py' % f)

    def test_checker_catches_errors(self):
        # своя проверка не пустая: каждая порча находится
        good = self.doc()
        self.assertEqual(menu_media_errors(good)[0], [])
        name = next(iter(good['items']))

        def spoiled(fn):
            d = json.loads(json.dumps(good))
            fn(d)
            return menu_media_errors(d)[0]

        for why, fn in [
            ('format 2', lambda d: d.update(format=2)),
            ('чужой base', lambda d: d.update(base='https://example.com/')),
            ('дата', lambda d: d.update(updated='06.11.2026')),
            ('«..» в пути', lambda d: d['home'].update(video='../v3/latte.mp4')),
            ('кириллица в пути', lambda d: d['home'].update(video='v3/латте.mp4')),
            ('абсолютный путь', lambda d: d['home'].update(video='/media/app/v3/latte.mp4')),
            ('jpg вместо mp4', lambda d: d.update(default={'video': 'v3/latte-poster.jpg', 'dark': False})),
            ('dark строкой', lambda d: d['items'][name].update(dark='true')),
            ('лишнее поле', lambda d: d['items'][name].update(url='x')),
            ('запись без photo и video', lambda d: d['items'].update({name: {'dark': False}})),
            ('повтор после нормализации', lambda d: d['items'].update({name.upper(): d['items'][name]})),
            ('home.drink без записи', lambda d: d['home'].update(drink='нет такого')),
            ('пустые items', lambda d: d.update(items={})),
            ('главная пустая: ни home.video, ни home.drink', lambda d: d['home'].update(video=None, drink=None)),
        ]:
            self.assertNotEqual(spoiled(fn), [], 'проверка menu-media.json пропустила: %s' % why)


class TestAppMediaHidden(unittest.TestCase):
    def test_no_links_from_site(self):
        files = list(site_files())
        for must in ('index.html', 'sitemap.xml', 'llms.txt', 'tools/seo_jsonld.py'):
            self.assertIn(must, files)
        for addr in ('/media/app/v2/latte.mp4', '/media/app/v3/latte.mp4', '/media/app/v3/latte-poster.jpg', 'media/app/v3/manifest.json',
                     '/media/app/v4/latte.mp4', '/media/app/v4/latte-poster.jpg', 'media/app/v4/manifest.json',
                     '/media/app/v5/latte.mp4', '/media/app/v5/latte-poster.jpg',
                     '/media/app/v7/kapuchino.mp4', '/media/app/v7/kapuchino-poster.jpg',
                     '/media/app/v8/kapuchino.mp4', '/media/app/v8/kapuchino-poster.jpg',
                     '/media/app/v9/kapuchino.mp4', '/media/app/v9/kapuchino-poster.jpg',
                     MM_BASE + 'v4/glavnaya.mp4', MM_BASE + MENU_MEDIA, '/media/app/menu-media.json'):
            self.assertRegex(addr, REF, 'шаблон REF должен ловить и подпапки v2/–v5/, и menu-media.json')
        # сам menu-media.json называет base …/media/app/ — он лежит в media/ (SKIP_DIRS), страницей сайта не считается
        self.assertNotIn(os.path.join('media', 'app', MENU_MEDIA), files)
        for p in files:
            self.assertNotRegex(read(p), REF, '%s ссылается на media/app/ (сток Mixkit — только прямые адреса)' % p)

    def test_not_on_page_videos(self):
        # правило test_perf «имя .mp4 с хэшем» проверяет <source> страницы — наших файлов там нет, правило не задеваем
        for p in ('index.html', 'kk/index.html', 'en/index.html'):
            for src in re.findall(r'<source[^>]*\bsrc="([^"]+\.mp4)"', read(p)):
                self.assertNotIn('media/app', src, p)

    def test_service_worker_skips_app_media(self):
        src = read('sw.js')
        handler = src[src.index("self.addEventListener('fetch'"):]
        m = re.search(r"if \(url\.pathname\.indexOf\('/media/app/'\) === 0\) return;", handler)
        self.assertIsNotNone(m, 'sw.js: в обработчике fetch нет выхода для путей /media/app/')
        self.assertLess(m.start(), handler.index('respondWith'), 'выход для /media/app/ — до любого respondWith')
        precache = src[src.index('var PRECACHE'):src.index('];', src.index('var PRECACHE'))]
        self.assertNotIn('media/app', precache, 'media/app/ не в PRECACHE')
        # v2, v3, v4 — подпапки: выход по префиксу '/media/app/' (indexOf === 0) покрывает и их, вместе с обложками .jpg и
        # manifest.json (без него SW взял бы .jpg в кэш, а .json — «сначала сеть»), и menu-media.json в корне;
        # поведение в node — test_perf, app_v2_*, app_v3_*, app_v4_*, app_v5_*, app_v7_*, app_v8_*, app_v9_*, app_menu_media
        self.assertNotRegex(src, r'media/app/v\d', 'sw.js: для v2/, v3/, v4/ отдельных правил не нужно')

    def test_documented(self):
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('mixkit.co/license', doc)
        for f in FILES:
            self.assertIn('`/media/app/%s`' % f, doc, 'адрес %s не описан в docs/COORDINATION.md' % f)
        for f in FILES_V2:
            self.assertIn('`/media/app/v2/%s`' % f, doc, 'адрес v2/%s не описан в docs/COORDINATION.md' % f)
        self.assertIn('latte.mp4', doc)
        self.assertIn('права не проверены', doc, 'latte.mp4 v2 — пометка «права не проверены»')

    def test_documented_menu_media(self):
        doc = read('docs', 'COORDINATION.md')
        sec = doc[doc.index('### Список медиа меню'):doc.index('## Журнал приёмки')]
        self.assertIn('`%s%s`' % (MM_BASE, MENU_MEDIA), sec, 'постоянный адрес menu-media.json не описан')
        self.assertIn('check.py', sec)
        self.assertIn('под тем же именем никогда не перезаписывается', sec, 'правило «не перезаписывать под тем же именем» не описано')
        self.assertIn('Polish', sec, 'Cloudflare Polish для /media/app/* — решение владельца, отметка в docs')

    def check_documented(self, ver, files, posters, licenses):
        # таблица папки — одна строка на файл: адрес, лицензия (обложка — как у её ролика), заметка
        doc = read('docs', 'COORDINATION.md')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/%s/([^`]+)` \|' % ver, line)
            if m:
                self.assertNotIn(m.group(1), rows, '%s/%s описан в таблице дважды' % (ver, m.group(1)))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(files + posters + ['manifest.json']), 'таблица %s: по строке на каждый файл папки' % ver)
        for f, lic in licenses.items():
            for name in (f, f[:-4] + '-poster.jpg'):
                self.assertIn(DOC_LICENSE[lic], rows[name], '%s/%s: в таблице не та лицензия (нужна %s)' % (ver, name, DOC_LICENSE[lic]))
        for url in LICENSE_URL.values():
            self.assertIn(url, doc)

    def test_documented_v3(self):
        self.check_documented('v3', FILES_V3, POSTERS_V3, LICENSE_V3)

    def test_documented_v4(self):
        self.check_documented('v4', FILES_V4, POSTERS_V4, LICENSE_V4)
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v4 — `/media/app/v4/` (09.11.2026)', doc, 'подраздел v4 в docs/COORDINATION.md')
        self.assertIn('слишком сжатые, пиксельные', doc, 'причина v4 — слова владельца о v3')

    def test_documented_v5(self):
        # таблица v5 — по строке на файл; лицензия одна: свои ролики владельца (не сток), manifest.json нет
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v5 — `/media/app/v5/` (25.11.2026)', doc, 'подраздел v5 в docs/COORDINATION.md')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v5/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v5/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V5 + POSTERS_V5), 'таблица v5: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('свой ролик владельца', line, 'v5/%s: в таблице нет отметки «свой ролик владельца»' % name)

    def test_documented_v7(self):
        # таблица v7 — по строке на файл; ролики ИИ по заказу владельца (не сток), manifest.json нет
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v7 — `/media/app/v7/` (30.11.2026)', doc, 'подраздел v7 в docs/COORDINATION.md')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v7/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v7/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V7 + POSTERS_V7), 'таблица v7: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('свой ролик владельца', line, 'v7/%s: в таблице нет отметки «свой ролик владельца»' % name)

    def test_documented_v8(self):
        # таблица v8 — по строке на файл, как у v7; плюс параметры сжатия и предел
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v8 — `/media/app/v8/` (30.11.2026)', doc, 'подраздел v8 в docs/COORDINATION.md')
        sec = doc[doc.index('### v8 — `/media/app/v8/`'):]
        self.assertIn('CRF 20', sec, 'v8: параметры сжатия не описаны')
        self.assertIn('10 МБ', sec, 'v8: предел веса ролика (10 МБ) не описан')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v8/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v8/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V8 + POSTERS_V8), 'таблица v8: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('свой ролик владельца', line, 'v8/%s: в таблице нет отметки «свой ролик владельца»' % name)

    def test_documented_v9(self):
        # таблица v9 — по строке на файл, как у v8; плюс зерно, параметры сжатия и предел
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v9 — `/media/app/v9/` (30.11.2026)', doc, 'подраздел v9 в docs/COORDINATION.md')
        sec = doc[doc.index('### v9 — `/media/app/v9/`'):]
        self.assertIn('noise=c0s=10:c0f=t+u', sec, 'v9: фильтр зерна не описан')
        self.assertIn('CRF 20', sec, 'v9: параметры сжатия не описаны')
        self.assertIn('15 МБ', sec, 'v9: предел веса ролика (15 МБ) не описан')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v9/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v9/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V9 + POSTERS_V9), 'таблица v9: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('свой ролик владельца', line, 'v9/%s: в таблице нет отметки «свой ролик владельца»' % name)


if __name__ == '__main__':
    unittest.main()
