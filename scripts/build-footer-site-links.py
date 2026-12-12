#!/usr/bin/env python3
"""Put the US-by-state and local-tax links in the footer's "The site" column.

The footer is static markup repeated in every page, so a hand edit to one page
does not survive a rebuild of that page. This script is idempotent: run it and
every page it touches either already has the two links or gets them, in the
same place, after "All calculators".

  python3 scripts/build-footer-site-links.py           # the home page
  python3 scripts/build-footer-site-links.py --all     # every page with the footer
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io/"
HEAD = '<h3>The site</h3>'
ANCHOR = '<a href="' + BASE + 'calculators/all/">'
LINKS = ('<a href="' + BASE + 'us/states/">US by state</a> '
         '<a href="' + BASE + 'local-tax/">Local tax</a> ')


def patch(html):
    """Return (html, changed). Idempotent."""
    start = html.find(HEAD)
    if start < 0:
        return html, False
    end = html.find('</div>', start)
    if end < 0:
        return html, False
    block = html[start:end]
    if BASE + 'us/states/' in block and BASE + 'local-tax/' in block:
        return html, False
    at = block.find('</a>', block.find(ANCHOR))
    if at < 0:
        return html, False
    at += len('</a> ')
    block = block[:at] + LINKS + block[at:]
    return html[:start] + block + html[end:], True


def main(argv):
    every = '--all' in argv
    paths = sorted(glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True))
    if not every:
        paths = [os.path.join(ROOT, 'index.html')]
    touched = 0
    for p in paths:
        try:
            html = io.open(p, encoding='utf-8').read()
        except OSError:
            continue
        new, changed = patch(html)
        if changed:
            io.open(p, 'w', encoding='utf-8').write(new)
            touched += 1
    print('footer links written on %d page(s) of %d' % (touched, len(paths)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
