#!/usr/bin/env python3
"""Give every page the header-search wiring.

Run after build-mobile-search.py:  python3 scripts/build-header-search.py

The header boxes were plain forms to /search/, so on a page that already had a
live filter, typing in them did nothing at all. One script reads whichever live
filter the page has and mirrors the typing into it.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = '<script src="/assets/header-search.js?v=0" defer></script>'
NAV = '<script src="/assets/nav-toggle.js?v=0" defer></script>'
NUM = '<script src="/assets/num-input.js?v=0" defer></script>'

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    if "/scripts/" in p:
        continue
    h = io.open(p, encoding="utf-8").read()
    if 'action="/search/"' not in h:
        continue
    new = re.sub(r'<script src="/assets/header-search\.js[^"]*" defer></script>', TAG, h)
    new = re.sub(r'<script src="/assets/nav-toggle\.js[^"]*" defer></script>', NAV, new)
    if TAG not in new:
        new = new.replace("</body>", "  " + TAG + "\n</body>", 1)
    if NAV not in new:
        new = new.replace("</body>", "  " + NAV + "\n</body>", 1)
    new = re.sub(r'<script src="/assets/num-input\.js[^"]*" defer></script>', NUM, new)
    if NUM not in new and 'type="number"' in new:
        new = new.replace("</body>", "  " + NUM + "\n</body>", 1)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1
print("header search wired on %d pages" % touched)
