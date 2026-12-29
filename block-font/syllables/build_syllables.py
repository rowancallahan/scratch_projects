"""Builds two syllable-block fonts: BlockTrainer (Roman-like) and BlockFull (minimal strokes)."""
import re, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

# Strokes on a 0..8 grid, each pair of digits is x,y (y up). Space = pen lift. "." = dot.
# Letters identical in both sets: nothing to relearn when moving from Trainer to Full.
SHARED = dict(c="88080080", h="0800 058580", i="4840", j="888000", l="080080", m="00088880 4840",
  n="00088880", o="0800808808", q="0800808808 4480", r="000888", t="0888 4840", u="08008088",
  v="084088", w="08008088 4840", x="0880 0088", y="084488 4440",
  # combined letters. Dot = "h" (sh ch ph) or the nasal/hard ending (ng ck); th = t and h overlaid
  th="0800 4840 8880 0484", sh="0880 .66", ch="88080080 .54", ph="00088604 .72", ng="00088880 .43",
  ck="880480 .74", gh="88048000 .74", ee="0282 0686", ea="00488000", oo="0800808808 4840", ou="0800808808 .44", ai="004880 4840")
TRAINER = dict(SHARED, a="004880 2363", b="0800808505", d="8880000585", e="88080080 0474",
  f="880800 0474", g="880800808444", k="0800 880480", p="0008888404", s="880804848000", z="08880080")
# Full: fewest strokes that still echo the Roman letter. Base line added = voiced: t/d p/b k/g s/z
FULL = dict(SHARED, a="004880", e="0484", f="0800 0484", p="00088604", b="00088604 0080",
  d="0888 4840 0080", k="880480", g="88048000", s="0880", z="088000")
# Punctuation: solid shapes filling a half-block cell, so never confused with line-drawn letters. "#" = filled.
PUNCT = {".": "#00048480", ",": "#048400", ":": "#00038380 #05088885", ";": "#038300 #05088885",
  "!": "#088843 #00028280", "-": "#03058583", "–": "#03058583", "—": "#03058583", "_": "#00018180",
  "'": "#088804", "’": "#088804", "‘": "#088884", '"': "#083804 #588854", "”": "#083804 #588854",
  "“": "#083834 #588884", "•": "#04488440", "…": "#00042420 #30345450 #60648480"}
COMBOS = [k for k in SHARED if len(k) == 2]
assert set(TRAINER) == set(FULL) and len(TRAINER) == 26 + len(COMBOS)
norm = lambda spec: frozenset(min(st, "".join(re.findall("..", st)[::-1])) if st[0] != "." else st for st in spec.split())
seen = {}
for table in (TRAINER, FULL):
    for letter, spec in table.items():
        assert seen.setdefault(norm(spec), letter) == letter, f"{letter} reuses the shape of {seen[norm(spec)]}"

VOWELS = list("aeiouy") + ["ee", "ea", "oo", "ou", "ai"]
PAIRS = [c + "l" for c in "bcfgps"] + [c + "r" for c in "bcdfgpt"] + ["wh", "wr"]
W, BOT, TOP, GAP, SIDE = 960, -130, 830, 62, 72
ROWS = {1: [1], 2: [2], 3: [2, 1], 4: [2, 2], 5: [2, 3], 6: [3, 3]}
STROKE = {1: 125, 2: 100, 3: 88, 4: 78, 5: 68, 6: 60}
INK = .36   # target share of each cell that is black, so squares look equally dense
MAXN = max(ROWS)

def width(n):
    return W   # monospace: every block is one square

def cell(n, i):
    """Rectangle of letter i in an n-letter block, relative to the block's left edge."""
    rows, r = ROWS[n], 0
    while i >= rows[r]:
        i -= rows[r]; r += 1
    cw = (width(n) - 2 * SIDE - GAP * (rows[r] - 1)) / rows[r]
    ch = (TOP - BOT - GAP * (len(rows) - 1)) / len(rows)
    x0, y1 = SIDE + i * (cw + GAP), TOP - r * (ch + GAP)
    return x0, y1 - ch, x0 + cw, y1

