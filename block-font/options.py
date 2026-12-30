"""Builds trial fonts and options.html, to compare bracket sets and ou shapes in real text. Usage: python3 options.py Inter-Regular.otf outdir"""
import base64, html, sys
import build as B
inter, out = sys.argv[1:]
def face(name, combos):
    B.build(name, B.SHAPES, inter, f"{out}/{name}.ttf", combos=combos)
    return f"@font-face{{font-family:{name};src:url(data:font/ttf;base64,{base64.b64encode(open(f'{out}/{name}.ttf','rb').read()).decode()})}}"
css = ""
for k in B.BRACKET_SETS: B.BRACKETS = B.brackets(k); css += face(f"Br{k}", False)
OU = {"old": "08008088 .44", "A": "08008088 3555", "B": "06008086 0888", "C": "08008088 0585 .42"}
for k, v in OU.items(): B.SHAPES["ou"] = v; css += face(f"Ou{k}", True)
code = '''scores = {"ann": [3, 7], "bo": [5]}
def best(data: dict[str, list[int]]) -> int:
    return max(sum(v[1:]) for v in data.values())
print({k: f(x[0], (a, b)) for k, x in d.items()})
if a <= b and c >= d or x != y: go(a[i])'''
h = "<h2>Brackets</h2>" + "".join(f"<div class=c><b>{k}</b><span style='font:64px/1.1 Br{k}'>( ) [ ] {{ }}</span><pre style='font:28px/1.25 Br{k}'>{html.escape(code)}</pre></div>" for k in B.BRACKET_SETS)
h += "<h2>ou (last word is au, for comparison)</h2>" + "".join(f"<div class=c><b>{k}</b><span style='font:52px/1.2 Ou{k}'>counts about house because</span></div>" for k in OU)
open(f"{out}/options.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:28px;width:1000px;background:#fff;color:#111;font:20px Inter}}h2{{font-size:22px;margin:0 0 12px}}.c{{border:1px solid #bbb;padding:14px 18px;margin-bottom:16px}}.c b{{margin-right:24px;color:#d10029}}pre{{margin:12px 0 0;font-variant-ligatures:normal}}</style>{h}")
