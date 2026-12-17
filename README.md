# Kangul

A font and input tools for **Kangul** (called New Kana in the paper), a third kana set for writing Chinese loanwords (Sino-Japanese compounds), proposed by Robert T. Myers in *A New Kana: A Modest Proposal Based on Statistical Analysis of Chinese Loanword Pronunciations* (Department of Information Science, Faculty of Science, University of Tokyo; 1987 or later).

Each character is one Sino-Japanese syllable, written top to bottom: an initial, a vowel mark that continues down the same stem, and a final sound after it, with the simplest shapes given to the commonest sounds. Hiragana and katakana stay as they are for native words, endings and foreign words. Kangul covers only words read kanji by kanji in their Chinese (*on*) readings, so it does not apply to *kun* readings, *ateji* (出鱈目 *detarame*) or *jukujikun* (大人 *otona*). The paper calls its design "one possible interpretation" of its statistical findings, so this is a reading of that proposal, not a canon.

## What is here

| | |
|---|---|
| `dist/Kangul.ttf` | The font: 730 syllable characters from U+E100 and the loose marks at U+E000–E04F, all in the Private Use Area (Unicode has nothing for this script). |
| `specimen/index.html` | The marks, how a syllable is built, the full chart, sample jukugo. |
| `ime/index.html` | Type romaji, see Kangul, copy the text. Horizontal and vertical layouts. |
| `keyboard/` | A Keyman keyboard for typing Kangul into any app. `dist/kangul.kmp` is the installable package. |
| `dist/kangul-ime.txt` | A Microsoft IME user dictionary, so that Japanese input offers the Kangul spelling as a conversion candidate. Made from `data/ime-words.tsv` by `scripts/ime_dictionary.js`. |
| `data/` | The recovered symbol set (`SYMBOLS.md`, `symbols.json`), every syllable and its spelling (`syllables.json`), and [`decisions.md`](data/decisions.md): how each question the paper leaves open was settled. |

Both pages open straight from disk; no server needed.

## What is the paper's and what is not

The paper defines the marks and draws 125 characters (Tables 1–3). The font adds the rest of the grid by the paper's own rules (455 characters) and a few things the paper does not define, so that ordinary Sino-Japanese can be written. These are **extensions**, marked as such in the data and in the specimen: the **p** row (an *h* with a small circle), a loop for the **little tsu** (*gakkou*, *ippon*), and **wai** and **waku**. With them, the 307 distinct on'yomi readings in a list of 2,356 kanji readings can all be written. [`data/decisions.md`](data/decisions.md) gives the reasoning for each choice and says which are guesses.

## Install the font

Windows: right-click `dist/Kangul.ttf`, choose Install. macOS: open it and choose Install Font. Linux: copy it to `~/.fonts` and run `fc-cache`. Apps then show Kangul text wherever the font is chosen. Text is stored as Private Use Area characters, so it displays correctly only where this font (or one with the same code points) is installed.

## Type it

**The input page.** Open `ime/index.html`. Type the reading in Hepburn or kunrei romaji: `kou`, `shou`, `kyaku`, `kan`, `jukugo`. `kou`, `koo` and `kō` are all *ou*. A final *n* belongs to the next syllable if a vowel follows (`shina` is *shi na*). An apostrophe or hyphen splits a run that would be one character (`ki'chi` is two; `kichi` is one). A doubled consonant (or `q`, or `xtsu`) is the final of the syllable before it: `gakkou` is *gak* + *kou*. The page copies the text, ready to paste.

**The Keyman keyboard.** Install [Keyman](https://keyman.com), then open `dist/kangul.kmp` (double-click). It installs the keyboard and the font and turns romaji into Kangul as you type, in any app. See [`keyboard/README.md`](keyboard/README.md). It converts in Keyman for Windows; the font has no Latin letters yet, so letters still waiting to convert do not show in the Kangul font.

## Building

```
pip install -r requirements.txt
python build_font.py          # font, css, js table, data/syllables.json
python keyboard/build_kmn.py  # Keyman source
npx @keymanapp/kmc@18.0.255 build keyboard/kangul.kpj   # keyboard/build/kangul.kmp
cp keyboard/build/kangul.kmp dist/
npm test                      # 22 tests (node:test)
python keyboard/check.py      # keyboard rules against the romanizer
python scripts/preview.py     # redraws Tables 1-3 and others into build/
```

`src/model.py` says which marks make which syllable and how it is spelled (this decides the code points: `U+E100 + 64 * initial + rime`; new initials and rimes are only ever appended, so existing code points never move). `src/glyphs.py` draws each mark as the path of a pen. The paper's figures say which strokes each mark is made of; the shapes are redrawn as handwriting, with the stem running straight on into its vowel. `build_font.py` gives the strokes a pen's width and writes the font.

## Sources and credits

- **The script** is Robert T. Myers's, from the paper above.
- **Font, tools and keyboard**: 2026, built from the paper's figures and tables by Robert T. Myers with Claude (Anthropic).
- The paper's scans and text are not redistributed here (`source/README.md`).

## Licenses

- The font (`dist/Kangul.ttf`, and its copy embedded in `dist/kangul-font.css`): [SIL Open Font License 1.1](OFL.txt).
- Code, data and documentation: [MIT](LICENSE).

## Status

Version 0.5. Before 1.0: give the font Latin letters and check more of the keyboard by hand in Keyman.
