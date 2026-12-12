#!/usr/bin/env python3
"""Triage a page: every figure next to the source it claims, unsourced ones flagged.

    python3 scripts/audit-figures.py <path/to/index.html>

It does not verify anything and fetches nothing. It answers one question: does
this page tie each number to a document, or are some numbers standing alone?
The judge is the reader; this only puts the list in front of them.

How a figure is matched to a source, in order:
  1. the table's <caption>, for a figure inside a table;
  2. an institution named in the same sentence, taken from the page's own
     sources block ("IRS Publication 15", "RevenueSA", ...);
  3. the sources-block entry whose wording the sentence shares most with.
Anything still unmatched is reported as UNSOURCED.
"""
import html as htmllib
import io
import re
import sys

FIG = re.compile(r'(?<![\w.])(?:[$€£]\s?[\d][\d,. ]{1,14}|\d[\d,. ]{0,12}\s?(?:%|percent|€|zł|CHF|kr|USD)|[\d][\d,.]{2,})')
TAG = re.compile(r'<[^>]+>')
CAPTION = re.compile(r'<caption>(.*?)</caption>', re.S)
TABLE = re.compile(r'<table.*?</table>', re.S)
SENT = re.compile(r'[^.!?]*[.!?]')


def text(s):
    return re.sub(r'\s+', ' ', htmllib.unescape(TAG.sub(' ', s))).strip()


def clean_page(html):
    html = re.sub(r'(?is)<(script|style|head)[^>]*>.*?</\1>', ' ', html)
    html = re.sub(r'(?is)<(nav|footer)[^>]*>.*?</\1>', ' ', html)
    return html


def sources(html):
    out = []
    block = re.search(r'<h[1-3][^>]*>[^<]*Sources[^<]*</h[1-3]>(.*?)(?=<h2|<footer|$)', html, re.S | re.I)
    if not block:
        return out
    for para in re.findall(r'<p[^>]*>(.*?)</p>', block.group(1), re.S):
        link = re.search(r'href="([^"]+)"', para)
        name = text(para)
        name = re.sub(r'\s*,?\s*\S+\.(gov|org|com|be|fr|nl|de|it|es|pl|se|dk|no|fi|pt)(\.\S+)?\s*$', '', name)
        out.append((name[:140], link.group(1) if link else ''))
    return out


def main():
    path = sys.argv[1]
    html = clean_page(io.open(path, encoding='utf-8').read())
    srcs = sources(html)
    rows = []

    for m in TABLE.finditer(html):
        cap = CAPTION.search(m.group(0))
        claim = text(cap.group(1)) if cap else ''
        for f in FIG.finditer(text(m.group(0))):
            rows.append((f.group(0).strip(), 'table', claim or 'UNSOURCED'))

    body = TABLE.sub(' ', html)
    cut = body.lower().find('sources and method')
    if cut > 0:
        body = body[:cut]
    body = re.sub(r'<h2[^>]*>\s*Sources.*?</ul>', ' ', body, flags=re.S | re.I)
    prose = text(body)
    for m in FIG.finditer(prose):
        start = prose.rfind('.', 0, m.start()) + 1
        sentence = prose[start:prose.find('.', m.end()) + 1 if prose.find('.', m.end()) > 0 else len(prose)]
        claim = ''
        for name, url in srcs:
            key = ' '.join(name.split()[:3])
            if key and key.lower() in sentence.lower():
                claim = name
                break
        if not claim:
            for name, url in srcs:
                words = set(w.lower() for w in name.split() if len(w) > 4)
                if words and len(words & set(w.lower() for w in sentence.split())) >= 2:
                    claim = name
                    break
        rows.append((m.group(0).strip(), 'prose', claim or 'UNSOURCED', sentence.strip()[:110]))

    bad = [r for r in rows if r[-2] == 'UNSOURCED' or r[-1] == 'UNSOURCED']
    print('%s\n  figures: %d   unsourced: %d   sources block: %d entries\n'
          % (path, len(rows), len(bad), len(srcs)))
    for r in rows:
        fig, where, claim = r[0], r[1], r[2]
        tail = ('  | ' + r[3]) if len(r) > 3 else ''
        print('  %-14s %-6s %-58s%s' % (fig[:14], where, claim[:58], tail))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
