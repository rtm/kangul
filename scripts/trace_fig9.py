"""Trace the five final-sound marks of Fig. 9 from the scan into polylines.

    python scripts/trace_fig9.py            # prints the table to paste into src/glyphs_fig9.py
    python scripts/trace_fig9.py --check    # writes build/fig9-trace.png, the trace over the scan

The marks in src/glyphs.py used to be traced by eye. This thins the cleaner scan's Fig. 9 crop
(source/fig9.png) to its one-pixel centerline, walks the centerline between junctions and line
ends, and simplifies it. Output coordinates are in the scan's pixels, relative to the left end of
the solid bar (top-anchored marks: i, tsu, ku, chi) or to the left end of the rising stroke (ki),
with y growing downward. The dotted lead-ins are left out; they only say where the stroke joins
the vowel mark.
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "source" / "fig9.png"

# x range of each mark in the 260 dpi crop, excluding the dotted lead-in and the caption row.
SPANS = {"i": (72, 206), "tsu": (243, 356), "ku": (408, 541), "ki": (593, 722), "chi": (757, 852)}
CAPTION_TOP = 170          # rows below this are the ".. I" captions
EPSILON = 1.1              # simplification tolerance, in scan pixels


def thin(binary):
    """Zhang-Suen thinning."""
    b = binary.astype(np.uint8).copy()
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            p = np.pad(b, 1)
            n = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:], p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]
            count = sum(n)
            trans = sum(((n[i] == 0) & (n[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                c = (n[0] * n[2] * n[4] == 0) & (n[2] * n[4] * n[6] == 0)
            else:
                c = (n[0] * n[2] * n[6] == 0) & (n[0] * n[4] * n[6] == 0)
            drop = (b == 1) & (count >= 2) & (count <= 6) & (trans == 1) & c
            if drop.any():
                b[drop] = 0
                changed = True
    return b


RING = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]


def neighbors(pts, p):
    x, y = p
    return [(x + dx, y + dy) for dx, dy in RING if (x + dx, y + dy) in pts]


def crossings(pts, p):
    """Number of separate runs of skeleton pixels around p: 1 at a line end, 2 along a line, 3+ at a junction."""
    x, y = p
    ring = [(x + dx, y + dy) in pts for dx, dy in RING]
    return sum(1 for i in range(8) if not ring[i] and ring[(i + 1) % 8])


def walk(pixels, min_len=6):
    """Split a skeleton into polylines running between line ends and junctions, dropping short spurs."""
    pts = set(pixels)
    kind = {p: crossings(pts, p) for p in pts}
    node = {p for p, k in kind.items() if k != 2}
    seen = set()
    paths = []
    for start in sorted(node):
        for first in neighbors(pts, start):
            if first in seen:
                continue
            path = [start, first]
            if first not in node:
                seen.add(first)
            while path[-1] not in node:
                nxt = [q for q in neighbors(pts, path[-1]) if q not in seen and q != path[-2] and q not in path]
                if not nxt:
                    break
                path.append(nxt[0])
                if nxt[0] not in node:
                    seen.add(nxt[0])
            paths.append(path)
    keep = []
    for path in paths:
        a, b = path[0], path[-1]
        spur = kind[a] == 1 or kind[b] == 1
        if len(path) >= min_len or not spur:
            keep.append(path)
    return keep


def trace():
    img = np.array(Image.open(FIG).convert("L"))
    ink = (img < 128).astype(np.uint8)
    ink[CAPTION_TOP:, :] = 0
    out = {}
    for name, (x0, x1) in SPANS.items():
        mask = np.zeros_like(ink)
        mask[:, x0:x1 + 1] = ink[:, x0:x1 + 1]
        sk = thin(mask)
        ys, xs = np.nonzero(sk)
        paths = walk(zip(xs.tolist(), ys.tolist()))
        polys = []
        for path in paths:
            approx = cv2.approxPolyDP(np.array(path, dtype=np.float32).reshape(-1, 1, 2), EPSILON, False)
            polys.append([(float(x), float(y)) for x, y in approx.reshape(-1, 2)])
        out[name] = polys
    return out


def anchor(name, polys):
    """Left end of the solid bar (top marks) or of the rising stroke (ki): the lead-in's far end."""
    pts = [p for poly in polys for p in poly]
    if name == "ki":
        lowest_left = min((p for p in pts if p[1] > max(q[1] for q in pts) - 6), key=lambda p: p[0])
        return lowest_left
    top = min(p[1] for p in pts)
    return min((p for p in pts if p[1] < top + 6), key=lambda p: p[0])


def main():
    traced = trace()
    result = {}
    for name, polys in traced.items():
        ax, ay = anchor(name, polys)
        result[name] = [[(round(x - ax, 1), round(y - ay, 1)) for x, y in poly] for poly in polys]
    if "--check" in sys.argv:
        img = cv2.cvtColor(np.array(Image.open(FIG).convert("L")), cv2.COLOR_GRAY2BGR)
        img = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
        for polys in traced.values():
            for poly in polys:
                cv2.polylines(img, [np.array([(x * 3 + 1, y * 3 + 1) for x, y in poly], dtype=np.int32)], False, (0, 0, 255), 2)
        (ROOT / "build").mkdir(exist_ok=True)
        cv2.imwrite(str(ROOT / "build" / "fig9-trace.png"), img)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
