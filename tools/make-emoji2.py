"""LuminOS Emoji 2 — 24 original emoji that only exist on LuminOS (Private Use Area, U+F8D0–U+F8E7, plus the
Spark at U+F8FE). Each emoji is a stack of flat colour layers (COLR/CPAL v0), so it renders in GTK, Qt, Firefox and
Chromium on LuminOS. The same layers are exported as SVG for the website, the Messages app and the film.
Style: violet 'Lumi' faces with a soft top light, peach cheeks, and white highlights."""
import math, os, json
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.cu2quPen import Cu2QuPen

OUT = os.path.dirname(os.path.abspath(__file__)) + '/build-emoji'; os.makedirs(OUT + '/svg', exist_ok=True)
C = dict(face='#7b63ff', face2='#9c88ff', hi='#c9bdff', eye='#1b1338', white='#ffffff', cheek='#ff9cc8', mouth='#2a1650',
         tongue='#ff6f91', heart='#ff4f7e', gold='#ffc94a', blue='#5ec8ff', dark='#16132a', mint='#3ee08f', peach='#ffd2b0', grey='#d9d6ea', orange='#ff8a3c')

def circ(cx, cy, r): return f'M{cx - r} {cy} A{r} {r} 0 1 0 {cx + r} {cy} A{r} {r} 0 1 0 {cx - r} {cy}Z'
def ell(cx, cy, rx, ry): return f'M{cx - rx} {cy} A{rx} {ry} 0 1 0 {cx + rx} {cy} A{rx} {ry} 0 1 0 {cx - rx} {cy}Z'
def smile(cx, cy, w, h, t):   # crescent mouth
    return f'M{cx - w} {cy} Q{cx} {cy + h * 2} {cx + w} {cy} Q{cx} {cy + h * 2 - t * 2} {cx - w} {cy}Z'
def grin(cx, cy, w, h): return f'M{cx - w} {cy} L{cx + w} {cy} Q{cx + w} {cy + h * 1.6} {cx} {cy + h * 1.6} Q{cx - w} {cy + h * 1.6} {cx - w} {cy}Z'
def heart(cx, cy, s):
    return (f'M{cx} {cy + s * .9} C{cx - s * 1.3} {cy + s * .05} {cx - s * .95} {cy - s * .95} {cx} {cy - s * .35} '
            f'C{cx + s * .95} {cy - s * .95} {cx + s * 1.3} {cy + s * .05} {cx} {cy + s * .9}Z')
def spark(cx, cy, s):
    p = [(0, -1), (.09, -.32), (.32, -.09), (1, 0), (.32, .09), (.09, .32), (0, 1), (-.09, .32), (-.32, .09), (-1, 0), (-.32, -.09), (-.09, -.32)]
    q = [(cx + x * s, cy + y * s) for x, y in p]
    d = f'M{q[0][0]} {q[0][1]}'
    for i in range(0, 12, 3): d += f' C{q[i + 1][0]} {q[i + 1][1]} {q[i + 2][0]} {q[i + 2][1]} {q[(i + 3) % 12][0]} {q[(i + 3) % 12][1]}'
    return d + 'Z'
def rect(x, y, w, h): return f'M{x} {y} H{x + w} V{y + h} H{x} Z'

FACE = [(circ(500, 520, 430), 'face'), (ell(430, 360, 250, 180), 'face2'), (ell(360, 300, 90, 55), 'hi')]
def eyes(y=470, r=52, gap=150): return [(ell(500 - gap, y, r * .8, r), 'eye'), (ell(500 + gap, y, r * .8, r), 'eye'), (circ(500 - gap + 14, y - 18, 14), 'white'), (circ(500 + gap + 14, y - 18, 14), 'white')]
CHEEKS = [(ell(300, 600, 62, 38), 'cheek'), (ell(700, 600, 62, 38), 'cheek')]

E = {}
E['smile'] = FACE + eyes() + CHEEKS + [(smile(500, 620, 150, 55, 22), 'mouth')]
E['grin'] = FACE + eyes(450) + CHEEKS + [(grin(500, 600, 175, 110), 'mouth'), (rect(350, 600, 300, 34), 'white')]
E['laugh'] = FACE + [(f'M300 470 Q350 400 400 470', 'eye'), (smile(350, 440, 62, 22, 18), 'eye'), (smile(650, 440, 62, 22, 18), 'eye'), (grin(500, 570, 190, 130), 'mouth'),
             (ell(500, 720, 95, 45), 'tongue'), (ell(200, 560, 40, 70), 'blue'), (ell(800, 560, 40, 70), 'blue')]
