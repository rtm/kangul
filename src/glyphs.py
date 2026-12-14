"""Stroke geometry for the New Kana marks, traced by eye from the paper's figures.

Coordinates are in "page pixels": the 260 dpi crops of Figs. 2-9 and Tables 1-3,
where one whole character (initial stem plus vowel) is about 145 px tall. x runs
right from the stem, y runs down from the top of the stem. `place()` converts to
font units. Every mark is a list of polylines (a lone point is a dot).

The paper draws these with a plotter and says they are "one possible
interpretation" (p. 10), so the shapes here are faithful in kind and position,
not pixel-exact copies. Final sounds (Fig. 9) are the loosest.
"""

import math

STEM_END = 145   # bottom of a character, y below the top of the stem


def arc(cx, cy, rx, ry, a0, a1, n=28):
    """Elliptical arc; angles in degrees, 0 = right, 90 = up on the page (y grows downward)."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy - ry * math.sin(a)))
    return pts


def spline(points, n=10):
    """Catmull-Rom curve through the points, for the hand-drawn curves."""
    p = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                                    (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(points[-1])
    return out


# --- initials (Fig. 2): decorations on the stem; the stem itself is drawn by the rime ---

# Where the n hook sits for each initial: the x of the stroke it stands on, and that stroke's top y.
N_ANCHOR = {"": (0, 0), "k": (0, 0), "s": (-75, 30), "t": (0, 0), "n": (-36, 0), "h": (-44, 0),
            "m": (0, 0), "r": (-40, 0), "y": (0, 0), "w": (0, 0)}

INITIAL_MARKS = {
    "": [arc(20, 20, 20, 20, 180, 180 - 360, 40)],                     # the loop on top of the stem (A)
    "k": [],
    "s": [[(-75, 30), (0, 0)]],
    "t": [[(0, 38), (65, 38)]],
    "n": [[(-36, 0), (-36, 85), (0, 5)]],
    "h": [[(-44, 0), (-44, STEM_END)]],
    "m": [[(-38, 28), (38, 28)], [(-38, 60), (38, 60)]],
    "r": [[(-40, 0), (46, 0)], [(46, 0), (8, 34)]],
    "y": [spline([(-26, 82), (-22, 58), (-12, 36), (6, 19), (22, 15), (38, 22), (47, 38)])],
    # W is a whole syllable (wa): the loop and sweeping tail stand in for the vowel.
    "w": [arc(0, 110, 37, 31, 90, 90 + 360, 40),
          spline([(0, 141), (30, 144), (62, 133), (95, 112)])],
}
INITIAL_STEM_TOP = {"": 20}      # A's stem starts where the loop closes on it
NIGORI_DOTS = [[(11, -3), (21, 11)], [(23, -3), (33, 11)]]
# Extension, not in the paper: the p sounds take a small circle in the nigori position, as hiragana and
# katakana do (handakuten).
HANDAKUTEN = [arc(27, 6, 10, 10, 0, 360, 24)]
DIACRITIC_MARKS = {"nigori": NIGORI_DOTS, "handakuten": HANDAKUTEN}


def n_hook(initial):
    ax, ay = N_ANCHOR[initial]
    return [[(ax - 23, ay - 25), (ax - 23, ay), (ax, ay)], [(ax, ay - 25), (ax, ay)]]


# --- vowels (Figs. 4, 6, 7) -------------------------------------------------------------

def _a():
    # Fig. 4: up the right side from the stem's foot to a tick, then round the left side and over the top
    # into a tail. The tail is kept apart because a final's bar takes its place.
    tick = [(48, 58), (46, 84), (43, 100)]
    bowl = spline([(43, 100), (38, 122), (27, 134), (13, 144), (0, 145), (-15, 145), (-29, 137), (-40, 127),
                   (-42, 116), (-39, 107), (-29, 96), (-15, 86), (0, 85), (18, 87), (31, 94), (43, 100)], 6)
    tail = spline([(43, 100), (54, 105), (62, 111), (73, 119)], 6)
    return {"stem_end": STEM_END, "lines": [tick + bowl, tail], "right": 55}


def _i():
    bowl = arc(0, 110, 44, 30, 90, 90 + 270 + 35, 40)
    return {"stem_end": 80, "lines": [bowl], "right": 40}


def _d_bowl():
    """Fig. 4's UU: the stem does not run to the foot but curls round through the bowl into the bar, as in a d."""
    return spline([(0, 120), (-4, 135), (-17, 145), (-29, 144), (-40, 133), (-46, 121), (-46, 108),
                   (-38, 96), (-27, 87), (-10, 85), (0, 85)], 6)


