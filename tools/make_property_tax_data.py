#!/usr/bin/env python3
"""Builds assets/property-tax.json from the ACS 2020-2024 5-year summary files.

Both figures on every state page come from the same release of the same survey:
median value of owner-occupied homes (B25077) and median real estate taxes paid
(B25103). The effective rate is their ratio, computed here, never typed.
"""
import json, os, csv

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

def read(path):
    out = {}
    with open(path) as f:
        r = csv.reader(f, delimiter='|')
        head = next(r)
        for row in r:
            out[row[0]] = row[1:]
    return out, head

val, vhead = read(os.path.join(SRC, 'b25077.dat'))
tax, thead = read(os.path.join(SRC, 'b25103.dat'))

def num(x):
    try:
        return float(x)
    except Exception:
        return None

states = {}
for code, name in STATES.items():
    geo = '0400000US' + code
    v, vm = num(val[geo][0]), num(val[geo][1])
    t, tm = num(tax[geo][0]), num(tax[geo][1])
    assert v and t, (name, v, t)
    states[code] = {'name': name, 'value': v, 'valueMoe': vm, 'tax': t, 'taxMoe': tm,
                    'rate': t / v}
us_v = num(val['0100000US'][0]); us_t = num(tax['0100000US'][0])
data = {
 'asOf': '2026-12-11',
 'survey': 'American Community Survey 2020-2024 five-year estimates',
 'tables': {'value': 'B25077, Median Value (dollars), owner-occupied housing units',
            'tax': 'B25103, Median Real Estate Taxes Paid (dollars), owner-occupied housing units'},
 'url': 'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/',
 'us': {'value': us_v, 'tax': us_t, 'rate': us_t / us_v},
 'states': states}
json.dump(data, open('assets/property-tax.json', 'w'), indent=1, sort_keys=True)
print('states:', len(states), 'US median value', us_v, 'tax', us_t, 'rate', round(us_t/us_v*100, 3))
top = sorted(states.items(), key=lambda kv: -kv[1]['rate'])[:5]
print('highest:', [(v['name'], round(v['rate']*100, 2)) for k, v in top])
low = sorted(states.items(), key=lambda kv: kv[1]['rate'])[:5]
print('lowest:', [(v['name'], round(v['rate']*100, 2)) for k, v in low])
