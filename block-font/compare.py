"""How much page area does each font need to be equally clear when small?

Each letter is drawn between two n's at its real spacing (so crowding counts), blurred like small print, and compared with
every other letter. Clarity = mean difference of the 20 most confusable pairs. The font is then resized until its clarity
matches Times at normal size; the area per letter at that size is the result. A model of blur only, not of reading speed.
Usage: python3 compare.py name=font.ttf:line_height ..."""
import string, sys
from itertools import combinations
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FREQ = dict(zip("etaoinshrdlucmfwypvbgkjqxz", [12.7, 9.1, 8.2, 7.5, 7, 6.7, 6.3, 6.1, 6, 4.3, 4, 2.8, 2.8, 2.4, 2.2, 2.4, 2, 1.9, 1, 1.5, 2, .8, .15, .1, .15, .07]))
EM, BLUR = 100, 7.0   # pixels per em; blur for Times at normal reading size
def measure(path, line):
    font = ImageFont.truetype(path, EM); n = font.getlength("n"); W = 260; H = 200
    half = max(font.getlength(c) for c in FREQ) / 2
    raw = {}
    for c in string.ascii_lowercase:
        im = Image.new("L", (W, H)); w = font.getlength(c)
        ImageDraw.Draw(im).text((W / 2 - w / 2 - n, 140), "n" + c + "n", font=font, fill=255, anchor="ls"); raw[c] = im
    def clarity(size):   # shrinking the font = blurring it more, then scaling the difference back
        x = {c: np.asarray(im.filter(ImageFilter.GaussianBlur(float(BLUR / size))), float)[:, int(W / 2 - half):int(W / 2 + half)] / 255 for c, im in raw.items()}
        return size * np.mean(sorted(float(np.sqrt(((x[a] - x[b]) ** 2).sum())) for a, b in combinations(x, 2))[:20])
    width = sum(font.getlength(c) * f for c, f in FREQ.items()) / sum(FREQ.values()) / EM
    return clarity, width * line
if __name__ == "__main__":
    fonts = [(a.split("=")[0], *a.split("=")[1].rsplit(":", 1)) for a in sys.argv[1:]]
    m = {n: measure(p, float(l)) for n, p, l in fonts}
    target = m[fonts[0][0]][0](1.0); base = m[fonts[0][0]][1]
    print(f"{'font':26} same size: clarity, area | same clarity: size, area (100 = {fonts[0][0]})")
    for n, (clarity, area) in m.items():
        lo, hi = .3, 3.0
        for _ in range(14):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if clarity(mid) < target else (lo, mid)
        print(f"{n:26} {100*clarity(1.0)/target:8.0f} {100*area/base:8.0f}     | {hi:8.2f} {100*hi*hi*area/base:6.0f}")
