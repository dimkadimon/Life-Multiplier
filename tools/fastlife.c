// Bit-parallel Life on a fixed H x (64*WD) dead-bordered grid. Built as a shared library for ctypes.
// Row and word ranges are clamped to the active bounding box each generation.
#include <stdint.h>
#include <string.h>

#define H 4096
#define WD 64
typedef uint64_t row_t[WD];

static row_t A[H + 2], B[H + 2];

static inline void shl(const uint64_t *s, uint64_t *d) {   // towards higher x
    uint64_t c = 0;
    for (int i = 0; i < WD; i++) { d[i] = (s[i] << 1) | c; c = s[i] >> 63; }
}
static inline void shr(const uint64_t *s, uint64_t *d) {
    uint64_t c = 0;
    for (int i = WD - 1; i >= 0; i--) { d[i] = (s[i] >> 1) | c; c = s[i] << 63; }
}

static void step(row_t *src, row_t *dst, int *lo, int *hi, int *wlo, int *whi) {
    int a = *lo > 1 ? *lo - 1 : 1, b = *hi < H ? *hi + 1 : H;
    int wl = *wlo > 0 ? *wlo - 1 : 0, wh = *whi < WD - 1 ? *whi + 1 : WD - 1;
    int nlo = H + 1, nhi = 0, nwl = WD, nwh = -1;
    // per-row horizontal half-adder results: s0/s1 = 2-bit sum of left+centre+right
    static row_t S0[H + 2], S1[H + 2];
    for (int y = a - 1; y <= b + 1; y++) {
        if (y < 0 || y > H + 1) continue;
        row_t l, r;
        shl(src[y], l); shr(src[y], r);
        for (int i = wl; i <= wh; i++) {
            uint64_t c = src[y][i];
            S0[y][i] = l[i] ^ r[i] ^ c;
            S1[y][i] = (l[i] & r[i]) | (c & (l[i] ^ r[i]));
        }
    }
    for (int y = a; y <= b; y++) {
        for (int i = wl; i <= wh; i++) {
            // total = (above3) + (below3) + (this3) including centre cell; alive next iff
            // total == 3, or total == 4 and centre alive.
            uint64_t a0 = S0[y - 1][i], a1 = S1[y - 1][i];
            uint64_t b0 = S0[y + 1][i], b1 = S1[y + 1][i];
            uint64_t c0 = S0[y][i], c1 = S1[y][i];
            uint64_t t0 = a0 ^ b0 ^ c0;
            uint64_t k0 = (a0 & b0) | (c0 & (a0 ^ b0));          // carry into bit 1
            uint64_t t1 = a1 ^ b1 ^ c1 ^ k0;
            // count of ones among a1,b1,c1,k0 -> bit2 and bit3
            uint64_t x = a1 ^ b1, y2 = c1 ^ k0;
            uint64_t two = (a1 & b1) ^ (c1 & k0) ^ (x & y2);     // bit 2 (parity of pair carries)
            uint64_t four = (a1 & b1) & (c1 & k0);               // bit 3
            uint64_t is3 = t0 & t1 & ~two & ~four;
            uint64_t is4 = ~t0 & ~t1 & two & ~four;
            uint64_t n = is3 | (is4 & src[y][i]);
            dst[y][i] = n;
            if (n) {
                if (y < nlo) nlo = y;
                if (y > nhi) nhi = y;
                if (i < nwl) nwl = i;
                if (i > nwh) nwh = i;
            }
        }
    }
    // regions outside the computed box of dst must be clear
    *lo = nlo; *hi = nhi; *wlo = nwl; *whi = nwh;
}

// Evolve n cells (x,y pairs; 0 <= x < 64*WD, 1 <= y <= H) for gens generations.
// Writes resulting cells to out (up to max_out pairs); returns population, or -1 if the
// pattern touched the border at any time.
int evolve(const int *xy, int n, int gens, int *out, int max_out) {
    memset(A, 0, sizeof A);
    memset(B, 0, sizeof B);
    int lo = H + 1, hi = 0, wlo = WD, whi = -1;
    for (int i = 0; i < n; i++) {
        int x = xy[2 * i], y = xy[2 * i + 1];
        if (x < 2 || x >= 64 * WD - 2 || y < 2 || y > H - 1) return -1;
        A[y][x >> 6] |= 1ULL << (x & 63);
        if (y < lo) lo = y;
        if (y > hi) hi = y;
        if ((x >> 6) < wlo) wlo = x >> 6;
        if ((x >> 6) > whi) whi = x >> 6;
    }
    row_t *s = A, *d = B;
    for (int g = 0; g < gens; g++) {
        if (hi < lo) break;
        int plo = lo, phi = hi, pwl = wlo > 0 ? wlo - 1 : 0, pwh = whi < WD - 1 ? whi + 1 : WD - 1;
        step(s, d, &lo, &hi, &wlo, &whi);
        // clear stale rows in the buffer we are about to reuse as destination
        for (int y = (plo > 1 ? plo - 1 : 1); y <= (phi < H ? phi + 1 : H); y++)
            memset(s[y] + pwl, 0, (pwh - pwl + 1) * sizeof(uint64_t));
        row_t *t = s; s = d; d = t;
        if (hi >= lo) {
            if (lo <= 1 || hi >= H || wlo == 0 || whi == WD - 1) return -1;
            uint64_t edge = 0;
            for (int y = lo; y <= hi; y++) edge |= (s[y][wlo] & 3) | (s[y][whi] >> 62);
            if (edge) return -1;
        }
    }
    int cnt = 0;
    if (hi >= lo)
        for (int y = lo; y <= hi; y++)
            for (int i = wlo; i <= whi; i++) {
                uint64_t w = s[y][i];
                while (w) {
                    int b = __builtin_ctzll(w);
                    w &= w - 1;
                    if (cnt < max_out) { out[2 * cnt] = i * 64 + b; out[2 * cnt + 1] = y; }
                    cnt++;
                }
            }
    return cnt;
}
