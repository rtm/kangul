# Design decisions

The paper (pp. 10–16) defines the marks and draws 125 characters. It leaves some things open and does not cover others. Each is settled here by the paper's own logic and by consistency across the system, with the reason, how sure it is, and where the one-line change lives.

Three kinds of claim are kept apart:

- **Evidence**: read from the paper's text, figures or tables.
- **Inference**: follows from the paper's rules.
- **Guess**: nothing in the paper decides it; chosen for appearance or consistency. These are marked **(guess)**.

## What the paper leaves open

### 1. Table 1's column headings E and U are swapped (evidence)

Table 1 labels its columns A, I, E, U, O. The column labeled E holds the oval-with-down-bar mark, which Fig. 6 and Table 3 give to *u*; the column labeled U holds the V-with-down-stroke mark, which they give to *e*. Three things agree: Table 3's headings run A I U E O; Fig. 6 lists the remover forms as U, E, O; and in the Y row the filled cells are *ya*, *yu*, *yo* (there is no *ye*), with *yu* under the heading E.

**Decision:** a typo in the paper. The font follows the glyphs. Nothing to change in code; the heading order is only a label.

### 2. Where the final marks go (evidence for *ai* and *ui*, inference for the rest)

Fig. 9 draws each final with a dotted lead-in. The 300 dpi scan of Table 2 shows what the lead-in means: in *ai* and *ui* the final's top bar is a continuation of the vowel mark, level with the top of the *a* ellipse (and of the *uu* mark's own bar), and the curve hangs from it about nine pixels clear of the vowel. In *ai* the *a* stroke has no tail; only the tick it starts from shows above the bar. So the lead-in is the connection to the vowel mark, not a separate stroke.

**Decision:**

