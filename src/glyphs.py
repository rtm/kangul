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


def n_hook(initial):
    ax, ay = N_ANCHOR[initial]
    return [[(ax - 23, ay - 25), (ax - 23, ay), (ax, ay)], [(ax, ay - 25), (ax, ay)]]


# --- vowels (Figs. 4, 6, 7) -------------------------------------------------------------

def _a():
    ell = arc(0, 115, 40, 30, 90, 90 + 360, 40)
    flick = spline([(38, 72), (24, 94), (16, 108), (30, 114), (52, 120)])
    return {"stem_end": STEM_END, "lines": [ell, flick], "right": 55}


def _i():
    bowl = arc(0, 110, 44, 30, 90, 90 + 270 + 35, 40)
    return {"stem_end": 80, "lines": [bowl], "right": 40}


def _uu(bar_len=40):
    circle = arc(-20, 115, 20, 30, 0, 360, 36)
    return {"stem_end": STEM_END, "lines": [circle, [(0, 85), (bar_len, 85)]], "right": bar_len}


def _u():
    circle = arc(-20, 115, 20, 30, 0, 360, 36)
    return {"stem_end": STEM_END, "lines": [circle, [(0, 85), (40, 85), (40, STEM_END)]], "right": 40}


def _ei():
    return {"stem_end": STEM_END, "lines": [[(0, 85), (38, 136), (95, 80)]], "right": 95}


def _e():
    d = _ei()
    d["lines"].append([(95, 80), (95, STEM_END)])
    return d


def _ou():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END), (72, 90)]], "right": 72}


def _o():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END - 5), (70, 95), (70, STEM_END + 5)]], "right": 70}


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


# --- final sounds (Fig. 9), drawn at 0.62 of the figure's size; anchor = left end of the bar ---

def _fin_i():
    return [[(0, 0), (22, 0)], spline([(22, 0), (11, 14), (9, 32), (19, 46), (37, 51), (53, 42), (58, 30)])]


def _fin_tsu():
    return [[(0, 0), (46, 0)],
            spline([(46, 3), (32, 5), (26, 14), (34, 24), (44, 26)]),
            spline([(44, 26), (30, 28), (24, 38), (32, 48), (48, 50)])]


def _fin_ku():
    return [[(0, 0), (16, 0)], spline([(16, 0), (28, 26), (38, 52)]), spline([(38, 52), (50, 26), (66, 2)])]


def _fin_ki():
    return [[(0, 52), (70, 52)], [(38, 6), (38, 28)], [(38, 28), (18, 52)], [(38, 28), (60, 52)]]


def _fin_chi():
    return [[(0, 0), (26, 0)], spline([(26, 0), (26, 22), (44, 24), (52, 36), (44, 48), (26, 52), (16, 50)])]


FINAL_MARKS = {"i": _fin_i, "tsu": _fin_tsu, "ku": _fin_ku, "ki": _fin_ki, "chi": _fin_chi}
FINAL_BAR_Y = {"i": 80, "tsu": 80, "ku": 80, "chi": 80, "ki": 83}   # y of the anchor
FINAL_GAP = 10


def _shift(lines, dx, dy):
    return [[(x + dx, y + dy) for x, y in line] for line in lines]


def syllable_lines(initial, rime):
    """All strokes of one syllable in page pixels."""
    from model import NIGORI
    base = NIGORI.get(initial, initial)
    if initial == "w":
        lines = [[(0, 0), (0, STEM_END)], *INITIAL_MARKS["w"]]
        if rime.n:
            lines += n_hook("w")
        return lines
    v = VOWEL_MARKS[rime.vowel + ("_y" if rime.palatal else "")]()
    stem_top = INITIAL_STEM_TOP.get(base, 0)
    # With the n hook the stem itself runs up to the hook's top, unless the hook sits on another stroke.
    top = N_ANCHOR[base][1] - 25 if rime.n and N_ANCHOR[base][0] == 0 else stem_top
    lines = [[(0, top), (0, v["stem_end"])]]
    lines += INITIAL_MARKS[base]
    lines += v["lines"]
    if initial in NIGORI:
        lines += NIGORI_DOTS
    if rime.n:
        lines += n_hook(base)
    if rime.final:
        fy = FINAL_BAR_Y[rime.final]
        lines += _shift(FINAL_MARKS[rime.final](), v["right"] + FINAL_GAP, fy)
    return lines
