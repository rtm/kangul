"""Marks drawn from ruled geometry: straight lines, circle and ellipse arcs, rounded corners.

Same page pixels as glyphs.py (x right from the stem, y down from its top). A stroke here is a polyline the
pen follows at one width with flat ends and mitred joins, cut off flat at the baseline, so a stem's foot, a
curve's bottom and a leg's end all stand on one line.

This replaces the hand-drawn marks in glyphs.py, which build_font.py still uses under KANGUL_PEN=hand. ENABLED is
set by build_font.py; a syllable with no ruled drawing would fall back to the hand-drawn one, but every legal
syllable has one now.
"""

import math

from model import BASE_MARK, DIACRITIC

ENABLED = False

WIDTH = 11.0                   # stroke width, page px
FOOT = 146.0                   # centerline of a curve at its lowest
BASE = FOOT + WIDTH / 2        # the baseline: the ink of a curve at FOOT ends here, and so does a flat cut
TOP = -WIDTH / 2               # a stem starts here so its ink starts at 0
STEP = 1.5                     # page px between sampled points on a curve


class Ruled(list):
    """A stroke drawn with the ruled pen (see build_font.ink)."""
    ruled = True
    flick = False


# --- the drawing vocabulary ------------------------------------------------------------------

def arc_pts(cx, cy, rx, ry, t0, t1):
    """Points on an ellipse; t in degrees, 0 = right, 90 = bottom (y runs down), so t grows clockwise."""
    n = max(2, int(abs(t1 - t0) / 360 * math.tau * max(rx, ry) / STEP))
    return [(cx + rx * math.cos(math.radians(t0 + (t1 - t0) * i / n)),
             cy + ry * math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]


def corner(points, radii, i):
    """The rounded corner at vertex i: (arc start, arc end, centre, radius)."""
    a, b, c = points[i - 1], points[i], points[i + 1]
    u = (a[0] - b[0], a[1] - b[1])
    v = (c[0] - b[0], c[1] - b[1])
    lu, lv = math.hypot(*u), math.hypot(*v)
    u = (u[0] / lu, u[1] / lu)
    v = (v[0] / lv, v[1] / lv)
    ang = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))     # interior angle at b
    d = min(radii[i] / math.tan(ang / 2), lu * 0.95, lv * 0.95)      # tangent length
    r = d * math.tan(ang / 2)
    bis = (u[0] + v[0], u[1] + v[1])
    lb = math.hypot(*bis)
    k = r / math.sin(ang / 2) / lb
    cen = (b[0] + bis[0] * k, b[1] + bis[1] * k)
    return (b[0] + u[0] * d, b[1] + u[1] * d), (b[0] + v[0] * d, b[1] + v[1] * d), cen, r


def _sweep(p1, p2, cen):
    a1 = math.atan2(p1[1] - cen[1], p1[0] - cen[0])
    return a1, math.remainder(math.atan2(p2[1] - cen[1], p2[0] - cen[0]) - a1, math.tau)


def place_extremes(points, radii, targets):
    """Move vertices up or down until each rounded corner's lowest ("max") or highest ("min") point lands on its y."""
    pts = [list(p) for p in points]
    for _ in range(40):
        for i, (ty, mode) in targets.items():
            p1, p2, cen, r = corner([tuple(p) for p in pts], radii, i)
            a1, da = _sweep(p1, p2, cen)
            ys = [cen[1] + r * math.sin(a1 + da * k / 60) for k in range(61)]
            pts[i][1] += ty - (max(ys) if mode == "max" else min(ys))
    return [tuple(p) for p in pts]


def fillet(points, radii, targets=None):
    """A polyline whose interior corners are rounded with the given radii (0 = left sharp)."""
    if targets:
        points = place_extremes(points, radii, targets)
    out = [points[0]]
    for i in range(1, len(points) - 1):
        if not radii[i]:
            out.append(points[i])
            continue
        p1, p2, cen, r = corner(points, radii, i)
        a1, da = _sweep(p1, p2, cen)
        n = max(2, int(abs(da) * r / STEP))
        out.extend((cen[0] + r * math.cos(a1 + da * k / n), cen[1] + r * math.sin(a1 + da * k / n))
                   for k in range(n + 1))
    out.append(points[-1])
    return out


