"""Small still lifes / oscillators in all orientations, plus a toggle-with-carry tester."""
from life import *
from fast import evolve

_BASE = {
    "block": "2o$2o!", "tub": "bo$obo$bo!", "blinker": "3o!", "boat": "2o$obo$bo!",
    "beehive": "b2o$o2bo$b2o!", "ship": "2o$obo$b2o!", "snake": "2obo$ob2o!",
    "carrier": "2o$o$2bo$b2o!", "barge": "bo$obo$bobo$2bo!", "eater": "2o$obo$2bo$2b2o!",
    "loaf": "b2o$o2bo$bobo$2bo!", "longboat": "2o$obo$bobo$2bo!", "pond": "b2o$o2bo$o2bo$b2o!",
}
_MAPS = [(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
         (-1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, -1, -1, 0)]

def norm(cells):
    x0, y0, _, _ = bbox(cells)
    return shift(cells, -x0, -y0)

LIB = {}       # name -> list of distinct orientations (normalised to origin)
for _n, _r in _BASE.items():
    seen = []
    for m in _MAPS:
        o = norm(transform(parse_rle(_r), *m))
        if o not in seen:
            seen.append(o)
    LIB[_n] = seen

def halo(cells, r=1):
    return frozenset((x + dx, y + dy) for x, y in cells for dx in range(-r, r + 1) for dy in range(-r, r + 1))

def split_gliders(p):
    gl, rest = [], set()
    for c in components(p):
        gi = glider_info(c)
        if gi: gl.append(gi)
        else: rest |= c
    return frozenset(rest), gl

def toggle_test(s0, g, gens=200, max_cycle=2):
    """Fire glider g at s0 repeatedly. Return (states, gliders_per_phase) if the device returns
    to s0 within max_cycle hits having emitted at least one glider, else None."""
    states, outs = [s0], []
    cur = s0
    for _ in range(max_cycle):
        r = evolve(cur | g, gens)
        if r is None: return None
        rest, gl = split_gliders(r)
        if evolve(rest, 2) != rest: return None
        outs.append(gl)
        if rest == s0:
            return (states, outs) if any(outs) else None
        if rest in states: return None
        states.append(rest)
        cur = rest
    return None
