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

# h's left stem stands clear of the vowel marks' loops, which reach x = -44: the author's choice, the
# paper draws them touching
H_LEFT = -60

INITIAL_MARKS = {
    # A: the stem curls over to the right into an open loop
    "": [spline([(0, 14), (7, 5), (18, 0), (32, 1), (43, 10), (43, 23), (34, 32), (22, 35), (13, 33), (12, 25)], 6)],
    "k": [],
    "s": [[(-75, 30), (0, 0)]],
    "t": [[(0, 38), (65, 38)]],
    "n": [[(-36, 0), (-36, 85), (0, 5)]],
    "h": [[(H_LEFT, 0), (H_LEFT, STEM_END)]],
    "m": [[(-38, 28), (38, 28)], [(-38, 60), (38, 60)]],
    "r": [[(-40, 0), (46, 0)], [(46, 0), (14, 30)]],          # neither the stem nor the diagonal touches the other
    "y": [spline([(-26, 120), (-21, 82), (-12, 55), (3, 36), (14, 28), (25, 28), (38, 36), (51, 54)])],
    # W is a whole syllable (wa): an e-shaped loop across the stem, with a sweeping tail, stands in for the vowel.
    "w": [spline([(-8, 117), (20, 117), (31, 112), (34, 103), (30, 93), (14, 84), (-3, 83), (-24, 90), (-39, 103),
                  (-42, 117), (-35, 129), (-20, 138), (-3, 143), (14, 142), (41, 138), (68, 129), (88, 120),
                  (102, 109)], 6)],
}
INITIAL_STEM_TOP = {"": 14, "r": 13}      # A's stem starts where the loop begins; r's stops short of the bar
# over the a and uu loops the y arc is flatter and wider, to stay clear of them (Table 1)
Y_FLAT = [spline([(-50, 76), (-32, 54), (-10, 34), (12, 25), (35, 32), (52, 52)])]
# two straight strokes, the author's choice: the scan of Fig. 3 turns their tails down
NIGORI_DOTS = [[(29, 3), (45, 21)], [(49, -9), (65, 9)]]
# Extension, not in the paper: the p sounds take a small circle in the nigori position, as hiragana and
# katakana do (handakuten).
HANDAKUTEN = [arc(36, 6, 12, 12, 0, 360, 24)]
DIACRITIC_MARKS = {"nigori": NIGORI_DOTS, "handakuten": HANDAKUTEN}


# The n hook is a cup hanging at the top left of a stem, whose own top is the cup's right arm (Fig. 8, Table 3).
# For each initial: the x of that stem and the y of the cup's top.
N_CUP = {"": (0, 3), "k": (0, -5), "t": (0, -5), "w": (0, -5), "n": (-36, -5), "h": (H_LEFT, -5), "m": (0, -22)}
N_STEM_TOP = {"m": -20}          # m's stem grows upward to make room above its bars
# s and r have no stem top free: the cup is cut into the left end of the bar, replacing the plain initial.
N_INITIAL_MARKS = {
    "s": [[(-78, 13), (-78, 49), (-46, 49), (-46, 19), (0, 0)]],
    "r": [[(-68, 0), (-68, 31), (-36, 31), (-36, 0), (46, 0)], [(46, 0), (14, 30)]],
}


def cup(x, top):
    return [(x - 33, top), (x - 33, top + 35), (x, top + 35)]


# --- vowels (Figs. 4, 6, 7) -------------------------------------------------------------

def _a(short_tick=False):
    # Fig. 4: one curved stroke over the stem. From a tick at the upper right it runs down to the stem's
    # foot, round the left side, over the top and out into a tail.
    stroke = [(49, 59), (50, 71), (44, 86), (41, 96), (34, 115), (23, 130), (10, 142), (-3, 145), (-16, 143),
              (-30, 135), (-40, 124), (-41, 113), (-34, 100), (-16, 88), (0, 85), (22, 87), (41, 96), (53, 102),
              (63, 112), (72, 118)]
    if short_tick:          # under y the tick is cut short to clear the arc (Table 1)
        stroke[:2] = [(49, 74)]
    top = stroke.index((0, 85))
    # before a final the tail and the curve over the top give way to one straight bar (Table 2, ai)
    return {"stem_end": STEM_END, "lines": [spline(stroke, 6)],
            "final_lines": [spline(stroke[:top + 1], 6), [(0, 85), (55, 85)]], "right": 55}