def tangent_param(p, cx, cy, rx, ry, lo, hi):
    """The ellipse parameter (degrees, in lo..hi) where the line from p touches the ellipse."""
    def miss(t):
        r = math.radians(t)
        e = (cx + rx * math.cos(r), cy + ry * math.sin(r))
        d = (-rx * math.sin(r), ry * math.cos(r))
        return abs((e[0] - p[0]) * d[1] - (e[1] - p[1]) * d[0])
    return min((lo + 0.05 * k for k in range(int((hi - lo) / 0.05) + 1)), key=miss)


def cubic(p0, p1, p2, p3, n=40):
    return [tuple((1 - t) ** 3 * p0[k] + 3 * (1 - t) ** 2 * t * p1[k] + 3 * (1 - t) * t * t * p2[k] + t ** 3 * p3[k]
                  for k in (0, 1)) for t in (i / n for i in range(n + 1))]


# --- the plain k syllables: ka ki ku ke ko ------------------------------------------------------

def stem():
    return [(0, TOP), (0, BASE)]


def ka():
    bowl = arc_pts(-13, 115.5, 30.5, 30.5, -90, -270)                 # the loop round the stem's foot...
    tick = cubic((-13, FOOT), (25, FOOT), (49, 100), (49, 61))        # ...and the rising tick, one stroke
    tail = arc_pts(-13, 85 + 62, 90, 62, -90, -32)                    # off the loop's top, round all the way over
    return [stem(), bowl + tick[1:], tail]


def ki():
    # the stem runs into the top of an ellipse, round the left and the bottom, up the right and a short way
    # straight on, so the end is cut flat across
    return [[(0, TOP), (0, 87)] + arc_pts(0, 116.5, 46, 29.5, -90, -360)[1:] + [(46, 100)]]


def ku():
    # the stem curves left at the foot into a loop a little taller than wide; its top runs dead level across the
    # stem to a square corner and drops to a straight leg (the paper's figure)
    rx, ry, leg, top = 25, 29.5, 42, 87
    loop = arc_pts(-rx, top + ry, rx, ry, 0, 270)
    return [[(0, TOP), (0, top + ry)] + loop[1:] + [(leg, top), (leg, BASE)]]


def ke():
    wave = fillet([(0, 114), (30, 84), (62, 160), (110, 97), (110, BASE)], [0, 14, 16, 0, 0],
                  targets={1: (93, "min"), 2: (FOOT, "max")})      # crest and trough placed by their round ends
    return [stem(), wave]                                            # the right peak is a sharp point


def ko():
    # ke without its sharp peak: the stem, the round crest, and the descent runs on down until the baseline cuts it
    wave = fillet([(0, 114), (30, 84), (70, 175)], [0, 14, 0], targets={1: (93, "min")})
    return [stem(), wave]


def kuu():
    # ku's loop, and its level top line runs across the stem and simply stops: no corner, no leg
    rx, ry, top = 25, 29.5, 87
    loop = arc_pts(-rx, top + ry, rx, ry, 0, 270)
    return [[(0, TOP), (0, top + ry)] + loop[1:] + [(40, top)]]


def kei():
    # ke's crest and trough, then the line rises and stops short of the peak
    wave = fillet([(0, 114), (30, 84), (62, 160), (96, 100)], [0, 14, 16, 0],
                  targets={1: (93, "min"), 2: (FOOT, "max")})
    return [stem(), wave]


def kou():
    # down the stem, a sharp turn at the foot, and one straight line rising to the right
    return [[(0, TOP), (0, 140), (52, 98)]]


# --- the palatal marks: the plain shape exactly, with one small loop tied in the end of its last line ------------

LOOP_R = 14


