#!/usr/bin/env python3
"""Blattwerk · reproduzierbarer SVG/PNG/Asset-Export für `Normal/` und `Beta/`.

Aufruf:  python generate.py             beide Bereiche neu erzeugen
         python generate.py normal      nur Normal/ (G01…)
         python generate.py beta        nur Beta/   (B01…)

Regeln:  AGENTS.md    → Stern-Codes (*1 *2 *3 *S), Beta-Policy, Freigabe
         STILGUIDE.md → Geometrie, Paletten, Abnahme

Alles wird aus diesem Skript erzeugt; `SVG/`, `PNG/`, `*.xcassets/` und
`Vorschau.html` sind Artefakte. Dateien zu Motiven, die nicht mehr in den
Gruppentabellen stehen, werden beim Lauf entfernt (prune).
"""
from pathlib import Path
import base64, html, io, json, math, shutil, sys

from PIL import Image

ROOT = Path(__file__).resolve().parent
GROESSEN = (32, 64, 96, 256)

# ── Renderer ────────────────────────────────────────────────────────────────
# Kanonisch ist CairoSVG (System-Cairo nötig). Fehlt libcairo, springt resvg-py
# ein — reine Wheels, gleiche Geometrie, Abweichung < 1/255 pro Pixel.
def _renderer():
    try:
        import cairosvg
        return lambda b, w, h: cairosvg.svg2png(bytestring=b, output_width=w, output_height=h)
    except Exception:
        pass
    try:
        import resvg_py
        return lambda b, w, h: resvg_py.svg_to_bytes(svg_string=b.decode(), width=w, height=h)
    except Exception:
        pass
    sys.exit('Kein Renderer gefunden:  python -m pip install cairosvg   (Fallback: resvg-py)')
raster = _renderer()

# ── Farbrollen ──────────────────────────────────────────────────────────────
# I Kontur, B Körper, L Papier/hell, M Schatten, H Licht, A Akzent, D Detail
PAL = {
 'fern':    ('#174c40', '#58bd8b', '#d5f2cf', '#328862', '#f5fff0', '#dbec79', '#255e49'),
 'cobalt':  ('#29476a', '#609cde', '#d7eaff', '#477cb6', '#f4faff', '#f6c770', '#345978'),
 'iris':    ('#493d70', '#ac92d8', '#e8ddf8', '#8269b5', '#fcf6ff', '#ffd589', '#63508b'),
 'coral':   ('#703e4a', '#ed98a0', '#ffe0d4', '#cf7685', '#fff5e9', '#ffc979', '#965660'),
 'honey':   ('#624d2d', '#eac365', '#fff0bc', '#cc9845', '#fffae3', '#f39c71', '#876936'),
 'sea':     ('#28555c', '#63bcb6', '#d1eeeb', '#418f94', '#f3fffb', '#f4c775', '#346d74'),
 'ember':   ('#743d34', '#ee876a', '#ffdfb9', '#c46552', '#fff5d8', '#ffcf62', '#94503e'),
 # Rotbetonte Serienpalette für die ausdrücklich rot gewünschte Stecknadel (*23).
 'pin':     ('#743d34', '#d94742', '#ffdfb9', '#b83c38', '#fff5d8', '#ffcf62', '#94503e'),
 # Sonderpalette, nur für *S (destruktive Aktionen wie Löschen). Nie für reguläre Motive.
 'rot':     ('#6b1f22', '#de4a4a', '#ffdfda', '#b03a3a', '#fff5f3', '#f2c57c', '#8a2e2e'),
}
KEYS = 'IBLMHAD'
MONO = dict(zip(KEYS, ['white', 'white', 'black', 'white', 'black', 'black', 'white']))

# ── Stern-Codes (siehe AGENTS.md) ───────────────────────────────────────────
# *1 = nur Grün in mehreren Grüntönen   *2 = Schwarz + Weiß   *3 = farbig
# *S = Sonderfarbe (aktuell Rot)        Kombinationen: *12, *23, *123 …
STERN = {'1': ['gruen'], '2': ['schwarz', 'weiss'], '3': ['farbe'], 'S': ['rot'],
         # *G = Special „Glas“: freigestelltes KI-Bild mit echter Transparenz
         # (einzige Ausnahme von der Vektorregel, siehe STILGUIDE „Special: Glas“).
         'G': ['glas']}
REIHE = ['farbe', 'gruen', 'rot', 'schwarz', 'weiss', 'glas']
def varianten(code):
    out = []
    for z in str(code).upper():
        if z not in STERN:
            sys.exit(f'Unbekannter Stern-Code {z!r} in {code!r} — erlaubt: 1 2 3 S G')
        out += [v for v in STERN[z] if v not in out]
    return sorted(out, key=REIHE.index)

# ── Geometrie-Bausteine (Palette-Tokens, keine festen Farben) ───────────────
colors = {}
def col(k): return colors.get(k, k)
def attrs(f, s, w): return f'fill="{col(f)}" stroke="{col(s)}" stroke-width="{w}"'
def p(d, f='none', s='I', w=2.6, extra=''): return f'<path d="{d}" {attrs(f,s,w)} {extra}/>'
def r(x, y, w, h, rr, f='B', s='I', sw=2.6): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" {attrs(f,s,sw)}/>'
def c(x, y, rad, f='B', s='I', w=2.6): return f'<circle cx="{x}" cy="{y}" r="{rad}" {attrs(f,s,w)}/>'
def line(d, s='I', w=2): return p(d, 'none', s, w)
def group(content, t): return f'<g transform="{t}">{content}</g>'
def tilt(z, a=38): return group(z, f'rotate({a} 32 32)')

# ── Normal: freigegebene Motive (G01…G16; G08–G16 aus Beta übernommen) ──────────────────────────────────
def nibpen(): return tilt(r(26,5,12,31,4,'B')+r(26,10,12,5,1,'A','I',1.8)+line('M29 19v12','H')+p('M26 35h12l3 8-9 16-9-16Z','L')+line('M32 56V46')+c(32,44,2,'I','none'))
def standard(): return tilt(r(18,17,28,33,5,'B')+p('M18 34h28v11q0 5-5 5H23q-5 0-5-5Z','L')+line('M23 23h12','H',2.6)+line('M22 39h20','M'),42)
def shapes(): return r(8,12,27,29,5,'B')+p('m40 9 15 26H25Z','A')+c(38,43,13,'L')+line('M30 43q0-6 6-8','M')
def page(): return p('M17 8h22l10 10v34q0 4-4 4H17q-4 0-4-4V12q0-4 4-4Z','L')+p('M38 8v11h11Z','B','I',2)
def _pt(cx, cy, R, a):
    t = math.radians(a); return cx + R*math.cos(t), cy + R*math.sin(t)
