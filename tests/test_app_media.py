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
v7, v8 (30.11.2026): промежуточные версии тех же 25 роликов напитков (CRF 25 и CRF 20, без зерна) — удалены
30.11.2026 с «да» владельца: список ушёл на v9, папки не нужны; история и таблицы — docs/COORDINATION.md. Папки v6/ не было.
v9 (30.11.2026): те же 25 роликов из тех же мастер-копий + плёночное зерно (владелец: «добавим плёночное зерно, сила 9.9») —
ffmpeg noise=c0s=10:c0f=t+u (временное равномерное зерно по яркости), H.264 High CRF 20 preset slow, все кадры 48 к/с, без
звука, faststart. Своя папка /media/app/v9/. Обложки без зерна — копии v8, кроме капучино (новый мастер «рука ставит чашку,
держа за блюдце» — новая обложка). Свой предел MAX_BYTES_V9 = 15 МБ на ролик (владелец согласен на тяжёлые); v1–v8 не трогаем.
v10 (01.12.2026): те же 25 роликов в 2K — 1440×2560, 48 к/с, то же зерно и CRF 20 (мастер-копии дизайна video-v7/2k48/), плюс
3 новых напитка (marshmallow-flame, matcha-smores, hodzicha-vanil-kardamon — в iiko их ещё нет, названия в списке временные).
Своя папка /media/app/v10/, 28 роликов + 28 обложек 1440×2560 (последний кадр мастера, без зерна) + обложка
amerikano-poster.jpg 1080×1920 (последний кадр v5/amerikano.mp4 — обложка v5 была слишком крупным планом). Свой предел
MAX_BYTES_V10 = 20 МБ на ролик (2K тяжелее: до 19,43 МБ); MM_MAX и check.py дизайна — тот же предел. v1–v9 не трогаем.
v11 (07.12.2026, задача ai-pometka-0712 kofe-app): все фото и ролики меню сделаны ИИ (решение владельца 07.12; закон РК
«Об ИИ», ст. 21 — машиночитаемая пометка). В /media/app/v11/ — 33 ролика и 33 обложки из списка (v5/ и v10/) с меткой XMP
Iptc4xmpExt:DigitalSourceType = trainedAlgorithmicMedia (tools/xmp_ai.py, без перекодирования: JPEG — сегмент APP1, MP4 —
блок uuid XMP в конце файла, байты исходника — целиком в начале); в menu-media.json у записей — «ai»: true (по нему
приложение ставит видимую пометку «AI»). Предел — как у v10. v1–v10 не трогаем.
v12 (07.12.2026, задача kadry-0712 kofe-app): 26 фото *-poster.jpg 1440×2560 новых позиций (чаи, сезонное, десерты) —
★-кадры дизайна (ИИ, Gemini) с той же XMP-меткой; роликов пока нет, в menu-media.json — записи «только фото» с «ai»: true.
Фото ≤ ~500 КБ. v1–v11 не трогаем.
menu-media.json (06.11.2026, задача M3 kofe-app «медиа приложения без iiko»): список «позиция меню → фото / ролик» в корне
/media/app/, байт в байт из ~/kofe-design-export/media/menu-media/. Адрес постоянный, содержимое меняется — его будет читать
сервер kofe-app. Формат 1 проверяется здесь своим кодом (как check.py «дизайна», он лежит вне репозитория и из тестов не
вызывается), плюс каждый упомянутый файл лежит в media/app/ — офлайн-аналог check.py --online.
Правило kofe-app 06.11: медиафайлы (*.mp4, *.jpg) в /media/app/ под тем же именем не перезаписываются — новая версия
получает новое имя или папку v4/ (иначе телефоны и Cloudflare показывают старое). Сторож — PINNED (sha256 каждого файла).
JSON (menu-media.json, v3/manifest.json) не закрепляем: адрес постоянный, содержимое меняется.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import collections, hashlib, json, os, re, struct, sys, unittest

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
V9 = os.path.join(APP, 'v9')
FILES_V9 = ['ays-amerikano.mp4', 'ays-kapuchino-v1.mp4', 'ays-kapuchino-v2.mp4', 'ays-klubnichnyi-kapuchino-v1-oblet.mp4',
            'ays-klubnichnyi-kapuchino-v2-sifon.mp4', 'ays-latte.mp4', 'ays-matcha-malina-tonik.mp4', 'bambl-kofe.mp4',
            'batch-bryu.mp4', 'espresso-tonik.mp4', 'flat-uayt.mp4', 'frappuchino.mp4', 'ginger-tonik.mp4', 'ice-cream-cola.mp4',
            'kapuchino.mp4', 'kiwi-tonik.mp4', 'kold-bryu.mp4', 'latte-pechenye.mp4', 'matcha-latte-400.mp4', 'matcha-plombir.mp4',
            'mokkachino.mp4', 'purover-v60.mp4', 'raf-klassicheskii.mp4', 'raf-medovyi.mp4', 'raf-solenaya-karamel.mp4']
