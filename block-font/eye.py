"""What a slightly blurry eye sees: normal fonts and Block variants at the same page space, plus pixel versions and doubled letters.
Run spacing.py first. Usage: python3 eye.py fontdir outdir"""
import sys
sys.argv = [sys.argv[0], "/usr/share/fonts/opentype/inter/Inter-Regular.otf"] + sys.argv[1:]
N, out = sys.argv.pop(2), sys.argv[2]
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import build as B, pixel, spacing as Z
SER = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"; UI = ImageFont.truetype(B.SERIF.replace("Serif-%s", "Sans-Bold"), 22)
F = [("Times", SER, 1.15), ("Narrow sans", N + "/roboto-condensed-latin-500-normal.ttf", 1.15), ("Block now", f"{out}/Vnow.ttf", .75),
     ("Block variable, tight", f"{out}/Vvariabletight.ttf", .75), ("Block mono, open shapes", f"{out}/Vmonoopenshapes.ttf", .75), ("Block variable, open shapes", f"{out}/Vvariableopenshapes.ttf", .75)]
ALL = Z.KEYS; LET = ALL[:26]
def size(path, line, times_px): return times_px * (Z.advance(SER) * 1.15 / (Z.advance(path) * line)) ** .5
print("score at the same page space, Times = 100, 26 single letters only | with combos as well")
for t in (14, 10, 8):
    for sigma in (.5, .75, 1.1):
        r = []
        for n, p, l in F:
            Z.KEYS = LET; c = Z.clarity(p, size(p, l, t), sigma, probe=())[0]
            Z.KEYS = ALL if "Block" in n else LET; r.append((c, Z.clarity(p, size(p, l, t), sigma, probe=())[0]))
        print(f"Times {t:2}px, eye blur {sigma}: " + "  ".join(f"{n} {100*a/r[0][0]:.0f}|{100*b/r[0][0]:.0f}" for (n, _, _), (a, b) in zip(F, r)))
def to_px(t):   # letters -> font characters, combos as private-use characters, same rules as the font for this text
    i, o = 0, ""
    while i < len(t):
        k = t[i:i+2].lower(); ok = k in B.COMBO_ORDER and k in B.SHAPES
        o += chr(B.COMBO_BASE + B.COMBO_ORDER.index(k)) if ok else t[i].lower(); i += 2 if ok else 1
    return o
SC = 5; text = "the weather in the north was warm that week and with each evening the water in the small harbour turned the same yellow"
def para(path, line, px, sigma, wide=230):
    f = ImageFont.truetype(path, px * SC); t = to_px(text) if "/V" in path else text; im = Image.new("L", (wide * SC, 62 * SC), 255); d = ImageDraw.Draw(im); x = y = 0
    for w in t.split(" "):
        if x + f.getlength(w) > wide * SC: x = 0; y += px * line * SC
        d.text((x, y + px * SC * .85), w, font=f, fill=0, anchor="ls"); x += f.getlength(w + " ")
    return im.filter(ImageFilter.GaussianBlur(sigma * SC)) if sigma else im
W = 230 * SC; sheet = Image.new("L", (2 * W + 60, len(F) * 350 + 40), 255); d = ImageDraw.Draw(sheet)
for i, (n, p, l) in enumerate(F):
    y = 10 + i * 350; px = size(p, l, 10); d.text((10, y), n + f"  ({px:.1f} px)", font=UI, fill=0)
    sheet.paste(para(p, l, px, 0), (10, y + 32)); sheet.paste(para(p, l, px, .75), (W + 50, y + 32))
sheet.save(f"{out}/eye.png")
# pixel versions, drawn large and at real size
rows = [(4, 5), (5, 5), (5, 7)]; words = "the weather was warm each week and mother would sit in the window"
P = Image.new("L", (1800, 640), 255); d = ImageDraw.Draw(P); y = 10
def pix(w, h, z, x0, y0):
    x = x0
    for word in words.split():
        t, i, ks = word, 0, []
        while i < len(t): k = t[i:i+2] if t[i:i+2] in B.SHAPES else t[i]; ks.append(k); i += len(k)
        if x + len(ks) * (w + 1) * z > x0 + 1250 and z > 2: x = x0; y0 += (h + 2) * z
        for k in ks:
            for a, b in pixel.pixels(B.SHAPES[k], w, h): d.rectangle([x + a * z, y0 + (h - 1 - b) * z, x + a * z + z - 1, y0 + (h - 1 - b) * z + z - 1], fill=0)
            x += (w + 1) * z
        x += (w - 1) * z
    return y0 + (h + 2) * z
B.SHAPES.update({"th": Z.OPEN["th"]})
for w, h in rows: d.text((10, y), f"{w} x {h} pixels", font=UI, fill=0); e = pix(w, h, 7, 10, y + 34); pix(w, h, 2, 1300, y + 34); y = e + 24
P.crop((0, 0, 1800, y)).save(f"{out}/pixel.png")
