"""Builds letter-duel.html: same word twice, one symbol (or one style setting) different."""
import json, uharfbuzz as hb
from wordfreq import top_n_list
import build as B
T, F = B.TRAINER, B.FULL
# candidate shapes; index 0 is the current Trainer shape
CAND = {k: [T[k]] + ([F[k]] if F[k] != T[k] else []) for k in T}
EXTRA = dict(a=["088880000484"], b=["0800808808 0484"], c=["8668280602206082"], d=["00086886826000"],
  e=["048488080080"], f=["884840 1575"], g=["840408888000"], h=["0800 8880 0484"], i=["4440 .47"], j=["88800003"],
  l=["383080"], m=["0008448880"], n=["00088088"], o=["200206286886826020", "4804408448"], p=["000868866404"],
  q=["8088080484"], r=["0800 056887", "0008888404 4480"], s=["88088000"], t=["383080 0686", "4840 0686"], u=["080220608288"],
  w=["0820466088"], y=["080484 888000"], z=["08880080 2464"],
  th=["0800 06868202", "200206286886826020 0484"], sh=["880804848000 .22", "88484000"], ch=["080484 8880", "88080080 4843"],
  ph=["4840 0686820206", "0008888404 .62"], ng=["0008888040"], ck=["0800 2820 882480"], ee=["88080080 0383 0585"],
  ea=["004888 484080 2484"], ai=["002850 8880"], oo=["0800303808 5850808858"], oi=["0800505808 8880"], ou=["0800808808 26226266"])
seen = {}
for k in CAND:
    CAND[k] += EXTRA.get(k, [])
    for spec in CAND[k] + ([F[k]] if k in F else []):
        assert seen.setdefault(B.norm(spec), k) == k, f"{k} candidate {spec} is also {seen[B.norm(spec)]}"

def path(spec, w=333, weight=1, corner=85, small=False, even=False):
    rect = (65, B.BOT, w - 65, 290) if small else (30, B.BOT, w - 30, B.TOP)
    area = (rect[2] - rect[0]) * (rect[3] - rect[1])
    c = corner * (.4 if small else 1)
    # balanced: stroke chosen per letter for equal blackness; even: one stroke for every letter
    options = [40 if small else 54] if even else range(36, 49, 3) if small else range(42, 73, 3)
    s = min(options, key=lambda s: abs(B.strokes(spec, rect, s, c).area / area - B.INK))
    g = B.strokes(spec, rect, s * weight, c)
    d = ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {790 - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
STYLES = {"WIDTH": [("narrow", dict(w=333)), ("medium", dict(w=420)), ("wide", dict(w=510))],
  "WEIGHT": [("regular", {}), ("light", dict(weight=.7)), ("bold", dict(weight=1.3))],
  "STROKE": [("balanced", {}), ("even", dict(even=True))],
  "CORNERS": [("soft", dict(corner=85)), ("square", dict(corner=0)), ("round", dict(corner=170))],
  "SILENT": [("small", {}), ("full size", {})]}
base = {k: path(v) for k, v in T.items()}
sil = {k: path(T[k], small=True) for k in T if len(k) == 1}
soft = {k: path(T[k] + B.SOFT[T[k]]) for k in "cg"}
glyphs = {"n": base, "s": sil, "f": soft}
styled = {t: [{"w": o.get("w", 333), "n": {k: path(v, **o) for k, v in T.items()},
               "s": {k: path(T[k], small=True, **o) for k in sil}, "f": {k: path(T[k] + B.SOFT[T[k]], **o) for k in "cg"}} for _, o in opts]
          for t, opts in STYLES.items() if t != "SILENT"}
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
use["SILENT"] = [w for w, t in words.items() if any(v == "s" for _, v in t)][:30]
for s in ("WIDTH", "WEIGHT", "CORNERS", "STROKE"): use[s] = [w for w in words if len(w) > 4][:60]
freq = {k: sum(1 for w, t in list(words.items())[:1500] if [k, "n"] in t) for k in targets}
singles = sorted((k for k in targets if len(k) == 1), key=lambda k: -freq[k])
combos = ["th", "sh", "ch", "ee", "oo", "ng", "ea", "ou", "ck", "ai", "oi", "ph"]
allcombos = combos + [k for k in T if len(k) == 2 and k not in combos]
assert set(combos) == {k for k in targets if len(k) == 2}
for w in ("garden", "street", "window"): use["WEIGHT"].append(w) if w not in use["WEIGHT"] else None   # used by renders.js
data = dict(cand={k: [path(s) for s in CAND[k]] for k in targets}, spec={k: CAND[k] for k in targets}, glyphs=glyphs, styled=styled,
  names={k: [n for n, _ in v] for k, v in STYLES.items()}, use=use, tok={w: words[w] for k in use for w in use[k]},
  singles=singles, combos=combos)
assert all(k in T for k in allcombos)
html = open("duel_template.html").read(); assert html.count("__DATA__") == 1
open("letter-duel.html", "w").write(html.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print(len(targets), "symbols,", sum(map(len, CAND.values())), "shapes;", "pairs:", sum(len(CAND[k]) * (len(CAND[k]) - 1) // 2 for k in targets))
