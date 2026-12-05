# -*- coding: utf-8 -*-
# make_mystery.py - Generate four mystery-record CSV files (reproducible, fixed seeds)
# Prepare classroom materials and demonstrate reproducibility.
import csv
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data")
os.makedirs(OUT, exist_ok=True)

# (filename, six face weights, rolls, random seed, description)
CASES = [
    ("mystery_A.csv", [1, 1, 1, 1, 1, 1],            300, 2026, "Fair die"),
    ("mystery_B.csv", [1, 1, 1, 1, 1, 5],            300, 7,    "Face 6 weighted 5 (high)"),
    ("mystery_C.csv", [1, 1, 1, 0.35, 1, 1],         300, 11,   "Face 4 weighted 0.35 (low)"),
    ("mystery_D.csv", [1, 1, 1, 1, 1, 1],            60,  3,    "Fair die, only 60 rolls (small-sample demo)"),
]


def write_csv(path, rolls):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["face"])
        for r in rolls:
            w.writerow([r])


if __name__ == "__main__":
    for name, weights, n, seed, note in CASES:
        rng = random.Random(seed)                       # fixed seed -> identical output each time
        rolls = rng.choices([1, 2, 3, 4, 5, 6], weights=weights, k=n)
        write_csv(os.path.join(OUT, name), rolls)
        counts = [rolls.count(i) for i in range(1, 7)]
        expect = n / 6
        gaps = [c - expect for c in counts]
        flag = [i + 1 for i, g in enumerate(gaps) if abs(g) > expect * 0.30]
        print(f"{name}  n={n:3d}  {note}")
        print(f"  counts = {counts}")
        print(f"  expected = {expect:.0f}   faces beyond 30% tolerance = {flag if flag else 'none'}")

