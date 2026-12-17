"""Do bigger pitch gaps rescue the densest static layouts?"""
import multiplier
from multiplier import check, max_load

CASES = [(126, 126), (127, 127), (255, 255), (63, 255), (254, 255), (85, 170)]

for G in (8, 12, 16, 24):
    multiplier.pitch_for = lambda a, b, s, G=G: max(10, (max_load(a, b) - 1) * s + G)
    out = []
    for a, b in CASES:
        ok, v, car, g = check(a, b, 14)
        out.append(f"{a}x{b}:{'OK' if ok and v == a * b else f'FAIL v={v} g={g}'}")
    print(f"G={G} S=14:", " ".join(out), flush=True)
