"""Scores symbols on measures from legibility research. Usage: python3 rules.py
pitch  = tightest spacing of parallel strokes in em (Majaj et al. 2002: small letters are read by their gross strokes)
cplx   = perimeter^2 / ink / 4 pi (Pelli et al. 2006: efficiency falls as this rises)
near   = difference from the most similar symbol after eye blur, 100 = median symbol"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build as B, spacing_sets as Q
def picture(spec, width, thick, blur=80):
    g = B.draw(spec, (B.SIDE, B.BOT, width - B.SIDE, B.TOP), stroke=thick); im = Image.new("L", (100, 80)); d = ImageDraw.Draw(im); ox = 500 - width / 2
    for p in getattr(g, "geoms", [g]):
        for ring, f in [(p.exterior, 255)] + [(r, 0) for r in p.interiors]: d.polygon([((x + ox) / 10, (B.TOP + 120 - y) / 10) for x, y in ring.coords], fill=f)
    return g, np.asarray(im.filter(ImageFilter.GaussianBlur(blur / 10)), float) / 255
def pitch(g, width):
    """Smallest centre-to-centre distance between neighbouring strokes met by horizontal or vertical slices (needs a slice that meets them over at least 60 units)."""
    from shapely.geometry import LineString
    best = 999
    for vertical in (0, 1):
        runs = {}
        for t in range(B.BOT + 20 if not vertical else B.SIDE + 10, (B.TOP if not vertical else width - B.SIDE) - 10, 20):
            cut = LineString([(0, t), (width, t)] if not vertical else [(t, B.BOT), (t, B.TOP)]).intersection(g)
            seg = sorted((c.bounds[vertical], c.bounds[vertical + 2]) for c in getattr(cut, "geoms", [cut]) if not c.is_empty and c.length < 170)
            for a, b in zip(seg, seg[1:]): k = round((sum(b) - sum(a)) / 2 / 20) * 20; runs[k] = runs.get(k, 0) + 1
        best = min([best] + [k for k, n in runs.items() if n >= 3])
    return best / 1000
def table(shapes, widths, thin):
    g, im = {}, {}
    for k, v in shapes.items(): g[k], im[k] = picture(v, widths.get(k, B.W), thin.get(k, B.STROKE))
    d = lambda a, b: float(np.sqrt(((im[a] - im[b]) ** 2).sum()))
    near = {k: min((d(k, j), j) for j in shapes if j != k) for k in shapes}; med = np.median([n for n, _ in near.values()])
    return {k: (pitch(g[k], widths.get(k, B.W)), g[k].length ** 2 / g[k].area / 12.566, 100 * near[k][0] / med, near[k][1]) for k in shapes}
if __name__ == "__main__":
    base, w = Q.shapes(), Q.widths(); t = table(base, w, Q.THIN)
    print("symbol pitch cplx near"); 
    for k, (p, c, n, j) in sorted(t.items(), key=lambda x: x[1][0]): print(f"{k:3} {p:.2f} {c:4.1f} {n:4.0f} {j}" + ("   <- strokes close" if p < .22 else "") + ("   <- complex" if c > 9 else "") + ("   <- lookalike" if n < 75 else ""))
    print("\ncandidates")
    for k, opts in Q.CAND.items():
        for spec in opts:
            s = dict(base); s[k] = spec; p, c, n, j = table(s, w, Q.THIN)[k]; print(f"{k:3} {spec:28} pitch {p:.2f} cplx {c:4.1f} near {n:4.0f} {j}")
