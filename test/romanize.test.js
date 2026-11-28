const test = require("node:test");
const assert = require("node:assert");
const { toNewKana, explain } = require("../src/romanize.js");
const table = require("../data/syllables.json");

const cp = (s) => [...s].map((c) => c.codePointAt(0).toString(16).toUpperCase());

test("code points are stable: initial index * 64 + rime index from U+E100", () => {
  assert.deepStrictEqual(cp(toNewKana("a")), ["E100"]);
  assert.deepStrictEqual(cp(toNewKana("ka")), ["E140"]);
  assert.deepStrictEqual(cp(toNewKana("kou")), ["E147"]);     // ou is rime 7
  assert.deepStrictEqual(cp(toNewKana("ko")), ["E144"]);      // o is rime 4
});

test("long vowels in any spelling are the same syllable", () => {
  for (const s of ["kou", "koo", "kō", "kô"]) assert.deepStrictEqual(cp(toNewKana(s)), ["E147"]);
  for (const s of ["shuu", "shū"]) assert.strictEqual(toNewKana(s).length, 1);
});

test("Hepburn and kunrei spellings agree", () => {
  const pairs = [["shi", "si"], ["chi", "ti"], ["tsu", "tu"], ["fu", "hu"], ["ji", "zi"],
    ["sha", "sya"], ["cha", "tya"], ["ja", "zya"], ["ja", "jya"], ["shou", "syou"]];
  for (const [a, b] of pairs) assert.strictEqual(toNewKana(a), toNewKana(b), `${a} vs ${b}`);
});

test("palatal syllables are one character", () => {
  for (const s of ["kyou", "shou", "ryoku", "juku", "byaku", "nyuu"]) {
    assert.strictEqual(toNewKana(s).length, 1, s);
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
  assert.strictEqual(toNewKana("ki'chi").length, 2);
  assert.strictEqual(toNewKana("kichi").length, 1);
  assert.strictEqual(toNewKana("shin-a").length, 2);
});

test("case, spaces and punctuation", () => {
  assert.strictEqual(toNewKana("Kou"), toNewKana("kou"));
  assert.strictEqual(toNewKana("ka ka"), toNewKana("ka") + " " + toNewKana("ka"));
  assert.strictEqual(toNewKana("ka。"), toNewKana("ka") + "。");
});

test("what the paper does not define is passed through, not guessed", () => {
  assert.strictEqual(toNewKana("pa"), "p" + toNewKana("a"));   // no handakuten forms in the paper
  assert.strictEqual(toNewKana("q"), "q");
});

test("every syllable in the table is reachable by its canonical spelling", () => {
  for (const s of table.syllables) {
    const out = toNewKana(s.romaji);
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
    assert.strictEqual(toNewKana(e.romaji).length, e.characters, `${e.kanji} ${e.romaji}`);
  }
});

test("symbols.json and the built font agree on the loose marks", () => {
  const symbols = require("../data/symbols.json");
  const listed = [...symbols.initials, ...symbols.vowels, ...symbols.palatal_vowels, ...symbols.finals,
    symbols.n_hook, symbols.nigori].map((m) => m.pua).sort();
  assert.deepStrictEqual(Object.values(table.marks).sort(), listed);
});
