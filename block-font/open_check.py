"""Checks the open fonts and scores them at the same page space as version 1.5. Usage: python3 open_check.py outdir"""
import sys; out = sys.argv[1]; sys.argv = ["x", "x", out]
import uharfbuzz as hb, build as B, spacing as Z
from spacing_adv import advance
P = [("1.5", out + "/B15.ttf"), ("open mono", "open_fonts/BlockOpenMono.ttf"), ("open", "open_fonts/BlockOpen.ttf")]
for _, p in P:
    f = hb.Font(hb.Face(hb.Blob.from_file_path(p))); b = hb.Buffer(); b.add_str("Each watch, thing"); b.guess_segment_properties(); hb.shape(f, b)
    g = [f.glyph_to_string(i.codepoint) for i in b.glyph_infos]; assert g[:2] == ["u_EA", "l_ch"] and g[-1] == "l_ng" and "l_th" in g and ".notdef" not in g, g
for px in (12, 10, 8):
    a = [Z.clarity(p, px * (advance(P[0][1], Z.T) / advance(p, Z.T)) ** .5, .75, probe=())[0] for _, p in P]; print(px, "px: " + "  ".join(f"{n} {100*x/a[0]:.0f}" for (n, _), x in zip(P, a)))
