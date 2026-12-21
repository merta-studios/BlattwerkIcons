# Blattwerk · Stilhandbuch für weitere Icons

**Auftrag an den nächsten Agenten:** Erweitere diese iPad-Notizwerkzeuge durch geskriptete Vektorgeometrie, nicht durch generative Bilder, Emoji, Icon-Fonts oder nachgezeichnete Screenshots. Alle Icons sind freigestellte Piktogramme. Sie sind keine quadratischen App-Logos mit Hintergrundplatte. Die quadratische Fläche ist nur das Koordinatensystem.

**Zwei Bereiche:** `Normal/` führt die freigegebenen Motive (Gruppen G01–G45), `Beta/` alles Neue
(Gruppen B01–…). Neue Motive werden **immer** in `Beta/` angelegt und nur auf ausdrückliche
Anweisung des Owners nach `Normal/` übernommen. Welche Varianten ein Motiv bekommt, sagt sein
**Stern-Code**: `*1` grün in mehreren Grüntönen, `*2` schwarz + weiß, `*3` farbenfroh, `*S`
Sonderfarbe (rot), Kombinationen wie `*12`. Regeln, Codes und Freigabe-Ablauf stehen in
[`AGENTS.md`](AGENTS.md).

## Visuelle Grammatik

- **Raster:** `viewBox="0 0 64 64"`. Optische Mitte bei (32,32), typischer Motivumfang 42–50 Einheiten, meist mindestens 5 Einheiten Rand. Sehr schmale Schreibgeräte dürfen länger sein. Die tatsächliche Fußfläche nicht zwanghaft auf dieselbe Breite skalieren.
- **Silhouette zuerst:** An einem prägnanten Merkmal muss man das Werkzeug schon bei 32 pt erkennen: Spalt und Luftloch beim Füller, Clip beim Kuli, weiche geschwungene Spitze beim Pinsel. Verwende nur Details, die eine Funktion, eine Materialkante oder eine Überlappung erklären.
- **Kontur:** 2,6 Einheiten in dunkler, zur Körperfarbe passender Tinte. Innenkonturen 1,6–2,3; wichtige Gestenlinien bis 3,6. Runde Kappen und Verbindungen. Normale Ecken mit 2–5 Einheiten Radius, scharf belassene Papierfalze, Federn und Bleistiftspitzen. Kein Außen-Schatten, Glow, Farbverlauf oder 3D-Rendering.
- **Lage:** Dokumente und Bedienelemente stehen gerade. Handgeräte meist aufrecht konstruieren und um **+38° um (32,32)** drehen: Spitze links unten, Schaft rechts oben. Flache Blockradierer ca. +42°. Gestapelte Blätter hinten maximal 9° drehen.
- **Farbflächen:** Eine helle Papier- oder Materialfläche, eine kräftige Körperfarbe und dunkle Kontur. Höchstens ein Akzent (z. B. goldene Manschette), ein kurzer Lichtstrich. Überlappende Flächen besitzen klare Kanten; Grün ist Leitfarbe, kein Zwang für jedes Material.
- **Monochrom:** Genau **eine** sichtbare RGB-Farbe: `#000000` oder `#FFFFFF`. Innenlichter, Fenster und Aussparungen sind transparent, nicht mit der Gegenfarbe gefüllt. Beide Varianten haben dieselbe Alphamaske. Auf beliebigen Hintergründen darf keine weiße bzw. schwarze Platte erscheinen.

## Verbindliche Palette · sRGB

| Palette | I · Kontur | B · Körper | L · hell | M · Schatten | H · Licht | A · Akzent | D · Detail |
|---|---|---|---|---|---|---|---|
| fern | #174C40 | #58BD8B | #D5F2CF | #328862 | #F5FFF0 | #DBEC79 | #255E49 |
| cobalt | #29476A | #609CDE | #D7EAFF | #477CB6 | #F4FAFF | #F6C770 | #345978 |
| iris | #493D70 | #AC92D8 | #E8DDF8 | #8269B5 | #FCF6FF | #FFD589 | #63508B |
| coral | #703E4A | #ED98A0 | #FFE0D4 | #CF7685 | #FFF5E9 | #FFC979 | #965660 |
| honey | #624D2D | #EAC365 | #FFF0BC | #CC9845 | #FFFAE3 | #F39C71 | #876936 |
| sea | #28555C | #63BCB6 | #D1EEEB | #418F94 | #F3FFFB | #F4C775 | #346D74 |
| ember | #743D34 | #EE876A | #FFDFB9 | #C46552 | #FFF5D8 | #FFCF62 | #94503E |
| pin | #743D34 | #D94742 | #FFDFB9 | #B83C38 | #FFF5D8 | #FFCF62 | #94503E |
| rot\* | #6B1F22 | #DE4A4A | #FFDFDA | #B03A3A | #FFF5F3 | #F2C57C | #8A2E2E |

\* `rot` ist eine Sonderpalette außerhalb der Serienfarben, reserviert für den Stern-Code `*S`
(destruktive Aktionen wie Löschen). Nie für reguläre Motive verwenden.

