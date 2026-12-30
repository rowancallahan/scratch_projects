"""Shaping tests. In the output (x) = silent, x* = soft, [xy] = combined symbol."""
import sys, uharfbuzz as hb, cmudict
import build as B
from wordfreq import top_n_list
class F:
    def __init__(s, path): s.f = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    def shape(s, t):
        b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(s.f, b)
        return [s.f.glyph_to_string(i.codepoint) for i in b.glyph_infos], sum(p.x_advance for p in b.glyph_positions) / s.f.face.upem
def show(font, t):
    out = ""
    for g in font.shape(t)[0]:
        if g[:2] not in ("l_", "u_"): out += " "; continue
        n, _, v = g[2:].partition(".")
        out += f"({n})" if v == "sil" else n + "*" if v == "soft" else f"[{n}]" if len(n) > 1 else n
    return out
fonts = [F(f"Block{n}.ttf") for n in ("Practice", "Practice-Italic", "Practice-Bold")]
CASES = {"yes": "yes", "eye": "ey(e)", "style": "styl(e)", "change": "[ch]ang*(e)", "changes": "[ch]ang*es", "longed": "long*(e)d", "face": "fac*(e)", "city": "c*ity", "page": "pag*(e)", "the": "[th]e", "bed": "bed",
  "walked": "wa(l)k(e)d", "wanted": "wanted", "takes": "tak(e)s", "horses": "h" + "orses", "know": "(k)n[ow]", "write": "(w)rit(e)",
  "who": "(w)ho", "what": "w(h)at", "night": "ni(g)(h)t", "ghost": "g(h)ost", "watch": "wa(t)[ch]", "would": "w[ou](l)d",
  "climb": "clim(b)", "doing": "doi[ng]", "coin": "c[oi]n", "play": "pl[ay]", "true": "tru(e)", "Then": "[TH]en", "KNIFE": "(K)NIF(E)"}
for f in fonts:
    for w, want in CASES.items(): assert show(f, w) == want, (w, show(f, w), want)
    for t in [chr(c) for c in range(32, 127)] + ["th", "oo"]: assert f.shape(t)[1] == B.W / 1000, t
for code in map(F, ("BlockCode.ttf", "BlockCode-Italic.ttf", "BlockCode-Bold.ttf")):
  for t in ["this = that[oo] -> check", "return x != y  # the end", "|~^{}<>`@$%&*"]:
    g, w = code.shape(t); assert len(g) == len(t) and abs(w - B.W / 1000 * len(t)) < 1e-9 and ".notdef" not in g, (t, g, w)
D = cmudict.dict(); ok = []; bad = []
for w in top_n_list("en", 5000):
    if not (w.isascii() and w.isalpha() and w in D and len(w) > 2): continue
    tail = 1 if w[-1] == "e" else 2 if w[-2:] in ("es", "ed") else 0
    if not tail or w[-tail - 1] in "aeiouy": continue
    p = D[w][0]
    if p[-1][:2] == 'ER' or p[-2][:2] == 'ER': continue   # fire, nature: CMUdict folds r and e together
    spoken = p[-1][-1].isdigit() if tail == 1 else p[-2][-1].isdigit() and p[-2][:2] in ("IH", "AH", "IY", "EH")
    silent = f"(e)" in show(fonts[0], w)[-4:]
    ok.append(silent != spoken); bad += [] if ok[-1] else [w]
print(f"final e / es / ed marked correctly: {100*sum(ok)/len(ok):.1f}% of {len(ok)} common words; misses: {bad[:25]}")
T = open("sample.txt").read().strip()
print("width vs Inter at same font size: %.2f" % (fonts[0].shape(T)[1] / F(sys.argv[1]).shape(T)[1]))
