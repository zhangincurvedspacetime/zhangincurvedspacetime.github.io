"""Build the web fonts of the site from New Computer Modern 7.0.2 (GUST Font License).

Usage: python3 build_fonts.py <woff2 folder of the npm package web-computer-modern 1.1.0> <output folder>
Needs fontTools with brotli (pip install fonttools brotli).

* cmweb-{book,bookitalic,bold,bolditalic}.woff2: Latin / Greek / punctuation / arrows subsets of NewCM10 Book,
  BookItalic, Bold and BoldItalic. The dot above gets anchors on Greek letters, which the fonts only give the
  diaeresis (see dot_on_greek).
* cmweb-supp.woff2: the few characters the text fonts lack. Superscript and subscript digits, signs and letters are
  built from the NewCM08 Book glyphs, scaled and shifted to sit where the font's own superior figures sit;
  prime, script I, the north-east arrow, the summation sign, "proportional to" and "almost equal" come from NewCM Math Book.
  Lowercase Greek is taken from the math italic alphabet of NewCM Math Book, so that a Greek letter in running text
  (alpha, kappa, mu, pi, chi ...) looks like the same letter in the equations, as in LaTeX; phi is the stroked
  form of TeX's \\phi.
* All five are renamed "CM Web Subset", as the GUST Font License asks of derived fonts; the copyright notices are kept.
"""
import sys, os
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib.tables import otTables as ot

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def dot_on_greek(font):
    """The Greek mark lookup of the text fonts places the diaeresis on Greek letters but not the dot above, which
    then falls inside the arms of a capital Psi (the label "Psi-dot = Delta" in the resonance figure).
    Give the dot above Greek anchors too, offset from its Latin ones as the diaeresis is."""
    gpos = font["GPOS"].table
    latin = greek = None
    for lk in gpos.LookupList.Lookup:
        for st in lk.SubTable:
            s = st.ExtSubTable if lk.LookupType == 9 else st
            if not (lk.LookupType == 4 or (lk.LookupType == 9 and st.ExtensionLookupType == 4)):
                continue
            m, b = s.MarkCoverage.glyphs, s.BaseCoverage.glyphs
            if "uni0307" in m and "uni0308" in m and "X" in b:
                latin = s
            if "uni0308" in m and "uni0307" not in m and "Psi" in b:
                greek = s
    if not (latin and greek):
        return False
    rec = lambda s, g: s.MarkArray.MarkRecord[s.MarkCoverage.glyphs.index(g)]
    dl, dg, dot = rec(latin, "uni0308"), rec(greek, "uni0308"), rec(latin, "uni0307")
    a = ot.Anchor(); a.Format = 1
    a.XCoordinate = dot.MarkAnchor.XCoordinate + dg.MarkAnchor.XCoordinate - dl.MarkAnchor.XCoordinate
    a.YCoordinate = dot.MarkAnchor.YCoordinate + dg.MarkAnchor.YCoordinate - dl.MarkAnchor.YCoordinate
    r = ot.MarkRecord(); r.Class = dg.Class; r.MarkAnchor = a
    gl, rs, gid = greek.MarkCoverage.glyphs, greek.MarkArray.MarkRecord, font.getGlyphID
    i = 0
    while i < len(gl) and gid(gl[i]) < gid("uni0307"):
        i += 1
    gl.insert(i, "uni0307"); rs.insert(i, r); greek.MarkArray.MarkCount = len(rs)
    return True


FAMILY = "CM Web Subset"

def rename(font, style, source):
    """The GUST Font License asks that derived fonts carry new names. Keep the copyright notices (name IDs 0 and 7),
    replace the names."""
    name = font["name"]
    keep = {i: name.getDebugName(i) for i in (0, 7)}
    name.names = []
    ps = FAMILY.replace(" ", "") + "-" + style.replace(" ", "")
    note = "subset of %s 7.0.2, modified" % source
    for nid, text in [(0, keep[0]), (1, FAMILY), (2, style), (3, ps + "; " + note), (4, FAMILY + " " + style),
                      (5, "Version 7.0.2; " + note), (6, ps), (7, keep[7])]:
        if text:
            name.setName(text, nid, 3, 1, 0x409)

