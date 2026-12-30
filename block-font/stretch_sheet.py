"""Renders the same passage in several proportions, each at the same space per letter. Usage: python3 stretch_sheet.py Inter-Regular.otf outdir"""
import base64, sys
import build as B
inter, out = sys.argv[1:]
T = "I counted 1,250 pounds and left the house. The street was quiet, each window dark, and the bread shop had not opened yet. She said to wait by the bridge at 10:45, but no one was there."
OPTS = [("1", 333, 900, 56, "earlier shape"), ("2", 333, 900, 72, "earlier shape, thicker"), ("3", 386, 750, 68, "a little shorter"), ("4", 431, 650, 68, "shorter and wider"), ("5", 488, 550, 72, "nearly square, best blur score")]
css = h = ""
for n, w, ht, stroke, label in OPTS:
    B.set_shape(w, ht); B.STROKE = stroke; B.HEAVY = stroke * 1.4; B.DIGIT_HEIGHT = min(ht, 640)
    B.THIN = {k: v * stroke / 56 for k, v in {"oo": 36, "ea": 36, "oa": 50}.items()}
    B.build(f"S{n}", B.SHAPES, inter, f"{out}/S{n}.ttf")
    css += f"@font-face{{font-family:S{n};src:url(data:font/ttf;base64,{base64.b64encode(open(f'{out}/S{n}.ttf','rb').read()).decode()})}}"
    block = lambda px: f"<p style='font:{px}px/{(ht + 200) / 1000} S{n}'>{T}</p>"
    h += f"<div class=c><b>{n}</b> {label} <small>{w} x {ht}</small><div class=g>{block(34)}{block(17)}</div></div>"
open(f"{out}/stretch.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1100px;background:#fff;color:#111;font:18px Inter}}.c{{border:1px solid #bbb;padding:12px 16px;margin-bottom:14px}}.c b{{color:#d10029;font-size:22px}}small{{color:#666}}.g{{display:grid;grid-template-columns:2fr 1fr;gap:28px}}p{{margin:10px 0 0}}</style>{h}")
