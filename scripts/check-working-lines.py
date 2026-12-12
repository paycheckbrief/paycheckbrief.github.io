#!/usr/bin/env python3
"""Check that a page's own working arithmetic arrives at the figure it prints.

This is the check that would have caught the Hawaii line ("$2,539 plus 7.60%
of the $2,856 above $48,000", which reaches 2,756 while the page printed
3,364).

Two patterns are tested, each inside a single sentence:

  1. "$A plus R% of the $B above/over $C" or "$A plus R% of $B"
     -> A + R% * B must be a figure that appears in the same paragraph
        (within $2). The paragraph is the pool because a working sentence
        often ends on "is $2,124" a sentence later.
  2. "R% of $X is $Y" (not preceded by "$A plus")
     -> R/100 * X == Y (within $1).

Anything that does not close is printed as a problem. Exit status 1 when
there are problems.
"""
import io
import os
import re
import sys
import glob
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('cw', os.path.join(HERE, 'check-writing-style.py'))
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


BASE_RATE = re.compile(
    NUM + r'\s*plus\s*' + PCT + r'\s*of\s+(?:the\s+)?' + NUM +
    r'(?:\s*(?:above|over)\s*' + NUM + r')?')
RATE_OF = re.compile(PCT + r'\s*of\s+' + NUM + r'\s+is\s+' + NUM)


def check(sentence, pool):
    out = []

    for m in BASE_RATE.finditer(sentence):
        base, rate = val(m.group(1)), float(m.group(2))
        amount = val(m.group(3))
        total = base + rate / 100.0 * amount
        if not any(close(total, f) for f in pool):
            out.append('base plus rate: %s plus %s%% of %s = %.2f, which is not a figure in the paragraph'
                       % (m.group(1), m.group(2), m.group(3), total))

    for m in RATE_OF.finditer(sentence):
        if re.search(NUM + r'\s*plus\s*$', sentence[:m.start()]):
            continue
        rate, x, y = float(m.group(1)), val(m.group(2)), val(m.group(3))
        if not close(rate / 100.0 * x, y, 1.0):
            out.append('rate: %s%% of %s is %.2f, not %s' % (m.group(1), m.group(2), rate / 100.0 * x, m.group(3)))

    return out


def main(argv):
    paths = argv[1:] or sorted(glob.glob('**/index.html', recursive=True))
    problems = 0
    pages = 0
    for p in paths:
        if re.match(r'^(at|be|de|ch|es|fr|ie|nl|pt)/', p) and p != 'ie/index.html':
            continue
        try:
            html = io.open(p, encoding='utf-8').read()
        except OSError:
            continue
        pages += 1
        for par in cw.prose_from_html(html):
            par = re.sub(r'\s+', ' ', par).strip()
            if ' plus ' not in par and '% of ' not in par:
                continue
            pool = figures(par)
            for sentence in re.split(r'(?<=[0-9a-z\)\]])\s*\.\s+(?=[A-Z$])', par):
                for prob in check(sentence, pool):
                    problems += 1
                    print('%s: %s' % (p, prob))
    print('%d pages, %d problems' % (pages, problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
