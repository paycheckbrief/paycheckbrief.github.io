#!/usr/bin/env python3
"""Search on a phone: one tap from any page, and a field at the top of the menu.

Run from the repository root:  python3 scripts/build-mobile-search.py

Above 1100px the header carries the search box. Below it, the header now
carries a search button that opens /search/ (where the field is focused), and
the MENU panel opens with a search field as its first item. No JavaScript, no
second layout.

Re-running changes nothing.
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
BTN = ('<a class="msearchbtn" href="/search/" aria-label="Search Paycheck Brief" title="Search">'
       '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
       'stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/>'
       '<path d="M20 20l-3.6-3.6"/></svg></a>')
TOTAL = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))["total"]
ROW = ('<form class="msearchrow" action="/search/" method="get" role="search">'
       '<input type="search" name="q" aria-label="Search the site" placeholder="Search %d calculators and guides">'
       '<button type="submit">Search</button></form>' % TOTAL)

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if 'class="masthead"' not in h or 'msearchbtn' in h:
        continue
    new = h
    # the button sits just before the menu label, so brand and menu keep their places
    if '<label class="navbtn"' in new:
        new = new.replace('<label class="navbtn"', BTN + '\n    <label class="navbtn"', 1)
    # the field is the first thing in the menu panel
    new = re.sub(r'(<nav class="nav"[^>]*>)', r'\1\n      ' + ROW.replace('\\', '\\\\'), new, count=1)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1

print("pages with a phone search: %d" % touched)
