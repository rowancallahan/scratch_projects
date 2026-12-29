# Block font

A visual aid for reading English. Spelling is unchanged: copy, search and software see normal text.
Each symbol is a third of a square wide; `th`, `sh`, `ch`, `ee` etc. are single symbols.
Every symbol is the same size and thickness and uses 2 to 4 lines. Mark inside c/g = soft, underline = capital, overline = italic.

**Status:** early. The shapes have not been tested for readability yet; `letter-duel.html` is how they get chosen.

![Reading sample](renders/1-reading.png)
![Words](renders/3-words.png)
![Small sizes](renders/2-sizes.png)
![Competing shapes](renders/4-candidates.png)
![Style options](renders/5-styles.png)

## Use
- `letter-duel.html`: download and open. Pick the easier word; copy the results code when done.
- `block-font-tester.html`: download and open. Sample passages, reading timer, drill, key.
- Mac: double-click a `.ttf`, then Install. macOS cannot use it for menus and system text.
- Safari: Settings > Advanced > Style sheet, pick `browser-trainer.css`. Chrome: paste it into Stylus.

## Rebuild
```
pip install fonttools shapely brotli uharfbuzz cmudict wordfreq
python3 build.py Inter-Regular.otf
python3 check.py Inter-Regular.otf   # shaping tests
python3 page.py; python3 duel.py
node tester_test.js; node duel_test.js; node renders.js   # need playwright
```
`syllables/` holds an earlier stacked-syllable build. Its check needs its own fonts built first.

Some symbols derive from Inter (SIL Open Font License 1.1, see `LICENSE-Inter-OFL.txt`); the fonts are under the same licence.
