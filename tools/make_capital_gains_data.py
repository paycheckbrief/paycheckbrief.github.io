#!/usr/bin/env python3
"""Builds assets/capital-gains.json from the IRS revenue procedures.

The ordinary brackets are parsed straight out of the two PDFs, so no figure is
typed by hand: parse asserts every printed "plus" base amount against the sum
of the brackets above it, so a mis-read table fails loudly instead of shipping.
"""
import json, re, sys

SRC = '/tmp/src'
TABLES = {1: 'mfj', 2: 'hoh', 3: 'single', 4: 'mfs'}

def parse(path):
    txt = open(path).read()
    L = txt.rfind('.01 Tax Rate Tables')
    seg = txt[L:L + 14000]
    parts = re.split(r'TABLE\s+(\d+)\s*-\s*Section', seg)
    out = {}
    for i in range(1, len(parts), 2):
        n = int(parts[i]); body = parts[i + 1]
        if n not in TABLES: continue
        b = re.sub(r'\s+', ' ', body)
        bounds = []
        for m in re.finditer(r'(Not over|Over) \$([\d,]+)(?: but not over \$([\d,]+))?', b):
            kind, a, c = m.groups()
            if kind == 'Not over': bounds.append((0.0, float(a.replace(',', ''))))
            elif c: bounds.append((float(a.replace(',', '')), float(c.replace(',', ''))))
            else: bounds.append((float(a.replace(',', '')), None))
        clauses = []
        for m in re.finditer(r'(?:(\d+)% of the taxable income|\$([\d,\.]+) plus (\d+)% of the excess over \$([\d,]+))', b):
            fr, base, rate, ex = m.groups()
            if fr: clauses.append((float(fr), 0.0, 0.0))
            else: clauses.append((float(rate), float(base.replace(',', '')), float(ex.replace(',', ''))))
        assert len(bounds) == len(clauses), (n, len(bounds), len(clauses))
        acc = 0.0
        tiers = []
        for k, ((lo, hi), (rate, base, ex)) in enumerate(zip(bounds, clauses)):
            assert abs(lo - ex) < 1, (n, lo, ex)
            if k > 0:
                assert abs(acc - base) < 0.6, ('base mismatch', n, k, acc, base)
            tiers.append({'from': lo, 'to': hi, 'rate': rate})
            if hi is not None: acc += (hi - lo) * rate / 100
        out[TABLES[n]] = tiers
    return out

data = {
    'asOf': '2026-12-11',
    'years': {
        '2026': {
            'brackets': parse(SRC + '/rp2532.txt'),
            'std': {'single': 16100, 'mfj': 32200, 'mfs': 16100, 'hoh': 24150},
            'cg': {'single': [49450, 545500], 'mfj': [98900, 613700], 'mfs': [49450, 306850], 'hoh': [66200, 579600]},
            'source': 'IRS Rev. Proc. 2025-32 (2026): section 3.01 for the ordinary brackets, 3.03 for the 0% and 15% capital gain amounts, 3.14 for the standard deduction',
            'citation': 'Rev. Proc. 2025-32',
            'url': 'https://www.irs.gov/irb/2025-45_IRB'
        },
        '2027': {
            'brackets': parse(SRC + '/rp2635.txt'),
            'std': {'single': 16600, 'mfj': 33200, 'mfs': 16600, 'hoh': 24925},
            'cg': {'single': [51050, 563200], 'mfj': [102100, 633600], 'mfs': [51050, 316800], 'hoh': [68350, 598400]},
            'source': 'IRS Rev. Proc. 2026-35 (2027): section 3.01 for the ordinary brackets, 3.03 for the 0% and 15% capital gain amounts, 3.14 for the standard deduction',
            'citation': 'Rev. Proc. 2026-35',
            'url': 'https://www.irs.gov/pub/irs-drop/rp-26-35.pdf'
        }
    },
    'niit': {'rate': 0.038, 'threshold': {'single': 200000, 'mfj': 250000, 'mfs': 125000, 'hoh': 200000},
             'source': 'IRS Instructions for Form 8960 (2025), Net Investment Income Tax, applicable threshold amounts',
             'url': 'https://www.irs.gov/pub/irs-pdf/i8960.pdf'},
    'backupWithholding': {'rate': 0.24, 'source': 'IRS Topic no. 307, Backup withholding', 'url': 'https://www.irs.gov/taxtopics/tc307'},
    'homeSale': {'exclusion': {'single': 250000, 'mfj': 500000, 'mfs': 250000, 'hoh': 250000},
                 'monthsOwned': 24, 'monthsUsed': 24, 'lookBackMonths': 24,
                 'source': 'IRS Publication 523 (2025), Selling Your Home', 'url': 'https://www.irs.gov/pub/irs-pdf/p523.pdf'},
    'inherited': {'source': 'IRS Publication 551 (12-2025), Basis of Assets, Inherited Property', 'url': 'https://www.irs.gov/pub/irs-pdf/p551.pdf'},
    'capitalLosses': {'limit': 3000, 'limitMfs': 1500, 'source': 'IRS Publication 550 (2025), Investment Income and Expenses, Capital Losses', 'url': 'https://www.irs.gov/pub/irs-pdf/p550.pdf'},
    'washSaleDays': 30
}
json.dump(data, open('assets/capital-gains.json', 'w'), indent=1, sort_keys=True)
print('wrote assets/capital-gains.json')
for y in ('2026', '2027'):
    print(y, 'single top of 10%:', data['years'][y]['brackets']['single'][0], 'tiers:', len(data['years'][y]['brackets']['single']))
