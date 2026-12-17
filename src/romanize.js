// Romanized Japanese (Sino-Japanese readings) → Private Use Area text for the Kangul font.
// Works as a CommonJS module (tests) and as a plain browser script (file:// pages), where it
// reads the table that the font build emits as window.KANGUL_TABLE.
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory(require("../data/syllables.json"));
  } else {
    root.Kangul = factory(root.KANGUL_TABLE);
  }
})(typeof self !== "undefined" ? self : this, function (table) {
  // The little tsu (an extension; see data/decisions.md) is a loop mark after the full syllable: gaku + mark.
  // Type it with q or xtsu (gakuqkou), or double the next consonant (gak|kou) and the usual syllable is
  // taken. The second is a spelling only when the next letter is that consonant, hence the `double` test.
  const mark = String.fromCodePoint(parseInt(table.tsu.mark, 16));
  const char = (cp) => String.fromCodePoint(parseInt(cp, 16));
  const doubles = (c, next, afterNext) => next === c || (c === "t" && next === "c" && afterNext === "h");

  // spelling → { char, romaji, vowelInitial, endsInN, double? }
  const spellings = new Map();
  const byChar = new Map(table.syllables.map((s) => [s.cp, s]));
  let longest = 1;
  const add = (spelling, entry) => {
    spellings.set(spelling, entry);
    longest = Math.max(longest, spelling.length);
  };
  for (const s of table.syllables) {
    const entry = { char: char(s.cp), romaji: s.romaji, vowelInitial: s.initial === "",
                    endsInN: s.rime.endsWith("n") };
    for (const sp of [s.romaji, ...s.aliases]) {
      add(sp, entry);
      if (s.tsu) {
        for (const t of table.tsu.spellings) add(sp + t, { ...entry, char: entry.char + mark, romaji: s.romaji + "q" });
      }
      for (const [c, cp] of Object.entries(s.doubles || {})) {
        add(sp + c, { ...entry, char: char(cp) + mark, romaji: byChar.get(cp).romaji + "q", double: c });
      }
    }
  }

  const SYLLABLE = 10;           // every syllable costs a little, so fewer, longer syllables win
  const VOWEL_AFTER_START = 25;  // a vowel-initial syllable inside a word is unlikely: shi|kai, not shiki|ai
  const N_BEFORE_Y = 5;          // kan|ya is unlikely to be meant by "kanya": n before y starts nya, as in any IME
  const UNPARSED = 1000;

  // Cheapest way to read s[start..] as syllables. Returns pieces: {text, entry|null}.
  function segment(s) {
    const n = s.length;
    const cost = new Array(n + 1).fill(Infinity);
    const next = new Array(n + 1).fill(null);
    cost[n] = 0;
    for (let i = n - 1; i >= 0; i--) {
      cost[i] = UNPARSED + cost[i + 1];
      next[i] = { len: 1, entry: null };
      for (let len = Math.min(longest, n - i); len >= 1; len--) {
        const entry = spellings.get(s.slice(i, i + len));
        if (!entry) continue;
        if (entry.double && !doubles(entry.double, s[i + len], s[i + len + 1])) continue;
        const c = SYLLABLE + (entry.vowelInitial && i > 0 ? VOWEL_AFTER_START : 0) +
          (entry.endsInN && s[i + len] === "y" ? N_BEFORE_Y : 0) + cost[i + len];
        if (c < cost[i]) {
          cost[i] = c;
          next[i] = { len, entry };
        }
      }
    }
    const pieces = [];
    for (let i = 0; i < n; ) {
      const { len, entry } = next[i];
      pieces.push({ text: s.slice(i, i + len), entry });
      i += len;
    }
    return pieces;
  }

  const isLetter = (c) => /[a-zōôūû]/.test(c);

  // Breaks text into syllable pieces, passing everything else through. An apostrophe or hyphen
  // inside a run forces a syllable boundary (ki'chi is ki + chi, not kichi).
  function explain(text) {
    const out = [];
    let run = "";
    const flush = () => {
      if (run) out.push(...segment(run));
      run = "";
    };
    for (const ch of text.normalize("NFC")) {
      const lower = ch.toLowerCase();
      if (isLetter(lower)) {
        run += lower;
      } else {
        flush();
        out.push({ text: ch, entry: null, literal: true });
      }
    }
    flush();
    return out;
  }

  function toKangul(text) {
    return explain(text)
      .map((p) => (p.entry ? p.entry.char : p.literal && (p.text === "'" || p.text === "-") ? "" : p.text))
      .join("");
  }

  return { toKangul, explain, spellings };
});
