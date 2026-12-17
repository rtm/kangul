const test = require("node:test");
const assert = require("node:assert");
const { toKangul, explain } = require("../src/romanize.js");
const table = require("../data/syllables.json");

const cp = (s) => [...s].map((c) => c.codePointAt(0).toString(16).toUpperCase());

test("code points are stable: initial index * 64 + rime index from U+E100", () => {
  assert.deepStrictEqual(cp(toKangul("a")), ["E100"]);
  assert.deepStrictEqual(cp(toKangul("ka")), ["E140"]);
  assert.deepStrictEqual(cp(toKangul("kou")), ["E147"]);     // ou is rime 7
  assert.deepStrictEqual(cp(toKangul("ko")), ["E144"]);      // o is rime 4
});

test("long vowels in any spelling are the same syllable", () => {
  for (const s of ["kou", "koo", "kō", "kô"]) assert.deepStrictEqual(cp(toKangul(s)), ["E147"]);
  for (const s of ["shuu", "shū"]) assert.strictEqual(toKangul(s).length, 1);
});

test("Hepburn and kunrei spellings agree", () => {
  const pairs = [["shi", "si"], ["chi", "ti"], ["tsu", "tu"], ["fu", "hu"], ["ji", "zi"],
    ["sha", "sya"], ["cha", "tya"], ["ja", "zya"], ["ja", "jya"], ["shou", "syou"]];
  for (const [a, b] of pairs) assert.strictEqual(toKangul(a), toKangul(b), `${a} vs ${b}`);
});

test("palatal syllables are one character", () => {
  for (const s of ["kyou", "shou", "ryoku", "juku", "byaku", "nyuu"]) {
    assert.strictEqual(toKangul(s).length, 1, s);
  }
});

test("jukugo split into characters", () => {
  assert.strictEqual(explain("nihongo").filter((p) => p.entry).length, 3);        // ni hon go
  assert.strictEqual(explain("toukyou").filter((p) => p.entry).length, 2);        // tou kyou
  assert.strictEqual(explain("jukugo").filter((p) => p.entry).length, 2);         // juku go
  assert.strictEqual(explain("shinbun").filter((p) => p.entry).length, 2);        // shin bun
});

test("n before a vowel starts the next syllable; a vowel after a final does too", () => {
  assert.deepStrictEqual(explain("shina").map((p) => p.text), ["shi", "na"]);
  assert.deepStrictEqual(explain("shikai").map((p) => p.text), ["shi", "kai"]);
  assert.deepStrictEqual(explain("kanai").map((p) => p.text), ["ka", "nai"]);
  assert.deepStrictEqual(explain("kanya").map((p) => p.text), ["ka", "nya"]);
});

test("an apostrophe or hyphen forces a boundary", () => {
  assert.deepStrictEqual(explain("ki'chi").map((p) => p.text).filter((t) => t !== "'"), ["ki", "chi"]);
  assert.strictEqual(toKangul("ki'chi").length, 2);
  assert.strictEqual(toKangul("kichi").length, 1);
  assert.strictEqual(toKangul("shin-a").length, 2);
});

test("case, spaces and punctuation", () => {
  assert.strictEqual(toKangul("Kou"), toKangul("kou"));
  assert.strictEqual(toKangul("ka ka"), toKangul("ka") + " " + toKangul("ka"));
  assert.strictEqual(toKangul("ka。"), toKangul("ka") + "。");
});

test("what no rule covers is passed through, not guessed", () => {
  assert.strictEqual(toKangul("q"), "q");
  assert.strictEqual(toKangul("xyz"), "xyz");
  assert.strictEqual(toKangul("sshi"), "s" + toKangul("shi"));   // a doubled consonant needs a syllable before it
});

test("every syllable in the table is reachable by its canonical spelling", () => {
  for (const s of table.syllables) {
    const out = toKangul(s.romaji);
    assert.strictEqual(out.length, 1, `${s.romaji} -> ${out.length} chars`);
    assert.strictEqual(cp(out)[0], s.cp, s.romaji);
  }
});

test("no spelling points at two different syllables", () => {
  const seen = new Map();
  for (const s of table.syllables) {
    for (const sp of [s.romaji, ...s.aliases]) {
      assert.ok(!seen.has(sp) || seen.get(sp) === s.cp, `${sp} is ambiguous`);
      seen.set(sp, s.cp);
    }
  }
});

test("the sample jukugo split into the expected number of characters", () => {
  const examples = require("../data/examples.json");
  for (const e of examples) {
    assert.strictEqual(toKangul(e.romaji).length, e.characters, `${e.kanji} ${e.romaji}`);
  }
});

test("symbols.json and the built font agree on the loose marks", () => {
  const symbols = require("../data/symbols.json");
  const ext = symbols.extensions;
  const listed = [...symbols.initials, ...symbols.vowels, ...symbols.palatal_vowels, ...symbols.finals,
    symbols.n_hook, symbols.nigori, ...ext.initials, ...ext.finals, ext.handakuten].map((m) => m.pua).sort();
  assert.deepStrictEqual(Object.values(table.marks).sort(), listed);
});

// --- the decisions in data/decisions.md ---------------------------------------------------

