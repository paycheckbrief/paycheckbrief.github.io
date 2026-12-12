#!/usr/bin/env python3
"""No card description may end mid-word.

A card whose text was cut by a character slice ends in the middle of a word
("the Texas Constitutio"). This repairs any card paragraph that ends without
terminal punctuation: it cuts at the last word boundary and adds an ellipsis.
It also fails the build if anything is still cut.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD = re.compile(r'(<a class="card"[^>]*>.*?<p[^>]*>)(.*?)(</p>)', re.S)
# The homepage and the hub pages use a second card shape, whose description sits
# in its own paragraph.
CARD2 = re.compile(r'(<p class="cc-desc">)(.*?)(</p>)', re.S)
# Third place the same helper is used: a link label cut with an ellipsis.
LINK = re.compile(r'(<a\b[^>]*>)([^<>]{12,}?\u2026)(</a>)')
TERMINAL = ('.', '!', '?', ':', ')')


def repair(text):
    text = text.strip()
    if not text:
        return text, False
    # An ellipsis in the middle of a phrase reads as broken text. Take it off
    # and close the sentence, so the card ends where a reader expects.
    if text.endswith('…'):
        text = text[:-1].rstrip(' ,;:-')
    if text.endswith(TERMINAL):
        return text, False
    cut = text.rstrip(' ,;:-')
    if ' ' in cut:
        cut = cut[:cut.rfind(' ')].rstrip(' ,;:-')
    return cut + '.', True


def main(fix):
    changed = 0
    bad = []
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        html = io.open(p, encoding='utf-8').read()
        out = []
        pos = 0
        for m in list(CARD.finditer(html)) + list(CARD2.finditer(html)) + list(LINK.finditer(html)):
            text = m.group(2)
            new, did = repair(text)
            if not did and text.endswith('\u2026'):
                new, did = text[:-1].rstrip(' ,;:-') + '.', True
            if did:
                changed += 1
                if not fix:
                    bad.append((rel, m.group(2)[-40:]))
                out.append(html[pos:m.start(2)])
                out.append(new)
                pos = m.end(2)
        if out:
            out.append(html[pos:])
            if fix:
                io.open(p, 'w', encoding='utf-8').write(''.join(out))
    if fix:
        print('card descriptions cut mid-word, repaired: %d' % changed)
        return 0
    for rel, tail in bad[:20]:
        print('  CUT  %-46s ...%s' % (rel[:46], tail))
    print('card descriptions ending mid-word: %d' % len(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
