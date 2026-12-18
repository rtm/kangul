"""Write a Word document that shows Kangul in running text: samples/gakumon-no-susume.docx.

    python scripts/sample_docx.py [out.docx] [--html out.html]

It also writes samples/gakumon-no-susume.html, where each Kangul word has the kanji above it and the
hiragana reading below it (Word's furigana can only go above).

The text is the opening of Fukuzawa Yukichi's Gakumon no susume (1872), which is in the public domain
(from Aozora Bunko, https://www.aozora.gr.jp/cards/000296/card47061.html). Words read kanji by kanji in
their Chinese (on) readings are set in Kangul, with the kanji small above each word as furigana; the
rest is hiragana. The readings are marked by hand: a Kangul word is its romaji with a hyphen between
syllables, and every piece must be exactly one Kangul syllable. Kangul must be installed to see it.
"""

import json
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SIZE = 28        # half-points: 14 pt
RUBY = 14        # furigana at 7 pt

table = json.loads((ROOT / "data" / "syllables.json").read_text(encoding="utf-8"))
spell = {}
for s in table["syllables"]:
    for sp in [s["romaji"], *s["aliases"]]:
        spell[sp] = chr(int(s["cp"], 16))

# the kanji each Kangul word stands for
KANJI = {"ten": "天", "ban-nin": "万人", "ki-sen": "貴賤", "jou-ge": "上下", "sa-betsu": "差別", "ban-butsu": "万物",
         "rei": "霊", "ten-chi": "天地", "i-shoku-juu": "衣食住", "you": "用", "ji-yuu": "自由", "ji-zai": "自在",
         "an-raku": "安楽", "shu-i": "趣意"}


# the hiragana reading of each Kangul word, set below it on the web page
READING = {"ten": "てん", "ban-nin": "ばんにん", "ki-sen": "きせん", "jou-ge": "じょうげ", "sa-betsu": "さべつ",
           "ban-butsu": "ばんぶつ", "rei": "れい", "ten-chi": "てんち", "i-shoku-juu": "いしょくじゅう", "you": "よう",
           "ji-yuu": "じゆう", "ji-zai": "じざい", "an-raku": "あんらく", "shu-i": "しゅい"}


def k(word):
    parts = word.split("-")
    missing = [p for p in parts if p not in spell]
    if missing:
        raise SystemExit(f"not a single syllable: {missing} in {word}")
    return ("k", "".join(spell[p] for p in parts), word, KANJI[word], READING[word])


def T(text):
    return ("t", text)


PARAGRAPH = [
    T("「"), k("ten"), T("はひとのうえにひとをつくらずひとのしたにひとをつくらず」といえり。"
                         "されば"), k("ten"), T("よりひとをしょうずるには、"), k("ban-nin"), T("は"), k("ban-nin"),
    T("みなおなじくらいにして、うまれながら"), k("ki-sen"), k("jou-ge"), T("の"), k("sa-betsu"), T("なく、"),
    k("ban-butsu"), T("の"), k("rei"), T("たるみとこころとのはたらきをもって"), k("ten-chi"),
    T("のあいだにあるよろずのものをとり、もって"), k("i-shoku-juu"), T("の"), k("you"), T("をたっし、"),
    k("ji-yuu"), k("ji-zai"), T("、たがいにひとのさまたげをなさずしておのおの"), k("an-raku"),
    T("にこのよをわたらしめたまうの"), k("shu-i"), T("なり。")]

ORIGINAL = ("「天は人の上に人を造らず人の下に人を造らず」と言えり。されば天より人を生ずるには、万人は万人みな同じ位にして、"
            "生まれながら貴賤上下の差別なく、万物の霊たる身と心との働きをもって天地の間にあるよろずの物を資り、"
            "もって衣食住の用を達し、自由自在、互いに人の妨げをなさずしておのおの安楽にこの世を渡らしめ給うの趣意なり。")

for seg in PARAGRAPH:
    if seg[0] == "t" and re.search("[\u4e00-\u9fff]", seg[1]):
        raise SystemExit("kanji left in: " + seg[1])


