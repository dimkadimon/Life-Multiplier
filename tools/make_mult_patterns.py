"""Write the multiplication pattern files, then re-check each one by parsing it back and
running it with the slow reference stepper (life.py) on an unbounded plane."""
import os, sys
from life import *
from lib import components
from multiplier import pattern, placements, pitch_for

OUT = sys.argv[1]
S = 14                       # same-lane glider spacing, in diagonal cells
MIRROR = (-1, 0, 0, 1)       # low bit on the right, carries travel left


def origin(cells):
    x0, y0, _, _ = bbox(cells)
    return shift(cells, -x0, -y0)


def run_settle(cells, margin, max_gens):
    """Evolve, removing escaped gliders as carries, until still. Return (value, carries) or None."""
    x0, y0, x1, y1 = bbox(cells)
    carries, gens = 0, 0
    while gens < max_gens:
        cells = run(cells, 16)
        if cells is None:
            return None
        gens += 16
        keep, gone = set(), 0
        for c in components(cells):
            cx0, cy0, cx1, cy1 = bbox(c)
            if cx0 < x0 - margin or cy0 < y0 - margin or cx1 > x1 + margin or cy1 > y1 + margin:
                gone += 1
            else:
                keep |= c
        carries += gone
        cells = frozenset(keep)
        if run(cells, 1) == cells:
            return cells, carries, gens
    return None


def write(name, a, b, title):
    ad, pat = pattern(a, b, S)
    disp = transform(pat, *MIRROR)
    with open(os.path.join(OUT, name), "w") as f:
        f.write(to_rle(origin(disp), [
            title,
            f"{a} x {b} = {a * b} on the Life Multiplier: {ad.n} tub-variant CC semi-Snarks",
            "(S. Petrov, 2013), 30 cells per bit, plus one 5-cell glider per partial product.",
            "Low bit on the right. Each block's position is one bit of the running product.",
            "A glider leaving at the far left is the carry out. Press play and wait."]))
    # re-parse and re-run with the slow reference stepper
    got = parse_rle(open(os.path.join(OUT, name)).read())
    assert origin(got) == origin(disp), f"{name}: parse-back mismatch"
    rx0, ry0, rx1, _ = bbox(pat)
    back = frozenset((rx1 - x, y + ry0) for x, y in got)     # undo mirror and shift
    assert back == pat, f"{name}: coordinates mismatch"
    margin = 60 + max((bk for _, bk in placements(a, b, S)), default=0)
    r = run_settle(pat, margin, 3000 + 200 * ad.n)
    if r is None:
        return f"{name}: TIMEOUT"
    cells, carries, gens = r
    ok = ad.read(cells) == a * b and carries == 0
    x0, y0, x1, y1 = bbox(origin(disp))
    return (f"{name}: {len(pat)} cells, {x1 - x0 + 1} x {y1 - y0 + 1}, pitch {pitch_for(a, b, S)}: "
            f"{a} x {b} -> {ad.read(cells)}, carries out {carries}: {'OK' if ok else 'FAIL'}")


os.makedirs(OUT, exist_ok=True)
print(write("mult-2x2-4.rle", 2, 2, "2 x 2 = 4: the smallest product."))
print(write("mult-3x3-9.rle", 3, 3, "3 x 3 = 9: the smallest product that carries."))
print(write("mult-6x7-42.rle", 6, 7, "6 x 7 = 42: six partial-product gliders."))
print(write("mult-15x15-225.rle", 15, 15, "15 x 15 = 225: sixteen partial-product gliders."))
print(write("mult-63x63-3969.rle", 63, 63, "63 x 63 = 3969: the largest single-file example."))
