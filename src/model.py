"""The Kangul inventory and its composition rules, as recovered from the paper.

A Kangul syllable is one tall character built from marks, in this order along
the column (paper, pp. 10-12):

    [n hook]   a small cup on top of the initial, standing for a final n
    initial    A (no consonant), K S T N H M R Y W, plus nigori G Z D B
    vowel      a mark that continues straight down from the initial's stem
    [final]    a mark placed after the vowel: i, ku, ki, tsu, chi

This module only decides which marks make which syllable and how it is spelled
in romaji. The marks themselves are drawn in glyphs.py.
"""

from dataclasses import dataclass

# Initial consonants, in the order of the paper's Fig. 2, then the nigori forms of Fig. 3, then the
# p sounds (an extension: the paper defines no handakuten). New initials go at the end so that the
# code points of everything earlier never change.
INITIALS = ["", "k", "s", "t", "n", "h", "m", "r", "y", "w", "g", "z", "d", "b", "p"]
NIGORI = {"g": "k", "z": "s", "d": "t", "b": "h"}     # voiced form -> its plain base mark
SEMIVOICED = {"p": "h"}                                 # extension
BASE_MARK = {**NIGORI, **SEMIVOICED}                    # modified initial -> the plain mark it is drawn on
DIACRITIC = {**{i: "nigori" for i in NIGORI}, **{i: "handakuten" for i in SEMIVOICED}}
PALATALIZABLE = set("k s t n h m r g z b p".split())   # the small ya/yu/yo can follow these
FINALS = ["ku", "ki", "tsu", "chi"]                     # consonant finals (paper's Fig. 9, less the plain i)
# Extension: the little tsu. The syllable keeps its full spelling and a loop mark follows it.
TSU_MARK = 0xE035
TSU_SPELLINGS = ["q", "xtsu", "xtu", "ltsu", "ltu"]     # typed after the syllable: gakuqkou, ichixtsupon
DOUBLING = "kstp"                                       # typed twice, these clip the syllable before (gakkou)
VOWELS = ["a", "i", "u", "e", "o"]


@dataclass(frozen=True)
class Rime:
    """What follows the initial: a vowel mark, optional small ya/yu/yo, optional final or n."""
    key: str          # romaji tail, e.g. "ou", "aku", "yuu"
    vowel: str        # mark id: A I U E O UU EI OU
    palatal: bool = False
    final: str = ""   # "", "i", "ku", "ki", "tsu", "chi"
    n: bool = False


def _rimes():
    rimes = []
    # Vowel alone: a and i are the standard marks; u, e, o in their plain forms are the
    # "final sound remover" forms, uu, ei, ou the standard (elongated) ones.
    for v in VOWELS:
        rimes.append(Rime(v, v.upper()))
    rimes += [Rime("uu", "UU"), Rime("ei", "EI"), Rime("ou", "OU")]
    # Terminal n: the n hook on the vowel mark. With u, e, o the hook itself removes
    # the elongation, so the uu/ei/ou marks are used (paper p. 12).
    n_vowel = {"a": "A", "i": "I", "u": "UU", "e": "EI", "o": "OU"}
    for v in VOWELS:
        rimes.append(Rime(v + "n", n_vowel[v], n=True))
    # Final i: only after a and u in Japanese, and the paper draws ui on the uu mark (Table 2).
    rimes += [Rime("ai", "A", final="i"), Rime("ui", "UU", final="i")]
    # Consonant finals, after the plain vowel marks (the remover forms for u, e, o).
    for v in VOWELS:
        for f in FINALS:
            rimes.append(Rime(v + f, v.upper(), final=f))
    # Small ya/yu/yo after a consonant (Fig. 7), alone or with a final.
    rimes += [Rime("ya", "A", palatal=True), Rime("yu", "U", palatal=True), Rime("yo", "O", palatal=True),
              Rime("yuu", "UU", palatal=True), Rime("you", "OU", palatal=True)]
    for v in "auo":
        for f in ("ku", "ki", "tsu"):
            rimes.append(Rime("y" + v + f, v.upper(), palatal=True, final=f))
    # Small ya/yu/yo with terminal n (jun, shun). The paper rules out n after the *initial* y and
    # does not mention this case; the n hook turns the yu mark into yuu, as it does for plain u.
    rimes.append(Rime("yun", "UU", palatal=True, n=True))
    return rimes


RIMES = _rimes()            # slots 50-57 held a doubled-consonant final in 0.4; don't reuse them lightly
RIME_INDEX = {r.key: i for i, r in enumerate(RIMES)}
assert len(RIMES) <= 64, "the code point scheme gives each initial 64 slots"

SYLLABLE_BASE = 0xE100     # syllables: SYLLABLE_BASE + initial_index * 64 + rime_index
COMPONENT_BASE = 0xE000    # loose marks, for reference and teaching


def legal(initial, rime):
    """Which initial+rime pairs exist, following the rows of the paper's tables."""
    if initial == "w":
        return rime.key in ("a", "an", "ai", "aku")          # the paper shows wa and wan; wai and waku are an extension
    if initial == "y":
        return rime.key in ("a", "u", "o", "uu", "ou", "ui", "aku", "oku")
    if rime.palatal:
        return initial in PALATALIZABLE
    return True


