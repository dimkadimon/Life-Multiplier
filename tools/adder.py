"""Ripple-carry binary adder made of a chain of CC semi-Snarks (tub variant, 30 cells per bit).

Each stage stores one bit as the position of a single block. A glider toggles the bit; a
carry glider leaves only on the 1 -> 0 transition and is the input of the next stage.
"""
from life import *
from lib import LIB, split_gliders
from fast import evolve
from devices import SS0, SS1, SS_IN

_boat = [o for o in components(SS0, 1) if bbox(o) == (6, 21, 8, 23)][0]
_tub = shift(LIB["tub"][0], 6, 21)
BIT0 = (SS0 - _boat) | _tub            # one stage holding 0 (30 cells)
BIT1 = (SS1 - _boat) | _tub            # one stage holding 1
IN = SS_IN                             # the glider that toggles BIT0/BIT1 (travels SE)
_FLIP = (1, 0, 0, -1)


class Adder:
    def __init__(self, nbits, k=0, back=0):
        """k compresses the spacing between stages; back moves operand gliders away from
        their stage (in diagonal cells)."""
        self.n, self.k, self.back = nbits, k, back
        self.dx, self.dy = 24 - k, -4 + k

    def _place(self, cells, i):
        if i % 2:
            cells = shift(transform(cells, *_FLIP), 0, self.dy)
        return shift(cells, i * self.dx, 0)

    def stage(self, i, bit):
        return self._place(BIT1 if bit else BIT0, i)

    def operand_glider(self, i):
        return self._place(shift(IN, -self.back, -self.back), i)

    def register(self, value):
        return frozenset().union(*(self.stage(i, value >> i & 1) for i in range(self.n)))

    def pattern(self, a, b):
        """Register holding a, plus one glider per set bit of b."""
        cells = set(self.register(a))
        for i in range(self.n):
            if b >> i & 1:
                cells |= self.operand_glider(i)
        return frozenset(cells)

    def read(self, cells):
        """Decode a settled register; None if it is not a clean register state."""
        value = 0
        for i in range(self.n):
            s0, s1 = self.stage(i, 0), self.stage(i, 1)
            if s1 <= cells and not (s0 - s1) & cells:
                value |= 1 << i
            elif not (s0 <= cells):
                return None
        return value if cells == self.register(value) else None

    def run(self, cells, max_gens=None, chunk=32):
        """Evolve until settled. Returns (value, carries_out, generations) or None on failure."""
        x0, y0, x1, y1 = bbox(self.register(0))
        max_gens = max_gens or 400 + 200 * self.n
        carries, gens, quiet = 0, 0, 0
        while gens < max_gens:
            cells = evolve(cells, chunk)
            gens += chunk
            if cells is None:
                return None
            rest, gl = split_gliders(cells)
            keep = set(rest)
            inflight = 0
            for c in components(cells - rest):
                gx0, gy0, gx1, gy1 = bbox(c)
                if gx0 > x1 + 6 or gy1 < y0 - 6 or gy0 > y1 + 6 or gx1 < x0 - 6:
                    carries += 1          # left the machine: overflow carry
                else:
                    keep |= c
                    inflight += 1
            cells = frozenset(keep)
            if inflight == 0 and evolve(cells, 1) == cells:
                quiet += 1
                if quiet >= 2:
                    v = self.read(cells)
                    return None if v is None else (v, carries, gens)
            else:
                quiet = 0
        return None

    def add(self, a, b):
        return self.run(self.pattern(a, b))


def verify(adder, pairs):
    bad = []
    for a, b in pairs:
        r = adder.add(a, b)
        total = a + b
        if r is None or r[0] != total % (1 << adder.n) or r[1] != total >> adder.n:
            bad.append((a, b, r))
    return bad


if __name__ == "__main__":
    import itertools, sys
    for k in range(0, 18):
        for back in (0, 2, 4, 6):
            ad = Adder(3, k, back)
            reg = ad.register(0)
            if len(reg) != 90 or evolve(reg, 2) != reg:
                continue
            pairs = list(itertools.product(range(8), repeat=2))
            bad = verify(ad, pairs)
            x0, y0, x1, y1 = bbox(reg)
            print(f"k={k} back={back}: {len(pairs) - len(bad)}/{len(pairs)} correct, "
                  f"3-bit bbox {x1 - x0 + 1}x{y1 - y0 + 1}", bad[:2], flush=True)
