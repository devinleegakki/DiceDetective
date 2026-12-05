# -*- coding: utf-8 -*-
# dice_lab.py —— Dice Lab (student starter)
# Rule: edit only the numbers in the editable sections.
import sys
import random

# Force UTF-8 only when output is redirected;
# Keep the terminal encoding in VS Code, Thonny, or cmd.
if not sys.stdout.isatty():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ===== EDITABLE 1: die weights (six weights for faces 1-6)=====
WEIGHTS = [1, 1, 1, 1, 1, 1]      # Fair die; change one 1 to 5 and try it

# ===== EDITABLE 2：Number of rolls =====
N = 300

# ===== EDITABLE 3：Judging tolerance =====
TOL = 0.40                        # A deviation over 40% is suspicious (try changing this to 0.30)
# ==========================================================

counts = [0] * 7
for _ in range(N):
    face = random.choices([1, 2, 3, 4, 5, 6], weights=WEIGHTS)[0]
    counts[face] += 1

unit = max(1, N // 120)           # Scale bar length to the number of rolls
print("Face   Count   Bar")
for f in range(1, 7):
    print(f"{f:2d}   {counts[f]:5d}   {'█' * (counts[f] // unit)}")

expect = N / 6
print(f"\nA fair die produces about {expect:.0f} rolls")

too_high = []      # Faces far above expected
too_low = []       # Faces far below expected
for f in range(1, 7):
    if counts[f] - expect > expect * TOL:
        too_high.append(f)
    if expect - counts[f] > expect * TOL:
        too_low.append(f)

if too_high or too_low:
    print("Verdict: loaded die")
    if too_high:
        print("    High faces:", too_high)
    if too_low:
        print("    Low faces:", too_low)
else:
    print("Verdict: looks fair")