def arc(cx, cy, R, a0, a1):
    """Kreisbogen von a0 nach a1 (Grad, Bildschirmkoordinaten: 90 = unten)."""
    x0, y0 = _pt(cx, cy, R, a0); x1, y1 = _pt(cx, cy, R, a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    return f'M{x0:.2f} {y0:.2f}A{R} {R} 0 {large} {sweep} {x1:.2f} {y1:.2f}'
def _star_pts(cx, cy, R, ri):
    pts_out, pts_in = [], []
    for i in range(5):
        ao = math.radians(-90 + i * 72)
        ai = math.radians(-90 + i * 72 + 36)
        pts_out.append((cx + R * math.cos(ao), cy + R * math.sin(ao)))
        pts_in.append((cx + ri * math.cos(ai), cy + ri * math.sin(ai)))
    return pts_out, pts_in
def star_round(cx, cy, R, ri):
    """Weich gerundeter 5-zackiger Blattwerk-Stern."""
    pts_out, pts_in = _star_pts(cx, cy, R, ri)
    d = []
    for i in range(5):
        ox, oy = pts_out[i]
        ix_prev, iy_prev = pts_in[(i - 1) % 5]
        ix_next, iy_next = pts_in[i]
        t = 0.20
        b1x, b1y = ox + (ix_prev - ox) * t, oy + (iy_prev - oy) * t
        b2x, b2y = ox + (ix_next - ox) * t, oy + (iy_next - oy) * t
        v1x, v1y = ix_next + (ox - ix_next) * 0.15, iy_next + (oy - iy_next) * 0.15
        ox_n, oy_n = pts_out[(i + 1) % 5]
        v2x, v2y = ix_next + (ox_n - ix_next) * 0.15, iy_next + (oy_n - iy_next) * 0.15
        d.append(f'M{b1x:.2f} {b1y:.2f}' if i == 0 else f'L{b1x:.2f} {b1y:.2f}')
        d.append(f'Q{ox:.2f} {oy:.2f} {b2x:.2f} {b2y:.2f}')
        d.append(f'L{v1x:.2f} {v1y:.2f}')
        d.append(f'Q{ix_next:.2f} {iy_next:.2f} {v2x:.2f} {v2y:.2f}')
    d.append('Z')
    return ''.join(d)
def gear_round(cx, cy, ro, ri, n=8):
    """Zahnrad mit weich abgerundeten Zahnspitzen und -füßen."""
    def xy(ang_deg, rad):
        a = math.radians(ang_deg)
        return cx + rad * math.cos(a), cy + rad * math.sin(a)
    d = []
    for i in range(n):
        t = i * 360 / n
        v0 = xy(t - 18, ri)
        v1 = xy(t - 13, ri)
        fl_in = xy(t - 11.2, ri + (ro - ri) * 0.45)
        t_c1 = xy(t - 5.2, ro)
        t_c2 = xy(t + 5.2, ro)
        fl_out = xy(t + 11.2, ri + (ro - ri) * 0.45)
        v2 = xy(t + 13, ri)
        v3 = xy(t + 18, ri)
        k_in, k_tip1 = xy(t - 12.2, ri), xy(t - 9.5, ro)
        k_tip2, k_out = xy(t + 9.5, ro), xy(t + 12.2, ri)
        if i == 0:
            d.append(f'M{v0[0]:.2f} {v0[1]:.2f}')
        d.append(f'L{v1[0]:.2f} {v1[1]:.2f}')
        d.append(f'Q{k_in[0]:.2f} {k_in[1]:.2f} {fl_in[0]:.2f} {fl_in[1]:.2f}')
        d.append(f'Q{k_tip1[0]:.2f} {k_tip1[1]:.2f} {t_c1[0]:.2f} {t_c1[1]:.2f}')
        d.append(f'L{t_c2[0]:.2f} {t_c2[1]:.2f}')
        d.append(f'Q{k_tip2[0]:.2f} {k_tip2[1]:.2f} {fl_out[0]:.2f} {fl_out[1]:.2f}')
        d.append(f'Q{k_out[0]:.2f} {k_out[1]:.2f} {v2[0]:.2f} {v2[1]:.2f}')
        d.append(f'L{v3[0]:.2f} {v3[1]:.2f}')
    d.append('Z')
    return ''.join(d)
def curved_arrow(cx, cy, r_in, r_out, a_start, a_end, cw=True, head_extra=3.8, head_ang=22):
    """Kräftiger geschwungener Bandpfeil von a_start nach a_end."""
    r_mid = 0.5 * (r_in + r_out)
    a_shaft = a_end - head_ang if cw else a_end + head_ang
    def pt(ang, rad):
        t = math.radians(ang)
        return cx + rad * math.cos(t), cy + rad * math.sin(t)
    s_out, e_out = pt(a_start, r_out), pt(a_shaft, r_out)
    wing_out, tip = pt(a_shaft, r_out + head_extra), pt(a_end, r_mid)
    wing_in, e_in = pt(a_shaft, r_in - head_extra), pt(a_shaft, r_in)
    s_in = pt(a_start, r_in)
    sweep_out, sweep_in = (1, 0) if cw else (0, 1)
    large = 1 if abs(a_shaft - a_start) > 180 else 0
    return (f'M{s_out[0]:.2f} {s_out[1]:.2f}'
            f'A{r_out} {r_out} 0 {large} {sweep_out} {e_out[0]:.2f} {e_out[1]:.2f}'
            f'L{wing_out[0]:.2f} {wing_out[1]:.2f}L{tip[0]:.2f} {tip[1]:.2f}'
            f'L{wing_in[0]:.2f} {wing_in[1]:.2f}L{e_in[0]:.2f} {e_in[1]:.2f}'
            f'A{r_in} {r_in} 0 {large} {sweep_in} {s_in[0]:.2f} {s_in[1]:.2f}Z')
def doc_page(x=13, y=8, w=36, h=48, fold=10, rr=4, f='L'):
    """Dokumentseite mit sauberem Eselsohr-Falz."""
    rx, by, fx, fy = x + w, y + h, x + w - fold, y + fold
    main = f'M{x+rr} {y}H{fx}L{rx} {fy}V{by-rr}q0 {rr}-{rr} {rr}H{x+rr}q-{rr} 0-{rr}-{rr}V{y+rr}q0-{rr} {rr}-{rr}Z'
    return p(main, f) + p(f'M{fx} {y}V{fy}H{rx}Z', 'B', 'I', 2)

# Eine gemeinsame freistehende Lesezeichenkontur für alle Varianten.
BOOKMARK_RIBBON = 'M21 8H43Q47 8 47 12V56L32 46L17 56V12Q17 8 21 8Z'

def icon(k):
    if k in {'notizbuch','quicknote','ordner','import','plus-icon','whiteboard','filter','stundenplan','chat'}:
        return bicon(k)
    if k=='stift': return tilt(r(26,7,12,36,4,'B')+p('M26 37h12v7l-6 13-6-13Z','L')+p('m29 51 3 7 3-7Z','I','I',1.5)+r(26,14,12,4,0.7,'A','I',1.6)+line('M29.5 21v12','H',2))
    if k=='freihandlasso': return p('M19 42C6 36 9 19 22 13c13-7 31-1 32 12 1 14-15 22-29 18','none','I',6)+p('M19 42C6 36 9 19 22 13c13-7 31-1 32 12 1 14-15 22-29 18','none','B',2.8)+line('M23 43c10 11 18 17 23 8 3-6-4-9-6-5','I',3.2)+c(22,42,4.8,'A')
    if k=='boxlasso': return r(12,14,40,34,3,'L','none')+p('M14 14h36q2 0 2 2v30q0 2-2 2H14q-2 0-2-2V16q0-2 2-2Z','none','I',2.8,'stroke-dasharray="4 5"')+''.join(r(x-3.3,y-3.3,6.6,6.6,1.5,'B') for x,y in [(12,14),(52,14),(12,48),(52,48)])
    if k=='radiergummi': return tilt(r(20,9,24,44,5,'B')+p('M20 30h24v18q0 5-5 5H25q-5 0-5-5Z','L')+line('M24 16v9','H',2.5)+line('M24 35h16','M'),43)+line('M32 55h19','I',2.4)
    if k=='textfeld': return r(9,12,46,40,4,'L')+p('M21 23h22v6h-3l-1-2h-4v15h4v3H25v-3h4V27h-4l-1 2h-3Z','I','none')+r(6,9,7,7,1.5,'B','I',2)+r(51,48,7,7,1.5,'B','I',2)
    if k=='formen': return shapes()
    if k=='sticker': return p('M11 23q0-8 8-9l24-4q8-1 9 7l3 18q0 4-3 8L40 54q-2 2-6 2l-15 1q-6 0-7-7Z','B')+p('M37 55q4-7 3-14 7 2 14-3Z','L')+c(24,29,2.5,'F','none')+c(39,26,2.5,'F','none')+line('M25 37q7 6 13-2','F',2.8)+line('m17 22 7-1','H')
    if k=='bilder': return group(r(9,16,42,34,4,'M'),'rotate(-9 30 33)')+r(14,14,42,34,4,'L')+c(45,23,3.8,'A','I',1.6)+p('m17 43 11-15 9 10 5-6 11 11v2H17Z','B','I',1.9)
    if k=='notizzettel': return group(r(13,11,39,44,4,'M'),'rotate(-6 32 32)')+p('M14 10h36q2 0 2 3v27L38 53H15q-3 0-3-3V13q0-3 2-3Z','L')+p('M38 53V40h14Z','B')+r(22,7,20,7,1,'A','I',1.8)+line('M19 24h25m-25 7h19m-19 7h10','D',2.3)
    if k=='laserpointer': return tilt(r(26,23,12,34,4,'B')+r(26,23,12,7,2,'L','I',2)+r(30,34,4,8,2,'F','none')+line('M32 18v-9m-6 10-3-4m15 4 3-4','I',2.8)+c(32,5,2,'A','I',1.5))
    if k=='seitenleiste': return r(7,13,50,38,5,'L')+p('M12 13h13v38H12q-5 0-5-5V18q0-5 5-5Z','B')+line('M12 22h8m-8 7h6m-6 7h6','H',2.2)+line('M32 22h17m-17 7h12','D',2)
    if k=='suche': return p('m38 40 4-4 13 13q3 3 0 6t-6 0Z','B')+c(27,27,18,'B')+c(27,27,12,'L','I',2)+line('M19 27q0-7 7-8','M',2.3)
    if k=='weltkugel': return c(32,32,23,'B')+p('M32 9c-16 11-16 35 0 46 16-11 16-35 0-46Z','L','I',2)+line('M10 32h44M15 18q17 10 34 0M15 46q17-10 34 0M32 10v44','I',2)
    if k=='lesemodus': return page()+line('M20 23h12m-12 7h14','D')+p('M22 43q16-22 36 0-18 22-36 0Z','B')+c(40,43,6,'L','I',2)+c(40,43,2.6,'I','none')
    if k=='seite-hinzufuegen': return page()+line('M20 24h12m-12 7h13','D')+c(47,46,12,'B')+line('M41 46h12m-6-6v12','H',3)
    if k=='seiten': return r(9,16,33,40,4,'M')+r(16,11,33,40,4,'B')+r(23,7,32,40,4,'L')+r(29,14,20,8,1.5,'B','I',1.7)+line('M29 29h19m-19 6h13','D')
    if k=='mehr': return r(6,19,52,26,13,'B')+''.join(c(x,32,2.8,'F','none') for x in [19,32,45])+line('M17 23h15','H',1.7)
    if k=='fueller': return nibpen()
    if k=='kugelschreiber': return tilt(r(29,4,6,7,1,'L','I',2)+r(27,10,10,34,3,'B')+p('M27 39h10l-1 8-4 10-4-10Z','L')+line('M32 54v4','I',2.6)+line('M36 13h5v14','I',2.7)+line('M30 18v15','H'))
    if k=='pinsel': return tilt(p('M29 31 30 9q0-5 3-5t3 5l-1 23Z','B')+p('m26 31 11 1-1 10-12-1Z','L')+p('M24 40q-6 4-4 11t-5 9q18 1 21-12 1-4-1-7Z','M')+line('M30 44q0 7-6 11','H',2)+line('m26 36 9 1','D',1.8),29)
    if k=='textmarker': return tilt(r(23,7,18,34,4,'B')+p('M23 35h18l-3 11H26Z','L')+p('M27 46h10v7l-10 5Z','A')+line('M27 14v15','H',3)+line('M24 11h16','I',1.7))
    if k=='bleistift': return tilt(r(26,6,12,41,2,'B')+r(26,5,12,8,2,'A','I',2)+r(26,13,12,4,0,'L','I',1.6)+line('M30 18v26','F',1.8)+p('m26 45 6 14 6-14-3 2-3-2-3 2Z','L','I',1.9)+p('m30 53 2 6 2-6Z','I','I',1.3))
    if k=='tape': return p('M27 21h14v12q1 6 7 8l11 3-4 3 2 5-16-4q-14-3-14-15Z','L')+p('M26 12q20-2 20 17t-17 20l-8-1Z','M')+f'<ellipse cx="24" cy="30" rx="16" ry="18" {attrs("B","I",2.6)}/>'+f'<ellipse cx="24" cy="30" rx="7" ry="8.5" {attrs("L","I",2.3)}/>'+line('m46 42-3 5m8-4-3 5','D',1.6)+line('M13 25q2-6 7-8','H')
    if k=='formen-werkzeug': return p('M31 7 56 53H7Z','B')+p('m31 24 10 19H21Z','L','I',2)+line('m17 44 3 2m0-9 3 2m1-9 3 2','I',1.8)+c(46,18,9,'A')
    if k=='praezisionsradierer': return tilt(r(27,7,10,35,3,'B')+p('M27 36h10l-1 10h-8Z','L')+p('M29 46h6v8q-1 4-5 3l-1-2Z','A')+line('M30 15v15','H'))+line('M35 51h4m4 0h3m4 0h2','D',2)
    if k=='standardradierer': return standard()
    if k=='strichradierer': return line('M7 49q4-7 9-2t11 4','D',3.6)+p('M30 51q9 1 13-7t12-7','none','M',2.5,'stroke-dasharray="3 5"')+group(standard(),'translate(2 -5) scale(.91)')
    if k in ('rueckgaengig','vorgaengig'):
        a=p('M8 28 25 12q2-2 2 1v8h7c16 0 23 12 22 28q0 4-2 1c-5-11-12-17-22-17h-5v9q0 2-2 0L8 30q-1-1 0-2Z','I','I',1.6)
        return a if k=='rueckgaengig' else group(a,'translate(64 0) scale(-1 1)')
    if k=='haus': return p('M7 30 30 10q2-2 4 0l23 20q2 2 0 4l-2 2q-1 1-3 0l-3-3v19q0 3-3 3h-9V39H27v16h-9q-3 0-3-3V33l-3 3q-2 1-3 0l-2-2q-2-2 0-4Z','I','none')
    if k=='schliessen': return line('m17 17 30 30m0-30L17 47','I',7)
    if k=='groesse-aendern':
        return (r(13,13,38,38,3,'L','I',2.2)
                +line('M21 19h20','M',2)+line('M21 45h13','M',2)
                +r(8,8,10,10,2.5,'B')+r(46,8,10,10,2.5,'A')
                +r(8,46,10,10,2.5,'L')+r(46,46,10,10,2.5,'M')
                +line('M10.5 11h4','H',1.8))
    if k=='ausschneiden':
        return (p('M30 32 15 8q-1-2 2-1 10 4 17 20Z','L')
                +line('M20 13 31 29','M',1.8)
                +p('M34 32 49 8q1-2-2-1-10 4-17 20Z','L')
                +line('M44 13 33 29','M',1.8)
                +p('M30 30q-3 4-6 8l4 3 6-8Z','M')
                +p('M34 30q3 4 6 8l-4 3-6-8Z','B')
                +c(22,46,8,'B')+c(22,46,4,'L','I',1.8)
                +c(42,46,8,'B')+c(42,46,4,'L','I',1.8)
                +c(32,30,2.8,'A','I',1.7)+line('M17 43q1-2 3-3','H',1.8))
    if k=='duplizieren':
        return (r(22,7,30,34,4,'M')+line('M28 14h14','H',2)
                +r(10,15,30,34,4,'L')+line('M16 26h18m-18 6h12','D',2.2)
                +c(44,44,11,'B')+line('M38 44h12m-6-6v12','H',3))
    if k=='loeschen':
        return (p('M26 15v-3q0-4 4-4h4q4 0 4 4v3','none','I',2.6)
                +p('M16 22h32l-3 30q-.4 4-4 4H23q-3.6 0-4-4Z','B')
                +p('M20 25h24l-2 25q-.2 2-2 2H24q-2 0-2-2Z','L','I',1.8)
                +line('M27 30v16m5-16v16m5-16v16','D',2.1)
                +r(11,15,42,7,3,'M')+line('M16 17.5h12','H',2))
    if k=='kopieren':
        return (p('M28 7h16l10 10v26q0 4-4 4H28q-4 0-4-4V11q0-4 4-4Z','M')
                +p('M44 7v10h10Z','B','I',2)
                +p('M14 17h16l10 10v26q0 4-4 4H14q-4 0-4-4V21q0-4 4-4Z','L')
                +p('M30 17v10h10Z','B','I',2)
                +line('M16 33h18m-18 7h16m-16 7h10','D',2.2))
    if k=='einfuegen':
        return (r(10,10,44,46,5,'M')+r(15,15,34,36,3,'L')
                +line('M21 28h22m-22 7h18m-18 7h12','D',2.2)
                +p('M23 12q0-3 3-3h2q0-4 4-4t4 4h2q3 0 3 3v6H23Z','B')
                +c(32,10,1.5,'F','none')+line('M26 14h5','H',1.8))
    if k=='farbe-aendern':
        blatt=lambda a,f: group(r(25.5,10,13,42,5,f,'I',2.4),f'rotate({a} 32 52)')
        return (blatt(-24,'L')+blatt(-8,'A')+blatt(8,'B')+blatt(24,'M')
                +line('M41 16l-2 8','H',2)+c(32,52,3.4,'L','I',2.2))
    if k=='bild-zuschneiden':
        return (r(14,14,36,36,3,'L')+c(40,23,3,'A','I',1.6)
                +p('M18 44 27 31l7 8 4-4 8 9Z','B','I',1.8)
                +p('M11 9h7v36h37v7H15q-4 0-4-4Z','M')
                +p('M9 12h36q4 0 4 4v39h-7V19H9Z','B')
                +line('M12 15h12','H',2))
    if k in ('ebene-nach-vorne','ebene-nach-hinten'):
        hinten = r(9,10,34,34,4,'M')+line('M15 16h12','H',2)
        vorne = r(20,20,34,34,4,'L')+line('M26 27h20m-20 6h14','D',2)
        badge = c(44,44,10,'B')
        arrow = (line('M44 49V39m-4 4 4-4 4 4','H',2.8) if k=='ebene-nach-vorne'
                 else line('M44 39v10m-4-4 4 4 4-4','H',2.8))
        if k=='ebene-nach-hinten':
            hinten = r(20,20,34,34,4,'M')+line('M26 26h12','H',2)
            vorne = r(9,10,34,34,4,'L')+line('M15 17h20m-20 6h14','D',2)
            badge = c(44,44,10,'B')
        return hinten+vorne+badge+arrow
    if k=='umwandeln' or k.startswith('umwandeln-in-'):
        # Die gemeinsame handschriftliche Quelle bleibt in allen drei Motiven gleich.
        quelle = (r(7,9,24,34,3,'L')
                  +line('M11 20c3-5 4 4 7-1s4 3 8-1M11 29c3-5 4 4 7-1s4 3 8-1','D',2))
        ziel = r(33,9,24,34,3,'B')+line('M37 13h8','H',1.8)
        if k=='umwandeln-in-text':
            ziel += line('M39 34 45 19l6 15m-10-5h8','F',2.5)
        elif k=='umwandeln-in-mathe':
            ziel += line('M51 20H39l6 7-6 7h12','F',2.7)
        else:
            ziel += line('M39 23h12m-12 5h9m-9 5h12','F',2.2)
        if k=='umwandeln':
            pfeil = line('M18 51h28','I',3)+p('M12 51l8-5v10Z','B')+p('M52 51l-8-5v10Z','B')
        else:
            pfeil = line('M17 51h25','I',3)+p('M51 51l-9-6v12Z','B')
        return quelle+ziel+pfeil
    if k=='objekt-erstellen':
        return (p('M10 22q0-7 7-8l22-4q8-1 9 7l2 15q0 4-3 7L37 49q-2 2-6 2l-14 1q-6 0-7-7Z','B')
                +p('M35 50q4-6 3-12 6 2 11-2Z','L')
                +c(22,27,2.2,'F','none')+c(36,25,2.2,'F','none')
                +line('M23 34q6 5 12-2','F',2.4)+line('M16 21l6-1','H',2)
                +c(49,49,9,'B')+line('M44 49h10m-5-5v10','H',2.7))
    if k=='bildschirmfoto':
        return (p('M21 19l4-7h14l4 7Z','M')+r(8,18,48,35,6,'B')
                +p('M9 27h46v19q0 7-6 7H15q-6 0-6-7Z','M','I',2)
                +c(32,35,12,'L')+c(32,35,7,'B','I',2)
                +line('M28 34q0-3 3-4','H',2)+c(48,24,2.5,'A','I',1.7))
    if k == 'lineal':
        ticks = ''.join(line(f'M{43-w} {y}h{w}', 'I', 2.0)
                        for y, w in [(12, 6.5), (19, 4.2), (26, 6.5), (33, 4.2), (40, 6.5), (47, 4.2), (54, 6.5)])
        return tilt(r(21, 5, 22, 54, 3.5, 'B')
                    + p('M33 5h6.5a3.5 3.5 0 0 1 3.5 3.5v47a3.5 3.5 0 0 1-3.5 3.5H33Z', 'L', 'I', 2.0)
                    + ticks + c(27, 11.5, 2.3, 'L', 'I', 1.8) + line('M25 19v29', 'H', 2.1)
                    + r(21, 5, 22, 54, 3.5, 'none', 'I', 2.6))
    if k == 'zoom-ansicht':
        return (p('m37 40 4-4 14 14q3 3 0 6t-6 0Z', 'B')
                + p('m39 42 4-4 3.5 3.5-4 4Z', 'A', 'I', 1.7)
                + line('M47 47l5.5 5.5', 'H', 2.0)
                + c(26, 26, 18.5, 'B') + line(arc(26, 26, 15.3, 200, 245), 'H', 2.0)
                + c(26, 26, 12.5, 'L', 'I', 2.2)
                + line('M26 19.5v13m-6.5-6.5h13', 'I', 3.0))
    if k == 'stoppuhr':
        return (group(r(29.5, 11.8, 5, 6.5, 1.5, 'M', 'I', 2.2), 'rotate(44 32 36)')
                + r(29, 11, 6, 7, 1, 'M', 'I', 2.2) + r(25, 5.5, 14, 5.5, 2.5, 'A', 'I', 2.4)
                + c(32, 36, 19, 'B') + line(arc(32, 36, 16, 200, 245), 'H', 2.0)
                + c(32, 36, 13.5, 'L', 'I', 2.2)
                + p('M32 36V24A12 12 0 0 1 43.2 31.8Z', 'A', 'none')
                + line('M32 24.2v2.4m0 18.8v2.4M20.2 36h2.4m18.8 0h2.4', 'D', 2.0)
                + line('M32 36V27', 'I', 2.7) + line('M32 36l6 3.5', 'I', 2.6)
                + c(32, 36, 2.5, 'B', 'I', 1.8))
    if k == 'scrollrichtung-vertikal':
        return (r(10, 11, 36, 45, 5, 'M') + r(15, 7, 38, 49, 5, 'L')
                + r(46.2, 21, 3.2, 21, 1.6, 'M', 'none')
                + p('M32.5 13l9 9.5H36v18h5.5L32.5 50l-9-9.5H29v-18h-5.5Z', 'B', 'I', 2.4)
                + line('M31.3 25v13', 'H', 1.9))
    if k == 'scrollrichtung-horizontal':
        return (r(11, 10, 45, 36, 5, 'M') + r(7, 15, 49, 38, 5, 'L')
                + r(21, 46.2, 21, 3.2, 1.6, 'M', 'none')
                + p('M13 32.5l9.5-9V29h18v-5.5L50 32.5l-9.5 9V36h-18v5.5Z', 'B', 'I', 2.4)
                + line('M25 31.3h13', 'H', 1.9))
    if k == 'seitenleiste-links':
        return (r(7, 12, 50, 40, 5.5, 'L')
                + p('M12.5 12H26v40H12.5q-5.5 0-5.5-5.5V17.5q0-5.5 5.5-5.5Z', 'B')
                + r(10.5, 19, 12, 5, 2, 'A', 'I', 1.6) + line('M11.5 29.5h10m-10 7h8', 'H', 2.2)
                + r(31, 19, 15, 5, 1.8, 'M', 'none') + line('M31 30h20m-20 7h14', 'D', 2.2))
    if k == 'seitenleiste-rechts':
        return (r(7, 12, 50, 40, 5.5, 'L')
                + p('M38 12h13.5q5.5 0 5.5 5.5v29q0 5.5-5.5 5.5H38Z', 'B')
                + r(41.5, 19, 12, 5, 2, 'A', 'I', 1.6) + line('M42.5 29.5h10m-10 7h8', 'H', 2.2)
                + r(13, 19, 15, 5, 1.8, 'M', 'none') + line('M13 30h20m-20 7h14', 'D', 2.2))
    if k == 'seite-drehen':
        cx, cy, R, a_end = 45, 45, 6.4, 338
        t = math.radians(a_end)
        px, py = cx + R*math.cos(t), cy + R*math.sin(t)
        tx, ty, nx, ny = -math.sin(t), math.cos(t), math.cos(t), math.sin(t)
        tip = (px + tx*4.0, py + ty*4.0)
        w1 = (px - tx*1.8 + nx*3.8, py - ty*1.8 + ny*3.8)
        w2 = (px - tx*1.8 - nx*3.8, py - ty*1.8 - ny*3.8)
        tri = f'M{tip[0]:.2f} {tip[1]:.2f}L{w1[0]:.2f} {w1[1]:.2f}L{w2[0]:.2f} {w2[1]:.2f}Z'
        return (r(9, 23, 42, 31, 4, 'M') + doc_page(14, 8, 32, 43, 9, 4, 'L')
                + line('M19 23h13m-13 6h10m-10 6h7', 'D', 2.0)
                + c(45, 45, 12, 'B') + line(arc(cx, cy, R, 125, a_end), 'H', 2.6) + p(tri, 'H', 'none'))
    if k == 'seite-nach-rechts-drehen':
        return (doc_page(10, 15, 30, 41, 8.5, 4, 'L') + line('M15 29.5h13m-13 6.5h17m-17 6.5h11', 'D', 2.1)
                + p(curved_arrow(34, 30, 15.5, 21.5, -108, 6, cw=True), 'B', 'I', 2.4)
                + line(arc(34, 30, 18.5, -94, -36), 'H', 1.8))
    if k == 'seite-nach-links-drehen':
        return (doc_page(24, 15, 30, 41, 8.5, 4, 'L') + line('M29 29.5h13m-13 6.5h17m-17 6.5h11', 'D', 2.1)
                + p(curved_arrow(30, 30, 15.5, 21.5, -72, -186, cw=False), 'B', 'I', 2.4)
                + line(arc(30, 30, 18.5, -144, -86), 'H', 1.8))
    if k == 'seite-180-drehen':
        return (r(21, 16, 22, 32, 3.5, 'L')
                + p('M21 19.5q0-3.5 3.5-3.5h15q3.5 0 3.5 3.5v3.5H21Z', 'A', 'I', 2.0)
                + line('M25.5 29.5h13m-13 6h9m-9 6h11', 'D', 2.0)
                + p(curved_arrow(32, 32, 18.5, 24, -88, 16, cw=True, head_extra=3.4, head_ang=24), 'B', 'I', 2.3)
                + p(curved_arrow(32, 32, 18.5, 24, 92, 196, cw=True, head_extra=3.4, head_ang=24), 'B', 'I', 2.3))
    if k == 'gehe-zu-seite':
        return (r(50, 22, 6, 12, 2.2, 'A', 'I', 1.8) + doc_page(22, 9, 31, 46, 9, 4, 'L')
                + line('M28 24h13m-13 7h18m-18 7h14m-14 7h10', 'D', 2.1)
                + p('M7 28.5h13.5v-6L33 33 20.5 43.5v-6H7Z', 'B', 'I', 2.5) + line('M10 31.6h9', 'H', 1.8))
    if k == 'seite-leeren':
        eraser = group(r(30, 26, 18, 25, 4, 'B', 'I', 2.4)
                       + p('M30 40h18v7q0 4-4 4H34q-4 0-4-4Z', 'L', 'I', 2.0)
                       + line('M33.5 30v7', 'H', 2.0) + line('M33.5 44.5h11', 'M', 1.8), 'rotate(42 39 38.5)')
        return (doc_page(13, 8, 35, 47, 10, 4, 'L') + line('M18 22h15', 'D', 2.1)
                + p('M18 29h16', 'none', 'M', 2.1, 'stroke-dasharray="3.5 3.5"')
                + line('M18 37q5 2.5 9.5 0', 'M', 2.0) + eraser)
    if k == 'gliederung':
        return (r(12, 11, 35, 46, 4, 'M') + doc_page(16, 7, 36, 48, 10, 4, 'L')
                + r(21, 16, 6.5, 6.5, 2, 'B', 'I', 1.8) + line('M31 19.2h9', 'I', 2.6)
                + line('M24.2 22.5v17M24.2 29h4.5M24.2 37h4.5', 'M', 2.0)
                + c(31, 29, 2.3, 'A', 'I', 1.6) + line('M36 29h10', 'D', 2.1)
                + c(31, 37, 2.3, 'A', 'I', 1.6) + line('M36 37h8', 'D', 2.1)
                + r(21, 43.5, 6.5, 6.5, 2, 'B', 'I', 1.8) + line('M31 46.7h14', 'I', 2.6))
    if k == 'favorit':
        cx, cy, R, ri = 32, 33, 24.5, 12.2
        sd = star_round(cx, cy, R, ri)
        po, pi = _star_pts(cx, cy, R, ri)
        shade = (f'M{cx} {cy}L{po[0][0]:.2f} {po[0][1]:.2f}L{pi[0][0]:.2f} {pi[0][1]:.2f}'
                 f'L{po[1][0]:.2f} {po[1][1]:.2f}L{pi[1][0]:.2f} {pi[1][1]:.2f}'
                 f'L{po[2][0]:.2f} {po[2][1]:.2f}L{pi[2][0]:.2f} {pi[2][1]:.2f}Z')
        return (p(sd, 'B') + p(shade, 'M', 'none') + p(sd, 'none', 'I', 2.6)
                + p(star_round(32, 33.5, 8.6, 4.3), 'A', 'I', 1.8) + line('M20 26l6-1.5', 'H', 2.2))
    if k == 'lesezeichen':
        # Stoffband mit feiner Naht – ohne zusätzliche Seite oder Motiv.
        return (p(BOOKMARK_RIBBON, 'B')
                + p('M21.5 16v31M42.5 16v31', 'none', 'D', 1.2,
                    'stroke-dasharray="1 3"')
                + line('M23 13h18M23 48l9-6 9 6', 'M', 1.5)
                + line('M21 12h4', 'H', 1.6))
    if k == 'vorlage-wechseln':
        pal_path = 'M33 17C19 17 10 26 10 37c0 9.5 7 17 16 17 3.8 0 5-2 4.2-4.8-.7-2.6 1.2-4.7 4.8-4.7h5c7 0 13-5 13-11.5C53 23 44 17 33 17Z'
        return (group(r(11, 9, 31, 36, 4, 'L') + line('M16 16.5h14', 'D', 2.1), 'rotate(-7 26 27)')
                + p(pal_path, 'B') + line('M16 28q3-5 10-7', 'H', 2.2)
                + c(20.5, 31, 3.8, 'L', 'I', 1.9) + c(30, 24.5, 3.8, 'A', 'I', 1.9)
                + c(41.5, 28, 3.8, 'H', 'I', 1.9) + c(19.5, 42, 3.8, 'A', 'I', 1.9)
                + c(39, 44, 3.8, 'L', 'I', 2.0))
    if k == 'bestimmte-objekte-loeschen':
        return (r(9, 9, 36, 36, 4, 'L', 'none')
                + p('M13 9h28q4 0 4 4v28q0 4-4 4H13q-4 0-4-4V13q0-4 4-4Z', 'none', 'I', 2.4, 'stroke-dasharray="4.2 4.5"')
                + ''.join(r(x-3.1, y-3.1, 6.2, 6.2, 1.5, 'B', 'I', 2.2) for x, y in [(9, 9), (45, 9), (9, 45)])
                + r(15, 16, 13.5, 13.5, 3, 'B') + line('M18 19.5h5', 'H', 1.8)
                + c(33, 28.5, 7, 'A', 'I', 2.2) + c(45.5, 45.5, 11.5, 'B') + line('M39.5 45.5h12', 'H', 3.2))
    if k == 'einstellungen':
        return (p(gear_round(32, 32, 25.5, 19.5, 8), 'B') + line(arc(32, 32, 16.5, 205, 245), 'H', 2.1)
                + c(32, 32, 14, 'L', 'I', 2.1) + c(32, 32, 8.2, 'B', 'I', 2.0) + c(32, 32, 3.5, 'L', 'I', 1.8))
    if k == 'alles-exportieren':
        return (r(16, 13, 32, 22, 3.5, 'M') + r(12, 18, 40, 24, 3.5, 'L')
                + p('M9 35h13l3 5h14l3-5h13v14q0 5-5 5H14q-5 0-5-5Z', 'B')
                + p('M9.5 45h45v4q0 5-5 5H14.5q-5 0-5-5Z', 'M', 'I', 2.0) + line('M14 40h6', 'H', 2.0)
                + p('M32 7l10.5 11H36v16h-8V18h-6.5Z', 'B', 'I', 2.5) + line('M30.5 21v9', 'H', 1.8))
    if k == 'seite-exportieren':
        return (doc_page(11, 9, 33, 46, 9.5, 4, 'L') + line('M16 24h14m-14 7h12m-12 7h7', 'D', 2.1)
                + p('M28 42Q33 25 46 21l-3-5.5 14 2.5-6 13-3-5.5Q38 29 34 44Z', 'B', 'I', 2.4)
                + line('M34 35q4-7 11-10', 'H', 1.8))
    if k == 'pdf':
        return (r(11, 11, 36, 46, 4, 'M') + doc_page(16, 7, 36, 48, 10, 4, 'L')
                + line('M22 18h12m-12 30h19', 'D', 2.1) + p('M11.2 40.5L16 44.5V41Z', 'M', 'I', 2.0)
                + r(10, 26, 44, 15, 3, 'B', 'I', 2.4) + line('M14 29h6', 'H', 1.6)
                + p('M18 38V30h3.4a2.1 2.1 0 0 1 0 4.2H18', 'none', 'L', 2.4)
                + p('M27.3 30h2.8a4 4 0 0 1 0 8h-2.8Z', 'none', 'L', 2.4)
                + line('M38.8 38V30h6.2M38.8 34h4.8', 'L', 2.4))
    if k == 'bezier-kurve-anpassen':
        arch = 'M11 47C12 24 21 19 32 19C43 19 52 24 53 47'
        return (p(arch, 'none', 'I', 6.4) + p(arch, 'none', 'B', 2.8) + line('M12 19h40', 'D', 2.4)
                + r(7, 43, 8.5, 8.5, 2, 'L', 'I', 2.4) + r(48.5, 43, 8.5, 8.5, 2, 'L', 'I', 2.4)
                + r(27.5, 14.5, 9, 9, 2.2, 'L', 'I', 2.4)
                + c(11, 19, 4.4, 'A', 'I', 2.2) + c(53, 19, 4.4, 'A', 'I', 2.2))
    if k == 'bezier-punkte-verschieben':
        zig = 'M9.5 47L20 21.5L33.5 44L45 18.5L54.5 34'
        return (p(zig, 'none', 'I', 6.4) + p(zig, 'none', 'B', 2.8)
                + r(15.5, 17, 9, 9, 2.2, 'L', 'I', 2.4)
                + r(29, 39.5, 9, 9, 2.2, 'A', 'I', 2.4)
                + r(40.5, 14, 9, 9, 2.2, 'L', 'I', 2.4))
    if k == 'dicken':
        return (line('M11 15q10.5-4.5 21 0t21 0', 'I', 3.4)
                + p('M11 29q10.5-4.5 21 0t21 0', 'none', 'I', 7.6) + p('M11 29q10.5-4.5 21 0t21 0', 'none', 'M', 3.0)
                + p('M11 46q10.5-4.5 21 0t21 0', 'none', 'I', 13.0) + p('M11 46q10.5-4.5 21 0t21 0', 'none', 'B', 7.8)
                + line('M15 43.0q6.5-2.1 11.5-0.4', 'H', 1.8))
    raise KeyError(k)

# ── Freigegebene ehemalige Beta-Motive (G17) ─────────────────────────────
# Gleiche Regeln wie Normal: Handgeräte +38° gekippt, Bedienelemente gerade.
def promoted_icon(k):
    """Ehemalige Beta-Motive, unverändert nach G17 übernommen."""
    if k == 'duplizieren':
        return (r(8.5, 8.5, 31, 31, 4.5, 'L') + line('M14 14h10', 'H', 2.0)
                + r(24.5, 24.5, 31, 31, 4.5, 'B')
                + line('M40 32.5v15m-7.5-7.5h15', 'H', 4.5))
    if k == 'verschieben':
        body = 'M32 6.5l10 10.5H36v11h11v-6L57.5 32 47 42v-6H36v11h6L32 57.5 22 47h6V36H17v6L6.5 32 17 22v6h11V17h-6Z'
        return p(body, 'B', 'I', 2.6) + c(32, 32, 5.8, 'A', 'I', 2.3)
    if k == 'einklappen-pfeile':
        top = p('M32 28L43.2 15H36.5V0H27.5V15H20.8Z', 'B', 'I', 2.6) + line('M30.1 4.8v8.0', 'H', 1.9)
        bot = p('M32 36L43.2 49H36.5V64H27.5V49H20.8Z', 'B', 'I', 2.6) + line('M30.1 51.2v8.0', 'H', 1.9)
        return group(top + bot, 'rotate(45 32 32)')
    if k == 'ausklappen-pfeile':
        top = p('M32 -2.2L43.2 11.8H36.5V26.8H27.5V11.8H20.8Z', 'B', 'I', 2.6) + line('M30.1 14v8.0', 'H', 1.9)
        bot = p('M32 66.2L43.2 52.2H36.5V37.2H27.5V52.2H20.8Z', 'B', 'I', 2.6) + line('M30.1 42v8.0', 'H', 1.9)
        return group(top + bot, 'rotate(45 32 32)')
    if k == 'einklappen':
        return (r(9, 13.5, 46, 21.5, 5, 'L')
                + p('M9 18.5q0-5 5-5h36q5 0 5 5v7.5H9Z', 'B')
                + line('M14.5 19.5h15', 'H', 2.0) + r(40.5, 17.5, 9, 4.5, 1.8, 'A', 'I', 1.7)
                + p('M21.5 49.5L32 39 42.5 49.5l-3.8 3.8-6.7-6.7-6.7 6.7Z', 'B', 'I', 2.4))
    if k == 'ausklappen':
        return (r(9, 9, 46, 39, 5, 'L')
                + p('M9 14q0-5 5-5h36q5 0 5 5v7.5H9Z', 'B')
                + line('M14.5 15h15', 'H', 2.0) + r(40.5, 13, 9, 4.5, 1.8, 'A', 'I', 1.7)
                + line('M16 28.5h24m-24 7h17', 'D', 2.2)
                + p('M21.5 44.5L32 55l10.5-10.5-3.8-3.8-6.7 6.7-6.7-6.7Z', 'B', 'I', 2.4))
    raise KeyError(k)

# ── Neue, noch nicht freigegebene Beta-Motive ──────────────────────────────
def bicon(k):
    # ── Neue Beta-Motive (Owner-Auftrag) ─────────────────────────────────────
    # Freistehende, einheitliche Kontur-Piktogramme aus der Referenztafel.
    # Die Gruppe B05 ist durchgehend *2; alle Details bleiben echte Aussparungen.
    if k == 'apfel':
        return group(p('M32 21c-6-7-16-5-19 2-5 10 1 27 10 30 5 2 8-2 12-2s7 4 12 2c8-3 14-20 9-30-4-8-14-8-24-2Z', 'none', 'I', 2.2)
                     + p('M32 21C31 18 30 15 31 13', 'none', 'I', 2.2)
                     + p('M31 13C32 7 36 4 41 5 40 10 37 14 31 13Z', 'none', 'I', 2.2),
                     'translate(-2 0)')
    if k == 'atom':
        orbit = p('M14 32C14 21 50 21 50 32S14 43 14 32Z', 'none', 'I', 2.0)
        return (c(32, 32, 2.2, 'none', 'I', 2.0) + orbit
                + group(orbit, 'rotate(60 32 32)')
                + group(orbit, 'rotate(-60 32 32)'))
    if k == 'buch-offen':
        return p('M32 53c-5-5-12-6-22-6V14c10-1 17 1 22 7 5-6 12-8 22-7v33c-10 0-17 1-22 6Z', 'none', 'I', 2.2) + line('M32 21v32', 'I', 2.0)
    if k == 'aktentasche':
        return group(r(11, 25, 42, 29, 4, 'none', 'I', 2.2)
                     + p('M24 25v-5q0-5 5-5h6q5 0 5 5v5', 'none', 'I', 2.2)
                     + line('M11 36h42M27 36v5h10v-5', 'I', 2.0),
                     'translate(0 -2)')
    if k == 'taschenrechner':
        return (r(12, 12, 40, 40, 5, 'none', 'I', 2.2)
                + line('M24 19v8m-4-4h8', 'I', 1.9)
                + line('M20 42l23-20', 'I', 2.0)
                + line('M37 43h8', 'I', 2.0))
    if k == 'balkendiagramm':
        return group(r(13, 34, 10, 20, 1.2, 'none', 'I', 2.1)
                     + r(27, 25, 10, 29, 1.2, 'none', 'I', 2.1)
                     + r(41, 16, 10, 38, 1.2, 'none', 'I', 2.1),
                     'translate(0 -2)')
    if k == 'code':
        return line('M22 19 10 32l12 13M42 19l12 13-12 13M38 16 26 48', 'I', 2.2)
    if k == 'zahnrad':
        return (p(gear_round(32, 32, 22, 16, 8), 'none', 'I', 2.0)
                + c(32, 32, 7, 'none', 'I', 2.0))
    if k == 'gebaeude':
        return group(p('M10 24 32 11l22 13Z', 'none', 'I', 2.2)
                     + line('M8 27h48M10 52h44M7 57h50', 'I', 2.2)
                     + line('M17 30v19m10-19v19m10-19v19m10-19v19', 'I', 2.0),
                     'translate(0 -2)')
    if k == 'banknote':
        return (p('M12 19q5 0 7-4h26q2 4 7 4v26q-5 0-7 4H19q-2-4-7-4Z', 'none', 'I', 2.2)
                + c(32, 32, 8, 'none', 'I', 2.0)
                + c(20, 32, 1.6, 'I', 'none') + c(44, 32, 1.6, 'I', 'none'))
    if k == 'reagenzglas':
        return (p('M26 9h12M29 9v17c-8 3-12 9-12 17 0 9 6 14 15 14s15-5 15-14c0-8-4-14-12-17V9', 'none', 'I', 2.2)
                + line('M23 39h18', 'I', 1.8))
    if k == 'doktorhut':
        return (p('M8 24 32 12l24 12-24 13Z', 'none', 'I', 2.2)
                + p('M17 30v13l15 8 15-8V30', 'none', 'I', 2.2)
                + line('M54 24v15', 'I', 2.0) + c(54, 41, 1.8, 'I', 'none'))
    if k == 'waage':
        return (line('M32 12v39M23 56h18M20 19h24M26 8h12', 'I', 2.2)
                + c(32, 12, 1.8, 'none', 'I', 1.8)
                + line('M18 19 8 40m10-21 10 21M46 19 36 40m10-21 10 21', 'I', 1.8)
                + p('M6 40q2 9 12 9t12-9ZM34 40q2 9 12 9t12-9Z', 'none', 'I', 2.0))
    if k == 'noten':
        notes = p('M39 17v27c0 5-4 8-9 8-4 0-7-2-7-6s3-7 8-7c3 0 5 1 8 3V17l17-3v24c0 5-4 8-9 8-4 0-7-2-7-6s3-7 8-7c3 0 5 1 8 3', 'none', 'I', 2.2)
        return group(notes, 'translate(-7 0)')
    if k == 'mond':
        return group(p('M42 13a21 21 0 1 0 9 36A22 22 0 0 1 42 13Z', 'none', 'I', 2.2)
                     + p('M47 8l2 6 6 2-6 2-2 6-2-6-6-2 6-2Z', 'none', 'I', 1.9),
                     'translate(-3 0)')
    if k == 'dokument':
        return (p('M19 9h17l13 13v30q0 4-4 4H19q-5 0-5-5V14q0-5 5-5Z', 'none', 'I', 2.2)
                + p('M36 9v14h13', 'none', 'I', 2.0)
                + line('M23 33h17m-17 7h17m-17 7h12', 'I', 1.9))
    if k == 'palette':
        return (p('M31 8C18 8 9 17 9 30c0 13 9 24 22 24 4 0 7-3 7-7 0-3-2-5-2-7 0-3 3-5 7-5h5c6 0 9-4 8-10C54 16 44 8 31 8Z', 'none', 'I', 2.2)
                + c(20, 24, 2, 'none', 'I', 1.8) + c(30, 17, 2, 'none', 'I', 1.8)
                + c(41, 20, 2, 'none', 'I', 1.8) + c(47, 29, 2, 'none', 'I', 1.8)
                + c(18, 34, 2, 'none', 'I', 1.8))
    if k == 'smiley':
        return (c(32, 32, 21, 'none', 'I', 2.2)
                + c(25, 27, 1.5, 'I', 'none') + c(39, 27, 1.5, 'I', 'none')
                + p('M23 37q9 12 18 0', 'none', 'I', 2.0))
    if k == 'zirkel':
        return (c(32, 12, 3.5, 'none', 'I', 2.0)
                + p('M32 16 15 52M32 16l19 36', 'none', 'I', 2.2)
                + p('M15 52q17 10 36 0', 'none', 'I', 2.0)
                + line('M23 34l-7-3M41 34l7-3', 'I', 1.7))
    if k == 'globus':
        return (c(32, 32, 22, 'none', 'I', 2.2)
                + p('M32 10c-9 7-13 14-13 22s4 15 13 22M32 10c9 7 13 14 13 22s-4 15-13 22', 'none', 'I', 1.9)
                + line('M11 25h42M10 32h44M11 39h42', 'I', 1.8))
    if k == 'split-screen':
        # Zwei gleich große, getrennte Ansichtsflächen in einem Fensterrahmen.
        return (r(7, 11, 50, 42, 5, 'L') + p('M12 11h40q5 0 5 5v5H7v-5q0-5 5-5Z', 'B')
                + line('M32 21v32', 'I', 2.6)
                + r(12, 26, 16, 20, 2, 'B') + line('M15 32h10m-10 6h8', 'H', 1.8)
                + r(36, 26, 16, 20, 2, 'B') + line('M39 32h10m-10 6h8', 'H', 1.8))
    if k == 'ordner-gruen':
        return bicon('ordner')
    if k == 'ordner-inhalte-entnehmen':
        folder = bicon('ordner')
        # Pfeil aus dem Ordner heraus, unterscheidbar vom Import-Pfeil hinein.
        return folder + p('M25 18h14v-6l12 11-12 11v-6H25Z', 'A', 'I', 2)
    if k == 'verschieben-horizontal':
        return (line('M12 32h40M23 21 12 32l11 11M41 21l11 11-11 11', 'B', 4.2)
                + line('M20 32h24', 'H', 1.8))
    if k in {'lesezeichen-favorit-offen', 'lesezeichen-favorit-gelb'}:
        # Favoritenstern. Monochrom gefüllt mit 50 % Deckkraft, Kontur bleibt voll deckend.
        star = 'M32 7 39.4 23.2 57 25.1 43.8 36.8 47.6 54 32 45 16.4 54 20.2 36.8 7 25.1 24.6 23.2Z'
        if k == 'lesezeichen-favorit-gelb':
            return p(star, 'B', 'I', 2.6) + line('M27 13l3-2','H',1.5)
        return '<g opacity="0.5">' + p(star, 'B', 'none') + '</g>' + p(star, 'none', 'I', 2.6)
    if k in {'verschieben-links', 'verschieben-rechts'}:
        # Einzelpfeile im kräftigen, geometrischen Stil des bestehenden Verschieben-Motivs.
        d = ('M8 25h28V15l20 17-20 17V39H8Z' if k == 'verschieben-rechts'
             else 'M56 25H28V15L8 32l20 17V39h28Z')
        return p(d, 'B', 'I', 2.6) + c(32, 32, 4.2, 'A', 'I', 2.0)
    if k == 'bewegen-anderes-buch':
        # Eine Seite wird über einen gerichteten Pfeil in ein geöffnetes Zielbuch verschoben.
        quelle = doc_page(5, 20, 18, 27, 5, 3, 'L') + line('M9 29h9m-9 6h6', 'D', 1.6)
        buch = (r(36, 12, 22, 42, 3, 'B') + r(39, 15, 16, 36, 1, 'L')
                + line('M40 20v30', 'I', 2) + line('M44 24h8m-8 6h8m-8 6h6', 'D', 1.8))
        pfeil = p('M16 30h17v-7l12 10-12 10v-7H16Z', 'A', 'I', 2.2)
        return quelle + buch + pfeil
    if k == 'auswaehlen':
        # Checkbox mit markantem Haken.
        return (r(9, 9, 46, 46, 7, 'L') + r(14, 14, 36, 36, 4, 'B')
                + p('M21 32l7 7 16-17', 'none', 'I', 4.2))
    if k == 'lupe-suche':
        return p('M38 40 43 35 57 49q3 3 0 6t-6 0Z', 'B', 'I', 2.2) + c(27, 27, 19, 'B') + c(27, 27, 12.5, 'L', 'I', 2.4) + line('M19 27q0-7 7-8', 'H', 2.2)
    if k == 'bewegen-in':
        # Schlicht und klar: Quellseite links, Pfeil, anderes Dokument rechts (Falz + Textzeilen).
        quelle = doc_page(6, 19, 19, 28, 6, 3, 'L') + line('M11 28h9m-9 6h6', 'D', 1.8)
        ziel = doc_page(31, 9, 26, 47, 9, 4, 'L') + line('M37 24h14m-14 8h16m-16 8h11', 'D', 2.1)
        pfeil = p('M16 28h12v-6L41 32.5 28 43v-6H16Z', 'B', 'I', 2.4) + line('M19 31h7', 'H', 1.8)
        return quelle + ziel + pfeil
    if k in ('seite-oberhalb-einfuegen', 'seite-unterhalb-einfuegen'):
        # Einfügenaht (gestrichelt) mit Plus-Badge über bzw. unter der bestehenden Seite.
        seam = 'stroke-dasharray="4 4"'
        if k == 'seite-oberhalb-einfuegen':
            seite = doc_page(14, 24, 36, 34, 9, 4, 'L') + line('M21 36h16m-16 7h12', 'D', 2.1)
            naht = p('M7 15h13M44 15h13', 'none', 'M', 2.2, seam)
            badge = c(32, 15, 9.5, 'B') + line('M26.5 15h11M32 9.5v11', 'H', 3)
        else:
            seite = doc_page(14, 6, 36, 34, 9, 4, 'L') + line('M21 18h16m-16 7h12', 'D', 2.1)
            naht = p('M7 49h13M44 49h13', 'none', 'M', 2.2, seam)
            badge = c(32, 49, 9.5, 'B') + line('M26.5 49h11M32 43.5v11', 'H', 3)
        return seite + naht + badge
    if k == 'seite-zur-gliederung-hinzufuegen':
        # Liste mit mehreren untereinander stehenden Einträgen: Hauptkategorien (Quadrat)
        # und eingerückte Unterkategorien (Punkt), dazu ein Plus zum Hinzufügen.
        h1 = r(8, 6, 6, 6, 1.8, 'B', 'I', 1.7) + line('M19 9h29', 'I', 2.5)
        u1 = c(16, 17, 2, 'A', 'I', 1.4) + line('M22 17h24', 'D', 2.1)
        u2 = c(16, 25, 2, 'A', 'I', 1.4) + line('M22 25h20', 'D', 2.1)
        h2 = r(8, 30, 6, 6, 1.8, 'B', 'I', 1.7) + line('M19 33h25', 'I', 2.5)
        u3 = c(16, 41, 2, 'A', 'I', 1.4) + line('M22 41h18', 'D', 2.1)
        u4 = c(16, 49, 2, 'A', 'I', 1.4) + line('M22 49h14', 'D', 2.1)
        badge = c(51, 51, 8, 'B') + line('M45.5 51h11M51 45.5v11', 'H', 2.7)
        return h1 + u1 + u2 + h2 + u3 + u4 + badge
    if k == 'exportieren':
        # Schlicht: Dokument mit Falz und Textzeilen, ein kräftiger Diagonalpfeil führt nach
        # rechts oben heraus. Ohne Rahmen, Stapel oder Kopfzeile.
        blatt = doc_page(10, 13, 30, 43, 9, 4, 'L') + line('M16 27h16m-16 8h18m-18 8h12', 'D', 2.1)
        pfeil = p('M31.5 38.2 45.6 24 48.5 26.9 52 12 37.2 15.5 40 18.4 25.8 32.5Z', 'B', 'I', 2.4)
        return blatt + pfeil + line('M30 35l9-9', 'H', 1.8)
    if k == 'in-neuem-fenster-oeffnen':
        # Bestehendes Fenster hinten links, neues Fenster vorne rechts; Pfeil öffnet nach rechts oben.
        hinten = (r(6, 26, 30, 26, 4, 'M') + p('M6 31q0-5 5-5h20q5 0 5 5v3H6Z', 'B', 'I', 2)
                  + line('M11 39h16m-16 6h11', 'H', 1.8))
        vorne = (r(26, 12, 32, 28, 4, 'L') + p('M26 17q0-5 5-5h22q5 0 5 5v4H26Z', 'B')
                 + c(31, 16.5, 1.6, 'A', 'none') + line('M31 27h18m-18 6h13', 'D', 2.0))
        pfeil = p('M21 47 33.5 34.5 30 31 44 28 41 42 37.5 38.5 25 51Z', 'B', 'I', 2.3)
        return hinten + vorne + pfeil + line('M26 42l7-7', 'H', 1.7)
    if k == 'notizbuch-gruen':
        return bicon('notizbuch')
    if k == 'notizbuch':
        # Fester Einband, sichtbarer Papierblock und klare Ringbindung.
        cover = r(13, 8, 39, 48, 5, 'B') + r(18, 11, 31, 42, 3, 'L')
        binding = r(12, 12, 8, 40, 3, 'M') + ''.join(
            c(16, y, 1.5, 'A', 'I', 1.2) for y in (18, 27, 36, 45))
        return cover + binding + line('M25 22h17m-17 8h17m-17 8h13', 'D', 2.1) + line('M25 44h9', 'H', 1.8)
    if k == 'ordner':
        # Aufklappbarer Ordner mit sichtbaren Papierkanten hinter der Front.
        rueckseite = p('M8 17q0-4 4-4h14l5 6h21q4 0 4 4v25H8Z', 'M')
        papier = p('M16 20h30q3 0 3 3v17H16Z', 'L') + line('M21 27h17m-17 6h13', 'D', 1.8)
        front = p('M7 27q0-4 4-4h44q4 0 3 4l-4 25q-.5 3-4 3H11q-4 0-4-4Z', 'B')
        return rueckseite + papier + front + line('M13 32h34m-33 6h24', 'H', 1.8)
    if k == 'quicknote':
        # Schnellnotiz als kleines Blatt mit Eselsohr, Linien und angesetztem Stift.
        blatt = doc_page(11, 7, 37, 49, 10, 4, 'L')
        stift = tilt(r(48, 24, 7, 23, 2, 'A', 'I', 1.8)
                     + p('M48 46h7l-3.5 9Z', 'M', 'I', 1.6)
                     + line('M50 29v12', 'H', 1.5), 38)
        return blatt + line('M18 23h19m-19 7h18m-18 7h12', 'D', 2.1) + stift
    if k == 'import':
        # Pfeil zeigt Material von oben in einen offenen Ablagekorb.
        box = p('M10 38v12q0 4 4 4h36q4 0 4-4V38', 'none', 'I', 3.2)
        lip = line('M8 38h13l4 7h14l4-7h13', 'I', 3.2)
        arrow = p('M27 8h10v17h9L32 40 18 25h9Z', 'B')
        return box + lip + arrow + line('M17 49h30', 'H', 2)
    if k == 'plus-icon':
        # Eine einzige, exakt symmetrische Plusform mit schlanken Armen und
        # halbrunden Endkappen; Höhe, Breite und vier Armenden sind gleichmäßig.
        silhouette = p('M32 8A5 5 0 0 1 37 13V25Q37 27 39 27H51A5 5 0 0 1 51 37H39Q37 37 37 39V51A5 5 0 0 1 27 51V39Q27 37 25 37H13A5 5 0 0 1 13 27H25Q27 27 27 25V13A5 5 0 0 1 32 8Z', 'B')
        bevel = (line('M29 14v9', 'H', 2.0) + line('M14 29h9', 'H', 2.0)
                 + line('M35 41v9', 'M', 2.0) + line('M41 35h9', 'M', 2.0))
        return silhouette + bevel
    if k == 'whiteboard':
        # Tafel mit umlaufendem Rahmen, zwei Füßen und einem Marker.
        board = r(7, 8, 50, 37, 4, 'L') + r(10, 11, 44, 31, 2, 'B')
        stand = line('M22 46l-5 10m25-10 5 10M18 56h28', 'I', 2.8)
        writing = line('M17 20h16m-16 7h24', 'H', 2.0)
        marker = group(r(39, 16, 5, 19, 2, 'A', 'I', 1.5) + p('M39 35h5l-2.5 5Z', 'M', 'I', 1.3), 'rotate(28 41.5 26)')
        return board + writing + marker
    if k == 'filter':
        # Trichterform mit geschlossenem Hals, klare erkennbare Filtersilhouette.
        return p('M8 12h48L38 34v15l-12 7V34Z', 'B') + line('M14 17h36', 'H', 2.0)
    if k == 'stundenplan':
        # Wochenraster mit Kopfzeile, Tages-Spalten und Stunden-Zeilen.
        kalender = r(8, 10, 48, 45, 5, 'L') + p('M8 20q0-10 10-10h28q10 0 10 10v5H8Z', 'B')
        ringe = line('M20 7v8m24-8v8', 'I', 2.8)
        raster = line('M13 31h38M13 40h38M13 49h38M22 27v24m10-24v24m10-24v24', 'D', 1.7)
        aktiv = r(34, 32, 6, 6, 1.2, 'A', 'I', 1.2)
        return kalender + ringe + raster + aktiv
    if k == 'chat':
        # Zwei überlappende Sprechblasen mit getrennten Schwänzen und kurzen Textzügen.
        hinten = p('M9 12q0-4 4-4h23q4 0 4 4v17q0 4-4 4H22l-8 7v-7q-5 0-5-5Z', 'M')
        vorne = p('M25 29q0-4 4-4h22q5 0 5 5v13q0 5-5 5h-3v7l-8-7H29q-4 0-4-5Z', 'L')
        return hinten + line('M15 17h18m-18 6h13', 'H', 1.8) + vorne + line('M32 36h16m-16 6h10', 'D', 1.8)
    # Klare, freistehende Bedienelemente: *2 ohne Hintergrundplatte.
    if k == 'pfeil-links':
        return line('M53 32H11M24 19L11 32l13 13', 'I', 4.5)
    if k == 'pfeil-rechts':
        return group(line('M53 32H11M24 19L11 32l13 13', 'I', 4.5), 'translate(64 0) scale(-1 1)')
    if k == 'enter-pfeil':
        return line('M52 15v13q0 5-5 5H12M23 22L12 33l11 11', 'I', 4.5)
    if k == 'mehr-punkte':
        return ''.join(c(x, 32, 3.5, 'I', 'none') for x in (18, 32, 46))
    if k == 'greifer-seitlich':
        # Griffpunkte mit nach außen weisenden Winkeln für horizontales Ziehen.
        return (line('M16 24L8 32l8 8M48 24l8 8-8 8', 'I', 3.6)
                + ''.join(c(x, y, 2.8, 'I', 'none')
                          for x in (27, 37) for y in (22, 32, 42)))
    if k == 'plus':
        # Fett freistehendes Plus, passend zu den Pfeil-Bedienelementen.
        return line('M32 12v40M12 32h40', 'I', 7)
    if k == 'greifer-fenster':
        # Drei diagonale Griffstriche unten rechts für Fenster-Größe (ziehen zum
        # Vergrößern/Verkleinern). Bewusst anders als greifer-seitlich (Punkte).
        return line('M22 40L40 22M30 50L50 30M38 56L56 38', 'I', 3.6)
    if k == 'lesezeichen-loeschen':
        # Dasselbe Band wie beim grünen Lesezeichen, in Rot mit Löschstrich.
        return (icon('lesezeichen') + line('M12 52L52 12', 'H', 7)
                + line('M12 52L52 12', 'I', 3.4))
    # Alle Lesezeichen teilen dieselbe freistehende Bandkontur.
    if k in {'lesezeichen-rand', 'lesezeichen-gefuellt'}:
        fuellung = ''
        if k == 'lesezeichen-gefuellt':
            # 25 % Transparenz; der Rand wird separat voll deckend gezeichnet.
            fuellung = '<g opacity="0.75">' + p(BOOKMARK_RIBBON, 'B', 'none') + '</g>'
        return fuellung + p(BOOKMARK_RIBBON, 'none', 'I', 2.6)
    # Navigation: bestehende Formen; *3 verwendet eine eigene Serienpalette.
    if k in {'seitenleiste', 'suche', 'weltkugel', 'lesemodus', 'seite-hinzufuegen', 'mehr', 'lesezeichen'}:
        return icon(k)
    if k == 'teilen':
        return (p('M15 29v21q0 4 4 4h26q4 0 4-4V29', 'none', 'I', 3.2)
                + p('M27 37V18h-7L32 6l12 12h-7v19Z', 'B')
                + line('M30 18v14', 'H', 2))
    # Gemeinsame Umwandlungsgeste: von links nach rechts, Ziel jeweils groß und lesbar.
    if k in {'konvertieren-text', 'konvertieren-mathe', 'konvertieren-handschrift', 'konvertieren-menue'}:
        arrow = (p('M9 29h19v-6l10 9-10 9v-6H9Z', 'B')
                 + line('M12 31h12', 'H', 1.8))
        if k == 'konvertieren-text':
            return arrow + line('M39 20h17M47.5 20v25M41 45h13', 'I', 3.2)
        if k == 'konvertieren-mathe':
            return arrow + line('M40 24h15M47.5 17v14M40 39h15M40 45h15', 'I', 3.2)
        if k == 'konvertieren-handschrift':
            return arrow + line('M39 42q3-17 6-17 2 0-1 12-1 5 2 5 2 0 5-8-2 8 1 8 2 0 4-4', 'I', 3.2)
        return (p('M10 17h22v-6l11 10-11 10v-6H10Z', 'B')
                + p('M54 47H32v6L21 43l11-10v6h22Z', 'M')
                + line('M13 19h15M51 45H36', 'H', 1.8))
    if k == 'play':
        return (p('M19 11Q19 8 22 10L53 29Q57 32 53 35L22 54Q19 56 19 53Z', 'B')
                + line('M24 18l19 12', 'H', 2.2))
    if k == 'pause':
        return (r(13, 10, 14, 44, 3, 'B') + r(37, 10, 14, 44, 3, 'M')
                + line('M18 16v31M42 16v31', 'H', 2.2))
    if k == 'timer':
        # Countdown: offenes Restzeitsegment statt Stoppuhr-Krone.
        return (c(32, 32, 23, 'B') + c(32, 32, 17.5, 'L', 'I', 2.2)
                + p('M32 32V17A15 15 0 1 1 17 32Z', 'M', 'none')
                + line('M32 17v15l10 6', 'I', 2.6)
                + line('M32 11v3M50 32h3M32 50v3M11 32h3', 'D', 2)
                + c(32, 32, 2.5, 'B', 'I', 1.8))
    if k == 'stoppuhr':
        return icon(k)
    if k == 'schliessen':
        # Flächiges Kreuz ohne Hintergrundplatte, passend zu Play/Pause.
        return (p('M17 10L32 25L47 10L54 17L39 32L54 47L47 54L32 39L17 54L10 47L25 32L10 17Z', 'B')
                + line('M17 16l12 12M36 36l12 12', 'H', 2.2))
    if k == 'bild-zuschneiden':
        # Zwei ineinander verschränkte Zuschnittwinkel mit kleiner Landschaft.
        return (r(20, 20, 27, 27, 1, 'L', 'none')
                + c(39, 27, 3, 'A', 'none')
                + p('M21 43l8-10 6 6 4-4 7 8Z', 'B', 'none')
                + line('M16 9v33q0 6 6 6h33M9 16h33q6 0 6 6v33', 'I', 5)
                + line('M16 10v31M10 16h31', 'B', 2))
    if k == 'tabelle':
        return (r(8, 10, 48, 44, 4, 'L')
                + p('M8 14q0-4 4-4h40q4 0 4 4v8H8Z', 'B')
                + line('M24 22v32M40 22v32M8 33h48M8 43.5h48', 'I', 2)
                + line('M14 16h14', 'H', 2))
    if k in ('rueckgaengig', 'vorgaengig'):
        a = line('M11 27h22c12 0 20 7 20 19M11 27l10-10M11 27l10 10', 'I', 2.8)
        return a if k == 'rueckgaengig' else group(a, 'translate(64 0) scale(-1 1)')
    if k == 'schriftart':
        # Kontrastreiches typografisches Aa: großes A und kleineres a mit Punze.
        return (group(p('M7 51 21 14q1-3 3-3h3l15 40h-7l-3.5-10H19l-3.5 10Z', 'B')
                      + p('M21.5 34h9l-4.5-13Z', 'L', 'I', 1.8)
                      + line('M9 51h9M33 51h10', 'I', 2.6)
                      + line('M15 38 23 17', 'H', 1.8), 'translate(1 0) scale(.82 1)')
                + group(p('M51 32q-3-3-7-3-8 0-8 11t8 11q4 0 7-3v3h5V30h-5Z', 'M')
                        + p('M46 35q-5 0-5 5t5 5q5 0 5-5t-5-5Z', 'L', 'I', 1.6), 'translate(2 0)'))
    if k in ('sperren', 'entsperren'):
        shackle = (line('M20 29V22a12 12 0 0 1 24 0v7', 'I', 5.5)
                   if k == 'sperren' else line('M20 29V21a12 12 0 0 1 23-4', 'I', 5.5))
        return (shackle + r(13, 27, 38, 29, 5, 'B')
                + line('M19 32h13', 'H', 2) + c(32, 39, 3.2, 'I', 'none')
                + line('M32 41v6', 'I', 3))
    if k in ('text-links', 'text-mittig', 'text-rechts'):
        coords = {'text-links': [(10,54),(10,40),(10,54),(10,34)],
                  'text-mittig': [(10,54),(17,47),(10,54),(20,44)],
                  'text-rechts': [(10,54),(24,54),(10,54),(30,54)]}[k]
        return ''.join(line(f'M{x} {y}H{end}', 'I' if i % 2 == 0 else 'M', 3.3)
                       for i, ((x,end), y) in enumerate(zip(coords, (16,26,36,46))))
    if k == 'textformat':
        # B als gefüllter Umriss, I als schlanke, geneigte Antiqua mit Serifen.
        return (p('M10 12h14q11 0 11 10 0 6-5 8 7 2 7 10 0 12-13 12H10Z', 'B')
                + p('M18 19v8h6q4 0 4-4t-4-4ZM18 34v11h6q5 0 5-5.5T24 34Z', 'L', 'none')
                + line('M46 13h12M40 51h12M52 13 46 51', 'I', 2.4))
    if k == 'textzeilenabstand':
        return (line('M29 15h26M29 26h19M29 37h26M29 48h19', 'M', 3.2)
                + line('M15 12v40M9 18l6-6 6 6M9 46l6 6 6-6', 'I', 2.7))
    if k == 'stecknadel':
        return tilt(line('M32 37v21', 'I', 2.6)
                    + p('M22 9h20l-2 5-3 3v12l6 6v4H21v-4l6-6V17l-3-3Z', 'B')
                    + line('M27 12h10M30 19v8', 'H', 2), 35)
    if k == 'bild':
        return (r(8, 13, 48, 38, 4, 'L') + c(43, 23, 4, 'A', 'I', 1.8)
                + p('M10 46l13-16 10 11 6-6 15 11v4H10Z', 'B', 'I', 2)
                + line('M14 19h11', 'H', 2))
    if k == 'datei':
        return doc_page(14, 8, 36, 48, 11) + line('M21 29h22M21 36h22M21 43h14', 'M', 2.3)
    if k == 'ki-bild-playground':
        return (r(8, 14, 48, 37, 4, 'L')
                + p('M10 47l12-15 9 10 6-6 9 11Z', 'B', 'I', 2)
                + p('M42 8q1.5 7 8 8.5-6.5 1.5-8 8.5-1.5-7-8-8.5Q40.5 15 42 8Z', 'A', 'I', 2)
                + line('M53 26v7M49.5 29.5h7', 'M', 2))
    if k == 'dokument-scannen':
        return (doc_page(20, 12, 25, 40, 7, 3)
                + line('M25 27h14M25 33h14M25 39h9', 'M', 2)
                + line('M8 23v-8q0-5 5-5h5M46 10h5q5 0 5 5v8M8 41v8q0 5 5 5h5M46 54h5q5 0 5-5v-8', 'I', 3)
                + line('M8 32h48', 'B', 2.8))
    if k == 'kamera':
        return (p('M10 22h9l4-7h18l4 7h9q3 0 3 4v24q0 4-4 4H11q-4 0-4-4V26q0-4 3-4Z', 'B')
                + c(32, 37, 12, 'L') + c(32, 37, 7, 'M', 'I', 2)
                + line('M13 27h6', 'H', 2.5) + c(49, 27, 2, 'A', 'I', 1.5))
    if k == 'importieren':
        return (p('M9 36v13q0 5 5 5h36q5 0 5-5V36H43l-4 6H25l-4-6Z', 'B')
                + line('M32 8v25M23 24l9 9 9-9', 'I', 3.5)
                + line('M15 48h12', 'H', 2))
    if k == 'blitz':
        return (p('M36 5 15 35h14l-3 24 24-34H35Z', 'B', 'I', 2.8)
                + p('M35 13 22 32h12l-2 15 12-18H32Z', 'A', 'none')
                + line('M37 11 32 19', 'H', 2.0))
    if k == 'runde-kurven':
        # Zwei gegensinnig verlaufende Halbkreisbögen: oben links beginnend,
        # mit freiem Ende unten rechts. Nur Anfang und Ende sind als Punkte markiert.
        curve = 'M12 12V19 C12 34 50 19 50 34 C50 49 25 39 25 52 H52'
        return (p(curve, 'none', 'I', 7.0) + p(curve, 'none', 'B', 3.3)
                + c(12, 12, 5.2, 'L') + c(52, 52, 5.2, 'A'))
    if k == 'eckige-linien':
        # Derselbe Verlauf mit rechtwinkligen Richtungswechseln statt Bögen.
        angle = 'M12 12V19H50V34H25V52H52'
        return (p(angle, 'none', 'I', 7.0) + p(angle, 'none', 'B', 3.3)
                + c(12, 12, 5.2, 'L') + c(52, 52, 5.2, 'A'))
    if k == 'kurven-und-linien':
        # Ein einzelner, weich durchgezogener organischer Kreiszug ohne
        # wellige Mehrfachbögen. Anfang und Ende lassen unten links eine Lücke.
        organic = ('M13 43 C10 37 11 29 15 23 '
                   'C20 14 30 10 38 14 C47 17 53 25 51 34 '
                   'C52 43 44 50 37 50 C32 52 26 54 21 52')
        # Das kleinere, präzise Quadrat sitzt hinten rechts oben. Es wird an der
        # organischen Kreisfläche abgeschnitten, bleibt außerhalb als klare Form lesbar.
        clipped_square = (
            '<defs><mask id="square-clipped-by-organic-circle" '
            'maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
            '<rect x="0" y="0" width="64" height="64" fill="white"/>'
            f'<path d="{organic}Z" fill="black"/>'
            '</mask></defs>'
            '<g mask="url(#square-clipped-by-organic-circle)">'
            + r(34, 7, 26, 26, 0, 'none', 'I', 2.8) + '</g>')
        return (clipped_square
                + p(organic, 'none', 'I', 6.8) + p(organic, 'none', 'B', 3.2))
    if k == 'dicken':
        # Exakt dieselbe Geometrie wie das freigegebene grüne Normal-Icon;
        # *2 liefert daraus die monochromen Varianten.
        return icon('dicken')
    if k == 'zoom-fenster':
        # Kleine ganze Seite mit markierter Textstelle; darüber ein separates
        # Vergrößerungsfenster, in dem die Handschrift deutlich größer erscheint.
        page = (doc_page(8, 7, 36, 50, 9, 4, 'L')
                + line('M14 17h13m-13 5h12m-12 5h10', 'D', 1.8)
                + line('M15 38q3-4 5 0t5 0', 'M', 1.8)
                + r(14, 32, 13, 12, 1.5, 'none', 'A', 1.8))
        connector = line('M27 33l5 2', 'I', 2.2)
        window = (r(29, 22, 31, 31, 4, 'M')
                  + r(26, 19, 31, 31, 4, 'B')
                  + r(29, 22, 25, 25, 2, 'L', 'I', 1.8)
                  + line('M32 33q3-9 6 0t5 0 4-7 5 0', 'D', 3.0)
                  + line('M32 42q4-3 8 0t8 0', 'M', 2.2))
        return page + connector + window
    if k in ('linienanfang', 'linienende'):
        # Spiegelbildliche Linien-Endpunktwahl: Startpunkt mit Laufrichtung bzw.
        # Laufrichtung mit markiertem Endpunkt.
        if k == 'linienanfang':
            shaft = 'M18 32H49'
            arrow = 'M19 25L7 32L19 39Z'
            marker = c(51, 32, 4.4, 'A', 'I', 2.0)
        else:
            shaft = 'M17 32H46'
            arrow = 'M45 25L57 32L45 39Z'
            marker = c(13, 32, 4.4, 'A', 'I', 2.0)
        return (p(shaft, 'none', 'I', 6.0) + p(shaft, 'none', 'B', 2.8)
                + p(arrow, 'B', 'I', 2.6) + marker)
    if k == 'zoom-handschrift':
        # Schlichter Kasten mit einem angefangenen, geschwungenen L.
        # Viele kurze, anschließende Teilstrecken erzeugen ein weiches Ausfaden.
        frame = r(7, 8, 50, 44, 4, 'L', 'I', 2.8)
        strokes = [
            ('M18 34 C14 28 16 20 22 19', 1.00, 2.8),
            ('M22 19 C28 18 30 24 26 29', 0.94, 2.8),
            ('M26 29 C23 33 18 34 20 38', 0.88, 2.8),
            ('M20 38 C22 42 28 40 32 34', 0.82, 2.8),
            ('M32 34 C36 27 34 20 37 17', 0.76, 2.8),
            ('M37 17 C40 14 43 18 41 24', 0.70, 2.8),
            ('M41 24 C39 31 34 37 35 40', 0.64, 2.8),
            ('M35 40 C36 43 41 39 44 36', 0.54, 2.7),
            ('M44 36 C46 34 48 33 49 32', 0.44, 2.6),
            ('M49 32 Q49.6 31.5 50 31.5', 0.38, 2.4),
            ('M50 31.5 Q50.5 31 50.8 31', 0.33, 2.2),
            ('M50.8 31 Q51.1 30.5 51.3 30.5', 0.28, 2.0),
            ('M51.3 30.5 Q51.6 30 51.8 30', 0.23, 1.8),
            ('M51.8 30 Q52 29.8 52.2 29.8', 0.18, 1.6),
            ('M52.2 29.8 Q52.4 29.6 52.5 29.6', 0.14, 1.4),
            ('M52.5 29.6 Q52.6 29.4 52.7 29.4', 0.10, 1.2),
        ]
        ink_parts = []
        for index, (d, opacity, width) in enumerate(strokes):
            cap = 'round' if index == 0 else 'butt'
            ink_parts.append(p(d, 'none', 'D', width,
                               f'stroke-opacity="{opacity}" stroke-linecap="{cap}"'))
        ink = ''.join(ink_parts)
        handle = (line('M54 48l7 7', 'I', 5.0)
                  + line('M54 48l7 7', 'B', 2.4))
        lens = (c(49, 43, 9, 'A', 'I', 2.6)
                + line('M45 43h8m-4-4v8', 'D', 2.8))
        return frame + ink + handle + lens
    if k == 'textfeld-stil':
        # Beispieltext plus drei kleine Regler für Schrift- und Texteffekte.
        page = r(9, 11, 46, 43, 5, 'M') + r(12, 8, 42, 46, 4, 'L')
        letter_a = (p('M15 43 23 18h5l9 25h-6l-2-7h-7l-2 7Z', 'B')
                    + p('M23 32h8', 'none', 'I', 2.2)
                    + line('M18 46h17', 'M', 2.2))
        sliders = (line('M39 22h11M39 32h11M39 42h11', 'I', 2.1)
                   + c(44, 22, 3.1, 'A', 'I', 1.5)
                   + c(47, 32, 3.1, 'B', 'I', 1.5)
                   + c(41.5, 42, 3.1, 'A', 'I', 1.5))
        return page + letter_a + sliders
    if k in ('rueckgaengig-dick', 'vorgaengig-dick'):
        arrow = 'M11 27h22c12 0 20 7 20 19M11 27l10-10M11 27l10 10'
        bold = p(arrow, 'none', 'I', 6.2) + p(arrow, 'none', 'B', 3.2)
        return bold if k == 'rueckgaengig-dick' else group(bold, 'translate(64 0) scale(-1 1)')
    if k == 'objekt-hinzufuegen':
        return (r(10, 13, 31, 38, 4, 'L') + r(15, 9, 31, 38, 4, 'B')
                + p('M20 18h17m-17 7h11', 'none', 'H', 2.0)
                + line('M20 34h14m-14 6h9', 'D', 2.0)
                + c(47, 46, 11, 'A') + line('M41 46h12m-6-6v12', 'D', 2.8))
    if k == 'sticker-hinzufuegen':
        return (p('M11 20q0-7 7-8l24-4q8-1 9 7l3 17q1 4-3 8L40 52q-2 2-6 2l-15 1q-6 0-7-7Z', 'B')
                + p('M36 54q5-7 4-14 7 2 14-3Z', 'L')
                + c(24, 27, 2.2, 'F', 'none') + c(38, 25, 2.2, 'F', 'none')
                + line('M24 34q7 5 13-2', 'F', 2.3) + line('M16 18l7-1', 'H', 1.8)
                + c(49, 48, 10, 'A') + line('M44 48h10m-5-5v10', 'D', 2.6))
    if k == 'verschieben':
        body = 'M32 6.5l10 10.5H36v11h11v-6L57.5 32 47 42v-6H36v11h6L32 57.5 22 47h6V36H17v6L6.5 32 17 22v6h11V17h-6Z'
        return p(body, 'B', 'I', 2.6) + c(32, 32, 5.8, 'A', 'I', 2.3)
    if k == 'glaskachel':
        # Platzhalter für die Vorschau: Glas-Motive (*G) liefern echte Bilder.
        return r(6, 6, 52, 52, 12, 'M', 'B', 2.6) + line('M16 20h32', 'H', 2)

    # ── Dokument-Handlungen (Owner-Auftrag, *1) ─────────────────────────────
    if k == 'dokument-importieren':
        # Aktives Blatt mit Falz und Textzeilen; ein kräftiger Pfeil führt oben hinein,
        # ein zweites, kleineres Blatt liegt versetzt dahinter (mehrere Dokumente offen).
        hinten = doc_page(30, 13, 22, 32, 6, 3, 'M') + line('M36 23h10m-10 6h7', 'M', 1.6)
        blatt = doc_page(12, 10, 32, 44, 9, 4, 'L') + line('M19 30h17m-17 7h17m-17 7h11', 'D', 2.0)
        pfeil = p('M28 39v-11h-7L33 16l12 12h-7v11Z', 'B', 'I', 2.4)
        return hinten + blatt + pfeil + line('M30 34v-8', 'H', 1.8)
    if k == 'in-anderem-dokument-importieren':
        # Dokumente-Bibliothek: drei gestapelte Blätter mit Auswahlrahmen, darüber ein
        # leeres Ziel-Dokument. Der Pfeil zeigt in das gewählte andere Dokument.
        stabel = (group(doc_page(9, 22, 20, 30, 6, 3, 'M'), 'rotate(-8 19 37)')
                  + group(doc_page(10, 18, 20, 30, 6, 3, 'L'), 'rotate(-3 20 33)'))
        ziel = doc_page(30, 12, 25, 36, 7, 3, 'L') + line('M36 26h13m-13 6h13m-13 6h8', 'D', 1.8)
        pfeil = p('M21 29h6v-5l8 7-8 7v-5h-6Z', 'B', 'I', 2.2)
        rahmen = p('M12 26q0-3 3-3h5m-8 8v-2M12 42v2q0 3 3 3h5', 'none', 'I', 2.0)
        haken = c(47, 44, 8, 'B') + line('M43 44l3 3 6-6', 'H', 2.6)
        return stabel + ziel + pfeil + rahmen + haken
    if k == 'als-bild-einfuegen':
        # Seite, auf der ein Bild-Rahmen mit Bergsilhouette und Sonne liegt; darunter ein
        # zweites, kleineres Bild als Beleg für „als Bild".
        seite = doc_page(12, 8, 35, 46, 10, 4, 'L')
        bild = r(17, 16, 25, 20, 3, 'M') + c(35, 23, 3, 'A', 'I', 1.6) + p('M19 34l8-10 5 6 3-3 4 5Z', 'B', 'I', 1.7)
        streifen = line('M21 42h18M21 48h12', 'D', 2.0)
        return seite + bild + streifen + line('M19 18h6', 'H', 1.7)
    if k == 'als-hintergrund-vorlage':
        # Seite mit gezeichnetem Inhalt vorn, dahinter ein Vorlagenblatt mit Bildmotiv:
        # Die Vorlage wird für den Seitenhintergrund übernommen.
        vorlage = r(12, 10, 40, 44, 4, 'M') + p('M15 44l11-15 7 9 5-5 8 11Z', 'L', 'I', 2.0)
        vorlage += c(42, 20, 3.4, 'A', 'I', 1.6)
        seite = r(19, 20, 33, 36, 4, 'L') + line('M25 30h18m-18 6h18m-18 6h11', 'D', 2.0)
        return vorlage + seite + line('M24 24h9', 'H', 1.8)
    if k == 'ki-assistent':
        # Runder Assistent mit freundlichem Gesicht und Funkeln: die KI als Gegenüber.
        gesicht = c(30, 32, 20, 'B') + c(30, 32, 13.5, 'L', 'I', 2.0)
        augen = c(24, 30, 2.4, 'I', 'none') + c(36, 30, 2.4, 'I', 'none')
        mund = line('M24 38q6 6 12 0', 'I', 2.2)
        funke = p('M52 10q1.5 6 7 7.5-5.5 1.5-7 7.5-1.5-6-7-7.5Q50.5 16 52 10Z', 'A', 'I', 1.8)
        antenne = line('M30 12V7', 'I', 2.4) + c(30, 5.5, 2.6, 'A', 'I', 1.6)
        return gesicht + antenne + augen + mund + funke + line('M17 24q2-5 7-6', 'H', 1.7)
    if k == 'wiederherstellen':
        # Gelöschtes Blatt wird sichtbar aus einem geöffneten Papierkorb zurückgeholt.
        blatt = doc_page(19, 5, 26, 38, 7, 3, 'L') + line('M24 15h11m-11 5h9', 'D', 1.8)
        korb = (p('M13 28H51L47 54q-.5 4-4 4H21q-4 0-4-4Z', 'B', 'I', 2.8)
                + line('M11 28h42', 'I', 3.2)
                + line('M25 21h14m-11-4h8', 'I', 2.5)
                + line('M25 35v14m7-14v14m7-14v14', 'D', 1.8))
        return blatt + korb
    if k == 'als-neue-seite-einfuegen':
        # Importiertes Blatt wird als eigenständige Seite hinter ein Seitenpaar gesetzt.
        hinten = doc_page(7, 14, 27, 37, 8, 3, 'M')
        vorn = doc_page(20, 8, 35, 48, 10, 4, 'L') + line('M27 24h17m-17 7h19m-19 7h13', 'D', 1.9)
        badge = c(47, 48, 9, 'A') + line('M42 48h10m-5-5v10', 'H', 2.6)
        return hinten + vorn + badge
    if k == 'seite-am-dokumentende-einfuegen':
        # Zwei Seiten untereinander; dieselbe Einfügenaht/Plus-Sprache wie „oberhalb/unterhalb“.
        seam = 'stroke-dasharray="4 4"'
        obere_seite = doc_page(18, 3, 28, 18, 5, 2, 'B') + line('M22 9h12m-12 4h16', 'H', 1.5)
        untere_seite = doc_page(18, 25, 28, 18, 5, 2, 'L') + line('M22 31h13m-13 4h16', 'D', 1.5)
        naht = p('M7 52h13M44 52h13', 'none', 'M', 2.2, seam)
        badge = c(32, 52, 8.5, 'B') + line('M27 52h10m-5-5v10', 'H', 2.8)
        return obere_seite + untere_seite + naht + badge
    if k == 'youtube':
        # Eigenständige Video-Plakette mit abgerundeter Form und deutlich lesbarem Play-Zeichen.
        rahmen = r(7, 15, 50, 34, 9, 'B')
        display = p('M28 23 42 32 28 41Z', 'L', 'I', 1.8)
        return rahmen + display + line('M14 20h7', 'H', 1.5)
    if k == 'web-mini-browser':
        # Kompaktes Mini-Fenster mit Browser-Chrome und kleiner Weltkugel als Web-Signal.
        fenster = r(7, 10, 50, 44, 5, 'L') + p('M7 20q0-10 10-10h30q10 0 10 10v4H7Z', 'B')
        punkte = c(14, 17, 1.3, 'A', 'I', 1.1) + c(19, 17, 1.3, 'L', 'I', 1.1)
        kugel = c(32, 39, 11, 'B', 'I', 2) + p('M32 28c-6 5-6 17 0 22m0-22c6 5 6 17 0 22', 'none', 'L', 1.6)
        return fenster + punkte + kugel + line('M22 39h20m-10-11v22', 'I', 1.5)
    if k == 'inhalt-anzeigen':
        # Inhaltsvorschau als gestaltete Seite mit Bildfeld und kompakten Textzeilen,
        # bewusst ohne Augenmotiv (damit keine Nähe zum Nur-Lesemodus entsteht).
        seite = doc_page(10, 5, 44, 54, 10, 4, 'L')
        titel = line('M17 17h24', 'B', 2.7) + line('M17 21h16', 'D', 1.7)
        bild = (r(17, 27, 13, 12, 2, 'A', 'I', 1.8)
                + p('M18.5 37 22.5 32l2.5 2.5 2-2 3 4.5Z', 'L', 'I', 1.1))
        text = line('M34 29h13m-13 5h11m-30 11h30m-30 5h25', 'D', 1.9)
        marker = c(19, 55, 1.5, 'B', 'none') + c(25, 55, 1.5, 'A', 'none') + c(31, 55, 1.5, 'B', 'none')
        return seite + titel + bild + text + marker
    raise KeyError(k)

# ── Gruppentabellen: (Gruppe, [(slug, Anzeigename, Palette, Stern-Code)]) ───
GROUPS = [
 ('Werkzeugleiste', [('stift','Stift','fern','23'),('freihandlasso','Freihandlasso','fern','23'),('boxlasso','Boxlasso','sea','23'),('radiergummi','Radiergummi','coral','23'),('textfeld','Textfeld','fern','23'),('formen','Formen','iris','23'),('sticker','Objekte · Sticker','honey','23'),('bilder','Bilder','cobalt','23'),('notizzettel','Notizzettel','honey','23'),('laserpointer','Laserpointer','ember','23')]),
 ('Navigation & Seiten', [('seiten','Seiten','fern','1')]),
 ('Schreibspitzen', [('fueller','Füller','fern','23'),('kugelschreiber','Kugelschreiber','cobalt','23'),('pinsel','Pinsel','ember','23')]),
 ('Zeichenwerkzeuge', [('textmarker','Textmarker','fern','23'),('bleistift','Bleistift','honey','23'),('tape','Tape','sea','23'),('formen-werkzeug','Formen','iris','23')]),
 ('Radierer', [('praezisionsradierer','Präzisionsradierer','sea','3'),('standardradierer','Standardradierer','coral','3'),('strichradierer','Strichradierer','iris','3')]),
 ('Verlauf', [('rueckgaengig','Rückgängig','fern','2'),('vorgaengig','Vorgängig','fern','2')]),
 ('App-Navigation', [('haus','Haus · Startseite','fern','2'),('schliessen','Kreuz · Schließen','fern','2')]),
 ('Bearbeiten', [('groesse-aendern','Größe ändern','fern','1'),('ausschneiden','Ausschneiden','fern','1'),('duplizieren','Duplizieren','fern','1'),('loeschen','Löschen','rot','S'),('kopieren','Kopieren','fern','1'),('einfuegen','Einfügen','fern','1'),('farbe-aendern','Farbe ändern','fern','1'),('bild-zuschneiden','Bild zuschneiden','fern','1')]),
 ('Ebenen', [('ebene-nach-vorne','Ebene nach vorne','fern','1'),('ebene-nach-hinten','Ebene nach hinten','fern','1')]),
 ('Umwandeln', [('umwandeln','Umwandeln','fern','1'),('umwandeln-in-text','In Text umwandeln','fern','1'),('umwandeln-in-mathe','In Mathe umwandeln','fern','1')]),
 ('Objekte & Aufnahme', [('objekt-erstellen','Objekt erstellen','fern','1'),('bildschirmfoto','Bildschirmfoto','fern','1')]),
 ('Ansicht & Werkzeuge', [('lineal','Lineal','honey','23'),('zoom-ansicht','Zoom Ansicht','cobalt','23'),('stoppuhr','Stoppuhr','ember','23'),('scrollrichtung-vertikal','Scrollrichtung vertikal','fern','1'),('scrollrichtung-horizontal','Scrollrichtung horizontal','fern','1'),('seitenleiste-links','Seitenleiste links','fern','1'),('seitenleiste-rechts','Seitenleiste rechts','fern','1')]),
 ('Seiten', [('seite-drehen','Seite drehen','fern','1'),('seite-nach-rechts-drehen','Seite nach rechts drehen','fern','1'),('seite-nach-links-drehen','Seite nach links drehen','fern','1'),('seite-180-drehen','180 Grad drehen','fern','1'),('gehe-zu-seite','Gehe zu Seite','fern','1'),('seite-leeren','Seite leeren','rot','S'),('gliederung','Gliederung','fern','1')]),
 ('Organisation', [('favorit','Favorit','fern','1'),('vorlage-wechseln','Vorlage wechseln (Farbpalette)','fern','1'),('bestimmte-objekte-loeschen','Bestimmte Objekte löschen','fern','1')]),
 ('Einstellungen & Export', [('einstellungen','Einstellungen (Zahnrad)','fern','12'),('alles-exportieren','Alles exportieren','fern','1'),('seite-exportieren','Seite exportieren','fern','1'),('pdf','PDF','fern','12')]),
 ('Zeichnen', [('bezier-kurve-anpassen','Bezier Kurve anpassen','fern','1'),('bezier-punkte-verschieben','Bezier Punkte verschieben','fern','1'),('dicken','Dicken','fern','1')]),
 ('Freigegebene Beta-Motive', [('duplizieren','Duplizieren','fern','1'),('verschieben','Verschieben','fern','1'),('einklappen-pfeile','Einklappen (Pfeile)','fern','1'),('ausklappen-pfeile','Ausklappen (Pfeile)','fern','1'),('einklappen','Einklappen','fern','1'),('ausklappen','Ausklappen','fern','1')]),
 ('Übernommene Beta-Motive', [('bild-zuschneiden','Bild zuschneiden (neu)','fern','1'),('tabelle','Tabelle','fern','1'),('rueckgaengig','Rückgängig (dünn)','fern','2'),('vorgaengig','Vorgängig (dünn)','fern','2'),('sperren','Sperren','fern','1'),('entsperren','Entsperren','fern','1'),('schriftart','Schriftart','fern','1'),('text-links','Text linksbündig','fern','12'),('text-mittig','Text zentriert','fern','12'),('text-rechts','Text rechtsbündig','fern','12'),('textformat','Textformat','fern','1'),('textzeilenabstand','Textzeilenabstand','fern','1'),('stecknadel','Stecknadel','pin','23'),('bild','Bild','fern','1'),('datei','Datei','fern','1'),('ki-bild-playground','KI Bild Playground','fern','1'),('dokument-scannen','Dokument scannen','fern','1'),('kamera','Kamera','fern','1'),('importieren','Importieren','fern','1')]),
]
PROMOTED_GROUPS = [
 ('Tabelle', [('tabelle','Tabelle · monochrom','fern','2')]),
 ('Kurven & Linien', [('runde-kurven','Runde Kurven','fern','12'),('eckige-linien','Eckige Linien','fern','12'),('kurven-und-linien','Kurven und Linien','fern','12')]),
 ('Objekte & Verschieben', [('objekt-hinzufuegen','Objekt hinzufügen','fern','12'),('sticker-hinzufuegen','Sticker hinzufügen','fern','12'),('verschieben','Verschieben','fern','12')]),
 ('Blitz', [('blitz','Blitz','honey','32')]),
 ('Textfeld-Stil', [('textfeld-stil','Textfeld Stil','fern','1')]),
 ('Verlauf · kräftigere Variante', [('rueckgaengig-dick','Rückgängig (dick)','fern','2'),('vorgaengig-dick','Vorgängig (dick)','fern','2')]),
 ('Stiftdicke', [('dicken','Dicken','fern','2')]),
 ('Zoom-Ansicht', [('zoom-fenster','Zoom-Fenster','fern','12')]),
 ('Zoom-Ansicht · Handschrift', [('zoom-handschrift','Zoom-Handschrift','fern','12')]),
 ('Linienanfang & Linienende', [('linienanfang','Anfang der Linie','fern','12'),('linienende','Ende der Linie','fern','12')]),
]
# Vollständige Beta-Freigabe: bisherige Gruppen B01–B10 werden G19–G28.
GROUPS += PROMOTED_GROUPS
GROUPS += [
 ('Wiedergabe & Zeit', [('play','Play','fern','1'),('pause','Pause','fern','1'),
                       ('timer','Timer','fern','1'),('stoppuhr','Stoppuhr','fern','1'),
                       ('schliessen','Kreuz · Schließen','fern','1')]),
]
GROUPS += [
 ('Navigation & Teilen', [('seitenleiste','Seitenleiste','fern','123'),
                           ('suche','Suche','fern','123'),('weltkugel','Weltkugel · Internet','fern','123'),
                           ('lesemodus','Nur Lesemodus','fern','123'),
                           ('seite-hinzufuegen','Seite hinzufügen','fern','123'),
                           ('teilen','Teilen','fern','123'),('mehr','Mehr','fern','123')]),
 ('Umwandeln', [('konvertieren-text','In Text umwandeln','fern','12'),
                ('konvertieren-mathe','In Mathe umwandeln','fern','12'),
                ('konvertieren-handschrift','In Handschrift umwandeln','fern','12'),
                ('konvertieren-menue','Umwandeln · Untermenü','fern','12')]),
 ('Bedienelemente', [('pfeil-links','Pfeil nach links','fern','2'),
                     ('pfeil-rechts','Pfeil nach rechts','fern','2'),
                     ('enter-pfeil','Enter · Pfeil','fern','2'),
                     ('mehr-punkte','Mehr · Punkte','fern','2'),
                     ('greifer-seitlich','Greifer · seitlich ziehen','fern','2'),
                     ('plus','Plus','fern','2'),
                     ('greifer-fenster','Fenstergröße · Greifer unten rechts','fern','2')]),
 ('Lesezeichen', [('lesezeichen','Lesezeichen','fern','1'),
                  ('lesezeichen-rand','Lesezeichen · Rand','fern','2'),
                  ('lesezeichen-gefuellt','Lesezeichen · gefüllt (25 % transparent)','fern','2'),
                  ('lesezeichen-loeschen','Lesezeichen · löschen','rot','S')]),
 ('Seiten & Fenster', [('bewegen-in','Bewegen in …','fern','1'),
                       ('seite-oberhalb-einfuegen','Seite oberhalb einfügen','fern','13'),
                       ('seite-unterhalb-einfuegen','Seite unterhalb einfügen','fern','13'),
                       ('seite-zur-gliederung-hinzufuegen','Seite zur Gliederung hinzufügen','fern','1'),
                       ('exportieren','Exportieren','fern','1'),
                       ('in-neuem-fenster-oeffnen','In neuem Fenster öffnen','fern','1')]),
]
# Bisherige Beta-Motive werden auf Owner-Anweisung vollständig freigegeben.
GROUPS += [
 ('Notizen & Organisation', [('notizbuch','Notizbuch','cobalt','23'),('quicknote','Quicknote','honey','23')]),
 ('Dateien', [('ordner','Ordner','honey','23'),('import','Import','sea','23')]),
 ('Werkzeuge & Übersicht', [('plus-icon','Plus Icon','fern','12'),('whiteboard','Whiteboard','sea','23'),('filter','Filter','fern','12')]),
 ('Stundenplan & Kommunikation', [('stundenplan','Stundenplan','cobalt','23'),('chat','Chat','iris','23')]),
]
# Die bisherigen Beta-Motive wurden auf Owner-Anweisung vollständig nach Normal/G39–G45 übernommen.
GROUPS += [
 ('Ansicht & Fenster', [('split-screen','Split Screen','fern','12'),('in-neuem-fenster-oeffnen','In neuem Fenster öffnen','fern','1')]),
 ('Dateien & Favoriten', [('ordner-gruen','Ordner · grün','fern','1'),('ordner-inhalte-entnehmen','Inhalte aus Ordner herausnehmen','fern','1'),('lesezeichen-favorit-offen','Favoritenstern · offen','fern','2'),('lesezeichen-favorit-gelb','Favoritenstern · Gelb','honey','3')]),
 ('Verschieben & Notizen', [('verschieben-links','Verschieben nach links','fern','1'),('verschieben-rechts','Verschieben nach rechts','fern','1'),('notizbuch-gruen','Notizbuch · grün','fern','1')]),
 ('Weitere Aktionen', [('bewegen-anderes-buch','Seite in anderes Buch bewegen','fern','12'),('auswaehlen','Auswählen','fern','12'),('lupe-suche','Lupe · Suche','fern','12')]),
 ('Wissen & Alltag', [('apfel','Apfel','fern','2'),('atom','Atom','fern','2'),
                      ('buch-offen','Offenes Buch','fern','2'),('aktentasche','Aktentasche','fern','2'),
                      ('taschenrechner','Taschenrechner','fern','2'),('balkendiagramm','Balkendiagramm','fern','2'),
                      ('code','Code','fern','2'),('zahnrad','Zahnrad','fern','2'),
                      ('gebaeude','Gebäude','fern','2'),('banknote','Geldschein','fern','2'),
                      ('reagenzglas','Reagenzglas','fern','2'),('doktorhut','Doktorhut','fern','2'),
                      ('waage','Waage','fern','2'),('noten','Musiknoten','fern','2'),
                      ('mond','Mond & Stern','fern','2'),('dokument','Dokument','fern','2'),
                      ('palette','Palette','fern','2'),('smiley','Smiley','fern','2'),
                      ('zirkel','Zirkel','fern','2'),('globus','Globus','fern','2')]),
 ('Dokumente & KI', [('dokument-importieren','In diesem Dokument importieren','fern','13'),
                     ('in-anderem-dokument-importieren','In anderem Dokument importieren','fern','13'),
                     ('als-bild-einfuegen','Als Bild auf die Seite','fern','13'),
                     ('als-hintergrund-vorlage','Als Vorlage für Seitenhintergrund','fern','1'),
                     ('ki-assistent','KI Assistent','fern','13')]),
 ('Special · Glas', [('agent--glas','Agent · direkte KI','glas','G'),
                      ('anhang--glas','Anhang','glas','G'),
                      ('nutzungslimit--glas','Nutzungslimit','glas','G'),
                      ('absenden--glas','Absenden','glas','G'),
                      ('kopieren--glas','Kopieren','glas','G'),
                      ('haken--glas','Haken','glas','G'),
                      ('menue--glas','Menü · alle Chats öffnen','glas','G'),
                      ('pfeil-nach-unten--glas','Pfeil nach unten','glas','G'),
                      ('ki-assistent--glas','KI Assistent','glas','G'),
                      ('einstellungen--glas','Einstellungen','glas','G'),
                      ('api-key--glas','API Key','glas','G'),
                      ('zurueck--glas','Zurück','glas','G'),
                      ('nach-unten--glas','Nach unten','glas','G')]),
]
# Neue Motive und zusätzliche farbige Varianten bleiben bis zur Abnahme in Beta/.
BETA_GROUPS = [
 ('Wiederherstellen', [('wiederherstellen','Wiederherstellen','fern','1')]),
 ('Dokumente & Einfügen', [('als-neue-seite-einfuegen','Als neue Seite einfügen','cobalt','3'),
                            ('seite-am-dokumentende-einfuegen','Beim Ende des Dokuments einfügen','honey','3')]),
 ('Web & Inhalt', [('youtube','YouTube','coral','3'),
                   ('web-mini-browser','Web Mini Browser','cobalt','3'),
                   ('inhalt-anzeigen','Inhalt anzeigen','fern','13')]),
]
# *1 bleibt in fern; zusätzliche *3-Exporte erhalten je Motiv ihre eigene Serienpalette.
MOTIV_FARBPALETTEN = {'seitenleiste': 'cobalt', 'suche': 'honey', 'weltkugel': 'cobalt',
                     'lesemodus': 'iris', 'seite-hinzufuegen': 'sea',
                     'teilen': 'cobalt', 'mehr': 'iris',
                     'dokument-importieren': 'cobalt', 'in-anderem-dokument-importieren': 'sea',
                     'als-bild-einfuegen': 'coral', 'ki-assistent': 'iris',
                     'seite-oberhalb-einfuegen': 'cobalt', 'seite-unterhalb-einfuegen': 'sea',
                     'inhalt-anzeigen': 'cobalt'}

AREAS = {
 'Normal': dict(tag='G', groups=GROUPS, glyph=icon, cat='Blattwerk.xcassets',
                hinweis='Freigegeben'),
 'Beta':   dict(tag='B', groups=BETA_GROUPS, glyph=bicon, cat='Blattwerk-Beta.xcassets',
                hinweis='Nicht freigegeben'),
}

HEADER = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
def paint(raw): return '<g stroke-linecap="round" stroke-linejoin="round">'+raw+'</g>'

GLAS_QUELLEN = ROOT / 'Beta' / 'Glas-Quellen'
GLAS_FEHLEND: list[str] = []

def glas_quelle(k):
    """Quellbild eines *G-Motivs laden (Dateiname = Slug vor dem ersten ‚--‘).

    Fehlt die Quelle, wird das Motiv mit einer sichtbaren Lücke übersprungen und
    der Lauf am Ende mit Hinweis beendet (die übrigen Bilder bleiben exportiert).
    """
    slug = k.split('--')[0]
    pfad = GLAS_QUELLEN / f'{slug}.png'
    if not pfad.exists():
        GLAS_FEHLEND.append(slug)
        return None
    return Image.open(pfad).convert('RGBA')

def build_glas(area, tag, k, label, v):
    """Special *G: freigestelltes KI-Bild aus `Beta/Glas-Quellen/` exportieren.

    Das 256-px-PNG ist die Quelle mit echter Transparenz; daraus entstehen alle
    Größen. Das SVG ist eine Hülle mit eingebettetem PNG, damit die Vorschau
    denselben Daten-URI-Weg nutzen kann wie alle anderen Motive.
    """
    root = ROOT / area
    key = f'{tag.lower()}-{k}-{v}'
    quelle = glas_quelle(k)
    if quelle is None:
        return ''
    for size in GROESSEN:
        d = root/'PNG'/str(size)/tag; d.mkdir(parents=True, exist_ok=True)
        bild = quelle if size == 256 else quelle.resize((size, size), Image.Resampling.LANCZOS)
        bild.save(d/(key+'.png'))
    png = (root/'PNG'/'256'/tag/(key+'.png')).read_bytes()
    svg = (HEADER.replace('width="64" height="64"', 'width="256" height="256"')
           + f'<title>{html.escape(label)} · Glas</title>'
           + '<image width="64" height="64" href="data:image/png;base64,'
           + base64.b64encode(png).decode() + '"/></svg>')
    (root/'SVG'/tag).mkdir(parents=True, exist_ok=True)
    (root/'SVG'/tag/(key+'.svg')).write_text(svg)
    asset = root/AREAS[area]['cat']/(key+'.imageset'); asset.mkdir(parents=True, exist_ok=True)
    entries = []
    for n in (1, 2, 3):
        fname = f'{key}@{n}x.png'
        (asset/fname).write_bytes((root/'PNG'/str(32*n)/tag/(key+'.png')).read_bytes())
        entries.append(dict(idiom='universal', filename=fname, scale=f'{n}x'))
    info = dict(version=1, author='xcode')
    (asset/'Contents.json').write_text(json.dumps(dict(images=entries, info=info,
        properties={'template-rendering-intent': 'original'}), indent=2))
    (root/AREAS[area]['cat']/'Contents.json').write_text(json.dumps(dict(info=info)))
    return 'data:image/png;base64,' + base64.b64encode(png).decode()

def build(area, tag, glyph, k, label, palette, v):
    """Ein Export: schreibt SVG + PNG(32/64/96/256) + Asset, liefert Daten-URI."""
    global colors
    root = ROOT / area
    key = f'{tag.lower()}-{k}-{v}'
    if v == 'glas':
        return build_glas(area, tag, k, label, v)
    ism = v in ('schwarz', 'weiss')
    farbpalette = MOTIV_FARBPALETTEN.get(k, palette) if v == 'farbe' else palette
    colors = MONO.copy() if ism else dict(zip(KEYS, PAL[farbpalette]))
    colors['F'] = 'black' if ism else colors['I']
    layers = paint(glyph(k))
    body = layers
    if ism:
        ink = '#000000' if v == 'schwarz' else '#ffffff'
        body = (f'<defs><mask id="m-{key}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
                f'{layers}</mask></defs><rect width="64" height="64" fill="{ink}" mask="url(#m-{key})"/>')
    svg = HEADER + f'<title>{html.escape(label)} · {v}</title>' + body + '</svg>'
    (root/'SVG'/tag).mkdir(parents=True, exist_ok=True)
    (root/'SVG'/tag/(key+'.svg')).write_text(svg)
    # Einmal supersamplen. Masken explizit als Luminanz rastern (CairoSVG maskiert über Alpha).
    src = HEADER + ('<rect width="64" height="64" fill="black"/>' if ism else '') + layers + '</svg>'
    img = Image.open(io.BytesIO(raster(src.encode(), 768, 768))).convert('RGBA')
    if ism:
        alpha = img.convert('L'); img = Image.new('RGBA', img.size, ink); img.putalpha(alpha)
    for size in GROESSEN:
        d = root/'PNG'/str(size)/tag; d.mkdir(parents=True, exist_ok=True)
        img.resize((size, size), Image.Resampling.LANCZOS).save(d/(key+'.png'))
    asset = root/AREAS[area]['cat']/(key+'.imageset'); asset.mkdir(parents=True, exist_ok=True)
    entries = []
    for n in (1, 2, 3):
        fname = f'{key}@{n}x.png'
        (asset/fname).write_bytes((root/'PNG'/str(32*n)/tag/(key+'.png')).read_bytes())
        entries.append(dict(idiom='universal', filename=fname, scale=f'{n}x'))
    info = dict(version=1, author='xcode')
    (asset/'Contents.json').write_text(json.dumps(dict(images=entries, info=info,
        properties={'template-rendering-intent': 'original'}), indent=2))
    (root/AREAS[area]['cat']/'Contents.json').write_text(json.dumps(dict(info=info)))
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()

def prune(area, keep):
    """Artefakte entfernen, deren Motiv nicht mehr in der Gruppentabelle steht."""
    root = ROOT/area
    for d in list((root/'SVG').glob('*')) + [p for s in GROESSEN for p in (root/'PNG'/str(s)).glob('*')]:
        if not d.is_dir(): continue
        for f in d.glob('*'):
            if f.is_file() and f.stem not in keep: f.unlink()
        if not any(d.iterdir()): d.rmdir()
    for cat in (root/'SVG', root/'PNG'):
        for s in list(cat.glob('*')):
            if s.is_dir() and not any(s.iterdir()): s.rmdir()
    for name in {AREAS[area]['cat'], 'Blattwerk.xcassets', 'Blattwerk-Beta.xcassets'}:
        cat = root/name
        if not cat.is_dir(): continue
        for imgset in cat.glob('*.imageset'):
            if imgset.name[:-len('.imageset')] not in keep: shutil.rmtree(imgset)
        if not any(p.name != 'Contents.json' for p in cat.iterdir()): shutil.rmtree(cat)

def vorschau(area, data, n_motive, n_exporte):
    tag = AREAS[area]['tag']
    beta = area == 'Beta'
    tpl = (ROOT/'vorschau.template').read_text()
    feld = {
     '/*TITEL*/': 'Blattwerk — Beta-Icons' if beta else 'Blattwerk — Icon-Atlas',
     '/*SERIE*/': 'Beta' if beta else 'Serie 01',
     '/*KURZ*/': 'Beta' if beta else '01',
     '/*UEBERSCHRIFT*/': 'Blattwerk&nbsp;Beta.' if beta else 'Blattwerk.',
     '/*UNTERTITEL*/': 'Neue Icons in Arbeit — noch nicht freigegeben' if beta else 'Icon-Atlas für die iPad-Notizleiste',
     '/*BANNER*/': ('<b>Beta</b> — diese Motive sind noch nicht freigegeben und dürfen nicht in '
                    '<code>Normal/</code> auftauchen. Übernahme nur auf ausdrückliche Anweisung '
                    '(siehe <code>AGENTS.md</code>).') if beta else '',
     '/*GRUPPE*/': tag,
     '/*FOOTER*/': f'{n_motive} Motive &nbsp; / &nbsp; {n_exporte} Varianten',
     '/*ICON_DATA*/': json.dumps(data, ensure_ascii=False),
    }
    for ph, wert in feld.items(): tpl = tpl.replace(ph, wert)
    (ROOT/area/'Vorschau.html').write_text(tpl)

def index(area, rows, n_motive, n_exporte):
    tag, cat = AREAS[area]['tag'], AREAS[area]['cat']
    if area == 'Beta':
        kopf = ('# Blattwerk · Beta — Index\n\n'
                '> **Beta — nicht freigegeben.** Jedes neu erzeugte Motiv landet hier.\n'
                '> Übernahme nach `Normal/` **nur auf ausdrückliche Anweisung** des Owners.\n'
                '> Regeln: [`AGENTS.md`](../AGENTS.md) · Stil: [`STILGUIDE.md`](../STILGUIDE.md)\n\n')
    else:
        kopf = ('# Blattwerk · Normal — Index\n\n'
                '> **Freigegeben.** Alle abgenommenen Motive. Neues kommt zuerst nach `Beta/`.\n'
                '> Regeln: [`AGENTS.md`](../AGENTS.md) · Stil: [`STILGUIDE.md`](../STILGUIDE.md)\n\n')
    kopf += '%d Motive · %d Exporte · Gruppen %s01–%s%02d\n' % (n_motive, n_exporte, tag, tag, len(rows))
    for t, g in rows:
        kopf += '\n## %s · %s\n\n| # | Slug | Anzeigename | Palette | Code | Exporte |\n|---|---|---|---|---|---|\n' % (t, g['name'])
        for n, it in enumerate(g['items'], 1):
            exp = ' '.join('`%s`' % v for v in it['variants'])
            kopf += '| %d | `%s` | %s | %s | `*%s` | %s |\n' % (n, it['id'], it['label'], it['palette'], it['code'], exp)
    kopf += ('\nDateien je Export: `SVG/%sXX/%sxx-slug-variante.svg`, '
             '`PNG/{32,64,96,256}/%sXX/….png` und ein Imageset in `%s/`.\n'
             % (tag, tag, tag, cat))
    (ROOT/area/'INDEX.md').write_text(kopf)

def quickview():
    """Kompakter, eigenständiger Überblick über die zuletzt übernommenen/neuen Motive."""
    targets = []
    for i, (name, items) in enumerate(GROUPS, 1):
        if i >= 39:
            targets.extend(('Normal', i, name, item, 'uebernommen') for item in items)
        elif i == 34:
            for item in items:
                if item[0] in {'seite-oberhalb-einfuegen', 'seite-unterhalb-einfuegen'}:
                    targets.append(('Normal', i, name, item, 'variante'))
    for i, (name, items) in enumerate(BETA_GROUPS, 1):
        targets.extend(('Beta', i, name, item, 'beta') for item in items)

    labels = {'farbe': 'Farbe', 'gruen': 'Grün', 'rot': 'Rot',
              'schwarz': 'Schwarz', 'weiss': 'Weiß', 'glas': 'Glas'}
    cards = []
    for area, group_number, group_name, (slug, label, palette, code), category in targets:
        tag = AREAS[area]['tag'] + f'{group_number:02}'
        available = []
        for variant in varianten(code):
            key = f'{tag.lower()}-{slug}-{variant}'
            path = ROOT / area / 'SVG' / tag / f'{key}.svg'
            if path.exists():
                uri = 'data:image/svg+xml;base64,' + base64.b64encode(path.read_bytes()).decode()
                available.append((variant, uri, f'{area}/SVG/{tag}/{key}.svg'))
        caption = {'beta': 'Neu in Beta', 'uebernommen': 'Nach Normal übernommen',
                   'variante': 'Neue *3-Variante'}[category]
        badge_class = {'beta': 'beta', 'uebernommen': 'normal', 'variante': 'variant'}[category]
        search = html.escape(' '.join((label, slug, group_name, tag, code)), quote=True)
        if available:
            initial = next((x for x in available if x[0] == 'farbe'),
                           next((x for x in available if x[0] == 'gruen'), available[0]))
            variant_options = ''.join(
                f'<option value="{variant}" data-src="{uri}" data-path="{html.escape(path, quote=True)}"'
                f'{" selected" if variant == initial[0] else ""}>{labels[variant]}</option>'
                for variant, uri, path in available)
            image = (f'<div class="preview {initial[0]}"><img loading="lazy" src="{initial[1]}" '
                     f'alt="{html.escape(label, quote=True)} · {labels[initial[0]]}"></div>')
            chooser = f'<select aria-label="Variante für {html.escape(label, quote=True)}">{variant_options}</select>'
            link = f'<a class="asset" href="{html.escape(initial[2], quote=True)}">SVG öffnen ↗</a>'
        else:
            image = '<div class="preview unavailable"><span>Quelle fehlt</span></div>'
            chooser = '<span class="missing">Noch kein Export</span>'
            link = '<span class="asset">Glas-Quelle nicht vorhanden</span>'
        cards.append(
            f'<article class="card" data-category="{category}" data-search="{search}">'
            f'<div class="card-head"><span class="badge {badge_class}">{caption}</span>'
            f'<span class="group">{tag} · {html.escape(group_name)}</span></div>'
            f'{image}<div class="name">{html.escape(label)}</div>'
            f'<div class="meta"><code>{html.escape(slug)}</code><b>*{html.escape(code)}</b></div>'
            f'<div class="controls">{chooser}{link}</div></article>')

    page = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Neue Blattwerk-Icons · Schnellübersicht</title>
<style>
:root{color-scheme:light dark;--bg:#f3f6f4;--card:#fff;--ink:#173c34;--muted:#60716c;--line:#dce6e1;--green:#248469;--blue:#315d94;--amber:#9b6918}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{position:sticky;top:0;z-index:2;padding:16px max(18px,calc((100vw - 1500px)/2));background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
h1{font-size:24px;margin:0 0 3px}header p{margin:0 0 12px;color:var(--muted)}.tools{display:flex;gap:9px;flex-wrap:wrap}.tools input,.tools select{border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);padding:9px 12px;font:inherit}.tools input{flex:1;min-width:220px}.count{margin-left:auto;align-self:center;color:var(--muted);font-size:13px}
main{max-width:1540px;margin:18px auto;padding:0 18px 40px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:13px}.card{min-width:0;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:11px;box-shadow:0 2px 8px #173c3409}.card[hidden]{display:none}.card-head{height:28px;display:flex;justify-content:space-between;gap:6px;align-items:center}.badge{font-size:10px;line-height:1;padding:5px 7px;border-radius:99px;font-weight:700;white-space:nowrap}.badge.beta{background:#e8f0ff;color:#315d94}.badge.normal{background:#e5f4ec;color:#1d735b}.badge.variant{background:#fff0d7;color:#82530c}.group{font-size:10px;color:var(--muted);text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.preview{height:106px;border-radius:10px;margin:7px 0 8px;display:grid;place-items:center;background-color:#edf3ef;background-image:linear-gradient(45deg,#dce6e1 25%,transparent 25%),linear-gradient(-45deg,#dce6e1 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#dce6e1 75%),linear-gradient(-45deg,transparent 75%,#dce6e1 75%);background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0}.preview img{width:76px;height:76px;object-fit:contain}.preview.schwarz{background:#fff}.preview.weiss,.preview.glas{background:#24332e}.preview.unavailable{background:#f7f2e9;color:#835f29;font-size:13px;font-weight:700}.name{font-weight:700;min-height:42px;line-height:1.25}.meta{display:flex;justify-content:space-between;gap:6px;align-items:center;color:var(--muted);font-size:11px;margin:4px 0 8px}.meta code{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.meta b{color:var(--ink);font-size:10px}.controls{display:flex;align-items:center;justify-content:space-between;gap:7px}.controls select{min-width:0;max-width:120px;border:1px solid var(--line);border-radius:7px;background:var(--card);color:var(--ink);padding:5px;font-size:11px}.asset{font-size:10px;color:var(--muted);text-decoration:none;white-space:nowrap}.asset:hover{color:var(--green);text-decoration:underline}.missing{font-size:10px;color:var(--amber)}.empty{display:none;text-align:center;color:var(--muted);padding:50px}.foot{padding:20px 2px;color:var(--muted);font-size:12px}
@media(max-width:600px){header{position:static}.count{width:100%;margin:0}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.card{padding:8px}.group{max-width:95px}.preview{height:92px}}
</style></head><body>
<header><h1>Neue Blattwerk-Icons</h1><p>Neue Beta-Motive, zuletzt übernommene Icons und ergänzte *3-Varianten — kompakt an einem Ort.</p>
<div class="tools"><input id="search" type="search" placeholder="Icon oder Gruppe suchen …" aria-label="Icons suchen">
<select id="filter" aria-label="Bereich filtern"><option value="all">Alle Bereiche</option><option value="beta">Neu in Beta</option><option value="uebernommen">Nach Normal übernommen</option><option value="variante">Neue *3-Varianten</option></select><span class="count" id="count"></span></div></header>
<main><section class="grid" id="grid">__CARDS__</section><div class="empty" id="empty">Keine passenden Icons gefunden.</div>
<div class="foot">Die Vorschau ist eigenständig und offline nutzbar. Für die drei Glas-Motive ohne Quelle (Haken, Menü, Pfeil nach unten) wird hier ein Platzhalter angezeigt.</div></main>
<script>
const cards=[...document.querySelectorAll('.card')],search=document.querySelector('#search'),filter=document.querySelector('#filter');
function update(){let shown=0;const q=search.value.trim().toLowerCase();for(const card of cards){const ok=(filter.value==='all'||card.dataset.category===filter.value)&&card.dataset.search.toLowerCase().includes(q);card.hidden=!ok;if(ok)shown++;}document.querySelector('#count').textContent=`${shown} von ${cards.length} Motiven`;document.querySelector('#empty').style.display=shown?'none':'block'}
search.addEventListener('input',update);filter.addEventListener('change',update);
for(const select of document.querySelectorAll('.controls select'))select.addEventListener('change',()=>{const option=select.selectedOptions[0],card=select.closest('.card'),img=card.querySelector('.preview img'),preview=card.querySelector('.preview');img.src=option.dataset.src;img.alt=`${card.querySelector('.name').textContent} · ${option.textContent}`;preview.className=`preview ${option.value}`;card.querySelector('.asset').href=option.dataset.path});update();
</script></body></html>""".replace('__CARDS__', '\n'.join(cards))
    (ROOT / 'Neue-Icons.html').write_text(page)

def quickview_contact_sheet():
    """Bildbasierter Kontaktbogen, damit die Icons direkt in der Dateiansicht sichtbar sind."""
    targets = []
    for i, (name, items) in enumerate(GROUPS, 1):
        if i >= 39:
            targets.extend(('Normal', i, name, item, 'Übernommen') for item in items)
        elif i == 34:
            targets.extend(('Normal', i, name, item, 'Neue *3-Variante') for item in items
                           if item[0] in {'seite-oberhalb-einfuegen', 'seite-unterhalb-einfuegen'})
    for i, (name, items) in enumerate(BETA_GROUPS, 1):
        targets.extend(('Beta', i, name, item, 'Neu in Beta') for item in items)

    columns, tile_w, tile_h, top_h = 6, 260, 205, 104
    rows = math.ceil(len(targets) / columns)
    sheet = Image.new('RGB', (columns * tile_w, top_h + rows * tile_h), '#f2f6f3')
    draw = __import__('PIL.ImageDraw', fromlist=['ImageDraw']).Draw(sheet)
    try:
        font = __import__('PIL.ImageFont', fromlist=['ImageFont']).truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
        small = __import__('PIL.ImageFont', fromlist=['ImageFont']).truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
        title_font = __import__('PIL.ImageFont', fromlist=['ImageFont']).truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    except OSError:
        font = small = title_font = __import__('PIL.ImageFont', fromlist=['ImageFont']).load_default()
    draw.text((30, 22), 'Neue Blattwerk-Icons', fill='#173c34', font=title_font)
    draw.text((32, 64), f'{len(targets)} Motive · neue Beta · Übernahmen · ergänzte *3-Varianten',
              fill='#60716c', font=font)
    colors = {'Neu in Beta': '#315d94', 'Übernommen': '#1d735b', 'Neue *3-Variante': '#82530c'}
    labels = {'farbe': 'Farbe', 'gruen': 'Grün', 'rot': 'Rot', 'schwarz': 'Schwarz', 'weiss': 'Weiß', 'glas': 'Glas'}
    for n, (area, group_number, group_name, (slug, label, palette, code), category) in enumerate(targets):
        x, y = (n % columns) * tile_w, top_h + (n // columns) * tile_h
        draw.rounded_rectangle((x + 8, y + 7, x + tile_w - 8, y + tile_h - 7),
                               radius=13, fill='white', outline='#dce6e1', width=2)
        tag = AREAS[area]['tag'] + f'{group_number:02}'
        available = []
        for variant in varianten(code):
            key = f'{tag.lower()}-{slug}-{variant}'
            path = ROOT / area / 'PNG' / '256' / tag / f'{key}.png'
            if path.exists():
                available.append((variant, path))
        priority = ('farbe', 'gruen', 'schwarz', 'glas', 'weiss', 'rot')
        found = next((item for candidate in priority for item in available if item[0] == candidate), None)
        if found:
            variant, path = found
            icon = Image.open(path).convert('RGBA')
            icon.thumbnail((112, 112), Image.Resampling.LANCZOS)
            bx, by = x + (tile_w - 112) // 2, y + 22
            draw.rounded_rectangle((bx, by, bx + 112, by + 112), radius=12, fill='#edf3ef')
            sheet.paste(icon, (bx + (112 - icon.width)//2, by + (112 - icon.height)//2), icon)
            variant_text = labels[variant]
        else:
            draw.rounded_rectangle((x + 74, y + 24, x + tile_w - 74, y + 130),
                                   radius=12, fill='#f7f2e9')
            draw.text((x + 86, y + 65), 'Quelle fehlt', fill='#835f29', font=font)
            variant_text = 'kein Export'
        draw.text((x + 18, y + 139), label[:31], fill='#173c34', font=font)
        draw.text((x + 18, y + 163), f'{tag} · *{code} · {variant_text}', fill='#60716c', font=small)
        draw.rounded_rectangle((x + tile_w - 94, y + 14, x + tile_w - 18, y + 36),
                               radius=9, fill=colors[category])
        draw.text((x + tile_w - 89, y + 18), category, fill='white', font=small)
    sheet.save(ROOT / 'Neue-Icons-Kontaktbogen.png', optimize=True)

def main(which='beide'):
    tmpl_ok = (ROOT/'vorschau.template').exists()
    if not tmpl_ok: sys.exit('vorschau.template fehlt neben generate.py')
    for area, cfg in AREAS.items():
        tag, groups, glyph = cfg['tag'], cfg['groups'], cfg['glyph']
        if which not in ('beide', area.lower()): continue
        data, keys, n_exp = [], set(), 0
        rows = []
        for i, (name, items) in enumerate(groups, 1):
            t = f'{tag}{i:02}'
            out = []
            for k, label, palette, code in items:
                vs = varianten(code)
                if 'gruen' in vs and palette != 'fern':
                    print(f'  Hinweis: {k} soll *1 (grün) sein, Palette ist aber {palette!r}')
                if 'rot' in vs and palette != 'rot':
                    print(f'  Hinweis: {k} nutzt *S, Palette ist aber {palette!r}')
                if 'glas' in vs and palette != 'glas':
                    print(f'  Hinweis: {k} nutzt *G, Palette ist aber {palette!r}')
                icons = {}
                for v in vs:
                    # G17 behält seine Geometrien; ab G18 die freigegebenen Beta-Geometrien.
                    mot = (promoted_icon if area == 'Normal' and t == 'G17'
                           else bicon if area == 'Normal' and i >= 18 else glyph)
                    icons[v] = build(area, t, mot, k, label, palette, v)
                    keys.add(f'{t.lower()}-{k}-{v}'); n_exp += 1
                if not icons:
                    continue  # Glas-Quelle fehlt (siehe Hinweis am Ende)
                out.append(dict(label=label, id=k, palette=palette, code=code, variants=vs, icons=icons))
            data.append(dict(name=name, items=out)); rows.append((t, data[-1]))
        (ROOT/area).mkdir(parents=True, exist_ok=True)
        prune(area, keys)
        vorschau(area, data, sum(len(g['items']) for g in data), n_exp)
        index(area, rows, sum(len(g['items']) for g in data), n_exp)
        print(f'{area}: {sum(len(g["items"]) for g in data)} Motive, {n_exp} Exporte')
    quickview()
    quickview_contact_sheet()
    if GLAS_FEHLEND:
        print('Hinweis: Glas-Quellen fehlen für: ' + ', '.join(sorted(set(GLAS_FEHLEND)))
              + ' — Vorlage nach glas-raw/ legen und tools/glas_verarbeitung.py ausführen.')

if __name__ == '__main__':
    main(sys.argv[1].lower() if len(sys.argv) > 1 else 'beide')
