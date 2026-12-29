"""Rank shapes from saved picks. Usage: python3 fit.py picks.jsonl. Uses the candidate tables in duel.py's output page."""
import json, math, re, sys
D = json.loads(re.search(r"const D=(\{.*?\}),\$=x", open(sys.argv[2]).read()).group(1))
rows = [json.loads(l[l.index("{"):]) for l in open(sys.argv[1]) if '"pick"' in l]
rows = [r["data"] for r in rows]
dec = lambda s: {k: int(v) for k, v in re.findall(r"([A-Z]+|[a-z]+)(\d)", s)}
games, looks = [], []
for r in rows:
    m = re.fullmatch(r"((?:[A-Za-z]+\d)+)([-_])((?:[A-Za-z]+\d)+)([sl])", r["pick"]); assert m, r
    a, b = dec(m[1]), dec(m[3]); assert a.keys() == b.keys()
    if not r.get("bothBad"): games.append((a, b, .5 if m[2] == "_" else 1))
    if "looks" in r: looks.append((a, b, 1 if r["looks"] == "a" else 0))
def fit(games):
    n = {k: len(D["names"].get(k) or D["cand"][k]) for a, _, _ in games for k in a}
    th = {k: [0.] * v for k, v in n.items()}
    s = lambda a, b: sum(th[k][a[k]] - th[k][b[k]] for k in a)
    for _ in range(40):
        for k in th:
            for i in range(n[k]):
                g, h = -th[k][i], 1.
                for a, b, y in games:
                    if k in a and (x := (a[k] == i) - (b[k] == i)):
                        p = 1 / (1 + math.exp(-s(a, b))); g += x * (y - p); h += p * (1 - p)
                th[k][i] += g / h
    return th
th, tl = fit(games), fit(looks)
print(len(rows), "picks,", len(looks), "with looks")
for k in sorted(th, key=lambda k: (k.isupper(), len(k), k)):
    o = sorted(range(len(th[k])), key=lambda i: -th[k][i]); out = []
    for i in o:
        w = sum(k in a and a[k] == i for a, b, y in games if y == 1); l = sum(k in b and b[k] == i for a, b, y in games if y == 1)
        out.append(f"{(D['names'].get(k) or D['spec'][k])[i]} [{i}] {w}-{l} war {100*(1/(1+math.exp(th[k][0]-th[k][i]))-.5):+.0f}")
    solo = sum(k in a and len(a) == 1 for a, _, _ in games)
    print(f"{k:8} gap {th[k][o[0]]-th[k][o[1]]:.1f} solo {solo} | " + " | ".join(out))
print("looks solo:", [r["pick"] + ":" + r["looks"] for r in rows if "looks" in r])
