# -*- coding: utf-8 -*-
# verify.py —— Teacher check: verify all programs and data before delivery.
import os
import subprocess
import sys

PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STU = os.path.join(ROOT, "student")

JOBS = [
    ("[1] Student dice_lab.py (fair die)", [PY, os.path.join(STU, "dice_lab.py")], STU),
    ("[2] Teacher version: three presets", [PY, os.path.join(HERE, "dice_lab_full.py")], HERE),
    ("[3] Small-sample check: loaded die, 30 rolls", [PY, os.path.join(HERE, "dice_lab_full.py"), "loaded", "30"], HERE),
]

for name, cmd, cwd in JOBS:
    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip() or r.stderr.strip())

print("\n" + "=" * 60)
print("[4] Student dice_detective.py judges four mystery records")
print("=" * 60)
for f in ["mystery_A.csv", "mystery_B.csv", "mystery_C.csv", "mystery_D.csv"]:
    src = os.path.join(STU, "dice_detective.py")
    with open(src, encoding="utf-8") as fh:
        code = fh.read().replace('FILE = "mystery_A.csv"', f'FILE = "{f}"')
    tmp = os.path.join(STU, "_tmp_run.py")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(code)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([PY, tmp], cwd=STU, env=env, capture_output=True, text=True, encoding="utf-8")
    print("\n---", f, "---")
    print(r.stdout.strip() or r.stderr.strip())
    os.remove(tmp)
