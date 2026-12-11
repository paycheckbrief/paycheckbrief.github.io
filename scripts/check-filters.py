#!/usr/bin/env python3
"""Every country and topic combination must show something if anything exists.

A calculator with no country of its own belongs to every country, so a filter
that hides it answers a visitor with an empty page that should not be empty.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'calculators/index.html')
ITEM = re.compile(r'<a[^>]*class="[^"]*calc-card[^"]*"[^>]*>', re.I)


def attrs(tag, name):
    m = re.search(r'data-%s="([^"]*)"' % name, tag)
    return m.group(1) if m else ''


def main():
    html = io.open(PAGE, encoding='utf-8').read()
    items = [(attrs(t, 'c'), attrs(t, 'cat')) for t in ITEM.findall(html)]
    if not items:
        print('no calculator cards found on /calculators/')
        return 1
    countries = sorted({c for c, _ in items if c})
    topics = sorted({t for _, cats in items for t in cats.split()})
    empty = []
    wrong = []
    for c in countries:
        for t in topics:
            # the same rule the page uses: no country means every country
            shown = [1 for (ic, cats) in items
                     if (ic == c or ic in ('', 'General')) and t in cats.split()]
            topic_total = [1 for (ic, cats) in items if t in cats.split()]
            if not shown and topic_total:
                wrong.append((c, t, len(topic_total)))
            elif not shown:
                empty.append((c, t))
    print('calculators: %d, countries: %d, topics: %d, combinations: %d'
          % (len(items), len(countries), len(topics), len(countries) * len(topics)))
    for c, t, n in wrong[:20]:
        print('  EMPTY BUT SHOULD NOT BE  %s / %s (%d in topic)' % (c, t, n))
    print('combinations empty with nothing in the topic at all: %d' % len(empty))
    print('combinations empty that should have shown something: %d' % len(wrong))
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main())
