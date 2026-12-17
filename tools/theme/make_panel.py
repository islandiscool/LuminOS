#!/usr/bin/env python3
"""Frosted-glass panel background for the LuminOS dock and menu bar (a Plasma 9-slice frame).

Plasma draws panels from named SVG elements: the frame (topleft..bottomright, center), a mask-* copy (where
KWin blurs what's behind), shadow-* pieces (the soft shadow under a floating dock) and hint-* margins.
The glass is a translucent fill with a 1 px bright edge on top, so with KWin's blur behind it the desktop
shows through softly, like macOS's dock.
usage: make_panel.py <out dir>   writes panel-light.svg and panel-dark.svg
"""
import os, sys

R = 20      # corner radius
E = 8       # edge strip length (Plasma stretches/tiles it)
S = 22      # shadow size
OUT = sys.argv[1] if len(sys.argv) > 1 else "."


def frame(prefix, fill, edge, x0, y0, solid=False):
    """Nine pieces laid out on a grid starting at (x0, y0). Each piece is a <g id> whose bounding box is the slice."""
    f = 'fill="#000000"' if solid else fill
    out = []
    g = lambda id_, body: out.append(f'<g id="{prefix}{id_}">{body}</g>')
    ring = lambda d: "" if solid else f'<path d="{d}" {edge}/>'
    # corners: quarter discs, with a 1px highlight ring on the outer arc
    cx, cy = x0, y0
    g("topleft", f'<path d="M{cx},{cy+R} A{R},{R} 0 0 1 {cx+R},{cy} L{cx+R},{cy+R} Z" {f}/>'
      + ring(f"M{cx},{cy+R} A{R},{R} 0 0 1 {cx+R},{cy} L{cx+R},{cy+1} A{R-1},{R-1} 0 0 0 {cx+1},{cy+R} Z"))
    cx = x0 + R + E
    g("topright", f'<path d="M{cx},{cy} A{R},{R} 0 0 1 {cx+R},{cy+R} L{cx},{cy+R} Z" {f}/>'
      + ring(f"M{cx},{cy} A{R},{R} 0 0 1 {cx+R},{cy+R} L{cx+R-1},{cy+R} A{R-1},{R-1} 0 0 0 {cx},{cy+1} Z"))
    cx, cy = x0, y0 + R + E
    g("bottomleft", f'<path d="M{cx},{cy} A{R},{R} 0 0 0 {cx+R},{cy+R} L{cx+R},{cy} Z" {f}/>'
      + ring(f"M{cx},{cy} L{cx+1},{cy} A{R-1},{R-1} 0 0 0 {cx+R},{cy+R-1} L{cx+R},{cy+R} A{R},{R} 0 0 1 {cx},{cy} Z"))
    cx = x0 + R + E
    g("bottomright", f'<path d="M{cx+R},{cy} A{R},{R} 0 0 1 {cx},{cy+R} L{cx},{cy} Z" {f}/>'
      + ring(f"M{cx+R},{cy} A{R},{R} 0 0 1 {cx},{cy+R} L{cx},{cy+R-1} A{R-1},{R-1} 0 0 0 {cx+R-1},{cy} Z"))
    # edges and centre
    g("top", f'<rect x="{x0+R}" y="{y0}" width="{E}" height="{R}" {f}/>' + ("" if solid else f'<rect x="{x0+R}" y="{y0}" width="{E}" height="1" {edge}/>'))
    g("bottom", f'<rect x="{x0+R}" y="{y0+R+E}" width="{E}" height="{R}" {f}/>' + ("" if solid else f'<rect x="{x0+R}" y="{y0+R+E+R-1}" width="{E}" height="1" {edge}/>'))
    g("left", f'<rect x="{x0}" y="{y0+R}" width="{R}" height="{E}" {f}/>' + ("" if solid else f'<rect x="{x0}" y="{y0+R}" width="1" height="{E}" {edge}/>'))
    g("right", f'<rect x="{x0+R+E}" y="{y0+R}" width="{R}" height="{E}" {f}/>' + ("" if solid else f'<rect x="{x0+R+E+R-1}" y="{y0+R}" width="1" height="{E}" {edge}/>'))
    g("center", f'<rect x="{x0+R}" y="{y0+R}" width="{E}" height="{E}" {f}/>')
    return "".join(out)


