"""Trial fonts with more open shapes, variable widths and different letter spacing, compared through a blurry eye at equal space.
Usage: python3 spacing.py Inter-Regular.otf outdir"""
import base64, sys
from itertools import combinations
import numpy as np, uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import build as B
inter, out = sys.argv[1:3]
OPEN = {"w": "08008088 4044", "m": "00088880 4844", "th": "0888 2820 248480", "ea": "0888 8880 0484 0080", "oo": "0800808808 0484"}   # fewer lines side by side
def widths(three, two, scale=0, space=380):
    """Width by number of upright strokes, as in ordinary fonts. scale = extra space between all letters."""
    w = {k: two for k in B.SHAPES}; w.update({k: three for k in ("m", "w", "th", "oo", "ow")}); w.update(ea=two + 40, i=250, l=two - 60, r=two - 60, j=two - 50, t=two)
    w[" "] = space; return w
V = {"now": ({}, {}, 30), "mono, open shapes": (OPEN, {}, 30), "variable": ({}, widths(600, 470), 30), "variable, tight": ({}, widths(570, 440), 18),
     "variable, loose": ({}, widths(630, 510), 48), "variable, open shapes": ({k: OPEN[k] for k in ("w", "th", "ea")}, widths(560, 460) | {"th": 460}, 30)}
base_shapes, thin = dict(B.SHAPES), dict(B.THIN)
T = "The weather in the north was warm that week, and with each evening the water in the small harbour turned the same yellow as the letters on the old theatre wall. We thought about swimming, but the tide ran fast there. My mother would rather read in the window, moving her chair whenever the shadow reached her feet."
def make(name):
    shapes, w, side = V[name]; B.SHAPES.clear(); B.SHAPES.update(base_shapes | shapes); B.THIN.clear(); B.THIN.update({k: v for k, v in thin.items() if k not in shapes})
    B.WIDTHS, B.SIDE = w, side; B.CELL = (side, B.BOT, B.W - side, B.TOP)
    f = "V" + "".join(c for c in name if c.isalpha()); B.build(f, B.SHAPES, inter, f"{out}/{f}.ttf"); return f
def advance(path):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(path))); b = hb.Buffer(); b.add_str(T); b.guess_segment_properties(); hb.shape(f, b); return sum(p.x_advance for p in b.glyph_positions) / f.face.upem / len(T)
EM = 120; KEYS = [chr(c) for c in range(97, 123)] + [k for k in B.COMBO_ORDER if k in B.SHAPES]
def clarity(path, size, sigma, probe=("w", "th", "ea", "m", "oo")):
    """Mean difference of the 20 most confusable pairs between two n's, for text of `size` css px seen with an eye blur of sigma css px."""
    font = ImageFont.truetype(path, EM); n = font.getlength("n"); im = {}
    for k in KEYS:
        c = k if len(k) == 1 else chr(B.COMBO_BASE + B.COMBO_ORDER.index(k)); w = font.getlength(c); g = Image.new("L", (300, 200))
        ImageDraw.Draw(g).text((150 - w / 2 - n, 130), "n" + c + "n", font=font, fill=255, anchor="ls")
        im[k] = np.asarray(g.filter(ImageFilter.GaussianBlur(float(sigma / size * EM))), float)[:, 110:190] / 255
    d = sorted((size / EM * float(np.sqrt(((im[a] - im[b]) ** 2).sum())), a + "/" + b) for a, b in combinations(im, 2))
    near = {k: next(x for x, p in d if k in p.split("/")) for k in probe}
    return np.mean([x for x, _ in d[:20]]), near, [p for _, p in d[:4]]
if __name__ == "__main__":
    css = h = ""; rows = {}
    for name in V:
        f = make(name); p = f"{out}/{f}.ttf"; rows[name] = (f, p, advance(p)); css += f"@font-face{{font-family:{f};src:url(data:font/ttf;base64,{base64.b64encode(open(p,'rb').read()).decode()})}}"
    a0 = rows["now"][2]
    print("same page space; eye blur 0.75 css px (about 1 arcminute at 50 cm on a MacBook). Score 100 = now")
    for px in (14, 10):
        ref, nref, _ = clarity(rows["now"][1], px, .75)
        for name, (f, p, adv) in rows.items():
            s = px * (a0 / adv) ** .5; c, near, worst = clarity(p, s, .75)
            print(f"{px}px {name:24} size {s:5.1f} score {100*c/ref:4.0f}  " + " ".join(f"{k} {100*near[k]/nref[k]:.0f}" for k in near) + f"   hardest {' '.join(worst)}")
    for name, (f, p, adv) in rows.items():
        k = (a0 / adv) ** .5; h += f"<div class=c><b>{name}</b><div class=g>" + "".join(f"<p style='font:{px*k:.2f}px/.8 {f};width:{px*34}px'>{T}</p>" for px in (22, 13, 9)) + "</div></div>"
    open(f"{out}/spacing.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1240px;background:#fff;color:#111;font:16px Inter}}p{{margin:6px 0}}.g{{display:flex;gap:18px}}.c{{border:1px solid #bbb;padding:8px 14px;margin-bottom:10px}}.c b{{color:#d10029}}</style>{h}")
