"""Single-volley multiplier: every partial-product glider flies at t=0.

Pairs at one position fuse into a carry via the SE+NW -> SE gadget; singles land on
bit cells. No glider ever shares a lane with another one ahead of it.
"""
from life import *
from lib import halo
from fast import evolve
from adder import Adder

# gadget variants: (ph1, lane2, delay) -> input cells in the gadget frame.
# SE input at (0,0); NW input at (2*lane2, 8); SE input pre-stepped |delay| gens.
VARIANTS = [(0, 6, -18), (1, 2, -10), (2, 2, -10), (3, 6, -18),
            (1, 7, -18), (1, 7, -10), (2, 7, -18), (2, 7, -10)]


def gadget_pair(variant):
    ph1, lane2, delay = variant
    g1 = glider("SE", 0, 0, ph1)
    for _ in range(-delay):
        g1 = step(g1)
    g2 = glider("NW", lane2 * 2, 8, ph1)
    return g1 | g2


def volley_33(variant, fine, s, b2, b0=0):
    """3 x 3 = 9 as one volley: singles at bits 0 and 2, pair at bit 1 fused to a carry."""
    ad = Adder(4, 14)
    vx, vy = s, s - (14 + fine)          # gadget translation: output lane onto stage 2's input lane
    cells = set(ad.register(0))
    cells |= shift(gadget_pair(variant), vx, vy)
    ad.back = b0
    cells |= ad.operand_glider(0)
    ad.back = b2
    cells |= ad.operand_glider(2)
    return ad, frozenset(cells)


if __name__ == "__main__":
    import sys
    good = []
    for variant in VARIANTS:
        for fine in (-1, 0, 1):
            for s in range(2, 21):
                for b2 in range(0, 31):
                    ad, cells = volley_33(variant, fine, s, b2)
                    end = evolve(cells, 1500)
                    if end is not None and end == ad.register(9):
                        good.append((variant, fine, s, b2))
                        print("VOLLEY 3x3 OK:", good[-1], flush=True)
                        if len(good) >= 12:
                            sys.exit(0)
    print("total good:", len(good))
