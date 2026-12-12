#!/usr/bin/env python3
"""One calculator count, written everywhere by the build.

Run from the repository root:  python3 scripts/fix-counter.py

The manifest in data/calculators.json is the only source. Every page carries the
same number in "All N calculators"; pages built by hand had drifted to 243, 249
and 251 while the manifest said 252. Re-running changes nothing.
"""
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r'All \d+ calculators')


def total():
    data = json.load(io.open(os.path.join(ROOT, 'data/calculators.json'), encoding='utf-8'))
    if isinstance(data, dict):
        if 'total' in data:
            return int(data['total'])
        if 'calculators' in data:
            return len(data['calculators'])
    return len(data)


def main():
    n = total()
    changed = 0
    for path in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        with io.open(path, encoding='utf-8') as fh:
            html = fh.read()
        new = PAT.sub('All %d calculators' % n, html)
        if new != html:
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(new)
            changed += 1
    print('calculator count %d written on %d pages' % (n, changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
