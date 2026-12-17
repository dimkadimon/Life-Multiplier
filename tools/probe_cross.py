"""Measure (a) the same-lane load limit vs spacing, (b) the 90-degree crossing window.

Two gliders on the same lane: later ones must dodge the carry output of the 1->0 flips.
Two gliders crossing at 90 degrees: a timing offset makes them miss or collide.
"""
from life import *
from lib import components
from fast import evolve
from adder import Adder


def lane_load(s, m):
    """m gliders on stage 0's lane at spacing s; 5-stage chain absorbs all carries.
    True if the register holds exactly m (all carries absorbed, nothing else left)."""
    ad = Adder(5, 14)
    cells = set(ad.register(0))
    for t in range(m):
        ad.back = t * s
        cells |= ad.operand_glider(0)
    end = evolve(frozenset(cells), 200 * m + 600)
    return end is not None and end == ad.register(m) if m < 32 else None


for s in (10, 12, 14, 16, 20):
    ok = [m for m in range(1, 13) if lane_load(s, m)]
    print(f"same-lane spacing {s} cells ({4 * s} gens): loads OK for m = {ok}", flush=True)


def crossing(offset):
    """SE glider on lane x-y=0 vs NE glider on lane x+y=20, NE one delayed by `offset` gens.
    Return 'collide' or 'clean' (both gliders still intact afterwards)."""
    se = glider("SE", 4, 4, 3)                  # the standard input shape at back 0
    ne = transform(glider("SE", 4, 4, 3), 1, 0, 0, -1)   # mirror -> NE
    ne = shift(ne, 10, 10)                      # the real stage-1 back-0 position; crossing near (10,10)
    for _ in range(offset):
        ne = step(ne)
    cells = evolve(se | ne, 120)
    if cells is None:
        return "?"
    comps = components(cells)
    gl = [c for c in comps if glider_info(c)]
    return "clean" if len(gl) == 2 and len(comps) == 2 else f"collide({len(comps)} comps, {len(gl)} gliders)"


for off in range(0, 22, 2):
    print(f"crossing offset {off} gens:", crossing(off), flush=True)
