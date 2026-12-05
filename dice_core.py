# -*- coding: utf-8 -*-
"""dice_core.py —— Shared engine for Dice Detective (single implementation)

Design principles:
1. Sampling and judging live here; both CLI and GUI use this implementation.
2. Standard library only; works offline.
3. Functions stay short enough to teach directly.

student/dice_lab.py is a flattened teaching copy of this logic with the same eight-line flow,
expanded into a single script students can read from top to bottom.
"""
import csv
import os
import random

FACES = (1, 2, 3, 4, 5, 6)
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")


def expected(n):
    """Expected count for each face on a fair die."""
    return n / 6.0


def simulate(weights, n, rng=None):
    """Roll n times by weight and return counts[0..5] for faces 1..6."""
    rng = rng or random
    total = sum(weights)
    counts = [0] * 6
    for _ in range(n):
        r = rng.random() * total
        acc = 0.0
        for i, w in enumerate(weights):
            acc += w
            if r < acc:
                counts[i] += 1
                break
    return counts


def judge(counts, n, tol):
    """Judge by tolerance and return (face, count, gap, relative gap, flagged)."""
    e = expected(n)
    out = []
    for i, c in enumerate(counts):
        gap = c - e
        rel = gap / e if e else 0.0
        out.append((i + 1, c, gap, rel, abs(rel) > tol))
    return out


def load_rolls(path):
    """Read a CSV (first column is face) and return face values."""
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))[1:]
    return [int(r[0]) for r in rows if r and r[0].strip()]


def counts_of(rolls):
    counts = [0] * 6
    for v in rolls:
        if 1 <= v <= 6:
            counts[v - 1] += 1
    return counts


def read_case(name, fallback_counts=None, fallback_n=300):
    """Read CSV data first; use built-in fallback values if unavailable."""
    path = os.path.join(DATA_DIR, name)
    try:
        rolls = load_rolls(path)
        return counts_of(rolls), len(rolls), True
    except (FileNotFoundError, ValueError, IndexError):
        return list(fallback_counts or [0] * 6), fallback_n, False
