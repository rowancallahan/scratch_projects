"""Proposal sheet: whole-word symbols, shown inside words. Writes proposals.html."""
import build as B
T = B.SHAPES
def path(spec, s):
    g, d = B.strokes(spec, B.CELL, s, B.CORNER), ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {790 - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
def word(parts, key, spec, h, s):
    out = "".join(f'<path transform="translate({i*333} 0)" fill="{"#d10029" if p == key else "#111"}" d="{path(spec if p == key else T[p], s if p == key else B.THIN.get(p, B.STROKE))}"/>' for i, p in enumerate(parts) if p != "_")
    assert key in parts
    return f'<svg height="{h}" viewBox="0 0 {333*len(parts)} 900" fill-rule="evenodd">{out}</svg>'
SIGNS = [("the", "the _ d o g", ["0800 4840 0484 4888 4080", "0888 4840 4484 4080"]), ("and", "y ou _ and _ m e", ["8016386602204083", "88080080 0474 4840"]),
  ("but", "o l d _ but _ g oo d", ["0888 0800808505", "0800808505 .42"])]
def cards(rows, s=56):
    h = ""
    for k, w, specs, *st in rows:
        h += f'<div class=c><b>{k}</b> <small>{w.replace(" ", "").replace("_", " ")}</small><div class=o>' + "".join(f"<div><i>{'AB'[n]}</i>{word(w.split(), k, sp, 84, st[0] if st else s)}</div>" for n, sp in enumerate(specs)) + "</div></div>"
    return f"<div class=g>{h}</div>"
open("proposals.html", "w").write('<!DOCTYPE html><meta charset=utf-8><style>body{margin:0;padding:28px;width:1044px;font:18px/1.4 Inter,sans-serif;background:#fff;color:#111}h2{font-size:22px;margin:0 0 12px}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:28px}.c{border:1px solid #bbb;padding:12px}.o{display:flex;flex-direction:column;gap:14px;margin-top:8px}.o div{display:flex;gap:12px;align-items:center}i{font-style:normal;color:#666}small{color:#666}</style>'
  "<h2>Ideas only, not in the font: the, and, but</h2>" + cards(SIGNS).replace("repeat(4,1fr)", "repeat(3,1fr)"))
