#!/usr/bin/env python3
"""Put a small icon on every menu row, not just the countries.

Run from the repository root:  python3 scripts/build-nav-icons.py

Line icons in currentColor, 18px, drawn inline so nothing is fetched and they
follow the theme. Re-running changes nothing.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

S = ('<svg class="navsec-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
     'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>')

ICONS = {
    BASE + "/calculators/all/": S % '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M8 15h4"/>',
    BASE + "/calculators/salary/": S % '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h.01M18 12h.01"/>',
    BASE + "/calculators/taxes/": S % '<path d="M19 5L5 19"/><circle cx="7.5" cy="7.5" r="2.5"/><circle cx="16.5" cy="16.5" r="2.5"/>',
    BASE + "/calculators/hours-dates-time/": S % '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    BASE + "/calculators/loans-mortgage/": S % '<path d="M3 11l9-7 9 7"/><path d="M5 10v9h14v-9"/><path d="M10 19v-5h4v5"/>',
    BASE + "/calculators/retirement-benefits/": S % '<path d="M12 21c4 0 6-2.4 6-5.5 0-3.6-3.6-5-6-9.5-2.4 4.5-6 5.9-6 9.5C6 18.6 8 21 12 21z"/>',
    BASE + "/calculators/interest-savings/": S % '<path d="M3 17l5-5 3 3 7-8"/><path d="M14 7h5v5"/>',
    BASE + "/calculators/fees-platform-costs/": S % '<path d="M6 3h9l3 3v15H6z"/><path d="M9 9h6M9 13h6M9 17h4"/>',
    BASE + "/calculators/health-pregnancy/": S % '<path d="M12 20s-7-4.4-7-9a4 4 0 017-2.6A4 4 0 0119 11c0 4.6-7 9-7 9z"/>',
    BASE + "/countries/": S % '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
}

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if 'class="nav"' not in h:
        continue
    new = h
    for href, icon in ICONS.items():
        pattern = r'(<a href="%s"[^>]*>)(?!<svg class="navsec-ico")' % re.escape(href)
        new = re.sub(pattern, lambda m: m.group(1) + icon, new)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1
print("pages with section icons:", touched)
