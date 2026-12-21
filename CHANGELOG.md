# Changelog

## Unreleased

- Every mark is redrawn from ruled geometry in place of pen handwriting: true vertical stems, level bars, circle and ellipse arcs, one stroke width, flat ends, and one baseline cut for every stroke that reaches the foot. Curves are fitted exactly, so they stay smooth at any size. Which strokes make up each mark is unchanged, and so are the code points; the earlier handwriting can still be built with `KANGUL_PEN=hand python build_font.py`, though its curves are now fitted less closely than in 0.5.0.
- The small *ya*, *yu*, *yo* are the plain mark exactly, with one small loop tied in the end of its last line (after *yu* and *yo* the line flows into a loop that rests on the baseline). With a final, the loop stays on the vowel mark and the final follows it.
- *dakuten* and *handakuten* follow the kana: two short steep strokes, and a small open ring.
- The *n* initial is a sharp zigzag, so it differs from the *n* hook, which is a round cup. On *s* and *r* the cup is cut into the left end of the sweep or the bar.
- The little tsu is a small hiragana tsu standing at the right of the syllable, on the baseline, in place of a loop on the end of the vowel mark. That loop would have been the same shape as the y loop (*uq* against *kyu*).
- *h* (and *b*, *p*) have more room between their two vertical lines, so they stay apart at text size.
- The *s* mark is the paper's shallow sweep: it starts low on the left and rises into the top of the stem, bowed so that it climbs a little faster as it arrives, in place of a slanted stroke with a hook. With the *n* hook, the cup leads into the start of the sweep, as it leads into the bar of *r*.
- The final marks (*ku*, *ki*, *tsu*, *chi*) are drawn about 20% larger, with a little more room beside the vowel mark.
- Everything stands on one baseline, the foot of the stem. The finals (*i*, *tsu*, *ku*, *chi*) are scaled to end on it, and the *e*, *o* and *yo* marks stop there too; none hangs below it any more. The *i* and *tsu* finals are redrawn from straight lines and round arcs, and the finals are wider to stay open.
- Each character has more space on both sides (140 font units, up from 85), so it stands apart from the kanji and kana next to it.

## 0.5.0

- Every mark redrawn as pen handwriting: the stem runs straight on into its vowel, no line is ruled, corners are turned rather than cut, and strokes ease off where the pen leaves the paper. The paper's plotter shapes are no longer followed; which strokes make up each mark is unchanged, and so are the code points.
- The *n* hook is joined to its character everywhere, including after *h*, *b* and *p*.
- *n* is wider, so *ni* is easier to read.
- The little tsu is now a loop on the syllable as it is said (*ga* in *gakkou*, *ju* in *juppon*). It replaces the separate doubled-consonant final; each such syllable is still one character (*gaq*), with the same code points as in 0.4. Type `gakkou` or `gaqkou`.
- Characters stand as tall as the kanji beside them (they were about half that), with even space on both sides and a pen as heavy as the hiragana's.
- The Keyman keyboard is gone: switching input mode in the middle of a sentence is too awkward to type with. Kangul is typed through Japanese input instead, with `dist/kangul-ime.txt`, a Microsoft IME user dictionary (three words to start with).
- Before a final, the top bar always starts at the stem (it stopped short, or was missing after *ya*), and after *wa* it leaves from the loop instead of floating.

## 0.4.0

- The project is now **Kangul**; the paper calls the script New Kana. The font is `Kangul.ttf` (family *Kangul*), the keyboard is *Kangul (romaji)* in `dist/kangul.kmp`, and the script and style files are renamed to match. Code points are unchanged, so existing text shows correctly in the new font. If you installed the New Kana font or keyboard, remove it and install the new one.

## 0.3.0

- *a* and *uu* (and the *u* built on it) redrawn to Fig. 4: *a* is a single bowl with a tick and a tail, and the *uu* stem curls round into its bar instead of crossing a separate oval.
- Every character the paper draws compared side by side with its scan, and redrawn where it differed: the nigori strokes (longer and farther apart), the *n* hook (a cup at the top left of the initial; no doubled stroke before *a*), the *r*, *y*, *w* and vowel-only initials, the *i*, *e*, *ei*, *you*, *yu* and *yo* marks, and where finals sit after *ui*.
- Finals in combinations the paper does not draw given more room, so they no longer run into *i*, *u*, *e* or *o*.
- Nigori are now two straight strokes, closer to each other and farther from the stem (the scan turns their tails down).
- *h* (and *b*, *p*): the left stem stands clear of the vowel mark instead of touching its loop.
- The *ku* final's two arms meet in a single point above the stem; the slot between them clogged.
- Finals join their vowel: after *i* the bowl's end carries up into the final's bar, and after *yu* and *yo* the bar starts on the upright. It used to float beside them.
- Every curved stroke is now drawn as Bézier curves and the font stores true curves, not polygons; it is also smaller.
- The *n* hook is a rounded, handwritten cup (the paper draws it nearly square).
- *h* (and *b*, *p*): the two stems are as close as in the paper wherever the vowel mark leaves room, and the *n* cup stands free of the left one (the paper joins them).
- The *u* and *e* mapping is unchanged: it follows Fig. 4 (*e* is the *ei* shape plus the vowel remover, *u* the *uu* shape plus the remover).
- The Keyman keyboard has now been run: it converts in Notepad on Windows 11 with Keyman 18.0.255.

## 0.2.0

- Decisions recorded for every question the paper leaves open (`data/decisions.md`, replacing `open-questions.md`).
- **Extensions**, marked as not the paper's: p sounds (handakuten), a doubled-consonant final (`gaq`, typed as `gakkou`, `ippon`, `xtsu`), `wai` and `waku`. The font grows from 580 to 730 characters; every existing code point is unchanged. All 307 distinct on'yomi readings tested are now one character each.
- Final-sound marks redrawn from the centerlines of the Fig. 9 scan, at the size and position they have in Table 2's *ai* and *ui*; the *a* mark drops its flick before a final, as in Table 2.
- Each syllable in `data/syllables.json` says whether it comes from the paper, its rules, or an extension; the specimen marks the difference.
- Keyman keyboard: doubled-consonant rules, a Keyman project and package (`dist/new_kana.kmp`) that includes the font.
- Licenses: SIL OFL 1.1 for the font, MIT for everything else.
- Tests: 13 to 22.

## 0.1.0

- Recovered symbol set, 580-syllable Private Use Area font, specimen page, romaji input page, generated Keyman keyboard source.
