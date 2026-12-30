"""Block letters on a tiny pixel grid: how few pixels keep every symbol different? Usage: python3 pixel.py"""
import re
from collections import defaultdict
from itertools import combinations
import build as B
def line(a, b):
    (x0, y0), (x1, y1) = a, b; n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return {(int(x0 + (x1 - x0) * i / n + .5), int(y0 + (y1 - y0) * i / n + .5)) for i in range(n + 1)}
def pixels(spec, w, h):
    """Set of filled pixels (x from left, y from bottom). Stroke ends are moved to the nearest pixel."""
    at = lambda p: (int(int(p[0]) * (w - 1) / 8 + .5), int(int(p[1]) * (h - 1) / 8 + .5)); out = set()
    for st in spec.split():
        pts = [at(p) for p in re.findall(r"\d\d", st)]; out |= {pts[0]}
        for a, b in zip(pts, pts[1:]): out |= line(a, b)
    return frozenset(out)
def clashes(shapes, w, h):
    seen = defaultdict(list)
    for k, v in shapes.items(): seen[pixels(v, w, h)].append(k)
    return [v for v in seen.values() if len(v) > 1]
def gaps_closed(spec, w, h):
    """Does a 3-stem symbol lose the white between its stems?"""
    p = pixels(spec, w, h); return any(all((x, y) in p for x in range(w)) and all((x, y + 1) in p for x in range(w)) for y in range(h - 1))
if __name__ == "__main__":
    for w, h in ((3, 5), (4, 4), (4, 5), (5, 5), (5, 6), (5, 7)):
        c = clashes(B.SHAPES, w, h); px = {k: pixels(v, w, h) for k, v in B.SHAPES.items()}
        near = sum(len(px[a] ^ px[b]) == 1 for a, b in combinations(px, 2)); fused = [k for k, v in B.SHAPES.items() if gaps_closed(v, w, h)]
        print(f"{w}x{h} ink, {(w+1)*(h+1):2} px a letter with 1 px gaps: 2^{w*h} patterns; same picture: {', '.join('='.join(x) for x in c) or 'none'}; one pixel apart: {near} pairs; stems fused: {' '.join(fused) or 'none'}")
