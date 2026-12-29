import uharfbuzz as hb, sys
def shape(path, t):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font, b)
    return [font.glyph_to_string(i.codepoint) for i in b.glyph_infos], sum(p.x_advance for p in b.glyph_positions)/font.face.upem
def blocks(path,t):
    out=""
    for g in shape(path,t)[0]:
        if g[:2] not in("l_","u_"): out+=" "; continue
        n,_,v=g[2:].partition(".")
        out+=("|" if v in("","s") or v[1]=="0" else "")+n
    return " ".join(w.strip("|") for w in out.split())
def test(p,t,want):
    got=blocks(p,t); assert got==want,(t,got,want)
F,L="BlockFull.ttf","BlockTrainer.ttf"
test(F,"making the letter","ma|king the let|ter")
test(F,"chicken street about make singing","chick|en street a|bout make sing|ing")
for p in (F,L): test(p,"through apple dinner changes beautiful reading","through apple din|ner chang|es beau|ti|ful rea|ding".replace("rea|","rea|"))
test(F,"people syllable little tables pickle familiar doing playing","peo|ple syl|la|ble lit|tle ta|bles pick|le fa|mi|li|ar do|ing pla|ying")
for p in (F,L):
    for w in "a at cat that street straight strength through . , ! ? ( & @".split()+["10"," "*2]:
        assert abs(shape(p,w)[1]-.96)<1e-9,(p,w,shape(p,w))
T=open("sample.txt").read().strip()
print(blocks(F,T)); 
i=shape(sys.argv[1],T)[1]
for p in(L,F): w=shape(p,T)[1]; print(p,"width vs Inter, same font size: %.2f"%(w/i))

import cmudict; from wordfreq import top_n_list
D=cmudict.dict(); ws=[w for w in top_n_list("en",3000) if w.isascii() and w.isalpha() and len(w)>1 and w in D]
d=[]
for w in ws:
    n=blocks(F,w).count("|")+1; syl=[sum(x[-1].isdigit() for x in q) for q in D[w]]
    d.append(0 if n in syl else n-min(syl,key=lambda k:abs(k-n)))
print(len(ws),"common words: exact %.1f%%, merged syllables %.1f%%, extra split %.1f%%"%tuple(100*sum(f(x) for x in d)/len(d) for f in(lambda x:x==0,lambda x:x<0,lambda x:x>0)))
print("merged:",[blocks(F,w) for w,x in zip(ws,d) if x<0][:60]); print("extra:",[blocks(F,w) for w,x in zip(ws,d) if x>0][:40])
