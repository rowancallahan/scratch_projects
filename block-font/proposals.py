"""Proposal sheet: new combined symbols and requested redraws, shown inside words. Writes proposals.html."""
import build as B
T = B.TRAINER
def path(spec, s):
    g, d = B.strokes(spec, B.CELL, s, B.CORNER), ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {790 - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
def word(parts, key, spec, h, s):
    out = "".join(f'<path transform="translate({i*333} 0)" fill="{"#d10029" if p == key else "#111"}" d="{path(spec if p == key else T[p], s if p == key else B.STROKE)}"/>' for i, p in enumerate(parts))
    assert key in parts
    return f'<svg height="{h}" viewBox="0 0 {333*len(parts)} 900" fill-rule="evenodd">{out}</svg>'
ASKED = [("oo", "l oo k", ["0800303808 5850808858", "0800808808 2622626626"], 36),
  ("ea", "r ea d", ["003858 3058 5880 0333 0030", "0038 305880 1363 2656 0030"], 36),
  ("ay", "p l ay", ["080484 8880", "080454 8820"], 56),
  ("oa", "l oa n", ["0800606808 0464 6080", "0800606808 0363 6080"], 50)]
NEW = [("er", "h er", ["88080080 404484", "8885 88080080 0444"]), ("or", "w or d", ["8808004048", "0004848000 0488"]),
  ("tion", "n a tion", ["0888 00058580 4548", "0888 00058580 .42"]), ("ing", "s ing", ["0004848040 .46", "00088880 4340 .46"]),
  ("wh", "wh e n", ["08008085 4540", "0800 058580 4540"]), ("ght", "n i ght", ["0888 4840 04008084", "0888 484000 .73"]),
  ("ll", "w i ll", ["0800 4840 4080", "080080 3834"]), ("ar", "c ar", ["004880 2363 4888", "004880 4888"])]
def cards(rows, s=56):
    h = ""
    for k, w, specs, *st in rows:
        h += f'<div class=c><b>{k}</b> <small>{w.replace(" ", "")}</small><div class=o>' + "".join(f"<div><i>{'AB'[n]}</i>{word(w.split(), k, sp, 84, st[0] if st else s)}</div>" for n, sp in enumerate(specs)) + "</div></div>"
    return f"<div class=g>{h}</div>"
open("proposals.html", "w").write('<!DOCTYPE html><meta charset=utf-8><style>body{margin:0;padding:28px;width:1044px;font:18px/1.4 Inter,sans-serif;background:#fff;color:#111}h2{font-size:22px;margin:0 0 12px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:28px}.c{border:1px solid #bbb;padding:12px}.o{display:flex;flex-direction:column;gap:14px;margin-top:8px}.o div{display:flex;gap:12px;align-items:center}i{font-style:normal;color:#666}small{color:#666}</style>'
  "<h2>Shapes you described</h2>" + cards(ASKED) + "<h2>New combined symbols</h2>" + cards(NEW))
