#!/usr/bin/env python3
"""Check (and optionally fix) the salary tables on the paycheck pages.

Each row prints salary, federal tax, Social Security plus Medicare, the state
tax and a take-home figure. The take-home is derived, so it must equal
salary minus the three deductions, in whole dollars. This check does what
check-figures.py cannot: it adds the columns of a printed table.

Usage:
  python3 scripts/check-table-columns.py            # report only
  python3 scripts/check-table-columns.py --fix      # rewrite the take-home cells
"""
import io
import re
import sys
import glob

ROW = re.compile(r'<tr><td data-label="Salary">\$([0-9,]+)</td>'
                 r'<td data-label="Federal income tax">\$([0-9,]+)</td>'
                 r'<td data-label="Social Security \+ Medicare">\$([0-9,]+)</td>'
                 r'<td data-label="[^"]*">\$([0-9,]+)</td>'
                 r'<td data-label="Take-home"><strong>\$([0-9,]+)</strong></td>'
                 r'(<td data-label="Share taken">([0-9.]+)%</td>)?')


def num(s):
    return int(s.replace(',', ''))


def main(argv):
    fix = '--fix' in argv
    bad = 0
    rows = 0
    for p in sorted(glob.glob('**/index.html', recursive=True)):
        try:
            html = io.open(p, encoding='utf-8').read()
        except OSError:
            continue
        if 'data-label="Salary"' not in html:
            continue
        new = html
        for m in ROW.finditer(html):
            salary, fed, fica, state, printed = (num(m.group(i)) for i in (1, 2, 3, 4, 5))
            rows += 1
            net = salary - fed - fica - state
            if abs(net - printed) >= 1:
                bad += 1
                print('%s: $%s row prints $%s, columns give $%s'
                      % (p, m.group(1), m.group(5), '{:,}'.format(net)))
                if fix:
                    new = new.replace(m.group(0),
                                      m.group(0).replace('$' + m.group(5), '$' + '{:,}'.format(net), 1), 1)
            if m.group(7):
                share = 100.0 * (salary - net) / salary
                if abs(share - float(m.group(7))) > 0.06:
                    bad += 1
                    print('%s: $%s row share printed %s%%, columns give %.1f%%'
                          % (p, m.group(1), m.group(7), share))
                    if fix:
                        new = new.replace(m.group(0),
                                          m.group(0).replace(m.group(7) + '%', '%.1f%%' % share), 1)
        if fix and new != html:
            io.open(p, 'w', encoding='utf-8').write(new)
    print('%d rows, %d problems%s' % (rows, bad, ' (fixed)' if fix else ''))
    return 1 if (bad and not fix) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
