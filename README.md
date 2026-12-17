# Life Multiplier

A calculator in Conway's Game of Life that multiplies — and adds — at
**30 live cells per result bit**.

**Live site: https://dimkadimon.github.io/Life-Multiplier/**

Multiplication happens in a **single wave of gliders**. Every partial product
is one glider in the air at the same moment. Where two of them target the same
digit, a small gadget folds them in mid-air: two gliders meeting head-on fuse
into one carry glider aimed at the next digit. Nothing queues in a line.

    6 × 7 = 6 + 12 + 24 = 42   (all three additions fly at once)

## The result

- One bit is a tub-variant colour-changing semi-Snark (Sergey Petrov, 2013): 30 live cells.
- A 2×2 block inside it has two resting positions. That is the stored 0 or 1.
- A glider flips the bit. A 1 flipping to 0 fires a carry glider at the next bit.
- **Pair fusion**: two gliders meeting head-on fuse into exactly one glider,
  with no debris and no catalysts (found by search). Two partial products aimed
  at one digit become one carry at the next.
- A product of two N-bit numbers needs a 2N-bit row, one glider per partial
  product, and one fusion gadget (two gliders) per pair of partial products
  that share a digit.

This is the smallest multiplier with real carries found in this search.
It is not proven minimal.

## Sizes (measured from the pattern files)

| Product | Live cells | Layout | Bounding box |
| --- | --- | --- | --- |
| 2 × 2 = 4 | 95 | 3 bits + 1 glider | 39 × 43 |
| 3 × 3 = 9 | 140 | 4 bits + 4 gliders | 67 × 49 |
| 6 × 7 = 42 | 210 | 6 bits + 6 gliders | 99 × 49 |
| 7 × 7 = 49 | 225 | 6 bits + 9 gliders | 99 × 49 |
| 15 × 15 = 225 | 320 | 8 bits + 16 gliders | 369 × 83 |
| 21 × 21 = 441 | 315 | 9 bits + 9 gliders | 147 × 49 |
| 63 × 63 = 3969 | 540 | 12 bits + 36 gliders | 877 × 111 |

Rule: 30 cells per result bit, plus 5 cells per partial-product glider.
A fusion gadget is two gliders, so it costs the same as two singles.
3 × 3 is the smallest product whose answer needs a real carry.

## Two layouts

**Single volley** (the default on the site): every partial product flies at
once. A digit that receives three partial products takes one glider on its
block and one pair fused into a carry. Verified whenever no digit receives
more than three partial products.

**Staggered** (the `mult-*.rle` files, and the site's fallback for dense
operands like 15 × 15): partial products that share a lane fly in single file,
spaced 14 diagonal cells apart. All gliders are still in the air at once; the
later ones simply land later.

## "Smallest" depends on what counts as multiplying

| Kind of multiplication | Smallest pattern | Size |
| --- | --- | --- |
| Unary (the answer is a position) | one block, pulled 1 cell per 2-glider salvo | 4 cells |
| Binary with carries, fixed width | the machine in this repository | 30 cells per result bit |
| Any length, as glider streams | gliders, guns and collision logic | not measured; far larger |

## What was checked

- Single volley: every product up to 5 × 5 whose digits take at most three partial
  products — 1,341 products — plus wide samples including 21 × 42 and 63 × 3. All correct.
- Staggered one-piece patterns: every product of two 7-bit numbers, 21,840 of 21,840
  correct. Dense 8-bit samples including 127 × 127 and 255 × 255. An interrupted full
  8-bit sweep had cleared 49,152 further products with no failures.
- The site's own simulator, in a separate JavaScript test: every product up to 5 × 5
  through both layouts, every sum up to 5 bits, and random 7- and 8-bit products.
- Each file in `patterns/` was parsed back and re-run with a separate, simple Life stepper.

## Files

- `index.html`: the site. One self-contained file, no build step and no dependencies.
- `patterns/`: RLE files for Golly or LifeViewer, low bit on the right. Press play; the product appears.
  - `volley-3x3-9.rle`, `volley-6x7-42.rle`, `volley-7x7-49.rle`, `volley-21x21-441.rle` — single volleys
  - `mult-2x2-4.rle`, `mult-3x3-9.rle`, `mult-6x7-42.rle`, `mult-15x15-225.rle`, `mult-63x63-3969.rle` — staggered
- `tools/`: the scripts that built and verified everything.

## Running the checks

Needs Python 3, gcc and Node. The fast Life engine compiles itself on first use.

```sh
cd tools
node test_core.js ../index.html         # the site's simulator: products, sums, both layouts
python3 make_volley_patterns.py ../patterns
python3 verify_products.py 7 14         # staggered layout, every 7-bit product
```

Key scripts: `search_pair.py` found the fusion gadget; `volley2.py` builds and
checks single-volley patterns; `multiplier.py` does the same for the staggered
layout; `probe_*.py` are the layout probes.

## Sources

- CC semi-Snark, LifeWiki: https://conwaylife.com/wiki/CC_semi-Snark
- Pulse divider, LifeWiki: https://conwaylife.com/wiki/Pulse_divider
- APGsembly, LifeWiki (its general purpose calculator has a multiplier unit): https://conwaylife.com/wiki/APGsembly
- The adder this machine extends: https://dimkadimon.github.io/Life-Calculator/

## Licence

MIT. See `LICENSE`.