### Special: Glas (`*G`) — freigegebene Ausnahme

Auf ausdrückliche Owner-Anweisung wurden die früheren **B07 · Special · Glas**-Motive als
Gruppe **G45** nach Normal übernommen. Sie sind die Ausnahme von der Vektorregel: KI-Bilder im
Glas-Cyberpunk-Stil (dunkle Rauchglasplatte, Neonkante von Cyan nach Magenta, leuchtendes
Glas-Symbol), freigestellt und mit **echter Transparenz** — keine eingebackene Platte, kein
Schachbrett, PNG mit Alphakanal in 32/64/96/256 px plus Imageset.

- Erzeugung: `tools/glas_verarbeitung.py` schreibt normierte 256-px-Quellen nach
  `Beta/Glas-Quellen/`; `generate.py` exportiert daraus die G45-Variante `glas` (`*G`).
  Drei noch fehlende Vorlagen (Haken, Menü und Pfeil nach unten) werden übersprungen.
- Motivanteil 216/256 px (≈ 54/64 Einheiten), damit die Kachel neben den Vektor-Icons sitzt.
- Kontrast: Die Platte ist dunkel und funktioniert auf hellem wie dunklem Grund; in der
  Vorschau liegt sie auf einem dunklen Feld (`.well .glas`).
- Diese Ausnahme gilt ausschließlich für die übernommenen Glas-Motive in G45. Alle anderen Bereiche bleiben bei den Regeln oben
  (keine Platte, keine Verläufe, kein Glow).

Die Palette `pin` ist für die ausdrücklich rot gewünschte Stecknadel (`*23`) vorgesehen; sie ist eine reguläre Farbvariante und nicht die destruktive Sondervariante `*S`.

`F` bezeichnet ein Detail **auf gefülltem Körper**: im Farbsatz Konturtinte, in Mono ausgespart (z. B. Stickeraugen). In der Luminanzmaske sind I/B/M/D deckend, L/H/A/F ausgespart. Neue Motive immer in Mono prüfen: Benachbarte Flächen dürfen nicht zu einem unlesbaren Block verschmelzen.

## Welche Varianten gehören wohin?

| Gruppe | Familie | Code | Exporte pro Motiv |
|---|---|---|---|
| G01 | Werkzeugleiste | \*23 | farbe, schwarz, weiss |
| G02 | Seiten | \*1 | gruen (Palette fern) |
| G03 | Schreibspitzen | \*23 | farbe, schwarz, weiss |
| G04 | Zeichenwerkzeuge | \*23 | farbe, schwarz, weiss |
| G05 | Radierer | \*3 | farbe |
| G06 | Verlauf | \*2 | schwarz, weiss |
| G07 | App-Navigation | \*2 | schwarz, weiss |
| G08–G11 | Ehemals Beta: Bearbeiten, Ebenen, Umwandeln, Objekte & Aufnahme | meist \*1 | gruen; `loeschen` trägt \*S → rot |
| G12–G16 | Ehemals Beta: Ansicht & Werkzeuge, Seiten, Organisation, Einstellungen & Export, Zeichnen | meist \*1; Lineal, Zoom, Stoppuhr \*23; Einstellungen, PDF \*12; Seite leeren \*S → rot | gruen bzw. Farbe/Schwarz/Weiß |
| G17 | Früher übernommene Beta-Motive: Duplizieren, Verschieben, Einklappen und Ausklappen | \*1 | gruen |
| G18 | Übernommene Beta-Motive: Bearbeiten, Tabelle, Text, Einfügen und Aufnahme | \*1, \*2, \*12 oder \*23 | laut Stern-Code |
| G19–G28 | Übernommene Beta-Motive: Tabellen-Mono, Kurven/Linien, Hinzufügen/Verschieben, Blitz, Textfeld-Stil, kräftigere Verlaufspfeile, Stiftdicke-Mono, Zoom-Fenster, ausblendende Zoom-Handschrift und Linienanfang/-ende | \*1, \*2, \*12 oder \*32 | laut Stern-Code |
| G29 | Wiedergabe & Zeit: Play, Pause, Timer, Stoppuhr, Kreuz (Schließen) | \*1 | gruen (Palette fern) |
| G30 | Navigation & Teilen | \*123 | gruen, farbe, schwarz, weiss |
| G31 | Umwandeln | \*12 | gruen, schwarz, weiss |
| G32 | Pfeile & Bedienelemente, jetzt mit Plus und Fenster-Greifer | \*2 | schwarz, weiss |
| G33 | Lesezeichen: Band, zwei Konturvarianten und Löschen | \*1, \*2 bzw. \*S | gruen, schwarz, weiss bzw. rot |
| G34 | Übernommene Beta-Motive: Seiten verschieben/einfügen, Gliederung, Export und Fenster | \*1 bzw. \*13 für Oberhalb/Unterhalb | gruen und ergänzend farbe |
| G39–G45 | Übernommene Beta-Gruppen B01–B07: Ansicht/Fenster, Dateien, Aktionen, Wissen & Alltag, Dokumente & KI, Special · Glas | bestehende Codes; Dokumente/KI \*13 | laut Stern-Code |
| Ehemals B07 / jetzt G45 | Special · Glas: Agent, Anhang, Nutzungslimit, Absenden, Kopieren, Haken, Menü, Pfeile, KI-Assistent, Einstellungen, API Key, Zurück, Nach unten | \*G | glas |
| B01–B03 | Neue Beta-Icons: Wiederherstellen, neue Seite/Ende einfügen, YouTube, Web Mini Browser, Inhalt anzeigen | \*1, \*3 oder \*13 | gruen bzw. farbe |

