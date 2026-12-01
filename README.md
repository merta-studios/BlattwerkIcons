# BlattwerkIcons

Icon-Atlas für die iPad-Notizapp **Blattwerk**: freigestellte Vektor-Piktogramme,
skriptbasiert erzeugt (kein generatives Bildmaterial), in zwei Bereichen organisiert.

| Ordner | Inhalt |
|---|---|
| [`Normal/`](Normal/) | freigegebene Motive, Gruppen G01–G32 — der Stand für die App |
| [`Beta/`](Beta/) | neue Motive in Arbeit, Gruppen B01–… — **nicht freigegeben** |
| [`STILGUIDE.md`](STILGUIDE.md) | visuelle Grammatik: Raster, Konturen, Paletten, Abnahme |
| [`AGENTS.md`](AGENTS.md) | Arbeitsregeln: Stern-Codes (`*1 *2 *3 *S`), Beta-Policy, Freigabe-Ablauf |

## Kurzüberblick

- **Stern-Codes** steuern die Varianten eines Motivs: `*1` grün (mehrere Grüntöne),
  `*2` schwarz + weiß, `*3` farbenfroh, `*S` Sonderfarbe (rot). Kombinationen wie `*12`.
- **Beta bleibt Beta:** Neues landet in `Beta/`; Übernahme nach `Normal/` nur auf
  ausdrückliche Anweisung (siehe `AGENTS.md`).
- Alles wird aus [`generate.py`](generate.py) erzeugt:

  ```bash
  python -m pip install pillow cairosvg   # oder: pillow resvg-py
  python generate.py                      # beide Bereiche
  python generate.py beta                 # nur Beta/
  ```

  Ergebnis je Bereich: `SVG/`, `PNG/{32,64,96,256}/`, Xcode-Katalog, `Vorschau.html`, `INDEX.md`.

## Vorschau

`Normal/Vorschau.html` und `Beta/Vorschau.html` sind offline-fähige Atlanten
(Icon-Daten als Daten-URIs eingebettet) mit Filter nach Variante.

## Tests

Nach dem Erzeugen überprüft `python -m unittest discover -s tests` die Stern-Codes,
Beta-Exporte, Transparenz und Monochrom-Masken. Sechs zuvor freigegebene Beta-Motive liegen in
`Normal/G17`; die 19 zuletzt übernommenen Beta-Motive in `Normal/G18`. Bestehende Duplikate wie
„Duplizieren“ und „Bild zuschneiden“ bleiben erhalten.

Die fünf bisherigen Beta-Motive „Wiedergabe & Zeit“ liegen nun in `Normal/G29`.
Die früheren Beta-Gruppen B01–B03 (Navigation & Teilen `*123`, Umwandeln `*12`,
Bedienelemente `*2`) liegen nun als `Normal/G30–G32` in Normal.

`Beta/B01` enthält das Lesezeichen in zwei Zuständen — jeweils nur das Band selbst,
freistehend, mittig und breit (36 von 64 Einheiten), ohne Zettel dahinter. Beide
teilen sich denselben Winkel quer über das untere Viertel:
`lesezeichen` ausgewählt (`*1` grün: heller Kopf, mittlere Bahn, heller Saum, tiefes
Fußviertel) und `lesezeichen-inaktiv` nicht angeklickt (`*2` schwarz + weiß, nur das
Fußviertel ist deckend — die übrigen drei Viertel bleiben transparent, für Light/Dark Mode).
