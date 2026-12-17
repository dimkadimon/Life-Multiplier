"""Characterize the pair-fusion gadget and build a single-volley multiplier.

Gadget (from search_pair.py): SE glider + NW glider meet on a shared diagonal axis
and come out as exactly one SE glider, no debris. Mirrored: NE + SW -> NE.
Two partial products at position k fuse into one carry at position k+1.
"""
from life import *
from lib import components, split_gliders, halo
from devices import SS0, SS_IN
from fast import evolve
from adder import Adder

# ---- gadget geometry: g1 SE at origin phase 0; g2 NW at (12,8) phase 0; g1 runs 18 gens early
def gadget_cells():
    g1 = glider("SE", 0, 0, 0)
    for _ in range(18):
        g1 = step(g1)
    g2 = glider("NW", 12, 8, 0)
    return g1 | g2


def describe(cells, gens=200):
    for t in range(0, gens + 1, 10):
        comps = components(cells)
        gl = [(glider_info(c)) for c in comps if glider_info(c) and len(c) == 5]
        print(t, sorted(g for g in gl if g))
        for _ in range(10):
            cells = step(cells)
    return cells


if __name__ == "__main__":
    print("== gadget trajectory (g1 pre-stepped 18) ==")
    end = describe(gadget_cells(), 120)
    print("final pop:", len(end))

    # the standard carry of the device: hit SS1 with the input glider, watch the output
    print("\n== device carry lane (stage-local) ==")
    SS1 = run(SS0 | SS_IN, 120)
    cells = SS1 | SS_IN
    for t in range(0, 100, 10):
        comps = components(cells)
        gl = [(glider_info(c)) for c in comps if glider_info(c) and len(c) == 5]
        print(t, sorted(g for g in gl if g))
        for _ in range(10):
            cells = step(cells)
