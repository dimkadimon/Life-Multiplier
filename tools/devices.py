from life import *

_SS = parse_rle("o$b2o$2o2$4bo$5b2o$4b2o2$19b2o$19bo$17bobo$17b2o2$2b2o$2b2o3$19b2o$12b2o5b2o$12b2o2$7bo$6bobo$6b2o6b2o$14bo$15b3o$17bo!")
SS0 = frozenset(c for c in _SS if c[1] >= 8)          # CC semi-Snark, state 0
SS_IN = frozenset(c for c in _SS if 4 <= c[1] <= 6)   # an input glider (heading SE)
SS1 = run(SS0 | SS_IN, 120)                           # state 1 (block shifted)
assert step(SS1) == SS1 and len(SS1) == 31
