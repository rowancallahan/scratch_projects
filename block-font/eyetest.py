"""Builds eye-test.html: finds the smallest size at which the reader can read each font. Usage: python3 eyetest.py fontdir"""
import base64, io, json, sys
from fontTools.ttLib import TTFont
from wordfreq import top_n_list
from spacing_adv import advance
N, L = sys.argv[1], "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F = [("times", "Times", L, 1.15, .46), ("narrow", "Narrow sans", N + "/roboto-condensed-latin-500-normal.ttf", 1.15, .53), ("block", "Block 1.5", "BlockPractice.ttf", .75, .55),
     ("curve", "Block Curve (open shapes)", "open_fonts/BlockCurve.ttf", .75, .55), ("color", "Block Color", "open_fonts/BlockColor.ttf", .75, .55)]
W = [w for w in top_n_list("en", 3500)[200:] if w.isascii() and w.isalpha() and 5 <= len(w) <= 7]
bad = {"killed", "death", "murder", "sexual", "raped", "fucking", "bitch", "shit", "asshole", "bloody", "porn", "nazi", "crime", "abuse", "drugs"}; W = [w for w in W if w not in bad]
T = " ".join(W[:600]); css, data = "", []
for id, name, p, line, h in F:
    f = TTFont(p); f.flavor = "woff2"; b = io.BytesIO(); f.save(b); css += f"@font-face{{font-family:{id};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}\n"
    data.append(dict(id=id, name=name, space=advance(p, T) * line, h=h))
s = open("eyetest_template.html").read()
for a, b in (("/*FONTS*/", css), ("/*DATA*/", json.dumps(data)), ("/*WORDS*/", json.dumps(W))): assert s.count(a) == 1, a; s = s.replace(a, b)
open("eye-test.html", "w").write(s); print(len(W), "words", len(s) // 1000, "KB")
