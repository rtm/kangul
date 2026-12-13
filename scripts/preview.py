"""Development aid: draw the paper's tables from the stroke definitions, to compare with the scan.

    python scripts/preview.py            # writes build/table1.png, table2.png, table3.png, figs.png

Each cell is drawn by the same code the font build uses. Not part of the shipped output.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from PIL import Image, ImageDraw    # noqa: E402

import build_font as B              # noqa: E402
import model as M                   # noqa: E402

CELL_W, CELL_H, SCALE = 190, 190, 0.17


def draw_geom(draw, geom, ox, oy):
    polys = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    for p in polys:
        draw.polygon([(ox + x * SCALE, oy + (1000 - y) * SCALE) for x, y in p.exterior.coords], fill="black")
        for h in p.interiors:
            draw.polygon([(ox + x * SCALE, oy + (1000 - y) * SCALE) for x, y in h.coords], fill="white")


def rime(key):
    return next(r for r in M.RIMES if r.key == key)


def table(name, rows, cols):
    img = Image.new("RGB", (80 + CELL_W * len(cols), 40 + CELL_H * len(rows)), "white")
    d = ImageDraw.Draw(img)
    for c, col in enumerate(cols):
        d.text((80 + c * CELL_W + 80, 12), col.upper(), fill="black")
    for r, row in enumerate(rows):
        d.text((20, 40 + r * CELL_H + 90), row.upper() or "A", fill="black")
        for c, col in enumerate(cols):
            rm = rime(col)
            if not M.legal(row, rm):
                continue
            draw_geom(d, B.syllable_geometry(row, rm), 80 + c * CELL_W, 40 + r * CELL_H)
            d.rectangle([80 + c * CELL_W, 40 + r * CELL_H, 80 + (c + 1) * CELL_W, 40 + (r + 1) * CELL_H], outline="#bbb")
    (ROOT / "build").mkdir(exist_ok=True)
    img.save(ROOT / "build" / f"{name}.png")


if __name__ == "__main__":
    rows = ["", "k", "s", "t", "n", "h", "m", "y", "r", "w"]
    table("table1", rows, ["a", "i", "u", "e", "o"])
    table("table2", rows, ["ai", "uu", "ui", "ei", "ou"])
    table("table3", rows, ["an", "in", "un", "en", "on"])
    table("table4", ["k", "s", "g", "z", "h", "r"], ["ya", "yu", "yo", "yuu", "you", "yaku", "yoku", "yutsu", "yuku"])
    table("table5", ["k", "t", "s", "h"], ["aku", "iku", "oku", "aki", "eki", "itsu", "etsu", "ichi", "achi"])
    table("table6", ["k", "s", "h", "b", "p", "w"], ["a", "ai", "aku", "aq", "iq", "uq", "oq", "yaq", "yuq"])
    print("ok")