- Finals that lead in at the top (*i*, *ku*, *tsu*, *chi*) start level with the top of the vowel mark (y = 85 page pixels) and run as a bar from the vowel mark to where their own shape begins. The *ki* mark, whose lead-in is at the bottom in Fig. 9, starts level with the bottom of the vowel mark (the stem's end).
- The *a* mark drops its tail whenever it takes a final (the Table 2 *ai* rule, applied to *aku*, *aki*, and the rest).
- The five marks are the centerlines of Fig. 9 (`scripts/trace_fig9.py`), drawn 0.85 wide and 0.66 tall of the figure, which is the size they have beside a vowel in the *ai* and *ui* cells.
- After the *e* and *o* marks, whose own strokes end at the right, the bar starts at that end instead of at the stem, so it does not cross them.

Only *ai* and *ui* are drawn in the paper; everything else about placement is **inference** from those two cells. The *ki* placement (bottom lead-in, small rising shape) rests on Fig. 9 alone **(guess)**.

**To change:** `FINAL_TOP_Y`, `FINAL_GAP`, `FINAL_SX`, `FINAL_SY`, the `top_attach` and `bottom_attach` values on the vowel marks, and `final_lines` on the vowel marks, all in `src/glyphs.py`.

### 3. *u*, *e*, *o* before a consonant final (inference)

Page 10: the standard marks *uu*, *ei*, *ou* carry the lengthening; a mark that removes it gives plain *u*, *e*, *o*, and "the final sound remover" is how one writes *o* without its *u*. A consonant final is not the lengthening, so *oku* needs plain *o*, and *ouku* would be a different word.

**Decision:** *oku* is O (with the remover stroke) plus ..KU; *eki* is E plus ..KI; *utsu* is U plus ..TSU. The same holds for the doubled consonant (extension 1). No table draws one, but the rule leaves no other reading.

**To change:** the vowel marks used in `_rimes()` in `src/model.py`.

### 4. *ui* (evidence for the form, inference for the blanks)

Table 2 draws *ui* as the *uu* mark with ..I, not the remover form *u* with ..I. That differs from item 3, but it is what the table shows, and page 10 supports it: *i* after *u* is a short final that "needs to be able to be easily written after vowel 'u'", which the *uu* mark's own bar does by simply running on into the ..I bar.

**Decision:** copy the table: *ui* is UU plus ..I. Table 2 leaves *nui*, *hui* and *mui* blank. The font draws them: *mui* occurs (無為), and a gap in a grid only makes the rule harder to learn. They are the one place the font draws a *ui* the paper leaves out.

**To change:** the `ui` line in `_rimes()`, and `source()` in `src/model.py` for which cells count as drawn in the paper.

### 5. Small *ya*, *yu*, *yo* with *n* (*jun*, *shun*: 15 readings) (inference)

The paper rules out *n* after an *initial* y ("no sound beginning with y ends in n") but says nothing about *jun*, which begins with z and has a small *yu*. Its rule for *n* is that the hook acts as a final remover with *uu*, *ei* and *ou*.

**Decision:** *jun* is the *yuu* mark with the n hook, which the hook turns into *yun*, on the same principle as plain *un*. Only *yun* exists; *kyan*, *kyon* and the like are not Sino-Japanese and are not defined.

**To change:** the `yun` line in `_rimes()`.

## Extensions: not the paper's

Everything here is an addition so that ordinary Sino-Japanese can be written. All are marked as extensions in the data (`"source": "extension"`), in the specimen (tinted cells) and in `data/symbols.json`. New code points are appended after the paper's, so none of the paper's characters moved.

E1–E3 are settled as drawn, shapes included.

### E1. Doubled consonants (small tsu) (design)

Sino-Japanese doubles a consonant only where a final (*ku*, *ki*, *tsu*, *chi*) meets a voiceless consonant: *gakkou*, *ippon*, *shuppatsu*. The syllable that carries it is still one syllable, and the Kanjiism readings list has eight of them standing alone (*gaxtsu*, *haxtsu*, ...).

**Decision:** a new final mark, **..Q**, a bar with a short stroke hanging from its middle, after the vowel mark like any other final. It is a final in the model, so it takes the plain vowel marks (item 3) and all initials. One character per syllable is kept: *gakkou* is two characters, *ga*+..Q and *kou*. Typing: `gaq`, `gaxtsu`, `galtu`, or the usual doubled letter (`gakkou`, `ippon`, `matcha`).

The mark's **shape is a guess**: it is a distinct, easy stroke, unlike the five finals and unlike the T initial. The decision that the doubled consonant is a final rather than a separate character is **inference** from the paper's one-syllable, one-character design.

**To change:** the `"q"` entry in `FIG9` (`src/glyphs.py`) for the shape; `DOUBLED` and `DOUBLING` in `src/model.py` for how it is spelled.

### E2. P sounds (design)

The paper has nigori ticks only. Hiragana and katakana write *p* as *h* with a small circle.

**Decision:** the *h* mark with a small circle in the nigori position (**handakuten**), giving the **p** initial. Circle size and position **(guess)**; the choice of *h* as the base is the kana convention.

**To change:** `HANDAKUTEN` in `src/glyphs.py`.

### E3. *wai* and *waku* (design)

The W mark carries its own *a*, and the paper shows *wa* and *wan* only. The Kanjiism readings need *wai* (歪) and *waku* (惑).

**Decision:** W takes ..I and ..KU like any other vowel-carrying mark, joined at the top of the loop. No other W syllables (*wi*, *we*, *wo* are archaic and *wo* is a hiragana particle; *watsu*, *wachi* do not occur).

**To change:** `legal()` in `src/model.py`.

### E4. Not added

- **Foreign sounds** (*fa*, *ti*, *vu*, ...) and **native Japanese**: the paper keeps katakana and hiragana for them (p. 3).
- **Small ya/yo with n** (*kyan*, *kyon*): not Sino-Japanese, so only *yun* exists.
- **Lengthened *a*, *i*, *e*:** the paper has no mark; *aa*, *ii*, *ee* do not occur in Sino-Japanese.
- **Punctuation, digits, Latin text:** pass through unchanged.

Coverage against the on'yomi in the Kanjiism readings list: 307 of 307 distinct readings (2,356 of 2,356 kanji readings) are a single New Kana character (`node scripts/coverage.js ../kanjiism/data/readings.tsv`).

## Still drawn by eye

- The shapes of the vowel and small *ya*, *yu*, *yo* marks (from Figs. 4, 6 and 7), the *y* arc, the direction of the *r* diagonal, where the n hook goes on *s* and *r* (on the first stroke, as the paper says), and the length of the second stem of *h* in the combinations. All read from the Figures and Tables at 260 dpi.
- The statistical diagrams (Dia. 1–7) are bar charts with no legible counts; none of the numbers were recovered.
- `kana-mat.pl` is a generic adjacent-character bigram counter. Nothing in it classifies pronunciations by initial, vowel and final, which is what the paper's analysis does, so its link to the paper is unconfirmed.
