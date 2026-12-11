#!/usr/bin/env python3
"""LuminOS app icons and mark, drawn as SVG from one set of rules.

Rules (so every icon looks like it belongs to the same family):
  * 1024 grid. The body is a continuous-curvature squircle (superellipse, n = 5) 824 wide, centred,
    so icons sit at the same optical size as each other.
  * One light source, from the top: every background is a vertical gradient, light at the top,
    deeper at the bottom, plus a faint 1 px inner highlight along the top edge.
  * One idea per icon, one glyph, centred on a 512 x 512 live area. No text, no outlines-of-outlines.
  * Glyphs are white (or near-white with a top-to-bottom 6 % falloff) on colour, or colour on white.
  * A soft contact shadow under the body is part of the icon, as on macOS.
usage: make_icons.py <out dir>   writes <name>.svg for every icon, plus mark.svg and a preview page
"""
import math, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "icons-out"
os.makedirs(OUT, exist_ok=True)


def squircle(cx=512, cy=512, r=412, n=5.0, steps=128):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = cx + r * math.copysign(abs(c) ** (2 / n), c)
        y = cy + r * math.copysign(abs(s) ** (2 / n), s)
        pts.append(f"{x:.1f},{y:.1f}")
    return "M" + " L".join(pts) + "Z"


BODY = squircle()


