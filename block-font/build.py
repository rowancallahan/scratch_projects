"""Block alphabet: one sound per third-of-a-square cell, max 50 symbols. Usage: python3 build.py Inter-Regular.otf [capital mark] [outdir]"""
import re, sys
from math import cos, pi, sin
from multiprocessing import Pool
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.affinity import rotate, translate

# Strokes on a 0..8 grid: digit pairs are x,y (y up). Space = pen lift, "." = dot, "#" = filled shape.
SHARED = dict(c="88080080", h="0800 058580", i="4440 .47", l="080080", m="00088880 4840",
  n="00088880", o="0800808808", q="8088080484", r="000888", s="880804848000", t="0888 4840", u="08008088",
  v="084088", w="08008088 4840", x="0880 0088", y="080484 888000", j="88800003",
  # combined consonants, each one full-size letter hinting at both parts: th = t + h, ch = c around h, dot = h or nasal/hard ending
  th="0800 4840 8880 0484", sh="88058300 .71", ch="88080080 4843", ph="0008888404 .62", ng="00088880 8040 .44", ck="0800 880480 .74",
  # vowel pairs, still being chosen
  ee="0888 0484 0080", ea="004880 0383 0080 0888", ai="002850 8880", ay="080454 8820", au="08008088 0484",
  oo="0800808808 4840", oa="0800606808 0464 6080", ow="0800808808 4044", ou="08008088 0585 .42")
SHAPES = dict(SHARED, a="00088880 0484", b="0800808505", d="8880000585", e="88080080 0474",
  f="880800 0474", g="8808008084", k="0800 880480", p="0008888404", z="08880080")
