#!/usr/bin/env python3
"""Mechanical pattern fixes from the writing study.

Removes the "Quick answer:" label and leaves the answer as the first sentence of
the page, which is what the study asks for: the answer is the opening, not a
labelled box.

  python3 scripts/fix-prose-patterns.py          dry run
  python3 scripts/fix-prose-patterns.py --fix    rewrite the pages
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUICK = re.compile(r'(<div class="answer">\s*<p>)\s*<strong>\s*Quick answer:\s*</strong>\s*', re.I)


def main(fix):
    changed = []
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        html = io.open(p, encoding='utf-8').read()
        if 'Quick answer' not in html:
            continue
        new, n = QUICK.subn(lambda m: m.group(1), html)
        if n and fix:
            io.open(p, 'w', encoding='utf-8').write(new)
        if n:
            changed.append(rel)
    print('pages with a "Quick answer:" label: %d%s' % (len(changed), '' if fix else ' (dry run)'))
    for rel in changed[:10]:
        print('  ' + rel)
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
