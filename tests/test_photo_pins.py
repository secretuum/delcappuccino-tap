"""Закреплённые фото (владелец 13.11.2026: «чтобы не заменилось»): полный прогон menu/match_photos.py сам подбирал
«Крок Мадам с копчёной индейкой» другой файл, а «Salam Premium Cola can» — фото стеклянной бутылки. Обе записи закреплены
в menu/name_map_overrides.json и должны совпадать с menu/name_map.json; у банки колы файла с Диска нет (null) — фото из iiko.
Запуск из корня репозитория: python3 -m unittest discover -s tests -v"""
import json, os, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PINS = {'Крок Мадам с копчёной индейкой': 'кухня/крок мадам.jfif', 'Salam Premium Cola can': None}
# owner 16.12.2026: the two porridge shots are swapped in the Kaspi folder (orange slices = rice porridge with banana,
# banana slices = oat porridge with peach) — crossed in menu/kaspi_overrides.json
KASHA = 'kaspi/Завтраки/{0}/{0} - 1.jpg'
KASPI_PINS = {'Каша овсяная с гранолой и персиком': KASHA.format('Каша рисовая с гранолой и бананом'),
              'Каша рисовая с гранолой и бананом': KASHA.format('Каша овсяная с гранолой и персиком')}
# owner 17.12.2026: menu photos from the app — the cards of these dishes take the app photo now (menu/app_photo_map.json,
# img/app/); the Drive / Kaspi pins above stay in the maps as the fallback. The porridges — the app's «-2» files, where the
# 16.12 swap is already fixed; «Крок Мадам» — the app photo instead of the owner's own (decision 19.11), on the owner's 17.12 word
APP_PINS = {'Крок Мадам с копчёной индейкой': 'v13/krok-madam-s-kopchenoj-indejkoj.jpg',
            'Каша овсяная с гранолой и персиком': 'v13/kasha-ovsyanaya-s-granoloj-i-persikom-2.jpg',
            'Каша рисовая с гранолой и бананом': 'v13/kasha-risovaya-s-granoloj-i-bananom-2.jpg'}


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as f:
        return json.load(f)


class TestPhotoPins(unittest.TestCase):
    def test_pinned_in_overrides_and_map(self):
        over, name_map = load('menu', 'name_map_overrides.json'), load('menu', 'name_map.json')
        for name, path in PINS.items():
            self.assertIn(name, over, '%s: закрепление снято из name_map_overrides.json' % name)
            self.assertEqual(over[name], path, name)
            self.assertEqual(name_map[name]['drive_file'], path, '%s: name_map.json разошёлся с закреплением' % name)

    def test_cards_and_sources(self):
        cards, sources = load('menu', 'cards.json'), load('img', 'menu', 'sources.json')

        def source(name):
            return sources[os.path.basename(cards[name]['img'])[:-5]]
        # банка колы: файла с Диска нет (null) — в карточке остаётся своё фото из iiko, а не бутылка «SALAM Cola 0,45»
        self.assertTrue(source('Salam Premium Cola can').startswith('iiko:'), source('Salam Premium Cola can')[:40])
        # owner 17.12: «Крок Мадам» keeps the app photo, and the 143 old img/menu photos the cards no longer use are deleted;
        # the pin above stays, so a rebuild without the app photo makes the owner's Drive photo again
        self.assertTrue(cards['Крок Мадам с копчёной индейкой']['img'].startswith('img/app/'))
        self.assertNotIn('krok-madam-s-kopchenoj-indejkoj', sources)
        self.assertFalse(os.path.exists(os.path.join(ROOT, 'img', 'menu', 'krok-madam-s-kopchenoj-indejkoj.webp')))

    def test_porridge_swap(self):
        over, name_map = load('menu', 'kaspi_overrides.json'), load('menu', 'name_map.json')
        sources = load('img', 'menu', 'sources.json')
        for name, path in KASPI_PINS.items():
            self.assertEqual(over.get(name), path, '%s: cross pair removed from kaspi_overrides.json' % name)
            self.assertEqual(name_map[name]['drive_file'], path, '%s: name_map.json differs from kaspi_overrides.json' % name)
        # owner 17.12: the porridge cards use the app photos (-2, swap fixed); their old img/menu webp are deleted —
        # the pins above stay, so a rebuild without the app photo takes the right Drive photo for each porridge
        for sl in ('kasha-ovsyanaya-s-granoloj-i-persikom', 'kasha-risovaya-s-granoloj-i-bananom'):
            self.assertNotIn(sl, sources)
            self.assertFalse(os.path.exists(os.path.join(ROOT, 'img', 'menu', sl + '.webp')), sl)

    def test_app_photos_on_pinned_cards(self):
        """owner 17.12: menu photos from the app — on purpose instead of the pins above"""
        cards, sources, app_map = load('menu', 'cards.json'), load('img', 'app', 'sources.json'), load('menu', 'app_photo_map.json')
        for name, photo in APP_PINS.items():
            self.assertEqual(app_map[name]['photo'], photo, name)
            self.assertTrue(cards[name]['img'].startswith('img/app/'), name)
            src = sources[os.path.basename(cards[name]['img'])[:-5]]
            self.assertTrue(src.startswith('app:' + photo + ':'), '%s: webp built from %s' % (name, src[:80]))


if __name__ == '__main__':
    unittest.main()
