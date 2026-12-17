# Life Multiplier

A calculator in Conway's Game of Life that multiplies — and adds — at
**30 live cells per result bit**.

**Live site: https://dimkadimon.github.io/Life-Multiplier/**

It is the ripple-carry adder from [Life Calculator](https://github.com/dimkadimon/Life-Calculator)
with a shift-and-add schedule on top: multiplying by B means adding A once
for every 1-bit of B, shifted over each time.

    6 × 7 = 6 + 12 + 24 = 42

The machine needs no new parts for it. The blocks start at 0 and settle to
the product; carries ripple left through the same 30-cell bits.

## The result

- One bit is a tub-variant colour-changing semi-Snark (Sergey Petrov, 2013): 30 live cells.
- A 2×2 block inside it has two resting positions. That is the stored 0 or 1.
- A glider flips the bit. A 1 flipping to 0 fires a carry glider at the next bit.
- A product of two N-bit numbers needs a 2N-bit row, plus one glider per
  pair of 1-bits in A and B.

This is the smallest multiplier with real carries found in this search.
It is not proven minimal.

## Sizes (measured from the pattern files)

| Product | Live cells | Layout | Bounding box |
| --- | --- | --- | --- |
| 2 × 2 = 4 | 95 | 3 bits + 1 glider | 39 × 43 |
| 3 × 3 = 9 | 140 | 4 bits + 4 gliders | 85 × 55 |
| 6 × 7 = 42 | 210 | 6 bits + 6 gliders | 129 × 55 |
| 15 × 15 = 225 | 320 | 8 bits + 16 gliders | 369 × 83 |
| 63 × 63 = 3969 | 540 | 12 bits + 36 gliders | 877 × 111 |

Rule: 30 cells per result bit, plus 5 cells per partial-product glider.
3 × 3 is the smallest product whose answer needs a real carry.

## "Smallest" depends on what counts as multiplying

| Kind of multiplication | Smallest pattern | Size |
| --- | --- | --- |
| Unary (the answer is a position) | one block, pulled 1 cell per 2-glider salvo | 4 cells |
| Binary with carries, fixed width | the machine in this repository | 30 cells per result bit |
| Any length, as glider streams | gliders, guns and collision logic | not measured; far larger |

## How the static patterns are laid out

Each stage needs one input lane per partial product. Gliders sharing a lane
are spaced 14 diagonal cells (56 generations) apart, the minimum that keeps
the carry reaction clean. The stage pitch then grows with the heaviest lane
so that gliders on neighbouring lanes never arrive together where the lanes
cross. Every published pattern was checked end to end; the layout was
machine-checked exhaustively (below), not proved.

## What was checked

- Every product of two 7-bit numbers as one static pattern: 16,384 of 16,384 correct,
  plus every pair up to 6 × 6 (4,096) and 5 × 5 and below the same way.
- Dense 8-bit samples including 127 × 127 and 255 × 255. An interrupted full 8-bit sweep
  had cleared 49,152 further products with no failures.
- The wave schedule used by the site: every pair up to 5 × 5 in a separate
  JavaScript test, plus random 7- and 8-bit products.
- Every sum up to 5 bits (the adder mode).
- Each file in `patterns/` was parsed back and re-run with a separate, simple Life stepper.

## Files

- `index.html`: the site. One self-contained file, no build step and no dependencies.
- `patterns/`: RLE files for Golly or LifeViewer, low bit on the right. Press play; the product appears.
  - `mult-2x2-4.rle`, `mult-3x3-9.rle`, `mult-6x7-42.rle`
  - `mult-15x15-225.rle`, `mult-63x63-3969.rle`
- `tools/`: the scripts that built and verified everything.

## Running the checks

Needs Python 3, gcc and Node. The fast Life engine compiles itself on first use.

```sh
cd tools
python3 verify_products.py 7 14        # every 7-bit product (about 10 minutes on 2 cores)
python3 make_mult_patterns.py ../patterns
node test_core.js ../index.html        # test the simulator inside the site
```

Other scripts: `multiplier.py` builds and checks static patterns, `adder.py`
holds the chain, `probe_back.py`, `probe_same_lane.py`, `probe_cross.py`,
`probe_pitch.py` and `probe_stages.py` are the layout probes.

## Sources

- CC semi-Snark, LifeWiki: https://conwaylife.com/wiki/CC_semi-Snark
- Pulse divider, LifeWiki: https://conwaylife.com/wiki/Pulse_divider
- APGsembly, LifeWiki (its general purpose calculator has a multiplier unit): https://conwaylife.com/wiki/APGsembly
- The adder this machine extends: https://dimkadimon.github.io/Life-Calculator/

## Licence

MIT. See `LICENSE`.
