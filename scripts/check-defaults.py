#!/usr/bin/env python3
"""Inventory every <select> on the site and say whether it rests on a value
nobody picked.

Run from the repository root:  python3 scripts/check-defaults.py [--strict]

A select "rests on a value nobody picked" when its first option carries a real
value (not empty) and that value changes what the reader sees. The reader never
chose it, so the page answers a question he did not ask.

Categories:
  unset      first option is empty, so the control starts with nothing assumed
  fixed      first option has a value, and the value is a real choice
  benign     first option has a value but the choice is not a claim about the
             reader (a rate, a period, a year the page is about)

--strict lists every select, otherwise only those that rest on a fixed value.
"""
import glob
import io
import os
import re
import sys

BENIGN = re.compile(r'(year|freq|period|mult|rate|type|mode|kind|duration|term|unit|currency|weekly|monthly|hourly|annual)', re.I)
FIXED_VALUE = re.compile(r'value="([^"]*)"')


def selects(html):
    for m in re.finditer(r'<select\b([^>]*)>(.*?)</select>', html, re.S):
        attrs, body = m.group(1), m.group(2)
        sid = re.search(r'id="([^"]+)"', attrs)
        sid = sid.group(1) if sid else ''
        opts = re.findall(r'<option\b([^>]*)>(.*?)</option>', body, re.S)
        if not opts:
            continue
        first_attrs, first_text = opts[0]
        val = FIXED_VALUE.search(first_attrs)
        val = val.group(1) if val else ''
        sel = 'selected' in first_attrs
        lab = ''
        if sid:
            lm = re.search(r'<label[^>]*for="%s"[^>]*>(.*?)</label>' % re.escape(sid), html, re.S)
            if lm:
                lab = re.sub(r'<[^>]+>', '', lm.group(1)).strip()
        yield {'id': sid, 'label': lab, 'value': val, 'selected': sel,
               'text': re.sub(r'<[^>]+>', '', first_text).strip(), 'count': len(opts)}


def main():
    strict = '--strict' in sys.argv
    rows = []
    for p in sorted(glob.glob('**/index.html', recursive=True)):
        if p.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        for s in selects(html):
            if s['value'] == '':
                s['kind'] = 'unset'
            elif BENIGN.search(s['id']) or BENIGN.search(s['label']):
                s['kind'] = 'benign'
            else:
                s['kind'] = 'fixed'
            s['page'] = os.path.dirname(p) or '.'
            rows.append(s)
    fixed = [r for r in rows if r['kind'] == 'fixed']
    print('selects: %d on %d pages; %d start on a value nobody picked'
          % (len(rows), len({r['page'] for r in rows}), len(fixed)))
    for r in (rows if strict else fixed):
        print('%-6s %-46s %-18s %-22s %s' % (r['kind'], r['page'][:46], r['id'][:18], r['text'][:22], r['label'][:40]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
