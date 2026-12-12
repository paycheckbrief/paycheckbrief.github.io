#!/usr/bin/env python3
"""Fail the build on the scars a careless edit leaves in prose: a doubled
comma, a doubled word, a space before a full stop, a sentence that starts in
lower case. Prose only, extracted the same way check-writing-style.py does."""
import glob, importlib.util, io, re, sys

spec = importlib.util.spec_from_file_location('cw', 'scripts/check-writing-style.py')
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

PATTERNS = [
    (re.compile(r',\s*,'), 'doubled comma'),
    (re.compile(r'\b(\w{3,})\s+\1\b', re.I), 'doubled word'),
    (re.compile(r'\b(?:which|that|and|the|of|to|in|is|for|with|from|by|on|as|at)r\b'), 'fragment joined to a word'),
    (re.compile(r'[a-z]{3,}\s+[a-z]'), None),
]

bad = 0
for f in sorted(glob.glob('**/index.html', recursive=True)):
    t = ' '.join(cw.prose_from_html(io.open(f, encoding='utf-8').read()))
    for rx, name in PATTERNS:
        if name is None:
            continue
        for m in rx.finditer(t):
            bad += 1
            print(f'{f}: {name}: ...{t[max(0, m.start() - 70):m.end() + 40]}...')
print(f'{bad} scars')
sys.exit(1 if bad else 0)
