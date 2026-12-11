# BlattwerkIcons

Icon-Atlas für die iPad-Notizapp **Blattwerk**: freigestellte Vektor-Piktogramme,
skriptbasiert erzeugt (kein generatives Bildmaterial), in zwei Bereichen organisiert.

| Ordner | Inhalt |
|---|---|
| [`Normal/`](Normal/) | freigegebene Motive, Gruppen G01–G34 — der Stand für die App |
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
Auf ausdrückliche Anweisung wurden zuletzt die Lesezeichen nach `Normal/G33`
übernommen (freistehendes Band `*1`, Rand und 25 % transparent gefüllt `*2`,
durchgestrichenes rotes Lesezeichen `*S`); Plus und Fenster-Greifer (`*2`)
sind in `Normal/G32` gewandert.

Die sechs vorherigen Beta-Motive aus `B01`–`B03` wurden auf ausdrückliche Anweisung
nach `Normal/G34` übernommen: Bewegen in …, Seite oberhalb/unterhalb einfügen,
Seite zur Gliederung hinzufügen, Exportieren und In neuem Fenster öffnen.

Aktuelle Beta-Arbeiten sind in `B01`–`B04` vorbereitet: Notizbuch, Ordner,
Quicknote, Import, Plus Icon, Whiteboard, Filter, Stundenplan und Chat. Notizbuch,
Ordner, Quicknote, Import, Whiteboard, Stundenplan und Chat nutzen `*23`
(farbe + schwarz + weiss); Plus Icon und Filter nutzen `*12`
(gruen + schwarz + weiss). Alle Icons bleiben bis zur Freigabe in `Beta/`.

Neu in `Beta/B06 · Dokumente & KI` (alle `*1`, Palette fern): Import in dieses Dokument,
Import in ein anderes Dokument (mit Auswahlrahmen), Als Bild auf die Seite, Als Vorlage für
den Seitenhintergrund und KI-Assistent.

Neu in `Beta/B07 · Special · Glas` (Stern-Code `*G`, Variante `glas`): 13 freigestellte
KI-Bilder im Glas-Cyberpunk-Stil — Agent, Anhang, Nutzungslimit, Absenden, Kopieren, Haken,
Menü, Pfeil nach unten, KI-Assistent, Einstellungen, API Key, Zurück und Nach unten. Das ist
die einzige, ausdrücklich freigegebene Ausnahme von der Vektorregel (siehe `STILGUIDE.md`
„Special: Glas“). Die Vorlagen liegen nicht im Repo (`glas-raw/` ist ignoriert); die
freigestellten 256-px-Quellen unter `Beta/Glas-Quellen/` erzeugt
`python tools/glas_verarbeitung.py`.

Neu in `Beta/B05 · Wissen & Alltag`: 20 von Grund auf gezeichnete Kontur-Icons aus der
Referenz (Apfel, Atom, offenes Buch, Aktentasche, Taschenrechner, Balkendiagramm, Code,
Zahnrad, Gebäude, Geldschein, Reagenzglas, Doktorhut, Waage, Musiknoten, Mond & Stern,
Dokument, Palette, Smiley, Zirkel und Globus). Alle haben `*2` (je eine schwarze und weiße
Monoversion). Das rot gezeichnete, blau umrandete Schrägstrich-Symbol aus der Vorlage wurde
wie gewünscht ausgelassen.
