# -*- coding: utf-8 -*-
# tolerance_test.py —— Teacher experiment: compare tolerance and false-alarm rates.
import random

FACES = [1, 2, 3, 4, 5, 6]
TRIALS = 400


def flag_rate(weights, n, tol):
    """Run TRIALS trials and measure the loaded-die verdict rate."""
    hit = 0
    for _ in range(TRIALS):
        counts = [0] * 7
        for _ in range(n):
            counts[random.choices(FACES, weights=weights)[0]] += 1
        expect = n / 6
        if any(abs(counts[f] - expect) > expect * tol for f in FACES):
            hit += 1
    return hit / TRIALS


CASES = [
    ("Fair die", [1, 1, 1, 1, 1, 1]),
    ("Face 6 weighted 5 (loaded)", [1, 1, 1, 1, 1, 5]),
    ("Face 4 weighted 0.35 (rare)", [1, 1, 1, 0.35, 1, 1]),
]

print("Each cell is the loaded verdict rate (ideal: near 0% for fair, near 100% for loaded).\n")
print(f"{'Scenario':<22}{'N=300 / 30%':>14}{'N=300 / 40%':>14}{'N=60 / 40%':>13}")
for name, w in CASES:
    r30 = flag_rate(w, 300, 0.30)
    r40 = flag_rate(w, 300, 0.40)
    r60 = flag_rate(w, 60, 0.40)
    print(f"{name:<22}{r30:>13.1%}{r40:>14.1%}{r60:>13.1%}")
