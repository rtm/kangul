# Typing Kangul anywhere: a Keyman keyboard

The input page in `ime/` only types into itself. To type Kangul into any other app, the proposal is a [Keyman](https://keyman.com) keyboard: it runs on Windows, macOS, Linux and phones, takes ordinary keys, and replaces what you type with Kangul characters as you go.

`source/kangul.kmn` here is generated from the syllable table (`python keyboard/build_kmn.py`), so it cannot drift from the font. The folder is a Keyman Developer project (`kangul.kpj`) whose package (`source/kangul.kps`) bundles the compiled keyboard, the font and the licenses into `kangul.kmp`. It compiles and packages cleanly with `kmc` 18.0.255, with warnings treated as errors. It converts in Keyman for Windows; see Status for how far that has been tried.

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
| `g` `a` `k` `k` `o` `u` | *gaq* + *kou*: the second `k` turns the first into the doubled-consonant final of *ga* (extension). `gaq` and `gaxtsu` also type it |
| `p` `a` | *pa* (extension) |

Because the keyboard cannot look ahead, it always takes the longest character at each step, so `kokuu` types *koku* + *u*. Type `ko-kuu` for *ko* + *kuu*. The input page reads a whole run before deciding and takes the cheaper split, so the two differ in about one random two-or-three-syllable run in five hundred; see `python keyboard/check.py`.

Lowercase only so far. The long-vowel macrons (`ō`, `ū`) are accepted as spellings but need a way to type them.

## How the rules are built

Five families, all written longest context first, which is also how Keyman prefers them:

1. **Spelling.** `"sh" + "i" > <shi>`: a spelling typed from nothing.
2. **Extension.** `<ko> "k" + "u" > <koku>`: a character followed by more letters becomes the longer character whose spelling extends it. This covers long vowels, finals (*ku, ki, tsu, chi*), *ai*, *ui*, and *n*.
3. **n resplit.** `<kan> + "a" > <ka><na>`: an n-final character followed by a vowel or `y` gives its n to the next syllable.
4. **Boundary.** An apostrophe or hyphen types nothing but leaves a deadkey, so the next letters cannot extend the character before it.
5. **Doubled consonant** (extension). `<ga> "k" + "k" > <gaq> "k"`: a consonant typed twice makes the first one the final of the syllable before it, and the second starts the next.

About 3,200 rules in all, most of them family 5 (every doubled-consonant syllable by each doubling letter).

## Status

- Compiles and packages cleanly with `kmc` 18.0.255: `npx @keymanapp/kmc@18.0.255 build keyboard/kangul.kpj` writes `keyboard/build/kangul.kmp` (keyboard, font, licenses; copied to `dist/kangul.kmp`).
- `keyboard/simulate.py` reads the generated `.kmn` and plays typed keys through it with Keyman's longest-context-first matching. `keyboard/check.py` runs it: every one of the font's spellings types to its one character; the sample jukugo, the tricky words and the doubled-consonant words match the input page; 1,997 of 2,000 random runs match.
- That tests the generator, not Keyman. By hand, on Windows 11 with Keyman 18.0.255, typing into Notepad produced the characters with this keyboard under its earlier name, *New Kana (romaji)*; the renamed package has been built but not yet typed with. The spellings and words above have not been checked one by one in Keyman.
- The font has no Latin letters, so in an app set to the Kangul font the letters still waiting to convert can show as nothing.

## Using it

1. Install [Keyman for Windows](https://keyman.com/windows/).
2. Double-click `dist/kangul.kmp` and choose Install. The package carries the Kangul font and installs it with the keyboard.
3. Pick *Kangul (romaji)* from the Keyman menu (or the language bar) and type, for example `toukyou daigaku` and `gakkou`. If the characters show as empty boxes, install `dist/Kangul.ttf` by hand and restart the app.

## Alternatives considered

- **Windows keyboard layout (MSKLC).** Maps one key to one character, so there is no *kou* growing from *ko*; the marks are too many for a key each. Rejected.
- **A system IME (Windows TSF, macOS Input Method Kit).** The most native result and by far the most work, per platform. A reasonable later step if Keyman proves too limited.
- **AutoHotkey hotstrings.** Windows only, and replacement happens after the word ends, not as you type. Fine for a personal stopgap.
- **Typing the loose marks and letting the font compose them** (OpenType ligatures or mark positioning). Elegant, but then the text holds marks rather than characters, so it does not survive a font change and the paper's one-character-per-syllable idea is lost.
