"""Write the single-volley pattern files, then re-check each one by parsing it back and
running it with the slow reference stepper (life.py)."""
import os, sys
from life import *
from lib import components
from volley2 import volley_pattern

OUT = sys.argv[1]
MIRROR = (-1, 0, 0, 1)


def origin(cells):
    x0, y0, _, _ = bbox(cells)
    return shift(cells, -x0, -y0)


def run_settle(cells, margin, max_gens):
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
    ad, pat = volley_pattern(a, b)
    assert pat is not None
    disp = transform(pat, *MIRROR)
    with open(os.path.join(OUT, name), "w") as f:
        f.write(to_rle(origin(disp), [
            title,
            f"{a} x {b} = {a * b} in ONE volley: every partial product is a glider in the air at once.",
            f"{ad.n} tub-variant CC semi-Snarks (S. Petrov, 2013), 30 cells per bit. Pairs of",
            "partial products aimed at the same digit meet head-on and fuse into one carry",
            "glider (a 2-into-1 collision, no catalysts). Low bit on the right. Press play."]))
    got = parse_rle(open(os.path.join(OUT, name)).read())
    assert origin(got) == origin(disp), f"{name}: parse-back mismatch"
    rx0, ry0, rx1, _ = bbox(pat)
    back = frozenset((rx1 - x, y + ry0) for x, y in got)
    assert back == pat, f"{name}: coordinates mismatch"
    r = run_settle(pat, 80, 4000 + 300 * ad.n)
    if r is None:
        return f"{name}: TIMEOUT"
    cells, carries, gens = r
    ok = ad.read(cells) == a * b and carries == 0
    x0, y0, x1, y1 = bbox(origin(disp))
    return (f"{name}: {len(pat)} cells, {x1 - x0 + 1} x {y1 - y0 + 1}: "
            f"{a} x {b} -> {ad.read(cells)}, carries out {carries} in {gens} gens: {'OK' if ok else 'FAIL'}")


os.makedirs(OUT, exist_ok=True)
print(write("volley-3x3-9.rle", 3, 3, "3 x 3 = 9: the smallest product that carries, in one volley."))
print(write("volley-6x7-42.rle", 6, 7, "6 x 7 = 42: six gliders fly at once."))
print(write("volley-7x7-49.rle", 7, 7, "7 x 7 = 49: nine gliders, three fusions."))
print(write("volley-21x21-441.rle", 21, 21, "21 x 21 = 441: nine gliders, three fusions."))
