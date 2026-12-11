#!/usr/bin/env python3
"""Rule 1 of the writing study: byline and date above the first paragraph, in words.

Moves each page's byline block to just after the h1, writes the date out in words
instead of an ISO string, drops the "N min read" tag, and deletes the
"Every figure and rule on this page has a source" banner (rule 11 says to).

Idempotent: a page that already complies is left alone.
"""
import glob
import io
import os
import re
import sys
import datetime

TODAY = datetime.date.today()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']
BYLINE = re.compile(r'[ \t]*<div class="byline">.*?</div>\n', re.S)
H1 = re.compile(r'</h1>\n')
DATE_ISO = re.compile(r'<time datetime="(\d{4})-(\d{2})-(\d{2})">[^<]*</time>')
DATE_WORDS = re.compile(r'(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})')
SOURCELINE = re.compile(r'[ \t]*<p class="sourceline">.*?</p>\n', re.S)
READTIME = re.compile(r'[ \t]*<span>[^<]*\d+\s*min read[^<]*</span>\n')


def words_date(m):
    y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
    return '<time datetime="%s-%s-%s">%d %s %s</time>' % (y, m.group(2), m.group(3), d, MONTHS[mo - 1], y)


def fix(path):
    html = io.open(path, encoding='utf-8').read()
    orig = html
    html = SOURCELINE.sub('', html)
    m = BYLINE.search(html)
    if m:
        block = m.group(0)
        html = html[:m.start()] + html[m.end():]
        block = READTIME.sub('', block)
        block = DATE_ISO.sub(words_date, block)
        block = DATE_WORDS.sub(lambda x: '%d %s %s' % (int(x.group(1)), x.group(2), x.group(3)), block)
        # one line of byline, not a stack of spans: "By X · Updated 10 December 2026."
        spans = re.findall(r'<span>(.*?)</span>', block, re.S)
        if spans:
            inner = ' &middot; '.join(s.strip() for s in spans if s.strip())
            block = '<div class="byline">%s</div>\n' % inner
        h = H1.search(html)
        if h:
            html = html[:h.end()] + '    ' + block.lstrip() + html[h.end():]
        else:
            return False
    elif '<p class="lede">' in html:
        # an article page with no byline at all: date it with the day this ran
        h = H1.search(html)
        if h:
            block = ('<div class="byline">By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">'
                     'Mohamed Ahmed</a> &middot; Updated %d %s %d</div>\n'
                     % (TODAY.day, MONTHS[TODAY.month - 1], TODAY.year))
            html = html[:h.end()] + '    ' + block + html[h.end():]
        else:
            return False
    if html != orig:
        io.open(path, 'w', encoding='utf-8').write(html)
        return True
    return False


def main():
    changed = 0
    pages = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        pages += 1
        if fix(p):
            changed += 1
    print('byline moved on %d of %d pages' % (changed, pages))
    return 0


if __name__ == '__main__':
    sys.exit(main())