def icon(name, top, bottom, glyph, defs="", light_glyph=True):
    """top/bottom: background gradient colours. glyph: SVG drawn on the 1024 grid."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<linearGradient id="hi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".08" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="gw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#eef0f7"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="14"/><feOffset dy="10"/><feComponentTransfer><feFuncA type="linear" slope=".28"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="gs" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="6"/><feOffset dy="5"/><feComponentTransfer><feFuncA type="linear" slope="{'.18' if light_glyph else '.10'}"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="cl"><path d="{BODY}"/></clipPath>
{defs}
</defs>
<g filter="url(#sh)"><path d="{BODY}" fill="url(#bg)"/></g>
<path d="{BODY}" fill="url(#hi)"/>
<g clip-path="url(#cl)" filter="url(#gs)">{glyph}</g>
</svg>'''
    open(os.path.join(OUT, name + ".svg"), "w").write(svg)
    return name


ICONS = []

# Files: a folder, front flap catching the light
ICONS.append(icon("lumin-files", "#6cb6ff", "#2c6fe8", '''
<path d="M262 330c0-24 19-43 43-43h134c13 0 25 6 33 16l30 36h217c24 0 43 19 43 43v318c0 24-19 43-43 43H305c-24 0-43-19-43-43z" fill="#d7e8ff"/>
<path d="M262 420c0-24 19-43 43-43h414c24 0 43 19 43 43v278c0 24-19 43-43 43H305c-24 0-43-19-43-43z" fill="url(#gw)"/>
<rect x="262" y="377" width="500" height="10" fill="#fff" opacity=".9"/>'''))

# Settings: a precise gear, graphite
def gear(cx, cy, ro, ri, teeth, hole):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4) - math.pi / 2
        r = ro if (i % 4) in (1, 2) else ri
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return f'<path fill-rule="evenodd" d="M{" L".join(pts)}Z M{cx + hole},{cy} A{hole},{hole} 0 1 0 {cx - hole},{cy} A{hole},{hole} 0 1 0 {cx + hole},{cy}Z" fill="url(#gw)" stroke="#f4f4f8" stroke-width="22" stroke-linejoin="round"/>'
ICONS.append(icon("lumin-settings", "#9a99a6", "#55545f", gear(512, 512, 250, 205, 12, 84) +
    '<circle cx="512" cy="512" r="150" fill="none" stroke="#c9cad3" stroke-width="14" opacity=".55"/>'))

# Store: a bag with the LuminOS spark cut from it
SPARK = "M0,-1 C.09,-.32 .32,-.09 1,0 C.32,.09 .09,.32 0,1 C-.09,.32 -.32,.09 -1,0 C-.32,-.09 -.09,-.32 0,-1Z"
ICONS.append(icon("lumin-store", "#9a8cff", "#5a43f0", f'''
<path d="M420 368v-28a92 92 0 0 1 184 0v28" fill="none" stroke="#fff" stroke-width="34" stroke-linecap="round"/>
<path d="M300 400c0-17 13-30 30-30h364c17 0 30 13 30 30l-22 330c-2 24-21 42-45 42H367c-24 0-43-18-45-42z" fill="url(#gw)"/>
<path d="{SPARK}" transform="translate(512 578) scale(92)" fill="#6a55f6"/>'''))

# Lumix: a lit glass orb
ICONS.append(icon("lumix", "#3b2a91", "#150f3a", '''
<circle cx="512" cy="512" r="236" fill="url(#orb)"/>
<circle cx="512" cy="512" r="236" fill="url(#rim)"/>
<ellipse cx="470" cy="402" rx="120" ry="70" fill="#fff" opacity=".35"/>''',
    defs='''<radialGradient id="orb" cx=".42" cy=".38" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".22" stop-color="#ffd8f0"/><stop offset=".55" stop-color="#a98cff"/><stop offset="1" stop-color="#5b3cf5"/></radialGradient>
<radialGradient id="rim" cx=".5" cy=".5" r=".5"><stop offset=".82" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></radialGradient>'''))

# Photos: a landscape at dusk, colour on white
ICONS.append(icon("lumin-photos", "#ffffff", "#eef0f6", '''
<clipPath id="pc"><rect x="262" y="292" width="500" height="440" rx="56"/></clipPath>
<g clip-path="url(#pc)"><rect x="262" y="292" width="500" height="440" fill="url(#sky)"/>
<circle cx="606" cy="452" r="62" fill="#fff6e6"/>
<path d="M262 650l146-150 104 104 80-64 170 150v42H262z" fill="#5b3cf5"/>
<path d="M262 690l170-120 120 92 210-60v130H262z" fill="#2c1f86"/></g>''',
    defs='<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9fb0"/><stop offset=".55" stop-color="#ffc39a"/><stop offset="1" stop-color="#ffd9b8"/></linearGradient>',
    light_glyph=False))

# Code Editor: brackets, purple slash
ICONS.append(icon("lumin-editor", "#3a3946", "#17161d", '''
<path d="M410 372L282 512l128 140M614 372l128 140-128 140" fill="none" stroke="url(#gw)" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M556 330L468 694" stroke="#9b8cff" stroke-width="46" stroke-linecap="round"/>'''))

# Terminal: a prompt
ICONS.append(icon("lumin-terminal", "#33323d", "#0f0e14", '''
<path d="M300 400l118 112-118 112" fill="none" stroke="url(#gw)" stroke-width="48" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M478 640h230" stroke="#9b8cff" stroke-width="48" stroke-linecap="round"/>'''))

# Activity Monitor: a pulse
ICONS.append(icon("lumin-monitor", "#2f2e39", "#111017", '''
<path d="M262 540h120l52-150 92 300 66-210 40 60h130" fill="none" stroke="url(#pulse)" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>''',
    defs='<linearGradient id="pulse" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6ff2c0"/><stop offset="1" stop-color="#4dd7ff"/></linearGradient>'))

# Calculator: four keys, one lit
ICONS.append(icon("lumin-calculator", "#4a4956", "#1c1b23", '''
<rect x="300" y="300" width="196" height="196" rx="52" fill="#6b6a78"/><rect x="528" y="300" width="196" height="196" rx="52" fill="#6b6a78"/>
<rect x="300" y="528" width="196" height="196" rx="52" fill="#6b6a78"/><rect x="528" y="528" width="196" height="196" rx="52" fill="#ff9f2e"/>
<path d="M358 398h80M398 358v80M586 398h80M358 626h80M586 606h80M586 646h80" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'''))

# Archive Utility: a box with a zip
ICONS.append(icon("lumin-archive", "#5fd0c8", "#1f9a96", '''
<path d="M286 402l58-102h336l58 102z" fill="#e7f6f5"/>
<rect x="286" y="402" width="452" height="330" rx="40" fill="url(#gw)"/>
<path d="M512 402v330" stroke="#1f9a96" stroke-width="18" stroke-dasharray="22 18"/>
<rect x="478" y="520" width="68" height="96" rx="20" fill="#1f9a96"/>'''))

# Screenshot: a viewfinder
ICONS.append(icon("lumin-screenshot", "#8d8c99", "#4a4955", '''
<path d="M280 400v-60a60 60 0 0 1 60-60h60M624 280h60a60 60 0 0 1 60 60v60M744 624v60a60 60 0 0 1-60 60h-60M400 744h-60a60 60 0 0 1-60-60v-60" fill="none" stroke="url(#gw)" stroke-width="44" stroke-linecap="round"/>
<circle cx="512" cy="512" r="92" fill="url(#gw)"/><circle cx="512" cy="512" r="44" fill="#5d5c69"/>'''))

# Disk Utility: a drive
ICONS.append(icon("lumin-disks", "#a3a2ae", "#5c5b66", '''
<rect x="282" y="340" width="460" height="344" rx="58" fill="url(#gw)"/>
<path d="M282 556h460" stroke="#c7c8d2" stroke-width="10"/>
<circle cx="660" cy="620" r="22" fill="#34c759"/><rect x="324" y="608" width="200" height="24" rx="12" fill="#c7c8d2"/>'''))

# Preview: a page and a lens
ICONS.append(icon("lumin-preview", "#7fc1ff", "#3a7fe9", '''
<path d="M330 286h268l96 96v356c0 22-18 40-40 40H330c-22 0-40-18-40-40V326c0-22 18-40 40-40z" fill="url(#gw)"/>
<path d="M598 286v76c0 11 9 20 20 20h76" fill="#d8e8ff"/>
<path d="M360 430h170M360 486h220M360 542h120" stroke="#b9cff0" stroke-width="22" stroke-linecap="round"/>
<circle cx="586" cy="606" r="86" fill="#eaf3ff" stroke="#3a7fe9" stroke-width="30"/>
<path d="M650 670l70 70" stroke="#3a7fe9" stroke-width="40" stroke-linecap="round"/>'''))

# Phone: a handset
ICONS.append(icon("lumin-phone", "#5de08a", "#1fa64e", '''
<path transform="translate(262 262) scale(20.8)" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z" fill="url(#gw)"/>'''))

# Dashboard: four widgets
ICONS.append(icon("lumin-dashboard", "#ffffff", "#eceef6", '''
<rect x="282" y="282" width="212" height="280" rx="48" fill="#6d5efc"/><rect x="530" y="282" width="212" height="180" rx="48" fill="#ffb14a"/>
<rect x="282" y="598" width="212" height="144" rx="48" fill="#3ec7e8"/><rect x="530" y="498" width="212" height="244" rx="48" fill="#ff6b8a"/>''',
    light_glyph=False))

# Install LuminOS: into the drive
ICONS.append(icon("lumin-install", "#9a8cff", "#5a43f0", f'''
<rect x="290" y="560" width="444" height="176" rx="48" fill="url(#gw)"/>
<circle cx="664" cy="648" r="18" fill="#6a55f6"/>
<path d="M512 260v230M432 412l80 80 80-80" fill="none" stroke="#fff" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/>'''))

# Windows Apps: four panes in a window
ICONS.append(icon("lumin-windows", "#58b4ff", "#1f6fe0", '''
<rect x="282" y="306" width="460" height="412" rx="54" fill="url(#gw)"/>
<rect x="282" y="306" width="460" height="72" rx="36" fill="#dbe9ff"/><rect x="282" y="342" width="460" height="36" fill="#dbe9ff"/>
<circle cx="330" cy="342" r="11" fill="#ff5f57"/><circle cx="366" cy="342" r="11" fill="#febc2e"/><circle cx="402" cy="342" r="11" fill="#28c840"/>
<rect x="336" y="430" width="250" height="196" rx="26" fill="#9cc6ff"/>
<rect x="430" y="490" width="262" height="186" rx="26" fill="#2f7cf0"/><rect x="430" y="490" width="262" height="40" rx="20" fill="#5a98f5"/><rect x="430" y="510" width="262" height="20" fill="#5a98f5"/>'''))

# About: the mark on white
MARK_BODY = '''<path d="M492 742C352 720 268 590 300 420c4-20 26-24 36-6 32 128 82 216 156 262z" fill="url(#ml)"/>
<path d="M532 742C672 720 756 590 724 420c-4-20-26-24-36-6-32 128-82 216-156 262z" fill="url(#mr)"/>
<path d="''' + SPARK + '''" transform="translate(512 466) scale(104)" fill="url(#ms)"/>'''
MARK_DEFS = '''<linearGradient id="ml" x1="1" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#3f22d6"/><stop offset=".55" stop-color="#6d52ff"/><stop offset="1" stop-color="#b8a8ff"/></linearGradient>
<linearGradient id="mr" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#4a2ae2"/><stop offset=".55" stop-color="#8669ff"/><stop offset="1" stop-color="#d4c8ff"/></linearGradient>
<linearGradient id="ms" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ffcfb0"/></linearGradient>'''
ICONS.append(icon("lumin-about", "#ffffff", "#eef0f7", MARK_BODY.replace('fill="url(#ms)"', 'fill="#ffb98d"'), defs=MARK_DEFS, light_glyph=False))

# The LuminOS mark on its own (no background): two petals holding a spark
open(os.path.join(OUT, "mark.svg"), "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="260 230 504 540"><defs>{MARK_DEFS.replace('#ffcfb0', '#ffc19a')}</defs>{MARK_BODY.replace('fill="url(#ms)"', 'fill="#ffb98d"')}</svg>''')

page = "<html><body style='margin:0;background:linear-gradient(#eef0f6,#e3e1ee);font:13px Inter,system-ui;display:flex;flex-wrap:wrap;gap:26px;padding:34px;width:1100px'>"
page += "".join(f"<div style='text-align:center;width:118px'><img src='{n}.svg' width=110><div style='color:#555'>{n.replace('lumin-', '')}</div></div>" for n in ICONS)
page += "<div style='text-align:center;width:118px'><img src='mark.svg' width=90 style='margin:10px'><div style='color:#555'>mark</div></div></body></html>"
open(os.path.join(OUT, "preview.html"), "w").write(page)
print(len(ICONS), "icons")
