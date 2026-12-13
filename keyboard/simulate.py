"""Run typed keys through the rules in new_kana.kmn, the way Keyman would, to test the keyboard.

Keyman matches the rule with the longest context that fits the end of the text so far; a rule
that does not match leaves the key as typed. This reads the generated .kmn itself, so it tests
what build_kmn.py wrote, not what it meant to write. It does not test Keyman.

    python keyboard/simulate.py kou shikai "ki'chi"
"""

import re
import sys
from pathlib import Path

KMN = Path(__file__).resolve().parent / "source" / "new_kana.kmn"
ITEM = re.compile(r'U\+([0-9A-Fa-f]{4,6})|dk\((\w+)\)|"([^"]*)"')


def parse_items(text):
    items = []
    for m in ITEM.finditer(text):
        if m.group(1):
            items.append(chr(int(m.group(1), 16)))
        elif m.group(2):
            items.append(("dk", m.group(2)))
        else:
            items.extend(m.group(3))
    return items


def load_rules(path=KMN):
    rules = {}
    started = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("group("):
            started = True
            continue
        if not started or " > " not in line:
            continue
        left, out = line.split(" > ", 1)
        ctx_text, key_text = left.rsplit("+", 1)
        ctx = parse_items(ctx_text)
        key = parse_items(key_text)[0]
        rules.setdefault(key, []).append((ctx, parse_items(out)))
    for key in rules:
        rules[key].sort(key=lambda r: -len(r[0]))
    return rules


def type_keys(keys, rules):
    text = []
    for k in keys:
        for ctx, out in rules.get(k, []):
            if len(ctx) <= len(text) and (not ctx or text[-len(ctx):] == ctx):
                del text[len(text) - len(ctx):]
                text.extend(out)
                break
        else:
            text.append(k)
    return "".join(c for c in text if isinstance(c, str))


if __name__ == "__main__":
    r = load_rules()
    for word in sys.argv[1:]:
        print(word, [hex(ord(c)) if ord(c) > 255 else c for c in type_keys(word, r)])
