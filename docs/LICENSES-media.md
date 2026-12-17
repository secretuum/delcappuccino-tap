# Чужие медиа и библиотеки на сайте — источники и лицензии

| Файл | Что это | Автор / источник | Лицензия |
|---|---|---|---|
| `assets/latte-hero.4aa21eb1.webm`, `assets/latte-hero.982ece2e.mp4` | видео первого экрана (hero) /, /kk/, /en/ с 16.12.2026 (`fixes-1612`, владелец: «видео и картинки стали слишком пережаты»): кружка латте с розеттой, рука кладёт печенье; вертикальное 720×1280 | своё медиа владельца: клип приложения «латте печенье» `media/app/v11/latte-pechenye.mp4` (1440×2560, 48 к/с; создано ИИ по заказу владельца, см. docs/COORDINATION.md, «Медиа мобильного приложения»); клип — `tools/build_hero_video.py` | своё, без сторонней лицензии; в mp4 — XMP-метка «создано ИИ» (`tools/xmp_ai.py`, как у медиа приложения, решение владельца 07.12) |
| `assets/latte-hero-poster.e22b083b.webp` | постер того же видео (первый кадр петли) — без JS, при `prefers-reduced-motion` и до запуска видео; 1080×1920 | то же | то же |
| `assets/hero-almatinskij-zavtrak.d8c09cc4.webp` | hero slide 2 of /, /kk/, /en/ since 17.12.2026 (`hero-carousel-1712`, owner: «надо видео и изображения разные ставить»): photo «алматинский завтрак» (breakfast); webp 1080×1920 | own media of the owner: the app photo `media/app/v13/almatinskij-zavtrak.jpg` (1440×2560 or 1080×1920; made with AI on the owner's order); built by `tools/build_hero_video.py --slides` from the list `tools/hero_slides.json` | own, no third-party licence; XMP mark «создано ИИ» in the mp4 and webp (`tools/xmp_ai.py`) |
| `assets/hero-matcha-latte.2ac22b17.webm`, `assets/hero-matcha-latte.d581efcd.mp4`, `assets/hero-matcha-latte-poster.f251f647.webp` | hero slide 3 of /, /kk/, /en/ since 17.12.2026 (`hero-carousel-1712`, owner: «надо видео и изображения разные ставить»): video «матча латте» (matcha poured into iced milk), from 1.0 s of the clip; vertical 720×1280 video, webp poster 1080×1920 (first frame) | own media of the owner: the app clip `media/app/v11/matcha-latte-400.mp4` (1440×2560 or 1080×1920; made with AI on the owner's order); built by `tools/build_hero_video.py --slides` from the list `tools/hero_slides.json` | own, no third-party licence; XMP mark «создано ИИ» in the mp4 and webp (`tools/xmp_ai.py`) |
| `assets/hero-stejk-lososya.905aa831.webp` | hero slide 4 of /, /kk/, /en/ since 17.12.2026 (`hero-carousel-1712`, owner: «надо видео и изображения разные ставить»): photo «стейк лосося с молодым картофелем» (a hot dish); webp 1080×1920 | own media of the owner: the app photo `media/app/v13/stejk-lososya-s-molodym-kartofelem.jpg` (1440×2560 or 1080×1920; made with AI on the owner's order); built by `tools/build_hero_video.py --slides` from the list `tools/hero_slides.json` | own, no third-party licence; XMP mark «создано ИИ» in the mp4 and webp (`tools/xmp_ai.py`) |
| `assets/hero-kofeinyi-glintvein.83d71113.webm`, `assets/hero-kofeinyi-glintvein.95453642.mp4`, `assets/hero-kofeinyi-glintvein-poster.1a7c7842.webp` | hero slide 5 of /, /kk/, /en/ since 17.12.2026 (`hero-carousel-1712`, owner: «надо видео и изображения разные ставить»): video «кофейный глинтвейн» (seasonal, December); vertical 720×1280 video, webp poster 1080×1920 (first frame) | own media of the owner: the app clip `media/app/v11/kofeinyi-glintvein.mp4` (1440×2560 or 1080×1920; made with AI on the owner's order); built by `tools/build_hero_video.py --slides` from the list `tools/hero_slides.json` | own, no third-party licence; XMP mark «создано ИИ» in the mp4 and webp (`tools/xmp_ai.py`) |
| `assets/hero-medovik.946d74e8.webp` | hero slide 6 of /, /kk/, /en/ since 17.12.2026 (`hero-carousel-1712`, owner: «надо видео и изображения разные ставить»): photo «медовик» (dessert); webp 1080×1920 | own media of the owner: the app photo `media/app/v12/medovik-poster.jpg` (1440×2560 or 1080×1920; made with AI on the owner's order); built by `tools/build_hero_video.py --slides` from the list `tools/hero_slides.json` | own, no third-party licence; XMP mark «создано ИИ» in the mp4 and webp (`tools/xmp_ai.py`) |
| `tools/build_sub_video.py` (собирал прежние `assets/latte-pour.*` и `latte-pour-poster.*` — видео первого экрана до `fixes-1612`, ещё раньше плитка «кофейная подписка»; файлы удалены 17.12.2026 по «да» владельца) | латте-арт, рисуется сердце | Mixkit, «Latte art» — https://mixkit.co/free-stock-video/latte-art-810/ (исходник `mixkit-810-latte-art-pour-720.mp4`, 1280×720, 34 с) | **Mixkit Stock Video Free License** — бесплатно, коммерческое использование разрешено, атрибуция не нужна; исходник нельзя раздавать как сток (в репозиторий не кладём) |
| значки «маршрут» и «позвонить» (SVG-спрайт в разметке /, /kk/, /en/, символы `i-pin`, `i-phone`) | кнопки карточек точек и нижнего листа выбора филиала | **Lucide** 0.460.0, иконки `map-pin` и `phone` — https://lucide.dev (lucide-static) | **ISC** (часть исходников — Feather, MIT) |
| значок WhatsApp (символ `i-wa` того же спрайта) | кнопка WhatsApp в карточках точек и в окне выбора филиала (заливка #25D366) | **Simple Icons** 13.21.0, иконка `whatsapp` — https://simpleicons.org | **CC0 1.0** (сам знак — товарный знак WhatsApp/Meta, используется для ссылки на чат) |
| значки Instagram, YouTube, Threads (символы `i-ig`, `i-yt`, `i-th`) | ряд соцсетей в подвале (с 16.12.2026; до того — блок «загляните на кофе») | **Simple Icons** 13.21.0, иконки `instagram`, `youtube`, `threads` — https://simpleicons.org | **CC0 1.0** (сами знаки — товарные знаки Meta и Google, используются для ссылок на страницы сети) |

## Что вырезано из видео и как

Клип собирает `tools/build_sub_video.py` (ffmpeg) из исходника вне репозитория — пересборка воспроизводима:
весь налив 0–31 с (эспрессо → молоко → сердце) ускорен в 2 раза; петля без рывка — последние 0,5 с плавно перетекают в
начало (xfade), клип начинается с 0,5 с — длина 15 с; кадр 1057×720 справа под пропорцию плитки 910:620 (в начале чашка
справа, в конце — в центре), 960×654, 24 к/с, без звука. WebM VP9 (CRF 38) — первым `<source>`, MP4 H.264 (CRF 27, yuv420p,
faststart) — вторым. Постер — webp кадра 33 с (сердце готово, питчер убран), 640×436.

До 1.11 в плитке была Lottie-анимация «Brewing coffee» (CAROLINA SALAZAR, Lottie Simple License) с плеером lottie-web light
(MIT); по решению владельца её заменило видео, файлы анимации, плеер и `tools/lottie_brand.py` удалены.

## Значки

Пути взяты без изменений, цвет — `currentColor` (forest-кнопка — белый значок, остальные — цвет текста). Спрайт и кнопки собирает
`tools/seo_jsonld.py` (`ICONS`, `icon_link`). Эмодзи на кнопках не используются.
Значки карточек «Место для ваших планов» (`f-247`, `f-breakfast`, `f-kids`, `f-vip`, `f-banquet`, `f-namaz`) — свои, нарисованы
для сайта в `tools/feature_icons.py` (1.11), чужих наборов в них нет.

## Видео первого экрана с 16.12.2026 (`fixes-1612`)

Горизонтальный клип 960×654 в высоком первом экране телефона растягивался примерно в 2,5 раза, постер 640×436 (6,7 КБ) —
почти в 4 раза. Теперь — вертикальный клип приложения: `tools/build_hero_video.py` берёт `media/app/v11/latte-pechenye.mp4`,
реальная скорость 24 к/с, лёгкое шумоподавление (зерно ИИ-ролика), 720×1280, без звука; петля без рывка — последние 0,75 с
перетекают в начало (xfade: печенье тает, кружка стоит), клип начинается с 0,75 с — до того, как появится рука, длина 7,25 с.
MP4 H.264 CRF 18 (~1,5 Мбит/с, faststart, XMP «создано ИИ»), WebM VP9 CRF 24 (~0,8 Мбит/с, первым `<source>`). Постер — webp
1080×1920 q80 первого кадра петли. Почему этот клип: близко к прежнему сюжету (латте-арт в белой кружке), спокойный, тёплый
кремовый фон как у сайта; кружка неподвижна весь ролик, поэтому петля незаметна. `v5/latte` — тоже латте-арт, но внутри
склейка крупный план → общий и рывок на 1,0 с; `v11/kapuchino` владелец 14.12 назвал «слишком ИИшным».

Постер карточки «Курица гриль» — `assets/grill-poster.29bffe58.webp` (1280×720, кадр 30 ролика, `tools/build_hero_video.py
--grill-poster`; был `grill-poster.e74142ba.webp` 910×512, удалён 17.12.2026). Сам ролик `assets/grill-closeup.701739c2.mp4` —
910×512: для резкой карточки нужен исходник лучше (у владельца).

## Hero slideshow since 17.12.2026 (`hero-carousel-1712`)

Owner 17.12: «ты сделал бегущую строку кнопок, а надо видео и изображения разные ставить, типа чтобы менялось там регулярно».
The hero media became a slideshow that changes by itself; slide 1 is still the latte clip above. The one list of slides —
`tools/hero_slides.json` (order, source in the app media folder, the reason for each, built file names); the web files come
from `tools/build_hero_video.py --slides`; the code — `tools/hero.js` → `assets/hero.<hash>.js` (`tools/seo_jsonld.py`).
Videos: real time at 24 fps, light denoise, 720×1280, no audio, one play (no loop), H.264 CRF 18 capped at 1.8 Mbit/s with
faststart and the XMP mark, VP9 CRF 30 (first `<source>`; on the matcha clip SSIM 0.986 at 0.5 MB against 0.982 of H.264 at
0.84 MB); poster — the first frame of the cut, webp 1080×1920 q80 with XMP. Photos: the 1440×2560 app originals scaled to
1080×1920, webp q80 with XMP (≤ 150 KB). Only the owner's own media of the app; nothing from stock.

## Как подключено (видео)

Плитку и загрузчик собирает `tools/seo_jsonld.py` (`sub_card`, `SUB_JS`, пути — `SUB_VIDEO`): `<video muted loop playsinline
preload="none" poster>` во всю плитку, `object-fit:cover`. Видео грузится и играет только когда плитка на экране
(IntersectionObserver, после `load`), вне экрана — пауза. Без JS, без IntersectionObserver и при `prefers-reduced-motion: reduce`
— постер. В preload и в PRECACHE `sw.js` видео нет (sw.js пропускает mp4/webm мимо кэша). Комментарий с источником и лицензией —
рядом с плиткой в разметке страниц.
