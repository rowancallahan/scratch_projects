import uharfbuzz as hb
def advance(path, text):
    """Average width per typed character, in em."""
    f = hb.Font(hb.Face(hb.Blob.from_file_path(path))); b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(f, b)
    return sum(p.x_advance for p in b.glyph_positions) / f.face.upem / len(text)
