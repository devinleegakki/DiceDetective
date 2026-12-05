# -*- coding: utf-8 -*-
"""false_alarm_curve.py —— False-alarm rate for a fair die at different roll counts under the 40% rule.

Purpose:
1. Answer why the 40% threshold was chosen: it controls false alarms.
2. Provide measured data for evidence-size vs false-alarm charts.

Run:
    python teacher/false_alarm_curve.py
    python teacher/false_alarm_curve.py --trials 800      # run more trials for a steadier estimate
"""
import argparse
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import dice_core as core  # noqa: E402

FAIR = [1, 1, 1, 1, 1, 1]


def false_alarm_rate(n, tol, trials, rng):
    hit = 0
    for _ in range(trials):
        counts = core.simulate(FAIR, n, rng=rng)
        if any(row[4] for row in core.judge(counts, n, tol)):
            hit += 1
    return hit / trials


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=400)
    ap.add_argument("--tol", type=float, default=0.40)
    args = ap.parse_args()

    rng = random.Random(7)          # fixed seed; results are reproducible
    print("Rate at which a fair die is flagged by the rule (over %d%% deviation)" % round(args.tol * 100))
    print("(%d trials per cell, fixed random seed)\n" % args.trials)
    print("%8s %12s  %s" % ("Rolls", "False alarm rate", "Bar"))
    for n in (30, 60, 120, 300, 600):
        rate = false_alarm_rate(n, args.tol, args.trials, rng)
        bar = "\u2588" * int(round(rate * 40))
        print("%8d %11.1f%%  %s" % (n, rate * 100, bar))
    print("\nAt 60 rolls, a fair die is falsely flagged about half the time;")
    print("      at 300 rolls, the rate drops below 1%. The evidence changed, not the rule.")


if __name__ == "__main__":
    main()
