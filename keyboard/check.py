"""Check the keyboard rules against the romanizer used by the input page.

    python keyboard/check.py

1. Every spelling of every syllable, typed on its own, gives that one character.
2. The sample jukugo and a few hand-picked tricky words give the same text from the keyboard
   rules (as simulated) and from src/romanize.js.
3. Random runs of 2-3 syllables: how often the two agree, and what the disagreements look like.
   They can differ legitimately: the page sees the whole run and the keyboard only what has
   been typed so far.
"""

import json
import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import simulate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TABLE = json.loads((ROOT / "data" / "syllables.json").read_text(encoding="utf-8"))
EXAMPLES = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))


def js_convert(words):
    script = ("const {toKangul}=require('./src/romanize.js');"
              "const w=JSON.parse(require('fs').readFileSync(0,'utf8'));"
              "console.log(JSON.stringify(w.map(toKangul)))")
    out = subprocess.run(["node", "-e", script], input=json.dumps(words), capture_output=True,
                         text=True, encoding="utf-8", cwd=ROOT, check=True).stdout
    return json.loads(out)


def main():
    rules = simulate.load_rules()
    failures = 0

    # 1. Each spelling alone.
    for s in TABLE["syllables"]:
        for sp in [s["romaji"], *s["aliases"]]:
            got = simulate.type_keys(sp, rules)
            if got != chr(int(s["cp"], 16)):
                failures += 1
                print("SPELLING", sp, "->", [hex(ord(c)) for c in got])
            if s.get("tsu"):
                for t in TABLE["tsu"]["spellings"]:
                    got = simulate.type_keys(sp + t, rules)
                    if got != chr(int(s["cp"], 16)) + chr(int(TABLE["tsu"]["mark"], 16)):
                        failures += 1
                        print("SPELLING", sp + t, "->", [hex(ord(c)) for c in got])
    print(f"spellings checked, {failures} failures")

    # 2. Examples and tricky words.
    tricky = ["shikai", "shina", "kanai", "ki'chi", "kichi", "kanya", "shin-a", "jukugo", "toukyou",
              "gakkou", "ippon", "shuppatsu", "matcha", "hakkou", "gakuxtsukou", "hatsuqkou", "juuqpun", "sekki", "zasshi",
              "gouqpei", "nikki", "kakku", "atsu", "hatsu",
              "nippon", "waku", "wai", "pa"]
    words = [e["romaji"] for e in EXAMPLES] + tricky
    for w, js in zip(words, js_convert(words)):
        kb = simulate.type_keys(w, rules)
        if kb != js:
            failures += 1
            print("DIFFERENT", w, [hex(ord(c)) for c in kb], [hex(ord(c)) for c in js])
    print(f"{len(words)} words compared")
    # The page reads a whole run; the keyboard only what is typed so far, so it takes the longest
    # syllable at each step. These differ on purpose (type ko'kuu or ko-kuu on the keyboard).
    for w in ["kokuu"]:
        kb, js = simulate.type_keys(w, rules), js_convert([w])[0]
        assert kb != js, f"{w} is expected to differ"

    # 3. Random runs.
    random.seed(1)
    plain = [s["romaji"] for s in TABLE["syllables"] if s["initial"] != ""]
    runs = ["".join(random.choice(plain) for _ in range(random.choice((2, 3)))) for _ in range(2000)]
    diffs = [(r, simulate.type_keys(r, rules), js) for r, js in zip(runs, js_convert(runs))
             if simulate.type_keys(r, rules) != js]
    print(f"random runs: {len(runs) - len(diffs)} of {len(runs)} agree")
    for r, kb, js in diffs[:12]:
        print("  ", r, "keyboard", len(kb), "chars, page", len(js), "chars")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
