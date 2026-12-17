"""Exhaustive product verification for the static layout: verify_products.py N S [samples].

N: operand bits (all 2^N x 2^N pairs). With 'samples' only a dense sample set is checked.
"""
import sys, time
from multiprocessing import Pool
from multiplier import check

N = int(sys.argv[1])
S = int(sys.argv[2])
SAMPLES = len(sys.argv) > 3 and sys.argv[3] == "samples"


def work(a):
    bad, worst = [], 0
    for b in range(1 << N):
        ok, v, car, g = check(a, b, S)
        worst = max(worst, g)
        if not ok or v != a * b or car != 0:
            bad.append((a, b, v, car))
    return bad, worst


if __name__ == "__main__":
    t0 = time.time()
    if SAMPLES:
        vals = [0, 1, 3, 7, 15, 31, 63, 127, 255, 2 ** N - 2, 21, 42, 85, 170, 85 % (1 << N),
                (2 ** N - 1) // 3, (2 ** N - 1) * 2 // 3]
        vals = sorted(set(v for v in vals if 0 <= v < 1 << N))
        bad = []
        for a in vals:
            for b in vals:
                ok, v, car, g = check(a, b, S)
                if not ok or v != a * b or car != 0:
                    bad.append((a, b, v, car))
        print(f"N={N} S={S} samples {len(vals)}x{len(vals)}: failures {bad}", flush=True)
    else:
        bad, worst, done = [], 0, 0
        with Pool(2) as p:
            for b, w in p.imap_unordered(work, range(1 << N), chunksize=1):
                bad += b
                worst = max(worst, w)
                done += 1
                if done % 64 == 0:
                    print(f"{done}/{1 << N} rows, failures so far {len(bad)}, {time.time() - t0:.0f}s", flush=True)
        print(f"N={N} S={S}: {((1 << N) ** 2 - len(bad))}/{(1 << N) ** 2} products correct; "
              f"slowest settle <= {worst} gens; failures: {bad[:8]}", flush=True)