def add_loop(line, side, r=LOOP_R, over=40, tail=9):
    """The line, then a small loop at its end: it circles once and a bit, crosses itself and leaves straight on.
    side is "left" or "right" of the direction the line is travelling (y is down on the page)."""
    (x0, y0), (x1, y1) = line[-2], line[-1]
    d = math.hypot(x1 - x0, y1 - y0)
    h = ((x1 - x0) / d, (y1 - y0) / d)
    n = (h[1], -h[0]) if side == "left" else (-h[1], h[0])
    cx, cy = x1 + n[0] * r, y1 + n[1] * r
    a0 = math.degrees(math.atan2(y1 - cy, x1 - cx))
    for sweep in (360 + over, -(360 + over)):
        ring = arc_pts(cx, cy, r, r, a0, a0 + sweep)
        if (ring[1][0] - x1) * h[0] + (ring[1][1] - y1) * h[1] > 0:
            break
    (ax, ay), (bx, by) = ring[-2], ring[-1]
    e = math.hypot(bx - ax, by - ay)
    return line + ring[1:] + [(bx + (bx - ax) / e * tail, by + (by - ay) / e * tail)]


def cut_at_y(line, y):
    """The line up to where it last reaches y going down (the end of the line, not its first pass)."""
    for k in range(len(line) - 1, 0, -1):
        (x0, y0), (x1, y1) = line[k - 1], line[k]
        if y1 >= y > y0:
            t = (y - y0) / (y1 - y0)
            return line[:k] + [(x0 + t * (x1 - x0), y)]
    return line


def run_on(line, length):
    """The line carried straight on a little further."""
    (x0, y0), (x1, y1) = line[-2], line[-1]
    d = math.hypot(x1 - x0, y1 - y0)
    return line + [(x1 + (x1 - x0) / d * length, y1 + (y1 - y0) / d * length)]


def along_baseline(line, run):
    """A leg that has come down to the baseline turns and runs a little way along it, to the right."""
    return line + [(line[-1][0] + run, FOOT)]


def kya():
    strokes = ka()
    strokes[-1] = add_loop(run_on(strokes[-1], 14), "right")          # room left of the loop, clear of the tick
    return strokes


def kyuu():
    strokes = kuu()
    strokes[-1] = add_loop(strokes[-1], "right")
    return strokes


def kyou():
    strokes = kou()
    strokes[-1] = add_loop(strokes[-1], "left")
    return strokes


def kyu():
    # the leg runs down and flows into a loop whose bottom rests on the baseline, right where the leg ends
    strokes = ku()
    strokes[-1] = add_loop(cut_at_y(strokes[-1], FOOT - LOOP_R), "left", over=0, tail=0)
    return strokes


def kyo():
    strokes = ko()
    hx = 0.4                                                          # how far the descent leans to the right
    strokes[-1] = add_loop(cut_at_y(strokes[-1], FOOT - LOOP_R + hx * LOOP_R), "left", over=0, tail=0)
    return strokes


PLAIN_K = {"a": ka, "i": ki, "u": ku, "e": ke, "o": ko, "uu": kuu, "ei": kei, "ou": kou,
           "ya": kya, "yuu": kyuu, "you": kyou, "yu": kyu, "yo": kyo}


# --- the final sounds (the paper's Fig. 9): i, tsu, ku, chi hang from a lead-in bar; ki rises from the foot ----

FINAL_SX = 1.2          # wider than the figure, so a final stays open at text size
FINAL_SY_RISING = 0.85  # ki only; the others are scaled to end on the baseline
FINAL_GAP = 12          # clear space between a vowel mark and the final's own shape
# tsu's bowls and chi's reach back left, close to a vowel mark's downstroke, so they stand further off
EXTRA_GAP = {("U", "chi"): 14, ("E", "chi"): 14, **{(v, "tsu"): 14 for v in ("A", "I", "U", "E", "O", "UU")}}

