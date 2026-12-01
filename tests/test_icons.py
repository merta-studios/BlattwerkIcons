"""Regressionstests für Freigabe, Stern-Codes und generierte Beta-Assets.

Nach `python generate.py` ausführen: python -m unittest discover -s tests
"""
import json
import re
from pathlib import Path
import unittest

from PIL import Image, ImageChops
import generate

ROOT = Path(__file__).resolve().parents[1]


class IconsTest(unittest.TestCase):
    def test_freigabe_und_beta_motive(self):
        promoted = {item[0] for item in generate.GROUPS[16][1]}
        self.assertEqual(promoted, {'duplizieren', 'verschieben', 'einklappen-pfeile',
                                    'ausklappen-pfeile', 'einklappen', 'ausklappen'})
        expected = {
            'tabelle': '2', 'runde-kurven': '12', 'eckige-linien': '12',
            'kurven-und-linien': '12', 'objekt-hinzufuegen': '12',
            'sticker-hinzufuegen': '12', 'verschieben': '12', 'blitz': '32',
            'textfeld-stil': '1', 'rueckgaengig-dick': '2', 'vorgaengig-dick': '2',
            'dicken': '2', 'zoom-fenster': '12', 'zoom-handschrift': '12',
            'linienanfang': '12', 'linienende': '12',
        }
        actual = {slug: code for _, items in generate.GROUPS[18:28] for slug, _, _, code in items}
        self.assertEqual(actual, expected)
        self.assertEqual(generate.varianten(actual['tabelle']), ['schwarz', 'weiss'])
        self.assertEqual(generate.varianten(actual['blitz']), ['farbe', 'schwarz', 'weiss'])
        moved_beta = {item[0] for item in generate.GROUPS[17][1]}
        self.assertEqual(moved_beta, {
            'bild-zuschneiden', 'tabelle', 'rueckgaengig', 'vorgaengig', 'sperren', 'entsperren',
            'schriftart', 'text-links', 'text-mittig', 'text-rechts', 'textformat',
            'textzeilenabstand', 'stecknadel', 'bild', 'datei', 'ki-bild-playground',
            'dokument-scannen', 'kamera', 'importieren',
        })
        for slug, _, _, code in generate.GROUPS[17][1]:
            for variant in generate.varianten(code):
                self.assertTrue((ROOT / 'Normal/SVG/G18' / f'g18-{slug}-{variant}.svg').exists())
        self.assertEqual(generate.varianten('23'), ['farbe', 'schwarz', 'weiss'])
        # Die neuen Beta-Alternativen ersetzen keine bestehenden Normal-Geometrien.
        self.assertIn('duplizieren', {item[0] for item in generate.GROUPS[7][1]})
        self.assertIn('bild-zuschneiden', {item[0] for item in generate.GROUPS[7][1]})
        self.assertIn('verschieben', {item[0] for item in generate.GROUPS[16][1]})
        self.assertEqual(generate.bicon('dicken'), generate.icon('dicken'))
        self.assertEqual(generate.varianten(actual['dicken']), ['schwarz', 'weiss'])

    def test_verschiebung_und_neue_beta_motive(self):
        self.assertEqual(len(generate.GROUPS), 32)
        self.assertEqual([item[0] for item in generate.GROUPS[28][1]],
                         ['play', 'pause', 'timer', 'stoppuhr', 'schliessen'])
        for slug, _, _, code in generate.GROUPS[28][1]:
            self.assertEqual(code, '1')
            self.assertTrue((ROOT / 'Normal/SVG/G29' / f'g29-{slug}-gruen.svg').exists())
        # Ehemalige Beta-Gruppen B01–B03 liegen nun als G30–G32 in Normal.
        navigation = generate.GROUPS[29][1]
        self.assertEqual({item[0] for item in navigation},
                         {'seitenleiste', 'suche', 'weltkugel', 'lesemodus',
                          'seite-hinzufuegen', 'teilen', 'mehr'})
        self.assertTrue(all(palette == 'fern' and code == '123' for _, _, palette, code in navigation))
        self.assertEqual({item[0] for item in generate.GROUPS[1][1]}, {'seiten'})
        self.assertEqual(len(generate.GROUPS[30][1]), 4)
        self.assertTrue(all(palette == 'fern' and code == '12'
                            for _, _, palette, code in generate.GROUPS[30][1]))
        for slug, _, _, _ in navigation:
            self.assertFalse((ROOT / 'Normal/SVG/G02' / f'g02-{slug}-gruen.svg').exists())
            green = Image.open(ROOT / 'Normal/PNG/64/G30' / f'g30-{slug}-gruen.png')
            color = Image.open(ROOT / 'Normal/PNG/64/G30' / f'g30-{slug}-farbe.png')
            self.assertIsNotNone(ImageChops.difference(green.convert('RGB'), color.convert('RGB')).getbbox())
        # Beta enthält nun nur noch das Lesezeichen (ausgewählt + inaktiv).
        self.assertEqual(len(generate.BETA_GROUPS), 1)
        self.assertEqual([item[0] for item in generate.BETA_GROUPS[0][1]],
                         ['lesezeichen', 'lesezeichen-inaktiv'])
        self.assertNotIn('lesezeichen', {item[0] for item in generate.GROUPS[13][1]})
        self.assertFalse((ROOT / 'Normal/SVG/G14' / 'g14-lesezeichen-gruen.svg').exists())

    def test_bedienelemente_mono(self):
        items = generate.GROUPS[31][1]
        self.assertEqual([item[0] for item in items],
                         ['pfeil-links', 'pfeil-rechts', 'enter-pfeil',
                          'mehr-punkte', 'greifer-seitlich'])
        self.assertTrue(all(code == '2' for _, _, _, code in items))
        self.assertEqual({p.name for p in (ROOT / 'Normal/SVG/G32').glob('*.svg')},
                         {f'g32-{slug}-{variant}.svg' for slug, _, _, _ in items
                          for variant in ('schwarz', 'weiss')})
        # Drei freistehende Punkte und sechs Griffpunkte statt einer Platte.
        for slug, points in (('mehr-punkte', [(18, 32), (32, 32), (46, 32)]),
                             ('greifer-seitlich', [(x, y) for x in (27, 37) for y in (22, 32, 42)])):
            alpha = Image.open(ROOT / 'Normal/PNG/256/G32' / f'g32-{slug}-schwarz.png').getchannel('A')
            for x, y in points:
                self.assertGreater(alpha.getpixel((x * 4, y * 4)), 240)
        enter = Image.open(ROOT / 'Normal/PNG/256/G32/g32-enter-pfeil-schwarz.png').getchannel('A')
        self.assertEqual(enter.getpixel((20 * 4, 15 * 4)), 0)  # keine Tastenkappe
        left = Image.open(ROOT / 'Normal/PNG/256/G32/g32-pfeil-links-schwarz.png').getchannel('A')
        right = Image.open(ROOT / 'Normal/PNG/256/G32/g32-pfeil-rechts-schwarz.png').getchannel('A')
        # Rasterisierung kann beim Spiegeln um wenige Helligkeitsstufen abweichen.
        diff = ImageChops.difference(left.transpose(Image.Transpose.FLIP_LEFT_RIGHT), right)
        self.assertLessEqual(diff.getextrema()[1], 3)

    def test_mehr_punkte_in_mono_sichtbar(self):
        for variant in ('schwarz', 'weiss'):
            alpha = Image.open(ROOT / 'Normal/PNG/256/G30' / f'g30-mehr-{variant}.png').getchannel('A')
            for x in (19, 32, 45):
                self.assertLess(alpha.getpixel((x * 4, 32 * 4)), 20)

    def test_lesezeichen_zustaende(self):
        # Nur das Band selbst: kein Zettel, keine Textzeilen, kein Stern.
        # *1 ausgewählt in drei Grüntönen, *2 nicht angeklickt zu drei Vierteln
        # transparent (nur das untere Viertel ist deckend).
        items = generate.BETA_GROUPS[0][1]
        self.assertEqual([(slug, code) for slug, _, _, code in items],
                         [('lesezeichen', '1'), ('lesezeichen-inaktiv', '2')])
        self.assertEqual(generate.varianten('1'), ['gruen'])
        self.assertEqual(generate.varianten('2'), ['schwarz', 'weiss'])
        band = 'M14 12q0-3 3-3h30q3 0 3 3V55l-18-11-18 11Z'
        kopf = 'M14 19V12q0-3 3-3h30q3 0 3 3V19Z'
        fuss = 'M14 45L32 34L50 45V55L32 44L14 55Z'
        self.assertEqual(generate.bicon('lesezeichen'),
                         generate.p(band, 'B') + generate.p(kopf, 'L') + generate.p(fuss, 'M')
                         + generate.line('M16.5 45L32 36.4L47.5 45', 'L', 1.9)
                         + generate.p(band, 'none', 'I', 2.8))
        self.assertEqual(generate.bicon('lesezeichen-inaktiv'),
                         generate.p(fuss, 'B', 'none') + generate.p(band, 'none', 'I', 2.8))
        # Breites, mittiges Band; beide Zustände auf derselben Grundfläche.
        alpha_sel = Image.open(ROOT / 'Beta/PNG/256/B01/b01-lesezeichen-gruen.png').getchannel('A')
        alpha_off = Image.open(ROOT / 'Beta/PNG/256/B01/b01-lesezeichen-inaktiv-schwarz.png').getchannel('A')
        alpha_off_weiss = Image.open(
            ROOT / 'Beta/PNG/256/B01/b01-lesezeichen-inaktiv-weiss.png').getchannel('A')
        left, _, right, _ = alpha_sel.getbbox()
        self.assertEqual(alpha_sel.getbbox(), alpha_off.getbbox())
        self.assertEqual(alpha_sel.getbbox(), alpha_off_weiss.getbbox())
        self.assertGreaterEqual(right - left, 148)          # mindestens 37 von 64 breit
        self.assertLessEqual(abs((left + right) / 2 - 128), 4)
        # Drei Viertel der Innenseite bleiben transparent, nur der Fuß ist deckend.
        for variant in ('schwarz', 'weiss'):
            alpha = Image.open(ROOT / 'Beta/PNG/256/B01' / f'b01-lesezeichen-inaktiv-{variant}.png').getchannel('A')
            for x, y in ((32, 16), (32, 22), (32, 30), (22, 26), (42, 26), (32, 33)):
                self.assertEqual(alpha.getpixel((x * 4, y * 4)), 0, f'{variant} {x}/{y}')
            for x, y in ((20, 46), (44, 46), (32, 40)):
                self.assertGreater(alpha.getpixel((x * 4, y * 4)), 240, f'{variant} {x}/{y}')
            self.assertGreater(alpha.getpixel((14 * 4, 30 * 4)), 240, variant)  # Kontur
        # Flächenverhältnis Fuß : Band entspricht einem Viertel.
        def flaeche(pts):
            return abs(sum(x1 * y2 - x2 * y1
                           for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2
        band_flaeche = flaeche([(14, 9), (50, 9), (50, 55), (32, 44), (14, 55)])
        fuss_flaeche = flaeche([(14, 45), (32, 34), (50, 45), (50, 55), (32, 44), (14, 55)])
        self.assertTrue(0.22 <= fuss_flaeche / band_flaeche <= 0.33,
                        fuss_flaeche / band_flaeche)

    def test_linie_zeigt_ihren_ausgewaehlten_endpunkt(self):
        start = (ROOT / 'Normal/SVG/G28/g28-linienanfang-gruen.svg').read_text()
        end = (ROOT / 'Normal/SVG/G28/g28-linienende-gruen.svg').read_text()
        self.assertIn('M19 25L7 32L19 39Z', start)
        self.assertIn('M45 25L57 32L45 39Z', end)

    def test_zoom_handschrift_fadet_am_offenen_ende_aus(self):
        svg = (ROOT / 'Normal/SVG/G27/g27-zoom-handschrift-gruen.svg').read_text()
        opacities = [float(value) for value in re.findall(r'stroke-opacity="([0-9.]+)"', svg)]
        self.assertGreaterEqual(len(opacities), 12)
        self.assertEqual(opacities[0], 1.0)
        self.assertTrue(all(a > b for a, b in zip(opacities, opacities[1:])))
        self.assertLessEqual(opacities[-1], 0.12)

    def test_dickere_verlaufspfeile_sind_sichtbar_staerker(self):
        for slug in ('rueckgaengig', 'vorgaengig'):
            thick_path = ROOT / 'Normal/PNG/256/G24' / f'g24-{slug}-dick-schwarz.png'
            thin_path = ROOT / 'Normal/PNG/256/G18' / f'g18-{slug}-schwarz.png'
            thick = Image.open(thick_path).convert('RGBA').getchannel('A')
            thin = Image.open(thin_path).convert('RGBA').getchannel('A')
            thick_coverage = sum(level * count for level, count in enumerate(thick.histogram()))
            thin_coverage = sum(level * count for level, count in enumerate(thin.histogram()))
            self.assertGreater(thick_coverage, thin_coverage, slug)

    def test_pluszeichen_bleiben_in_mono_sichtbar(self):
        for slug, x, y in (('objekt-hinzufuegen', 47, 46), ('sticker-hinzufuegen', 49, 48)):
            for variant in ('schwarz', 'weiss'):
                path = ROOT / 'Normal/PNG/256/G21' / f'g21-{slug}-{variant}.png'
                alpha = Image.open(path).convert('RGBA').getchannel('A')
                px, py = round(x * 4), round(y * 4)
                self.assertGreater(alpha.getpixel((px, py)), 240, f'{slug} {variant} plus missing')

    def test_alle_beta_exporte(self):
        groups = ([('Normal', i, group) for i, group in enumerate(generate.GROUPS, 1) if i >= 19]
                  + [('Beta', i, group) for i, group in enumerate(generate.BETA_GROUPS, 1)])
        for area, number, (_, items) in groups:
            tag = f'B{number:02}' if area == 'Beta' else f'G{number:02}'
            for slug, _, palette, code in items:
                if '1' in code:
                    self.assertEqual(palette, 'fern')
                for variant in generate.varianten(code):
                    key = f'{tag.lower()}-{slug}-{variant}'
                    with self.subTest(key=key):
                        self.assertTrue((ROOT / area / 'SVG' / tag / (key + '.svg')).exists())
                        for size in generate.GROESSEN:
                            im = Image.open(ROOT / area / 'PNG' / str(size) / tag / (key + '.png')).convert('RGBA')
                            self.assertEqual(im.size, (size, size))
                            self.assertIsNotNone(im.getchannel('A').getbbox())
                            self.assertEqual(im.getpixel((0, 0))[3], 0)
                            if size == 256:
                                alpha = im.getchannel('A')
                                for edge in (alpha.crop((0, 0, 256, 1)), alpha.crop((0, 255, 256, 256)),
                                             alpha.crop((0, 0, 1, 256)), alpha.crop((255, 0, 256, 256))):
                                    self.assertLessEqual(edge.getextrema()[1], 8)
                            if variant in ('schwarz', 'weiss'):
                                rgb = (0, 0, 0) if variant == 'schwarz' else (255, 255, 255)
                                self.assertTrue(all(pixel[:3] == rgb for _, pixel in im.getcolors(65536) if pixel[3]))
                        asset = ROOT / area / generate.AREAS[area]['cat'] / (key + '.imageset')
                        data = json.loads((asset / 'Contents.json').read_text())
                        for image in data['images']:
                            self.assertTrue((asset / image['filename']).exists())
                if '2' in code:
                    for size in generate.GROESSEN:
                        directory = ROOT / area / 'PNG' / str(size) / tag
                        black = Image.open(directory / f'{tag.lower()}-{slug}-schwarz.png').getchannel('A')
                        white = Image.open(directory / f'{tag.lower()}-{slug}-weiss.png').getchannel('A')
                        self.assertIsNone(ImageChops.difference(black, white).getbbox())


if __name__ == '__main__':
    unittest.main()