UNICODES = ("U+0020-007E,U+00A0-00FF,U+0100-017F,U+0300-036F,U+0370-03FF,U+1E00-1EFF,U+2000-206F,"
            "U+2100-214F,U+2190-21FF,U+2200-22FF,U+FB00-FB06")
FEATURES = "kern,liga,clig,mark,mkmk,ccmp,locl,calt,tnum,lnum,onum,smcp,c2sc"

for src, dst, style in [("WebCM Serif 10 Book", "cmweb-book", "Book"), ("WebCM Serif 10 BookItalic", "cmweb-bookitalic", "Book Italic"),
                        ("WebCM Serif 10 Bold", "cmweb-bold", "Bold"), ("WebCM Serif 10 BoldItalic", "cmweb-bolditalic", "Bold Italic")]:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = FEATURES.split(",")
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    opts.drop_tables += ["FFTM", "MATH"]
    font = subset.load_font(os.path.join(SRC, src + ".woff2"), opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=subset.parse_unicodes(UNICODES))
    sub.subset(font)
    print(dst, "dot above on Greek:", dot_on_greek(font))
    rename(font, style, "NewComputerModern10 " + style)
    subset.save_font(font, os.path.join(OUT, dst + ".woff2"), opts)
    print(dst, os.path.getsize(os.path.join(OUT, dst + ".woff2")))

# ---------------- supplement ----------------
main = TTFont(os.path.join(SRC, "WebCM Serif 10 Book.woff2"))
small = TTFont(os.path.join(SRC, "WebCM Serif 08 Book.woff2"))
math = TTFont(os.path.join(SRC, "WebCM Math Serif Book.woff2"))

def bounds(font, gname):
    gs = font.getGlyphSet(); bp = BoundsPen(gs); gs[gname].draw(bp); return bp.bounds

mc, sc, xc = main.getBestCmap(), small.getBestCmap(), math.getBestCmap()
# where the font's own superior figures sit: "two.superior" spans y = 306..705 while "two" spans 0..666
b2, b2s = bounds(main, "two"), bounds(main, "two.superior")
S_UP = (b2s[3] - b2s[1]) / (b2[3] - b2[1])                 # ~0.60
SHIFT_UP = b2s[1] - S_UP * b2[1]                            # baseline of superscripts, ~306
bz = bounds(main, "zeroinferior"); bz0 = bounds(main, "zero")
S_DN = (bz[3] - bz[1]) / (bz0[3] - bz0[1])
SHIFT_DN = bz[1] - S_DN * bz0[1]                            # baseline of subscripts (negative)
SX = 1.08                                                   # superior figures are drawn a little wider than scaled ones
print("sup scale %.3f shift %.0f | sub scale %.3f shift %.0f" % (S_UP, SHIFT_UP, S_DN, SHIFT_DN))

SUP = {0x2070: "0", 0x00B9: "1", 0x00B2: "2", 0x00B3: "3", 0x2074: "4", 0x2075: "5", 0x2076: "6", 0x2077: "7",
       0x2078: "8", 0x2079: "9", 0x207A: "+", 0x207B: "−", 0x207C: "=", 0x207D: "(", 0x207E: ")", 0x207F: "n", 0x2071: "i"}
SUB = {0x2080 + k: str(k) for k in range(10)}
SUB.update({0x208A: "+", 0x208B: "−", 0x208C: "=", 0x208D: "(", 0x208E: ")",
            0x2090: "a", 0x2091: "e", 0x2092: "o", 0x2093: "x", 0x2095: "h", 0x2096: "k", 0x2097: "l", 0x2098: "m",
            0x2099: "n", 0x209A: "p", 0x209B: "s", 0x209C: "t", 0x1D62: "i", 0x1D63: "r", 0x1D64: "u", 0x1D65: "v", 0x2C7C: "j"})