# Each final is drawn in the figure's own pixels: x from the lead-in's far end, y down from the lead-in bar
# (up from it for ki). bar = where the lead-in bar ends; on = how that stroke carries on from there;
# lines = the final's other strokes; join = where its own shape begins; h = how far below the bar it reaches.
FINAL_SHAPES = {
    "i": {"bar": 94, "on": [], "join": 54, "h": 88, "from": "top",
          "lines": [[(54, 0), (54, 62)] + arc_pts(90, 62, 36, 26, 180, 27)[1:]]},
    "tsu": {"bar": 90, "on": arc_pts(90, 25.5, 32, 25.5, 270, 90), "join": 58, "h": 99, "from": "top", "split": True,
            "lines": [arc_pts(90, 74.5, 32, 24.5, 270, 90)]},
    "ku": {"bar": 22, "on": arc_pts(22, 48, 48, 48, 270, 360)[1:] + [(70, 94)], "join": 22, "h": 94, "from": "top",
           "lines": [arc_pts(128, 76, 58, 64, 180, 270)]},
    "ki": {"bar": 28, "on": arc_pts(28, -21, 21, 21, 90, 0)[1:] + [(49, -63)], "join": 0, "from": "bottom",
           "lines": [arc_pts(89, -38, 40, 38, 180, 90) + [(124, 0)]]},
    "chi": {"bar": 46, "on": [(46, 40)] + arc_pts(46, 70.5, 44, 30.5, 270, 35)[1:], "join": 2, "h": 101,
            "from": "top", "lines": []},
}


def vowel_for_final(vowel, kind):
    """The vowel mark as it is drawn before a final: its strokes and where the final joins it.
    kind is "top" (a lead-in bar level with the mark's top) or "bottom" (ki, from its foot)."""
    top = kind == "top"
    if vowel == "A":
        lines = [stem(), ka()[1]] if top else [stem(), ka()[1], [(0, 85), (49, 85)]]
        return {"lines": lines, "lead_y": 85, "attach": -13, "merge": False, "right": 49, "bottom_attach": 0}
    if vowel == "I":
        ell = arc_pts(0, 116.5, 46, 29.5, -90, -360)
        if top:
            return {"lines": [[(0, TOP), (0, 87)] + ell[1:] + [(46, 87)]], "lead_y": 87, "attach": 46, "merge": True,
                    "right": 46, "bottom_attach": 0}
        return {"lines": ki(), "lead_y": 87, "attach": 46, "merge": False, "right": 46, "bottom_attach": 0}
    if vowel == "U":
        return {"lines": ku(), "lead_y": 87, "attach": 42, "merge": False, "right": 42, "bottom_attach": 42}
    if vowel == "UU":
        return {"lines": kuu(), "lead_y": 87, "attach": 40, "merge": True, "right": 40, "bottom_attach": 40}
    if vowel == "E":
        if top:
            wave = fillet([(0, 114), (30, 84), (62, 160), (110, 93), (110, BASE)], [0, 14, 16, 0, 0],
                          targets={1: (93, "min"), 2: (FOOT, "max")})
            return {"lines": [stem(), wave], "lead_y": 93, "attach": 110, "merge": False, "right": 110,
                    "bottom_attach": 110}
        return {"lines": ke(), "lead_y": 93, "attach": 110, "merge": False, "right": 110, "bottom_attach": 110}
    if vowel == "O":
        lines = ko()
        wave = lines[1]
        apex = min(wave, key=lambda q: q[1])
        foot = cut_at_y(wave, FOOT)[-1]
        return {"lines": lines, "lead_y": apex[1], "attach": apex[0], "merge": False, "right": foot[0],
                "bottom_attach": foot[0]}
    return None


def palatalize(v, vowel):
    """The vowel mark of v with the y loop tied in the end of its last line, as in kya, kyu, kyo."""
    v = {**v, "lines": [list(line) for line in v["lines"]]}
    lines = v["lines"]
    if vowel == "A":
        lines[1] = add_loop(lines[1], "left")                       # the tick's top end: the loop opens to its left
        return v
    i = 1 if vowel == "O" else len(lines) - 1
    cut = FOOT - LOOP_R + (0.4 * LOOP_R if vowel == "O" else 0)
    body = cut_at_y(lines[i], cut)
    lines[i] = add_loop(body, "left", over=0, tail=0)
    ring = lines[i][len(body):]
    v["right"] = max(x for x, y in ring)
    v["bottom_attach"] = max(ring, key=lambda q: q[1])[0]           # a bottom final leaves from under the loop
    return v


