"""Build the Kangul font from the stroke definitions in src/glyphs.py.

Outputs:
  dist/Kangul.ttf         the font (Private Use Area, see below)
  dist/kangul-font.css    the font as a data URI, so file:// pages can load it
  dist/kangul.js          the syllable table for the browser (window.KANGUL_TABLE)
  data/syllables.json      the same table, for people and other tools

Code points: loose marks U+E000-E04x, syllables U+E100 + 64 * initial + rime
(see src/model.py). Unicode assigns nothing for this script.
"""

import base64
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString  # noqa: E402
from fontTools.fontBuilder import FontBuilder          # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen       # noqa: E402
from shapely.affinity import translate                 # noqa: E402
from shapely.geometry import MultiPoint, Point         # noqa: E402
from shapely.geometry.polygon import orient            # noqa: E402
from shapely.ops import unary_union                    # noqa: E402

import glyphs as G                                     # noqa: E402
import model as M                                      # noqa: E402

VERSION = "0.5"
UPM = 1000
K = 5.0              # font units per page pixel: a character stands as tall as the kanji beside it
STEM_X = 370         # x of the stem
TOP_Y = 750          # y of the top of the stem
STROKE = 46          # pen width, to sit with the weight of Japanese body text
STEP = 8             # font units between the pen's positions when drawing a stroke
DISC = [(math.cos(math.tau * i / 32), math.sin(math.tau * i / 32)) for i in range(32)]
ADVANCE = 1000       # .notdef; letters get their own width, see advance()
MIN_ADVANCE = 600
SIDE = 85            # space on each side of the ink
CORNER = math.radians(30)     # a vertex turning more than this is a real corner
STRAIGHT = 40                 # font units: an edge longer than this is a straight line
SPACING = 24                  # a curve gets an off-curve point per this many font units
TIGHT = math.radians(40)      # and, where its radius is under TIGHT_RADIUS, one per this much turning
TIGHT_RADIUS = 24


def place(lines):
    return [G.Stroke([(STEM_X + K * x, TOP_Y - K * y) for x, y in line], getattr(line, "flick", False))
            for line in lines]


def resample(line):
    """Points every STEP units along a stroke, with how far along it each is."""
    at = [0.0]
    for a, b in zip(line, line[1:]):
        at.append(at[-1] + math.dist(a, b))
    total = at[-1]
    count = max(1, math.ceil(total / STEP))
    out, i = [], 0
    for k in range(count + 1):
        s = total * k / count
        while i < len(line) - 2 and at[i + 1] < s:
            i += 1
        t = (s - at[i]) / ((at[i + 1] - at[i]) or 1)
        out.append((tuple(a + (b - a) * t for a, b in zip(line[i], line[i + 1])), s))
    return out, total


def half_width(s, total, flick):
    """The pen lands a little light, runs even, and eases off at the end; a flick thins as it leaves."""
    head = min(1, s / min(40, total / 3))
    tail = min(1, (total - s) / min(110 if flick else 40, total / 2))
    low = .62 if flick else .9
    return STROKE / 2 * (.92 + .08 * head) * (low + (1 - low) * tail)


def ink(line):
    """The area a pen covers along one stroke."""
    if len(line) == 1:
        return Point(line[0]).buffer(STROKE * 0.7)
    points, total = resample(line)
    discs = []
    for p, s in points:
        r = half_width(s, total, line.flick)
        discs.append([(p[0] + r * x, p[1] + r * y) for x, y in DISC])
    return unary_union([MultiPoint(a + b).convex_hull for a, b in zip(discs, discs[1:])])


def outline(strokes):
    return unary_union([ink(line) for line in strokes]).simplify(0.3)


def units(point):
    return (round(point[0]), round(point[1]))