def _i():
    bowl = spline([(0, 75), (-17, 81), (-35, 96), (-42, 117), (-35, 134), (-14, 146), (16, 147), (39, 137),
                   (50, 122), (52, 106)], 6)
    # before a final on the top line, the bowl's end carries on up into the lead-in bar
    lead = spline([(52, 106), (54, 94), (60, 87), (68, 85)], 6)
    return {"stem_end": 75, "lines": [bowl], "right": 52, "final_right": 66, "lead": lead,
            "top_attach": 68, "bottom_attach": 16}


def _d_bowl():
    """Fig. 4's UU: a loop down and to the left, coming back up to cross the stem."""
    return spline([(0, 127), (-4, 135), (-14, 142), (-23, 145), (-32, 141), (-40, 132), (-44, 122), (-44, 111),
                   (-37, 100), (-28, 92), (-16, 86), (0, 85)], 6)


def _uu(bar_len=40):
    return {"stem_end": 127, "lines": [_d_bowl(), [(0, 85), (bar_len, 85)]], "right": bar_len, "final_right": 18}


def _u():
    # UU with the vowel remover: the bar turns down
    return {"stem_end": 127, "lines": [_d_bowl(), [(0, 85), (40, 85), (40, STEM_END)]], "right": 40,
            "top_attach": 40, "bottom_attach": 40, "final_right": 45}


EI_STROKE = [(0, 112), (22, 90), (30, 89), (56, 137), (64, 143), (77, 142), (99, 92)]


def _ei():
    return {"stem_end": STEM_END, "lines": [EI_STROKE], "right": 99}


def _e():
    # the remover: the second rise goes on as high as the first, then drops well below the foot
    return {"stem_end": STEM_END, "lines": [[*EI_STROKE, (108, 83), (108, 162)]], "right": 108, "final_right": 113,
            "top_attach": 108, "bottom_attach": 108}


def _ou():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END), (78, 85)]], "right": 78}


def _o():
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END - 5), (74, 85), (74, 160)]], "right": 74, "final_right": 79,
            "top_attach": 74, "bottom_attach": 74}


def _cup(left, right):
    """Fig. 7's small ya and yuu: a little loop hanging under the bar."""
    w = right - left
    return [(left, 85), (left + 0.05 * w, 97), (left + 0.32 * w, 108), (left + 0.64 * w, 109), (right - 0.03 * w, 99),
            (right, 85)]


def _ya():
    a = _a()
    bowl, loop = a["final_lines"][0], _cup(56, 90)
    a.update(lines=[bowl, [(0, 85), (115, 85)], loop], final_lines=[bowl, [(0, 85), (96, 85)], loop], right=96)
    return a


def _yuu():
    d = _uu(91)
    d["final_lines"] = [d["lines"][0], [(0, 85), (70, 85)], _cup(28, 64)]
    d["lines"].append(_cup(28, 64))
    d["right"] = d["final_right"] = 70
    return d


def _you():
    # the diagonal carries on into a loop, crosses itself and leaves a short tail
    stroke = spline([(61, 97), (74, 84), (88, 78), (98, 65), (96, 52), (85, 45), (73, 45), (61, 50), (56, 62),
                     (61, 75), (73, 82), (91, 86), (109, 90)], 6)
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END), (61, 97)], stroke], "right": 109}