def draw(spec, rect, i, adv, cap, italic, n=1):
    area = (rect[2] - rect[0]) * (rect[3] - rect[1])
    s = min((STROKE[n] * k / 100 for k in range(78, 141, 4)),
            key=lambda s: abs(strokes(spec, rect, s).area / area - INK))
    g = strokes(spec, rect, s)
    # Capital = underline beneath the block, in slot i of n. Italic = overline.
    if cap: g = g.union(box(i * adv + SIDE * (i == 0), -222, (i + 1) * adv + 1, -172))
    if italic: g = g.union(box(i * adv, 868, (i + 1) * adv + 1, 912))
    return g

def strokes(spec, rect, s):
    x0, y0, x1, y1 = rect
    h = s / 2
    fx = lambda c: x0 + h + int(c) / 8 * (x1 - x0 - s)
    fy = lambda c: y0 + h + int(c) / 8 * (y1 - y0 - s)
    parts = []
    for st in spec.split():
        if st[0] == "#":
            parts.append(Polygon([(x0 + int(st[k]) / 8 * (x1 - x0), y0 + int(st[k + 1]) / 8 * (y1 - y0))
                                  for k in range(1, len(st), 2)])); continue
        if st[0] == ".":
            cx, cy, d = fx(st[1]), fy(st[2]), s * .72
            parts.append(box(cx - d, cy - d, cx + d, cy + d)); continue
        assert len(st) % 2 == 0 and len(st) >= 4, st
        pts = [(fx(st[k]), fy(st[k + 1])) for k in range(0, len(st), 2)]
        shape = Polygon(pts).exterior if pts[0] == pts[-1] else LineString(pts)
        parts.append(shape.buffer(h, cap_style="square", join_style="mitre", mitre_limit=1.6))
    g = unary_union(parts).intersection(box(*rect))
    assert not g.is_empty and g.is_valid, spec
    return g

def to_glyph(geom, dx):
    pen = TTGlyphPen(None)
    for p in getattr(geom, "geoms", [geom]):
        p = orient(p, -1)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x + dx), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
    return pen.glyph()