def _uu(bar_len=40):
    return {"stem_end": 120, "lines": [_d_bowl(), [(0, 85), (bar_len, 85)]], "right": bar_len}


def _u():
    return {"stem_end": 120, "lines": [_d_bowl(), [(0, 85), (40, 85), (40, STEM_END)]], "right": 40,
            "bottom_attach": 40}


def _ei():
    return {"stem_end": STEM_END, "lines": [[(0, 85), (38, 136), (95, 80)]], "right": 95}


def _e():
    d = _ei()
    d["lines"].append([(95, 80), (95, STEM_END)])
    d.update(top_attach=95, bottom_attach=95)
    return d


def _ou():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END), (72, 90)]], "right": 72}


def _o():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END - 5), (70, 95), (70, STEM_END + 5)]], "right": 70,
            "top_attach": 70, "bottom_attach": 70}


def _loop(cx, cy, r=13):
    return arc(cx, cy, r, r, 0, 360, 24)


def _ya():
    a = _a()
    a["lines"] = [a["lines"][0], [(0, 85), (78, 85)], arc(46, 85, 16, 14, 180, 360, 16)]
    a["right"] = 78
    return a


def _yuu():
    d = _uu(78)
    d["lines"].append(arc(46, 85, 16, 14, 180, 360, 16))
    return d


def _you():
    d = _ou()
    d["lines"].append(_loop(76, 80))
    d["right"] = 90
    return d


def _yu():
    d = _u()
    d["lines"].append(_loop(53, STEM_END + 4, 11))
    d["right"] = 64
    return d


def _yo():
    d = _o()
    d["lines"].append(_loop(83, STEM_END + 12, 11))
    d["right"] = 94
    return d


VOWEL_MARKS = {
    "A": _a, "I": _i, "UU": _uu, "U": _u, "EI": _ei, "E": _e, "OU": _ou, "O": _o,
    "A_y": _ya, "UU_y": _yuu, "OU_y": _you, "U_y": _yu, "O_y": _yo,
}


# --- final sounds (Fig. 9) ---------------------------------------------------------------
#
# Each mark is the centerline of the scan's Fig. 9, found by scripts/trace_fig9.py and trimmed by
# hand where the thinning left spurs. Coordinates are scan pixels, y down, with the origin at the
# far end of the dotted lead-in: the left end of the solid bar (i, tsu, ku, chi), or the foot of the
# rising stroke (ki). The lead-in itself is not drawn. It says where the stroke joins the vowel mark,
# so a final starts level with the top of the vowel mark (y = FINAL_TOP_Y), or, for ki, with its
# bottom (y = STEM_END), and a bar runs from the vowel mark to wherever the final's own shape begins.
# SX and SY take the figure's size to the size the same marks have beside a vowel in Table 2's
# ai and ui cells (measured on the 300 dpi page: the paper draws them wider than Fig. 9 does).

FINAL_SX, FINAL_SY = 0.85, 0.66
FINAL_TOP_Y = 85
FINAL_GAP = 8

