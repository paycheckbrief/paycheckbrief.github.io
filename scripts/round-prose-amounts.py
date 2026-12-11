#!/usr/bin/env python3
"""Round money in prose to the nearest dollar (rule 8 of the writing study).

Tables keep the cents; a sentence does not. Every page is walked, amounts inside
<p> that are not inside a table are rounded, and tables are left alone.

  python3 scripts/round-prose-amounts.py
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMOUNT = re.compile(r'\$([\d,]+)\.(\d{2})\b')


def round_one(m):
    whole = int(m.group(1).replace(',', ''))
    cents = int(m.group(2))
    return '$' + format(whole + (1 if cents >= 50 else 0), ',d')


def round_paragraph(m):
    return AMOUNT.sub(round_one, m.group(0))


def round_page(path):
    s = io.open(path, encoding='utf-8').read()
    parts = re.split(r'(<table\b.*?</table>|<div class="tablewrap".*?</div>)', s, flags=re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(part)                      # tables keep their cents
        else:
            out.append(re.sub(r'<p\b[^>]*>.*?</p>', round_paragraph, part, flags=re.S))
    new = ''.join(out)
    if new != s:
        io.open(path, 'w', encoding='utf-8').write(new)
        return True
    return False


def main():
    pages = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        if round_page(p):
            pages += 1
    print('pages with prose amounts rounded: %d' % pages)
    return 0


if __name__ == '__main__':
    main()
