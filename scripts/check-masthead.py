#!/usr/bin/env python3
"""Fail if a page is missing the site header, the top menu or the search box.

Run from the repository root:  python3 scripts/check-masthead.py

Five New Zealand pages once went live with no header and no menu, and every
check on the site passed, because nothing looked for them. This one does. A page
without the header and the menu is not a page of this site: the reader cannot
reach anything else from it.

The check is on the markup every page shares, so it runs on index.html files
only, and it names the page and what it is missing.
"""
import glob
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NEEDED = [
    ('header', '<header class="masthead">'),
    ('menu', '<nav class="nav" aria-label="Sections">'),
    ('search', 'action="/search/"'),
    ('brand', 'class="brand"'),
]


def main():
    problems = []
    pages = 0
    for path in sorted(glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True)):
        if os.sep + 'scripts' + os.sep in path:
            continue
        pages += 1
        with io.open(path, encoding='utf-8') as fh:
            html = fh.read()
        rel = os.path.relpath(path, ROOT)
        missing = [name for name, needle in NEEDED if needle not in html]
        if missing:
            problems.append('%s: no %s' % (rel, ', '.join(missing)))
    if problems:
        print('pages with no header or menu: %d of %d' % (len(problems), pages))
        for line in problems[:40]:
            print('  ' + line)
        if len(problems) > 40:
            print('  ... and %d more' % (len(problems) - 40))
        return 1
    print('every page carries the header, the menu and the search box: %d pages' % pages)
    return 0


if __name__ == '__main__':
    sys.exit(main())