const syl = (romaji) => table.syllables.find((s) => s.romaji === romaji);
const one = (text) => { const out = toKangul(text); assert.strictEqual([...out].length, 1, text); return out; };

test("the paper's 125 characters are all there, and nothing is called 'paper' that is not", () => {
  const counts = {};
  for (const s of table.syllables) counts[s.source] = (counts[s.source] || 0) + 1;
  assert.strictEqual(counts.paper, 125);                         // 44 + 40 + 41 (Tables 1-3)
  assert.ok(counts.extension > 0 && counts.rules > 0);
  assert.strictEqual(syl("ka").source, "paper");
  assert.strictEqual(syl("kaku").source, "rules");
  assert.strictEqual(syl("pa").source, "extension");
  assert.strictEqual(syl("nui").source, "rules");                // Table 2 leaves nui, hui, mui blank
});

test("decision 1: Table 1's column headings are read as A I U E O", () => {
  assert.strictEqual(syl("ku").rime, "u");                       // the oval-and-bar mark is u, as in Table 3
  assert.strictEqual(syl("ke").rime, "e");
});

test("decisions 3 and 5: u, e, o before a final and yu, jun are fixed forms", () => {
  assert.strictEqual(syl("oku").rime, "oku");                    // O (with the remover) plus ..KU
  assert.notStrictEqual(syl("oku").cp, syl("ou").cp);
  assert.strictEqual(syl("jun").rime, "yun");                    // yuu mark plus the n hook
  assert.notStrictEqual(syl("jun").cp, syl("juu").cp);
  assert.strictEqual(syl("kyun") && syl("kyun").rime, "yun");
});

test("decision 4: ui exists with the three blanks in Table 2 (nui, fui, mui) filled in", () => {
  for (const r of ["nui", "fui", "mui", "kui", "rui", "yui"]) assert.ok(syl(r), r);
  assert.strictEqual(syl("kui").rime, "ui");
});

test("extension: p sounds exist for every vowel and small ya/yu/yo and do not move old code points", () => {
  for (const r of ["pa", "pi", "pu", "pe", "po", "pou", "pyaku", "pyou", "pin", "paku"]) one(r);
  assert.strictEqual(cp(toKangul("ba"))[0], "E440");            // nigori forms keep their place
  assert.strictEqual(cp(toKangul("pa"))[0], "E480");            // p is the 15th initial: E100 + 14 * 64
});

test("extension: wai and waku, but only those beside wa and wan", () => {
  for (const r of ["wa", "wan", "wai", "waku"]) one(r);
  assert.ok(!syl("wi") && !syl("wou") && !syl("watsu"));
});

test("extension: the little tsu is a loop mark after the short syllable", () => {
  const mark = String.fromCodePoint(0xE035);
  assert.strictEqual(toKangul("gakkou"), toKangul("ga") + mark + toKangul("kou"));
  assert.strictEqual(toKangul("gakkou"), toKangul("gaqkou"));
  assert.strictEqual(toKangul("gakkou"), toKangul("gaxtsukou"));
  assert.strictEqual(toKangul("gakkou"), toKangul("galtukou"));
  assert.deepStrictEqual(explain("ippon").filter((p) => p.entry).map((p) => p.text), ["ip", "pon"]);
  assert.deepStrictEqual(explain("matcha").filter((p) => p.entry).map((p) => p.text), ["mat", "cha"]);
});

test("a doubled consonant keeps the syllable as it is said", () => {
  const mark = String.fromCodePoint(0xE035);
  for (const [typed, said, next] of [["juppon", "ju", "pon"], ["gasshou", "ga", "shou"], ["happi", "ha", "pi"],
    ["ippon", "i", "pon"], ["nikki", "ni", "ki"], ["sekki", "se", "ki"], ["zasshi", "za", "shi"],
    ["shuppatsu", "shu", "patsu"], ["hyakka", "hya", "ka"]]) {
    assert.strictEqual(toKangul(typed), toKangul(said) + mark + toKangul(next), typed);
  }
});

test("only a short syllable takes the little tsu", () => {
  const mark = String.fromCodePoint(0xE035);
  // juuq still converts, as ju + u with the loop; what it must not give is juu with the loop
  for (const full of ["juu", "gou", "kyou", "gaku"]) assert.notStrictEqual(toKangul(full + "q"), toKangul(full) + mark, full);
});

test("a doubled letter only counts as a doubled consonant when the same consonant follows", () => {
  assert.deepStrictEqual(explain("atsu").filter((p) => p.entry).map((p) => p.text), ["atsu"]);
  assert.deepStrictEqual(explain("hatsu").filter((p) => p.entry).map((p) => p.text), ["hatsu"]);
  assert.deepStrictEqual(explain("kakku").filter((p) => p.entry).map((p) => p.text), ["kak", "ku"]);
  assert.strictEqual(explain("kak").filter((p) => p.entry).length, 1);   // "ka" and a stray k: no lookahead, no doubling
  assert.strictEqual(explain("kak")[1].entry, null);
});

test("every on'yomi reading that the paper's rules leave out is now one character", () => {
  for (const r of ["pa", "wai", "waku"]) one(r);
});
