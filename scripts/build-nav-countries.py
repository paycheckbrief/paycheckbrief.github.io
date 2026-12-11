#!/usr/bin/env python3
"""Give the country menu a flag on every row, and the expat hub its own icon.

Run from the repository root:  python3 scripts/build-nav-countries.py

The dropdown listed twenty countries as plain text. Flags are the site's own
SVG files, never emoji: Android does not draw regional-indicator emoji, so an
emoji flag shows two letters on the device most readers use. The expat hub is a
different kind of thing from a country, so it gets an icon and its own row above
the list rather than sitting between two countries.

Re-running changes nothing.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

COUNTRIES = [("de", "Germany"), ("at", "Austria"), ("nl", "Netherlands"), ("lu", "Luxembourg"),
             ("ie", "Ireland"), ("ch", "Switzerland"), ("uk", "United Kingdom"), ("be", "Belgium"),
             ("fr", "France"), ("es", "Spain"), ("it", "Italy"), ("pl", "Poland"),
             ("sv", "Sweden"), ("dk", "Denmark"), ("no", "Norway"), ("fi", "Finland"),
             ("pt", "Portugal"), ("us", "United States"), ("ca", "Canada"), ("au", "Australia")]
FLAG = {"uk": "gb", "sv": "se"}
# Canada and Australia live at their own paths, not under a two-letter folder
PATH = {"ca": "/canada-paycheck-calculator/", "au": "/australia-paycheck-calculator/"}

GLOBE = ('<svg class="navicon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
         'stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/>'
         '<path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>')

rows = ['<li><a class="navrow navrow-expats" href="%s/expats/">%s<span>Working in Europe</span></a></li>' % (BASE, GLOBE)]
for slug, name in COUNTRIES:
    code = FLAG.get(slug, slug)
    href = BASE + PATH.get(slug, "/%s/" % slug)
    rows.append('<li><a class="navrow" href="%s"><img class="navflag" src="/assets/flags/%s.svg" alt="" '
                'width="18" height="13" loading="lazy" decoding="async"><span>%s</span></a></li>' % (href, code, name))
rows.append('<li><a class="navrow navrow-all" href="%s/countries/">All countries</a></li>' % BASE)
BLOCK = "\n      " + "\n      ".join(rows) + "\n      "

LABEL = '<li class="navlbl">Paycheck calculators</li>'
# everything from the label to the end of the country list, in one go
PATTERN = re.compile(r'<li class="navlbl">Paycheck calculators</li>.*?(?=</ul></div>)', re.S)

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if 'class="navsub"' not in h:
        continue
    new = PATTERN.sub(LABEL + BLOCK.rstrip(), h, count=1)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1
print("headers changed:", touched)