E['wink'] = FACE + [(ell(350, 470, 42, 52), 'eye'), (circ(364, 452, 13), 'white'), (smile(650, 450, 70, 22, 16), 'eye')] + CHEEKS + [(smile(500, 630, 140, 50, 20), 'mouth')]
E['hearteyes'] = FACE + [(heart(350, 460, 95), 'heart'), (heart(650, 460, 95), 'heart')] + CHEEKS + [(grin(500, 610, 150, 85), 'mouth')]
E['wow'] = FACE + eyes(440, 58) + [(ell(500, 670, 80, 100), 'mouth'), (ell(500, 700, 45, 40), 'tongue')]
E['cool'] = FACE + [(f'M150 430 H850 V470 Q840 560 700 565 Q600 565 560 470 H440 Q400 565 300 565 Q160 560 150 470Z', 'dark'), (ell(300, 470, 60, 18), 'hi')] + [(smile(500, 650, 140, 45, 20), 'mouth')]
E['sleepy'] = FACE + [(smile(350, 480, 70, 18, 14), 'eye'), (smile(650, 480, 70, 18, 14), 'eye'), (ell(500, 680, 45, 30), 'mouth'),
              (f'M700 120 H820 L720 220 H830 V250 H680 L780 150 H700Z', 'white')]
E['cry'] = FACE + eyes(450) + [(smile(500, 720, 140, -45, -18), 'mouth'), (f'M290 500 Q250 620 290 700 Q330 620 290 500Z', 'blue'), (f'M710 500 Q670 620 710 700 Q750 620 710 500Z', 'blue')]
E['party'] = FACE + eyes(500) + CHEEKS + [(grin(500, 640, 140, 80), 'mouth'), (f'M330 230 L560 40 L640 300Z', 'gold'), (circ(560, 40, 40), 'heart'),
             (rect(160, 160, 40, 40), 'mint'), (rect(820, 220, 36, 36), 'blue'), (circ(860, 120, 22), 'heart')]
E['blush'] = FACE + [(smile(350, 450, 70, 20, 16), 'eye'), (smile(650, 450, 70, 20, 16), 'eye'), (ell(290, 590, 90, 55), 'cheek'), (ell(710, 590, 90, 55), 'cheek'), (smile(500, 630, 110, 40, 18), 'mouth')]
E['think'] = FACE + eyes(450) + [(f'M600 680 H420', 'mouth'), (rect(410, 670, 190, 26), 'mouth'), (ell(420, 840, 120, 80), 'peach'), (rect(470, 700, 50, 110), 'peach'), (spark(760, 200, 90), 'gold')]
# objects & LuminOS symbols
E['spark'] = [(spark(500, 500, 450), 'face'), (spark(500, 500, 260), 'face2'), (spark(500, 500, 110), 'white')]
E['cupped'] = [(f'M490 900 C330 880 250 640 280 380 C284 352 312 344 324 372 C380 560 420 740 490 820Z', 'face'), (f'M510 900 C670 880 750 640 720 380 C716 352 688 344 676 372 C620 560 580 740 510 820Z', 'face2'),
               (spark(500, 420, 200), 'peach'), (spark(500, 420, 120), 'white')]
E['heartspark'] = [(heart(500, 520, 380), 'heart'), (heart(440, 420, 120), 'hi'), (spark(500, 520, 170), 'white')]
E['shield'] = [(f'M500 80 L840 200 V480 Q840 760 500 930 Q160 760 160 480 V200Z', 'mint'), (f'M500 140 L780 240 V480 Q780 720 500 860Z', 'white'), (f'M340 500 L460 620 L680 380 L720 430 L460 700 L300 540Z', 'dark')]
E['ghost'] = [(f'M200 900 V460 Q200 120 500 120 Q800 120 800 460 V900 L700 820 L600 900 L500 820 L400 900 L300 820Z', 'grey'), (ell(400, 460, 50, 70), 'eye'), (ell(600, 460, 50, 70), 'eye'),
              (f'M180 420 H820 V470 H180Z', 'dark'), (ell(400, 445, 75, 45), 'dark'), (ell(600, 445, 75, 45), 'dark')]
