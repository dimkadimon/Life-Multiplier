"""Minimum spacing between two input gliders on the same lane.

Two gliders on stage 0's lane toggle it twice: 0->1->0, one carry glider leaves and flips stage 1.
Success = settled register holding 2 plus exactly one escaping glider.
"""
from lib import components
from fast import evolve
from adder import Adder

ad = Adder(2, 14)
reg0 = ad.register(0)
target = ad.register(2)

def trial(s):
    ad.back = 0
    g1 = ad.operand_glider(0)
    ad.back = s
    g2 = ad.operand_glider(0)
    cells = evolve(reg0 | g1 | g2, 900)
    if cells is None or not target <= cells:
        return None
    extra = cells - target
    comps = components(extra) if extra else []
    gl = [c for c in comps if len(c) == 5]
    return (len(comps) == 1 and len(gl) == 1, len(comps))

for s in range(4, 41):
    r = trial(s)
    print(f"back spacing {s} cells ({4 * s} gens):", r, flush=True)
