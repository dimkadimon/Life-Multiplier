"""General single-volley multiplier + verification.

Layout (pitch 16): every partial product is one glider in the air at t=0.
- position k with an odd contribution: one single glider on stage k's input lane (back 0).
- each pair at position k: a fusion gadget in stage k+1's frame; its output is the carry.
Gadget local coordinates are relative to the target stage's unflipped frame, so the
chain's parity flip handles odd/even stages automatically.
"""
import sys
from life import *
from fast import evolve
from adder import Adder
from volley import gadget_pair, VARIANTS

P = 16
K = 24 - P

def gadget_local(u=14, fine=0, variant=(0, 6, -18)):
    """Gadget cells in the target stage's local frame for pitch P."""
    vx = (u + (2 * P - 6 + fine)) // 2
    vy = vx - (2 * P - 6 + fine)
    return shift(gadget_pair(variant), vx - 2 * P, vy)


GAD = gadget_local()


def max_load(a, b):
    lanes = {}
    for i in range(a.bit_length()):
        for j in range(b.bit_length()):
            if (a >> i & 1) and (b >> j & 1):
                k = i + j
                lanes[k] = lanes.get(k, 0) + 1
    return max(lanes.values(), default=0)


def volley_pattern(a, b):
    """One-volley pattern. Returns (adder, cells) or None if a lane needs 2+ pairs."""
    nbits = max(1, (a * b).bit_length())
    ad = Adder(nbits, K)
    lanes = {}
    for i in range(a.bit_length()):
        for j in range(b.bit_length()):
            if (a >> i & 1) and (b >> j & 1):
                lanes.setdefault(i + j, []).append((i, j))
    cells = set(ad.register(0))
    for k, ps in lanes.items():
        if len(ps) >= 4:
            return None, None
        if len(ps) % 2:
            ad.back = 0
            cells |= ad.operand_glider(k)
        if len(ps) >= 2:
            if k + 1 >= nbits:
                ad2 = Adder(nbits + 1, K)      # fold carry lands beyond register: grow it
                return None, None              # handled by caller choosing nbits big enough
            cells |= ad._place(GAD, k + 1)
    return ad, frozenset(cells)


def check(a, b, gens=3000):
    ad, cells = volley_pattern(a, b)
    if cells is None:
        return None
    end = evolve(cells, gens)
    return end is not None and end == ad.register(a * b)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "variants":
        # can a second gadget variant work as a zone at the same carry lane?
        for variant in VARIANTS[1:]:
            hits = []
            for fine in (-2, 0, 2):
                for u in range(-6, 2 * P - 6):
                    for b2 in range(0, P - 1):
                        ad = Adder(4, K)
                        vx = (u + (2 * P - 6 + fine)) // 2
                        vy = vx - (2 * P - 6 + fine)
                        if (u + (2 * P - 6 + fine)) % 2:
                            continue
                        cells = set(ad.register(0))
                        cells |= shift(gadget_pair(variant), vx, vy)
                        ad.back = 0
                        cells |= ad.operand_glider(0)
                        ad.back = b2
                        cells |= ad.operand_glider(2)
                        end = evolve(frozenset(cells), 1500)
                        if end is not None and end == ad.register(9):
                            hits.append((fine, u, b2))
            print(f"variant {variant}: {len(hits)} solutions, e.g. {hits[:3]}", flush=True)
        sys.exit(0)

    # exhaustive within the volley class (lane load <= 3) up to 5-bit operands
    fails, checked = [], 0
    for n in (2, 3, 4, 5):
        for a in range(1 << n):
            for b in range(1 << n):
                if max_load(a, b) > 3:
                    continue
                checked += 1
                if not check(a, b):
                    fails.append((a, b, max_load(a, b)))
        print(f"{n}-bit rows done, checked {checked}, fails {fails[:6]}", flush=True)
    for a, b in [(6, 7), (7, 3), (5, 7), (10, 13), (21, 42), (2, 63), (63, 2), (21, 21)]:
        if max_load(a, b) <= 3:
            ok = check(a, b, 5000)
            print(f"sample {a}x{b}: {'OK' if ok else 'FAIL'}", flush=True)
            if not ok:
                fails.append((a, b))
    print(f"volley class: {checked} products checked, fails {fails}")