def features(letters, digraphs):
    bases = letters
    low = lambda n: n[2:].lower()
    def cls(pred, *suffix):
        r = [b + s for b in bases if pred(low(b)) for s in suffix]
        assert r
        return "[" + " ".join(r) + "]"
    V = lambda b: b in VOWELS
    C = lambda b: b not in VOWELS
    any_ = lambda b: True
    noStart = lambda b: C(b) and b not in ("ng", "ck")
    f = ["languagesystem DFLT dflt; languagesystem latn dflt;"]
    f.append("lookup LIG {")
    for d in digraphs:
        f += [f"sub l_{d[0]} l_{d[1]} by l_{d};",
              f"sub u_{d[0].upper()} [l_{d[1]} u_{d[1].upper()}] by u_{d.upper()};"]
    f.append("} LIG;")
    f.append(f"lookup S {{ sub {cls(any_,'')} by {cls(any_,'.s')}; }} S;")
    for n in range(2, MAXN + 1):
        for i in range(n):
            tgt = cls(any_, f".{n}{i}")
            f.append(f"lookup P{n}{i} {{ sub {cls(any_,'')} by {tgt}; "
                     + (f"sub {cls(any_,'.s')} by {tgt}; " if i == 0 else "") + f"}} P{n}{i};")
    # 1. letter after a non-letter starts a block
    A, L = cls(any_, ""), cls(any_, "", ".s")
    f.append(f"lookup INIT {{ ignore sub {L} {A}'; sub {A}' lookup S; }} INIT;")
    # 2. consonant onset before a vowel starts a block, unless that vowel is a word-final e
    Vx, Cx = cls(V, "", ".s"), cls(C, "", ".s")
    ve, e = cls(lambda b: V(b) and b != "e", ""), cls(lambda b: b == "e", "")
    X = cls(noStart, "")
    f.append(f"lookup ONSET {{ ignore sub {cls(C,'.s')} {X}';")
    pairs = {}
    for p in PAIRS + ["thr", "shr"]:
        pairs.setdefault(p[-1], []).append(p[:-1])
    for k in range(5):
        back = " ".join([Vx] + [Cx] * k)
        if k < 3:   # ng and ck never start a block, so the vowel after them does
            for x in (f"{ve}' lookup S", f"{e}' lookup S {A}"):
                f.append(f"sub {back} {cls(lambda b: b in ('ng', 'ck'), '')} {x};")
        for tail in (ve, f"{e} {cls(lambda b: b != 's', '')}", f"{e} [l_s u_S] {A}"):  # silent e: take, takes
            f.append(f"sub {back} {X}' lookup S {tail};")
            for c2, c1s in pairs.items():
                f.append(f"sub {back} {cls(lambda b: b in c1s,'')}' lookup S {cls(lambda b: b == c2,'')} {tail};")
    f.append("} ONSET;")
    # 2b. final consonant + le is its own syllable: peo|ple, ta|bles, pick|le
    le, notS = f"{cls(lambda b: b == 'l', '')} {e}", cls(lambda b: b != "s", "")
    stop = cls(lambda b: b in list("bcdfgkpstz"), "")
    after = cls(lambda b: b in ("ng", "ck"), "")
    f.append("lookup FINAL_LE {")
    for x in (f"{stop}' {le}", f"{after} l_l' {e}"):
        f.append(f"ignore sub {x} {notS}; ignore sub {x} l_s {A};")
    for k in range(3):
        f.append(f"sub {' '.join([Vx] + [Cx] * k)} {stop}' lookup S {le};")
    f.append(f"sub {after} l_l' lookup S {e}; }} FINAL_LE;")
    # 2c. adjacent vowels that are normally two syllables: do|ing, pla|ying, fami|li|ar, ra|di|o, u|su|al
    one = lambda x: cls(lambda b: b == x, "", ".s")
    f.append(f"""lookup HIATUS {{
      ignore sub {cls(lambda b: b in list('ctsg'), '', '.s')} {one('i')} l_a';
      ignore sub {one('i')} l_o' {one('n')}; ignore sub {one('i')} l_o' l_u;
      ignore sub {cls(lambda b: b in list('qg'), '', '.s')} {one('u')} l_a';
      sub {Vx} l_i' lookup S {one('ng')};
      sub {Vx} l_y' lookup S {ve}; sub {Vx} l_y' lookup S {e} {A};
      sub {one('i')} [l_a l_o]' lookup S; sub {one('u')} l_a' lookup S; }} HIATUS;""")
    # 3. lay each run out by its length, longest first
    f.append("lookup PLACE {")
    for n in range(MAXN, 1, -1):
        f.append(f"sub {L}' lookup P{n}0 " + " ".join(f"{A}' lookup P{n}{i}" for i in range(1, n)) + ";")
    f.append("} PLACE;")
    f.append("feature ccmp { " + "lookup LIG; lookup INIT; lookup ONSET; lookup FINAL_LE; lookup HIATUS; lookup PLACE; } ccmp;")
    return "\n".join(f)

