#!/usr/bin/env python3
"""A sources block that names a document without linking it is a claim nobody can check.

Run from the repository root:  python3 scripts/check-sources-links.py

Finds every page's sources block, and reports the ones that name a document but
contain no link to it. A named authority with no URL is worse than no source at
all: the reader cannot verify the figure and neither can the gate.
"""
import glob
import html as htmllib
import json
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
    """The text of the sources block: from its heading to the next h2.

    Ending at the next heading matters. Ending at </section> used to sweep up the
    onward link rows below the block, and those links made a block of unlinked
    document names look sourced.
    """
    last = None
    heads = [m for m in HEAD.finditer(html) if _is_sources(m.group(1))]
    if not heads:
        return None
    last = heads[-1]
    rest = html[last.end():]
    nxt = HEAD.search(rest)
    end = nxt.start() if nxt else len(rest)
    for stop in ('</section>', '</main>'):
        i = rest.find(stop)
        if i > -1:
            end = min(end, i)
    return rest[:end]


def manifest_pages():
    """Every page the site lists as a calculator, so a hub with no block is caught too."""
    path = os.path.join(ROOT, 'data/calculators.json')
    if not os.path.isfile(path):
        return set()
    data = json.load(io.open(path, encoding='utf-8'))
    out = set()
    for group in data.get('groups', []):
        for calc in group.get('calculators', []):
            url = calc.get('url', '')
            rel = url.replace('https://paycheckbrief.github.io/', '').strip('/')
            out.add((rel + '/index.html') if rel else 'index.html')
    return out


REQUIRED = manifest_pages()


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
            if 'class="calc"' in html or rel in REQUIRED:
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
