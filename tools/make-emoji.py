import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import otTables as ot

UPM=1000
CP=0xF8FE  # LuminOS Spark — BMP Private Use Area
CX,CY=500,320

def star(cx,cy,outer,inner,points=4,rot=-90):
    pts=[]
    n=points*2
    for k in range(n):
        ang=math.radians(rot + k*(360.0/n))
        r=outer if k%2==0 else inner
        pts.append((cx+math.cos(ang)*r, cy+math.sin(ang)*r))
    return pts

def draw(pen, pts):
    pen.moveTo(pts[0])
    for p in pts[1:]: pen.lineTo(p)
    pen.closePath()

# layer glyphs: outer star + inner highlight + small core dot
def glyf_from(pts):
    pen=TTGlyphPen(None); draw(pen,pts); return pen.glyph()

outer=star(CX,CY,430,150)          # main 4-point concave star
inner=star(CX,CY,250,70)           # lighter inner star
core =star(CX,CY,95,32,points=4,rot=-90)

glyph_order=['.notdef','spark','spark.l0','spark.l1','spark.l2']
pen=TTGlyphPen(None); g_notdef=pen.glyph()

glyphs={
 '.notdef':g_notdef,
 'spark':g_notdef,            # base is empty; COLR draws the layers
 'spark.l0':glyf_from(outer),
 'spark.l1':glyf_from(inner),
 'spark.l2':glyf_from(core),
}
advance=1000
metrics={gn:(advance,0) for gn in glyph_order}

fb=FontBuilder(UPM, isTTF=True)
fb.setupGlyphOrder(glyph_order)
fb.setupCharacterMap({CP:'spark'})
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({
    "familyName":"LuminOS Emoji",
    "styleName":"Regular",
    "fullName":"LuminOS Emoji",
    "psName":"LuminOSEmoji-Regular",
    "version":"1.0",
})
fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=1000, usWinDescent=200)
fb.setupPost()

# CPAL palette (RGBA 0-255): violet, light-violet, white core
palette=[(0x5a/255,0x4d/255,0xff/255,1.0),(0x8e/255,0xa0/255,0xff/255,1.0),(1.0,1.0,1.0,1.0)]
fb.setupCPAL([palette])
# COLRv0: glyph 'spark' = layers (glyphName, paletteIndex)
fb.setupCOLR({"spark":[("spark.l0",0),("spark.l1",1),("spark.l2",2)]})

fb.save("build-emoji/LuminOS-Emoji.ttf")
print("wrote build-emoji/LuminOS-Emoji.ttf  codepoint U+%04X"%CP)
