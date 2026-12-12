#!/usr/bin/env python3
"""Check stated totals against the figures beside them. NOT YET A BUILD GATE.

It is not wired into prepush on purpose: on the current site it reports 52
stated sums and 10 of those are false positives, because prose often puts two
figures next to each other without arithmetic between them ("the $3,605
deduction and $9,160 exemption"). A check that fails on correct pages gets
bypassed, so it has to be made precise before it gates anything.

Run from the repository root:  python3 scripts/check-sums.py

Two shapes are checked, both of them arithmetic the page states in words:

    $1,125,000 plus $250,000 plus $25,000 is $1,460,000
    $1,460,000 minus $60,000 minus $150,000 leaves $1,250,000

and the same with the symbols (+, -, =) or the words "add" and "less". A total
that does not match is a figure error on a live page, which is worse than a
missing page: it was a dropped number in a list, not a wrong rate.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MONEY = r'\$\s?([\d][\d,]*(?:\.\d+)?)'
MONEY_NC = r'\$\s?[\d][\d,]*(?:\.\d+)?'
JOINERS = r'(?:\s*(?:plus|\+|and)\s*)'
SUB = r'(?:\s*(?:minus|less|−|-)\s*)'
VERB = r'\s*(?:is|leaves|equals|=|makes|comes to|gives)\s*'

ADD = re.compile(MONEY + r'((?:' + JOINERS + MONEY_NC + r')+)' + VERB + MONEY, re.I)
SUBTRACT = re.compile(MONEY + r'((?:' + SUB + MONEY_NC + r')+)' + VERB + MONEY, re.I)


def num(s):
    return float(s.replace(',', ''))


def parts(chain, joiner_re):
    return [num(x) for x in re.findall(MONEY, chain)] if chain else []


problems = []
checked = 0
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    # A table row is a list of figures, not a sentence: the cells next to each
    # other are not an addition. Only prose is checked.
    html = re.sub(r'<table.*?</table>', ' ', html, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text)
    for m in ADD.finditer(text):
        first, chain, total = num(m.group(1)), m.group(2), num(m.group(3))
        values = parts(chain, JOINERS)
        if not values:
            continue
        checked += 1
        if abs(sum([first] + values) - total) > 0.01:
            problems.append('%s: "%s" adds to %s, not %s'
                            % (rel, m.group(0)[:110], '{:,.2f}'.format(sum([first] + values)), '{:,.2f}'.format(total)))
    for m in SUBTRACT.finditer(text):
        first, chain, total = num(m.group(1)), m.group(2), num(m.group(3))
        values = parts(chain, SUB)
        if not values:
            continue
        checked += 1
        got = first - sum(values)
        if abs(got - total) > 0.01:
            problems.append('%s: "%s" comes to %s, not %s'
                            % (rel, m.group(0)[:110], '{:,.2f}'.format(got), '{:,.2f}'.format(total)))

print('stated sums: %d checked, %d wrong' % (checked, len(problems)))
for p in problems[:30]:
    print('  ', p)
sys.exit(1 if problems else 0)