# 25 роликов с плёночным зерном (noise=c0s=10:c0f=t+u), CRF 20; у айс капучино и айс клубничного — по два варианта
POSTERS_V9 = [f[:-4] + '-poster.jpg' for f in FILES_V9]
MAX_BYTES_V9 = 15_000_000        # байт: ролик v9 до ~15 МБ (зерно тяжёлое, владелец согласен 30.11; сейчас 5,86–11,72 МБ)
V10 = os.path.join(APP, 'v10')
FILES_V10 = sorted(FILES_V9 + ['hodzicha-vanil-kardamon.mp4', 'marshmallow-flame.mp4', 'matcha-smores.mp4'])
# 28 роликов 2K (1440×2560, 48 к/с, зерно, CRF 20): 25 имён v9 + 3 новых напитка (01.12; в iiko их ещё нет)
# 29 обложек: 28 к роликам v10 + amerikano-poster.jpg (последний кадр v5/amerikano.mp4, 1080×1920, 01.12)
POSTERS_V10 = sorted([f[:-4] + '-poster.jpg' for f in FILES_V10] + ['amerikano-poster.jpg'])
MAX_BYTES_V10 = 20_000_000       # байт: ролик v10 (2K) до ~20 МБ (решение 01.12; сейчас 11,29–19,43 МБ)
V11 = os.path.join(APP, 'v11')
# 33 ролика и 33 обложки из списка (07.12) — копии v5/ и v10/ с XMP «создано ИИ» (tools/xmp_ai.py)
FILES_V11 = ['amerikano.mp4', 'ays-amerikano.mp4', 'ays-kapuchino-v2.mp4', 'ays-klubnichnyi-kapuchino-v2-sifon.mp4', 'ays-latte.mp4',
             'ays-matcha-malina-tonik.mp4', 'bambl-kofe.mp4', 'batch-bryu.mp4', 'doppio.mp4', 'espresso-tonik.mp4',
             'espresso.mp4', 'flat-uayt.mp4', 'frappuchino.mp4', 'ginger-tonik.mp4', 'hodzicha-vanil-kardamon.mp4',
             'ice-cream-cola.mp4', 'kapuchino.mp4', 'kiwi-tonik.mp4', 'kofeinyi-glintvein.mp4', 'kold-bryu.mp4',
             'latte-pechenye.mp4', 'latte-steklo.mp4', 'marshmallow-flame.mp4', 'matcha-latte-400.mp4', 'matcha-plombir.mp4',
             'matcha-smores.mp4', 'mokkachino.mp4', 'neizvestnyi.mp4', 'purover-v60.mp4', 'raf-klassicheskii.mp4',
             'raf-medovyi.mp4', 'raf-solenaya-karamel.mp4', 'speshl.mp4']
POSTERS_V11 = [f[:-4] + '-poster.jpg' for f in FILES_V11]
V12 = os.path.join(APP, 'v12')
# 26 фото новых позиций (07.12, kadry-0712): ★-кадры дизайна с XMP «создано ИИ»; роликов пока нет
# + kapuchino-c (14.12, владелец выбрал вариант C: капучино без ролика, новое фото вместо v11/kapuchino-poster.jpg)
V12_NAMES = ['chai-ananas-marakuiya-apelsin', 'chai-assam', 'chai-grusha-myata', 'chai-imbir-citrus-med',
             'chai-malina-rozmarin-limon', 'chai-marokkanskii', 'chai-molochnyi-ulun', 'chai-oblepikha-med-apelsin',
             'chai-po-kazakhski', 'chai-tashkentskii', 'chai-zhasmin', 'chizkeik-po-kazakhski', 'fistashka-malina',
             'glintvein-apelsin-oblepikha', 'glintvein-vishnevyi', 'glintvein-yablochnyi', 'goryachii-shokolad',
             'ispanskii-chizkeik', 'kapuchino-c', 'kartoshka', 'maffin', 'medovik', 'merengovyi-rulet', 'molochnaya-devochka',
             'napoleon', 'sinnabon-klassicheskii', 'snikers']
