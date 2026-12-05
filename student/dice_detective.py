# -*- coding: utf-8 -*-
# dice_detective.py —— for students：Read a mystery record and identify the die
import csv
import os
import sys

# Force UTF-8 only when output is redirected; keep terminal encoding otherwise.
if not sys.stdout.isatty():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

FILE = "mystery_D.csv"        # ← replace with your assigned file, including .csv

# Locate the data file automatically (students can ignore these lines).
here = os.path.dirname(os.path.abspath(__file__))
for p in (FILE, os.path.join(here, FILE),
          os.path.join(here, "..", "data", FILE),
          os.path.join(here, "data", FILE)):
    if os.path.exists(p):
        FILE = p
        break
else:
    print("File not found:", FILE)
    print("Check the filename or place the .csv beside this script.")
    sys.exit()

with open(FILE, encoding="utf-8-sig") as f:
    rows = list(csv.reader(f))[1:]        # first row is the header

rolls = [int(r[0]) for r in rows if r and r[0].strip()]
counts = [0] * 7
for v in rolls:
    counts[v] += 1

total = len(rolls)
expect = total / 6

print(f"{total} rolls. A fair die produces about {expect:.0f} rolls")
print("Face   Count   Gap from expected")
for f in range(1, 7):
    print(f"{f:2d}   {counts[f]:5d}   {counts[f] - expect:+6.1f}")

high = counts.index(max(counts[1:]), 1)
print(f"\nMost common face：{high}（{counts[high]} rolls）")

TOL = 0.40
too_high = [f for f in range(1, 7) if counts[f] - expect > expect * TOL]
too_low = [f for f in range(1, 7) if expect - counts[f] > expect * TOL]

if too_high or too_low:
    print("Verdict: likely a loaded die")
    if too_high:
        print("    High faces:", too_high)
    if too_low:
        print("    Low faces:", too_low)
else:
    print("Verdict: looks like a fair die")