PAPER_COLUMNS = {"a", "i", "u", "e", "o", "ai", "uu", "ui", "ei", "ou", "an", "in", "un", "en", "on"}
PAPER_ROWS = ["", "k", "s", "t", "n", "h", "m", "r", "y", "w"]


def source(initial, rime):
    """Where a syllable comes from: "paper" (drawn in Tables 1-3), "rules" (follows from the paper's
    rules but is not drawn there) or "extension" (needs something the paper does not define)."""
    if initial == "p" or (initial == "w" and rime.key in ("ai", "aku")):
        return "extension"
    drawn = (initial in PAPER_ROWS and rime.key in PAPER_COLUMNS and legal(initial, rime)
             and not (initial in ("n", "h", "m") and rime.key == "ui"))     # Table 2 leaves these three blank
    return "paper" if drawn else "rules"


# --- romaji spelling ----------------------------------------------------------------

_ONSET_SPECIAL = {("s", "i"): "shi", ("t", "i"): "chi", ("t", "u"): "tsu", ("h", "u"): "fu", ("z", "i"): "ji"}
_PALATAL_ONSET = {"s": "sh", "t": "ch", "z": "j"}


def spellings(initial, rime):
    """(canonical spelling, [typing aliases]) for one syllable."""
    k = rime.key
    if rime.palatal:
        glide = k[1]                       # a, u or o
        tail = k[2:]                       # what follows the glide vowel
        if initial in _PALATAL_ONSET:
            head = _PALATAL_ONSET[initial] + glide
            kunrei = {"s": ["sy"], "t": ["ty"], "z": ["zy", "jy"]}[initial]
            kunrei = [g + glide for g in kunrei]
        else:
            head = initial + "y" + glide
            kunrei = []
        canon = head + tail
        aliases = [a + tail for a in kunrei]
    else:
        onset = initial
        first = k[0]
        canon = _ONSET_SPECIAL.get((initial, first), None)
        if canon is not None:
            canon += k[1:]
        else:
            canon = onset + k
        aliases = []
        if (initial, first) in _ONSET_SPECIAL:
            kun = initial + k            # si, ti, tu, hu, zi
            if kun != canon:
                aliases.append(kun)
    # Long vowels typed doubled or with a macron.
    for src, extra in (("ou", ["oo", "ō", "ô"]), ("uu", ["ū", "û"])):
        if canon.endswith(src):
            aliases += [canon[:-2] + e for e in extra]
    return canon, aliases


def takes_tsu(rime):
    """Can the syllable be cut short? Endings ku, ki, tsu, chi, and long u and o (juu in juppun)."""
    return rime.final in FINALS or (not rime.final and not rime.n and rime.vowel in ("UU", "OU"))


def clipped_by(initial, rime, consonant):
    """Which fuller syllable is meant when a short one is followed by a doubled consonant.

    "gakkou" does not say whether the first character is gaku or gaki, so this takes the usual one:
    ichi and nichi; hatsu; eki, seki, teki; otherwise ku before k and tsu before s, t, p.
    Returns a rime key, or None.
    """
    plain = rime.key
    if plain not in ("a", "i", "u", "e", "o", "ya", "yu", "yo"):
        return None
    if plain == "i" and initial in ("", "n"):
        first = "chi"
    elif consonant != "k" or (plain == "a" and initial == "h"):
        first = "tsu"
    else:
        first = "ki" if plain == "e" else "ku"
    for final in (first, "ku", "tsu", "ki", "chi"):
        full = RIME_INDEX.get(plain + final)
        if full is not None and legal(initial, RIMES[full]):
            return plain + final
    return None


def codepoint(initial, rime):
    return SYLLABLE_BASE + INITIALS.index(initial) * 64 + RIME_INDEX[rime.key]


def syllables():
    """Every syllable in the font, with its code point and romaji spellings."""
    out = []
    for ini in INITIALS:
        for rime in RIMES:
            if not legal(ini, rime):
                continue
            canon, aliases = spellings(ini, rime)
            entry = {"initial": ini, "rime": rime.key, "romaji": canon, "aliases": aliases,
                     "cp": codepoint(ini, rime), "source": source(ini, rime)}
            if takes_tsu(rime):
                entry["tsu"] = True
            doubles = {c: clipped_by(ini, rime, c) for c in DOUBLING}
            doubles = {c: codepoint(ini, RIMES[RIME_INDEX[k]]) for c, k in doubles.items() if k}
            if doubles:
                entry["doubles"] = doubles
            out.append(entry)
    return out


if __name__ == "__main__":
    syl = syllables()
    print(len(syl), "syllables;", len(RIMES), "rimes")
    seen = {}
    for s in syl:
        for sp in [s["romaji"], *s["aliases"]]:
            if sp in seen and seen[sp] != s["cp"]:
                print("CONFLICT", sp, hex(seen[sp]), hex(s["cp"]))
            seen[sp] = s["cp"]
