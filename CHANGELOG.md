# Changelog

## Unreleased

- *a* and *uu* (and the *u* built on it) redrawn to Fig. 4: *a* is a single bowl with a tick and a tail, and the *uu* stem curls round into its bar instead of crossing a separate oval.

## 0.2.0

- Decisions recorded for every question the paper leaves open (`data/decisions.md`, replacing `open-questions.md`).
- **Extensions**, marked as not the paper's: p sounds (handakuten), a doubled-consonant final (`gaq`, typed as `gakkou`, `ippon`, `xtsu`), `wai` and `waku`. The font grows from 580 to 730 characters; every existing code point is unchanged. All 307 distinct on'yomi readings in the Kanjiism list are now one character each.
- Final-sound marks redrawn from the centerlines of the Fig. 9 scan, at the size and position they have in Table 2's *ai* and *ui*; the *a* mark drops its flick before a final, as in Table 2.
- Each syllable in `data/syllables.json` says whether it comes from the paper, its rules, or an extension; the specimen marks the difference.
- Keyman keyboard: doubled-consonant rules, a Keyman project and package (`dist/new_kana.kmp`) that includes the font.
- Licenses: SIL OFL 1.1 for the font, MIT for everything else.
- Tests: 13 to 22.

## 0.1.0

- Recovered symbol set, 580-syllable Private Use Area font, specimen page, romaji input page, generated Keyman keyboard source.
