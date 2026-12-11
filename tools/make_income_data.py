#!/usr/bin/env python3
"""Builds assets/income.json from the ACS 2020-2024 five-year summary files.

Sources, all from the same release:
  B19001 household income in 16 brackets   -> the distribution the percentile is read off
  B19080 household income quintile upper limits -> the published 20/40/60/80/95 cut points
  B19049 median household income by age of householder
  B19025 aggregate household income        -> mean household income with B19001
  B19301 per capita income

The percentile for an income is interpolated inside its bracket and the builder
prints how far the interpolation lands from the published quintile boundaries,
so the method is measured rather than assumed.
"""
import csv, json, os

SRC = '/tmp/src'
STATES = {
 '01': 'Alabama', '02': 'Alaska', '04': 'Arizona', '05': 'Arkansas', '06': 'California',
 '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware', '11': 'District of Columbia',
 '12': 'Florida', '13': 'Georgia', '15': 'Hawaii', '16': 'Idaho', '17': 'Illinois',
 '18': 'Indiana', '19': 'Iowa', '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana',
 '23': 'Maine', '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota',
 '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska', '32': 'Nevada',
 '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico', '36': 'New York',
 '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio', '40': 'Oklahoma', '41': 'Oregon',
 '42': 'Pennsylvania', '44': 'Rhode Island', '45': 'South Carolina', '46': 'South Dakota',
 '47': 'Tennessee', '48': 'Texas', '49': 'Utah', '50': 'Vermont', '51': 'Virginia',
 '53': 'Washington', '54': 'West Virginia', '55': 'Wisconsin', '56': 'Wyoming'}
# B19001 brackets: upper bound of each of the 16 brackets (None = open ended)
BRACKETS = [10000, 15000, 20000, 25000, 30000, 35000, 40000, 45000, 50000, 60000,
            75000, 100000, 125000, 150000, 200000, None]

WANT = set(['0100000US'] + ['0400000US' + c for c in STATES])

def read(path):
    out = {}
    with open(path) as f:
        r = csv.reader(f, delimiter='|')
        next(r)
        for row in r:
            if row[0] in WANT:
                out[row[0]] = row[1:]
    return out

b19001 = read(os.path.join(SRC, 'b19001.dat'))
b19080 = read(os.path.join(SRC, 'b19080.dat'))
b19049 = read(os.path.join(SRC, 'b19049.dat'))
b19025 = read(os.path.join(SRC, 'b19025.dat'))
b19301 = read(os.path.join(SRC, 'b19301.dat'))

def e(row, i):
    return float(row[i * 2])

def dist(geo):
    row = b19001[geo]
    counts = [e(row, i) for i in range(1, 17)]
    return counts

def percentile(counts, income):
    """Share of households below this income, interpolated inside its bracket."""
    total = sum(counts)
    cum = 0.0
    lo = 0
    for i, c in enumerate(counts):
        hi = BRACKETS[i]
        if hi is None:
            # open ended: assume the bracket runs to twice its floor
            lo_edge = 200000.0
            return (cum + c * min(1.0, max(0.0, (income - lo_edge) / (2 * lo_edge)))) / total
        if income <= hi:
            width = hi - lo
            return (cum + c * ((income - lo) / width)) / total
        cum += c
        lo = hi
    return cum / total

def entry(geo):
    counts = dist(geo)
    total = sum(counts)
    row80 = b19080[geo]
    row49 = b19049[geo]
    mean = e(b19025[geo], 0) / total
    return {
        'households': total,
        'median': e(row49, 0),
        'mean': mean,
        'perCapita': e(b19301[geo], 0),
        'quintiles': [e(row80, 0), e(row80, 1), e(row80, 2), e(row80, 3), e(row80, 4)],
        'byAge': {'under25': e(row49, 1), '25to44': e(row49, 2), '45to64': e(row49, 3), '65plus': e(row49, 4)},
        'counts': counts,
    }

data = {'asOf': '2026-12-11',
        'survey': 'American Community Survey 2020-2024 five-year estimates',
        'url': 'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/',
        'tables': {'B19001': 'Household income in the past 12 months, 16 brackets',
                   'B19080': 'Household income quintile upper limits (20th, 40th, 60th, 80th, 95th)',
                   'B19049': 'Median household income by age of householder',
                   'B19025': 'Aggregate household income',
                   'B19301': 'Per capita income'},
        'us': entry('0100000US'), 'states': {}}

worst = 0.0
for code, name in STATES.items():
    d = entry('0400000US' + code)
    d['name'] = name
    data['states'][code] = d
    for i, q in enumerate((0.2, 0.4, 0.6, 0.8)):
        got = percentile(d['counts'], d['quintiles'][i])
        worst = max(worst, abs(got - q))
json.dump(data, open('assets/income.json', 'w'), indent=1, sort_keys=True)
print('US median', data['us']['median'], 'mean', round(data['us']['mean']), 'quintiles', data['us']['quintiles'])
print('worst quintile interpolation error: %.3f share points' % (worst * 100))
ca = data['states']['06']
print('CA median', ca['median'], 'mean', round(ca['mean']), 'under25', ca['byAge']['under25'])