def heading(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def turn(a, b, c):
    """The change of direction at b, signed."""
    return math.remainder(heading(b, c) - heading(a, b), math.tau)


def curve(pen, run):
    """A smooth run of outline as one quadratic B-spline: points along it, closer where it turns tightly,
    become off-curve points. TrueType puts an on-curve point midway between each pair, so no joint can
    have a kink."""
    weight = [0.0]                      # off-curve points earned by the time each vertex is reached
    for i in range(1, len(run)):
        bend = abs(turn(run[i - 1], run[i], run[i + 1])) if i < len(run) - 1 else 0
        length = math.dist(run[i - 1], run[i])
        tight = bend if bend * TIGHT_RADIUS > length else 0
        weight.append(weight[-1] + length / SPACING + tight / TIGHT)
    count = max(1, round(weight[-1]))
    controls, i = [], 0
    for k in range(count):
        at = weight[-1] * (k + 0.5) / count
        while weight[i + 1] < at:
            i += 1
        t = (at - weight[i]) / ((weight[i + 1] - weight[i]) or 1)
        controls.append(units(tuple(a + (b - a) * t for a, b in zip(run[i], run[i + 1]))))
    pen.qCurveTo(*controls, units(run[-1]))


def contour(pen, pts):
    """One ring of an outline: straight edges and corners as they are, everything between them as curves."""
    n = len(pts)
    hard = [i for i in range(n)
            if abs(turn(pts[i - 1], pts[i], pts[(i + 1) % n])) > CORNER
            or max(math.dist(pts[i - 1], pts[i]), math.dist(pts[i], pts[(i + 1) % n])) > STRAIGHT] or [0]
    pen.moveTo(units(pts[hard[0]]))
    for a, b in zip(hard, hard[1:] + [hard[0] + n]):
        run = [pts[k % n] for k in range(a, b + 1)]
        if len(run) == 2:
            pen.lineTo(units(run[1]))
        else:
            curve(pen, run)
    pen.closePath()


def ttglyph(geom):
    pen = TTGlyphPen(None)
    polys = [] if geom is None else (list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom])
    for poly in polys:
        poly = orient(poly, sign=-1.0)  # TrueType wants clockwise outer contours
        for ring in [poly.exterior, *poly.interiors]:
            contour(pen, list(ring.coords[:-1]))
    return pen.glyph()


def seat(geom):
    """Put the same air on both sides of the ink; a narrow mark is centered in the minimum width."""
    x0, _, x1, _ = geom.bounds
    return translate(geom, max(SIDE, (MIN_ADVANCE - (x1 - x0)) / 2) - x0)


def advance(geom):
    """Proportional width of seated ink: as much air after it as before."""
    return round(geom.bounds[0] + geom.bounds[2])


def syllable_geometry(initial, rime, clipped=False):
    return seat(outline(place(G.syllable_lines(initial, rime, clipped))))


# --- loose marks ---------------------------------------------------------------------

def loose_marks():
    """(name, code point, lines) for the marks on their own, as in the paper's figures."""
    out = []
    base = 0xE000
    for i, ini in enumerate(M.INITIALS):
        if ini == "w":
            lines = G.syllable_lines("w", M.Rime("a", "A"))
        else:
            b = M.BASE_MARK.get(ini, ini)
            lines = [G.stem({}, G.INITIAL_STEM_TOP.get(b, 0)), *G.INITIAL_MARKS[b]]
            lines += G.DIACRITIC_MARKS.get(M.DIACRITIC.get(ini), [])
        out.append((f"initial-{ini or 'a'}", base + i, lines))
    vowels = ["A", "I", "U", "E", "O", "UU", "EI", "OU"]
    for i, v in enumerate(vowels):
        out.append((f"vowel-{v.lower()}", 0xE010 + i, G.vowel_strokes(G.VOWEL_MARKS[v]())))
    for i, v in enumerate(["A_y", "U_y", "O_y", "UU_y", "OU_y"]):
        out.append((f"vowel-{v.lower()}", 0xE020 + i, G.vowel_strokes(G.VOWEL_MARKS[v]())))
    for i, f in enumerate(["i", "ku", "ki", "tsu", "chi"]):
        out.append((f"final-{f}", 0xE030 + i, G.final_mark(f)))
    out.append(("little-tsu", M.TSU_MARK, G.tsu_mark()))
    out.append(("n-hook", 0xE040, [G.free_cup(0, 0)]))
    out.append(("nigori", 0xE041, G.NIGORI_DOTS))
    out.append(("handakuten", 0xE042, G.HANDAKUTEN))
    return out


