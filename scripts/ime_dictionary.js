// Write a Microsoft IME user dictionary that offers the Kangul spelling of each word in
// data/ime-words.tsv as a candidate when its kana reading is converted. Usage: node scripts/ime_dictionary.js
//
// Import it with the IME's User Dictionary Tool: Tool > Register from text file. The file has to be
// UTF-16 (the tool does not read UTF-8), one word per line: reading, word, part of speech, comment.
const fs = require("fs");
const path = require("path");
const { toKangul } = require("../src/romanize.js");

const root = path.join(__dirname, "..");
const rows = fs.readFileSync(path.join(root, "data", "ime-words.tsv"), "utf8").trim().split(/\r?\n/).slice(1);
const lines = rows.map((row) => {
  const [reading, romaji, word] = row.split("\t");
  const kangul = toKangul(romaji);
  if (![...kangul].every((c) => c >= "" && c <= "")) throw new Error(`cannot spell ${romaji}`);
  return [reading, kangul, "名詞", `Kangul ${word}`].join("\t");
});
const out = path.join(root, "dist", "kangul-ime.txt");
fs.writeFileSync(out, "﻿" + lines.join("\r\n") + "\r\n", "utf16le");
console.log(`wrote ${out} (${lines.length} words)`);