def lines(spec):
    """Visual complexity: straight strokes plus dots."""
    return sum(1 if st[0] == "." else len(st) // 2 - 1 for st in spec.split())
LINES = range(2, 6)   # every symbol uses 2 to 5 lines (a closed o already takes 4)
# Drawn from the reader's own descriptions; they need a finer line to fit and may use more strokes.
THIN = {"oa": 64, "ea": 58}
for k, v in SHAPES.items(): assert k in THIN or lines(v) in LINES, (k, lines(v))
# added inside c and g when they sound like s and j
SOFT = {SHAPES["c"]: " 3553", SHAPES["g"]: " .45"}
# Punctuation: round, large and centred in the line. "@xyr" = disc of radius r*17, "#" = filled polygon.
# "~xyr" = comma with a curved tail, "^xyr" = the same turned upside down.
PUNCT = {".": "@445", ",": "~455", ":": "@454 @424", ";": "@464 ~434", "!": "#28685333 @414",
  "'": "~474", "’": "~474", "‘": "^464", '"': "~273 ~673", "”": "~273 ~673", "“": "^263 ^663", "•": "@447", "…": "@142 @442 @742"}
# Line-drawn symbols. Numbers are ordinary Times-style figures (Liberation Serif), a little taller, see build().
SYMBOLS = {"<": "860482", ">": "068402", "=": "0383 0585", "+": "0484 4246", "-": "2464", "–": "1474", "—": "0484", "_": "0080", "␣": "02008082",
  "≤": "870583 0282", "≥": "078503 0282", "≠": "0383 0585 2266", "→": "0484 568452", "⇒": "0363 0565 468442", "?": "06286886854443 .41", "/": "0088"}
DIGIT_HEIGHT = 600
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf"
# Private-use characters for the combined symbols, so Neovim can show one in a single cell.
# Append only: nvim/blockfont.lua and saved configs rely on the order. Capitals are at +0x40.
COMBO_ORDER = "th sh ch ph ng ck ee ea ai ay au oo oi oa ow ou".split()
RETIRED = {"oi"}   # rare, and its shape is now oo; its place in the order stays empty
COMBO_BASE = 0xE400
OPS = {"<=": "≤", ">=": "≥", "!=": "≠", "->": "→", "=>": "⇒"}
WIDE = {"<=": "672563 2262", ">=": "276523 2262", "!=": "2363 2565 3256", "->": "1474 567452", "=>": "1363 1565 567452"}   # two cells wide
COMBOS = [k for k in SHARED if len(k) == 2]
assert len(SHAPES) == 26 + len(COMBOS) and set(COMBO_ORDER) - RETIRED == set(COMBOS)
assert len(SHAPES) + 2 <= 50, "symbol budget"
norm = lambda spec: frozenset(min(st, "".join(re.findall("..", st)[::-1])) if st[0] != "." else st for st in spec.split())
seen = {}
# Opening shapes only; closing ones are mirrored. HEAVY = line thickness, so brackets stand out from letters.
BRACKET_SETS = {
  "A": {"(": "7836243270", "[": "78181070", "{": "78585524535070"},                        # classic, heavier line
  "B": {"(": "7836243270", "[": "78080070 3830", "{": "78585524535070 .14"},                # [ has a double wall, { has a dot
  "C": {"(": "#7816041270523456", "[": "#8808008081414787", "{": "#884835043340808161546787"},   # solid
  "D": {"(": "7857362523325170", "[": "#8808008081414787", "{": "#884835043340808161546787"}}   # round ( with solid [ and {
HEAVY = 112   # brackets are also taller and narrower than letters, so ( is not < and [ is not c
def brackets(name):
    mirror = lambda spec: " ".join((st[0] if st[0] in "#." else "") + "".join(str(8 - int(p[0])) + p[1] for p in re.findall(r"\d\d", st)) for st in spec.split())
    return {c: v for o, spec in BRACKET_SETS[name].items() for c, v in ((o, spec), (dict(zip("([{", ")]}"))[o], mirror(spec)))}
BRACKETS = brackets("A")
for table in (SHAPES, SYMBOLS):
    for letter, spec in table.items():
        assert seen.setdefault(norm(spec), letter) == letter, f"{letter} reuses the shape of {seen[norm(spec)]}"

VOWELS = [*"aeiouy", "ee", "ea", "ai", "ay", "au", "oo", "oa", "ow", "ou"]
def set_shape(width, height):
    """Cell size. Everything else, including line height, follows from it."""
    global W, SIDE, BOT, TOP, CELL
    W, SIDE, BOT, TOP = width, 30, 340 - height // 2, 340 + height // 2
    CELL = (SIDE, BOT, W - SIDE, TOP)
set_shape(488, 550)   # nearly square: clearest small text for its space in stretch.py, and the reader's pick
WIDTHS = {}   # symbols that get their own width; empty = strictly monospace. Experiments only, see spacing.py
STROKE = 72   # one thickness for every symbol
CORNER = 85   # corner radius; 0 = square
CORNERS = {}   # own radius for some shapes, by drawing; used by the open fonts

def fillet(pts, radius):
    """Round the right-angle corners of a polyline; diagonal joints stay sharp."""
    closed = pts[0] == pts[-1]
    ring = pts[:-1] if closed else pts
    out = []
    for k, p in enumerate(ring):
        if not closed and k in (0, len(ring) - 1): out.append(p); continue
        a, b = ring[k - 1], ring[(k + 1) % len(ring)]
        u, v = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
        lu, lv = (u[0]**2 + u[1]**2) ** .5, (v[0]**2 + v[1]**2) ** .5
        if abs(u[0] * v[0] + u[1] * v[1]) > 1e-6 * lu * lv: out.append(p); continue
        qu, qv = (min(radius, lu / 2), min(radius, lv / 2)) if radius > 100 else (min(radius, lu / 2, lv / 2),) * 2
        s, e = (p[0] + u[0] / lu * qu, p[1] + u[1] / lu * qu), (p[0] + v[0] / lv * qv, p[1] + v[1] / lv * qv)
        if radius > 100:   # true quarter circle or ellipse, for fully curved letters
            m = [s[i] + e[i] - p[i] for i in (0, 1)]
            out += [tuple(m[i] + (s[i] - m[i]) * cos(a) + (e[i] - m[i]) * sin(a) for i in (0, 1)) for a in [j / 9 * pi / 2 for j in range(10)]]; continue
        out += [tuple((1-t)**2 * s[i] + 2*t*(1-t) * p[i] + t*t * e[i] for i in (0, 1)) for t in [j / 7 for j in range(8)]]
    return out + [out[0]] if closed else out

def strokes(spec, rect, s, corner=0):
    x0, y0, x1, y1 = rect
    h = s / 2
    fx = lambda c, p=h: x0 + p + int(c) / 8 * (x1 - x0 - 2 * p)
    fy = lambda c, p=h: y0 + p + int(c) / 8 * (y1 - y0 - 2 * p)
    parts = []
    for st in spec.split():
        if st[0] == "#":
            parts.append(Polygon([(fx(st[k], 0), fy(st[k + 1], 0)) for k in range(1, len(st), 2)])); continue
        if st[0] in "~^":
            x, y, rad = fx(st[1], 0), fy(st[2], 0), int(st[3]) * 17
            path = [((1-t)**2 * .3 + 2*t*(1-t) * 1.15 - t*t * .75, -2*t*(1-t) * 1.1 - t*t * 2.5, .7 * (1-t) + .1) for t in [i / 12 for i in range(13)]]
            discs = [Point(px * rad, py * rad).buffer(pr * rad, 8) for px, py, pr in path]
            tail = unary_union([unary_union(p).convex_hull for p in zip(discs, discs[1:])] + [Point(0, 0).buffer(rad, 10)])
            if st[0] == "^": tail = rotate(tail, 180, origin=(0, 0))
            parts.append(translate(tail, x, y)); continue
        if st[0] == "@":
            parts.append(Point(fx(st[1], 0), fy(st[2], 0)).buffer(int(st[3]) * 17, 10)); continue
        if st[0] == ".":
            cx, cy, d = fx(st[1]), fy(st[2]), s * .8
            parts.append(box(cx - d, cy - d, cx + d, cy + d)); continue
        assert len(st) % 2 == 0 and len(st) >= 4, st
        pts = [(fx(st[k]), fy(st[k + 1])) for k in range(0, len(st), 2)]
        if corner: pts = fillet(pts, corner)
        shape = Polygon(pts).exterior if pts[0] == pts[-1] else LineString(pts)
        parts.append(shape.buffer(h, cap_style="square", join_style="mitre", mitre_limit=1.6))
    g = unary_union(parts).intersection(box(*rect))
    assert not g.is_empty and g.is_valid, spec
    return g

CAP = "side"   # an upright line left of a slightly narrower letter. Others: wedge (triangle below), line, zigzag, wave; see caps.py
def cap_mark():
    """Mark under a capital. It must not look like a stroke of the letter above it."""
    lo, hi = BOT - 98, BOT - 34
    if CAP == "line": return box(SIDE, BOT - 80, W - SIDE, BOT - 38)
    if CAP == "wedge": return Polygon([(W / 2 - 150, lo), (W / 2 + 150, lo), (W / 2 + 40, hi), (W / 2 - 40, hi)])
    if CAP == "block": return box(W / 2 - 95, lo, W / 2 + 95, hi)
    if CAP == "corner": return Polygon([(SIDE, lo), (SIDE + 230, lo), (SIDE, hi + 14)])
    n = {"zigzag": 6, "wave": 4}[CAP]; h = 17   # half strokes; an even number starts and ends low
    pts = [(SIDE + h + i / n * (W - 2 * SIDE - 2 * h), (hi - h - 4) if i % 2 else (lo + h + 4)) for i in range(n + 1)]
    return LineString(pts).buffer(h, cap_style="square", join_style="mitre", mitre_limit=1.6).intersection(box(SIDE, lo, W - SIDE, hi))

def draw(spec, rect, cap=False, italic=False, stroke=None):
    if cap and CAP == "side":
        x0, y0, x1, y1 = rect
        return draw(spec, (x0 + 92, y0, x1, y1), False, italic, stroke).union(box(x0 - 14, y0 - 60, x0 + 28, y1 + 60))
    g = strokes(spec, rect, stroke or STROKE, CORNERS.get(spec, CORNER))
    if cap: g = g.union(cap_mark())
    if italic: g = g.union(box(0, TOP + 38, W, TOP + 80))
    return g

def to_glyph(geom):
    pen = TTGlyphPen(None)
    for p in getattr(geom, "geoms", [geom]):
        p = orient(p, -1)
        for ring in [p.exterior, *p.interiors]:
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()
    return pen.glyph()

def features():
    names = [*SHAPES]
    def G(*bases, plain=False):
        """Glyph class: both cases of the given letters, plus silent/soft forms unless plain."""
        out = []
        for b in bases:
            for n in ("l_" + b, "u_" + b.upper()):
                out.append(n)
                if not plain and len(b) == 1: out.append(n + ".sil")
                if not plain and b in "cg": out.append(n + ".soft")
        return "[" + " ".join(out) + "]"
    single = [n for n in names if len(n) == 1]
    ANY, V, C = G(*names), G(*VOWELS), G(*[n for n in names if n not in VOWELS])
    P = lambda *b: G(*b, plain=True)
    f = ["languagesystem DFLT dflt; languagesystem latn dflt;"]
    sil = lambda bs: "[" + " ".join(x + ".sil" for x in P(*bs).strip("[]").split()) + "]"
    soft = lambda bs: "[" + " ".join(x + ".soft" for x in P(*bs).strip("[]").split()) + "]"
    f.append(f"lookup SIL {{ sub {P(*single)} by {sil(single)}; }} SIL;")
    f.append(f"lookup SOFT {{ sub {P('c','g')} by {soft('cg')}; }} SOFT;")
    lig = lambda d: (f"sub l_{d[0]} l_{d[1]} by l_{d}; sub u_{d[0].upper()} [l_{d[1]} u_{d[1].upper()}] by u_{d.upper()};")
    cons = [d for d in COMBOS if d not in VOWELS]
    vow = [d for d in COMBOS if d in VOWELS]
    f.append("lookup CLIG { " + " ".join(map(lig, cons)) + " } CLIG;")
    f.append("lookup VPAIR { " + " ".join(map(lig, vow)) + " } VPAIR;")
    f.append("lookup VLIG { " + " ".join(f"sub {P(d[0])}' lookup VPAIR {P(d[1])}';" for d in vow) + " } VLIG;")
    f.append("lookup UNNG { sub l_ng by l_n l_g; sub u_NG by u_N u_G; } UNNG;")
    order = ["CLIG", "VLIG"]
    def rule(target, action, back="", fwd="", start=False, end=False, unless=()):
        n = f"R{len(order)}"; order.append(n)
        t = f"{target}'"
        body = [f"ignore sub {u};" for u in unless]
        if start: body.append(f"ignore sub {ANY} {t} {fwd};")
        if end: body.append(f"ignore sub {back} {t} {fwd} {ANY};")
        body.append(f"sub {back} {t} lookup {action} {fwd};")
        f.append(f"lookup {n} {{ " + " ".join(body) + f" }} {n};")
    e, es, ed = P("e"), P("s"), P("d")
    for tail in (e, f"{e} {es}", f"{e} {ed}"):
        rule(P("ng"), "UNNG", fwd=tail, end=True)                # change, changes
    rule(P("c"), "SOFT", fwd=G("e", "i", "y", "ee", "ea"))       # city, face
    for tail in (e, f"{e} {es}", f"{e} {ed}"):
        rule(P("g"), "SOFT", back=ANY, fwd=tail, end=True)       # page
    hiss = G("s", "c", "z", "x", "g", "ch", "sh")
    real = [G(*[v for v in VOWELS if v != "y"]), f"{ANY} {G('y')}"]   # word-initial y (yes) is a consonant
    for k, v in [(k, v) for k in range(4) for v in real]:        # silent final e, es, ed
        back = " ".join([v] + [C] * k)
        rule(e, "SIL", back=back, end=True)
        rule(e, "SIL", back=back, fwd=es, end=True, unless=[f"{hiss} {e}' {es}"])
        rule(e, "SIL", back=back, fwd=ed, end=True, unless=[f"{G('t', 'd')} {e}' {ed}"])
    rule(P("k"), "SIL", fwd=G("n"), start=True)                  # know
    rule(P("w"), "SIL", fwd=G("r"), start=True)                  # write
    rule(P("w"), "SIL", fwd=f"{G('h')} {G('o')}", start=True)    # who, whole
    rule(P("h"), "SIL", back=G("w"), unless=[f"{'[l_w.sil u_W.sil]'} {P('h')}'"])   # what
    rule(P("h"), "SIL", back=G("g"))                             # night, ghost
    rule(P("g"), "SIL", back=V, fwd=G("h"))                      # night
    rule(P("b"), "SIL", back=G("m"), end=True)                   # climb
    rule(P("t"), "SIL", fwd=G("ch"), back=V)                     # watch
    rule(P("l"), "SIL", back=G("ou"), fwd=G("d"))                # would
    rule(P("l"), "SIL", back=G("a"), fwd=G("k"))                 # walk
    g = lambda c: ("p" if c in PUNCT else "d") + f"{ord(c):04X}"
    f.append("lookup OPS { " + " ".join(f"sub {g(o[0])} {g(o[1])} by {g(r)};" for o, r in OPS.items()) + " } OPS;"); order.append("OPS")
    f.append("feature ccmp { " + " ".join(f"lookup {n};" for n in order) + " } ccmp;")
    return "\n".join(f)

def code_features():
    """<= != -> and so on as ligatures that keep two full cells, the way terminals expect."""
    g = lambda c: ("p" if c in PUNCT else "d") + f"{ord(c):04X}"
    f = ["languagesystem DFLT dflt; languagesystem latn dflt;"]
    f += [f"lookup W{i} {{ sub {g(o[1])} by wide{i}; }} W{i};" for i, o in enumerate(OPS)]
    f.append("lookup SP { sub [" + " ".join(sorted({g(o[0]) for o in OPS})) + "] by spacer; } SP;")
    # leave longer runs such as <=> === --> alone
    f.append("feature calt {")
    marks = "[" + " ".join(g(c) for c in "<>=!-") + "]"
    for i, o in enumerate(OPS):
        a, b = map(g, o)
        f.append(f"lookup L{i} {{ ignore sub {marks} {a}' {b}; ignore sub {a}' {b} {marks}; sub {a}' lookup SP {b}' lookup W{i}; }} L{i};")
    return "\n".join(f + ["} calt;"])

def build(name, table, inter_path, out, italic=False, combos=True, bold=False):
    m = 1.35 if bold else 1
    style = "Bold" if bold else "Italic" if italic else "Regular"
    glyphs, metrics, cmap = {}, {}, {}
    def add(n, g, width=None):
        assert n not in glyphs, n
        glyphs[n], metrics[n] = g, width or W
    add(".notdef", to_glyph(box(*CELL).difference(box(80, BOT + 50, W - 80, TOP - 50))))
    for b, spec in table.items():
        own = WIDTHS.get(b, W); cell = (SIDE, BOT, own - SIDE, TOP)
        for up in (False, True):
            n = "u_" + b.upper() if up else "l_" + b
            add(n, to_glyph(draw(spec, cell, up, italic, THIN.get(b, STROKE) * m)), own)
            if len(b) == 2: cmap[COMBO_BASE + COMBO_ORDER.index(b) + 0x40 * up] = n
            if len(b) == 1:   # .sil marks silent letters for later use; drawn the same for now
                cmap[ord(b.upper() if up else b)] = n
                add(n + ".sil", to_glyph(draw(spec, cell, up, italic, STROKE * m)), own)
            if b in "cg": add(n + ".soft", to_glyph(draw(spec + SOFT[spec], cell, up, italic, STROKE * m)), own)
    for ch, spec in PUNCT.items():
        n = f"p{ord(ch):04X}"
        add(n, to_glyph(strokes(spec, CELL, 0))); cmap[ord(ch)] = n
    for ch, spec in BRACKETS.items():
        e = .12 if ch in "{}" else .26   # braces are wider, so their point shows and { is not [
        n = f"b{ord(ch):04X}"
        add(n, to_glyph(draw(spec, (W * e, BOT - 70, W * (1 - e), TOP + 70), stroke=HEAVY * m))); cmap[ord(ch)] = n
    for ch, spec in SYMBOLS.items():   # digits keep cut corners, letters are curved
        n = f"d{ord(ch):04X}"
        add(n, to_glyph(draw(spec, CELL, stroke=STROKE * m))); cmap[ord(ch)] = n
    if not combos:   # Block Code: operator ligatures drawn across both cells
        add("spacer", TTGlyphPen(None).glyph())
        for i, spec in enumerate(WIDE.values()): add(f"wide{i}", to_glyph(strokes(spec, (SIDE - W, BOT, W - SIDE, TOP), STROKE * m)))
    serif = TTFont(SERIF % ("Bold" if bold else "Regular")); ss, sb = serif.getGlyphSet(), serif.getBestCmap()
    for ch in "0123456789":   # same scale for all ten, so they line up
        g, up = sb[ord(ch)], serif["head"].unitsPerEm
        bp = BoundsPen(ss); ss[g].draw(bp); widest = .47 * up
        sy = DIGIT_HEIGHT / (.676 * up); sx = min(sy * 1.05, (W - 24) / widest)
        pen = TTGlyphPen(None)
        ss[g].draw(TransformPen(pen, (sx, 0, 0, sy, W / 2 - (bp.bounds[0] + bp.bounds[2]) / 2 * sx, (TOP + BOT) / 2 - .338 * up * sy)))
        add(f"n{ch}", pen.glyph()); cmap[ord(ch)] = f"n{ch}"
    # remaining symbols come from Inter (SIL OFL), fitted to the square
    src = TTFont(inter_path); gs, best = src.getGlyphSet(), src.getBestCmap()
    for cp in [*range(33, 127), *map(ord, "×÷°©®™€£¥§←→↑↓≤≥≠")]:
        if cp in cmap: continue
        bp = BoundsPen(gs); gs[best[cp]].draw(bp); x0, y0, x1, y1 = bp.bounds
        k = 700 / src["head"].unitsPerEm
        if y1 - y0 > .55 * src["head"].unitsPerEm: sy = (TOP - BOT) / (y1 - y0); dy = BOT - y0 * sy
        else: sy = k * 1.2; dy = (TOP + BOT) / 2 - (y0 + y1) / 2 * sy
        if chr(cp) in "`^*°™": dy = TOP - y1 * sy
        sx = min(sy, (W - 2 * SIDE) / (x1 - x0)); dx = W / 2 - (x0 + x1) / 2 * sx
        pen = TTGlyphPen(None)
        gs[best[cp]].draw(TransformPen(Cu2QuPen(pen, 1, reverse_direction=True), (sx, 0, 0, sy, dx, dy)))
        add(f"uni{cp:04X}", pen.glyph()); cmap[cp] = f"uni{cp:04X}"
    add("space", TTGlyphPen(None).glyph(), WIDTHS.get(" ")); cmap[32] = cmap[0xA0] = "space"
    assert all(c in cmap for c in range(32, 127))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (a, getattr(glyf[n], "xMin", 0)) for n, a in metrics.items()})
    fb.setupHorizontalHeader(ascent=TOP + 100, descent=BOT - 100)
    fb.setupNameTable(dict(familyName=name, styleName=style, uniqueFontIdentifier=f"{name}-{style}-1.5",
        fullName=f"{name} {style}", psName=name.replace(" ", "") + "-" + style, version="Version 1.5",
        licenseDescription="SIL Open Font License 1.1. Some symbols derived from Inter, (c) The Inter Project Authors. Numbers derived from Liberation Serif, (c) Google Corporation and Red Hat, Inc."))
    fb.setupOS2(sTypoAscender=TOP + 100, sTypoDescender=BOT - 100, sTypoLineGap=0, usWinAscent=TOP + 100, usWinDescent=100 - BOT,
                sxHeight=TOP, sCapHeight=TOP, achVendID="NONE", fsSelection=0x20 if bold else 0x01 if italic else 0x40, usWeightClass=700 if bold else 400)
    os2 = fb.font["OS/2"]; os2.panose.bFamilyType, os2.panose.bProportion = 2, 0 if WIDTHS else 9
    fb.font["head"].macStyle = 1 if bold else 2 if italic else 0
    fb.setupPost(isFixedPitch=0 if WIDTHS else 1)
    addOpenTypeFeaturesFromString(fb.font, features() if combos else code_features())
    os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    assert os2.ulCodePageRange1 & 1, "must register as Latin 1 (English)"
    fb.save(out); print(out, len(glyphs), "glyphs")

if __name__ == "__main__":
    jobs = []; CAP = sys.argv[2] if len(sys.argv) > 2 else CAP; to = sys.argv[3] + "/" if len(sys.argv) > 3 else ""
    # Block Code: one character = one cell, no combined symbols, for terminals and Vim
    for name, table in (("Block Practice", SHAPES), ("Block Code", SHAPES)):
        for it in (False, True):
            jobs.append((name, table, sys.argv[1], to + name.replace(" ", "") + ("-Italic" if it else "") + ".ttf", it, name != "Block Code"))
        jobs.append((name, table, sys.argv[1], to + name.replace(" ", "") + "-Bold.ttf", False, name != "Block Code", True))
    with Pool(4) as pool: pool.starmap(build, jobs)
