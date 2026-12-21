# Kangul: the recovered symbol set

Recovered by reading the paper's glyph pages (pp. 10–12 for the definitions, pp. 14–16 for the tables) in a cleaner bilevel scan of the paper; the prose came from the University of Tokyo copy, which carries an OCR text layer. The machine-readable form is [symbols.json](symbols.json); what the paper leaves open, and the extensions added beyond it, are decided in [decisions.md](decisions.md).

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
| A | none | stem curling over into an open loop, like ρ | U+E000 |
| K | *k* | bare vertical stem | U+E001 |
| S | *s* | bar sloping down to the left from the stem top | U+E002 |
| T | *t* | short horizontal bar to the right near the top | U+E003 |
| N | *n* | short left vertical joined to the stem top by a diagonal | U+E004 |
| H | *h* | two parallel stems | U+E005 |
| M | *m* | two short horizontal bars crossing the stem | U+E006 |
| R | *r* | top bar with a diagonal back toward the stem; neither reaches the other | U+E007 |
| Y | *y* | an arc crossing the stem | U+E008 |
| W | *w* | an e-shaped loop across the stem's lower end, with a sweeping tail; carries its own vowel (*wa*; the paper adds only *wan*) | U+E009 |
| G Z D B | *g z d b* | K S T H plus the two nigori ticks | U+E00A–E00D |

K and S are the simplest because they are the most frequent initials. T and M borrow a bar from katakana *to* and hiragana *ma*.

## Vowel marks (Figs. 4, 6)

| Mark | Sound | Shape | PUA |
|---|---|---|---|
| A | *a* | one curved stroke over the stem: from a tick at the upper right down to the stem's foot, round the left side, over the top and out into a tail | U+E010 |
| I | *i* | straight stem, a corner down to the left, then a three-quarter bowl | U+E011 |
| U | *u* (no lengthening) | the UU loop with its bar turned down into a vertical stroke | U+E012 |
| E | *e* (no final) | the EI mark with a vertical stroke dropped from its right tip | U+E013 |
| O | *o* (no lengthening) | the OU mark with a vertical stroke dropped from its diagonal's tip | U+E014 |
| UU | *uu* | a loop down and to the left from the stem, coming back up to cross the stem | U+E015 |
| EI | *ei* | a zigzag from the stem: up, down to a flat foot, and up again | U+E016 |
| OU | *ou* | stem ending in a rising diagonal | U+E017 |

*ou*, *ei*, *uu* are the standard forms because they are the commonest endings; the plain *o*, *e*, *u* are made by adding a vertical stroke, the "final sound remover" (Fig. 6). *a* and *i* have no such pair because no particular final dominates them.

## Small ya, yu, yo (Fig. 7)

A small loop tied in the end of the vowel mark's last line; the plain mark is otherwise unchanged. On *u* and *o* the line flows into a loop that rests on the baseline.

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

Fig. 9 draws each final with a dotted lead-in; in Table 2's *ai* and *ui* the lead-in is the bar that joins the final to the vowel mark, level with the vowel mark's top (for ..KI, its bottom). The marks here are the centerlines of the Fig. 9 scan.

### Extensions (not in the paper)

| Mark | Sound | Shape | PUA |
|---|---|---|---|
| P | *p* | H plus a small circle in the nigori position (handakuten) | U+E00E |
| handakuten | the circle itself | | U+E042 |

*wai* and *waku* (W plus ..I and ..KU) are also extensions, and so is the little tsu: a short syllable (*ga*, *ju*, *i*) followed, inside the same character, by a small hiragana tsu at the right. It is a character of its own (*gaq*), not a mark. See [decisions.md](decisions.md).

The n hook is a cup at the top left of the initial's first stroke (cut into the bar on s and r, standing free beside the left stem of h). It replaces any other final, and with *uu*, *ei*, *ou* it also removes the lengthening, so *un*, *en*, *on* are written on the UU, EI, OU marks (p. 12). Nothing beginning with *y* takes it.

## Rules (pp. 10–12)

- Each initial ends in a vertical downstroke that runs straight into the vowel mark's downstroke.
- Final marks come after the vowel; the n hook goes on top.
- *ei* already contains its final *i*; *ou* and *uu* contain the lengthening *u*.
- Characters were chosen so the most frequent sounds get the simplest shapes, the marks stay distinguishable under distortion, and none looks like hiragana or katakana (p. 3, goals 1–6).

## What the paper shows, and what the font adds

The paper draws 125 characters in Tables 1–3 (44 standard, 40 diphthong, 41 with n) and says they are "some, but not all" of what the rules give. The font fills out the grid by the same rules (455 more characters: 10 initials plus the 4 nigori forms by up to 50 rimes: vowel, vowel+n, vowel+final, small ya/yu/yo with and without final) and adds 150 for the extensions (the p row, the doubled-consonant final, *wai*, *waku*): 730 characters in all. `data/syllables.json` lists each, with its spelling and whether it comes from the paper, its rules, or an extension.

Coverage against a list of on'yomi readings: all 307 distinct readings (2,356 kanji readings) are a single Kangul character; without the extensions, 296 of 307 were.
