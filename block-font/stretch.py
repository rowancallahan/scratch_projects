"""Which letter proportions stay distinguishable when small, at the same space per letter?

Every shape uses the same page area per letter (cell width x line height). Glyphs are blurred to imitate small text,
then each pair is compared. Score = mean difference of the 20 most confusable pairs; higher is better.
This models blur only. It knows nothing about familiarity or reading speed."""
from itertools import combinations
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build as B
AREA, LINE_GAP, UNIT = 333 * 1100, 200, 10     # UNIT = font units per pixel
STROKES = (44, 56, 68, 80, 92)
HEIGHTS = [450, 550, 650, 750, 900, 1050, 1250]
BLURS = {"large text": 30, "medium": 55, "small text": 80}

def raster(spec, stroke, sigma):
    pad = 200
    img = Image.new("L", ((B.W + 2 * pad) // UNIT, (B.TOP - B.BOT + 2 * pad) // UNIT)); d = ImageDraw.Draw(img)
    f = lambda ring: [((x + pad) / UNIT, (B.TOP + pad - y) / UNIT) for x, y in ring.coords]
    g = B.strokes(spec, B.CELL, stroke, B.CORNER)
    for p in getattr(g, "geoms", [g]):
        d.polygon(f(p.exterior), fill=255)
        for hole in p.interiors: d.polygon(f(hole), fill=0)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(sigma / UNIT)), float) / 255

def score(width, height, stroke, sigma):
    B.set_shape(width, height)
    im = {k: raster(v, stroke * B.THIN.get(k, B.STROKE) / B.STROKE, sigma) for k, v in B.SHAPES.items()}
    d = sorted((np.sqrt(((im[a] - im[b]) ** 2).sum()), a + "/" + b) for a, b in combinations(im, 2))
    return np.mean([x for x, _ in d[:20]]), [n for _, n in d[:4]]
def table():
    rows = []
    for h in HEIGHTS:
        w = round(AREA / (h + LINE_GAP))
        best = {n: max((*score(w, h, s, b), s) for s in STROKES) for n, b in BLURS.items()}
        rows.append((h, w, best))
    return rows
if __name__ == "__main__":
    rows = table(); now = next(b for h, _, b in rows if h == 900)
    print("height width  h:w  | score relative to the current shape (stroke that worked best)")
    for h, w, b in rows:
        print(f"{h:5} {w:5} {h/(w-60):5.1f}  | " + "  ".join(f"{n} {100*v[0]/now[n][0]:4.0f} ({v[2]})" for n, v in b.items()))
    print("most confusable now:", now["small text"][1])
    # how much smaller could each shape be set and still match the current font at stroke 56?
    base = score(333, 900, 56, 55)[0]
    for h, w, s in [(900, 333, 72), (750, 386, 68), (650, 431, 68), (550, 488, 72)]:
        k = next(k for k in np.arange(1.2, .6, -.01).tolist() if k * score(w, h, s, 55 / k)[0] <= base)
        print(f"  {w}x{h} stroke {s}: matches the current font in {100 * (1 - k * k):.0f}% less page area")
    print("width only, same height 900 (uses more or less space):")
    for w in (270, 300, 333, 370, 410, 460):
        print(f"  width {w}: " + "  ".join(f"{n} {100*max(score(w, 900, s, b)[0] for s in STROKES)/now[n][0]:4.0f}" for n, b in BLURS.items()))
