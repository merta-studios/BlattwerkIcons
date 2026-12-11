#!/usr/bin/env python3
"""Glas-Serie (Special): Green-Screen-Vorlagen zu transparenten PNGs freistellen.

Die Special-Serie ist die einzige Ausnahme von der Vektorregel (Freigabe des Owners):
Sie wird als KI-Bild erzeugt, aber mit **echter Transparenz** ausgeliefert.

Ablauf:
1. Vorlagen liegen als `glas-raw/raw-<slug>.png` (flächiger Green-Screen #00FF00,
   Platte füllt ca. 72 % der Leinwand). `glas-raw/` wird nicht versioniert.
2. Dieses Skript tastet den Green-Screen aus, füllt die Glasplatte als größten
   zusammenhängenden Bereich, rekonstruiert die Kanten ohne Grünstich und legt das
   Ergebnis quadratisch mit Rand auf 256 × 256 ab: `Beta/Glas-Quellen/<slug>.png`.
3. `python generate.py beta` exportiert daraus die Variante `glas`
   (PNG 32/64/96/256, SVG-Hülle, Imageset).

Aufruf:  python tools/glas_verarbeitung.py [slug …]   (ohne Argumente: alle)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'glas-raw'
OUT = ROOT / 'Beta' / 'Glas-Quellen'
KANTE = 256
PLATTE = 216          # Motivanteil auf 256 px entspricht ≈ 54/64 Einheiten (Stilguide)

SLUGS = [
    'agent', 'anhang', 'nutzungslimit', 'absenden', 'kopieren', 'haken', 'menue',
    'pfeil-nach-unten', 'ki-assistent', 'einstellungen', 'api-key', 'zurueck',
    'nach-unten',
]


def freistellen(pfad: Path) -> Image.Image:
    """Green-Screen entfernen, Glaskante glätten, Grünstich an der Kante herausrechnen."""
    a = np.asarray(Image.open(pfad).convert('RGB')).astype(np.float64)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    gruenheit = np.clip((g - np.maximum(r, b) - 10) / 40.0, 0, 1)   # 1 = reiner Green-Screen
    platte = gruenheit < 0.55
    platte = ndimage.binary_opening(platte, np.ones((5, 5)))
    lab, n = ndimage.label(platte)
    if n == 0:
        raise SystemExit(f'Keine Glasplatte gefunden: {pfad.name}')
    groessen = ndimage.sum(platte, lab, range(1, n + 1))
    maske = lab == (np.argmax(groessen) + 1)
    maske = ndimage.binary_fill_holes(maske)
    maske = ndimage.binary_closing(maske, np.ones((7, 7)))
    weich = Image.fromarray((maske * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    alpha = np.clip(np.asarray(weich).astype(np.float64) / 255.0 * 1.15, 0, 1)
    # Kanten entgrünen: beobachtete Farbe = alpha·Motiv + (1-alpha)·Green-Screen
    inv = np.clip(alpha, 1e-3, 1)
    motiv = np.clip((a - (1 - inv)[..., None] * np.array([0.0, 255.0, 0.0])) / inv[..., None], 0, 255)
    rgb = np.where((alpha >= 0.999)[..., None], a, motiv)
    rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    bild = Image.fromarray(rgba)
    ys, xs = np.where(alpha > 0.02)
    return bild.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def auf_leinwand(bild: Image.Image) -> Image.Image:
    """Motiv auf PLATTE px skalieren und mittig mit transparentem Rand auf 256 px setzen."""
    skala = PLATTE / max(bild.size)
    neu = bild.resize((max(1, round(bild.width * skala)), max(1, round(bild.height * skala))),
                      Image.Resampling.LANCZOS)
    leinwand = Image.new('RGBA', (KANTE, KANTE), (0, 0, 0, 0))
    leinwand.alpha_composite(neu, ((KANTE - neu.width) // 2, (KANTE - neu.height) // 2))
    return leinwand


def main(argv: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fehlend = []
    for slug in argv or SLUGS:
        quelle = RAW / f'raw-{slug}.png'
        if not quelle.exists():
            fehlend.append(slug)
            continue
        ziel = auf_leinwand(freistellen(quelle))
        ziel.save(OUT / f'{slug}.png', optimize=True)
        print(f'  {slug:24s} → {OUT.relative_to(ROOT)}/{slug}.png ({ziel.width}×{ziel.height})')
    if fehlend:
        print('  fehlende Vorlagen:', ', '.join(fehlend))


if __name__ == '__main__':
    main(sys.argv[1:])
