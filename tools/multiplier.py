"""Shift-and-add multiplier on the 30-cells-per-bit semi-Snark chain.

A x B is computed by toggling stage i+j once for every pair of set bits (i in A, j in B).
Multiple gliders aimed at one stage are spaced `s` cells apart along its input lane
(each cell of spacing = 4 generations).
"""
from life import *
from lib import components
from fast import evolve
from adder import Adder


def pairs(a, b):
    return [(i, j) for i in range(a.bit_length()) for j in range(b.bit_length())
            if (a >> i & 1) and (b >> j & 1)]


def placements(a, b, s):
    """[(stage, back)] for every partial-product glider, spaced s apart per lane."""
    lanes = {}
    for i, j in pairs(a, b):
        lanes.setdefault(i + j, []).append((i, j))
    out = []
    for k in sorted(lanes):
        for m in range(len(lanes[k])):
            out.append((k, m * s))
    return out


def max_load(a, b):
    lanes = {}
    for i, j in pairs(a, b):
        lanes[i + j] = lanes.get(i + j, 0) + 1
    return max(lanes.values(), default=0)


def pitch_for(a, b, s):
    """Stage pitch: clears the deepest same-lane stack (back <= pitch - 2) and keeps the
    pitch away from every back difference (gliders on adjacent lanes whose back difference
    equals the pitch arrive together at the lane crossing and collide)."""
    return max(10, (max_load(a, b) - 1) * s + 8)


def pattern(a, b, s, nbits=None, pitch=None):
    """Empty register wide enough for the product, plus all gliders."""
    nbits = nbits or max(1, (a * b).bit_length())
    pitch = pitch or pitch_for(a, b, s)
    ad = Adder(nbits, 24 - pitch)
    cells = set(ad.register(0))
    for kstage, back in placements(a, b, s):
        ad.back = back
        cells |= ad.operand_glider(kstage)
    return ad, frozenset(cells)


def check(a, b, s, nbits=None, pitch=None, max_gens=None):
    """Run the static pattern; return (ok, value, escaped_carries, gens)."""
    ad, cells0 = pattern(a, b, s, nbits, pitch)
    margin = 60 + max((back for _, back in placements(a, b, s)), default=0)
    x0, y0, x1, y1 = bbox(ad.register(0))
    max_gens = max_gens or 600 + 300 * ad.n + 8 * len(placements(a, b, s))
    carries, gens, cells = 0, 0, cells0
    while gens < max_gens:
        cells = evolve(cells, 16)
        if cells is None:
            return False, None, carries, gens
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
        if evolve(cells, 1) == cells:
            v = ad.read(cells)
            return v == a * b, v, carries, gens
    return False, None, carries, gens


def rounds(a, b):
    """The shift-and-add schedule: add a << j for every set bit j of b."""
    return [a << j for j in range(b.bit_length()) if b >> j & 1]


if __name__ == "__main__":
    import sys
    S_LIST = [int(x) for x in sys.argv[1:]] or [20, 16, 14]
    for s in S_LIST:
        fails, worst, maxpitch = [], 0, 0
        for nbits in (2, 3, 4, 5):
            for a in range(1 << nbits):
                for b in range(1 << nbits):
                    ok, v, car, g = check(a, b, s)
                    worst = max(worst, g)
                    maxpitch = max(maxpitch, pitch_for(a, b, s))
                    if not ok:
                        fails.append((a, b, v, car))
        print(f"S={s}: all products up to 5x5 {'OK' if not fails else f'{len(fails)} FAIL e.g. {fails[:4]}'}, "
              f"slowest {worst} gens, deepest pitch {maxpitch}", flush=True)
        if fails:
            continue
        dense = [(1, 1), (3, 3), (7, 7), (15, 15), (31, 31), (21, 42), (63, 63), (45, 27), (63, 1)]
        dfail = [(a, b) + check(a, b, s)[:2] for a, b in dense if not check(a, b, s)[0]]
        print(f"S={s}: dense 6x6 samples {'OK' if not dfail else dfail}", flush=True)
