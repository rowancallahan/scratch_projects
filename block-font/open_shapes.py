"""Builds the open-shape fonts (Block Open: variable width, Block Open Mono) and a before/after sheet. Usage: python3 open.py Inter-Regular.otf fontdir sheetdir"""
import base64, sys
import build as B, spacing_sets as Q
inter, to, out = sys.argv[1:]
old, new = dict(B.SHAPES), Q.shapes(); seen = {}
for k, v in new.items(): assert seen.setdefault(B.norm(v), k) == k, (k, seen[B.norm(v)])
css = h = ""
def font(name, shapes, widths, path):
    global css
    soft = {shapes["c"]: " 3553", shapes["g"]: " .46" if shapes["g"] != old["g"] else " .45"}; B.SOFT.clear(); B.SOFT.update(soft)
    if shapes is new: B.THIN.clear(); B.THIN.update(Q.THIN)
    B.WIDTHS = widths; B.build(name, shapes, inter, path); css += f"@font-face{{font-family:'{name}';src:url(data:font/ttf;base64,{base64.b64encode(open(path,'rb').read()).decode()})}}"
F = [("Block 1.5", old, {}, f"{out}/B15.ttf"), ("Block Open Mono", new, {}, f"{to}/BlockOpenMono.ttf"), ("Block Open", new, Q.widths(), f"{to}/BlockOpen.ttf")]
for f in F: font(*f)
changed = [k for k in new if new[k] != old[k]]
h += "<div class=c><b>Changed symbols</b> (above: 1.5, below: open)<div class=r>" + "".join(f"<div>{k}<p style=\"font:58px/1 'Block 1.5'\">{k}</p><p style=\"font:58px/1 'Block Open'\">{k}</p></div>" for k in changed) + "</div></div>"
T = "The weather in the north was warm that week, and each evening the water turned the same yellow as the letters on the old theatre wall. We thought about swimming, but the current was too strong. My mother would rather watch from the window because she could see the whole beach."
from spacing_adv import advance
a0 = advance(F[0][3], T)
for name, _, _, p in F:
    k = (a0 / advance(p, T)) ** .5
    h += f"<div class=c><b>{name}</b><div class=g>" + "".join(f"<p style=\"font:{px*k:.2f}px/.8 '{name}';width:{px*36}px;{fx}\">{T}</p>" for px, fx in ((19, ""), (12, ""), (12, "filter:blur(.75px)"))) + "</div></div>"
open(f"{out}/open.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1640px;background:#fff;color:#111;font:16px Inter}}p{{margin:6px 0}}.g{{display:flex;gap:22px}}.r{{display:flex;gap:44px;margin-top:8px}}.c{{border:1px solid #bbb;padding:10px 14px;margin-bottom:10px}}.c b{{color:#d10029}}</style>{h}")
