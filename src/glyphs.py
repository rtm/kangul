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


def bezier(start, *parts, steps=48):
    """A stroke as a chain of cubic Béziers. Each part is (control, control, end) for a curve, or a point
    for a straight run. Neighbouring controls are kept in line with their joint, so the stroke stays smooth."""
    out = [start]
    for part in parts:
        if not isinstance(part[0], tuple):
            out.append(part)
            continue
        p0, (c1, c2, p3) = out[-1], part
        for i in range(1, steps + 1):
            t = i / steps
            u = 1 - t
            out.append(tuple(u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p3[k]
                             for k in (0, 1)))
    return out


# --- initials (Fig. 2): decorations on the stem; the stem itself is drawn by the rime ---

H_LEFT = -32    # h's left stem, as near the main one as the paper has it
H_CLEAR = 16    # but at least this far beyond a vowel mark that reaches left
N_GAP = 20      # from h's left stem to the n cup beside it


def h_stem(x):
    return [(x, 0), (x, STEM_END)]



INITIAL_MARKS = {
    # A: the stem curls over to the right into an open loop
    "": [bezier((0, 14), ((0, 6), (10, 0), (23, 0)), ((34, 0), (44, 7), (44, 18)), ((44, 28), (35, 35), (24, 35)),
                ((16, 35), (12, 31), (12, 25)))],
    "k": [],
    "s": [[(-75, 30), (0, 0)]],
    "t": [[(0, 38), (65, 38)]],
    "n": [[(-36, 0), (-36, 85), (0, 5)]],
    "h": [h_stem(H_LEFT)],
    "m": [[(-38, 28), (38, 28)], [(-38, 60), (38, 60)]],
    "r": [[(-40, 0), (46, 0)], [(46, 0), (14, 30)]],          # neither the stem nor the diagonal touches the other
    "y": [bezier((-26, 120), ((-23, 78), (-12, 48), (5, 34)), ((16, 25), (34, 25), (51, 54)))],
    # W is a whole syllable (wa): an e-shaped loop across the stem, with a sweeping tail, stands in for the vowel.
    "w": [bezier((-8, 117), (18, 117), ((28, 117), (34, 111), (34, 102)), ((34, 91), (18, 83), (0, 83)),
                 ((-23, 83), (-42, 99), (-42, 116)), ((-42, 132), (-20, 143), (2, 143)),
                 ((40, 143), (80, 128), (102, 109)))],
}
INITIAL_STEM_TOP = {"": 14, "r": 13}      # A's stem starts where the loop begins; r's stops short of the bar
# over the a and uu loops the y arc is flatter and wider, to stay clear of them (Table 1)
Y_FLAT = [bezier((-50, 76), ((-34, 52), (-14, 26), (10, 26)), ((26, 26), (40, 36), (52, 52)))]
# two straight strokes, the author's choice: the scan of Fig. 3 turns their tails down
NIGORI_DOTS = [[(29, 3), (45, 21)], [(49, -9), (65, 9)]]
# Extension, not in the paper: the p sounds take a small circle in the nigori position, as hiragana and
# katakana do (handakuten).
HANDAKUTEN = [arc(36, 6, 12, 12, 0, 360, 24)]
DIACRITIC_MARKS = {"nigori": NIGORI_DOTS, "handakuten": HANDAKUTEN}


# The n hook is a cup hanging at the top left of a stem, whose own top is the cup's right arm (Fig. 8, Table 3).
# For each initial: the x of that stem and the y of the cup's top.
N_CUP = {"": (0, 3), "k": (0, -5), "t": (0, -5), "w": (0, -5), "n": (-36, -5), "m": (0, -22)}
N_STEM_TOP = {"m": -20}          # m's stem grows upward to make room above its bars
# s and r have no stem top free: the cup is cut into the left end of the bar, replacing the plain initial.
N_INITIAL_MARKS = {
    "s": [bezier((-78, 13), ((-78, 61), (-46, 61), (-46, 19)), (0, 0))],
    "r": [bezier((-68, 0), ((-68, 41), (-36, 41), (-36, 0)), (46, 0)), [(46, 0), (14, 30)]],
}


def cup(x, top):
    """Down the left, round the bottom and up into the stem. Rounded as handwriting would have it, the
    author's choice: the paper's plotter drew it nearly square."""
    return bezier((x - 33, top), ((x - 33, top + 46), (x, top + 46), (x, top + 14)))


def free_cup(x, top):
    """The cup on its own, its right arm drawn to the top where a stem would otherwise serve."""
    return cup(x, top) + [(x, top)]


# --- vowels (Figs. 4, 6, 7) -------------------------------------------------------------

def _a(short_tick=False):
    # Fig. 4: one curved stroke over the stem. From a tick at the upper right it runs down to the stem's
    # foot, round the left side, over the top and out into a tail.
    if short_tick:          # under y the tick is cut short to clear the arc (Table 1)
        start, tick = (48, 74), ((47, 81), (44, 89), (41, 96))
    else:
        start, tick = (49, 59), ((51, 72), (46, 84), (41, 96))
    body = [tick, ((34, 113), (19, 145), (-4, 145)), ((-24, 145), (-41, 130), (-41, 115)),
            ((-41, 99), (-22, 85), (0, 85))]
    tail = [((30, 85), (48, 96), (56, 104)), ((62, 110), (66, 114), (73, 118))]
    # before a final the tail and the curve over the top give way to one straight bar (Table 2, ai)
    return {"stem_end": STEM_END, "lines": [bezier(start, *body, *tail)],
            "final_lines": [bezier(start, *body), [(0, 85), (55, 85)]], "right": 55}


