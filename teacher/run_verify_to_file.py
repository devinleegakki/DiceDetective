# -*- coding: utf-8 -*-
# run_verify_to_file.py —— Write verification output as UTF-8 for easy archiving.
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
buf = io.StringIO()
old = sys.stdout
sys.stdout = buf
try:
    exec(open(os.path.join(HERE, "verify.py"), encoding="utf-8").read(), {"__name__": "__main__", "__file__": os.path.join(HERE, "verify.py")})
finally:
    sys.stdout = old
out = os.path.join(HERE, "..", "_verify_result.txt")
with open(out, "w", encoding="utf-8") as f:
    f.write(buf.getvalue())
print("written:", os.path.abspath(out))