def shadow(x0, y0, alpha):
    """Soft shadow around a floating dock: radial corners, linear edges, transparent centre."""
    o = []
    c = lambda id_, gx, gy, x, y: o.append(
        f'<radialGradient id="g{id_}" cx="{gx}" cy="{gy}" r="{S}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#140c3c" stop-opacity="{alpha}"/><stop offset="1" stop-color="#140c3c" stop-opacity="0"/></radialGradient>'
        f'<rect id="shadow-{id_}" x="{x}" y="{y}" width="{S}" height="{S}" fill="url(#g{id_})"/>')
    l = lambda id_, x1, y1, x2, y2, x, y, w, h: o.append(
        f'<linearGradient id="g{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#140c3c" stop-opacity="{alpha}"/><stop offset="1" stop-color="#140c3c" stop-opacity="0"/></linearGradient>'
        f'<rect id="shadow-{id_}" x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#g{id_})"/>')
    a, b = x0, x0 + S + E      # left column / right column
    t, u = y0, y0 + S + E      # top row / bottom row
    c("topleft", a + S, t + S, a, t); c("topright", b, t + S, b, t)
    c("bottomleft", a + S, u, a, u); c("bottomright", b, u, b, u)
    l("top", 0, t + S, 0, t, a + S, t, E, S); l("bottom", 0, u, 0, u + S, a + S, u, E, S)
    l("left", a + S, 0, a, 0, a, t + S, S, E); l("right", b, 0, b + S, 0, b, t + S, S, E)
    o.append(f'<rect id="shadow-center" x="{a+S}" y="{t+S}" width="{E}" height="{E}" fill="none"/>')
    # The margins must equal the tile size: KWin draws whatever part of a shadow tile is not margin *inside* the
    # panel, and behind glass that shows as a dark band along the edges.
    for side, v in (("top", S), ("left", S), ("right", S), ("bottom", S)):
        o.append(f'<rect id="shadow-hint-{side}-margin" x="0" y="0" width="{v}" height="{v}" fill="none"/>')
    return "".join(o)


def svg(fill, edge, shadow_alpha):
    W = 3 * (2 * R + E) + 2 * S + E + 40
    hints = "".join(f'<rect id="hint-{s}-margin" x="0" y="0" width="6" height="6" fill="none"/>' for s in ("top", "bottom", "left", "right"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{2*R+E+2*S+E+20}">'
            + frame("", fill, edge, 0, 0)
            + frame("mask-", fill, edge, 2 * R + E + 10, 0, solid=True)
            # No shadow tiles: they are laid out around a rectangle, so around a rounded dock they drew a dark
            # rectangular halo with a lighter square inside it (seen in the build 29 recording).
            + hints + "</svg>")


os.makedirs(OUT, exist_ok=True)
V = {"light": ('fill="#ffffff" fill-opacity="0.34"', 'fill="#ffffff" fill-opacity="0.85"', 0.20),
     "dark": ('fill="#1c1a26" fill-opacity="0.42"', 'fill="#ffffff" fill-opacity="0.16"', 0.35),
     # when a window is maximised Plasma uses the "solid" look: the same glass, nearly opaque
     "light-solid": ('fill="#f7f6fb" fill-opacity="0.94"', 'fill="#ffffff" fill-opacity="1"', 0.20),
     "dark-solid": ('fill="#1c1a26" fill-opacity="0.94"', 'fill="#ffffff" fill-opacity="0.12"', 0.35)}
for name, args in V.items():
    open(os.path.join(OUT, f"panel-{name}.svg"), "w").write(svg(*args))
print("ok")
