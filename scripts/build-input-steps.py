#!/usr/bin/env python3
"""No money field may reject a normal amount.

A step of 1000 on a salary input means the browser refuses 7900. Any step above
1 becomes step="any"; the arrow keys still move by a sensible amount through the
inputmode, and every value a person types is accepted.
"""
import glob, io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
changed = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    new = re.sub(r'step="(?:[0-9]{2,}|0\.[0-9]+)"', 'step="any"', h)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        changed += 1
print("input steps loosened on %d pages" % changed)
