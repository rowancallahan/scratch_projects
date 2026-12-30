"""Which ligatures to learn next: greedily adds the one that shortens everyday English most. Usage: python3 ladder.py
Space = Block letters alone (57, Times = 100, from compare.py's blur model) x symbols left after combining."""
from collections import Counter
from wordfreq import top_n_list, word_frequency
START = "th sh ch ph ng ck ee ea ai ay au oo oi oa ow ou".split()
W = {w: word_frequency(w, "en") for w in top_n_list("en", 8000) if w.isascii() and w.isalpha()}
TOTAL = sum(f * (len(w) + 1) for w, f in W.items())
def symbols(w, s):   # fewest symbols that spell the word
    best = [0]
    for i in range(1, len(w) + 1): best.append(min([best[i - 1] + 1] + [best[i - n] + 1 for n in range(2, min(5, i) + 1) if w[i - n:i] in s]))
    return best[-1]
def run(name, words, pairs, steps):
    s = set(START); now = {w: symbols(w, s) for w in W}
    saved = lambda: 100 * (1 - sum(f * (now[w] + 1) for w, f in W.items()) / TOTAL)
    print(f"\n{name}\n{len(s):3} symbols: {saved():4.1f}% shorter, space {57 * (1 - saved() / 100):.0f}"); new = []
    for _ in range(steps):
        gain = Counter()
        for w, f in W.items():   # upper bound first, then exact check of the leaders
            for g in {w[i:i + n] for n in range(2, 5 if pairs else 6) for i in range(len(w) - n + 1)} - s:
                if pairs or (g == w): gain[g] += f * (len(g) - 1)
        def exact(g): return sum(f * (now[w] - symbols(w, s | {g})) for w, f in W.items() if g in w)
        g = max((x for x, _ in gain.most_common(40)), key=exact); s.add(g); new.append(g)
        for w in W:
            if g in w: now[w] = symbols(w, s)
        if len(s) in (20, 25, 30, 40, 50, 60): print(f"{len(s):3} symbols: {saved():4.1f}% shorter, space {57 * (1 - saved() / 100):.0f}   + {' '.join(new)}"); new = []
if __name__ == "__main__":
    s = set(START + "er or ing tion wh ght ll".split()); v = 100 * (1 - sum(f * (symbols(w, s) + 1) for w, f in W.items()) / TOTAL)
    print(f"your 7 'later' ones: {v:.1f}% shorter, space {57 * (1 - v / 100):.0f}")
    run("any letter group", False, True, 44)
