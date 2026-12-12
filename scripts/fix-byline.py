#!/usr/bin/env python3
"""Take the reading time out of the byline.

Run from the repository root:  python3 scripts/fix-byline.py

The writing study settled the byline: the writer, the date in words, and the
document the page was checked against. Nothing else. A reading time in the
byline ("8 min read", "8 min de lecture", "6 Min. Lesezeit", "6 min lezen") is
the one part of the old template that survived on 128 pages, and it is the
first thing a reader sees above the headline paragraph.

The reading time on a card in a list ("9 min read" next to an article link) is
left alone: that is a listing, not a byline.

Re-running changes nothing.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BYLINE = re.compile(r'<(div|p) class="byline">.*?</\1>', re.S)
# " · 8 min de lecture", " · 8 min read", " · 6 Min. Lesezeit", " · 6 min lezen"
SEP_TIME = re.compile(r'\s*(?:&middot;|&middot|\u00b7|&bull;|\|)\s*\d+\s*'
                      r'(?:min(?:uten)?\.?\s*(?:de\s+lecture|lezen|read|Lesezeit)|'
                      r'Min\.\s*Lesezeit|min\.?\s*de\s+lecture)',
                      re.I)
# the same thing as its own <span> in the Austrian template
SPAN_TIME = re.compile(r'\s*<span>\d+\s*(?:Min\.\s*Lesezeit|min\s+read|min\s+de\s+lecture|min\s+lezen)</span>',
                       re.I)


def clean(match):
    block = match.group(0)
    out = SPAN_TIME.sub('', block)
    out = SEP_TIME.sub('', out)
    return out


def main():
    changed = 0
    for path in sorted(glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True)):
        if os.sep + 'scripts' + os.sep in path:
            continue
        with io.open(path, encoding='utf-8') as fh:
            html = fh.read()
        new = BYLINE.sub(clean, html)
        if new != html:
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(new)
            changed += 1
    print('bylines with the reading time taken out: %d' % changed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