MATH = [0x2032, 0x2110, 0x2197, 0x2211, 0x221D, 0x2248]
# lowercase Greek -> mathematical italic small Greek (U+1D6FC...), and the variant letters
GREEK = {0x3B1 + k: 0x1D6FC + k for k in range(25)}
GREEK.update({0x3F5: 0x1D716, 0x3D1: 0x1D717, 0x3F0: 0x1D718, 0x3D5: 0x1D719, 0x3F1: 0x1D71A, 0x3D6: 0x1D71B})
GREEK[0x3C6] = 0x1D719            # phi as TeX draws \phi (with a stroke), the form the equations on these pages use

glyphs, advances, cmap = {}, {}, {}
order = [".notdef"]
pen = TTGlyphPen(None); pen.moveTo((50, 0)); pen.lineTo((50, 700)); pen.lineTo((450, 700)); pen.lineTo((450, 0)); pen.closePath()
glyphs[".notdef"] = pen.glyph(); advances[".notdef"] = (500, 50)

def add(name, font, src_glyph, sx, sy, dx, dy, uni):
    gs = font.getGlyphSet(); p = TTGlyphPen(None)
    gs[src_glyph].draw(TransformPen(p, (sx, 0, 0, sy, dx, dy)))
    g = p.glyph(); glyphs[name] = g
    adv = round(font["hmtx"][src_glyph][0] * sx)
    bp = BoundsPen(None);
    advances[name] = (adv, 0)
    cmap[uni] = name; order.append(name)

for table, scale, shift in ((SUP, S_UP, SHIFT_UP), (SUB, S_DN, SHIFT_DN)):
    for uni, ch in table.items():
        src = sc[ord(ch)]
        if ch in "+−=":                               # centre the signs on the figures
            bb = bounds(small, src); fig = bounds(small, sc[ord("0")])
            dy = shift + scale * ((fig[1] + fig[3]) / 2 - (bb[1] + bb[3]) / 2)
        else:
            dy = shift
        add("uni%04X" % uni, small, src, scale * SX, scale, 0, dy, uni)
for uni in MATH:
    src = xc[uni]
    add("uni%04X" % uni, math, src, 1, 1, 0, 0, uni)
for uni, mu in GREEK.items():
    add("uni%04X" % uni, math, xc[mu], 1, 1, 0, 0, uni)

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
metrics = {}
for n in order:
    g = glyphs[n]; g.recalcBounds(fb.font["glyf"]) if hasattr(g, "numberOfContours") and g.numberOfContours else None
    metrics[n] = (advances[n][0], getattr(g, "xMin", 0) if getattr(g, "numberOfContours", 0) else 0)
fb.setupHorizontalMetrics(metrics)
hh = main["hhea"]; os2 = main["OS/2"]
fb.setupHorizontalHeader(ascent=hh.ascent, descent=hh.descent)
fb.setupNameTable({"familyName": FAMILY + " Supplement", "styleName": "Book",
                   "copyright": math["name"].getDebugName(0).replace("\n", " ") +
                                " Glyphs from NewComputerModern10 Book, NewComputerModern08 Book and NewCMMath Book, scaled and re-encoded.",
                   "version": "Version 7.0.2; modified", "psName": FAMILY.replace(" ", "") + "Supplement-Book"})
fb.setupOS2(sTypoAscender=os2.sTypoAscender, sTypoDescender=os2.sTypoDescender, sTypoLineGap=os2.sTypoLineGap,
            usWinAscent=os2.usWinAscent, usWinDescent=os2.usWinDescent)
fb.setupPost()
fb.font.flavor = "woff2"
fb.save(os.path.join(OUT, "cmweb-supp.woff2"))
print("cmweb-supp", os.path.getsize(os.path.join(OUT, "cmweb-supp.woff2")), "glyphs", len(order))
