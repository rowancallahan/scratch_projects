"""One passage in every candidate font, each sized to be equally clear in the blur model. Writes contest.html and prints the space used.
Usage: python3 contest.py outdir"""
import base64, sys
import uharfbuzz as hb
from compare import measure
L = "/usr/share/fonts/truetype/liberation/"
T = "I counted 1,250 pounds and left the house. The street was quiet, each window dark, and the bread shop had not opened yet. She was waiting by the bridge at 10:45, thinking about the long night ahead."
C = [("Times", L + "LiberationSerif-Regular.ttf", 1.15), ("Times + combos (Dense Serif)", "classic/DenseSerif.ttf", 1.15),
     ("Narrow sans + combos (Dense Sans)", "classic/DenseSans.ttf", 1.15), ("Coding font, normal", L + "LiberationMono-Regular.ttf", 1.15),
     ("Block, new shape", "BlockPractice.ttf", .75)]
def length(path):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(path))); b = hb.Buffer(); b.add_str(T); b.guess_segment_properties(); hb.shape(f, b)
    return sum(p.x_advance for p in b.glyph_positions) / f.face.upem
rows = []
for name, path, line in C:
    clarity, _ = measure(path, line)
    if not rows: target = clarity(1.0)
    lo, hi = .3, 3.0
    for _ in range(14): mid = (lo + hi) / 2; lo, hi = (mid, hi) if clarity(mid) < target else (lo, mid)
    rows.append((name, path, line, hi, length(path) * line * hi * hi, length(path) * line))
base, base_same = rows[0][4], rows[0][5]; css = h = ""
for i, (name, path, line, size, area, _) in enumerate(rows):
    css += f"@font-face{{font-family:F{i};src:url(data:font/ttf;base64,{base64.b64encode(open(path,'rb').read()).decode()})}}"
    p = lambda px: f"<p style='font:{px * size:.1f}px/{line} F{i}'>{T}</p>"
    h += f"<div class=c><b>{name}</b> <small>{100 * area / base:.0f}% of the space Times needs</small><div class=g>{p(32)}{p(15)}</div></div>"
    print(f"{name:36} size x{size:.2f}  space {100 * area / base:4.0f}%")
open(sys.argv[1] + "/contest.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><style>{css}body{{margin:0;padding:24px;width:1100px;background:#fff;color:#111;font:18px Inter}}.c{{border:1px solid #bbb;padding:12px 16px;margin-bottom:14px}}small{{color:#d10029;margin-left:10px}}.g{{display:grid;grid-template-columns:2fr 1fr;gap:28px}}p{{margin:10px 0 0}}</style>{h}")
