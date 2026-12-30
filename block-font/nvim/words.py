"""Writes nvim/words.tsv: how the reading font groups the letters of common words, to check blockfont.lua against."""
import uharfbuzz as hb
from wordfreq import top_n_list
f = hb.Font(hb.Face(hb.Blob.from_file_path("BlockPractice.ttf")))
def groups(w):
    b = hb.Buffer(); b.add_str(w); b.guess_segment_properties(); hb.shape(f, b)
    out, i = [], 0
    for g in b.glyph_infos:   # glyph names carry the letters: l_th, u_NG, l_c.soft
        n = len(f.glyph_to_string(g.codepoint)[2:].partition(".")[0]); out.append(w[i:i + n]); i += n
    assert i == len(w), w
    return " ".join(out)
words = [w for w in top_n_list("en", 8000) if w.isascii() and w.isalpha()]
with open("nvim/words.tsv", "w") as out:
    for w in words + [w.capitalize() for w in words[:1500]] + [w.upper() for w in words[:1500]]: out.write(f"{w}\t{groups(w)}\n")
