# Typing New Kana anywhere: a Keyman keyboard

The input page in `ime/` only types into itself. To type New Kana into any other app, the proposal is a [Keyman](https://keyman.com) keyboard: it runs on Windows, macOS, Linux and phones, takes ordinary keys, and replaces what you type with New Kana characters as you go. This is the route the Sēbō Script project already identified for the same reason.

`new_kana.kmn` here is generated from the syllable table (`python keyboard/build_kmn.py`), so it cannot drift from the font. It compiles with `kmc` 18.0.255. It has **not** been installed in Keyman yet; see Status.

## How it types

Type the Sino-Japanese reading in romaji. Letters stay as letters until they complete a syllable, then they turn into the character:

| You type | You get |
|---|---|
| `k` `o` | the character *ko* |
| …then `u` | it becomes *kou* (the character grows as you add its ending) |
| `k` `y` `a` `k` `u` | *kya*, then *kyaku* |
| `s` `h` `i` | *shi* (`si` works too; so do `ti tu hu zi sya tya zya`) |
| `k` `a` `n` | *kan*; typing a vowel next (`kana`) moves the n to the next syllable: *ka* *na* |
| `k` `i` `'` `c` `h` `i` | *ki* *chi*; without the apostrophe or hyphen, `kichi` is one character |

Because the keyboard cannot look ahead, it always takes the longest character at each step, so `kokuu` types *koku* + *u*. Type `ko-kuu` for *ko* + *kuu*. The input page reads a whole run before deciding and takes the cheaper split, so the two differ in about one random two-or-three-syllable run in five hundred; see `python keyboard/check.py`.

Lowercase only so far. The long-vowel macrons (`ō`, `ū`) are accepted as spellings but need a way to type them.

## How the rules are built

Four families, all written longest context first, which is also how Keyman prefers them:

1. **Spelling.** `"sh" + "i" > <shi>`: a spelling typed from nothing.
2. **Extension.** `<ko> "k" + "u" > <koku>`: a character followed by more letters becomes the longer character whose spelling extends it. This covers long vowels, finals (*ku, ki, tsu, chi*), *ai*, *ui*, and *n*.
3. **n resplit.** `<kan> + "a" > <ka><na>`: an n-final character followed by a vowel or `y` gives its n to the next syllable.
4. **Boundary.** An apostrophe or hyphen types nothing but leaves a deadkey, so the next letters cannot extend the character before it.

About 1,150 rules in all.

## Status

- Compiles cleanly with `kmc` (the Keyman command-line compiler).
- `keyboard/simulate.py` reads the generated `.kmn` and plays typed keys through it with Keyman's longest-context-first matching. `keyboard/check.py` runs it: every one of the font's spellings types to its one character; the 23 sample jukugo and the tricky words match the input page; 1,996 of 2,000 random runs match.
- That tests the generator, not Keyman. Not yet done: install it in Keyman Developer or on Windows and type into a real app, check that Keyman's rule ordering agrees with the simulator's, and package it (`.kmp`) with the font.

## Using it

1. Install `dist/NewKana.ttf` (right-click, Install). Apps need the font to show the characters.
2. Install [Keyman for Windows](https://keyman.com/windows/), then open `new_kana.kmn` in Keyman Developer, compile, and install the keyboard. (Or build a package there: add `new_kana.kmn` and `NewKana.ttf` to a new keyboard package project.)
3. Pick *New Kana (romaji)* from the Keyman menu and type.

## Alternatives considered

- **Windows keyboard layout (MSKLC).** Maps one key to one character, so there is no *kou* growing from *ko*; the marks are too many for a key each. Rejected.
- **A system IME (Windows TSF, macOS Input Method Kit).** The most native result and by far the most work, per platform. A reasonable later step if Keyman proves too limited.
- **AutoHotkey hotstrings.** Windows only, and replacement happens after the word ends, not as you type. Fine for a personal stopgap.
- **Typing the loose marks and letting the font compose them** (OpenType ligatures or mark positioning). Elegant, but then the text holds marks rather than characters, so it does not survive a font change and the paper's one-character-per-syllable idea is lost.