def build():
    syl = M.syllables()
    glyphs = {".notdef": (None, ADVANCE), "space": (None, 400)}
    cmap = {0x20: "space"}
    boxes = []
    for s in syl:
        ini, rime = s["initial"], next(r for r in M.RIMES if r.key == s["rime"])
        name = f"uni{s['cp']:04X}"
        geom = syllable_geometry(ini, rime)
        glyphs[name] = (geom, advance(geom))
        cmap[s["cp"]] = name
        boxes.append((geom.bounds, s["romaji"]))
    # A clipped syllable is two characters in the text (the syllable, then the loop mark), drawn as one:
    # the syllable with its last stroke carried round.
    ligatures = []
    for s in syl:
        if not s.get("tsu"):
            continue
        rime = next(r for r in M.RIMES if r.key == s["rime"])
        name = f"uni{s['cp']:04X}.tsu"
        geom = syllable_geometry(s["initial"], rime, clipped=True)
        glyphs[name] = (geom, advance(geom))
        ligatures.append(f"    sub uni{s['cp']:04X} uni{M.TSU_MARK:04X} by {name};")
        boxes.append((geom.bounds, s["romaji"] + "q"))
    for label, cp, lines in loose_marks():
        name = f"uni{cp:04X}"
        geom = seat(outline(place(lines)))
        glyphs[name] = (geom, advance(geom))
        cmap[cp] = name
        boxes.append((glyphs[name][0].bounds, label))

    xmin = min(b[0][0] for b in boxes)
    xmax = max(b[0][2] for b in boxes)
    ymin = min(b[0][1] for b in boxes)
    ymax = max(b[0][3] for b in boxes)
    wide = [b[1] for b in boxes if b[0][2] > ADVANCE or b[0][0] < 0]
    print(f"bounds x {xmin:.0f}..{xmax:.0f}, y {ymin:.0f}..{ymax:.0f}; outside the em: {wide[:8]}")

    order = list(glyphs)
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    built = {name: ttglyph(geom) for name, (geom, _) in glyphs.items()}
    fb.setupGlyf(built)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({name: (adv, getattr(glyf[name], "xMin", 0)) for name, (_, adv) in glyphs.items()})
    fb.setupHorizontalHeader(ascent=920, descent=-200)
    fb.setupNameTable({"familyName": "Kangul", "styleName": "Regular",
                       "fullName": "Kangul Regular", "psName": "Kangul-Regular",
                       "uniqueFontIdentifier": "Kangul-Regular-" + VERSION,
                       "version": "Version " + VERSION,
                       "copyright": "Copyright (c) 2026, Robert T. Myers. Script designed by Robert T. Myers.",
                       "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                                             "This license is available with a FAQ at: https://openfontlicense.org",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(sTypoAscender=920, sTypoDescender=-200, usWinAscent=920, usWinDescent=200,
                ulCodePageRange1=1)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
                                  "feature ccmp {\n" + "\n".join(ligatures) + "\n} ccmp;\n")

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    ttf = dist / "Kangul.ttf"
    fb.save(str(ttf))
    data = base64.b64encode(ttf.read_bytes()).decode("ascii")
    (dist / "kangul-font.css").write_text(
        "@font-face { font-family: 'Kangul'; "
        f"src: url(data:font/ttf;base64,{data}) format('truetype'); }}\n", encoding="utf-8", newline="\n")

    def row(s):
        out = {k: s[k] for k in ("romaji", "aliases", "initial", "rime", "source")}
        out["cp"] = f"{s['cp']:04X}"
        if s.get("tsu"):
            out["tsu"] = True
        return out

    table = {"syllables": [row(s) for s in syl],
             "tsu": {"mark": f"{M.TSU_MARK:04X}", "spellings": M.TSU_SPELLINGS, "doubles": M.DOUBLING},
             "marks": {label: f"{cp:04X}" for label, cp, _ in loose_marks()}}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "syllables.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8", newline="\n")
    examples = json.loads((ROOT / "data" / "examples.json").read_text(encoding="utf-8"))
    symbols = json.loads((ROOT / "data" / "symbols.json").read_text(encoding="utf-8"))
    (dist / "kangul.js").write_text(
        "window.KANGUL_TABLE = " + json.dumps(table, ensure_ascii=False) + ";\n"
        "window.KANGUL_EXAMPLES = " + json.dumps(examples, ensure_ascii=False) + ";\n"
        "window.KANGUL_SYMBOLS = " + json.dumps(symbols, ensure_ascii=False) + ";\n",
        encoding="utf-8", newline="\n")
    print(f"wrote {ttf} ({ttf.stat().st_size} bytes, {len(order)} glyphs)")


if __name__ == "__main__":
    build()
