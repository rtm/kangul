# Open questions for Bob

Things the scan could not settle, with what the font does for now. Each is a one-line change to confirm or reverse.

## Needs your eye

1. **Table 1's column headings look swapped.** The column labeled *E* holds the Fig. 6 mark for *u* (oval with a downturned bar), and the column labeled *U* holds the mark for *e*; the *Y* row confirms it (*ya*, *yu*, *yo* are filled, *ye* is empty, and the filled cell is under the *E* heading). Table 3 has them in the order *A I U E O*. The font follows the glyphs and Table 3. Typo in the paper, or a different intent?
2. **How final sounds are placed.** Fig. 9 draws each final with a dotted lead-in, and Table 2 shows only ..I placed (to the right of the vowel mark, level with its top). ..KU, ..KI, ..TSU and ..CHI are never shown after a vowel; the font sets them the same way as ..I (bar at the top, except ..KI, which stands on a baseline at the bottom). Is that how you drew them?
3. **u, e, o before a consonant final.** The paper's logic (p. 10) is that the plain *u*, *e*, *o* (with the vertical remover stroke) are the forms to use when something other than the lengthening follows, so *oku* is O plus ..KU, *eki* is E plus ..KI. No table shows one. Correct?
4. **ui.** Table 2 draws *ui* as the *uu* mark (oval plus bar) with ..I, not the remover form *u* with ..I. The font copies the table. The cells for *nui*, *hui* and *mui* are blank in Table 2; the font draws them anyway.
5. **Small ya/yu/yo plus n** (*jun*, *shun*: 15 readings). The paper rules out *n* only after an initial *y* and does not mention this. The font writes it as the *yuu* mark with the n hook, on the same principle as plain *un*.

## The paper does not cover

6. **Doubled consonants** (*gaxtsu*-type readings in the Kanjiism data, nine of them; the *ippon* kind of sound change). No mark for the small *tsu*.
7. **P sounds** (*pa*, and the *p* that *hon* becomes in *ippon*). Only the nigori forms are defined, no handakuten.
8. ***wai*, *waku*.** The W mark carries its own *a*, and the paper shows only *wa* and *wan*.
9. **Foreign sounds and kana outside Sino-Japanese** are out of scope by design.

## Details drawn by eye

- The *a* mark's flick, the *y* arc, the direction of the *r* diagonal, where the n hook goes on *s* and *r* (on the first stroke, as the paper says), and the length of the second stem of *h* in the combinations. All read from the Figures and Tables at 260 dpi.
- The statistical diagrams (Dia. 1–7) are bar charts with no legible counts; none of the numbers were recovered.
- `kana-mat.pl` is a generic adjacent-character bigram counter (reads lines of text, counts pairs, prints `pair=count`). Nothing in it classifies pronunciations by initial, vowel and final, which is what the paper's analysis does, so the link to the paper stays unconfirmed.
