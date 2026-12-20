"""Stroke geometry for the Kangul marks, drawn as a hand with a pen would write them.

Coordinates are in "page pixels": one whole character (initial stem plus vowel) is about 145 px
tall. x runs right from the stem, y runs down from the top of the stem. `place()` in build_font.py
converts to font units. Every mark is a list of strokes; a stroke is the pen's path (a lone point
is a dot).

The paper's plotter figures say which strokes each mark is made of, not how they must look. The
shapes here are free: the stem runs straight on into its vowel, nothing is ruler-straight and
corners are turned as a pen turns them.
"""

import math

STEM_END = 145   # bottom of a character, y below the top of the stem


class Stroke(list):
    """The points the pen passes through. A flick leaves the paper on the move, so it thins at the end."""

    def __init__(self, points, flick=False):
        super().__init__(points)
        self.flick = flick


def arc(cx, cy, rx, ry, a0, a1, n=28):
    """Elliptical arc; angles in degrees, 0 = right, 90 = up on the page (y grows downward)."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy - ry * math.sin(a)))
    return Stroke(pts)


def pen(start, *parts, flick=False, steps=48):
    """A stroke as a chain of cubic Béziers, each part (control, control, end)."""
    out = [start]
    for c1, c2, p3 in parts:
        p0 = out[-1]
        for i in range(1, steps + 1):
            t = i / steps
            u = 1 - t
            out.append(tuple(u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p3[k]
                             for k in (0, 1)))
    return Stroke(out, flick)


def bar(x0, x1, y, rise=2):
    """A stroke across, from left to right: it rises a little and is very slightly arched."""
    w = x1 - x0
    return ((x0 + w * .35, y - rise * .7), (x0 + w * .7, y - rise * 1.2), (x1, y - rise))


# --- the stem ---------------------------------------------------------------------------

def stem(vowel, top=0):
    """The downstroke of a character, carried on into the vowel where the vowel begins with it."""
    x, y = vowel.get("foot", (-1, STEM_END + 1))
    h = y - top
    bow = 0 if vowel.get("straight") else 2.5       # a hand's slight curve, or dead straight to a corner
    down = ((bow, top + h * .3), (bow, top + h * .7), (x, y))
    return pen((0, top), down, *vowel.get("tail", ()), flick=vowel.get("flick", False))


# --- initials (Fig. 2): decorations on the stem; the stem itself is drawn with the vowel ---

H_LEFT = -46    # h's left stem
H_CLEAR = 28    # but at least this far beyond a vowel mark that reaches left
N_LEFT = -50    # n's left downstroke


def h_stem(x):
    return pen((x, 2), ((x + 2, 40), (x + 2, 100), (x - 2, 144)))


def r_hook(start_x, lead=()):
    """r's bar and the diagonal turned back under its right end, in one stroke."""
    return pen((start_x, 1), *lead, ((-10, -1), (20, -2), (40, -2)), ((48, -2), (49, 2), (43, 8)),
               ((34, 16), (24, 23), (15, 30)))


