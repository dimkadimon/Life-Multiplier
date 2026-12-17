"""How far back along its lane can an input glider start and still flip the bit cleanly?

For each stage pitch (k parameter) and each stage of an 8-bit chain, try back = 0..40.
A clean 0->1 flip absorbs the glider, so the final cells must be exactly the register with that bit set.
"""
from life import bbox
from fast import evolve
from adder import Adder

for k in (14, 12, 10, 8, 4, 0):
    ad = Adder(8, k)
    reg0 = ad.register(0)
    line = [f"k={k} pitch={24 - k}:"]
    for i in range(8):
        maxb = -1
        for b in range(0, 41):
            ad.back = b
            cells = evolve(reg0 | ad.operand_glider(i), 600)
            if cells is not None and cells == ad.register(1 << i):
                maxb = b
            else:
                break
        line.append(f" i{i}={maxb}")
    print("".join(line), flush=True)
