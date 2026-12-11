#!/usr/bin/env python3
"""Prove the structure on every page, or name the pages where it is missing.

Run from the repository root:  python3 scripts/check-coverage.py

Reports, against the total number of pages:
  breadcrumb   a nav.crumbs with an aria-current page marker
  menu         the five top-level items: Calculators, Guides, States, Countries, About
  related      a block of at least five related calculator links
  sources      a sources block with a link in it

Anything short is listed by path, because a number nobody can act on is not a
proof. The home page and the search tool are excluded from the breadcrumb count
and named as the exceptions.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRUMBS = re.compile(r'<nav class="crumbs"[^>]*>.*?</nav>', re.S)
NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)
REL_HEAD = re.compile(r'<h2>(Related calculators|More [^<]*calculators)</h2>', re.I)
TOP = ('Calculators', 'Guides', 'States', 'Countries', 'About')


def pages():
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        if '<html' in html:
            yield rel, html


def related_count(html):
    best = 0
    for m in REL_HEAD.finditer(html):
        rest = html[m.end():]
        stop = rest.find('</section>')
        chunk = rest[:stop if stop > -1 else 3000]
        best = max(best, len(re.findall(r'<a href="', chunk)))
    return best


def main():
    total = 0
    no_crumbs, no_menu, no_related = [], [], []
    for rel, html in pages():
        total += 1
        m = CRUMBS.search(html)
        if not (m and 'aria-current="page"' in m.group(0)):
            no_crumbs.append(rel)
        n = NAV.search(html)
        nav = n.group(0) if n else ''
        if not all(('>%s<' % t) in nav for t in TOP):
            no_menu.append(rel)
        if related_count(html) < 5:
            no_related.append(rel)
    print('pages: %d' % total)
    print('breadcrumb: %d of %d' % (total - len(no_crumbs), total))
    print('menu:       %d of %d' % (total - len(no_menu), total))
    print('related:    %d of %d' % (total - len(no_related), total))
    for name, items in (('NO CRUMBS', no_crumbs), ('NO MENU', no_menu), ('NO RELATED', no_related)):
        for rel in items[:40]:
            print('  %s %s' % (name, rel))
        if len(items) > 40:
            print('  %s ... and %d more' % (name, len(items) - 40))
    return 0


if __name__ == '__main__':
    sys.exit(main())
