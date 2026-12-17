"""Proper trace: single-stage toggle, then the failing 3x3 at s=8."""
from life import *
from lib import components, split_gliders
from devices import SS0, SS_IN
from adder import Adder
from multiplier import pattern, placements

ad = Adder(4, 14)
print("register block at bit0:", sorted(ad.register(0) - ad.register(0) | set()) or sorted(ad.stage(0, 0)))
print("glider back 0 stage 0:", sorted(ad.operand_glider(0)))

cells = SS0 | SS_IN
for t in range(0, 80, 8):
    comps = components(cells)
    gl = [(gi[0], gi[2], gi[3]) for gi in (glider_info(c) for c in comps) if gi]
    moved = sorted(cells - SS0)
    gone = sorted(SS0 - cells)
    print(f"gen {t}: pop {len(cells)} gliders {gl} new {moved[:8]} gone {gone[:8]}")
    for _ in range(8):
        cells = step(cells)

print("\n3x3 s=8:")
ad4, c0 = pattern(3, 3, 8, 4, 14)
print("placements:", [(k, b) for k, b in placements(3, 3, 8)])
cells = c0
for t in range(0, 240, 16):
    rest, gl = split_gliders(cells)
    print(t, "pop", len(cells), "gliders:", sorted((gi[0], gi[2], gi[3]) for gi in gl),
          "read:", ad4.read(cells))
    for _ in range(16):
        cells = step(cells)