def with_final(vowel, name, v=None, palatal=False):
    """A vowel mark followed by one of the finals (v: the mark's own description, for the w syllable)."""
    shape = FINAL_SHAPES[name]
    top = shape["from"] == "top"
    v = v or vowel_for_final(vowel, "top" if top else "bottom")
    if v is not None and palatal:
        v = palatalize(v, vowel)
    if v is None:
        return None
    lines = [list(line) for line in v["lines"]]
    start = v["right"] + FINAL_GAP + EXTRA_GAP.get((vowel, name), 0) - shape["join"] * FINAL_SX
    if top:
        y0 = v["lead_y"]
        sy = (FOOT - y0) / shape["h"]
        attach = v["attach"]
    else:
        y0 = FOOT
        sy = FINAL_SY_RISING
        attach = min(v["bottom_attach"], start)

    def at(pt):
        return (start + pt[0] * FINAL_SX, y0 + pt[1] * sy)

    bar_end = at((shape["bar"], 0))[0]
    lead = [(attach, y0)] if bar_end - attach > 1 else []
    after = []
    if shape.get("split") and shape["on"]:
        # the line turns straight back on itself here, which a mitred join would spike out to the right: two strokes
        after.append([at(q) for q in shape["on"]])
        shape = {**shape, "on": []}
    stroke = (lead + [(bar_end, y0)] + [at(q) for q in shape["on"]]) if lead or shape["on"] else []
    if stroke and top and v["merge"]:
        lines[-1] = lines[-1] + stroke[1:] if lines[-1][-1] == stroke[0] else lines[-1] + stroke
    elif stroke:
        lines.append(stroke)
    lines.extend(after)
    for line in shape["lines"]:
        lines.append([at(q) for q in line])
    return lines


# --- the n hook and the little tsu ------------------------------------------------------------------------------

# The n sounds use the standard (elongated) marks, with the hook on the initial.
N_MARKS = {"an": ka, "in": ki, "un": kuu, "en": kei, "on": kou, "yun": kyuu}

TSU_RX, TSU_RY = 22, 16          # the little tsu: a small hiragana tsu standing at the right, on the baseline
TSU_GAP = 14                     # clear space between the mark's rightmost ink and the little tsu


TSU_LEAD = 20                    # the straight stroke the bowl grows out of, rising to the right
TSU_START, TSU_END = 252, 478    # where the bowl begins (just left of its top) and ends (under it, low on the left)


def little_tsu(right):
    """A small hiragana tsu: a short stroke rising to the right runs into a wide bowl that swings over the top,
    down the right side and back left along the bottom."""
    cx, cy = 0, FOOT - TSU_RY
    bowl = arc_pts(cx, cy, TSU_RX, TSU_RY, TSU_START, TSU_END)
    (x0, y0), (x1, y1) = bowl[0], bowl[1]
    d = math.hypot(x1 - x0, y1 - y0)
    lead = (x0 - (x1 - x0) / d * TSU_LEAD, y0 - (y1 - y0) / d * TSU_LEAD)
    points = [lead] + bowl
    shift = right + TSU_GAP + WIDTH / 2 - min(x for x, y in points)       # the leftmost ink stands TSU_GAP clear
    return [(x + shift, y) for x, y in points]


def with_tsu(rime):
    """The plain vowel mark (with its y loop, if any), and after it a little tsu."""
    strokes = PLAIN_K[rime.key[:-1]]()
    right = max(x for line in strokes for x, y in line) + WIDTH / 2
    return strokes + [little_tsu(right)]


def vowel_marks(rime):
    """The ruled strokes of a vowel mark (with any y or final) on its stem, or None if it has no ruled drawing yet."""
    if rime.tsu:
        return with_tsu(rime)
    if rime.n:
        return N_MARKS[rime.key]()
    if rime.final:
        return with_final(rime.vowel, rime.final, palatal=rime.palatal)
    draw = PLAIN_K.get(rime.key)
    return None if draw is None else draw()


# --- the initials (the paper's Fig. 2): marks on the stem, over the same vowel marks ------------------------------

H_LEFT = -46            # h's second stem, or this far clear of a vowel mark that reaches left
H_CLEAR = 28
N_LEFT = -50
STEM_TOP = {"": 17, "r": 13}       # a's stem starts at its loop; r's stops short of the bar


def initial_a():
    # the stem curls over to the right into an open loop: an ellipse whose left side is the stem
    return [arc_pts(22, 17, 22, 17, 180, 180 + 285)]