E['drop'] = [(f'M500 80 Q760 420 760 600 Q760 900 500 900 Q240 900 240 600 Q240 420 500 80Z', 'blue'), (ell(400, 600, 60, 120), 'white'), (ell(560, 760, 120, 60), 'face2')]
E['rocket'] = [(f'M500 60 Q720 260 680 640 H320 Q280 260 500 60Z', 'grey'), (circ(500, 380, 90), 'blue'), (circ(500, 380, 55), 'white'), (f'M320 520 L180 720 L340 680Z', 'face'), (f'M680 520 L820 720 L660 680Z', 'face'),
               (f'M380 640 H620 L560 900 Q500 960 440 900Z', 'orange'), (f'M430 640 H570 L530 820 Q500 860 470 820Z', 'gold')]
E['coffee'] = [(f'M200 380 H720 V700 Q720 880 540 880 H380 Q200 880 200 700Z', 'white'), (f'M720 440 Q880 440 880 560 Q880 680 720 680 V620 Q820 620 820 560 Q820 500 720 500Z', 'white'),
               (ell(460, 380, 260, 50), 'mouth'), (spark(460, 600, 110), 'face'), (f'M380 120 Q420 200 380 280 M500 100 Q540 190 500 280', 'grey'), (rect(368, 120, 26, 160), 'grey'), (rect(488, 100, 26, 180), 'grey')]
E['moon'] = [(f'M620 100 A400 400 0 1 0 900 640 A320 320 0 1 1 620 100Z', 'gold'), (spark(760, 260, 110), 'white'), (spark(860, 470, 60), 'white')]
E['crown'] = [(f'M140 760 L190 300 L380 520 L500 220 L620 520 L810 300 L860 760Z', 'gold'), (rect(140, 760, 720, 90), 'orange'), (circ(500, 220, 50), 'heart'), (circ(190, 300, 40), 'face'), (circ(810, 300, 40), 'face')]
E['check'] = [(circ(500, 500, 430), 'mint'), (f'M270 520 L430 680 L740 360 L790 420 L430 790 L220 580Z', 'white')]
E['fire'] = [(f'M500 920 Q180 900 200 600 Q220 400 400 280 Q380 420 470 470 Q460 260 620 100 Q620 300 760 420 Q860 520 820 680 Q780 900 500 920Z', 'orange'),
             (f'M500 900 Q320 880 340 700 Q360 580 470 520 Q470 620 540 640 Q560 540 620 480 Q700 600 680 720 Q660 880 500 900Z', 'gold'), (spark(510, 760, 80), 'white')]

NAMES = list(E.keys()); CP0 = 0xF8D0
CMAP = {CP0 + i: n for i, n in enumerate(NAMES) if n != 'spark'}; CMAP[0xF8FE] = 'spark'
palette_keys = list(C.keys())
hx = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)

order = ['.notdef']; glyphs = {}; colr = {}
pen0 = TTGlyphPen(None); glyphs['.notdef'] = pen0.glyph()
for n in NAMES:
    order.append(n); glyphs[n] = TTGlyphPen(None).glyph(); layers = []
    for k, (d, col) in enumerate(E[n]):
        gn = f'{n}.l{k}'; order.append(gn)
        p = TTGlyphPen(None); tp = TransformPen(Cu2QuPen(p, 1.0, reverse_direction=True), (1, 0, 0, -1, 0, 800))   # SVG y-down → font y-up (baseline at 800)
        try: parse_path(d, tp)
        except Exception as ex: print('path err', n, k, ex)
        glyphs[gn] = p.glyph(); layers.append((gn, palette_keys.index(col)))
    colr[n] = layers
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap(CMAP); fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics({g: (1000, 0) for g in order}); fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({"familyName": "LuminOS Emoji", "styleName": "Regular", "fullName": "LuminOS Emoji", "psName": "LuminOSEmoji-Regular", "version": "2.0"})
fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=1000, usWinDescent=200); fb.setupPost()
fb.setupCPAL([[hx(C[k]) for k in palette_keys]]); fb.setupCOLR(colr)
fb.save(OUT + '/LuminOS-Emoji.ttf')
# SVG exports + index
for n in NAMES:
    body = ''.join(f'<path d="{d}" fill="{C[c]}"/>' for d, c in E[n])
    open(f'{OUT}/svg/{n}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">{body}</svg>')
json.dump({n: f'U+{cp:04X}' for cp, n in sorted(CMAP.items())}, open(OUT + '/emoji-map.json', 'w'), indent=1)
print(len(NAMES), 'emoji →', OUT)
