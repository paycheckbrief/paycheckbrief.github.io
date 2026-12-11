#!/usr/bin/env python3
"""No control may render without doing anything.

A select that renders and does nothing looks like a broken site rather than a
broken page. Every <select> must either carry an inline handler or have its id
bound in a script the page loads (inline or in assets/).
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SELECT = re.compile(r'<select\b([^>]*)>', re.I)
SCRIPT_SRC = re.compile(r'<script[^>]+src="([^"]+)"')
INLINE = re.compile(r'<script\b[^>]*>(.*?)</script>', re.S)

js_cache = {}


def js_text(path):
    if path not in js_cache:
        full = os.path.join(ROOT, path.lstrip('/'))
        js_cache[path] = io.open(full, encoding='utf-8').read() if os.path.isfile(full) else ''
    return js_cache[path]


def main():
    dead = []
    total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        html = io.open(p, encoding='utf-8').read()
        if '<select' not in html:
            continue
        inline = ' '.join(INLINE.findall(html))
        external = ' '.join(js_text(s) for s in SCRIPT_SRC.findall(html))
        for m in SELECT.finditer(html):
            total += 1
            attrs = m.group(1)
            if re.search(r'\bon(change|input)\s*=', attrs, re.I):
                continue
            idm = re.search(r'\bid="([^"]+)"', attrs)
            if idm and (idm.group(1) in inline or idm.group(1) in external):
                continue
            # a select inside a form with a submit button is read when the
            # form is submitted, so it does not need its own handler
            before = html.rfind('<form', 0, m.start())
            if before >= 0 and html.find('</form>', m.start()) > m.start() and 'type="submit"' in html[before:]:
                continue
            cls = re.search(r'\bclass="([^"]+)"', attrs)
            dead.append((rel, idm.group(1) if idm else '(no id)', cls.group(1) if cls else ''))
    for rel, sid, cls in dead[:25]:
        print('  DEAD  %-50s select#%s %s' % (rel[:50], sid, cls))
    print('selects checked: %d, with no handler: %d' % (total, len(dead)))
    return 1 if dead else 0


if __name__ == '__main__':
    sys.exit(main())
