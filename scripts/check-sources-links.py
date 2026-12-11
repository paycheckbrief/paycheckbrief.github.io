#!/usr/bin/env python3
"""A sources block that names a document without linking it is a claim nobody can check.

Run from the repository root:  python3 scripts/check-sources-links.py

Finds every page's sources block, and reports the ones that name a document but
contain no link to it. A named authority with no URL is worse than no source at
all: the reader cannot verify the figure and neither can the gate.
"""
import glob
import html as htmllib
import io
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = re.compile(r'<h2[^>]*>(.*?)</h2>', re.I | re.S)
# The heading is in the page's own language and may be entity-encoded (K&auml;llor).
# Compare accents-stripped, lowercased words so every locale is recognised.
# Stems of the word each locale uses for the sources block, accents stripped.
STEMS = ('source', 'quell', 'bron', 'fonti', 'fuent', 'zrodl', 'kall', 'kild',
         'lahte', 'fonte', 'kaynak', 'izvor', 'literatur')


LETTERS = str.maketrans({'ł': 'l', 'Ł': 'L', 'ø': 'o', 'Ø': 'O', 'đ': 'd', 'Đ': 'D',
                        'ß': 'ss', 'æ': 'ae', 'Æ': 'AE', 'ı': 'i', 'İ': 'I'})


def _norm(text):
    text = htmllib.unescape(re.sub(r'<[^>]+>', ' ', text)).translate(LETTERS)
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z ]+', ' ', text).split()


def _is_sources(text):
    joined = ' '.join(_norm(text))
    return any(stem in joined for stem in STEMS)


def block(html):
    last = None
    for m in HEAD.finditer(html):
        if _is_sources(m.group(1)):
            last = m
    if not last:
        return None
    rest = html[last.end():]
    end = len(rest)
    for stop in ('</section>', '</main>'):
        i = rest.find(stop)
        if i > -1:
            end = min(end, i)
    return rest[:end]


def main():
    flagged = []
    no_block = []
    total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT)
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        b = block(html)
        if b is None:
            if 'class="calc"' in html:
                no_block.append(rel)
            continue
        total += 1
        text = re.sub(r'<[^>]+>', ' ', b).strip()
        if not text:
            continue
        if '<a ' not in b:
            flagged.append((rel, re.sub(r'\s+', ' ', text)[:110]))
    print('sources blocks: %d; naming a document with no link: %d; calculator pages with no block: %d'
          % (total, len(flagged), len(no_block)))
    for rel, text in flagged:
        print('  NOLINK %-52s %s' % (rel[:52], text))
    for rel in no_block:
        print('  NOBLOCK %s' % rel)
    return 1 if (flagged or no_block) else 0


if __name__ == '__main__':
    sys.exit(main())
