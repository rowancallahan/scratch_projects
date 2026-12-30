"""Round 3 of the letter duel: requested redraws, new combined symbols, and whole-word symbols. Writes letter-duel.html."""
import json, uharfbuzz as hb
from wordfreq import top_n_list
import build as B
T = B.SHAPES
B.set_shape(333, 900); B.STROKE = 56; B.THIN = {"oo": 36, "ea": 36, "oa": 50}   # round 3 was drawn at the earlier, taller size
T.update(ng="00088088 8040", oo="0800303808 5850808858", ea="003858 3058 5880 1383 0030")   # and with these shapes
# In the order they are introduced. THIN shapes need a finer line to fit; they and the word signs may exceed the line limit.
CAND = {
  "the": ["0800 4840 0484 4888 4080", "0888 4840 4484 4080"],
  "ng": ["00088088 .62", "00088088 8040", "0008888040 .44"],
  "er": ["88080080 404484", "8885 88080080 0444"],
  "and": ["8016386602204083", "88080080 0474 4840"],
  "oo": ["0800303808 5850808858", "0800808808 2622626626"],
  "wh": ["08008085 4540", "0800 058580 4540"],
  "ing": ["0004848040 .46", "00088880 4340 .46"],
  "ay": ["080454 8820", "0800 0464 8830", "080484 8880 4440"],
  "but": ["0888 0800808505", "0800808505 .42"],
  "or": ["8808004048", "0800606808 6588"],
  "ea": ["003858 3058 5880 0333 0030", "0038 305880 1363 2656 0030", "003888 383080 1484"],
  "ght": ["0888 4840 04008084", "0888 484000 .73"],
  "oa": ["0800606808 0464 6080", "0800606808 0363 6080"],
  "tion": ["0888 00058580 4548", "0888 00058580 .42"],
  "ll": ["0800 4840 4080", "080080 3834"]}
THIN = {("oo", 0): 36, ("oo", 1): 36, ("ea", 0): 36, ("ea", 1): 36, ("oa", 0): 50, ("oa", 1): 50}
REDRAW = {"ng", "oo", "ay", "ea", "oa"}
PHRASES = {"the": ["in the house", "the dog", "at the door", "over the hill", "the sun", "on the bus", "for the king", "to the park"],
  "and": ["cats and dogs", "up and down", "salt and lime", "red and blue", "you and me", "black and tan", "his and hers", "sun and rain"],
  "but": ["old but good", "small but fast", "but not me", "last but one", "but why", "slow but sure", "all but two", "but then"]}
seen = {B.norm(v): k for k, v in T.items() if k not in CAND}
for k, specs in CAND.items():
    for i, spec in enumerate(specs):
        assert (k, i) in THIN or k in PHRASES or B.lines(spec) in B.LINES, (k, spec, B.lines(spec))
        assert seen.setdefault(B.norm(spec), k) == k, f"{k} candidate {spec} is also {seen[B.norm(spec)]}"

def path(spec, stroke=B.STROKE):
    g, d = B.strokes(spec, B.CELL, stroke, B.CORNER), ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {790 - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
glyphs = {"n": {k: path(v, B.THIN.get(k, B.STROKE)) for k, v in T.items()}, "f": {k: path(T[k] + B.SOFT[T[k]]) for k in "cg"}}
font = hb.Font(hb.Face(hb.Blob.from_file_path("BlockPractice.ttf")))
def tokens(text, target):
    """Symbols the font draws for text, with the target's letters merged into one symbol."""
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font, b); out = []
    for g in b.glyph_infos:
        name = font.glyph_to_string(g.codepoint)
        if name == "space": out.append(["_", "n"]); continue
        n, _, v = name[2:].partition("."); out.append([n, "f" if v == "soft" else "n"])
    k = 0
    while k < len(out):
        for m in range(1, 5):
            whole = target not in PHRASES or ((k == 0 or out[k-1][0] == "_") and (k + m >= len(out) or out[k+m][0] == "_"))
            if "".join(n for n, _ in out[k:k+m]) == target and whole: out[k:k+m] = [[target, "n"]]; break
        k += 1
    return out
SKIP = set("fuck fucking fucked shit bitch sex sexual sexy porn dick ass rape nude hitler nazi kill killed killing killer dead death murder".split())
words = [w for w in top_n_list("en", 6000) if w.isascii() and w.isalpha() and 3 <= len(w) <= 8 and w not in SKIP]
tok = {}
for k in CAND:
    tok[k] = {w: t for w in PHRASES.get(k, words) if [k, "n"] in (t := tokens(w, k))}
    tok[k] = dict(list(tok[k].items())[:14]); assert len(tok[k]) >= 8, (k, list(tok[k]))
data = dict(cand={k: [path(s, THIN.get((k, i), B.STROKE)) for i, s in enumerate(v)] for k, v in CAND.items()}, spec=CAND, names={}, glyphs=glyphs,
  tok=tok, redraw=sorted(REDRAW), signs=sorted(PHRASES))
html = open("duel_template.html").read(); assert html.count("__DATA__") == 1
open("letter-duel.html", "w").write(html.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print(len(CAND), "symbols,", sum(map(len, CAND.values())), "shapes")
