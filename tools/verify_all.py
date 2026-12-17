"""Exhaustively check the adder: every pair of operands for the given width."""
import sys, time, itertools
from multiprocessing import Pool
from adder import Adder, verify

N = int(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 else 14

def work(a):
    ad = Adder(N, K)
    worst = 0
    bad = []
    for b in range(1 << N):
        r = ad.add(a, b)
        t = a + b
        if r is None or r[0] != t % (1 << N) or r[1] != t >> N:
            bad.append((a, b, r))
        else:
            worst = max(worst, r[2])
    return bad, worst

if __name__ == "__main__":
    t0 = time.time()
    with Pool(2) as p:
        bad, worst, done = [], 0, 0
        for b, w in p.imap_unordered(work, range(1 << N), chunksize=1):
            bad += b; worst = max(worst, w); done += 1
            if done % 32 == 0:
                print(f"{done}/{1 << N} rows, failures so far {len(bad)}, {time.time() - t0:.0f}s", flush=True)
    print(f"N={N} k={K}: {(1 << 2 * N) - len(bad)}/{1 << 2 * N} sums correct; slowest settle <= {worst} gens; failures: {bad[:5]}")
