# -*- coding: utf-8 -*-
# dice_lab_full.py —— Teacher reference implementation and live demonstration.
# Usage:
#   python dice_lab_full.py              → run all three dice presets
#   python dice_lab_full.py loaded 30    → run the loaded die for 30 rolls (small-sample demonstration)
import random
import sys

# Force UTF-8 only when output is redirected; keep terminal encoding otherwise.
if not sys.stdout.isatty():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

FACES = [1, 2, 3, 4, 5, 6]
TOL = 0.40

PRESETS = {
    "fair":   [1, 1, 1, 1, 1, 1],        # fair
    "loaded": [1, 1, 1, 1, 1, 5],        # face 6 weighted 5
    "rare":   [1, 1, 1, 0.35, 1, 1],     # face 4 weighted 0.35 (short bar)
}


def simulate(weights, n):
    """Roll n times and return counts for faces 1 through 6."""
    counts = [0] * 7
    for _ in range(n):
        face = random.choices(FACES, weights=weights)[0]
        counts[face] += 1
    return counts


def draw(counts, n):
    """Draw bars using block characters."""
    unit = max(1, n // 120)
    print("Face   Count   Bar")
    for f in FACES:
        print(f"{f:2d}   {counts[f]:5d}   {'█' * (counts[f] // unit)}")


def judge(counts, n, tol=TOL):
    """Flag faces whose deviation from expected exceeds tol; return high and low faces."""
    expect = n / 6
    too_high = [f for f in FACES if counts[f] - expect > expect * tol]
    too_low = [f for f in FACES if expect - counts[f] > expect * tol]
    return too_high, too_low, expect


def report(name, weights, n):
    print(f"\n===== {name}：weights {weights}, rolls {n} =====")
    counts = simulate(weights, n)
    draw(counts, n)
    too_high, too_low, expect = judge(counts, n)
    print(f"A fair die would produce about {expect:.0f} per face")
    if too_high or too_low:
        print("Verdict: loaded die")
        if too_high:
            print("    High faces:", too_high)
        if too_low:
            print("    Low faces:", too_low)
    else:
        print("Verdict: looks fair")


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        mode = sys.argv[1]
        n = int(sys.argv[2]) if len(sys.argv) >= 3 else 300
        report(mode, PRESETS[mode], n)
    else:
        for mode, weights in PRESETS.items():
            report(mode, weights, 300)
