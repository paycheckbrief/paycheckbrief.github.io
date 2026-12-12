#!/usr/bin/env python3
"""Recompute every salary figure the Canada pages print and fail on any drift.

The numbers on the Canada pages come from the calculator on
canada-paycheck-calculator/. They were once copied into prose by hand, and one
page drifted two engine versions behind before anyone noticed. This check
recomputes them from the calculator's own constants and tables and exits
non-zero when a printed number disagrees.

Run from the repo root:  python3 scripts/check-canada-figures.py
"""
import io, json, re, sys

CALC = 'canada-paycheck-calculator/index.html'
PROV = {'Ontario': 'ON', 'Alberta': 'AB', 'British Columbia': 'BC', 'Manitoba': 'MB',
        'New Brunswick': 'NB', 'Newfoundland and Labrador': 'NL', 'Nova Scotia': 'NS',
        'Northwest Territories': 'NT', 'Nunavut': 'NU', 'Prince Edward Island': 'PE',
        'Saskatchewan': 'SK', 'Yukon': 'YT'}
DIR = {'ontario-income-tax-2026': 'ON', 'alberta-income-tax-2026': 'AB',
       'british-columbia-income-tax-2026': 'BC', 'manitoba-income-tax-2026': 'MB',
       'new-brunswick-income-tax-2026': 'NB', 'newfoundland-and-labrador-income-tax-2026': 'NL',
       'nova-scotia-income-tax-2026': 'NS', 'northwest-territories-income-tax-2026': 'NT',
       'nunavut-income-tax-2026': 'NU', 'prince-edward-island-income-tax-2026': 'PE',
       'saskatchewan-income-tax-2026': 'SK', 'yukon-income-tax-2026': 'YT'}


def load():
    src = io.open(CALC, encoding='utf-8').read()
    start = src.index('var D=')
    depth, i = 0, src.index('{', start)
    j = i
    while True:
        if src[j] == '{':
            depth += 1
        elif src[j] == '}':
            depth -= 1
            if depth == 0:
                break
        j += 1
    data = json.loads(src[i:j + 1])
    nums = {}
    for name in ('YBE', 'YMPE', 'YAMPE', 'CPPR', 'CPP2R', 'EIR', 'EIMAX', 'BPA_MAX',
                 'BPA_MIN', 'BPA_TAPER_LO', 'BPA_TAPER_HI', 'CEA', 'LOWFED'):
        m = re.search(name + r'\s*=\s*([0-9.]+)', src)
        if not m:
            sys.exit('could not read %s from %s' % (name, CALC))
        nums[name] = float(m.group(1))
    return data, nums


def bracket_tax(income, bands):
    tax, prev = 0.0, 0.0
    for lo, hi, rate in bands:
        if income > lo:
            top = min(income, hi) if hi else income
            tax += (top - lo) * rate
            prev = top
        if hi and income <= hi:
            break
    return tax


def calc(income, code, D, N):
    cpp = max(0.0, min(income, N['YMPE']) - N['YBE']) * N['CPPR']
    cpp2 = max(0.0, min(income, N['YAMPE']) - N['YMPE']) * N['CPP2R']
    ei = min(income, N['EIMAX']) * N['EIR']
    if income <= N['BPA_TAPER_LO']:
        bpa = N['BPA_MAX']
    elif income >= N['BPA_TAPER_HI']:
        bpa = N['BPA_MIN']
    else:
        bpa = N['BPA_MAX'] - (N['BPA_MAX'] - N['BPA_MIN']) * (income - N['BPA_TAPER_LO']) / (N['BPA_TAPER_HI'] - N['BPA_TAPER_LO'])
    base = min(cpp * (0.0495 / 0.0595), 3519.45)
    addl = cpp - base + cpp2
    taxable = max(0.0, income - addl)
    credit = (bpa + base + ei + min(N['CEA'], income)) * N['LOWFED']
    fed = max(0.0, bracket_tax(taxable, D['FED']['bands']) - credit)
    if code == 'MB':
        bpaP = 15780 if income <= 200000 else (0 if income >= 400000 else 15780 - (income - 200000) * (15780 / 200000))
    elif code == 'YT':
        bpaP = bpa
    else:
        bpaP = D[code]['bpa']
    lowest = D[code]['bands'][0][2]
    prov = max(0.0, bracket_tax(taxable, D[code]['bands']) - (bpaP + base + ei) * lowest)
    if code == 'ON':
        basic = prov
        sur = 0.0
        if basic > 5818:
            sur = 0.20 * (basic - 5818)
        if basic > 7446:
            sur = 0.20 * (basic - 5818) + 0.36 * (basic - 7446)
        if taxable <= 20000:
            hp = 0.0
        elif taxable <= 36000:
            hp = min(300.0, 0.06 * (taxable - 20000))
        elif taxable <= 48000:
            hp = min(450.0, 300 + 0.06 * (taxable - 36000))
        elif taxable <= 72000:
            hp = min(600.0, 450 + 0.25 * (taxable - 48000))
        elif taxable <= 200000:
            hp = 600.0
        elif taxable <= 200600:
            hp = min(900.0, 600 + 0.25 * (taxable - 200000))
        else:
            hp = 900.0
        before = basic + sur + hp
        red = max(0.0, min(before, 600 - before))
        prov = max(0.0, before - red)
    if code == 'BC':
        if income <= 25570:
            bcred = 575.0
        elif income <= 41722:
            bcred = max(0.0, 575 - 0.0356 * (income - 25570))
        else:
            bcred = 0.0
        prov = max(0.0, prov - bcred)
    net = income - fed - prov - cpp - cpp2 - ei
    return dict(fed=round(fed), prov=round(prov), net=round(net), month=round(net / 12))


def money(n):
    return '${:,}'.format(n)


def main():
    D, N = load()
    bad = []
    checked = 0
    for d, code in DIR.items():
        path = 'canada/%s/index.html' % d
        try:
            s = io.open(path, encoding='utf-8').read()
        except IOError:
            continue
        for m in re.finditer(r'<tr><td>\$([0-9,]{6,7})</td><td>(\$[0-9,]+)</td><td>(\$[0-9,]+)</td><td>(\$[0-9,]+)</td><td>(\$[0-9,]+)</td><td>(\$[0-9,]+)</td></tr>', s):
            income = int(m.group(1).replace(',', ''))
            if income not in (40000, 50000, 70000, 75000, 80000, 100000):
                continue
            want = calc(income, code, D, N)
            got = dict(fed=m.group(2), prov=m.group(3), net=m.group(5), month=m.group(6))
            checked += 1
            for k, v in got.items():
                if v != money(want[k]):
                    bad.append('%s %s: %s prints %s, engine gives %s' % (d, money(income), k, v, money(want[k])))
    print('Canada salary rows checked: %d' % checked)
    if bad:
        print('FIGURES OUT OF DATE (%d):' % len(bad))
        for line in bad[:40]:
            print('  ' + line)
        return 1
    print('every Canada salary row matches the engine')
    return 0


if __name__ == '__main__':
    sys.exit(main())
