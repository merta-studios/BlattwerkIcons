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


def liste_glas(slug: str) -> bool:
    """Glas-Motiv bereits exportiert? (Quelle in Beta/Glas-Quellen vorhanden)"""
    return (ROOT / 'Beta/Glas-Quellen' / f'{slug.split("--")[0]}.png').exists()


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
        self.assertEqual(len(generate.GROUPS), 45)
        self.assertEqual(len(generate.BETA_GROUPS), 3)
        self.assertEqual([item[0] for item in generate.GROUPS[28][1]],
                         ['play', 'pause', 'timer', 'stoppuhr', 'schliessen'])
        for slug, _, _, code in generate.GROUPS[28][1]:
            self.assertEqual(code, '1')
            self.assertTrue((ROOT / 'Normal/SVG/G29' / f'g29-{slug}-gruen.svg').exists())
        self.assertEqual({item[0] for item in generate.GROUPS[1][1]}, {'seiten'})
        navigation = generate.GROUPS[29][1]
        self.assertEqual({item[0] for item in navigation},
                         {'seitenleiste', 'suche', 'weltkugel', 'lesemodus',
                          'seite-hinzufuegen', 'teilen', 'mehr'})
        self.assertTrue(all(palette == 'fern' and code == '123' for _, _, palette, code in navigation))
        self.assertEqual(len(generate.GROUPS[30][1]), 4)
        self.assertTrue(all(code == '12' for _, _, _, code in generate.GROUPS[30][1]))
        self.assertEqual([item[0] for item in generate.GROUPS[32][1]],
                         ['lesezeichen', 'lesezeichen-rand', 'lesezeichen-gefuellt', 'lesezeichen-loeschen'])
        self.assertFalse((ROOT / 'Normal/SVG/G14/g14-lesezeichen-gruen.svg').exists())
        self.assertTrue((ROOT / 'Normal/SVG/G33/g33-lesezeichen-gruen.svg').exists())

        # Alle sieben bisherigen Beta-Gruppen wurden auf Owner-Anweisung nach G39–G45 verschoben.
        promoted = generate.GROUPS[38:45]
        self.assertEqual([name for name, _ in promoted], [
            'Ansicht & Fenster', 'Dateien & Favoriten', 'Verschieben & Notizen',
            'Weitere Aktionen', 'Wissen & Alltag', 'Dokumente & KI', 'Special · Glas'])
        self.assertEqual(sum(len(items) for _, items in promoted), 50)
        self.assertEqual([slug for slug, _, _, _ in generate.GROUPS[43][1]],
                         ['dokument-importieren', 'in-anderem-dokument-importieren',
                          'als-bild-einfuegen', 'als-hintergrund-vorlage', 'ki-assistent'])
        self.assertTrue(all(code == '13' for slug, _, _, code in generate.GROUPS[43][1]
                            if slug != 'als-hintergrund-vorlage'))
        self.assertEqual([slug for slug, _, _, _ in generate.BETA_GROUPS[0][1]], ['wiederherstellen'])
        self.assertEqual([slug for slug, _, _, _ in generate.BETA_GROUPS[1][1]],
                         ['als-neue-seite-einfuegen', 'seite-am-dokumentende-einfuegen'])
        self.assertEqual([slug for slug, _, _, _ in generate.BETA_GROUPS[2][1]],
                         ['youtube', 'web-mini-browser', 'inhalt-anzeigen'])
        beta_codes = {slug: code for _, items in generate.BETA_GROUPS
                      for slug, _, _, code in items}
        self.assertEqual(beta_codes, {
            'wiederherstellen': '1', 'als-neue-seite-einfuegen': '3',
            'seite-am-dokumentende-einfuegen': '3', 'youtube': '3',
            'web-mini-browser': '3', 'inhalt-anzeigen': '13',
        })
        for group_number, (_, items) in enumerate(promoted, 39):
            for slug, _, _, code in items:
                for variant in generate.varianten(code):
                    key = f'g{group_number:02}-{slug}-{variant}'
                    if code == 'G' and not liste_glas(slug):
                        continue
                    self.assertTrue((ROOT / 'Normal/SVG' / f'G{group_number:02}' / f'{key}.svg').exists(), key)
        beta_slugs = {slug for _, items in generate.BETA_GROUPS for slug, _, _, _ in items}
        self.assertEqual(beta_slugs, {'wiederherstellen', 'als-neue-seite-einfuegen',
                                      'seite-am-dokumentende-einfuegen', 'youtube',
                                      'web-mini-browser', 'inhalt-anzeigen'})
        for group_number in range(4, 8):
            self.assertFalse((ROOT / 'Beta/SVG' / f'B{group_number:02}').exists())

    def test_promoted_beta_icon_files_are_in_normal(self):
        # Dateien und Imagesets wurden neu generiert, nicht als Beta-Artefakte zurückgelassen.
        for group_number in range(39, 46):
            self.assertTrue((ROOT / 'Normal/SVG' / f'G{group_number:02}').is_dir())
        self.assertTrue((ROOT / 'Beta/Blattwerk-Beta.xcassets').exists())
        self.assertIn('197 Motive', (ROOT / 'Normal/INDEX.md').read_text())
        self.assertIn('6 Motive', (ROOT / 'Beta/INDEX.md').read_text())

    def test_wissen_alltag_beta_icons(self):
        name, items = generate.GROUPS[42]
        self.assertEqual(name, 'Wissen & Alltag')
        expected = ['apfel', 'atom', 'buch-offen', 'aktentasche', 'taschenrechner',
                    'balkendiagramm', 'code', 'zahnrad', 'gebaeude', 'banknote',
                    'reagenzglas', 'doktorhut', 'waage', 'noten', 'mond', 'dokument',
                    'palette', 'smiley', 'zirkel', 'globus']
        self.assertEqual([slug for slug, _, _, _ in items], expected)
        self.assertTrue(all(code == '2' for _, _, _, code in items))
        self.assertEqual(sum(len(generate.varianten(code)) for _, _, _, code in items), 40)
        for slug, _, _, _ in items:
            alpha = Image.open(ROOT / 'Normal/PNG/256/G43'
                               / f'g43-{slug}-weiss.png').getchannel('A')
            left, top, right, bottom = alpha.getbbox()
            cx, cy = (left + right) / 8, (top + bottom) / 8
            self.assertLess(abs(cx - 32), 4.5, slug)
            self.assertLess(abs(cy - 32), 4.5, slug)

    def test_feedback_geometrie_korrekturen(self):
        # Die vier vom Owner markierten Details sollen nicht wieder verrutschen.
        calculator = generate.bicon('taschenrechner')
        self.assertNotIn('M38 26h8', calculator)  # Entfernt das zusätzliche Minus oben rechts.
        self.assertIn('M37 43h8', calculator)
        compass = generate.bicon('zirkel')
        self.assertIn('M23 34l-7-3M41 34l7-3', compass)  # Symmetrische Querstriche.
        apple = generate.bicon('apfel')
        self.assertIn('M32 21C31 18 30 15 31 13', apple)
        self.assertIn('M31 13C32 7 36 4 41 5 40 10 37 14 31 13Z', apple)
        notes = generate.bicon('noten')
        self.assertIn('M39 17v27', notes)
        self.assertIn('V17l17-3', notes)  # Gemeinsamer Balken setzt direkt am linken Hals an.

    def test_bedienelemente_mono(self):
        items = generate.GROUPS[31][1]
        self.assertEqual([item[0] for item in items],
                         ['pfeil-links', 'pfeil-rechts', 'enter-pfeil',
                          'mehr-punkte', 'greifer-seitlich', 'plus', 'greifer-fenster'])
        self.assertTrue(all(code == '2' for _, _, _, code in items))
        for slug, points in (('mehr-punkte', [(18, 32), (32, 32), (46, 32)]),
                             ('greifer-seitlich', [(x, y) for x in (27, 37) for y in (22, 32, 42)])):
            alpha = Image.open(ROOT / 'Normal/PNG/256/G32' / f'g32-{slug}-schwarz.png').getchannel('A')
            for x, y in points:
                self.assertGreater(alpha.getpixel((x * 4, y * 4)), 240)
        enter = Image.open(ROOT / 'Normal/PNG/256/G32/g32-enter-pfeil-schwarz.png').getchannel('A')
        self.assertEqual(enter.getpixel((20 * 4, 15 * 4)), 0)
        left = Image.open(ROOT / 'Normal/PNG/256/G32/g32-pfeil-links-schwarz.png').getchannel('A')
        right = Image.open(ROOT / 'Normal/PNG/256/G32/g32-pfeil-rechts-schwarz.png').getchannel('A')
        diff = ImageChops.difference(left.transpose(Image.Transpose.FLIP_LEFT_RIGHT), right)
        self.assertLessEqual(diff.getextrema()[1], 3)
        # Plus und Fenster-Greifer liegen jetzt ebenfalls in G32 (aus Beta übernommen).
        self.assertNotIn('plus', {item[0] for _, its in generate.BETA_GROUPS for item in its})
        plus = Image.open(ROOT / 'Normal/PNG/256/G32/g32-plus-schwarz.png').getchannel('A')
        self.assertGreater(plus.getpixel((128, 128)), 250)
        grip = Image.open(ROOT / 'Normal/PNG/256/G32/g32-greifer-fenster-schwarz.png').getchannel('A')
        self.assertEqual(grip.getpixel((8 * 4, 8 * 4)), 0)
        for x, y in [(31, 31), (40, 40), (47, 47)]:
            self.assertGreater(grip.getpixel((x * 4, y * 4)), 240)

    def test_lesezeichen_kontur_und_transparenz(self):
        import io
        # Alle Varianten verwenden dieselbe Kontur, keine Seite oder Buchfläche.
        keys = ['g33-lesezeichen-gruen'] + [f'g33-lesezeichen-{kind}-{variant}'
                 for kind in ('rand', 'gefuellt') for variant in ('schwarz', 'weiss')]
        green = (ROOT / 'Normal/SVG/G33/g33-lesezeichen-gruen.svg').read_text()
        self.assertNotIn(generate.star_round(32, 27, 6, 3), green)
        self.assertIn('stroke-dasharray="1 3"', green)
        self.assertNotIn('M26 32C25 24 31 20 39 20', green)
        for key in keys:
            svg = (ROOT / f'Normal/SVG/G33/{key}.svg').read_text()
            self.assertIn(generate.BOOKMARK_RIBBON, svg)
            alpha = Image.open(ROOT / f'Normal/PNG/256/G33/{key}.png').getchannel('A')
            for x, y in [(8, 30), (55, 30), (32, 54), (5, 5)]:
                self.assertEqual(alpha.getpixel((x * 4, y * 4)), 0, key)
            for x, y in [(17, 30), (47, 35), (32, 8)]:
                self.assertGreater(alpha.getpixel((x * 4, y * 4)), 240, key)
        for variant in ('schwarz', 'weiss'):
            paths = [ROOT / f'Normal/PNG/256/G33/g33-lesezeichen-{kind}-{variant}.png'
                     for kind in ('rand', 'gefuellt')]
            outline, filled = [Image.open(path).getchannel('A') for path in paths]
            for x, y in [(17, 30), (47, 35), (32, 8)]:
                self.assertGreater(outline.getpixel((x * 4, y * 4)), 240)
                self.assertGreater(filled.getpixel((x * 4, y * 4)), 240)
            # 25 % transparent bedeutet 75 % Deckkraft im Inneren.
            for x, y in [(25, 20), (32, 35), (40, 40)]:
                self.assertEqual(outline.getpixel((x * 4, y * 4)), 0)
                self.assertIn(filled.getpixel((x * 4, y * 4)), range(189, 194))
            for kind, png_alpha in zip(('rand', 'gefuellt'), (outline, filled)):
                svg = (ROOT / f'Normal/SVG/G33/g33-lesezeichen-{kind}-{variant}.svg').read_bytes()
                svg_alpha = Image.open(io.BytesIO(generate.raster(svg, 256, 256))).convert('RGBA').getchannel('A')
                for x, y in [(25, 20), (32, 35), (17, 30), (5, 5), (32, 54)]:
                    self.assertLessEqual(abs(svg_alpha.getpixel((x*4, y*4)) - png_alpha.getpixel((x*4, y*4))), 2)

    def test_lesezeichen_loeschen(self):
        import xml.etree.ElementTree as ET
        green_path = ROOT / 'Normal/SVG/G33/g33-lesezeichen-gruen.svg'
        red_path = ROOT / 'Normal/SVG/G33/g33-lesezeichen-loeschen-rot.svg'
        ns = {'svg': 'http://www.w3.org/2000/svg'}
        green = ET.parse(green_path).getroot().findall('.//svg:path', ns)
        red = ET.parse(red_path).getroot().findall('.//svg:path', ns)
        # Identische Geometrie und Details, dann der zusätzliche Löschstrich.
        self.assertEqual([p.get('d') for p in red[:-2]], [p.get('d') for p in green])
        self.assertEqual([p.get('d') for p in red[-2:]], ['M12 52L52 12'] * 2)
        self.assertEqual(red[0].get('fill'), generate.PAL['rot'][1])
        self.assertEqual(generate.varianten('S'), ['rot'])
        alpha = Image.open(ROOT / 'Normal/PNG/256/G33/g33-lesezeichen-loeschen-rot.png').getchannel('A')
        self.assertGreater(alpha.getpixel((32 * 4, 32 * 4)), 240)
        self.assertEqual(alpha.getpixel((0, 0)), 0)

    def test_mehr_punkte_in_mono_sichtbar(self):
        for variant in ('schwarz', 'weiss'):
            alpha = Image.open(ROOT / 'Normal/PNG/256/G30' / f'g30-mehr-{variant}.png').getchannel('A')
            for x in (19, 32, 45):
                self.assertLess(alpha.getpixel((x * 4, 32 * 4)), 20)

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

    def test_dokumente_und_ki(self):
        name, items = generate.GROUPS[43]
        self.assertEqual(name, 'Dokumente & KI')
        self.assertEqual([slug for slug, _, _, _ in items],
                         ['dokument-importieren', 'in-anderem-dokument-importieren',
                          'als-bild-einfuegen', 'als-hintergrund-vorlage', 'ki-assistent'])
        self.assertTrue(all(code == '13' for slug, _, _, code in items
                            if slug != 'als-hintergrund-vorlage'))
        for slug, _, _, code in items:
            variants = generate.varianten(code)
            self.assertIn('farbe' if slug != 'als-hintergrund-vorlage' else 'gruen', variants)
            for variant in variants:
                self.assertTrue((ROOT / 'Normal/PNG/256/G44' / f'g44-{slug}-{variant}.png').exists())
        svgs = [(ROOT / 'Normal/SVG/G44' / f'g44-{slug}-farbe.svg').read_text()
                for slug, _, _, code in items if '3' in code]
        self.assertEqual(len(set(svgs)), len(svgs))
        for slug, _, _, code in items:
            if code != '13':
                continue
            farbe = Image.open(ROOT / 'Normal/PNG/64/G44' / f'g44-{slug}-farbe.png').convert('RGBA')
            gruen = Image.open(ROOT / 'Normal/PNG/64/G44' / f'g44-{slug}-gruen.png').convert('RGBA')
            self.assertIsNotNone(ImageChops.difference(farbe.convert('RGB'), gruen.convert('RGB')).getbbox(), slug)
        # Die bestehenden Seiten-über/unterhalb-Icons behalten *1 und erhalten eine echte *3-Palette.
        for slug in ('seite-oberhalb-einfuegen', 'seite-unterhalb-einfuegen'):
            self.assertEqual(generate.varianten(dict((it[0], it[3]) for it in generate.GROUPS[33][1])[slug]),
                             ['farbe', 'gruen'])
            farbe = Image.open(ROOT / 'Normal/PNG/64/G34' / f'g34-{slug}-farbe.png').convert('RGBA')
            gruen = Image.open(ROOT / 'Normal/PNG/64/G34' / f'g34-{slug}-gruen.png').convert('RGBA')
            self.assertIsNotNone(ImageChops.difference(farbe.convert('RGB'), gruen.convert('RGB')).getbbox(), slug)

    def test_special_glas(self):
        name, items = generate.GROUPS[44]
        self.assertEqual(name, 'Special · Glas')
        self.assertEqual(len(items), 13)
        self.assertTrue(all(palette == 'glas' and code == 'G' for _, _, palette, code in items))
        self.assertEqual(generate.varianten('G'), ['glas'])
        for slug, _, _, _ in items:
            key = f'g45-{slug}-glas'
            quelldatei = ROOT / 'Beta/Glas-Quellen' / f'{slug.split("--")[0]}.png'
            if not quelldatei.exists():
                continue
            quelle = Image.open(quelldatei)
            self.assertEqual(quelle.size, (256, 256), slug)
            rgba = quelle.convert('RGBA')
            self.assertEqual(rgba.getpixel((0, 0))[3], 0, slug)
            self.assertIsNotNone(rgba.getchannel('A').getbbox(), slug)
            left, top, right, bottom = rgba.getchannel('A').getbbox()
            self.assertGreater(right - left, 180, slug)
            self.assertGreater(bottom - top, 180, slug)
            for size in generate.GROESSEN:
                im = Image.open(ROOT / 'Normal/PNG' / str(size) / 'G45' / f'{key}.png').convert('RGBA')
                self.assertEqual(im.size, (size, size), slug)
                self.assertEqual(im.getpixel((0, 0))[3], 0, slug)
                self.assertIsNotNone(im.getchannel('A').getbbox(), slug)
            self.assertEqual(sorted(p.name for p in
                             (ROOT / 'Normal/Blattwerk.xcassets' / f'{key}.imageset').glob('*.png')),
                             [f'{key}@{n}x.png' for n in (1, 2, 3)])
        self.assertIn('ki-assistent--glas', {slug for slug, _, _, _ in items})

    def test_drei_icon_ueberarbeitungen(self):
        restore = generate.bicon('wiederherstellen')
        self.assertIn('M13 28H51L47 54', restore)  # Papierkorb statt Share-/Undo-Symbol.
        self.assertIn('M22 5H38', restore)  # Wiederkehrendes Dokument ragt aus dem Korb.
        self.assertIn('M25 35v14m7-14v14m7-14v14', restore)
        self.assertNotIn('cx="47" cy="47"', restore)
        end = generate.bicon('seite-am-dokumentende-einfuegen')
        below = generate.bicon('seite-unterhalb-einfuegen')
        self.assertIn('M20 3H41', end)
        self.assertIn('M20 25H41', end)  # Zwei separat untereinanderliegende Seiten.
        self.assertIn('stroke-dasharray="4 4"', end)
        self.assertIn('cx="32" cy="52" r="8.5"', end)
        self.assertIn('stroke-dasharray="4 4"', below)
        self.assertEqual(generate.BETA_GROUPS[1][1][1][2], 'honey')
        content = generate.bicon('inhalt-anzeigen')
        self.assertNotIn('M7 43q12-15', content)  # Kein Auge wie im Nur-Lesemodus.
        self.assertIn('x="17" y="27" width="13" height="12"', content)

    def test_schnelluebersicht_neue_icons(self):
        page = (ROOT / 'Neue-Icons.html').read_text()
        self.assertEqual(page.count('<article class="card"'), 58)
        for label in ('Wiederherstellen', 'YouTube', 'Web Mini Browser', 'Inhalt anzeigen',
                      'Als neue Seite einfügen', 'Beim Ende des Dokuments einfügen'):
            self.assertIn(label, page)
        self.assertIn('Nach Normal übernommen', page)
        self.assertIn('Neue *3-Varianten', page)
        self.assertIn('data:image/svg+xml;base64,', page)
        self.assertIn('id="search"', page)
        self.assertIn('id="filter"', page)
        with Image.open(ROOT / 'Neue-Icons-Kontaktbogen.png') as sheet:
            self.assertEqual(sheet.size, (1560, 2154))

    def test_alle_beta_exporte(self):
        groups = ([('Normal', i, group) for i, group in enumerate(generate.GROUPS, 1) if i >= 19]
                  + [('Beta', i, group) for i, group in enumerate(generate.BETA_GROUPS, 1)])
        for area, number, (_, items) in groups:
            tag = f'B{number:02}' if area == 'Beta' else f'G{number:02}'
            for slug, _, palette, code in items:
                if code == 'G':
                    continue  # Glas-Serie: eigener Exportpfad, eigene Prüfung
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