def _yu():
    # the remover's foot loops to the left, crosses itself and turns down on the right
    d = _u()
    d["lines"] = [d["lines"][0], [(0, 85), (40, 85), (40, 121)],
                  spline([(40, 121), (39, 134), (36, 143), (26, 147), (19, 143), (17, 133), (23, 125), (33, 121),
                          (48, 120), (59, 125), (63, 133), (63, 147)], 6)]
    d["right"], d["final_right"] = 63, 68
    return d


def _yo():
    d = _o()
    d["lines"] = [[(0, STEM_END - 5), (74, 85), (74, 132)],
                  spline([(74, 132), (74, 148), (69, 158), (58, 160), (54, 153), (55, 143), (63, 137), (74, 134),
                          (87, 134), (95, 141), (98, 149), (98, 161)], 6)]
    d["right"], d["final_right"] = 98, 103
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
            "join": 56, "left": 45, "from": "top"},
    # the scan's arms run side by side just above the stem; at the font's weight that slot clogs, so
    # they meet in one point
    "ku": {"lines": [[(0, 0), (22, 1), (47, 25), (59, 45), (65, 60), (70, 76), (70, 93)],
                     [(70, 76), (75, 60), (82, 44), (92, 27), (99, 20), (110, 14), (126, 14)]],
           "join": 22, "from": "top"},
    "ki": {"lines": [[(0, 0), (16, -5), (38, -27), (49, -41), (50, -62)],
                     [(49, -41), (53, -38), (58, -34), (61, -27), (79, -9), (92, -3), (123, -4)]],
           "join": 0, "from": "bottom"},
    "chi": {"lines": [[(0, 0), (44, 0), (45, 40), (42, 42), (23, 42), (14, 45), (5, 53), (2, 70), (3, 85), (10, 95), (19, 99), (40, 101), (55, 99), (70, 94), (87, 83)]],
            "join": 44, "left": 2, "from": "top"},
    # Extension, not in the paper: a doubled consonant (small tsu in kana). A bar with a short stroke hanging
    # from its middle, unlike any of the five above.
    "q": {"lines": [[(0, 0), (60, 0)], [(34, 0), (34, 56)]], "join": 34, "left": 26, "from": "top"},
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
    # the mark's own shape must clear the vowel mark: from its join on, or from "left" where it reaches back
    right = vowel.get("final_right", vowel["right"])
    start = right + FINAL_GAP - spec.get("left", spec["join"]) * FINAL_SX
    lines = [[(x + start, yy + y) for x, yy in line] for line in _scaled(spec["lines"])]
    if top:
        # the mark's bar is the lead-in: it begins where it meets the vowel mark (at "top_attach" where the
        # vowel mark names a point), not at the figure's left end
        (x0, y0), *rest = lines[0]
        lines[0] = [(attach or max(min(x0, right), 0), y0), *rest]
        if "lead" in vowel:
            lines.append(vowel["lead"])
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
        v = {"right": 122, "top_attach": 0, "bottom_attach": 0}    # clear of the tail's tip at x = 102
    else:
        key = rime.vowel + ("_y" if rime.palatal else "")
        v = _a(short_tick=True) if base == "y" and key == "A" else VOWEL_MARKS[key]()
        v.setdefault("top_attach", 0)
        v.setdefault("bottom_attach", 0)
        top = INITIAL_STEM_TOP.get(base, 0)
        if rime.n:
            top = N_STEM_TOP.get(base, top)
        vowel_lines = v.get("final_lines", v["lines"]) if rime.final else v["lines"]
        lines = [[(0, top), (0, v["stem_end"])]]
        if base == "y" and rime.vowel in ("A", "U", "UU"):
            lines += Y_FLAT
        elif rime.n and base in N_INITIAL_MARKS:
            lines += N_INITIAL_MARKS[base]
        else:
            lines += INITIAL_MARKS[base]
        lines += vowel_lines
        lines += DIACRITIC_MARKS.get(DIACRITIC.get(initial), [])
    if rime.n and base in N_CUP:
        lines.append(cup(*N_CUP[base]))
    if rime.final:
        lines += final_after(rime.final, v)
    return lines
