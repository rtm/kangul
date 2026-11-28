# New Kana: the recovered symbol set

Recovered by reading the paper's glyph pages (pp. 10–12 for the definitions, pp. 14–16 for the tables) in the bob.myers.name copy, which is a cleaner bilevel scan than the Tokyo University one. The prose came from the Tokyo University copy, which carries an OCR text layer (the vault note says it does not; it does, though the glyphs themselves are only in the images). The machine-readable form is [symbols.json](symbols.json); the questions I could not settle from the scan are in [open-questions.md](open-questions.md).

The paper calls its design "nothing more than one possible interpretation" of the statistical constraints (p. 10), so this is a proposal for a family of shapes, not a canon of fixed forms.

## How a character is built

One tall character per Sino-Japanese syllable, written top to bottom:

1. an optional **n hook** on top, standing for a final *n*
2. the **initial** (an *initial mark* ending in a vertical downstroke)
3. the **vowel mark**, whose downstroke continues straight down from the initial's
4. an optional **final** mark placed after the vowel: *i*, *ku*, *ki*, *tsu*, *chi*

Foreign loanwords stay in katakana; particles, endings and native words go to hiragana; only Chinese loanwords use the new kana (p. 3).

## Initials (Figs. 2, 3)

| Mark | Sound | Shape | PUA |
|---|---|---|---|
| A | none | small loop on top of the stem, like ρ | U+E000 |
| K | *k* | bare vertical stem | U+E001 |
| S | *s* | bar sloping down to the left from the stem top | U+E002 |
| T | *t* | short horizontal bar to the right near the top | U+E003 |
| N | *n* | short left vertical joined to the stem top by a diagonal | U+E004 |
| H | *h* | two parallel stems | U+E005 |
| M | *m* | two short horizontal bars crossing the stem | U+E006 |
| R | *r* | top bar with a diagonal back to the stem | U+E007 |
| Y | *y* | an arc crossing the stem | U+E008 |
| W | *w* | loop around the stem's lower end with a sweeping tail; carries its own vowel (*wa* only) | U+E009 |
| G Z D B | *g z d b* | K S T H plus the two nigori ticks | U+E00A–E00D |

K and S are the simplest because they are the most frequent initials. T and M borrow a bar from katakana *to* and hiragana *ma*.

## Vowel marks (Figs. 4, 6)

| Mark | Sound | Shape | PUA |
|---|---|---|---|
| A | *a* | stem through an ellipse, S-shaped flick across its right side | U+E010 |
| I | *i* | stem curling into a three-quarter bowl | U+E011 |
| U | *u* (no lengthening) | the UU mark with its bar turned down into a vertical stroke | U+E012 |
| E | *e* (no final) | the EI mark with a vertical stroke dropped from its right tip | U+E013 |
| O | *o* (no lengthening) | the OU mark with a vertical stroke dropped from its diagonal's tip | U+E014 |
| UU | *uu* | stem, small oval at lower left, bar to the right | U+E015 |
| EI | *ei* | stem with a shallow V branching off to the right | U+E016 |
| OU | *ou* | stem ending in a rising diagonal | U+E017 |

*ou*, *ei*, *uu* are the standard forms because they are the commonest endings; the plain *o*, *e*, *u* are made by adding a vertical stroke, the "final sound remover" (Fig. 6). *a* and *i* have no such pair because no particular final dominates them.

## Small ya, yu, yo (Fig. 7)

A small loop on the vowel mark. On the *a*, *uu* and *ou* marks it sits at the top right; on the remover forms *u* and *o* it goes at the bottom.

| Mark | Sound | PUA |
|---|---|---|
| -YA | *ya* | U+E020 |
| -YU | *yu* | U+E021 |
| -YO | *yo* | U+E022 |
| -YUU | *yuu* | U+E023 |
| -YOU | *you* | U+E024 |

## Final sounds (Fig. 9) and the n hook (Fig. 8)

| Mark | Sound | PUA |
|---|---|---|
| ..I | *i* (as in *ai*, *ui*) | U+E030 |
| ..KU | *ku* | U+E031 |
| ..KI | *ki* | U+E032 |
| ..TSU | *tsu* | U+E033 |
| ..CHI | *chi* (very rare, as in *hachi*) | U+E034 |
| n hook | final *n* | U+E040 |
| nigori | voicing ticks | U+E041 |

The n hook sits on top of the first stroke of the initial. It replaces any other final, and with *uu*, *ei*, *ou* it also removes the lengthening, so *un*, *en*, *on* are written on the UU, EI, OU marks (p. 12). Nothing beginning with *y* takes it.

## Rules (pp. 10–12)

- Each initial ends in a vertical downstroke that runs straight into the vowel mark's downstroke.
- Final marks come after the vowel; the n hook goes on top.
- *ei* already contains its final *i*; *ou* and *uu* contain the lengthening *u*.
- Characters were chosen so the most frequent sounds get the simplest shapes, the marks stay distinguishable under distortion, and none looks like hiragana or katakana (p. 3, goals 1–6).

## What the paper shows, and what the font adds

The paper draws 125 characters in Tables 1–3 (44 standard, 40 diphthong, 41 with n) and says they are "some, but not all" of what the rules give. The font fills out the grid by the same rules: 10 initials plus the 4 nigori forms by up to 50 rimes (vowel, vowel+n, vowel+final, small ya/yu/yo with and without final), 580 characters in all. The input page and the font's `data/syllables.json` list each, with its spelling.

Coverage against the on'yomi in the Kanjiism readings list: 296 of its 307 distinct readings (2,345 of 2,356 kanji readings) are a single New Kana character. The rest are things the paper does not define: nine doubled-consonant readings (*gaxtsu* and the like), *pa*, and *wai*, *waku*.
