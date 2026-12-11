#!/usr/bin/env python3
"""Put the expat hub in the menu, where a reader looks for it.

Run from the repository root:  python3 scripts/build-nav-expats.py

The hub was built and linked from /countries/ and /germany/, but not from the
header menu, so a reader who went MENU then All countries could not find it.
It now sits in that dropdown on every page, next to All countries. Re-running
changes nothing.
"""
import glob
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
HREF = BASE + "/expats/"
ITEM = '<li><a href="%s">Working in Europe</a></li>' % HREF
ANCHOR = '<li><a href="%s/countries/">All countries</a></li>' % BASE

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if ANCHOR not in h or ITEM in h:
        continue
    io.open(p, "w", encoding="utf-8").write(h.replace(ANCHOR, ITEM + ANCHOR, 1))
    touched += 1
print("headers changed:", touched)
