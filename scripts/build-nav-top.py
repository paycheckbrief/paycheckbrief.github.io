#!/usr/bin/env python3
"""One top menu on every page: Calculators, Guides, States, Countries, About.

Run from the repository root:  python3 scripts/build-nav-top.py

The menu is written once here and copied into every page, so a link can never
exist on one page and be missing on another. The categories under Calculators
and the count in the search box both come from data/calculators.json, so they
move with the manifest instead of being typed.
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
NAV = re.compile(r'<nav class="nav"[^>]*>.*?</nav>', re.S)
GRID = re.compile(r'<li class="navgrid-wrap">.*?</li>', re.S)


def manifest():
    data = json.load(io.open(os.path.join(ROOT, 'data/calculators.json'), encoding='utf-8'))
    return data


def country_grid(sample):
    m = GRID.search(sample)
    return m.group(0) if m else ''


def build(total, groups, grid):
    items = ''.join(
        '<li><a href="%s/%s/">%s</a></li>'
        % (BASE, g['path'].strip('/'), g['name'].replace('&', '&amp;'))
        for g in groups)
    nav = (
        '<nav class="nav" aria-label="Sections">\n'
        '      <form class="msearchrow" action="/search/" method="get" role="search">'
        '<input type="search" name="q" aria-label="Search the site" '
        'placeholder="Search %d calculators and guides"><button type="submit">Search</button></form>\n'
        '      <div class="navdrop"><a href="%s/calculators/" aria-haspopup="true">Calculators</a>'
        '<ul class="navsub"><li><a href="%s/calculators/all/">All %d calculators</a></li>%s</ul></div>\n'
        '      <a href="%s/guides/">Guides</a>\n'
        '      <a href="%s/us/states/">States</a>\n'
        '      <div class="navdrop"><a href="%s/countries/" aria-haspopup="true">Countries</a>'
        '<ul class="navsub"><li><a href="%s/countries/">All countries</a></li>%s</ul></div>\n'
        '      <a href="%s/about/">About</a>\n'
        '    </nav>'
        % (total, BASE, BASE, total, items, BASE, BASE, BASE, BASE, grid, BASE)
    )
    return nav


def main():
    data = manifest()
    total = data['total']
    groups = data['groups']
    sample = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    grid = country_grid(sample)
    nav = build(total, groups, grid)
    pages = 0
    changed = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        m = NAV.search(html)
        if not m:
            continue
        pages += 1
        if m.group(0) == nav:
            continue
        html = html[:m.start()] + nav + html[m.end():]
        io.open(p, 'w', encoding='utf-8').write(html)
        changed += 1
    print('top menu: written on %d of %d pages (%d rewritten this run); %d calculators, %d categories'
          % (pages, count_pages(), changed, total, len(groups)))
    return 0


def count_pages():
    n = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        if '<html' in io.open(p, encoding='utf-8').read():
            n += 1
    return n


if __name__ == '__main__':
    raise SystemExit(main())