def run(text, kangul, size=SIZE, grey=False):
    font = "Kangul" if kangul else "Yu Mincho"
    color = '<w:color w:val="666666"/>' if grey else ""
    return (f'<w:r><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/>{color}'
            f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>')


def piece(seg):
    """Plain text, or a Kangul word with its kanji small above it (a Word ruby, spread across the word)."""
    if seg[0] == "t":
        return run(seg[1], False)
    return (f'<w:ruby><w:rubyPr><w:rubyAlign w:val="distributeSpace"/><w:hps w:val="{RUBY}"/>'
            f'<w:hpsRaise w:val="30"/><w:hpsBaseText w:val="{SIZE}"/><w:lid w:val="ja-JP"/></w:rubyPr>'
            f'<w:rt>{run(seg[3], False, RUBY)}</w:rt><w:rubyBase>{run(seg[1], True)}</w:rubyBase></w:ruby>')


def para(body, after=240):
    return f'<w:p><w:pPr><w:spacing w:after="{after}" w:line="400" w:lineRule="auto"/></w:pPr>{body}</w:p>'


def note(text):
    return para(run(text, False, 22, grey=True), 120)


body = [
    para("".join(piece(s) for s in PARAGRAPH)),
    note("Fukuzawa Yukichi, Gakumon no susume, first part (1872): public domain. Text from Aozora Bunko "
         "(source edition: Nihon no meicho 33, Chuokoron-sha, 1984). "
         "Kangul stands for words read in their Chinese (on) readings, with the kanji small above it; "
         "the rest is hiragana. Install the Kangul font to see it. The same text, unchanged:"),
    para(run(ORIGINAL, False), 120)]

document = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
            + "".join(body) +
            '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
            'w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr></w:body></w:document>')
types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="xml" ContentType="application/xml"/>'
         '<Override PartName="/word/document.xml" '
         'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/></Relationships>')


PAGE = """<!doctype html>
<html lang="ja">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gakumon no susume in Kangul</title>
<style>
  @font-face { font-family: 'Kangul'; src: url(../dist/Kangul.ttf); }
  body { font: 26px/1 'Yu Mincho', 'Hiragino Mincho ProN', serif; max-width: 34em; margin: 2em auto; padding: 0 1em; }
  p { line-height: 3.2; }
  .k { font-family: 'Kangul'; }
  rt { font: 11px 'Yu Mincho', 'Hiragino Mincho ProN', serif; }
  ruby.below { ruby-position: under; }
  ruby.k { ruby-position: over; }
  .note { font: 15px/1.5 sans-serif; color: #666; }
  .orig { line-height: 2; }
</style>
<p>%s</p>
<p class="note">Fukuzawa Yukichi, <i>Gakumon no susume</i>, first part (1872): public domain. Text from Aozora Bunko
(source edition: <i>Nihon no meicho</i> 33, Chuokoron-sha, 1984). Kangul stands for words read in their Chinese (on)
readings, with the kanji above it and the hiragana reading below. The same text, unchanged:</p>
<p class="orig">%s</p>
"""


def write_html(path):
    """A web page of the same text: kanji above each Kangul word and its hiragana reading below."""
    text = "".join(
        f'<ruby class="below"><ruby class="k">{s[1]}<rt>{s[3]}</rt></ruby><rt>{s[4]}</rt></ruby>'
        if s[0] == "k" else escape(s[1]) for s in PARAGRAPH)
    path.write_text(PAGE % (text, escape(ORIGINAL)), encoding="utf-8", newline="\n")
    print("wrote", path)


def main():
    args = sys.argv[1:]
    html = None
    if "--html" in args:
        i = args.index("--html")
        html = Path(args[i + 1])
        del args[i:i + 2]
    out = Path(args[0]) if args else ROOT / "samples" / "gakumon-no-susume.docx"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", document)
    print("wrote", out)
    write_html(html or ROOT / "samples" / "gakumon-no-susume.html")


if __name__ == "__main__":
    main()
