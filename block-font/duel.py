"""Builds letter-duel.html: same word twice, one symbol (or one style setting) different."""
import json, uharfbuzz as hb
from wordfreq import top_n_list
import build as B
T, F = B.TRAINER, B.FULL
# candidate shapes; index 0 is the current Trainer shape
CAND = {k: [T[k]] for k in T}
# Round 2. Settled in round 1 and no longer competing: b g k m p r th sh ai, narrow width, regular weight, soft corners.
EXTRA = dict(a=["004880", "00088880 0484", "088880000484"], d=["0008868200"], e=["048488080080"], f=["884840 1575"],
  h=["0800 8880 0484"], j=["88800003"], l=["383080"], n=["00088088"], s=["8808048000", "880804848000"], t=["383080 0686"],
  w=["0820466088"], y=["080484 888000"], z=["08880080 2464"], ch=["88080080 .54"], ee=["0282 0686"],
  ng=["00088088 .62", "00088880 4480"], ck=["0800 880480 .74", "0800 880480 0888"],
  oo=["0800808808 0484", "0888008008"], ea=["88080080 0474 .66"], ou=["08008088 .44"], ow=["0820466088 0888", "88800488"],
  ay=["084488 4440 2262"], oi=["00088400"], oa=["0800808808 0383"], au=["08008088 0484"])
# lost in round 1: shown in the "all options" panel for reference only
OLD = dict(d=["0888 4840 0080"], e=["880480 0484"], f=["0800 0484"], s=["88088000"], t=["4840 0686"], z=["088000"],
  ch=["080484 8880"], ng=["0008888040"], ck=["0800 2820 882480"])
seen = {}
for k in CAND:
    CAND[k] += EXTRA.get(k, [])
    for spec in CAND[k]:
        assert B.lines(spec) in B.LINES, (k, spec, B.lines(spec))
        assert seen.setdefault(B.norm(spec), k) == k, f"{k} candidate {spec} is also {seen[B.norm(spec)]}"

def path(spec, w=333, weight=1, corner=85):
    g = B.strokes(spec, (30, B.BOT, w - 30, B.TOP), B.STROKE * weight, corner)
    d = ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {790 - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
STYLES = {"WIDTH": [("narrow", dict(w=333)), ("medium", dict(w=420)), ("wide", dict(w=510))],
  "WEIGHT": [("regular", {}), ("light", dict(weight=.7)), ("bold", dict(weight=1.3))],
  "CORNERS": [("soft", dict(corner=85)), ("square", dict(corner=0)), ("round", dict(corner=170))]}
base = {k: path(v) for k, v in T.items()}
sil = {k: path(T[k]) for k in T if len(k) == 1}
soft = {k: path(T[k] + B.SOFT[T[k]]) for k in "cg"}
glyphs = {"n": base, "s": sil, "f": soft}
styled = {t: [{"w": o.get("w", 333), "n": {k: path(v, **o) for k, v in T.items()},
               "s": {k: path(T[k], **o) for k in sil}, "f": {k: path(T[k] + B.SOFT[T[k]], **o) for k in "cg"}} for _, o in opts]
          for t, opts in STYLES.items()}
font = hb.Font(hb.Face(hb.Blob.from_file_path("BlockTrainer.ttf")))
def tokens(w):
    b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(font, b); out = []
    for g in b.glyph_infos:
        n, _, v = font.glyph_to_string(g.codepoint)[2:].partition(".")
        out.append([n, {"": "n", "sil": "s", "soft": "f"}[v]])
    return out
SKIP = set("fuck fucking fucked shit bitch sex sexual sexy porn dick ass rape nude hitler nazi kill killed killing dead death murder".split())
words = {w: tokens(w) for w in top_n_list("en", 6000) if w.isascii() and w.isalpha() and 3 <= len(w) <= 8 and w not in SKIP}
use = {}
targets = [k for k in CAND if len(CAND[k]) > 1]
for k in targets:
    use[k] = [w for w, t in words.items() if [k, "n"] in t][:14]
    assert len(use[k]) >= 4, (k, use[k])
for s in ("WIDTH", "WEIGHT", "CORNERS"): use[s] = [w for w in words if len(w) > 4][:60]
freq = {k: sum(1 for w, t in list(words.items())[:1500] if [k, "n"] in t) for k in targets}
singles = sorted((k for k in targets if len(k) == 1), key=lambda k: -freq[k])
known = ["th", "sh", "ch", "ee", "ng", "ck", "ai"]   # already introduced in round 1
combos = ["oo", "ea", "ou", "ow", "ay", "oi", "oa", "au"]
assert set(known + combos) >= {k for k in targets if len(k) == 2}
for w in ("garden", "street", "window"): use["WEIGHT"].append(w) if w not in use["WEIGHT"] else None   # used by renders.js
data = dict(cand={k: [path(s) for s in CAND[k]] for k in targets}, spec={k: CAND[k] for k in targets}, glyphs=glyphs, styled=styled,
  names={k: [n for n, _ in v] for k, v in STYLES.items()}, use=use, tok={w: words[w] for k in use for w in use[k]},
  singles=singles, combos=combos, known=known, old={k: [path(s) for s in v] for k, v in OLD.items()})
html = open("duel_template.html").read(); assert html.count("__DATA__") == 1
open("letter-duel.html", "w").write(html.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print(len(targets), "symbols,", sum(map(len, CAND.values())), "shapes;", "pairs:", sum(len(CAND[k]) * (len(CAND[k]) - 1) // 2 for k in targets))
