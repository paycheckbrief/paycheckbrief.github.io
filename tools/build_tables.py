#!/usr/bin/env python3
"""One source of truth for the state comparison tables.

assets/state-verified.json holds the states whose 2026 withholding figure has
been checked against the state's own document. Every comparison table on the
site is built from that file and from nothing else.

    python3 tools/build_tables.py --check    report where a page disagrees
    python3 tools/build_tables.py            rewrite the tables from the file

A page's own state is always kept, because the page is about it. A comparison
row whose state is not in the file is dropped, so a table only ever shows
verified figures. The difference column is recomputed from the take-home column,
so the two can never drift apart.
"""
import json, re, sys, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'assets/state-verified.json')
FED = 5020.0      # federal income tax on $60,000, single, 2026
FICA = 4590.0     # Social Security + Medicare on $60,000
GROSS = 60000.0

ROW = re.compile(
    r'<tr>(?:<td data-label="#">\d+</td>)?<td data-label="State">(?:<a [^>]*>)?([^<]+?)(?:</a>)?</td>'
    r'<td data-label="State tax on \$60,000">[+\-]?\$?([\d,\.]+)</td>'
    r'<td data-label="Take-home">[+\-]?\$?([\d,\.]+)</td>'
    r'<td data-label="Difference[^"]*">([^<]+)</td></tr>')

def money(n):
    return '$' + format(int(round(n)), ',')

def slug_to_code(slug):
    return ''.join(p[0] for p in slug.split('-')).upper()

def num(s):
    return float(s.replace(',', '').replace('$', ''))

def main(check):
    data = json.load(open(DATA))
    verified = data['states']
    by_name = {v['name'].lower(): c for c, v in verified.items()}
    changed = dropped = mismatched = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'paycheck/**/index.html'), recursive=True)):
        s = open(f).read()
        base = os.path.basename(os.path.dirname(f))
        m60 = re.search(r'<td data-label="Salary">\$60,000</td><td[^>]*>[^<]*</td><td[^>]*>[^<]*</td><td[^>]*>\$?([\d,\.]+)</td>', s)
        own_tax = num(m60.group(1)) if m60 else None
        mtitle = re.search(r'<h1[^>]*>([^<]*?)paycheck', s, re.I)
        own_name = None
        if base.endswith('-paycheck-calculator'):
            code = slug_to_code(base.replace('-paycheck-calculator', ''))
            own_name = verified[code]['name'] if code in verified else ' '.join(w.capitalize() for w in base.replace('-paycheck-calculator','').split('-'))
        own = slug_to_code(base.replace('-paycheck-calculator', '')) if base.endswith('-paycheck-calculator') else None

        def rebuild(m):
            nonlocal dropped, mismatched
            block = m.group(0)
            rows = list(ROW.finditer(block))
            if len(rows) < 2:
                return block
            keep, used = [], set()
            for r in rows:
                name = r.group(1).strip()
                code = by_name.get(name.lower())
                if code is None:
                    dropped += 1
                    continue
                v = verified[code]
                if abs(round(num(r.group(2))) - round(v['tax'])) > 1 or abs(round(num(r.group(3))) - round(v['net'])) > 1:
                    mismatched += 1
                    print('MISMATCH %-58s %-14s page %s / file %s' % (f.replace(ROOT + '/', ''), name, r.group(2), money(v['tax'])))
                used.add(code)
                keep.append((r, v['name'], code, v))
            ownrow = None
            if own_name and own_tax is not None and not check:
                ownrow = (None, own_name, own or 'own', {'name': own_name, 'tax': own_tax, 'net': GROSS - FED - FICA - own_tax})
                target = len(rows)
                ordered = sorted(verified, key=lambda c: verified[c]['tax'])
                free = [c for c in ordered if c not in used]
                picks = []
                if free:
                    picks.append(free[0])
                rest = [c for c in free if c not in picks]
                if rest:
                    picks.append(rest[-1])
                rest = [c for c in rest if c not in picks]
                while 1 + len(keep) + len(picks) < target and rest:
                    picks.append(rest[(len(rest) - 1) // 2])
                    rest = [c for c in rest if c not in picks]
                for c in picks:
                    if 1 + len(keep) >= target:
                        break
                    used.add(c)
                    keep.append((None, verified[c]['name'], c, verified[c]))
            if check or not keep:
                return block
            if ownrow:
                keep = [ownrow] + keep
            ownnet = ownrow[3]['net'] if ownrow else next((v['net'] for r, n, c, v in keep if c == own), keep[0][3]['net'])
            out = []
            for i, (r, name, code, v) in enumerate(keep, 1):
                tax = v['tax']
                net = GROSS - FED - FICA - tax
                d = net - ownnet
                dtxt = '&mdash;' if abs(d) < 0.5 else ('+' if d > 0 else '&minus;') + money(abs(d))
                if r is None and code == (own or 'own'):
                    link, close, label, numbered = '<strong>', '</strong>', 'data-label="Difference"', False
                elif r is None:
                    link = '<a href="/paycheck/%s-paycheck-calculator/">' % code.lower()
                    close, label, numbered = '</a>', 'data-label="Difference"', False
                else:
                    link = re.search(r'<a [^>]*>', r.group(0))
                    link = link.group(0) if link else ''
                    close = '</a>' if link else ''
                    label = re.search(r'data-label="Difference[^"]*"', r.group(0)).group(0)
                    numbered = '<td data-label="#">' in r.group(0)
                head = '<tr><td data-label="#">%d</td>' % i if numbered else '<tr>'
                out.append('%s<td data-label="State">%s%s%s</td>'
                           '<td data-label="State tax on $60,000">%s</td>'
                           '<td data-label="Take-home">%s</td>'
                           '<td %s>%s</td></tr>' % (head, link, name, close, money(tax), money(net), label, dtxt))
            return '<tbody>' + ''.join(out) + '</tbody>'

        new = re.sub(r'<tbody>.*?</tbody>', rebuild, s, flags=re.S)
        # a long table states its own count, computed from the rows it actually has
        rows_now = len(re.findall(r'<td data-label="State">', new))
        if rows_now > 10:
            new = re.sub(r'This table works that number out for a \$60,000 salary in [^.]*\.',
                         'This table works that number out for a $60,000 salary in %d states.' % rows_now, new)
        if not check and new != s:
            changed += 1
            open(f, 'w').write(new)
    print('verified states in the file:', len(verified),
          '| pages rewritten:', changed,
          '| rows dropped:', dropped,
          '| rows disagreeing with the file:', mismatched,
          '| check only' if check else '')

if __name__ == '__main__':
    main('--check' in sys.argv)