def _i():
    bowl = bezier((0, 75), ((-24, 80), (-42, 97), (-42, 117)), ((-42, 135), (-22, 147), (3, 147)),
                  ((31, 147), (52, 131), (52, 106)))
    # before a final on the top line, the bowl's end carries on up into the lead-in bar
    lead = bezier((52, 106), ((52, 92), (58, 85), (70, 85)))
    return {"stem_end": 75, "lines": [bowl], "right": 52, "final_right": 66, "lead": lead,
            "top_attach": 68, "bottom_attach": 16}


def _d_bowl():
    """Fig. 4's UU: a loop down and to the left, coming back up to cross the stem."""
    return bezier((0, 127), ((0, 136), (-12, 145), (-22, 145)), ((-33, 145), (-44, 130), (-44, 117)),
                  ((-44, 99), (-24, 85), (0, 85)))


def _uu(bar_len=40):
    return {"stem_end": 127, "lines": [_d_bowl(), [(0, 85), (bar_len, 85)]], "right": bar_len, "final_right": 18}


def _u():
    # UU with the vowel remover: the bar turns down
    return {"stem_end": 127, "lines": [_d_bowl(), [(0, 85), (40, 85), (40, STEM_END)]], "right": 40,
            "top_attach": 40, "bottom_attach": 40, "final_right": 45}


EI_STROKE = bezier((0, 112), (19, 93), ((24, 88), (31, 87), (35, 95)), (55, 133),
                   ((59, 141), (63, 143), (69, 143)), ((76, 143), (79, 140), (82, 133)), (99, 92))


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
    return bezier((left, 85), ((left, 117), (right, 117), (right, 85)))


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
    loop = bezier((61, 97), ((73, 88), (99, 80), (99, 61)), ((99, 51), (89, 45), (78, 45)),
                  ((66, 45), (56, 52), (56, 63)), ((56, 80), (84, 86), (109, 90)))
    return {"stem_end": STEM_END, "lines": [[(0, STEM_END), (61, 97)], loop], "right": 109}


def _yu():
    # the remover's foot loops to the left, crosses itself and turns down on the right
    d = _u()
    d["lines"] = [d["lines"][0], [(0, 85), (40, 85), (40, 121)],
                  bezier((40, 121), ((40, 137), (37, 147), (27, 147)), ((21, 147), (17, 142), (17, 135)),
                         ((17, 126), (30, 120), (45, 120)), ((57, 120), (63, 128), (63, 136)), (63, 147))]
    d["right"], d["final_right"] = 63, 68
    return d


def _yo():
    d = _o()
    d["lines"] = [[(0, STEM_END - 5), (74, 85), (74, 132)],
                  bezier((74, 132), ((74, 150), (72, 160), (63, 160)), ((57, 160), (54, 156), (54, 150)),
                         ((54, 141), (66, 134), (80, 134)), ((92, 134), (98, 141), (98, 149)), (98, 161))]
    d["right"], d["final_right"] = 98, 103
    return d


VOWEL_MARKS = {
    "A": _a, "I": _i, "UU": _uu, "U": _u, "EI": _ei, "E": _e, "OU": _ou, "O": _o,
    "A_y": _ya, "UU_y": _yuu, "OU_y": _you, "U_y": _yu, "O_y": _yo,
}


# --- final sounds (Fig. 9) ---------------------------------------------------------------
#
# Each mark follows the centerline of the scan's Fig. 9 (scripts/trace_fig9.py prints it), redrawn
# as Béziers. Coordinates are scan pixels, y down, with the origin at the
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
                    bezier((68, 2), ((52, 12), (43, 27), (43, 45)), ((43, 70), (65, 91), (95, 91)),
                           ((108, 91), (119, 87), (128, 80)))],
          "join": 58, "from": "top"},
    "tsu": {"lines": [[(0, 0), (89, 0)],
                      bezier((58, 1), ((49, 10), (46, 18), (46, 27)), ((46, 38), (52, 44), (61, 49))),
                      bezier((61, 49), ((51, 55), (45, 63), (45, 73)), ((45, 88), (57, 97), (73, 97)),
                             ((85, 97), (95, 93), (103, 87))),
                      [(60, 49), (83, 48)]],
            "join": 56, "left": 45, "from": "top"},
    "ku": {"lines": [bezier((0, 0), (22, 0), ((40, 3), (70, 46), (70, 76)), (70, 93)),
                     bezier((70, 76), ((70, 48), (94, 14), (126, 14)))],
           "join": 22, "from": "top"},
    "ki": {"lines": [bezier((0, 0), ((26, -2), (49, -22), (49, -41)), (49, -62)),
                     bezier((49, -41), ((49, -20), (78, -3), (123, -3)))],
           "join": 0, "from": "bottom"},
    "chi": {"lines": [bezier((0, 0), (44, 0), (45, 38), ((45, 41), (43, 42), (40, 42)), (24, 42),
                             ((10, 43), (2, 55), (2, 72)), ((2, 92), (16, 101), (38, 101)),
                             ((56, 101), (74, 94), (87, 83)))],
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
        elif base == "h":
            x = min(H_LEFT, min(x for line in vowel_lines for x, _ in line) - H_CLEAR)
            lines.append(h_stem(x))
            if rime.n:
                lines.append(free_cup(x - N_GAP, -5))
        else:
            lines += INITIAL_MARKS[base]
        lines += vowel_lines
        lines += DIACRITIC_MARKS.get(DIACRITIC.get(initial), [])
    if rime.n and base in N_CUP:
        lines.append(cup(*N_CUP[base]))
    if rime.final:
        lines += final_after(rime.final, v)
    return lines