INITIAL_MARKS = {
    # A: the stem curls over to the right into an open loop
    "": [pen((0, 14), ((0, 5), (10, 0), (23, 0)), ((35, 0), (45, 7), (44, 18)), ((43, 29), (34, 36), (24, 35)),
             ((16, 34), (11, 30), (13, 24)))],
    "k": [],
    # S: the pen starts low on the left and sweeps up into the top of the stem
    "s": [pen((-72, 58), ((-50, 58), (-18, 42), (-1, 2)))],
    "t": [pen((2, 40), ((20, 40), (44, 37), (64, 33)))],
    "n": [pen((N_LEFT, 2), ((N_LEFT - 2, 24), (N_LEFT - 3, 46), (N_LEFT, 60)),
              ((N_LEFT + 3, 72), (-40, 68), (-33, 55)), ((-23, 36), (-12, 17), (0, 4)))],
    "h": [h_stem(H_LEFT)],
    "m": [pen((-38, 30), bar(-38, 38, 30, 4)), pen((-38, 62), bar(-38, 38, 62, 4))],
    "r": [r_hook(-40)],
    "y": [pen((-26, 120), ((-23, 78), (-12, 48), (5, 34)), ((16, 25), (34, 25), (51, 54)))],
    # W is a whole syllable (wa): an e-shaped loop across the stem, with a sweeping tail, stands in for the vowel.
    "w": [pen((-8, 117), ((0, 118), (10, 118), (18, 116)), ((28, 115), (34, 110), (34, 102)),
              ((34, 91), (18, 83), (0, 83)), ((-23, 83), (-42, 99), (-42, 116)), ((-42, 132), (-20, 143), (2, 143)),
              ((40, 143), (80, 128), (102, 109)), flick=True)],
}
INITIAL_STEM_TOP = {"": 14, "r": 13}      # A's stem starts where the loop begins; r's stops short of the bar
# over the a and uu loops the y arc is flatter and wider, to stay clear of them
Y_FLAT = [pen((-50, 76), ((-34, 52), (-14, 26), (10, 26)), ((26, 26), (40, 36), (52, 52)))]
NIGORI_DOTS = [pen((29, 3), ((35, 6), (41, 12), (45, 21))), pen((49, -9), ((55, -6), (61, 1), (65, 9)))]
# Extension, not in the paper: the p sounds take a small circle in the nigori position, as hiragana and
# katakana do (handakuten).
HANDAKUTEN = [arc(36, 6, 12, 12, 100, 462, 40)]
DIACRITIC_MARKS = {"nigori": NIGORI_DOTS, "handakuten": HANDAKUTEN}


# The n hook is a cup hanging at the top left of a stem, whose own top is the cup's right arm.
# For each initial: the x of that stem and the y of the cup's top. (h: at its left stem, wherever that is.)
N_CUP = {"": (0, 3), "k": (0, -5), "t": (0, -5), "w": (0, -5), "n": (N_LEFT, -5), "m": (0, -22)}
N_STEM_TOP = {"m": -20}          # m's stem grows upward to make room above its bars


def cup(x, top):
    """Down the left, round the bottom and up into the stem."""
    return pen((x - 32, top), ((x - 36, top + 44), (x - 3, top + 52), (x, top + 14)))


def free_cup(x, top):
    """The cup on its own, its right arm drawn to the top where a stem would otherwise serve."""
    full = cup(x, top)
    return Stroke([*full, (x, top)])


# s and r have no stem top free: the cup is cut into the left end of the bar, replacing the plain initial.
N_INITIAL_MARKS = {
    "s": [pen((-78, 14), ((-82, 44), (-72, 60), (-62, 59)), ((-49, 57), (-45, 40), (-46, 20)),
              ((-32, 12), (-16, 6), (0, 0)))],
    "r": [r_hook(-66, lead=(((-72, 30), (-62, 42), (-52, 41)), ((-40, 39), (-37, 22), (-37, 3))))],
}


# --- vowels (Figs. 4, 6, 7) -------------------------------------------------------------
#
# A vowel function takes `final` (a final follows) and `under_bar` (that final's lead-in runs along
# the top, so the vowel does not draw its own bar there). It returns:
#   foot, tail, flick   how the stem carries on into the vowel (see stem())
#   lines               the vowel's other strokes
#   right, final_right, top_attach, bottom_attach   where a final joins

def _a_stroke(under_bar, final, short_tick, bar_to, extra=()):
    """From a tick at the upper right, down to the stem's foot, round the left, over the top and out."""
    if short_tick:          # under y the tick is cut short to clear the arc
        start, tick = (48, 74), ((49, 82), (46, 90), (41, 97))
    else:
        start, tick = (49, 61), ((52, 74), (47, 85), (41, 97))
    body = [tick, ((33, 118), (19, 147), (-5, 146)), ((-25, 145), (-43, 132), (-42, 114)),
            ((-41, 96), (-22, 84), (0, 85))]
    if not final:
        tail = [((30, 84), (48, 95), (57, 104)), ((63, 111), (68, 115), (75, 118))]
        return pen(start, *body, *tail, flick=True)
    if under_bar:
        return pen(start, *body)
    return pen(start, *body, bar(0, bar_to, 85, 2), *extra)


