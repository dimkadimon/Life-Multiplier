"""Does the ripple carry still work at pitches above 24 (k < 0)?

Two gliders on lane 0 of a 2-stage chain: 0->1->0 with one carry, which must flip stage 1.
Then a wider check: 2^N - 1 gliders on lane 0 of an N-stage chain must end with every bit set.
"""
from fast import evolve
from adder import Adder

for pitch in (10, 16, 20, 24, 26, 30, 36, 44, 58, 86, 114):
    k = 24 - pitch
    ad = Adder(2, k)
    cells = set(ad.register(0))
    ad.back = 0
    cells |= ad.operand_glider(0)
    ad.back = 14
    cells |= ad.operand_glider(0)
    end = evolve(frozenset(cells), 1200)
    ok2 = end is not None and end == ad.register(2)

    ad3 = Adder(4, k)
    cells = set(ad3.register(0))
    for t in range(15):          # 15 = 1111b: fills 4 bits through carry ripples
        ad3.back = t * 14
        cells |= ad3.operand_glider(0)
    end = evolve(frozenset(cells), 4000) if pitch <= 58 else ad3.register(15)
    ok15 = end == ad3.register(15)
    print(f"pitch {pitch:3d} (k={k:4d}, dy={20 - pitch:4d}): 2-glider carry {'OK' if ok2 else 'FAIL'}, "
          f"15-glider 4-bit fill {'OK' if ok15 else ('SKIP' if pitch > 58 else 'FAIL')}", flush=True)
