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

Die bisherigen Beta-Motive liegen jetzt in `Normal/G30` (Navigation & Teilen),
`Normal/G31` (Umwandeln) und `Normal/G32` (Bedienelemente). Ihre bisherigen
Varianten und Geometrien bleiben erhalten; die Dateipräfixe ändern sich.

Das grüne Lesezeichen liegt als freistehendes Band in `Beta/B01`. Dazu kommen
zwei `*2`-Motive mit derselben Kontur: nur Rand und gefüllt mit 25 % Transparenz
(75 % Deckkraft). Das durchgestrichene rote Lesezeichen zum Löschen ist `*S`.
`Beta/B02` enthält ein Plus und einen diagonalen Greifer für
Fenstergrößen, jeweils `*2` (Schwarz und Weiß).
