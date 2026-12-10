# -*- coding: utf-8 -*-
import json, os, re, sys, glob
import gen
ST = gen.ST

def entries(lit):
    """yield (key, val_start, val_end) for each top-level KEY:{...} inside the ST literal (without outer braces)"""
    i = 1  # skip '{'
    n = len(lit)
    out = []
    while i < n:
        m = re.compile(r'([A-Z]{2}):\{').match(lit, i)
        if not m:
            i += 1
            continue
        key = m.group(1)
        vs = m.end() - 1  # position of '{'
        d = 0; j = vs
        while j < n:
            c = lit[j]
            if c == '{': d += 1
            elif c == '}':
                d -= 1
                if d == 0: break
            j += 1
        out.append((key, vs, j + 1))
        i = j + 1
        while i < n and lit[i] in ', \n': i += 1
    return out

def rebuild(path, only_own=None):
    s = open(path).read()
    i = s.find('var ST={')
    if i < 0: return None
    vs = i + len('var ST=')
    d = 0; j = vs
    while j < len(s):
        c = s[j]
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
        j += 1
    lit = s[vs:j+1]
    ents = entries(lit)
    changed = []
    pieces = []
    last = 1
    for key, a, b in ents:
        if key not in ST:
            continue
        old = lit[a:b]
        new = gen.jsentry(key).split(':', 1)[1]
        if old != new:
            changed.append(key)
        pieces.append(lit[last:a]); pieces.append(new); last = b
    if not changed:
        return {'file': os.path.basename(os.path.dirname(path)), 'states': [k for k, _, _ in ents], 'changed': []}
    pieces.append(lit[last:])
    newlit = ''.join(pieces)
    open(path, 'w').write(s[:vs] + newlit + s[j+1:])
    return {'file': os.path.basename(os.path.dirname(path)), 'states': [k for k, _, _ in ents], 'changed': changed}

if __name__ == '__main__':
    rows = []
    pages = sorted(glob.glob('/tmp/mirror/site/paycheck/*-paycheck-calculator/index.html'))
    for p in pages:
        r = rebuild(p)
        if r: rows.append(r)
    r = rebuild('/tmp/mirror/site/paycheck-calculator/index.html')
    tot_changed = sum(len(x['changed']) for x in rows)
    print('pages scanned:', len(rows), 'pages changed:', sum(1 for x in rows if x['changed']), 'entries changed:', tot_changed)
    for x in rows:
        if x['changed']: print(' ', x['file'], '->', ','.join(x['changed']))
    print('MAIN calc changed:', r['changed'] if r else 'no ST found')
