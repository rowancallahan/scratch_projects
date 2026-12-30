"""Two trial fonts with open th and w and doubled ll and tt: one variable width, one monospace. Usage: python3 trial.py Inter-Regular.otf outdir"""
import base64, sys
sys.argv = sys.argv[:1] + sys.argv[1:3]
import build as B, spacing as Z
inter, out = sys.argv[1:]
new = {"th": Z.OPEN["th"], "w": Z.OPEN["w"], "ll": "080080 3834", "tt": "0888 2820 6860"}
B.SHAPES.clear(); B.SHAPES.update(Z.base_shapes | new)
B.COMBOS += ["ll", "tt"]; B.COMBO_ORDER += ["ll", "tt"]
seen = {}
for k, v in B.SHAPES.items(): assert seen.setdefault(B.norm(v), k) == k, (k, seen[B.norm(v)])
css = h = ""; T = "All the letters fell from the wall. We will still settle the matter better with a little water, and then walk the whole valley together."
for name, w in (("Block Trial Variable", Z.widths(600, 470) | {"w": 560, "th": 470, "tt": 520, "ll": 470}), ("Block Trial Mono", {})):
    B.WIDTHS = w; f = name.replace(" ", ""); p = f"{out}/{f}.ttf"; B.build(name, B.SHAPES, inter, p)
    css += f"@font-face{{font-family:{f};src:url(data:font/ttf;base64,{base64.b64encode(open(p,'rb').read()).decode()})}}"
    h += f"<div class=c><b>{name}</b><p style='font:60px/1 {f}'>th w ll tt</p>" + "".join(f"<p style='font:{px}px/.85 {f};width:{px*44}px;max-width:100%'>{T}</p>" for px in (28, 16, 11)) + "</div>"
open(f"{out}/trial.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1240px;background:#fff;color:#111;font:18px Inter}}p{{margin:12px 0}}.c{{border:1px solid #bbb;padding:10px 14px;margin-bottom:10px}}.c b{{color:#d10029}}</style>{h}")
