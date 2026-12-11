#!/usr/bin/env python3
"""Schnelle Sichtprüfung einzelner Motive ohne den kompletten Export.

Aufruf:  python tools/preview_motive.py [--area Beta|Normal] [--size 256] slug [slug …]
Schreibt ein Kontaktblatt nach /tmp (oder --out) und rastet jedes Motiv.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import generate  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def render(area: str, slug: str, palette: str, code: str, size: int = 256) -> list[Image.Image]:
    tag = generate.AREAS[area]['tag']
    glyph = generate.AREAS[area]['glyph']
    out = []
    for v in generate.varianten(code):
        key = f'{tag.lower()}-{slug}-{v}'
        ism = v in ('schwarz', 'weiss')
        farbpalette = palette
        if tag == 'G30' and area == 'Normal' and v == 'farbe':
            farbpalette = generate.NAVIGATION_FARBPALETTEN.get(slug, palette)
        generate.colors = generate.MONO.copy() if ism else dict(zip(generate.KEYS, generate.PAL[farbpalette]))
        generate.colors['F'] = 'black' if ism else generate.colors['I']
        layers = generate.paint(glyph(slug))
        if ism:
            ink = '#000000' if v == 'schwarz' else '#ffffff'
            body = (f'<defs><mask id="m-{key}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
                    f'{layers}</mask></defs><rect width="64" height="64" fill="{ink}" mask="url(#m-{key})"/>')
        else:
            body = layers
        svg = generate.HEADER + body + '</svg>'
        img = Image.open(__import__('io').BytesIO(generate.raster(svg.encode(), 768, 768))).convert('RGBA')
        if ism:
            alpha = img.convert('L')
            img = Image.new('RGBA', img.size, ink)
            img.putalpha(alpha)
        out.append(img.resize((size, size), Image.Resampling.LANCZOS))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('slugs', nargs='+')
    ap.add_argument('--area', default='Beta')
    ap.add_argument('--size', type=int, default=192)
    ap.add_argument('--out', default='/tmp/preview')
    args = ap.parse_args()
    table = {(s, p, c) for _, items in generate.AREAS[args.area]['groups'] for s, _, p, c in items}
    known = {s: (p, c) for s, p, c in table}
    tiles = []
    for slug in args.slugs:
        palette, code = known[slug]
        tiles.append((slug, render(args.area, slug, palette, code, args.size)))
    gap, pad = 14, 12
    width = sum(len(imgs) * (args.size + gap) for _, imgs in tiles) + gap
    height = args.size + 2 * pad + 22
    for bg, name in [((246, 245, 238, 255), 'light'), ((26, 29, 37, 255), 'dark')]:
        sheet = Image.new('RGBA', (max(width, 200), height), bg)
        x = gap
        for _, imgs in tiles:
            for im in imgs:
                sheet.alpha_composite(im, (x, pad))
                x += args.size + gap
        sheet.convert('RGB').save(f'{args.out}-{name}.png')
    print(' →', f'{args.out}-light.png', '|', f'{args.out}-dark.png')


if __name__ == '__main__':
    main()
