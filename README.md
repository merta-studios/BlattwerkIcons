# BlattwerkIcons

Icon-Atlas für die iPad-Notizapp **Blattwerk**: freigestellte Vektor-Piktogramme,
skriptbasiert erzeugt (kein generatives Bildmaterial), organisiert in freigegebene und neue Motive.

| Ordner | Inhalt |
|---|---|
| [`Neue-Icons.html`](Neue-Icons.html) | kompakte, filterbare Schnellübersicht der zuletzt neuen/übernommenen Motive |
| [`Normal/`](Normal/) | freigegebene Motive, Gruppen G01–G45 — Stand für die App |
| [`Beta/`](Beta/) | neue Motive in Arbeit, Gruppen B01–B03 — **nicht freigegeben** |
| [`STILGUIDE.md`](STILGUIDE.md) | visuelle Grammatik: Raster, Konturen, Paletten, Abnahme |
| [`AGENTS.md`](AGENTS.md) | Arbeitsregeln: Stern-Codes (`*1 *2 *3 *S`), Beta-Policy, Freigabe-Ablauf |

## Kurzüberblick

- **Stern-Codes** steuern die Varianten eines Motivs: `*1` grün, `*2` schwarz + weiß,
  `*3` farbenfroh, `*S` Sonderfarbe (rot). Kombinationen wie `*13` exportieren beide genannten Stile.
- **Beta bleibt Beta:** Neues landet in `Beta/`; Übernahme nach `Normal/` nur auf ausdrückliche
  Anweisung (siehe `AGENTS.md`).
- Alles wird aus [`generate.py`](generate.py) erzeugt:

  ```bash
  python -m pip install pillow cairosvg   # oder: pillow resvg-py
  python generate.py                      # beide Bereiche
  python generate.py beta                 # nur Beta/
  ```

  Ergebnis je Bereich: `SVG/`, `PNG/{32,64,96,256}/`, Xcode-Katalog, `Vorschau.html`, `INDEX.md`.

## Vorschau und Tests

`Normal/Vorschau.html` und `Beta/Vorschau.html` sind offline-fähige Atlanten mit Filter nach Variante.
Nach dem Erzeugen prüft `python -m unittest discover -s tests` Stern-Codes, Transfers, Geometrie,
Transparenz und Monochrom-Masken.

## Letzte Übernahme und neue Beta-Arbeiten

Auf Owner-Anweisung wurden alle damaligen Beta-Gruppen B01–B07 nach Normal/G39–G45 übernommen.
Das umfasst Ansicht/Fenster, Dateien/Favoriten, Verschieben/Notizen, weitere Aktionen, Wissen & Alltag,
Dokumente & KI sowie die vorhandenen Special-Glas-Motive. Die drei Glas-Vorlagen, die noch fehlen
(Haken, Menü und Pfeil nach unten), bleiben ohne Export, bis ihre Quelle vorhanden ist.
Für Import in dieses/anderes Dokument, Als Bild einfügen und KI-Assistent gibt es nun zusätzlich
`*3` neben den bisherigen grünen Varianten; die *3-Farben nutzen jeweils eine passende Serienpalette.
Die Seitenaktionen „oberhalb“ und „unterhalb einfügen“ haben ebenfalls *3 zusätzlich zu *1.

Neu in Beta sind Wiederherstellen (`*1`), Als neue Seite einfügen (`*3`), Beim Ende des Dokuments
einfügen (`*3`), YouTube (`*3`), Web Mini Browser (`*3`) und Inhalt anzeigen (`*13`, also *1 + *3).
