# Block font

A visual aid for reading English. Spelling is unchanged: copy, search and software see normal text.
Each symbol is a third of a square wide; `th`, `sh`, `ch`, `ee` etc. are single symbols.
Every symbol is the same size and thickness and uses 2 to 4 lines. Mark inside c/g = soft, line on the left = capital (`python3 build.py Inter-Regular.otf wedge triangle` builds the set in `triangle/`, with a small triangle below instead), overline = italic.

**Status:** practice version. Shapes were chosen by one reader's 337 side-by-side picks, which measure preference, not reading speed.

![Reading sample](renders/1-reading.png)
![Words](renders/3-words.png)
![Small sizes](renders/2-sizes.png)
![Current designs](renders/6-proposals.png)
![Python in Neovim](renders/9-nvim-python.png)
![Book text in Neovim](renders/10-nvim-book.png)

## Use
- `letter-duel.html`: download and open. Pick the easier word; copy the results code when done.
- `block-font-practice.html`: download and open. Sample passages, reading timer, drill, key.
- `BlockPractice.ttf` is for reading. `BlockCode.ttf` is for terminals and Neovim.
- `classic/`: ordinary fonts with the combos added as squeezed letter pairs, nothing new to learn. `DenseSerif` (Times style) and `DenseSans` (narrow) for text, `DenseCode` (based on Iosevka) for Neovim. Built by `classic.py` from the `@fontsource/iosevka` and `@fontsource/roboto-condensed` npm packages, converted to ttf.
- Neovim 0.10+: set the terminal font to `Block Code` or `Dense Code` and copy `nvim/blockfont.lua` to `~/.config/nvim/plugin/`.
  `th`, `sh`, `ee` and the other combos take one cell and split apart under the cursor. `:BlockToggle` switches it off.
  `<=`, `!=`, `->` are also ordinary ligatures in the font, for terminals that support them.
- Mac: double-click a `.ttf`, then Install. macOS cannot use it for menus and system text.
- Safari: Settings > Advanced > Style sheet, pick `browser-practice.css`. Chrome: paste it into Stylus.

## Rebuild
```
pip install fonttools skia-pathops pillow numpy shapely brotli uharfbuzz cmudict wordfreq
python3 build.py Inter-Regular.otf
python3 check.py Inter-Regular.otf   # shaping tests
python3 page.py; python3 duel.py
sh nvim/test.sh                      # needs nvim
node tester_test.js; node duel_test.js; node renders.js   # need playwright
```
`syllables/` holds an earlier stacked-syllable build. Its check needs its own fonts built first.

`open_fonts/` holds the open shapes: Block Open, Block Open Mono, Block Curve and Block Color (built by `open_shapes.py` and `color.py`, shapes in `spacing_sets.py`, scored by `rules.py`). `eyetest.py` builds `eye-test.html`, which finds the smallest size a reader can read in each font. `spacing.py`, `eye.py` and `pixel.py` test letter widths, eye blur and tiny pixel grids; `trial.py` builds the trial fonts in `trial/`. `versus.py` builds `same-space.html`: nine fonts, same box, same amount of text, ranked by the reader (tested by `versus_test.js`). `compare.py` and `contest.py` estimate the space each font needs to be equally clear when small (`renders/14-contest.png`). `robust.py` repeats that with other assumptions: Block needs 47-89% of the space of Times, a plain narrow sans 58-68%. `stretch.py` compares letter proportions at equal space per letter using a blur model; `renders/13-stretch.png` shows them.

Numbers derive from Liberation Serif (OFL, see `LICENSE-Liberation-OFL.txt`). Some symbols derive from Inter (SIL Open Font License 1.1, see `LICENSE-Inter-OFL.txt`); the fonts are under the same licence.
