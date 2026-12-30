"""Adds the combined symbols to ordinary fonts: two familiar letters squeezed and joined into one symbol, nothing new to learn.
Usage: python3 classic.py fontdir outdir   (fontdir holds the Iosevka and Roboto Condensed files, see README)"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import pathops
import build as B
LONG = ["tion", "ing", "ght", "wh", "er", "or", "ll"]
VOWEL = set(B.VOWELS)

def joined(font, heavy, letters, squeeze, gap, width=None, thicken=0):
    """Letters squeezed sideways and set tight. Outlines come from a bolder weight so the squeezed stems keep their thickness."""
    gs, cmap = heavy.getGlyphSet(), heavy.getBestCmap(); upem = font["head"].unitsPerEm; k = upem / heavy["head"].unitsPerEm
    parts, x = [], 0
    for ch in letters:
        name = cmap[0x131 if ch == "i" and len(letters) > 2 and 0x131 in cmap else ord(ch)] if ch != "i" else cmap[ord(ch)]
        bp = BoundsPen(gs); gs[name].draw(bp); x0, _, x1, _ = bp.bounds
        parts.append((name, x - x0 * k * squeeze)); x += (x1 - x0) * k * squeeze + gap * upem
    ink = x - gap * upem
    side = .045 * upem
    fit = (width - 2 * .035 * upem) / ink if width else 1
    adv = width or round(ink + 2 * side); left = .035 * upem if width else side
    path = pathops.Path()
    for name, dx in parts: gs[name].draw(TransformPen(path.getPen(glyphSet=gs), (k * squeeze * fit, 0, 0, k, dx * fit + left, 0)))
    if thicken:   # widen upright strokes only, to make up for the squeeze
        one = pathops.Path(path); path = pathops.Path()
        for d in (-thicken / 2, 0, thicken / 2): one.draw(TransformPen(path.getPen(), (1, 0, 0, 1, d, 0)))
    path.simplify(fix_winding=True, keep_starting_points=False)
    pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, upem / 1000, reverse_direction=False))
    return pen.glyph(), adv

def bigger(font, chars, scale):
    """Enlarge small punctuation around its own centre, so dots and commas are hard to miss."""
    gs, cmap = font.getGlyphSet(), font.getBestCmap(); new = {}
    for ch in chars:
        n = cmap[ord(ch)]; bp = BoundsPen(gs); gs[n].draw(bp); x0, y0, x1, y1 = bp.bounds; cx = (x0 + x1) / 2
        assert (x1 - x0) * scale <= gs[n].width, ch
        path = pathops.Path(); gs[n].draw(TransformPen(path.getPen(glyphSet=gs), (scale, 0, 0, scale, cx * (1 - scale), y0 * (1 - scale))))
        pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, 1)); new[n] = pen.glyph()
    for n, g in new.items():
        font["glyf"][n] = g; g.recalcBounds(font["glyf"]); font["hmtx"][n] = (font["hmtx"][n][0], g.xMin)

def embolden(font, heavy, chars, mono):
    """Take these characters from the heaviest weight, so brackets and quotes always stand out from letters."""
    gs, hc, cmap = heavy.getGlyphSet(), heavy.getBestCmap(), font.getBestCmap(); k = font["head"].unitsPerEm / heavy["head"].unitsPerEm
    for ch in chars:
        n, h = cmap[ord(ch)], hc[ord(ch)]; adv = round(gs[h].width * k)
        assert not mono or adv == font["hmtx"][n][0], ch
        path = pathops.Path(); gs[h].draw(TransformPen(path.getPen(glyphSet=gs), (k, 0, 0, k, 0, 0)))
        pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, 1)); g = font["glyf"][n] = pen.glyph(); g.recalcBounds(font["glyf"]); font["hmtx"][n] = (adv, g.xMin)

def make(name, base, heavy, out, squeeze, gap, mono=False, combos=(), punct=1.0, extra=None, thicken=0, strong=None):
    font, heavy = TTFont(base), TTFont(heavy); cmap = font.getBestCmap(); order = font.getGlyphOrder()[:]
    width = font["hmtx"][cmap[ord("a")]][0] if mono else None
    if extra:   # comparison signs and arrows are shipped in a separate file
        ex = TTFont(extra); eg, ec = ex.getGlyphSet(), ex.getBestCmap()
        for ch in "≤≥≠→←↑↓⇒␣":
            if ord(ch) in cmap: continue
            path = pathops.Path(); eg[ec[ord(ch)]].draw(path.getPen(glyphSet=eg)); pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, 1))
            n = f"x{ord(ch):04X}"; order.append(n); font["glyf"].glyphs[n] = pen.glyph(); font["glyf"][n].recalcBounds(font["glyf"]); font["hmtx"][n] = (width, font["glyf"][n].xMin)
            for t in font["cmap"].tables:
                if t.isUnicode(): t.cmap[ord(ch)] = n
    embolden(font, TTFont(strong), "()[]{}'\"`", mono)
    if punct != 1: bigger(font, ".,:;", punct)
    made = {}
    for c in combos:
        for text, code in ((c, 0), (c.capitalize(), 0x40)):
            g, adv = joined(font, heavy, text, squeeze, gap, width, thicken * font["head"].unitsPerEm); n = "cmb_" + text
            order.append(n); made[text] = n; font["glyf"].glyphs[n] = g; font["glyf"][n].recalcBounds(font["glyf"]); font["hmtx"][n] = (adv, font["glyf"][n].xMin)
            if c in B.COMBO_ORDER:
                for t in font["cmap"].tables:
                    if t.isUnicode(): t.cmap[B.COMBO_BASE + B.COMBO_ORDER.index(c) + code] = n
    font.setGlyphOrder(order); font["glyf"].glyphOrder = order; font["maxp"].numGlyphs = len(order)
    for t in ("GPOS", "GDEF", "DSIG", "hdmx", "VDMX", "LTSH", "kern", "fpgm", "prep", "cvt ", "gasp"):
        if t in font: del font[t]
    for n in order: 
        if hasattr(font["glyf"][n], "program"): font["glyf"][n].removeHinting()
    if not mono:
        g = lambda ch: cmap[ord(ch)]
        def rules(cs): return " ".join(f"sub {' '.join(g(ch) for ch in t)} by {made[t]};" for c in sorted(cs, key=len, reverse=True) for t in (c, c.capitalize()))
        letters = "[" + " ".join(g(ch) for ch in "abcdefghijklmnopqrstuvwxyz") + "]"
        cons = [c for c in combos if c not in VOWEL and c not in ("er", "or")]; vow = [c for c in combos if c in VOWEL]; r = [c for c in combos if c in ("er", "or")]
        ng = f"ignore sub {g('n')}' {g('g')}' {g('e')};" + (f"ignore sub {g('i')}' {g('n')}' {g('g')}' {g('e')};" if "ing" in combos else "")
        fea = f"""languagesystem DFLT dflt; languagesystem latn dflt;
        lookup C {{ {rules([c for c in cons if c not in ('ng', 'ing')])} }} C;
        lookup NG {{ {rules([c for c in cons if c in ('ng', 'ing')])} }} NG;
        lookup NGX {{ {ng} sub {g('i')}' lookup NG {g('n')}' {g('g')}'; sub {g('n')}' lookup NG {g('g')}'; sub {g('I')}' lookup NG {g('n')}' {g('g')}'; }} NGX;
        lookup V {{ {rules(vow)} }} V;""" + (f" lookup R {{ {rules(r)} }} R;" if r else "") + f"""
        feature ccmp {{ lookup C; lookup NGX; lookup V; {'lookup R;' if r else ''} }} ccmp;"""
        if "GSUB" in font: del font["GSUB"]
        addOpenTypeFeaturesFromString(font, fea)
    for rec in list(font["name"].names):
        if rec.nameID in (16, 17, 21, 22, 25): font["name"].removeNames(nameID=rec.nameID)
    credit = font["name"].getDebugName(0) or ""
    for i, v in {1: name, 2: "Regular", 3: name + " 0.1", 4: name, 5: "Version 0.1", 6: name.replace(" ", "") + "-Regular", 7: "", 13: "SIL Open Font License 1.1. " + credit}.items():
        font["name"].setName(v, i, 3, 1, 0x409); font["name"].setName(v, i, 1, 0, 0)
    o = font["OS/2"]; o.usWeightClass = 400; o.fsSelection = (o.fsSelection & ~0x21) | 0x40; font["head"].macStyle = 0
    if mono: font["post"].isFixedPitch = 1; o.panose.bProportion = 9
    font.flavor = None; font.save(out); print(out, len(made), "combined symbols")

if __name__ == "__main__":
    d, out = sys.argv[1:]; L = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
    ALL = B.COMBO_ORDER + LONG
    make("Dense Serif", L + "Regular.ttf", L + "Regular.ttf", f"{out}/DenseSerif.ttf", .7, .012, combos=ALL, punct=1.25, thicken=.024, strong=L + "Bold.ttf")
    make("Dense Sans", f"{d}/roboto-condensed-latin-500-normal.ttf", f"{d}/roboto-condensed-latin-800-normal.ttf", f"{out}/DenseSans.ttf", .68, .03, combos=ALL, punct=1.2, strong=f"{d}/roboto-condensed-latin-900-normal.ttf")
    make("Dense Code", f"{d}/iosevka-latin-500-normal.ttf", f"{d}/iosevka-latin-900-normal.ttf", f"{out}/DenseCode.ttf", .6, .03, mono=True, combos=B.COMBO_ORDER, punct=1.3, extra=f"{d}/iosevka-extra-500-normal.ttf", strong=f"{d}/iosevka-latin-900-normal.ttf")
