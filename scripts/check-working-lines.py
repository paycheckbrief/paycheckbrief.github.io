#!/usr/bin/env python3
"""Check that a page's own working arithmetic arrives at the figure it prints.

Reads the prose of every page and tests the arithmetic patterns a working
line uses:

  1. "$A plus R% of the $B above/over $C"  -> A + R% * B must be a figure that
     appears in the same paragraph (within $2), and B must equal the salary
     named in the paragraph minus C when a salary is named.
  2. "$A minus $B leaves $C"               -> A - B == C (within $1).
  3. "R% of $X is $Y"                      -> R/100 * X == Y (within $1).

Anything that does not close is printed as a problem. Exit status 1 when
there are problems, so it can gate a build.
"""
import io
import re
import sys
import glob
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

spec = importlib.util.spec_from_file_location(
    'cw', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check-writing-style.py'))
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

NUM = r'\$([0-9][0-9,]*(?:\.[0-9]+)?)'
PCT = r'([0-9]+(?:\.[0-9]+)?)%'
TOL = 2.0


def val(s):
    return float(s.replace(',', ''))


def figures(text):
    return [val(m) for m in re.findall(NUM, text)]


def close(a, b, tol=TOL):
    return abs(a - b) <= tol


def check_paragraph(par):
    """Return a list of problem strings for one paragraph."""
    out = []

    # 1. base plus rate of the excess
    for m in re.finditer(NUM + r'\s*plus\s*' + PCT + r'\s*of\s+the\s+' + NUM +
                         r'\s*(?:above|over)\s+' + NUM, par):
        base, rate, excess, threshold = val(m.group(1)), float(m.group(2)), val(m.group(3)), val(m.group(4))
        total = base + rate / 100.0 * excess
        nearby = figures(par)
        if not any(close(total, f) for f in nearby):
            out.append('base+rate of the excess: %s plus %s%% of %s = %.2f, not a figure in the paragraph'
                       % (m.group(1), m.group(2), m.group(3), total))
        # the excess should be a salary named in the paragraph minus the threshold
        salaries = [f for f in nearby if f >= threshold and f != excess and f != base]
        if salaries:
            sal = min(salaries, key=lambda s: abs((s - threshold) - excess))
            if not close(sal - threshold, excess) and sal - threshold > 0:
                out.append('base+rate of the excess: %s minus %s is %s, not %s'
                           % (('{:,.0f}'.format(sal)), m.group(4), '{:,.0f}'.format(sal - threshold), m.group(3)))

    # 2. minus ... leaves ...
    for m in re.finditer(NUM + r'\s*minus\s*' + NUM + r'\s*leaves\s*' + NUM, par):
        a, b, c = val(m.group(1)), val(m.group(2)), val(m.group(3))
        if not close(a - b, c, 1.0):
            out.append('minus: %s minus %s is %.2f, not %s' % (m.group(1), m.group(2), a - b, m.group(3)))

    # 3. rate of an amount is a figure
    for m in re.finditer(PCT + r'\s*of\s+' + NUM + r'\s+is\s+' + NUM, par):
        rate, x, y = float(m.group(1)), val(m.group(2)), val(m.group(3))
        if not close(rate / 100.0 * x, y, 1.0):
            out.append('rate: %s%% of %s is %.2f, not %s' % (m.group(1), m.group(2), rate / 100.0 * x, m.group(3)))

    return out


def main(argv):
    paths = argv[1:] or sorted(glob.glob('**/index.html', recursive=True))
    problems = 0
    pages = 0
    for p in paths:
        if '/at/' in p or '/be/' in p or '/de/' in p or '/ch/' in p:
            continue
        try:
            html = io.open(p, encoding='utf-8').read()
        except OSError:
            continue
        pages += 1
        for par in cw.prose_from_html(html):
            par = re.sub(r'\s+', ' ', par).strip()
            if ' plus ' not in par and ' minus ' not in par and '% of ' not in par:
                continue
            for prob in check_paragraph(par):
                problems += 1
                print('%s: %s' % (p, prob))
    print('%d pages, %d problems' % (pages, problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
