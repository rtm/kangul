# Kangul

A font and input tools for **Kangul** (called New Kana in the paper), a third kana set for writing Chinese loanwords (Sino-Japanese compounds), proposed by Robert T. Myers in *A New Kana: A Modest Proposal Based on Statistical Analysis of Chinese Loanword Pronunciations* (Department of Information Science, Faculty of Science, University of Tokyo; 1987 or later).

Each character is one Sino-Japanese syllable, written top to bottom: an initial, a vowel mark that continues down the same stem, and a final sound after it, with the simplest shapes given to the commonest sounds. Hiragana and katakana stay as they are for native words, endings and foreign words. The paper calls its design "one possible interpretation" of its statistical findings, so this is a reading of that proposal, not a canon.

## What is here

| | |
|---|---|
| `dist/Kangul.ttf` | The font: 733 syllable characters from U+E100 and the loose marks at U+E000–E04F, all in the Private Use Area (Unicode has nothing for this script). |
| `specimen/index.html` | The marks, how a syllable is built, the full chart, sample jukugo. |
| `ime/index.html` | Type romaji, see Kangul, copy the text. Horizontal and vertical layouts. |
| `dist/kangul-ime.txt` | A Microsoft IME user dictionary, so that Japanese input offers the Kangul spelling as a conversion candidate. Made from `data/ime-words.tsv` by `scripts/ime_dictionary.js`. |
| `data/` | The recovered symbol set (`SYMBOLS.md`, `symbols.json`), every syllable and its spelling (`syllables.json`), and [`decisions.md`](data/decisions.md): how each question the paper leaves open was settled. |

Both pages open straight from disk; no server needed.

## What is the paper's and what is not

The paper defines the marks and draws 125 characters (Tables 1–3). The font adds the rest of the grid by the paper's own rules (455 characters) and a few things the paper does not define, so that ordinary Sino-Japanese can be written. These are **extensions**, marked as such in the data and in the specimen: the **p** row (an *h* with a small circle), a small tsu after the syllable for the **little tsu** (*gakkou*, *ippon*), and **wai** and **waku**. With them, the 307 distinct on'yomi readings in a list of 2,356 kanji readings can all be written. [`data/decisions.md`](data/decisions.md) gives the reasoning for each choice and says which are guesses.

## Install the font

Windows: right-click `dist/Kangul.ttf`, choose Install. macOS: open it and choose Install Font. Linux: copy it to `~/.fonts` and run `fc-cache`. Apps then show Kangul text wherever the font is chosen. Text is stored as Private Use Area characters, so it displays correctly only where this font (or one with the same code points) is installed.

## Type it

**The input page.** Open `ime/index.html`. Type the reading in Hepburn or kunrei romaji: `kou`, `shou`, `kyaku`, `kan`, `jukugo`. `kou`, `koo` and `kō` are all *ou*. A final *n* belongs to the next syllable if a vowel follows (`shina` is *shi na*). An apostrophe or hyphen splits a run that would be one character (`ki'chi` is two; `kichi` is one). A doubled consonant (or `q`, or `xtsu`) is the final of the syllable before it: `gakkou` is *gak* + *kou*. The page copies the text, ready to paste.

**In Japanese input.** Import `dist/kangul-ime.txt` into the Microsoft IME as a user dictionary (right-click the IME icon, Word Register, Tools, Import). Typing とうきょう then offers the Kangul spelling as a conversion candidate, and it drops into the text like any other word. For the candidates and the text to draw, Windows needs the font as its gaiji font: install `Kangul.ttf`, and set `SystemDefaultEUDCFont` under `HKCU\EUDC\1252` to the path of the font file (then sign out and in). It knows only the words in `data/ime-words.tsv`, so add yours there and run `node scripts/ime_dictionary.js`. A keyboard that switches modes in the middle of a sentence was tried and dropped as too awkward to type with.

## Building

```
pip install -r requirements.txt
python build_font.py          # font, css, js table, data/syllables.json
npm test                      # 22 tests (node:test)
node scripts/ime_dictionary.js  # dist/kangul-ime.txt from data/ime-words.tsv
python scripts/preview.py     # redraws Tables 1-3 and others into build/
```

`src/model.py` says which marks make which syllable and how it is spelled (this decides the code points: `U+E100 + 64 * initial + rime`; new initials and rimes are only ever appended, so existing code points never move). `src/ruled.py` draws each mark from ruled geometry: straight lines and circle or ellipse arcs, with the stem running straight on into its vowel. The paper's figures say which strokes each mark is made of. `build_font.py` gives the strokes one width, flat ends and a common baseline, and writes the font. `src/glyphs.py` holds the earlier pen-handwriting marks, which `KANGUL_PEN=hand python build_font.py` still builds.

## Sources and credits

- **The script** is Robert T. Myers's, from the paper above.
- **Font and tools**: 2026, built from the paper's figures and tables by Robert T. Myers with Claude (Anthropic).
- The paper's scans and text are not redistributed here (`source/README.md`).

## Licenses

- The font (`dist/Kangul.ttf`, and its copy embedded in `dist/kangul-font.css`): [SIL Open Font License 1.1](OFL.txt).
- Code, data and documentation: [MIT](LICENSE).

## Status

Version 0.5. Before 1.0: give the font Latin letters, and a way to add words to the IME dictionary without editing a file.

---

Kangul covers only words read kanji by kanji in their Chinese (*on*) readings, so it does not apply to *kun* readings, *ateji* or *jukujikun*.
