"""Minimal Conway's Game of Life toolkit (sparse, unbounded grid, pure Python)."""
from collections import Counter
import re


def parse_rle(rle):
    """Return a frozenset of (x, y) live cells from an RLE body (header optional)."""
    cells = set()
    x = y = 0
    body = "".join(l for l in rle.splitlines() if not l.startswith(("#", "x")))
    for count, tag in re.findall(r"(\d*)([bo$!])", body):
        n = int(count) if count else 1
        if tag == "b":
            x += n
        elif tag == "o":
            cells.update((x + i, y) for i in range(n))
            x += n
        elif tag == "$":
            y += n
            x = 0
        else:
            break
    return frozenset(cells)


def to_rle(cells, comments=()):
    if not cells:
        return "x = 0, y = 0, rule = B3/S23\n!\n"
    x0 = min(x for x, _ in cells)
    y0 = min(y for _, y in cells)
    x1 = max(x for x, _ in cells)
    y1 = max(y for _, y in cells)
    rows = {}
    for x, y in cells:
        rows.setdefault(y - y0, []).append(x - x0)
    out = []
    prev = -1
    for y in sorted(rows):
        if prev >= 0:
            gap = y - prev
            out.append(("$", gap))
        else:
            if y > 0:
                out.append(("$", y))
        xs = sorted(rows[y])
        pos = 0
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
                j += 1
            if xs[i] > pos:
                out.append(("b", xs[i] - pos))
            out.append(("o", j - i + 1))
            pos = xs[j] + 1
            i = j + 1
        prev = y
    body = "".join((str(n) if n > 1 else "") + t for t, n in out) + "!"
    lines = [f"#C {c}" for c in comments]
    lines.append(f"x = {x1 - x0 + 1}, y = {y1 - y0 + 1}, rule = B3/S23")
    lines += [body[i:i + 70] for i in range(0, len(body), 70)]
    return "\n".join(lines) + "\n"


def step(cells):
    cnt = Counter()
    for x, y in cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    cnt[(x + dx, y + dy)] += 1
    return frozenset(c for c, n in cnt.items() if n == 3 or (n == 2 and c in cells))


def run(cells, n):
    for _ in range(n):
        cells = step(cells)
    return cells


def shift(cells, dx, dy):
    return frozenset((x + dx, y + dy) for x, y in cells)


def transform(cells, a, b, c, d):
    """Apply the linear map (x, y) -> (a*x + b*y, c*x + d*y)."""
    return frozenset((a * x + b * y, c * x + d * y) for x, y in cells)


def bbox(cells):
    xs = [x for x, _ in cells]
    ys = [y for _, y in cells]
    return min(xs), min(ys), max(xs), max(ys)


def show(cells, pad=0, mark=()):
    if not cells:
        return "(empty)"
    x0, y0, x1, y1 = bbox(cells)
    mark = set(mark)
    return "\n".join(
        "".join("O" if (x, y) in cells else ("+" if (x, y) in mark else ".")
                for x in range(x0 - pad, x1 + pad + 1))
        for y in range(y0 - pad, y1 + pad + 1))


def components(cells, reach=2):
    """Split cells into clusters whose members are within `reach` (Chebyshev) of each other."""
    cells = set(cells)
    out = []
    while cells:
        seed = cells.pop()
        comp = {seed}
        stack = [seed]
        while stack:
            x, y = stack.pop()
            for dx in range(-reach, reach + 1):
                for dy in range(-reach, reach + 1):
                    c = (x + dx, y + dy)
                    if c in cells:
                        cells.remove(c)
                        comp.add(c)
                        stack.append(c)
        out.append(frozenset(comp))
    return out


# The four phases of a glider travelling south-east, normalised to the bbox origin.
_G = parse_rle("bo$2bo$3o!")
_GLIDER_PHASES = {}
for _dirname, _m in (("SE", (1, 0, 0, 1)), ("SW", (-1, 0, 0, 1)),
                     ("NE", (1, 0, 0, -1)), ("NW", (-1, 0, 0, -1))):
    _g = transform(_G, *_m)
    for _ph in range(4):
        _x0, _y0, _, _ = bbox(_g)
        _GLIDER_PHASES[shift(_g, -_x0, -_y0)] = (_dirname, _ph)
        _g = step(_g)


def glider_info(comp):
    """If comp is a lone glider return (direction, phase, x0, y0) else None."""
    if len(comp) != 5:
        return None
    x0, y0, _, _ = bbox(comp)
    hit = _GLIDER_PHASES.get(shift(comp, -x0, -y0))
    return (hit[0], hit[1], x0, y0) if hit else None


def glider(direction, x=0, y=0, phase=0):
    """A glider heading `direction`, in the given phase, bbox top-left at (x, y)."""
    for shape, (d, p) in _GLIDER_PHASES.items():
        if d == direction and p == phase:
            return shift(shape, x, y)
    raise ValueError(direction)
