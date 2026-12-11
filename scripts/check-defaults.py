#!/usr/bin/env python3
"""Refuse to ship a select that rests on a jurisdiction the reader never picked.

Run last, after every generator:  python3 scripts/check-defaults.py

A select whose id or label names a jurisdiction (state, country, canton, region)
changes whose answer the page gives. If it opens on a real value, the reader gets
an answer built on a place he did not choose, and nothing on the page says so.
That is how /calculators/california-overtime-calculator/ came to rest on Alabama.

A page whose subject *is* a place may open on that place, and says so by marking
the select with data-preset="XX". The resting value then has to equal the preset,
so the attribute cannot be used to wave a wrong default through.

Values that are not a place at all ("any", "all", "none", "") count as unchosen.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JURISDICTION = re.compile(r'(state|country|nation|region|canton|province|bundesland|\bland\b)', re.I)
GENERIC = {'', 'any', 'all', 'none', 'choose', 'select'}
VALUE = re.compile(r'value="([^"]*)"')
ID = re.compile(r'id="([^"]+)"')
PRESET = re.compile(r'data-preset="([^"]*)"')
NOTED = re.compile(r'data-default-noted="([^"]*)"')


def options(body):
    out = []
    for m in re.finditer(r'<option\b([^>]*)>(.*?)</option>', body, re.S):
        attrs, text = m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip()
        val = VALUE.search(attrs)
        out.append({'value': val.group(1) if val else text,
                    'text': text,
                    'selected': 'selected' in attrs})
    return out


def scans(html):
    for m in re.finditer(r'<select\b([^>]*)>(.*?)</select>', html, re.S):
        attrs, body = m.group(1), m.group(2)
        opts = options(body)
        if not opts:
            continue
        sid = ID.search(attrs)
        sid = sid.group(1) if sid else ''
        pre = PRESET.search(attrs)
        noted = NOTED.search(attrs)
        label = ''
        if sid:
            lm = re.search(r'<label[^>]*for="%s"[^>]*>(.*?)</label>' % re.escape(sid), html, re.S)
            if lm:
                label = re.sub(r'<[^>]+>', '', lm.group(1)).strip()
        chosen = next((o for o in opts if o['selected']), opts[0])
        yield {'id': sid, 'label': label, 'rest': chosen, 'preset': pre.group(1) if pre else None, 'noted': noted.group(1) if noted else None,
               'options': len(opts)}


def main():
    strict = '--strict' in sys.argv
    jurisdiction = violations = preset_ok = declared = 0
    others = []
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT)
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        for s in scans(html):
            named = JURISDICTION.search(s['id'] or '') or JURISDICTION.search(s['label'] or '')
            if not named:
                if s['rest']['value'].lower() not in GENERIC:
                    others.append((rel, s['id'], s['rest']['text'], s['label']))
                continue
            jurisdiction += 1
            if s['preset'] is not None:
                if s['preset'] == s['rest']['value']:
                    preset_ok += 1
                else:
                    violations += 1
                    print('PRESET MISMATCH %s: #%s is marked data-preset="%s" but rests on "%s"'
                          % (rel, s['id'], s['preset'], s['rest']['value']))
                continue
            if s['rest']['value'].lower() in GENERIC:
                continue
            if s['noted']:
                declared += 1
                continue
            violations += 1
            print('UNCHOSEN %s: #%s rests on "%s" (%s) and nothing on the page says so'
                  % (rel, s['id'], s['rest']['text'], s['label'] or 'no label'))
    print('%d jurisdiction select(s): %d rest on a place the reader did not pick, %d are preset by the page, '
          '%d rest on a default the page states in its own text'
          % (jurisdiction, violations, preset_ok, declared))
    if strict:
        for row in others:
            print('  other select %-46s #%-18s rests on %-24s %s' % (row[0][:46], row[1][:18], row[2][:24], row[3][:36]))
    if violations:
        print('a page cannot answer a question the reader did not ask: mark a place-specific page '
              'with data-preset, or open the select on a choice')
        return 1
    print('no select rests on a jurisdiction nobody picked')
    return 0


if __name__ == '__main__':
    sys.exit(main())
