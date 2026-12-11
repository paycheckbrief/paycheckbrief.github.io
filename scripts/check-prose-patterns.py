#!/usr/bin/env python3
"""The pattern failures the study names, counted per page.

  python3 scripts/check-prose-patterns.py          summary counts
  python3 scripts/check-prose-patterns.py --list   every failing page
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = re.compile(r'<h([2-4])[^>]*>(.*?)</h\1>', re.S)
TAG = re.compile(r'<[^>]+>')
YOU = re.compile(r"\b(you|your|you're|yours)\b", re.I)
BANNED = [
    ('quick answer', re.compile(r'Quick answer:', re.I)),
    ('that is why', re.compile(r'\bThat is why\b')),
    ('the part people miss', re.compile(r'\bpart (people|most people) miss\b|\bthe part worth understanding\b', re.I)),
    ('colon heading', None),
]
QUESTION_START = re.compile(r'^(How|What|Why|When|Where|Which|Who|Does|Do|Is|Are|Can|Should|Will|Was|Were)\b', re.I)
ARTICLE = re.compile(r'<p class="lede"')


def text_of(html):
    return re.sub(r'\s+', ' ', TAG.sub(' ', html))


def pages():
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        if ARTICLE.search(html):
            yield rel, html


def main():
    show = '--list' in sys.argv
    n = 0
    you_out = []
    head_long = []
    head_q = []
    quick = []
    banned = []
    colon = []
    for rel, html in pages():
        n += 1
        # FAQ headings are allowed to be questions
        faq_at = html.lower().find('frequently asked questions')
        if faq_at < 0:
            faq_at = html.lower().find('id="faq"')
        for m in HEAD.finditer(html):
            raw = text_of(m.group(2)).strip()
            if not raw:
                continue
            words = len(raw.split())
            in_faq = faq_at > -1 and m.start() > faq_at
            if words > 6:
                head_long.append((rel, raw))
            if QUESTION_START.match(raw) and not in_faq:
                head_q.append((rel, raw))
            if ':' in raw:
                colon.append((rel, raw))
        body = text_of(re.sub(r'<(script|style|nav|header|footer)[^>]*>.*?</\1>', ' ', html, flags=re.S))
        words = len(body.split())
        if words > 300:
            per = 1000.0 * len(YOU.findall(body)) / words
            if not (25 <= per <= 60):
                you_out.append((rel, round(per, 1)))
        if re.search(r'Quick answer:', html, re.I):
            quick.append(rel)
        for name, rx in BANNED:
            if rx and rx.search(body):
                banned.append((rel, name))
    print('article pages: %d' % n)
    print('"you" per 1,000 outside 25 to 60: %d' % len(you_out))
    print('headings over 6 words: %d' % len(head_long))
    print('question headings outside the FAQ: %d' % len(head_q))
    print('pages opening with "Quick answer:": %d' % len(quick))
    print('banned corrective phrases: %d' % len(banned))
    print('headings with a colon: %d' % len(colon))
    if show:
        print('\nlowest "you" density:')
        for rel, v in sorted(you_out, key=lambda x: x[1])[:15]:
            print('  %5.1f  %s' % (v, rel))
        print('\nlongest headings:')
        for rel, h in sorted(head_long, key=lambda x: -len(x[1].split()))[:12]:
            print('  %2d words  %-46s %s' % (len(h.split()), rel[:46], h[:60]))
        print('\nquestion headings:')
        for rel, h in head_q[:12]:
            print('  %-46s %s' % (rel[:46], h[:60]))
        print('\nquick answer pages:')
        for rel in quick[:25]:
            print('  ' + rel)
    return 0


if __name__ == '__main__':
    sys.exit(main())
