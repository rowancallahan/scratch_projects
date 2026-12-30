"""Curved and three-colour versions of the open shapes. Usage: python3 color.py Inter-Regular.otf fontdir sheetdir
Colours are given out so that symbols that look alike after blur get different colours, as in the Tricolor smartfont (Bragg et al. 2016)."""
import base64, html, random, sys
from itertools import combinations
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from PIL import ImageFilter, Image
import build as B, spacing_sets as Q, rules as R
inter, to, out = sys.argv[1:]
S, W = Q.shapes(), Q.widths(); K = list(S)
LIGHT, DARK = ["#111111", "#d1002c", "#0062d6"], ["#f2f2f2", "#ffb02e", "#4fc3ff"]
def pics(corners): B.CORNERS.clear(); B.CORNERS.update(corners); return {k: R.picture(v, W[k], Q.THIN.get(k, B.STROKE))[1] for k, v in S.items()}
def dist(im): return {(a, b): float(np.sqrt(((im[a] - im[b]) ** 2).sum())) for a, b in combinations(K, 2)}
flat, curved = dist(pics({})), dist(pics(Q.corners())); hard = lambda d: np.mean(sorted(d.values())[:20])
print(f"20 hardest pairs after blur: square corners 100, curved + sharp {100 * hard(curved) / hard(flat):.0f}; hardest now", " ".join("/".join(p) for p in sorted(curved, key=curved.get)[:6]))
def assign(d):
    """Local search: cheapest colouring, where a pair of the same colour costs 1 / distance^3. At most 15 symbols per colour."""
    best = None
    for seed in range(20):
        rnd = random.Random(seed); c = {k: i % 3 for i, k in enumerate(rnd.sample(K, len(K)))}; w = {p: d[p] ** -3 for p in d}
        pull = {k: {} for k in K}
        for (a, b), x in w.items(): pull[a][b] = pull[b][a] = x
        cost = lambda k, col: sum(x for j, x in pull[k].items() if c[j] == col)
        moved = True
        while moved:
            moved = False
            for a, b in combinations(K, 2):   # swap colours of two symbols
                if c[a] != c[b]:
                    x = pull[a][b]; gain = cost(a, c[a]) + cost(b, c[b]) - (cost(a, c[b]) - x) - (cost(b, c[a]) - x)
                    if gain > 1e-12: c[a], c[b] = c[b], c[a]; moved = True
        total = sum(x for p, x in w.items() if c[p[0]] == c[p[1]])
        if best is None or total < best[0]: best = (total, dict(c))
    return best[1]
C = assign(curved); same = {p: x for p, x in curved.items() if C[p[0]] == C[p[1]]}
print(f"hardest pairs that still share a colour: {100 * hard(same) / hard(flat):.0f}", " ".join("/".join(p) for p in sorted(same, key=same.get)[:6]))
for i, n in enumerate(("black", "red", "blue")): print(n, " ".join(k for k in K if C[k] == i))
B.THIN.clear(); B.THIN.update(Q.THIN); B.WIDTHS = W; B.CORNERS.clear(); B.CORNERS.update(Q.corners()); css = ""
soft = {S["c"]: " 3553", S["g"]: " .46"}; B.SOFT.clear(); B.SOFT.update(soft)
for sp, x in soft.items(): B.CORNERS[sp + x] = B.CORNERS[sp]
def face(name, path): return f"@font-face{{font-family:'{name}';src:url(data:font/ttf;base64,{base64.b64encode(open(path,'rb').read()).decode()})}}"
B.build("Block Curve", S, inter, f"{to}/BlockCurve.ttf"); css += face("Block Curve", f"{to}/BlockCurve.ttf") + face("Block Open", f"{to}/BlockOpen.ttf")
rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)
for name, pal in (("Block Color", LIGHT), ("Block Color Dark", DARK)):
    path = f"{to}/{name.replace(' ', '')}.ttf"; B.build(name, S, inter, path); f = TTFont(path); layers = {}
    for g in f.getGlyphOrder():
        if g[:2] in ("l_", "u_"): k = g[2:].split(".")[0].lower(); layers[g] = [(g, C[k])]
    f["COLR"] = buildCOLR(layers, version=0); f["CPAL"] = buildCPAL([[rgb(h) for h in pal]]); f.save(path); css += face(name, path)
T = "The weather in the north was warm that week, and each evening the water turned the same yellow as the letters on the old theatre wall. We thought about swimming, but the current was too strong. My mother would rather watch from the window because she could see the whole beach."
def tiles(t):   # letter on a pale tile: a bigger area of colour, so it survives more blur
    i, o = 0, ""; pale = ["#e4e4e4", "#ffc9c4", "#bcdcff"]
    while i < len(t):
        k = t[i:i + 2].lower() if t[i:i + 2].lower() in S and len(t[i:i + 2]) == 2 else t[i].lower()
        o += f"<span style='background:{pale[C[k]]}'>{t[i:i + len(k)]}</span>" if k in S else html.escape(t[i]); i += len(k)
    return o
rows = [("Block Open (square corners)", "Block Open", T, ""), ("Curved", "Block Curve", T, ""), ("Curved, three colours", "Block Color", T, ""), ("Curved, coloured tiles", "Block Curve", tiles(T), ""), ("Three colours on dark", "Block Color Dark", T, "background:#14151a;color:#f2f2f2")]
h = ""
for n, fam, t, st in rows:
    h += f"<div class=c style='{st}'><b>{n}</b><div class=g>" + "".join(f"<p style=\"font:{px}px/.85 '{fam}';width:{px*35}px;{fx}\">{t}</p>" for px, fx in ((20, ""), (12, ""), (12, "filter:blur(.9px)"))) + "</div></div>"
open(f"{out}/color.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1640px;background:#fff;color:#111;font:16px Inter}}p{{margin:6px 0}}.g{{display:flex;gap:22px}}.c{{border:1px solid #bbb;padding:10px 14px;margin-bottom:10px}}.c b{{color:#d10029}}</style>{h}")
