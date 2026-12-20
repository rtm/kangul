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


def marks(rime_key):
    """The ruled strokes of k + this rime, or None if it has no ruled drawing yet."""
    draw = PLAIN_K.get(rime_key)
    return None if draw is None else [Ruled(line) for line in draw()]
