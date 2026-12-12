#!/usr/bin/env python3
"""Fail the build when a page with a figure has no read date and is not listed.

Run from the repository root:  python3 scripts/check-read-dates.py

The rule from 12 December 2026: a page that states a figure names the document
behind it and the date that document was read. Pages written before the rule
are listed in REVIEW-LIST.md as pending and are reviewed in batches; anything
else - a new page, or a page that has just been edited - has to carry the date
before it can ship. A page that is neither verified nor listed fails here.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READ = re.compile(r'Read \d{1,2} [A-Za-z]+ 20\d\d')
LISTED = re.compile(r'^\| [^|]+ \| [^|]+ \| (\S+/index\.html|index\.html) \|$', re.M)


def listed():
    path = os.path.join(ROOT, 'REVIEW-LIST.md')
    if not os.path.isfile(path):
        return set()
    return set(LISTED.findall(io.open(path, encoding='utf-8').read()))


def main():
    allow = listed()
    problems = []
    checked = 0
    for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(path, encoding='utf-8').read()
        if not ('class="sources"' in html or '<h2>Sources' in html or '<h2>Quellen' in html):
            continue
        checked += 1
        if READ.search(re.sub(r'<[^>]+>', ' ', html)):
            continue
        if rel in allow:
            continue
        problems.append(rel)
    print('read dates: %d pages with sources, %d listed as pending, %d missing a date'
          % (checked, len(allow), len(problems)))
    for p in problems[:25]:
        print('  NO DATE', p)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    raise SystemExit(main())
