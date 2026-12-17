import random, time
from life import *
from fast import evolve
from devices import *
random.seed(1)
for trial in range(30):
    cells = frozenset((random.randrange(-12, 12), random.randrange(-12, 12)) for _ in range(120))
    g = random.randrange(1, 120)
    a = run(cells, g); b = evolve(cells, g)
    assert b is None or a == b, (trial, g)
    if b is None: print("edge", trial, g)
p = SS1 | SS_IN
t = time.time()
for _ in range(2000): r = evolve(p, 200)
print("fast: %.1f us per 200 gens" % ((time.time() - t) / 2000 * 1e6))
print(r == run(p, 200))
