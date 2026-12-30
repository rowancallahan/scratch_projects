"""Does Block's space saving survive different assumptions? Usage: python3 robust.py fontdir"""
import sys
from itertools import combinations
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from compare import FREQ, EM
L, N = "/usr/share/fonts/truetype/liberation/", sys.argv[1]
#            file, normal line, tight line, capitals?
F = {"Times": (L + "LiberationSerif-Regular.ttf", 1.15, 1.0, False), "Times in CAPITALS": (L + "LiberationSerif-Regular.ttf", .87, .76, True),
     "Narrow sans": (N + "/roboto-condensed-latin-500-normal.ttf", 1.15, 1.0, False), "Narrow sans in CAPITALS": (N + "/roboto-condensed-latin-500-normal.ttf", .92, .81, True),
     "Block": ("BlockPractice.ttf", .75, .65, False)}
imgs, width = {}, {}
for k, (p, *_, caps) in F.items():
    f = ImageFont.truetype(p, EM); t = str.upper if caps else str; n = f.getlength(t("n")); half = max(f.getlength(t(c)) for c in FREQ) / 2
    imgs[k] = []
    for c in FREQ:
        im = Image.new("L", (280, 200)); ImageDraw.Draw(im).text((140 - f.getlength(t(c)) / 2 - n, 140), t("n" + c + "n"), font=f, fill=255, anchor="ls"); imgs[k].append((im, int(140 - half), int(140 + half)))
    width[k] = sum(f.getlength(t(c)) * w for c, w in FREQ.items()) / sum(FREQ.values()) / EM
def clarity(k, size, blur, worst):
    x = [np.asarray(im.filter(ImageFilter.GaussianBlur(float(blur / size))), float)[:, a:b] / 255 for im, a, b in imgs[k]]
    return size * np.mean(sorted(float(np.sqrt(((a - b) ** 2).sum())) for a, b in combinations(x, 2))[:worst])
def space(k, blur, worst, tight):
    target = clarity("Times", 1.0, blur, worst); lo, hi = .3, 3.0
    for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if clarity(k, mid, blur, worst) < target else (lo, mid)
    return hi * hi * width[k] * F[k][2 if tight else 1]
print(f"{'space needed, Times = 100':34}" + "".join(f"{k:>25}" for k in list(F)[1:]))
for blur, bn in ((4, "large text"), (7, "normal text"), (10, "small text")):
    for worst, wn in ((20, "hardest pairs"), (325, "all pairs")):
        for tight in (False, True):
            t = space("Times", blur, worst, tight)
            print(f"{bn}, {wn}{', tight lines' if tight else '':14}"[:34].ljust(34) + "".join(f"{100 * space(k, blur, worst, tight) / t:25.0f}" for k in list(F)[1:]))
