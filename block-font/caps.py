"""Ways to mark a capital, in real text. Usage: python3 caps.py Inter-Regular.otf outdir"""
import base64, sys
import build as B
inter, out = sys.argv[1:]; css = h = ""
def ink(k): return B.draw(B.SHAPES[k], B.CELL, stroke=B.THIN.get(k, B.STROKE)).area
mean = sum(map(ink, B.SHAPES)) / len(B.SHAPES)
for t in (72, 64, 58, 52): B.THIN["ea"] = t; print("ea stroke", t, "ink vs average symbol", round(ink("ea") / mean, 2))
B.THIN["ea"] = 58
text = "Each Tuesday Ian and Anna left London. I met Dr. Olsen in Oslo; She read The Iliad. class UserError(ValueError): Path = path"
plain = B.draw
def side(spec, rect, cap=False, italic=False, stroke=None):
    """Capital = upright line on the left. The letter is made narrower to leave room for it."""
    if not cap: return plain(spec, rect, cap, italic, stroke)
    x0, y0, x1, y1 = rect
    return plain(spec, (x0 + 92, y0, x1, y1), False, italic, stroke).union(B.box(x0 - 14, y0 - 60, x0 + 28, y1 + 60))
for k in ("zigzag", "wedge", "side"):
    B.draw = side if k == "side" else plain
    B.CAP = k; f = f"Cap{k}"; B.build(f, B.SHAPES, inter, f"{out}/{f}.ttf")
    css += f"@font-face{{font-family:{f};src:url(data:font/ttf;base64,{base64.b64encode(open(f'{out}/{f}.ttf','rb').read()).decode()})}}"
    h += f"<div class=c><b>{k}</b><p style='font:76px/1 {f}'>A E I L O S T Ea Th</p>" + "".join(f"<p style='font:{px}px/.85 {f};width:{px*44}px;max-width:100%'>{text}</p>" for px in (28, 16, 11)) + "</div>"
open(f"{out}/caps.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1240px;background:#fff;color:#111;font:18px Inter}}p{{margin:12px 0}}.c{{border:1px solid #bbb;padding:10px 14px;margin-bottom:10px}}.c b{{color:#d10029}}</style>{h}")