CUP_W = 32              # the n hook: a cup standing on the left of the stem, whose own top is the cup's right arm
CUP_ARM = 36            # the left arm's straight run, before the round bottom (so the cup is 52 deep, as drawn first)
N_STEM_TOP = {"m": -30}  # m's stem grows upward to make room above its bars
# As on kana: dakuten is two short parallel strokes, steep, the right one higher; handakuten a small open ring.
NIGORI = [[(30, -3), (42, 21)], [(49, -15), (61, 9)]]
HANDAKUTEN = [[(41 + 14 * math.cos(math.radians(a)), 0 + 14 * math.sin(math.radians(a))) for a in range(0, 361, 5)]]


def cup(x, top, arm=CUP_ARM):
    """Down the left, round the bottom and up into the stem at x."""
    r = CUP_W / 2
    return [(x - CUP_W, top), (x - CUP_W, top + arm)] + arc_pts(x - r, top + arm, r, r, 180, 0)[1:] + [(x, top + max(arm - 20, 4))]


def initial_s(n=False):
    if not n:
        return [[(-72, 58), (0, 2)]]
    # the cup is cut into the left end of the sweep: down, round, and straight up the tangent to the stem's top
    cx, cy, r = -64, 42, 16
    t = tangent_param((0, 0), cx, cy, r, r, 0, 90)
    return [[(-80, 10), (-80, cy)] + arc_pts(cx, cy, r, r, 180, t)[1:] + [(0, 0)]]


def initial_t():
    return [[(0, 36), (62, 36)]]


def initial_n(n=False):
    # straight down the left, a sharp turn, and straight back up to the top of the stem (the paper's zigzag)
    top = TOP if n else 0
    return [[(N_LEFT, top), (N_LEFT, 60), (0, 0)]] + ([cup(N_LEFT, TOP)] if n else [])


def initial_h(vowel_lines, n=False):
    low = [x for line in vowel_lines for x, y in line if y > 40]
    x = min(H_LEFT, min(low, default=0) - H_CLEAR)
    return [[(x, TOP if n else 0), (x, BASE)]] + ([cup(x, TOP)] if n else [])


def initial_m():
    return [[(-38, 30), (38, 30)], [(-38, 62), (38, 62)]]


def initial_r(n=False):
    if not n:
        return [[(-40, 0), (46, 0), (19, 30)]]
    # the cup leads into the bar: down, round, up to the bar's level, along and back under its right end
    r = CUP_W / 2
    return [[(-70, TOP), (-70, 30)] + arc_pts(-70 + r, 30, r, r, 180, 0)[1:] + [(-38, 0), (46, 0), (19, 30)]]


def initial_y(vowel):
    if vowel in ("A", "U", "UU"):          # over the loops of a and u the arch is flatter and wider
        return [[(-50, 76), (-50, 54)] + arc_pts(2, 54, 52, 28, 180, 360)[1:]]
    return [[(-26, 120), (-26, 60)] + arc_pts(12, 60, 38, 34, 180, 360)[1:]]


def initial_w():
    # w is a whole syllable: an e-shaped loop across the stem and a sweeping tail stand in for the vowel
    loop = arc_pts(-4, 113, 38, 30, 0, -270)
    tail = cubic((-4, 143), (40, 143), (80, 128), (102, 109))
    return [stem(), loop + tail[1:]]


INITIALS = {"", "k", "s", "t", "n", "h", "m", "r", "y", "w", "g", "z", "d", "b", "p"}
W_RIGHT = 120           # w's tail ends at 102; a final stands clear of it


def w_with_final(name):
    v = {"lines": initial_w(), "lead_y": 83, "attach": 6, "merge": False, "right": W_RIGHT, "bottom_attach": 0}
    return with_final("W", name, v)


