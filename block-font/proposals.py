"""Design sheet: every current symbol, and combos planned for later. Writes proposals.html."""
import build as B
T = B.SHAPES
def path(spec, s):
    g, d = B.strokes(spec, B.CELL, s, B.CORNER), ""
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior, *p.interiors]:
            d += "M" + "L".join(f"{x:.0f} {B.TOP - y:.0f}" for x, y in ring.coords[:-1]) + "Z"
    return d
def word(parts, key, spec, h, s):
    out = "".join(f'<path transform="translate({i*B.W} 0)" fill="{"#d10029" if p == key else "#111"}" d="{path(spec if p == key else T[p], s if p == key else B.THIN.get(p, B.STROKE))}"/>' for i, p in enumerate(parts) if p != "_")
    assert key in parts
    return f'<svg height="{h}" viewBox="0 0 {B.W*len(parts)} {B.TOP - B.BOT}" fill-rule="evenodd">{out}</svg>'
LATER = [("er", "h er", ["88080080 404484", "8885 88080080 0444"]), ("or", "w or d", ["8808004048", "0800606808 6588"]),
  ("ing", "s ing", ["0004848040 .46", "00088880 4340 .46"]), ("tion", "n a tion", ["0888 00058580 4548", "0888 00058580 .42"]),
  ("wh", "wh e n", ["08008085 4540", "0800 058580 4540"]), ("ght", "n i ght", ["0888 4840 04008084", "0888 484000 .73"]),
  ("ll", "w i ll", ["0800 4840 4080", "080080 3834"])]
def key():
    ks = sorted(T, key=lambda k: (len(k), k))
    one = lambda k: f'<div class=k><b>{k}</b><svg height="60" viewBox="0 0 {B.W} {B.TOP - B.BOT}" fill-rule="evenodd"><path d="{path(T[k], B.THIN.get(k, B.STROKE))}"/></svg></div>'
    ops = "".join(f'<div class=k><b>{o.replace("<", "&lt;")}</b><svg height="60" viewBox="0 0 {B.W} {B.TOP - B.BOT}" fill-rule="evenodd"><path d="{path(B.SYMBOLS[r], B.STROKE)}"/></svg></div>' for o, r in B.OPS.items())
    return f"<h2>Letters</h2><div class=y>{''.join(map(one, ks[:26]))}</div><h2>Combos in the font now</h2><div class=y>{''.join(map(one, ks[26:]))}</div><h2>Code symbols</h2><div class=y>{ops}</div>"
def cards(rows, s=56):
    h = ""
    for k, w, specs, *st in rows:
        h += f'<div class=c><b>{k}</b> <small>{w.replace(" ", "").replace("_", " ")}</small><div class=o>' + "".join(f"<div><i>{'AB'[n]}</i>{word(w.split(), k, sp, 56, st[0] if st else s)}</div>" for n, sp in enumerate(specs)) + "</div></div>"
    return f"<div class=g>{h}</div>"
open("proposals.html", "w").write('<!DOCTYPE html><meta charset=utf-8><style>body{margin:0;padding:28px;width:1044px;font:18px/1.4 Inter,sans-serif;background:#fff;color:#111}h2{font-size:22px;margin:0 0 12px}.g{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:28px}.c{border:1px solid #bbb;padding:12px}.o{display:flex;flex-direction:column;gap:14px;margin-top:8px}.o div{display:flex;gap:12px;align-items:center}i{font-style:normal;color:#666}small{color:#666}</style>'
  "<style>.y{display:grid;grid-template-columns:repeat(9,1fr);gap:10px;margin-bottom:28px}.k{border:1px solid #bbb;padding:10px 12px;display:flex;justify-content:space-between;align-items:center}</style>"
  + key() + "<h2>For later: new combos, two versions each</h2>" + cards(LATER))
