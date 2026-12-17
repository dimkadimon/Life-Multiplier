"""Single glider to each stage at various pitches: does every lane still reach its block?"""
from fast import evolve
from adder import Adder

for pitch in (10, 24, 42, 58):
    k = 24 - pitch
    for nbits in (4, 5):
        ad = Adder(nbits, k)
        line = [f"pitch {pitch} nbits {nbits}:"]
        for i in range(nbits):
            ad.back = 0
            cells = evolve(ad.register(0) | ad.operand_glider(i), 800)
            ok = cells is not None and cells == ad.register(1 << i)
            line.append(f" i{i}={'OK' if ok else 'FAIL'}")
        print("".join(line), flush=True)