def _from_stem(vowel, under_bar):
    """Where the final draws the top bar for the vowel, the bar has to start back at the stem."""
    if under_bar:
        vowel["top_attach"] = 1
    return vowel


def _a(final=False, under_bar=False, short_tick=False):
    return _from_stem({"lines": [_a_stroke(under_bar, final, short_tick, 55)], "right": 55}, under_bar)


def _i(final=False, under_bar=False):
    # straight down, then a definite corner: the pen stops and sets off down to the left
    tail = [((-13, 91), (-43, 98), (-43, 121)), ((-42, 142), (-20, 149), (4, 147)),
            ((34, 145), (54, 130), (52, 104))]
    if under_bar:            # the bowl's end carries on up into the lead-in bar
        tail.append(((52, 92), (58, 85), (70, 84)))
    return {"foot": (0, 82), "straight": True, "tail": tail, "flick": not under_bar, "lines": [], "right": 52, "final_right": 66,
            "top_attach": 66, "bottom_attach": 16}


BOWL = (((0, 134), (-10, 146), (-22, 146)), ((-34, 146), (-44, 132), (-44, 117)), ((-44, 99), (-24, 85), (0, 85)))


def _uu(final=False, under_bar=False):
    tail = list(BOWL) if under_bar else [*BOWL, bar(0, 40, 85, 2)]
    return _from_stem({"foot": (0, 118), "tail": tail, "lines": [], "right": 40, "final_right": 18}, under_bar)


SHOULDER = (((14, 84), (25, 82), (34, 85)), ((40, 87), (42, 94), (41, 102)))


def _u(final=False, under_bar=False):
    # UU with the vowel remover: the bar turns down
    tail = [*BOWL, *SHOULDER, ((40, 118), (39, 132), (42, 147))]
    return {"foot": (0, 118), "tail": tail, "lines": [], "right": 40, "top_attach": 34, "bottom_attach": 40,
            "final_right": 45}


EI_PARTS = (((14, 101), (27, 84), (37, 97)), ((46, 112), (49, 132), (61, 142)), ((72, 149), (81, 140), (86, 126)))


def _ei(final=False, under_bar=False):
    wave = pen((1, 114), *EI_PARTS, ((91, 112), (95, 101), (103, 90)), flick=True)
    return {"lines": [wave], "right": 101}


def _e(final=False, under_bar=False):
    # the remover: the second rise goes on as high as the first, then drops to the foot
    wave = pen((1, 114), *EI_PARTS, ((92, 108), (98, 82), (107, 83)), ((113, 85), (110, 100), (108, 116)),
               ((107, 126), (108, 136), (109, STEM_END + 1)))
    return {"lines": [wave], "right": 109, "final_right": 115, "top_attach": 106, "bottom_attach": 108}


def _ou(final=False, under_bar=False):
    tail = [((-1, 142), (7, 149), (17, 141)), ((37, 126), (58, 105), (82, 82))]
    return {"foot": (0, 122), "tail": tail, "flick": True, "lines": [], "right": 82}


RISE = (((-1, 141), (7, 147), (18, 137)), ((36, 120), (50, 103), (64, 92)), ((73, 83), (78, 87), (77, 101)))


def _o(final=False, under_bar=False):
    tail = [*RISE, ((74, 124), (75, 136), (76, STEM_END + 1))]
    return {"foot": (0, 124), "tail": tail, "lines": [], "right": 77, "final_right": 80, "top_attach": 72,
            "bottom_attach": 74}


def _cup(left, right):
    """Fig. 7's small ya and yuu: a little loop hanging under the bar."""
    return pen((left, 85), ((left - 3, 118), (right + 3, 118), (right, 84)))


