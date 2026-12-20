"""Marks drawn from ruled geometry: straight lines, circle and ellipse arcs, rounded corners.

Same page pixels as glyphs.py (x right from the stem, y down from its top). A stroke here is a polyline the
pen follows at one width with flat ends and mitred joins, cut off flat at the baseline, so a stem's foot, a
curve's bottom and a leg's end all stand on one line.

This is the replacement for the hand-drawn marks in glyphs.py, one syllable family at a time. ENABLED is set by
build_font.py (KANGUL_PEN=ruled); a syllable with no ruled drawing falls back to the hand-drawn one.
"""

import math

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


def with_final(vowel, name):
    """A vowel mark followed by one of the finals."""
    shape = FINAL_SHAPES[name]
    top = shape["from"] == "top"
    v = vowel_for_final(vowel, "top" if top else "bottom")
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


def vowel_marks(rime):
    """The ruled strokes of a vowel mark (with any y or final) on its stem, or None if it has no ruled drawing yet."""
    if rime.n or rime.tsu:
        return None
    if rime.final:
        if rime.palatal:
            return None
        return with_final(rime.vowel, rime.final)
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


def initial_s():
    return [[(-72, 58), (0, 2)]]


def initial_t():
    return [[(0, 36), (62, 36)]]


def initial_n():
    # straight down the left, a sharp turn, and straight back up to the top of the stem (the paper's zigzag)
    return [[(N_LEFT, 0), (N_LEFT, 60), (0, 0)]]


def initial_h(vowel_lines):
    low = [x for line in vowel_lines for x, y in line if y > 40]
    x = min(H_LEFT, min(low) - H_CLEAR)
    return [[(x, 0), (x, BASE)]]


def initial_m():
    return [[(-38, 30), (38, 30)], [(-38, 62), (38, 62)]]


def initial_r():
    return [[(-40, 0), (46, 0), (14, 30)]]


def initial_y(vowel):
    if vowel in ("A", "U", "UU"):          # over the loops of a and u the arch is flatter and wider
        return [[(-50, 76), (-50, 54)] + arc_pts(2, 54, 52, 28, 180, 360)[1:]]
    return [[(-26, 120), (-26, 60)] + arc_pts(12, 60, 38, 34, 180, 360)[1:]]


def initial_w():
    # w is a whole syllable: an e-shaped loop across the stem and a sweeping tail stand in for the vowel
    loop = arc_pts(-4, 113, 38, 30, 0, -270)
    tail = cubic((-4, 143), (40, 143), (80, 128), (102, 109))
    return [stem(), loop + tail[1:]]


INITIALS = {"", "k", "s", "t", "n", "h", "m", "r", "y", "w"}


def syllable(initial, rime):
    """All the ruled strokes of a syllable, or None if any part of it has no ruled drawing yet."""
    if initial not in INITIALS:
        return None
    if initial == "w":
        return [Ruled(line) for line in initial_w()] if rime.key == "a" else None
    lines = vowel_marks(rime)
    if lines is None:
        return None
    lines = [list(line) for line in lines]
    top = STEM_TOP.get(initial, TOP)
    if top != TOP:
        for line in lines:
            line[:] = [(x, top) if (x, y) == (0, TOP) else (x, y) for x, y in line]
    if initial == "":
        extra = initial_a()
    elif initial == "k":
        extra = []
    elif initial == "h":
        extra = initial_h(lines)
    elif initial == "y":
        extra = initial_y(rime.vowel)
    else:
        extra = {"s": initial_s, "t": initial_t, "n": initial_n, "m": initial_m, "r": initial_r}[initial]()
    return [Ruled(line) for line in lines + extra]
