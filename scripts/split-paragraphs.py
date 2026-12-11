#!/usr/bin/env python3
"""Split paragraphs that run past 60 words (rule 6 of the writing study).

Works on the sentence boundaries that are already there: no words are added or
removed, the paragraph just breaks where the writer already ended a sentence.
A paragraph is regrouped into runs of sentences that stay at or under the limit,
so a 108-word block becomes two or three readable ones.

  python3 scripts/split-paragraphs.py          dry run, shows the worst offenders
  python3 scripts/split-paragraphs.py --fix    rewrite every page
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = re.compile(r'<p\b([^>]*)>(.*?)</p>', re.S)
LIMIT = 45          # target paragraph length; 60 is the hard ceiling
TAG = re.compile(r'<[^>]+>')


def words(html):
    return len(TAG.sub(' ', html).split())


def split_sentences(inner):
    """Split inner HTML at sentence boundaries without touching tags."""
    out, cur, i, in_tag = [], [], 0, False
    while i < len(inner):
        ch = inner[i]
        if ch == '<':
            in_tag = True
        elif ch == '>':
            in_tag = False
        cur.append(ch)
        if not in_tag and ch == '.' and i + 1 < len(inner) and inner[i + 1] == ' ':
            nxt = inner[i + 2:i + 3]
            if nxt and (nxt.isupper() or nxt in '“"\'$'):
                out.append(''.join(cur).strip())
                cur = []
                i += 1                     # skip the space
        i += 1
    tail = ''.join(cur).strip()
    if tail:
        out.append(tail)
    return [s for s in out if s]


def regroup(sentences):
    groups, cur, n = [], [], 0
    for s in sentences:
        w = words(s)
        if cur and n + w > LIMIT:
            groups.append(cur)
            cur, n = [s], w
        else:
            cur.append(s)
            n += w
    if cur:
        groups.append(cur)
    return [' '.join(g) for g in groups]


def main(fix):
    pages = 0
    blocks = 0
    sample = []
    for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        html = io.open(path, encoding='utf-8').read()
        changed = [0]

        def repl(m):
            attrs, inner = m.group(1), m.group(2)
            if words(inner) <= 60:
                return m.group(0)
            sents = split_sentences(inner)
            if len(sents) < 2:
                return m.group(0)
            groups = regroup(sents)
            if len(groups) < 2:
                return m.group(0)
            changed[0] += 1
            if len(sample) < 6:
                sample.append((rel, words(inner), [words(g) for g in groups]))
            return ('</p>\n<p%s>' % attrs).join(['<p%s>' % attrs] + groups) + '</p>'

        # never touch a paragraph inside a table, a card, a related block or a
        # calculator note: those are layout, and a break there breaks the layout
        parts = re.split(r'(<table\b.*?</table>|<div class="tablewrap".*?</div>|'
                         r'<a class="card".*?</a>|<div class="cards">.*?</div>|'
                         r'<div class="list">.*?</div>|<section class="related".*?</section>|'
                         r'<p class="calc-(?:note|warn)".*?</p>)', html, flags=re.S)
        out = []
        for i, part in enumerate(parts):
            out.append(part if i % 2 else P.sub(repl, part))
        new = ''.join(out)
        if new != html:
            pages += 1
            blocks += changed[0]
            if fix:
                io.open(path, 'w', encoding='utf-8').write(new)
    print('long paragraphs split: %d across %d pages%s' % (blocks, pages, '' if fix else ' (dry run)'))
    for rel, w, gs in sample:
        print('  %-52s %d words -> %s' % (rel[:52], w, gs))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