def _ya(final=False, under_bar=False):
    stroke = _a_stroke(under_bar, True, False, 96 if final else 115)
    return _from_stem({"lines": [stroke, _cup(56, 90)], "right": 96}, under_bar)


def _yuu(final=False, under_bar=False):
    bar_to = 70 if final else 91
    tail = list(BOWL) if under_bar else [*BOWL, bar(0, bar_to, 85, 2)]
    vowel = {"foot": (0, 118), "tail": tail, "lines": [_cup(28, 64)], "right": 70, "final_right": 70}
    return _from_stem(vowel, under_bar)


def _you(final=False, under_bar=False):
    # the rise carries on into a loop, crosses itself and leaves a short tail
    tail = [((-1, 142), (7, 148), (17, 140)), ((31, 126), (46, 108), (62, 96)), ((80, 85), (100, 76), (99, 60)),
            ((98, 46), (86, 43), (75, 46)), ((60, 50), (53, 62), (59, 73)), ((68, 87), (90, 86), (112, 90))]
    return {"foot": (0, 122), "tail": tail, "flick": True, "lines": [], "right": 112}


def _yu(final=False, under_bar=False):
    # the remover's foot loops to the left, crosses itself and turns down on the right
    tail = [*BOWL, *SHOULDER, ((40, 109), (40, 115), (40, 121)), ((40, 137), (37, 147), (27, 147)),
            ((21, 147), (17, 142), (17, 135)), ((17, 126), (30, 120), (45, 120)), ((57, 120), (63, 128), (63, 136)),
            ((63, 140), (63, 144), (64, 148))]
    return {"foot": (0, 118), "tail": tail, "lines": [], "right": 63, "final_right": 68, "top_attach": 34,
            "bottom_attach": 40}


def _yo(final=False, under_bar=False):
    tail = [*RISE, ((75, 106), (74, 112), (74, 116)), ((74, 134), (72, 144), (63, 144)),
            ((57, 144), (54, 140), (54, 134)), ((54, 125), (66, 118), (80, 118)), ((92, 118), (98, 125), (98, 133)),
            ((98, 137), (98, 142), (99, STEM_END + 1))]
    return {"foot": (0, 124), "tail": tail, "lines": [], "right": 99, "final_right": 103, "top_attach": 72,
            "bottom_attach": 74}


VOWEL_MARKS = {
    "A": _a, "I": _i, "UU": _uu, "U": _u, "EI": _ei, "E": _e, "OU": _ou, "O": _o,
    "A_y": _ya, "UU_y": _yuu, "OU_y": _you, "U_y": _yu, "O_y": _yo,
}


def vowel_strokes(vowel, top=0):
    """A vowel mark with its stem."""
    return [stem(vowel, top), *vowel["lines"]]


# --- final sounds (Fig. 9) ---------------------------------------------------------------
#
# Coordinates are Fig. 9's scan pixels, y down, with the origin at the far end of the dotted
# lead-in: the left end of the solid bar (i, tsu, ku, chi), or the foot of the rising stroke (ki).
# The lead-in itself says where the mark joins the vowel mark, so a final starts level with the top
# of the vowel mark (y = FINAL_TOP_Y), or, for ki, with its bottom (y = STEM_END), and a bar runs
# from the vowel mark to wherever the final's own shape begins. SX and SY take the figure's size to
# the size the same marks have beside a vowel.

FINAL_SX = 1.2          # wider than the figure, so a final stays open at text size
FINAL_SY = 0.85         # ki only, which rises from the foot; the others are fitted to the foot (see _final)
FINAL_TOP_Y = 85
FINAL_GAP = 12