def build(name, table, digraphs, inter_path, out, italic=False):
    style = "Italic" if italic else "Regular"
    glyphs, metrics, cmap = {}, {}, {}
    def add(n, g, adv):
        assert n not in glyphs, n
        glyphs[n], metrics[n] = g, adv
    nd = TTGlyphPen(None); nd.moveTo((80, 0)); nd.lineTo((80, 700)); nd.lineTo((420, 700)); nd.lineTo((420, 0)); nd.closePath()
    add(".notdef", nd.glyph(), 500)
    letters = []
    for base, spec in table.items():
        for up in (False, True):
            b = ("u_" + base.upper()) if up else ("l_" + base)
            letters.append(b)
            if len(base) == 1: cmap[ord(base.upper() if up else base)] = b
            solo = draw(spec, cell(1, 0), 0, round(width(1)), up, italic)
            for s in ("", ".s"): add(b + s, to_glyph(solo, 0), round(width(1)))
            for n in range(2, MAXN + 1):
                adv = W // n   # split advance evenly so the caret still moves per letter
                for i in range(n):
                    add(f"{b}.{n}{i}", to_glyph(draw(spec, cell(n, i), i, adv, up, italic, n), -i * adv), adv if i < n - 1 else W - i * adv)
    for ch, spec in PUNCT.items():
        w, pad = W, SIDE if ch in "—…" else W * .27
        add(f"p{ord(ch):04X}", to_glyph(draw(spec, (pad, BOT, w - pad, TOP), 0, w, False, False), 0), w)
        cmap[ord(ch)] = f"p{ord(ch):04X}"
    # digits and remaining symbols come from Inter (SIL OFL), stretched to the block height
    src = TTFont(inter_path); gs, sc = src.getGlyphSet(), 1080 / src["head"].unitsPerEm
    for cp in [*range(33, 127), 0xA0, *map(ord, "‘’“”–—…•·×÷°©®™€£¥§←→↑↓≤≥≠")]:
        if cp in cmap or cp == 0xA0: continue
        g = src.getBestCmap()[cp]
        bp = BoundsPen(gs); gs[g].draw(bp); lo, hi = bp.bounds[1], bp.bounds[3]
        tall = (hi - lo) * sc > 600
        sy = (TOP - BOT) / (hi - lo) if tall else sc
        dy = BOT - lo * sy if tall else (TOP + BOT) / 2 - (lo + hi) / 2 * sy
        if chr(cp) in "`^*°™": dy = TOP - hi * sy
        adv = W // 2 if chr(cp).isdigit() else W
        sx = min(sc, (adv - 50) / (bp.bounds[2] - bp.bounds[0]))
        dx = adv / 2 - (bp.bounds[0] + bp.bounds[2]) / 2 * sx
        pen = TTGlyphPen(None)
        gs[g].draw(TransformPen(Cu2QuPen(pen, 1, reverse_direction=True), (sx, 0, 0, sy, dx, dy)))
        add(f"uni{cp:04X}", pen.glyph(), adv); cmap[cp] = f"uni{cp:04X}"
    add("space", TTGlyphPen(None).glyph(), W // 2); cmap[32] = cmap[0xA0] = "space"
    assert len(cmap) >= 95 and all(c in cmap for c in range(32, 127))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (a, getattr(glyf[n], "xMin", 0)) for n, a in metrics.items()})
    fb.setupHorizontalHeader(ascent=930, descent=-230)
    fb.setupNameTable(dict(familyName=name, styleName=style, uniqueFontIdentifier=f"{name}-{style}-0.2",
        fullName=f"{name} {style}", psName=name.replace(" ", "") + "-" + style, version="Version 0.2",
        licenseDescription="SIL Open Font License 1.1. Digits and punctuation derived from Inter, (c) The Inter Project Authors."))
    fb.setupOS2(sTypoAscender=930, sTypoDescender=-230, sTypoLineGap=0, usWinAscent=1100, usWinDescent=300,
                sxHeight=830, sCapHeight=830, achVendID="NONE", fsSelection=0x01 if italic else 0x40)
    fb.font["head"].macStyle = 2 if italic else 0
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, features(letters, digraphs))
    fb.save(out); print(out, len(glyphs), "glyphs")

inter = sys.argv[1]
for name, table in (("Block Trainer", TRAINER), ("Block Full", FULL)):
    for it in (False, True):
        build(name, table, COMBOS, inter, name.replace(" ", "") + ("-Italic" if it else "") + ".ttf", it)
