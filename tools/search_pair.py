"""Search for a pair-fusion gadget: two gliders collide in open space and leave
exactly 1 glider plus still lifes. That converts 2 signals at a product position
into 1 carry at the next position - the fold that makes a single volley possible.
"""
from life import *
from lib import halo
from fast import evolve


def still_ok(cell):
    return run(cell, 1) == cell


def scan_fusions():
    found = []
    for d1, d2 in (("SE", "NW"), ("SE", "NE"), ("SE", "SW"), ("NE", "SW"), ("NE", "NW"), ("SW", "NW")):
        for ph1 in range(4):
            g1 = glider(d1, 0, 0, ph1)
            for lane2 in range(-8, 9):
                for ph2 in range(4):
                    for delay in range(-24, 25, 2):
                        g2 = glider(d2, lane2 * 2, 8, ph2)
                        for _ in range(max(delay, 0)):
                            g2 = step(g2)
                        a = g1
                        for _ in range(max(-delay, 0)):
                            a = step(a)
                        if halo(a, 2) & g2:
                            continue
                        final = evolve(a | g2, 140)
                        if final is None or not final:
                            continue
                        comps = components(final)
                        gl = [glider_info(c) for c in comps if glider_info(c) and len(c) == 5]
                        if len(gl) != 1:
                            continue
                        ok = True
                        rest = set()
                        for c in comps:
                            if glider_info(c) and len(c) == 5:
                                continue
                            if not still_ok(c):
                                ok = False
                                break
                            rest |= c
                        if ok:
                            found.append(((d1, ph1), (d2, lane2, ph2, delay), gl[0], sorted(rest)))
                            print("FUSION", found[-1], flush=True)
                            if len(found) >= 20:
                                return found
    return found


if __name__ == "__main__":
    fs = scan_fusions()
    print(f"fusion gadgets found: {len(fs)}")
    for f in fs:
        print("  ", f)