FINALS = {
    # bar = where the lead-in bar ends; on = how the same stroke carries on from there;
    # lines = the mark's other strokes; join = where its own shape begins; left = how far back it reaches;
    # h = how far below the lead-in bar its lowest point is, which _final scales to end on the stem's foot
    "i": {"bar": 94, "on": (), "lines": [((54, 2), ((54, 22), (54, 44), (54, 62)), ((54, 76), (64, 88), (80, 88)),
                                          ((96, 88), (110, 84), (122, 74)))],
          "join": 54, "h": 88, "from": "top"},
    # tsu: two round bowls of one size that share the middle bar
    "tsu": {"bar": 90, "on": (), "lines": [((90, 3), ((72, 1), (58, 12), (58, 27)), ((58, 41), (72, 51), (90, 51))),
                                           ((90, 51), ((72, 51), (58, 62), (58, 76)), ((58, 90), (72, 100), (90, 98)))],
            "join": 58, "left": 58, "h": 99, "from": "top"},
    "ku": {"bar": 22, "on": (((44, 2), (70, 40), (70, 76)), ((70, 82), (70, 88), (71, 94))),
           "lines": [((70, 76), ((71, 46), (94, 14), (128, 12)))],
           "join": 22, "h": 94, "from": "top"},
    "ki": {"bar": 0, "on": (((28, -2), (49, -20), (49, -41)), ((49, -48), (49, -56), (50, -63))),
           "lines": [((49, -41), ((50, -18), (80, -1), (124, -5)))],
           "join": 0, "from": "bottom"},
    "chi": {"bar": 44, "on": (((48, 14), (48, 30), (44, 38)), ((40, 44), (32, 42), (24, 43)),
                              ((10, 45), (2, 56), (2, 72)), ((2, 92), (16, 101), (38, 101)),
                              ((56, 101), (74, 94), (89, 81))),
            "lines": [], "join": 44, "left": 2, "h": 101, "from": "top"},
}


def _final(spec, start, y, attach):
    """A final's strokes with the figure's origin at (start, y) and the lead-in beginning at attach.

    A final that hangs from the lead-in bar is scaled in height so that its lowest point lands on the foot
    of the stem, not below it."""
    sy = (STEM_END - FINAL_TOP_Y) / spec["h"] if spec["from"] == "top" else FINAL_SY

    def at(p):
        return (start + p[0] * FINAL_SX, y + p[1] * sy)

    def parts(items):
        return [tuple(at(p) for p in part) for part in items]

    end = at((spec["bar"], 0))[0]
    out = []
    first = (attach, y)
    lead = [bar(attach, end, y, 1.5)] if end - attach > 1 else []
    on = parts(spec["on"])
    if lead and on:                      # the bar rose a little; let the rest of the stroke leave from there
        on = [(on[0][0], on[0][1], on[0][2]), *on[1:]]
    if lead or on:
        out.append(pen(first, *lead, *on))
    for line_start, *rest in spec["lines"]:
        out.append(pen(at(line_start), *parts(rest)))
    return out


def final_mark(name):
    """A final's strokes on their own, origin at the lead-in's far end, in page pixels (for the loose marks)."""
    spec = FINALS[name]
    rise = 63 * FINAL_SY if spec["from"] == "bottom" else 0     # ki rises above its lead-in
    return _final(spec, 0, rise, 0)


def final_after(name, vowel):
    """A final placed after a vowel mark (the dict a vowel function returns): its strokes, joined to the vowel mark."""
    spec = FINALS[name]
    top = spec["from"] == "top"
    y = FINAL_TOP_Y if top else STEM_END
    attach = vowel["top_attach"] if top else vowel["bottom_attach"]
    # the mark's own shape must clear the vowel mark: from its join on, or from "left" where it reaches back
    right = vowel.get("final_right", vowel["right"])
    start = right + FINAL_GAP - spec.get("left", spec["join"]) * FINAL_SX
    if top:
        # the mark's bar is the lead-in: it begins where it meets the vowel mark (at "top_attach" where the
        # vowel mark names a point), not at the figure's left end
        return _final(spec, start, y, attach or max(min(start, right), 0))
    return _final(spec, start, y, min(attach, start))


