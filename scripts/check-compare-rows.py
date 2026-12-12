#!/usr/bin/env python3
"""Check the "same salary in five states" tables on the paycheck pages.

Each row prints a state, the state tax it takes on $60,000, the take-home that
leaves, and the difference from the page's own state. The take-home must equal
50,390 minus the state tax (60,000 less $5,020 federal and $4,590 FICA), and
the difference must equal the page's own state tax minus the row's.

Exit status 1 when a row does not add.
"""
import glob
import io
import re
import sys

ROW = re.compile(r'<tr><td data-label="State">([^<]+)</td>'
                 r'<td data-label="State tax on \$60,000">\$([0-9,]+)</td>'
                 r'<td data-label="Take-home">\$([0-9,]+)</td>'
                 r'<td data-label="Difference from [^"]*">([^<]*)</td></tr>')

TAKE_HOME = 50390  # 60,000 less 5,020 federal and 4,590 FICA


def parse_diff(text):
    text = text.strip()
    if text in ('&mdash;', '', '&#8212;'):
        return 0, True
    negative = text.startswith('&minus;') or text.startswith('-')
    match = re.search(r'\$([0-9,]+)', text)
    if not match:
        return 0, False
    value = int(match.group(1).replace(',', ''))
    return (-value if negative else value), True


def main():
    bad = 0
    pages = 0
    for path in sorted(glob.glob('paycheck/*/index.html')):
        html = io.open(path, encoding='utf-8').read()
        rows = ROW.findall(html)
        if len(rows) < 3:
            continue
        pages += 1
        own = None
        for state, tax, _, diff in rows:
            if 'mdash' in diff:
                own = int(tax.replace(',', ''))
        if own is None:
            continue
        for state, tax, take_home, diff in rows:
            tax_i = int(tax.replace(',', ''))
            printed = int(take_home.replace(',', ''))
            shown, ok = parse_diff(diff)
            if printed != TAKE_HOME - tax_i:
                bad += 1
                print('%s: %s take-home %s, columns give %s'
                      % (path, state, take_home, '{:,}'.format(TAKE_HOME - tax_i)))
            if ok and shown != own - tax_i:
                bad += 1
                print('%s: %s difference %s, columns give %+d'
                      % (path, state, diff.strip(), own - tax_i))
    print('%d pages, %d rows off' % (pages, bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
