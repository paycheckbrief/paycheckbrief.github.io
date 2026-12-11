#!/usr/bin/env python3
"""Delete the per-article methodology block (rule 11 of the writing study).

Each page keeps one sources block; the explanation of how the numbers are made
belongs in one place, not repeated at the foot of 45 pages. Correction notes are
kept: they are the page's own record, not boilerplate.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H2 = re.compile(r'[ \t]*<h2[^>]*>\s*How the numbers on this page are calculated\s*</h2>\s*', re.I)
METH = re.compile(r'[ \t]*<p[^>]*>\s*<strong>\s*Methodology\.\s*</strong>.*?</p>\s*', re.S)
EVERY = re.compile(r'[ \t]*<p[^>]*>\s*Every figure and rule here has a source named in Sources.*?</p>\s*', re.S)
REVIEWED = re.compile(r'[ \t]*<p class="reviewed">\s*Reviewed\b.*?</p>\s*', re.S)


def main(fix):
    pages = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        s = io.open(p, encoding='utf-8').read()
        new = METH.sub('', EVERY.sub('', REVIEWED.sub('', H2.sub('', s))))
        if new != s:
            pages += 1
            if fix:
                io.open(p, 'w', encoding='utf-8').write(new)
    print('pages with a methodology block removed: %d%s' % (pages, '' if fix else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