# --- the little tsu (extension) ----------------------------------------------------------
#
# A syllable is written as it is said (ga in gakkou), and the small tsu is a loop on it: the vowel
# mark's last stroke carries on round, without the pen lifting. The loop is part of the character.

CURL_RADIUS = 15


def curl(stroke, over_the_top):
    """Extend the stroke round a full ring, back to where the ring began.

    A stroke that arrives along the top curls down and around; one that arrives along the bottom
    curls up and around.
    """
    end = stroke[-1]
    before = next(p for p in reversed(stroke) if math.dist(p, end) > 3)
    d = math.dist(before, end)
    t = ((end[0] - before[0]) / d, (end[1] - before[1]) / d)
    n = (-t[1], t[0]) if over_the_top else (t[1], -t[0])

    r = CURL_RADIUS
    for i in range(1, 65):
        a = math.tau * i / 64
        along, across = r * math.sin(a), r * (1 - math.cos(a))
        stroke.append((end[0] + t[0] * along + n[0] * across, end[1] + t[1] * along + n[1] * across))
    stroke.flick = False


def curl_vowel(rime, vowel, lines):
    """Put the loop on the vowel mark of a short syllable: ga, ju, i."""
    # the mark is its own stroke after the stem (a, e, ya) or the stem carried on (i, u, o, yu, yo)
    stroke = lines[1] if vowel["lines"] else lines[0]
    # i ends going up and ya along the top: both turn clockwise. The rest end low and turn up and around.
    over_the_top = rime.key[:-1] in ("i", "ya")
    if not over_the_top:        # a stroke arriving heading down stops a ring's height above the foot, so the ring does too
        while len(stroke) > 3 and stroke[-1][1] > STEM_END - CURL_RADIUS and stroke[-1][1] >= stroke[-2][1]:
            stroke.pop()
    curl(stroke, over_the_top)


def syllable_lines(initial, rime):
    """All strokes of one syllable in page pixels."""
    from model import BASE_MARK, DIACRITIC
    if initial == "k":
        import ruled
        if ruled.ENABLED and ruled.marks(rime.key):
            return ruled.marks(rime.key)
    base = BASE_MARK.get(initial, initial)
    if initial == "w":
        # W is a whole syllable: its loop and tail stand in for the vowel.
        lines = [stem({}), *INITIAL_MARKS["w"]]
        # a final clears the tail's tip at x = 102; its bar leaves from the top of the loop
        v = {"right": 122, "top_attach": 6, "bottom_attach": 0}
    else:
        key = rime.vowel + ("_y" if rime.palatal else "")
        final = bool(rime.final)
        under_bar = final and FINALS[rime.final]["from"] == "top"
        if base == "y" and key == "A":
            v = _a(final, under_bar, short_tick=True)
        else:
            v = VOWEL_MARKS[key](final, under_bar)
        v.setdefault("top_attach", 0)
        v.setdefault("bottom_attach", 0)
        top = INITIAL_STEM_TOP.get(base, 0)
        if rime.n:
            top = N_STEM_TOP.get(base, top)
        lines = vowel_strokes(v, top)
        if base == "y" and rime.vowel in ("A", "U", "UU"):
            lines += Y_FLAT
        elif rime.n and base in N_INITIAL_MARKS:
            lines += N_INITIAL_MARKS[base]
        elif base == "h":
            points = [p for line in lines for p in line if p[1] > 40]
            x = min(H_LEFT, min(x for x, _ in points) - H_CLEAR)
            lines.append(h_stem(x))
            if rime.n:
                lines.append(cup(x, -5))
        else:
            lines += INITIAL_MARKS[base]
        lines += DIACRITIC_MARKS.get(DIACRITIC.get(initial), [])
    if rime.n and base in N_CUP:
        lines.append(cup(*N_CUP[base]))
    if rime.final:
        lines += final_after(rime.final, v)
    if rime.tsu:
        curl_vowel(rime, v, lines)
    return lines
