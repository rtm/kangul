# New Kana

A font and input tools for **New Kana**, the third kana set proposed in Robert T. Myers's University of Tokyo paper *A New Kana: A Modest Proposal Based on Statistical Analysis of Chinese Loanword Pronunciations* (1987 or later). It is a syllabary for Sino-Japanese compounds: one tall character per syllable, built from an initial, a vowel mark and a final sound, with the simplest shapes given to the commonest sounds. Hiragana and katakana stay as they are for everything else.

- `data/SYMBOLS.md` and `data/symbols.json`: the recovered symbol set, rules and what the paper shows. `data/open-questions.md` lists what the scan could not settle.
- `dist/NewKana.ttf`: the font. 580 syllable characters at U+E100 onward, 34 loose marks at U+E000–E04F, all in the Private Use Area (Unicode has nothing for this script).
- `specimen/index.html`: the marks, how a syllable is built, the full character chart, sample jukugo.
- `ime/index.html`: type romaji, see New Kana, copy the text. Layouts horizontal and vertical.
- `keyboard/`: a proposed Keyman keyboard for typing into other apps (generated, compiles, not yet tried in Keyman). See `keyboard/README.md`.
- `docs/compare-table*.png`: the paper's Tables 1–3 next to the same cells redrawn from the font's stroke definitions.

Both pages open straight from disk; no server.

## Typing

Syllables are Hepburn or kunrei romaji: `kou`, `shou`, `kyaku`, `kan`, `jukugo`. `kou`, `koo` and `kō` are all *ou*. A final *n* belongs to the next syllable if a vowel follows (`shina` is *shi na*). An apostrophe or hyphen splits a run that would be one character (`ki'chi` is *ki chi*; `kichi` is one). Anything the paper does not define (p sounds, doubled consonants) passes through as typed.

## Building

```
pip install fonttools shapely pillow
python build_font.py          # font, css, js table, data/syllables.json
python keyboard/build_kmn.py  # Keyman source (compile with kmc)
npm test                      # romanizer tests (node:test)
python keyboard/check.py      # keyboard rules vs the romanizer
python scripts/preview.py     # redraws Tables 1-3 into build/ for comparison with the scan
node scripts/coverage.js ../kanjiism/data/readings.tsv   # coverage of real on'yomi
```

## How it is made

`src/model.py` says which marks make which syllable and how it is spelled (this decides the code points: `U+E100 + 64 * initial + rime`). `src/glyphs.py` draws each mark as strokes, in the paper's own page-pixel units, traced by eye from Figs. 2–9; `build_font.py` thickens the strokes and writes the font. The shapes are faithful in kind and position, not pixel-exact; the final-sound marks of Fig. 9 are the loosest. The paper calls its design "one possible interpretation", so this is a reading of it.

The source scans are `A New Kana.pdf` on OneDrive (`rtm/papers/periods/1980s/Tokyo University/` has an OCR text layer, saved here as `source/uot-text-layer.txt`; `rtm/backups/websites/bob.myers.name/pub/` is the cleaner image scan the glyphs were read from). `source/fig*.png` are crops of the paper's figures.

## Status

Version 0.1. No licence chosen yet. The font is generated from this repo's own stroke definitions, so any licence (the Sēbō Script project uses no declared one either) is Bob's choice.
