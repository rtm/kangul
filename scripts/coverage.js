// Dev aid: how much of a list of on'yomi the font covers. The list is a TSV with a header row,
// the Hepburn reading in column 3 and "On" in column 4. Usage: node scripts/coverage.js readings.tsv
const fs = require("fs");
const { explain } = require("../src/romanize.js");

const file = process.argv[2];
if (!file) { console.error("usage: node scripts/coverage.js readings.tsv"); process.exit(1); }
const counts = new Map();
for (const line of fs.readFileSync(file, "utf8").split(/\r?\n/).slice(1)) {
  const f = line.split("\t");
  if (f[3] !== "On" || !f[2]) continue;
  const r = f[2].toLowerCase();
  counts.set(r, (counts.get(r) || 0) + 1);
}
let ok = 0, okReadings = 0, total = 0;
const missing = [];
for (const [r, n] of counts) {
  total += n;
  const parts = explain(r).filter((p) => p.entry);
  if (parts.length === 1 && parts[0].text === r) { ok++; okReadings += n; } else missing.push([r, n]);
}
console.log(`${ok} of ${counts.size} distinct readings (${okReadings} of ${total} kanji readings) are one New Kana character`);
console.log("not covered:", missing.sort((a, b) => b[1] - a[1]).map(([r, n]) => `${r}(${n})`).join(" "));