POSTERS_V12 = [n + '-poster.jpg' for n in V12_NAMES]
V13 = os.path.join(APP, 'v13')   # 92 фото блюд кухни (15.12, kuhnya-foto-1512): имена файлов — слаги блюд; состав — по menu-media.json
# owner 16.12: the two porridge photos were swapped. The list names «…-2.jpg» copies under the right dish names; swap pinned
# in test_v13_porridge_swap. owner 17.12 («старое да убери»): the two retired originals are deleted — nothing names them (the
# app reads only menu-media.json; kofe-app code has no link to them).
V13_RETIRED = []
MENU_MEDIA = 'menu-media.json'   # список медиа меню (06.11.2026), адрес https://tap.delcappuccino.kz/media/app/menu-media.json
ROOT_LIST = FILES + [MENU_MEDIA, 'v2', 'v3', 'v4', 'v5', 'v9', 'v10', 'v11', 'v12', 'v13', 'v15']   # состав корня media/app/ (новая папка — дописать сюда)
# формат 1 menu-media.json — те же правила, что в check.py «дизайна» (~/kofe-design-export/media/menu-media/check.py)
MM_BASE = 'https://tap.delcappuccino.kz/media/app/'
MM_PATH = re.compile(r'^[a-z0-9][a-z0-9/_-]*\.(mp4|jpg)$')    # относительный путь латиницей, без «..», без пробелов
MM_MAX = {'mp4': MAX_BYTES_V10, 'jpg': 500_000}                # байт, как в check.py (с 01.12, под v10 2K): ролик до ~20 МБ, фото до ~500 КБ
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
    'v10/amerikano-poster.jpg': 'a419e69cbc3625f9',
    'v10/ays-amerikano.mp4': '7a2a244fc7f7574b',
    'v10/ays-amerikano-poster.jpg': 'e42a3274e79ea4ed',
    'v10/ays-kapuchino-v1.mp4': '53d7f15e28236f05',
    'v10/ays-kapuchino-v1-poster.jpg': 'a8af83232f062c9e',
    'v10/ays-kapuchino-v2.mp4': '341fab55c0bed98f',
    'v10/ays-kapuchino-v2-poster.jpg': '4ee7c5c2cc4991c6',
    'v10/ays-klubnichnyi-kapuchino-v1-oblet.mp4': 'a261dddcb32c1ba8',
    'v10/ays-klubnichnyi-kapuchino-v1-oblet-poster.jpg': 'fcd78b0a749d524f',
    'v10/ays-klubnichnyi-kapuchino-v2-sifon.mp4': '92ba9765f08f6d4d',
    'v10/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg': '54ebfce1609a4ce4',
    'v10/ays-latte.mp4': '10ca26c6294a1753',
    'v10/ays-latte-poster.jpg': '47336d18d3949429',
    'v10/ays-matcha-malina-tonik.mp4': '73487a89367c4d72',
    'v10/ays-matcha-malina-tonik-poster.jpg': '452730d1962f9324',
    'v10/bambl-kofe.mp4': 'e67d1cf540ce81e1',
    'v10/bambl-kofe-poster.jpg': 'f0f99bb8171851ce',
    'v10/batch-bryu.mp4': '90815b574da1910d',
    'v10/batch-bryu-poster.jpg': '1de7471b928958e1',
    'v10/espresso-tonik.mp4': '9453c0bce2c528f1',
    'v10/espresso-tonik-poster.jpg': 'b241d2b415193784',
    'v10/flat-uayt.mp4': 'b448d899920aec4e',
    'v10/flat-uayt-poster.jpg': 'c6a2ff8bfa83d771',
    'v10/frappuchino.mp4': '4248a81f42817150',
    'v10/frappuchino-poster.jpg': '597c825bbcd6f716',
    'v10/ginger-tonik.mp4': 'a2e30b1fa821fece',
    'v10/ginger-tonik-poster.jpg': '92a8aaf6a369cd98',
    'v10/hodzicha-vanil-kardamon.mp4': '724dfe534bd00384',
    'v10/hodzicha-vanil-kardamon-poster.jpg': 'e540a3dbf1eed1ca',
    'v10/ice-cream-cola.mp4': 'f87220b91ee8671d',
    'v10/ice-cream-cola-poster.jpg': 'c932d3f3ba6ba3fa',
    'v10/kapuchino.mp4': '0fde211c895614a2',
    'v10/kapuchino-poster.jpg': '00711ced015b181a',
    'v10/kiwi-tonik.mp4': '0d870491d45a5af6',
    'v10/kiwi-tonik-poster.jpg': 'e315fd9267de69f4',
    'v10/kold-bryu.mp4': '9cdb0d485ae4a274',
    'v10/kold-bryu-poster.jpg': 'd6d7c1fa567dbc90',
    'v10/latte-pechenye.mp4': '07feed58d0ed1a1c',
    'v10/latte-pechenye-poster.jpg': '97f69ffedc537638',
    'v10/marshmallow-flame.mp4': '8a1a533d938beedc',
    'v10/marshmallow-flame-poster.jpg': 'c5afef321cc939a2',
    'v10/matcha-latte-400.mp4': '988405bcc67ec98a',
    'v10/matcha-latte-400-poster.jpg': '46d47fe28ad3b687',
    'v10/matcha-plombir.mp4': '89219035de45ce8e',
    'v10/matcha-plombir-poster.jpg': 'cd2d6b5821dee7a4',
    'v10/matcha-smores.mp4': 'd2fe11b6cde778ec',
    'v10/matcha-smores-poster.jpg': '02931e8e9ac4c539',
    'v10/mokkachino.mp4': '0f6275629efab527',
    'v10/mokkachino-poster.jpg': '6819f9086e34340a',
    'v10/purover-v60.mp4': '4311b8d098322b30',
    'v10/purover-v60-poster.jpg': 'edcde890b58c2bc9',
    'v10/raf-klassicheskii.mp4': 'c2e5235b228cc6ea',
    'v10/raf-klassicheskii-poster.jpg': 'a16407ed25a043d8',
    'v10/raf-medovyi.mp4': '4308f2a546c8743e',
    'v10/raf-medovyi-poster.jpg': 'cb86ae3d09505d43',
    'v10/raf-solenaya-karamel.mp4': 'cbdefc71043c0c32',
    'v10/raf-solenaya-karamel-poster.jpg': '13b5a13b04f41d32',
    'v11/amerikano-poster.jpg': '506ff819c0ae99eb',
    'v11/amerikano.mp4': '32a682c5dbd46e4c',
    'v11/ays-amerikano-poster.jpg': 'd067642639cbf863',
    'v11/ays-amerikano.mp4': '3f9e80eb1216136d',
    'v11/ays-kapuchino-v2-poster.jpg': 'e41800d6981bdde0',
    'v11/ays-kapuchino-v2.mp4': 'b4b2bc5103d5fbfa',
    'v11/ays-klubnichnyi-kapuchino-v2-sifon-poster.jpg': 'd5a2a291d84243ab',
    'v11/ays-klubnichnyi-kapuchino-v2-sifon.mp4': '8b5be61305c22dca',
    'v11/ays-latte-poster.jpg': 'b6a9194c8789779b',
    'v11/ays-latte.mp4': '18bc07669e0992b7',
    'v11/ays-matcha-malina-tonik-poster.jpg': '8360b2165b1c2f8b',
    'v11/ays-matcha-malina-tonik.mp4': '72e76e0621348b41',
    'v11/bambl-kofe-poster.jpg': '02fe08d4b36ba9b5',
    'v11/bambl-kofe.mp4': '3804cad365f3c273',
    'v11/batch-bryu-poster.jpg': '732c1f7c00861b7e',
    'v11/batch-bryu.mp4': '0d2e728dc2cb5376',
    'v11/doppio-poster.jpg': '97264a7f534f7d7e',
    'v11/doppio.mp4': '5c53be09ec4eff30',
    'v11/espresso-poster.jpg': '84c19109de8f81bc',
    'v11/espresso-tonik-poster.jpg': '944458709f1c3568',
    'v11/espresso-tonik.mp4': 'dc66c5fbabe81e86',
    'v11/espresso.mp4': 'b81c75427755b1df',
    'v11/flat-uayt-poster.jpg': '676af44d32b9cddb',
    'v11/flat-uayt.mp4': 'beec9209f8e76ab3',
    'v11/frappuchino-poster.jpg': '639b6e7b349557f1',
    'v11/frappuchino.mp4': '0c1f640598d9c00c',
    'v11/ginger-tonik-poster.jpg': 'b74181e002152b50',
    'v11/ginger-tonik.mp4': 'ec13f143b15a1a98',
    'v11/hodzicha-vanil-kardamon-poster.jpg': '3aaee8f58220d892',
    'v11/hodzicha-vanil-kardamon.mp4': 'b9582dc15e77ef9f',
    'v11/ice-cream-cola-poster.jpg': '24e7f722f267dbe5',
    'v11/ice-cream-cola.mp4': '838f5593e1d7cbfa',
    'v11/kapuchino-poster.jpg': 'b53880db684fea40',
    'v11/kapuchino.mp4': '81e5d538a879e9b8',
    'v11/kiwi-tonik-poster.jpg': '8c62da2b4b07cf2c',
    'v11/kiwi-tonik.mp4': 'e5aebcfba6dacde6',
    'v11/kofeinyi-glintvein-poster.jpg': 'b85b80bc63beccfc',
    'v11/kofeinyi-glintvein.mp4': '9a2c90bb8be9fdc2',
    'v11/kold-bryu-poster.jpg': '68ddfeb55dca3363',
    'v11/kold-bryu.mp4': '773d880e8a669d4c',
    'v11/latte-pechenye-poster.jpg': '0c75d50134aeb18b',
    'v11/latte-pechenye.mp4': 'cdfd657cbcae0c41',
    'v11/latte-steklo-poster.jpg': '8058cc27e4f45911',
    'v11/latte-steklo.mp4': '601b707ab817d2a0',
    'v11/marshmallow-flame-poster.jpg': '6883b0ad98c101e0',
    'v11/marshmallow-flame.mp4': '301f4cc674b9bbed',
    'v11/matcha-latte-400-poster.jpg': '0d31f391a2569d0c',
    'v11/matcha-latte-400.mp4': 'c8c0bd33e0f71f34',
    'v11/matcha-plombir-poster.jpg': '0413de2c82593ef6',
    'v11/matcha-plombir.mp4': 'e9c0bb33fa8ff24f',
    'v11/matcha-smores-poster.jpg': '448de173b84f9c59',
    'v11/matcha-smores.mp4': '52c83a71506ba626',
    'v11/mokkachino-poster.jpg': '0c839adb7186dbdd',
    'v11/mokkachino.mp4': '462f344390310f28',
    'v11/neizvestnyi-poster.jpg': '1086a445e690abe1',
    'v11/neizvestnyi.mp4': 'ddbda38011afbbce',
    'v11/purover-v60-poster.jpg': 'aa13e3e0036f6b8c',
    'v11/purover-v60.mp4': '695ef62ecbe529c5',
    'v11/raf-klassicheskii-poster.jpg': '2770c2a79a186bf2',
    'v11/raf-klassicheskii.mp4': 'fb4d2dc93e77f570',
    'v11/raf-medovyi-poster.jpg': 'e0c06fd940b8e632',
    'v11/raf-medovyi.mp4': '28e31fb6fe408c82',
    'v11/raf-solenaya-karamel-poster.jpg': 'bf73ca5ef2a8f9d8',
    'v11/raf-solenaya-karamel.mp4': '533675cdf2d942a7',
    'v11/speshl-poster.jpg': '456bdad755a1a4f3',
    'v11/speshl.mp4': '722978c5e0b3d273',
    'v12/chai-ananas-marakuiya-apelsin-poster.jpg': 'a7b916d61a5e6c8c',
    'v12/chai-assam-poster.jpg': '2c83eef91313679d',
    'v12/chai-grusha-myata-poster.jpg': '523203f1888ada35',
    'v12/chai-imbir-citrus-med-poster.jpg': '03af3127bdcd9812',
    'v12/chai-malina-rozmarin-limon-poster.jpg': '371e67052b0e88bd',
    'v12/chai-marokkanskii-poster.jpg': '869a785e6d1b5e9d',
    'v12/chai-molochnyi-ulun-poster.jpg': '09b4f8e205578a86',
    'v12/chai-oblepikha-med-apelsin-poster.jpg': 'df4b5b2bc8ba08f8',
    'v12/chai-po-kazakhski-poster.jpg': 'bed1d3ebd15cb17c',
    'v12/chai-tashkentskii-poster.jpg': 'b30b4e6cad31e30d',
    'v12/chai-zhasmin-poster.jpg': '29f4833ebf7e592d',
    'v12/chizkeik-po-kazakhski-poster.jpg': '2b6f3cf65f996c04',
    'v12/fistashka-malina-poster.jpg': '8a83f4194cac93ac',
    'v12/glintvein-apelsin-oblepikha-poster.jpg': '536d693015d11155',
    'v12/glintvein-vishnevyi-poster.jpg': '69b99a5fce241451',
    'v12/glintvein-yablochnyi-poster.jpg': 'ec3e9946d1fd2421',
    'v12/goryachii-shokolad-poster.jpg': '7a6e365b726a879c',
    'v12/ispanskii-chizkeik-poster.jpg': '239d60e50d33ba6c',
    'v12/kartoshka-poster.jpg': 'a7d459bb55c6e911',
    'v12/maffin-poster.jpg': 'ffa60a0b4c9bc533',
    'v12/kapuchino-c-poster.jpg': '13e0e69b0727774a',
    'v12/medovik-poster.jpg': '0e50324a58e9de4d',
    'v12/merengovyi-rulet-poster.jpg': '0905d1b49f2f7060',
    'v12/molochnaya-devochka-poster.jpg': 'd20baea2f2b9cf3e',
    'v12/napoleon-poster.jpg': 'a2ddeb1ae5f8a077',
    'v12/sinnabon-klassicheskii-poster.jpg': '3f4b422445c18918',
    'v12/snikers-poster.jpg': '8abb1fb3ba2bbd98',
    'v13/alfredo-s-kuricej-i-gribami.jpg': 'bb073993a34e2a18',
    'v13/almatinskij-zavtrak.jpg': '8aaac85e757a2f6f',
    'v13/anglijskij-zavtrak.jpg': '434a2e8eff7e4868',
    'v13/baget.jpg': '6bda44b8794c11d8',
    'v13/belgijskie-vafli.jpg': '58fe3fd7b8959961',
    'v13/bliny-s-bananom-i-s-shokoladom.jpg': '51f71e4915b00521',
    'v13/bliny-so-smetanoj-i-medom.jpg': '937b1a9d85c99893',
    'v13/boloneze.jpg': 'fd9b8fd1aecb1f8c',
    'v13/borsch-s-govyadinoj-i-borodinskim-hlebom.jpg': 'edee8065062de0e8',
    'v13/boul-s-krevetkami.jpg': '916d6560a737e41e',
    'v13/boul-s-kuricej.jpg': '2527bcb2a3e90c78',
    'v13/boul-s-semgoj.jpg': 'b6c8bec4087701a7',
    'v13/burger-briosh-s-kurinoj-kotletoj-i-omletom.jpg': '9e1ff687021655e2',
    'v13/burger-klassicheskij-s-kartofelem-fri.jpg': '38c5fa084756033f',
    'v13/burger-s-tomlenoj-govyadinoj.jpg': 'd210a4a6b84f4f51',
    'v13/cezar-s-kurinym-shnicelem.jpg': '7878eb3135f9dcad',
    'v13/cezar.jpg': '710afb29e9d17936',
    'v13/chebureki-s-farshem.jpg': 'c89f8ea30278f090',
    'v13/chechevichnyj-krem-sup.jpg': '5d594056a821f86b',
    'v13/chesnochnyj-hleb.jpg': '79294d1cd625ddfa',
    'v13/chetyre-sezona.jpg': '2bcdd724f576da99',
    'v13/chuchvara-pelmeni-s-govyadinoj.jpg': 'bc944e2c7d815c9b',
    'v13/datskij-zavtrak.jpg': '5267a44e661d43ce',
    'v13/derevenskij-zavtrak.jpg': 'e14fd440c5508c37',
    'v13/dzadziki.jpg': 'ff4c65490d7f3ba4',
    'v13/farfalle-s-lososem.jpg': '3facc5ec6fe68a77',
    'v13/farfalle-s-tomlenoj-govyadinoj.jpg': '246076bf2122998e',
    'v13/gorchichnyj.jpg': '285a3e605b1d4e7e',
    'v13/govyadina-s-ovoschami.jpg': 'f9bfb5599cdd93ce',
    'v13/govyazhij-shnicel.jpg': 'e9cb68ad5353f0a0',
    'v13/grecheskij-salat.jpg': '945ad1bf684529de',
    'v13/hashbraun-so-smetanoj.jpg': 'e57e1269b288096f',
    'v13/hlebnaya-korzina.jpg': 'f54ceb9a2aa65fa5',
    'v13/kartofel-fri.jpg': 'f3dcf434e9ae7d85',
    'v13/kartofelnoe-pyure.jpg': '879da667ad8e85a1',
    'v13/kartofelnye-dolki.jpg': '973c7301215b1cb5',
    'v13/kartofelnye-draniki-s-lososem-i-sousom-gollandez.jpg': '5724be305c3a10ec',
    'v13/kasha-ovsyanaya-s-granoloj-i-persikom-2.jpg': 'b723727d682365b9',   # owner 16.12: porridge photos swapped
    'v13/kasha-risovaya-s-granoloj-i-bananom-2.jpg': '9d996445d161ffe1',
    'v13/kesadilya-s-kuricej.jpg': 'd1b98ced54a986eb',
    'v13/ketchup.jpg': 'c796e4cfaf610df5',
    'v13/klab-sendvich-s-kuricej-i-kartofelem-fri.jpg': '56605365a3505385',
    'v13/kotlety-govyazhi-po-domashnemu-s-pyure.jpg': '4a23da2f1a50f6f0',
    'v13/kotlety-pozharskie.jpg': '2a61ff9d3ca08d7b',
    'v13/krok-madam-s-kopchenoj-indejkoj.jpg': '20ad52d08ea31840',
    'v13/kruassan-spajsi-s-krevetkami-i-skremblom.jpg': '37434ed9211372d8',
    'v13/kurica-karri-s-risom-i-lepeshkoj.jpg': 'e1ff995a5b14c2f5',
    'v13/kurica-po-tajski-s-risom.jpg': 'd690080173704d99',
    'v13/kurica-teriyaki-s-risom.jpg': '339f6b539184da7e',
    'v13/kurinoe-file-so-shpinatom-v-slivochnom-souse.jpg': '9bb7d7bdf0cd9e63',
    'v13/kurinyj-rulet-s-mocarelloj-i-risom-v-souse-teriyaki.jpg': '97359e2758bb1434',
    'v13/kurochka-v-slivochnom-souse-s-gribami-i-risom.jpg': 'dfbb9b775946fa40',
    'v13/lepeshka-s-pyure-i-syrom.jpg': '847277c4bf97630e',
    'v13/lyulya-iz-govyadiny-s-salatom-i-pitoj.jpg': 'd364b39fc2f7df3f',
    'v13/manty-s-rublenoj-govyadinoj-i-tykvoj.jpg': '8802c95effacb5c3',
    'v13/margarita.jpg': 'a523f58fc4f172c3',
    'v13/miks-gril-na-5-6-person.jpg': '4736ffc2c66d3c56',
    'v13/mini-pankejki.jpg': '282405807da977ef',
    'v13/myasnoj-set.jpg': '59f036ae6d9a9b57',
    'v13/naggetsy.jpg': '0a61a4f8ddc26b0f',
    'v13/ovoschi-na-grile.jpg': 'e61c490d7a8e6337',
    'v13/pasta-s-krevetkami.jpg': '6478bd024dd30c28',
    'v13/pepperoni.jpg': '90807d3bd2b5037b',
    'v13/ramen-slivochnyj.jpg': '36995698f860b7b3',
    'v13/ribaj-na-kosti.jpg': 'b9db4b364cc27974',
    'v13/ris.jpg': '883216eedf8193a4',
    'v13/s-kuricej-i-gribami.jpg': '967a9d6c6348b408',
    'v13/salat-s-cyplenkom-gril.jpg': 'acfb352d66e5b237',
    'v13/salat-s-zapechennoj-semgoj-v-souse-teriyaki.jpg': 'b295172a82764bea',
    'v13/salat-so-stejkom.jpg': '06e6643742069aa7',
    'v13/sendvich-s-kurinym-shnicelem.jpg': '0c93aa0b46b0c4c1',
    'v13/shakshuka-s-tartinom.jpg': '497d9e6b15eb6f5f',
    'v13/shashlychki-iz-govyadiny-s-pitoj.jpg': '59550054c84bb149',
    'v13/shriracha.jpg': '1c223ec7ebe4c101',
    'v13/spagetti-boloneze.jpg': '88d8e2f0246df5d9',
    'v13/stejk-lososya-s-molodym-kartofelem.jpg': '640baf4f5342fb14',
    'v13/stejk-omlet.jpg': '90dd2ffeb97e5ab9',
    'v13/sup-lapsha-kurinaya.jpg': 'b129a5b673b96fae',
    'v13/sup-s-frikadelkami.jpg': '8bfb09fce346b8fd',
    'v13/sweet-chili.jpg': 'e78b1f7bf54797aa',
    'v13/syrnyj.jpg': '88c23a05385ad009',
    'v13/teplyj-salat-iz-baklazhana-s-sousom-assaj.jpg': 'a620d3eca4d3e054',
    'v13/ti-bon-stejk-s-molodym-kartofelem.jpg': '4fea7d2b36b20bba',
    'v13/tom-yam-s-krevetkami.jpg': '06ebb0aaad60761b',
    'v13/tom-yam-s-kuricej.jpg': '61e40bf17727845e',
    'v13/tomlenaya-govyadina-s-kartofelnym-pyure.jpg': '389a296db7db88b9',
    'v13/tomlenye-rebra.jpg': '7befd6ec9b7fa29a',
    'v13/tykvennyj-krem-sup.jpg': 'd395a4598288412e',
    'v13/vafli-iz-cukini-s-malosolnym-lososem.jpg': '90deebf5e1fbe3db',
    'v13/yaichnica-glazunya-s-sosiskami-i-sousom-relish.jpg': 'f3a59557bfb1bbb5',
    'v13/zavtrak-s-lososem.jpg': 'cb89d35eb8ef9d50',
    'v13/zharenyj-ris-s-hrustyaschej-kurochkoj.jpg': '0d597db53acb6a78',
    # v15 (18.12.2026, #114 app-foto-1812 of the app window): photos for dishes the app had none for — samsa one piece, vareniki;
    # the v15 syrniki photo was held back in the same PR (never live). Pinned after the merge: the bytes of a6d53e1
    'v15/samsa-s-govyadinoj.jpg': 'ed856b8865c43bba',
    'v15/samsa-s-kuricej.jpg': '40b3ae41d61c7222',
    'v15/vareniki.jpg': '90f246860a0002f3',
}
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import xmp_ai  # noqa: E402  — метка «создано ИИ» в файлах (v11)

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

    def ai(where, m):
        # «ai»: true — фото и ролик записи созданы ИИ (07.12); иначе поля нет
        if 'ai' in m and m['ai'] is not True:
            errors.append('%s.ai: только true (создано ИИ) или поля нет' % where)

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
        ai('home', home)
        if home.get('drink') is not None and not isinstance(home.get('drink'), str):
            errors.append('home.drink: название напитка строкой или null')
    default = doc.get('default')
    if default is not None:
        if not isinstance(default, dict):
            errors.append('default: объект или null')
        else:
            path('default.video', default.get('video'), 'mp4')
            dark('default', default.get('dark'))
            ai('default', default)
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
        ai('items «%s»' % name, m)
        extra = set(m) - {'photo', 'video', 'dark', 'ai'}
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

    def test_v10_present_and_small(self):
        self.assertEqual(sorted(os.listdir(V10)), sorted(FILES_V10 + POSTERS_V10),
                         'media/app/v10/: только 28 роликов и 29 обложек (без мастер-копий)')
        for f in FILES_V10:
            size = os.path.getsize(os.path.join(V10, f))
            self.assertGreater(size, 4 * 1024 * 1024, 'media/app/v10/%s подозрительно мал для CRF 20 1440×2560 с зерном' % f)
            self.assertLessEqual(size, MAX_BYTES_V10, 'media/app/v10/%s: %d байт > ~20 МБ' % (f, size))
        for f in POSTERS_V10:
            with open(os.path.join(V10, f), 'rb') as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b'\xff\xd8\xff'), 'media/app/v10/%s: не JPEG (нет сигнатуры FFD8)' % f)
            self.assertTrue(data.endswith(b'\xff\xd9'), 'media/app/v10/%s: JPEG обрезан (нет FFD9 в конце)' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v10/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v10/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v11_present_marked_ai(self):
        # v11 — копии файлов списка с XMP DigitalSourceType = trainedAlgorithmicMedia (машиночитаемая пометка ИИ, 07.12)
        self.assertEqual(sorted(os.listdir(V11)), sorted(FILES_V11 + POSTERS_V11), 'media/app/v11/: только 33 ролика и 33 обложки')
        for f in FILES_V11 + POSTERS_V11:
            with open(os.path.join(V11, f), 'rb') as fh:
                data = fh.read()
            self.assertEqual(xmp_ai.source_type(data), xmp_ai.SOURCE_TYPE, 'media/app/v11/%s: нет XMP-метки «создано ИИ»' % f)
            if f.endswith('.mp4'):
                self.assertGreater(len(data), 100 * 1024, 'media/app/v11/%s подозрительно мал' % f)
                self.assertLessEqual(len(data), MAX_BYTES_V10, 'media/app/v11/%s: %d байт > ~20 МБ' % (f, len(data)))
            else:
                self.assertTrue(data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'), 'media/app/v11/%s: не JPEG или обрезан' % f)
                self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v11/%s: %d байт > ~500 КБ' % (f, len(data)))

    def test_v12_present_marked_ai(self):
        # v12 — фото новых позиций (07.12): только обложки, у каждой XMP «создано ИИ», JPEG 1440×2560 до ~500 КБ
        self.assertEqual(sorted(os.listdir(V12)), sorted(POSTERS_V12), 'media/app/v12/: только 27 фото *-poster.jpg')
        for f in POSTERS_V12:
            with open(os.path.join(V12, f), 'rb') as fh:
                data = fh.read()
            self.assertEqual(xmp_ai.source_type(data), xmp_ai.SOURCE_TYPE, 'media/app/v12/%s: нет XMP-метки «создано ИИ»' % f)
            self.assertTrue(data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'), 'media/app/v12/%s: не JPEG или обрезан' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v12/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v12/%s: %d байт > ~500 КБ' % (f, len(data)))
            self.assertIn(struct.pack('>HH', 2560, 1440), data[:4096], 'media/app/v12/%s: не 1440×2560' % f)

    def test_v13_present_marked_ai(self):
        # v13 — фото блюд кухни (15.12): только JPEG 1440×2560 до ~500 КБ с XMP «создано ИИ»; файлы = записи списка с v13/
        with open(os.path.join(APP, MENU_MEDIA), encoding='utf-8') as fh:
            listed = sorted(m['photo'][len('v13/'):] for m in json.load(fh)['items'].values()
                            if m.get('photo', '').startswith('v13/'))
        self.assertEqual(sorted(os.listdir(V13)), sorted(listed + V13_RETIRED),
                         'media/app/v13/: ровно файлы, которые названы в menu-media.json, и выведенные из списка V13_RETIRED')
        self.assertFalse(set(listed) & set(V13_RETIRED), 'media/app/v13/: выведенный файл снова в списке')
        self.assertEqual(len(listed), 92, 'media/app/v13/: 92 фото блюд')
        for f in listed + V13_RETIRED:
            with open(os.path.join(V13, f), 'rb') as fh:
                data = fh.read()
            self.assertEqual(xmp_ai.source_type(data), xmp_ai.SOURCE_TYPE, 'media/app/v13/%s: нет XMP-метки «создано ИИ»' % f)
            self.assertTrue(data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'), 'media/app/v13/%s: не JPEG или обрезан' % f)
            self.assertGreater(len(data), 10 * 1024, 'media/app/v13/%s подозрительно мала' % f)
            self.assertLessEqual(len(data), MAX_POSTER_V4, 'media/app/v13/%s: %d байт > ~500 КБ' % (f, len(data)))
            self.assertIn(struct.pack('>HH', 2560, 1440), data[:4096], 'media/app/v13/%s: не 1440×2560' % f)

    def test_v13_porridge_swap(self):
        # owner 16.12: «фото каши бананом и персиком перепутаны» — the oat porridge with peach shows the banana-slice shot
        # (was v13/kasha-risovaya…jpg), the rice porridge with banana shows the orange-slice shot (was v13/kasha-ovsyanaya…jpg)
        with open(os.path.join(APP, MENU_MEDIA), encoding='utf-8') as fh:
            items = json.load(fh)['items']
        oat, rice = items['каша овсяная с гранолой и персиком']['photo'], items['каша рисовая с гранолой и бананом']['photo']
        self.assertEqual((oat, rice), ('v13/kasha-ovsyanaya-s-granoloj-i-persikom-2.jpg', 'v13/kasha-risovaya-s-granoloj-i-bananom-2.jpg'))
        # sha256[:16] of the deleted originals (owner 17.12): kasha-risovaya…jpg b723727d682365b9, kasha-ovsyanaya…jpg 9d996445d161ffe1
        self.assertEqual(PINNED[oat], 'b723727d682365b9', 'oat porridge: banana-slice shot')
        self.assertEqual(PINNED[rice], '9d996445d161ffe1', 'rice porridge: orange-slice shot')

    def test_xmp_tool(self):
        # метка дописывается без порчи: JPEG — после SOI, MP4 — блоком в конец (moov до mdat остаётся); второй раз — отказ
        jpeg = b'\xff\xd8\xff\xdb\x00\x04\x00\x00\xff\xd9'
        box = lambda kind, body: struct.pack('>I', 8 + len(body)) + kind + body
        mp4 = box(b'ftyp', b'isom') + box(b'moov', b'x' * 8) + box(b'mdat', b'y' * 16)
        for raw in (jpeg, mp4):
            self.assertIsNone(xmp_ai.source_type(raw))
            out = xmp_ai.stamp(raw)
            self.assertEqual(xmp_ai.source_type(out), xmp_ai.SOURCE_TYPE)
            self.assertRaises(ValueError, xmp_ai.stamp, out)
        self.assertTrue(xmp_ai.stamp(mp4).startswith(mp4))
        self.assertEqual([k for k, _, _ in atoms(xmp_ai.stamp(mp4))], ['ftyp', 'moov', 'mdat', 'uuid'])
        self.assertRaises(ValueError, xmp_ai.stamp, box(b'ftyp', b'isom') + struct.pack('>I', 0) + b'mdat' + b'y' * 16)

    def test_v3_manifest(self):
        self.check_public_manifest(V3, 'v3', FILES_V3, LICENSE_V3)

    def test_v4_manifest(self):
        self.check_public_manifest(V4, 'v4', FILES_V4, LICENSE_V4)

    def test_mp4_faststart_video_only(self):
        # moov до mdat (+faststart: iPhone начинает играть, не дожидаясь конца файла); дорожка видео есть, звука нет
        for f in FILES + ['v2/' + x for x in FILES_V2] + ['v3/' + x for x in FILES_V3] + ['v4/' + x for x in FILES_V4] + ['v5/' + x for x in FILES_V5] + ['v9/' + x for x in FILES_V9] + ['v10/' + x for x in FILES_V10] + ['v11/' + x for x in FILES_V11]:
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
                         'media/app/: только три ролика v1, menu-media.json и папки v2/–v5/, v9/–v13/, v15/ (новая папка — дописать в ROOT_LIST)')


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

    def test_ai_flag_matches_files(self):
        # «ai»: true у записи — и в её файлах XMP-метка «создано ИИ» (видимая пометка в приложении и машиночитаемая совпадают)
        doc = self.doc()
        for name, m in doc['items'].items():
            if m.get('ai') is True:
                for key in ('photo', 'video'):
                    if m.get(key):
                        with open(os.path.join(APP, *m[key].split('/')), 'rb') as fh:
                            self.assertEqual(xmp_ai.source_type(fh.read()), xmp_ai.SOURCE_TYPE,
                                             '«%s»: ai true, а в %s нет XMP-метки' % (name, m[key]))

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
            ('ai не true', lambda d: d['items'][name].update(ai='да')),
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
                     '/media/app/v9/kapuchino.mp4', '/media/app/v9/kapuchino-poster.jpg',
                     '/media/app/v10/kapuchino.mp4', '/media/app/v10/kapuchino-poster.jpg',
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
        # поведение в node — test_perf, app_v2_*, app_v3_*, app_v4_*, app_v5_*, app_v9_*, app_v10_*, app_menu_media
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

    def test_documented_v9(self):
        # таблица v9 — по строке на файл, как у v5; плюс зерно, параметры сжатия и предел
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

    def test_documented_v10(self):
        # таблица v10 — по строке на файл, как у v9; плюс разрешение 2K, зерно, параметры сжатия и предел
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v10 — `/media/app/v10/` (01.12.2026)', doc, 'подраздел v10 в docs/COORDINATION.md')
        sec = doc[doc.index('### v10 — `/media/app/v10/`'):]
        self.assertIn('1440×2560', sec, 'v10: разрешение 2K не описано')
        self.assertIn('noise=c0s=10:c0f=t+u', sec, 'v10: фильтр зерна не описан')
        self.assertIn('CRF 20', sec, 'v10: параметры сжатия не описаны')
        self.assertIn('20 МБ', sec, 'v10: предел веса ролика (20 МБ) не описан')
        self.assertIn('сверить с iiko', sec, 'v10: у трёх новых напитков названия временные — пометка «сверить с iiko»')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v10/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v10/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V10 + POSTERS_V10), 'таблица v10: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('свой ролик владельца', line, 'v10/%s: в таблице нет отметки «свой ролик владельца»' % name)

    def test_documented_v11(self):
        # таблица v11 — по строке на файл; у каждой — откуда копия; метка XMP и признак «ai» описаны
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v11 — `/media/app/v11/` (07.12.2026)', doc, 'подраздел v11 в docs/COORDINATION.md')
        sec = doc[doc.index('### v11 — `/media/app/v11/`'):]
        self.assertIn('trainedAlgorithmicMedia', sec, 'v11: XMP-метка не описана')
        self.assertIn('tools/xmp_ai.py', sec, 'v11: инструмент метки не описан')
        self.assertIn('"ai": true', sec, 'v11: признак в списке не описан')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v11/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v11/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(FILES_V11 + POSTERS_V11), 'таблица v11: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('создано ИИ', line, 'v11/%s: в таблице нет отметки «создано ИИ»' % name)

    def test_documented_v12(self):
        # таблица v12 — по строке на фото; у каждой — отметка «создано ИИ»; описано, что роликов пока нет
        doc = read('docs', 'COORDINATION.md')
        self.assertIn('### v12 — `/media/app/v12/` (07.12.2026)', doc, 'подраздел v12 в docs/COORDINATION.md')
        sec = doc[doc.index('### v12 — `/media/app/v12/`'):]
        self.assertIn('trainedAlgorithmicMedia', sec, 'v12: XMP-метка не описана')
        self.assertIn('"ai": true', sec, 'v12: признак в списке не описан')
        rows = {}
        for line in doc.splitlines():
            m = re.match(r'\| `/media/app/v12/([^`]+)` \|', line)
            if m:
                self.assertNotIn(m.group(1), rows, 'v12/%s описан в таблице дважды' % m.group(1))
                rows[m.group(1)] = line
        self.assertEqual(sorted(rows), sorted(POSTERS_V12), 'таблица v12: по строке на каждый файл папки')
        for name, line in rows.items():
            self.assertIn('создано ИИ', line, 'v12/%s: в таблице нет отметки «создано ИИ»' % name)


if __name__ == '__main__':
    unittest.main()
