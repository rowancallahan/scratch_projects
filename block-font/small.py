"""Redraws of symbols that clog when small: blur score against every other symbol, and trial fonts in small text.
Usage: python3 small.py Inter-Regular.otf outdir"""
import base64, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build as B
inter, out = sys.argv[1:]
O = {"ng": {"now": "00088088 8040", "1": "00088880 8040 .44", "2": "00088880 8040 .45"},   # hook of B + dot of C, two dot heights
     "oo": {"now": "0800303808 5850808858", "D": "0800808808 4840"},
     "ea": {"now": "003858 3058 5880 1383 0030", "1": "004880 0383 0080 0888", "2": "004880 0383 0080 2868"}}   # B + a third line on top, long or short
def picture(spec, k, blur):
    g = B.draw(spec, B.CELL, stroke=k); im = Image.new("L", (160, 180)); d = ImageDraw.Draw(im)
    for p in getattr(g, "geoms", [g]):
        for ring, fill in [(p.exterior, 255)] + [(r, 0) for r in p.interiors]: d.polygon([((x + 160) / 5, (B.TOP + 160 - y) / 5) for x, y in ring.coords], fill=fill)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), float) / 255
def nearest(sym, spec, thick, blur):
    a = picture(spec, thick, blur)
    ds = sorted((float(np.sqrt(((a - picture(v, B.THIN.get(k, B.STROKE), blur)) ** 2).sum())), k) for k, v in B.SHAPES.items() if k != sym and not (k == "oi" and spec == O["oo"]["D"]))
    return ds[0]
def typical(blur):
    return np.median([nearest(k, v, B.THIN.get(k, B.STROKE), blur)[0] for k, v in B.SHAPES.items()])
BL = (12, 18); T = {b: typical(b) for b in BL}
css = h = ""; keep, thin = dict(B.SHAPES), dict(B.THIN)
words = {"ng": "long song bringing strong things", "oo": "look too soon, a good book room", "ea": "each year read real bread, a sea"}
for sym, opts in O.items():
    h += f"<h2>{sym}</h2>"
    for name, spec in opts.items():
        B.SHAPES.clear(); B.SHAPES.update(keep); B.THIN.clear(); B.THIN.update(thin)
        if (sym, name) == ("oo", "D"): B.SHAPES["oi"] = B.SHAPES["ng"] + " .44"   # D is the shape of oi, which would be dropped; placeholder so the font still builds
        t = thin.get(sym, B.STROKE) if name == "now" else B.STROKE
        r = [nearest(sym, spec, t, b) for b in BL]; print(f"{sym} {name:4}" + "".join(f"  blur {b}: {100 * d / T[b]:4.0f} nearest {k}" for b, (d, k) in zip(BL, r)))
        B.SHAPES[sym] = spec; B.THIN[sym] = t; f = f"S{sym}{name}"; B.build(f, B.SHAPES, inter, f"{out}/{f}.ttf")
        css += f"@font-face{{font-family:{f};src:url(data:font/ttf;base64,{base64.b64encode(open(f'{out}/{f}.ttf','rb').read()).decode()})}}"
        w = words[sym]; h += f"<div class=c><b>{name}</b><span style='font:64px/1 {f}'>{sym}</span><span style='font:28px/1 {f}'>{w}</span><span style='font:14px/1 {f}'>{w}</span><span style='font:10px/1 {f}'>{w}</span></div>"
text = "Each morning a long line of people stood reading in the book room, looking for something good. The evening sea was cool and the moon hung low, bringing a strong breeze along the beach."
for name, n, e in (("now", "now", "now"), ("new 1", "1", "1"), ("new 2", "2", "2")):
    B.SHAPES.clear(); B.SHAPES.update(keep); B.THIN.clear(); B.THIN.update(thin); f = "All" + name.replace(" ", "")
    if n != "now":
        for sym, spec in (("ng", O["ng"][n]), ("oo", O["oo"]["D"]), ("ea", O["ea"][e]), ("oi", keep["ng"] + " .44")): B.SHAPES[sym] = spec; B.THIN[sym] = B.STROKE
    B.build(f, B.SHAPES, inter, f"{out}/{f}.ttf"); css += f"@font-face{{font-family:{f};src:url(data:font/ttf;base64,{base64.b64encode(open(f'{out}/{f}.ttf','rb').read()).decode()})}}"
    h += f"<h2>All together: {name}</h2><div class=c style='display:block'>" + "".join(f"<p style='font:{px}px/.8 {f};margin:8px 0;width:{px*38}px;max-width:100%'>{text}</p>" for px in (28, 16, 11)) + "</div>"
open(f"{out}/small.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1240px;background:#fff;color:#111;font:18px Inter}}h2{{font-size:20px;margin:14px 0 6px}}.c{{border:1px solid #bbb;padding:8px 14px;margin-bottom:6px;display:grid;grid-template-columns:50px 60px 560px 290px 1fr;align-items:center}}.c b{{color:#d10029}}</style>{h}")
