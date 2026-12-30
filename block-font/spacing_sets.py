"""The open-shape set: shapes, widths and candidate redraws, shared by rules.py and open.py."""
import build as B
OPEN = {"w": "08008088 4044", "m": "00088880 4844", "th": "0888 2820 248480", "ea": "0888 8880 0484 0080"}
THIN = {"oa": 64}
CAND = {"ea": ["0888 8880 0484 0080", "004880 0383", "004880 0383 0080 0888"], "ay": ["080454 8820", "8404088880 8000", "080484 888000 .46", "0888 080484 8880"],
  "ow": ["0800808808 4044", "08008088 4044 0838", "0800808808 .44", "0800808808 3444"], "oa": ["0800606808 0464 6080", "0800808808 4080", "8808008084 4484", "080080 0888 8884 4484"],
  "ck": ["0800 880480 .74", "8808 0800 880480", "88080080 4488", "0800 880480"], "ng": ["00088880 8040 .44", "00088880 8040 .45", "00088088 8040", "00088088"],
  "au": ["08008088 0484", "0800808858", "08008088 0444"], "ou": ["08008088 0585 .42", "3808008088", "08008088 .45", "0800808858 .43"],
  "ph": ["0008888404 .62", "0008888404 8480", "0008888404 .72"], "ch": ["88080080 4843", "88080080 4480", "88080080 .54"], "oo": ["0800808808 4840", "0800808808 0484"],
  "sh": ["88058300 .71", "88058300"], "ai": ["002850 8880", "003860 8880"]}
# Redraws that keep strokes at least .24 em apart, leave shapes open, and move them away from their lookalike
CHOSEN = {"ch": "88080080 4844", "ow": "08008088 4044 0838", "au": "08008088 0444", "ng": "00088880 8040 .45", "g": "8808008084 4484"}
# Round letters fully curved, straight letters sharp: curves and corners become a difference between lookalikes
SHARP = "e f l t k z r ee ea th i".split()
def corners(): s = shapes(); return {v: (0 if k in SHARP else 230) for k, v in s.items()}
def shapes(): return dict(B.SHAPES) | OPEN | CHOSEN
def widths():
    w = {k: 470 for k in B.SHAPES}; w.update({k: 600 for k in ("m", "oo", "ow", "ai")}); w.update(ch=560, w=570, i=250, l=410, r=410, j=420); w[" "] = 380; return w
