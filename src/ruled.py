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
    # down the stem and straight back up the same line, then off it as a true semicircle, and down to the baseline
    r = 30
    return [[(0, TOP), (0, BASE), (0, 104)] + arc_pts(r, 104, r, r, 180, 360)[1:] + [(2 * r, BASE)]]


PLAIN_K = {"a": ka, "i": ki, "u": ku, "e": ke, "o": ko}


def marks(rime_key):
    """The ruled strokes of k + this rime, or None if it has no ruled drawing yet."""
    draw = PLAIN_K.get(rime_key)
    return None if draw is None else [Ruled(line) for line in draw()]
