"""Trace 3x3 at S=20 (pitch 42): track gliders and each stage's block state."""
from life import *
from lib import components, split_gliders
from multiplier import pattern, placements, check


def block_state(ad, cells, i):
    s0, s1 = ad.stage(i, 0), ad.stage(i, 1)
    b0, b1 = s0 - s1, s1 - s0          # just the movable block cells
    return f"{i}:{len(cells & b0)}/{len(cells & b1)}"


ad, c0 = pattern(3, 3, 20)
print("pitch k =", 24 - 42, "placements:", placements(3, 3, 20))
for k, back in placements(3, 3, 20):
    ad.back = back
    print("  glider", k, back, "->", sorted(ad.operand_glider(k))[:2], "...")
cells = c0
for t in range(0, 600, 32):
    rest, gl = split_gliders(cells)
    print(t, "gliders:", sorted((gi[0], gi[2], gi[3]) for gi in gl),
          "blocks:", " ".join(block_state(ad, cells, i) for i in range(4)),
          "read:", ad.read(cells))
    for _ in range(32):
        cells = step(cells)
print("final read:", ad.read(cells), " pop:", len(cells))
print("check():", check(3, 3, 20))