Bei G30 wird für die farbige Variante eine eigene Serienpalette aus
`NAVIGATION_FARBPALETTEN` verwendet; Grün bleibt `fern`. Das gefüllte Lesezeichen (G33)
besitzt auf ausdrücklichen Wunsch eine zu 25 % transparente Füllung (75 % Deckkraft)
und dieselbe deckende Kontur wie die Randvariante.

Die Codes sind in `generate.py` je Motiv hinterlegt und erzeugen die Exportliste automatisch
(Reihenfolge: farbe, gruen, rot, schwarz, weiss). Bedeutung der Codes: AGENTS.md §3.

**Verwandt, nicht identisch:** „Formen“ in G01 ist das Menü für mehrere geometrische Objekte; „Formen“ in G04 ist ein Zeichenwerkzeug (Dreiecklineal mit Kreis). Ebenso sind Werkzeugwahl „Radiergummi“ und die drei Radierertypen getrennte Motive.

## Umsetzung & Übergabe

1. Wenn das Pack vorliegt, verwende `generate.py` als geometrische Referenz. Zeichne ein neues Motiv in `icon(k)` aus `p` (Pfad), `r` (Rechteck), `c` (Kreis), `line`, `tilt` oder `group`. Nur die obigen Farbrollen einsetzen. Beispiel für das Prinzip: `r(14,12,36,40,4,'L') + line('M21 24h22m-22 7h14','D',2)` ergibt ein Blatt mit zwei Textzeilen.
2. Füge in `generate.py` **einen** Eintrag `(slug, deutscher Anzeigename, Palette, Stern-Code)` hinzu — Neues in `BETA_GROUPS`, Freigegebenes in `GROUPS`. Der Stern-Code steuert die Exporte. Slugs: Kleinbuchstaben, Bindestriche, `ae/oe/ue/ss`. Schlüssel z. B. `g03-fueller-farbe` bzw. `b01-ausschneiden-gruen`. Bestehende Slugs nicht umbenennen.
3. Python 3 und Pillow installieren; Renderer ist CairoSVG (`python -m pip install pillow cairosvg`; Cairo muss systemweit verfügbar sein). Fehlt das System-Cairo, nutzt das Skript automatisch den Fallback `resvg-py` (`python -m pip install pillow resvg-py`) — geometrisch identisch. Im Pack `python generate.py [normal|beta]` ausführen. SVG, PNG (32/64/96/256), Xcode-Katalog, `Vorschau.html` und `INDEX.md` werden je Bereich unter `Normal/` bzw. `Beta/` erzeugt, verwaiste Dateien räumt das Skript auf. `vorschau.template` neben dem Skript lassen; Footer-Zähler und Index schreibt das Skript selbst.
4. **Ohne Quelldateien:** Dieselben Geometrie-, Farb- und Namensregeln in einem neuen Skript verwenden. Füllungen und Aussparungen mit einer SVG-Luminanzmaske oder zusammengesetzten Pfaden trennen, keine Hintergrundfarbe setzen. PNGs mit Alphakanal ausgeben. Nicht jeden Pfad einfach global umfärben: Dadurch verschwinden Innendetails.
5. **Abnahme:** Alle Varianten bei 24 und 32 pt visuell prüfen. Ist die Silhouette lesbar? Unterscheiden sich verwandte Werkzeuge? Prüfe quadratische Maße, freie Außenkanten, gleiche Ausrichtung, keine angeschnittenen Konturen, echte Transparenz sowie Weiß auf Dunkel und Schwarz auf Hell. Bei einem neuen Icon die Variantenzahl ausschließlich nach seinem Stern-Code wählen. Prüfpfad: die Offline-Vorschau des jeweiligen Bereichs (`Normal/Vorschau.html`, `Beta/Vorschau.html`).

## In der App

`Blattwerk.xcassets` in das Xcode-Projekt aufnehmen und dem App-Target zuordnen. Beispiel: `Image("g03-fueller-farbe").renderingMode(.original)` in SwiftUI. Das Set nutzt 32 pt als Nenngröße mit 32/64/96 px bei 1×/2×/3×. Für farbige Icons Originalfarben beibehalten. Weiß auf dunklen, Schwarz auf hellen Flächen einsetzen. Der 256-px-Export ist für größere Darstellungen vorgesehen; für weitere Größen vom SVG ausgehen. Eine Toolbar-Schaltfläche kann eine größere Trefferfläche als ihr sichtbares Icon haben (z. B. 44 × 44 pt).