FIG9 = {
    # lines, join = x (scan px) where the lead-in bar ends and the mark's own shape begins, from = "top" | "bottom"
    "i": {"lines": [[(0, 0), (94, 0)],
                    [(67, 6), (52, 18), (43, 34), (43, 56), (53, 74), (61, 81), (75, 86), (87, 91), (103, 91), (123, 84), (128, 80)]],
          "join": 58, "from": "top"},
    "tsu": {"lines": [[(0, 0), (89, 0)],
                      [(56, 2), (49, 12), (46, 20), (46, 32), (53, 41), (60, 49), (58, 53), (46, 64), (45, 82), (53, 90), (65, 97), (86, 97), (103, 87)],
                      [(60, 49), (83, 48)]],
            "join": 56, "from": "top"},
    "ku": {"lines": [[(0, 0), (22, 1), (47, 25), (59, 45), (63, 56), (64, 71), (70, 76), (70, 93)],
                     [(70, 76), (76, 71), (77, 57), (82, 44), (92, 27), (99, 20), (110, 14), (126, 14)]],
           "join": 22, "from": "top"},
    "ki": {"lines": [[(0, 0), (16, -5), (38, -27), (49, -41), (50, -62)],
                     [(49, -41), (53, -38), (58, -34), (61, -27), (79, -9), (92, -3), (123, -4)]],
           "join": 0, "from": "bottom"},
    "chi": {"lines": [[(0, 0), (44, 0), (45, 40), (42, 42), (23, 42), (14, 45), (5, 53), (2, 70), (3, 85), (10, 95), (19, 99), (40, 101), (55, 99), (70, 94), (87, 83)]],
            "join": 44, "from": "top"},
    # Extension, not in the paper: a doubled consonant (small tsu in kana). A bar with a short stroke hanging
    # from its middle, unlike any of the five above.
    "q": {"lines": [[(0, 0), (60, 0)], [(34, 0), (34, 56)]], "join": 34, "from": "top"},
}


def _scaled(lines):
    return [[(x * FINAL_SX, y * FINAL_SY) for x, y in line] for line in lines]


def final_mark(name):
    """A final's strokes on their own, origin at the lead-in's far end, in page pixels (for the loose marks)."""
    lines = _scaled(FIG9[name]["lines"])
    rise = -min(y for line in lines for _, y in line)     # ki rises above its lead-in; bring it down to y >= 0
    return [[(x, y + max(rise, 0)) for x, y in line] for line in lines]


def final_after(name, vowel):
    """A final placed after a vowel mark (the dict a vowel function returns): its strokes, joined to the vowel mark."""
    spec = FIG9[name]
    top = spec["from"] == "top"
    y = FINAL_TOP_Y if top else STEM_END
    attach = vowel["top_attach"] if top else vowel["bottom_attach"]
    # the mark's own shape (from its join on) must clear the vowel mark
    start = max(vowel["right"] + FINAL_GAP - spec["join"] * FINAL_SX, 0)
    lines = [[(x + start, yy + y) for x, yy in line] for line in _scaled(spec["lines"])]
    if top:
        # the mark's bar is the lead-in: it begins where it meets the vowel mark, not at the figure's left end
        (x0, y0), *rest = lines[0]
        lines[0] = [(max(x0, attach), y0), *rest]
    elif start > attach:
        lines.append([(attach, y), (start, y)])
    return lines


def syllable_lines(initial, rime):
    """All strokes of one syllable in page pixels."""
    from model import BASE_MARK, DIACRITIC
    base = BASE_MARK.get(initial, initial)
    if initial == "w":
        # W is a whole syllable: its loop and tail stand in for the vowel.
        lines = [[(0, 0), (0, STEM_END)], *INITIAL_MARKS["w"]]
        v = {"right": 118, "top_attach": 0, "bottom_attach": 0}    # clear of the tail's tip at x = 95
    else:
        v = VOWEL_MARKS[rime.vowel + ("_y" if rime.palatal else "")]()
        v.setdefault("top_attach", 0)
        v.setdefault("bottom_attach", 0)
        stem_top = INITIAL_STEM_TOP.get(base, 0)
        # With the n hook the stem itself runs up to the hook's top, unless the hook sits on another stroke.
        top = N_ANCHOR[base][1] - 25 if rime.n and N_ANCHOR[base][0] == 0 else stem_top
        vowel_lines = v["lines"]
        if rime.final and rime.vowel == "A" and not rime.palatal:
            vowel_lines = vowel_lines[:1]     # Table 2's ai: the final's bar takes the place of the a mark's flick
        lines = [[(0, top), (0, v["stem_end"])]]
        lines += INITIAL_MARKS[base]
        lines += vowel_lines
        lines += DIACRITIC_MARKS.get(DIACRITIC.get(initial), [])
    if rime.n:
        lines += n_hook(base)
    if rime.final:
        lines += final_after(rime.final, v)
    return lines
