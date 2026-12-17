"""Debug one volley placement: where does the gadget output go?"""
from life import *
from lib import components, split_gliders
from fast import evolve
from adder import Adder
from volley import volley_33, gadget_pair

ad, cells = volley_33((0, 6, -18), 0, 10, 20, 0)
print("stage2 block0:", sorted(ad.stage(2, 0) - ad.stage(2, 1)))
print("stage2 block1:", sorted(ad.stage(2, 1) - ad.stage(2, 0)))
print("gadget cells:", sorted(shift(gadget_pair((0, 6, -18)), 10, -4)))
c = cells
for t in range(0, 400, 20):
    rest, gl = split_gliders(c)
    blocks = []
    for i in range(4):
        s0, s1 = ad.stage(i, 0), ad.stage(i, 1)
        blocks.append(f"{i}:{len(c & (s0 - s1))}/{len(c & (s1 - s0))}")
    print(t, "gl:", sorted((g[0], g[2], g[3]) for g in gl), " ".join(blocks))
    for _ in range(20):
        c = step(c)
print("final pop:", len(c), "read:", ad.read(c))