def syllable(initial, rime):
    """All the ruled strokes of a syllable, or None if any part of it has no ruled drawing yet."""
    if initial not in INITIALS:
        return None
    base = BASE_MARK.get(initial, initial)
    if base == "w":
        if rime.key == "a":
            lines = initial_w()
        elif rime.key == "an":
            lines = initial_w() + [cup(0, TOP)]
        elif rime.key in ("ai", "aku"):
            lines = w_with_final(rime.final)
        else:
            return None
        return [Ruled(line) for line in lines]
    if rime.n and base == "y":
        return None
    lines = vowel_marks(rime)
    if lines is None:
        return None
    lines = [list(line) for line in lines]
    top = N_STEM_TOP.get(base, STEM_TOP.get(base, TOP)) if rime.n else STEM_TOP.get(base, TOP)
    if top != TOP:
        for line in lines:
            line[:] = [(x, top) if (x, y) == (0, TOP) else (x, y) for x, y in line]
    n = rime.n
    if base == "":
        extra = initial_a() + ([cup(0, TOP)] if n else [])
    elif base == "k":
        extra = [cup(0, TOP)] if n else []
    elif base == "t":
        extra = initial_t() + ([cup(0, TOP)] if n else [])
    elif base == "m":
        extra = initial_m() + ([cup(0, top, arm=18)] if n else [])
    elif base == "h":
        extra = initial_h(lines, n)
    elif base == "y":
        extra = initial_y(rime.vowel)
    else:
        extra = {"s": initial_s, "n": initial_n, "r": initial_r}[base](n)
    kind = DIACRITIC.get(initial)
    if kind == "nigori":
        extra = extra + NIGORI
    elif kind == "handakuten":
        extra = extra + HANDAKUTEN
    return [Ruled(line) for line in lines + extra]


# --- the marks on their own (loose glyphs) -----------------------------------------------------------------------

def loose_final(name):
    """A final's strokes alone: its lead-in begins at x = 0, as in the paper's Fig. 9."""
    shape = FINAL_SHAPES[name]
    top = shape["from"] == "top"
    y0 = 0 if top else FOOT
    sy = (FOOT - 87) / shape["h"] if top else FINAL_SY_RISING

    def at(pt):
        return (pt[0] * FINAL_SX, y0 + pt[1] * sy)

    lead = [(0, y0), (at((shape["bar"], 0))[0], y0)]
    lines = [lead + [at(q) for q in shape["on"]]]
    if shape.get("split") and shape["on"]:
        lines = [lead, [at(q) for q in shape["on"]]]
    return lines + [[at(q) for q in line] for line in shape["lines"]]


def loose_marks():
    """(name, code point, lines) for the marks on their own, as build_font.loose_marks lists them."""
    from model import INITIALS as ALL
    out = []
    for i, ini in enumerate(ALL):
        base = BASE_MARK.get(ini, ini)
        if base == "w":
            lines = initial_w()
        else:
            extra = {"": initial_a, "k": list, "s": initial_s, "t": initial_t, "n": initial_n,
                     "h": lambda: initial_h([]), "m": initial_m, "r": initial_r, "y": lambda: initial_y("E")}[base]()
            lines = [[(0, STEM_TOP.get(base, TOP)), (0, BASE)]] + extra
            kind = DIACRITIC.get(ini)
            lines += NIGORI if kind == "nigori" else HANDAKUTEN if kind == "handakuten" else []
        out.append((f"initial-{ini or 'a'}", 0xE000 + i, [Ruled(line) for line in lines]))
    for i, key in enumerate(["a", "i", "u", "e", "o", "uu", "ei", "ou"]):
        out.append((f"vowel-{key}", 0xE010 + i, [Ruled(line) for line in PLAIN_K[key]()]))
    for i, key in enumerate(["ya", "yu", "yo", "yuu", "you"]):
        out.append((f"vowel-{key[1:]}_y", 0xE020 + i, [Ruled(line) for line in PLAIN_K[key]()]))
    for i, name in enumerate(["i", "ku", "ki", "tsu", "chi"]):
        out.append((f"final-{name}", 0xE030 + i, [Ruled(line) for line in loose_final(name)]))
    out.append(("n-hook", 0xE040, [Ruled(cup(0, TOP)[:-1] + [(0, TOP)])]))
    out.append(("nigori", 0xE041, [Ruled(line) for line in NIGORI]))
    out.append(("handakuten", 0xE042, [Ruled(line) for line in HANDAKUTEN]))
    return out
