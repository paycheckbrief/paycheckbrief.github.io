#!/usr/bin/env python3
"""Five related calculators under every calculator, chosen by category and country.

Run from the repository root:  python3 scripts/build-related.py

The candidates come from the group pages, which are the list of record, so a
related block can only ever link to a calculator that exists and is listed.
Same category first, then the same country inside that category, then the rest
of the category in manifest order. The page itself is never in its own list.
"""
import glob
import io
import json
import os
import re
from textutil import shorten

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
CARD = re.compile(r'<a class="card" href="([^"]+)"(?: data-c="([^"]*)")?(?: data-cat="([^"]*)")?>'
                  r'<h3>(.*?)</h3><p>(.*?)</p>', re.S)
RELATED = re.compile(r'<section class="related[^"]*"[^>]*>\s*<div class="wrap">\s*<h2>(?:Related|More)[^<]*</h2>', re.I)
HAS_RELATED = re.compile(r'<h2>(Related calculators|More [^<]*calculators)</h2>', re.I)
ANCHOR = re.compile(r'<!-- onward:start -->|</main>')


def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def load_cards():
    cards = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'calculators', '*', 'index.html'))):
        group = os.path.basename(os.path.dirname(p))
        html = io.open(p, encoding='utf-8').read()
        for m in CARD.finditer(html):
            url, country, cat, title, desc = m.groups()
            cards.append({'url': url, 'country': country or '', 'group': cat or group,
                          'title': clean(title), 'desc': clean(desc)})
    seen = set()
    out = []
    for c in cards:
        if c['url'] in seen:
            continue
        seen.add(c['url'])
        out.append(c)
    return out


SECTION_GROUP = {
    'paycheck': 'salary', 'budgeting-systems': 'salary', 'fees-and-banks': 'fees',
    'debt': 'loans', 'insurance': 'retirement', 'money-law': 'tax',
    'deductions-and-your-employer': 'tax', 'insurance-and-paycheck': 'retirement',
    'capital-gains': 'tax', 'blog': 'salary', 'guides': 'salary',
    'local-tax': 'tax', 'expats': 'salary', 'about': 'salary', 'author': 'salary',
    'calculators': 'salary', 'us': 'salary', 'countries': 'salary',
}
COUNTRIES = ('us', 'uk', 'de', 'lu', 'ch', 'ie', 'nl', 'be', 'fr', 'es', 'it', 'pl',
             'sv', 'dk', 'no', 'fi', 'pt', 'at')


def guess_group(rel, group_of, url):
    g = group_of.get(url)
    if g:
        return g
    first = rel.split('/')[0]
    if first in COUNTRIES:
        return 'country:' + first
    return SECTION_GROUP.get(first, 'salary')


def own_url(rel):
    return BASE + '/' + rel.replace('/index.html', '/').replace('index.html', '')


def pick(cards, url, group, country):
    same = [c for c in cards if c['group'] == group and c['url'] != url]
    same.sort(key=lambda c: (0 if country and c['country'] == country else 1, c['url']))
    chosen = same[:5]
    if len(chosen) < 5:
        for fb in ('salary', 'taxes', 'savings'):
            extra = [c for c in cards if c['group'] == fb and c['url'] != url and c not in chosen]
            chosen += extra[:5 - len(chosen)]
            if len(chosen) >= 5:
                break
    if len(chosen) < 5:
        extra = [c for c in cards if c['url'] != url and c not in chosen]
        chosen += extra[:5 - len(chosen)]
    return chosen


def render(chosen):
    items = ''.join(
        '<a href="%s"><h3>%s</h3><p>%s</p><div class="meta">Calculator</div></a>'
        % (c['url'], c['title'], shorten(c['desc'], 180)) for c in chosen)
    return ('<section class="related"><div class="wrap"><h2>Related calculators</h2>'
            '<div class="list">%s</div></div></section>\n' % items)


def main():
    cards = load_cards()
    by_url = {c['url']: c for c in cards}
    data = json.load(io.open(os.path.join(ROOT, 'data/calculators.json'), encoding='utf-8'))
    group_of = {}
    for g in data['groups']:
        for c in g['calculators']:
            group_of[c['url']] = g['id']
    pages = 0
    had = 0
    added = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        if '<html' not in html:
            continue
        pages += 1
        if HAS_RELATED.search(html):
            m0 = HAS_RELATED.search(html)
            rest = html[m0.end():]
            stop = rest.find('</section>')
            chunk = rest[:stop if stop > -1 else 3000]
            n_links = len(re.findall(r'<a href="', chunk))
            if n_links >= 5:
                had += 1
                continue
            url0 = own_url(rel)
            g0 = guess_group(rel, group_of, url0)
            if g0.startswith('country:'):
                continue
            extra = pick(cards, url0, g0, by_url.get(url0, {}).get('country', ''))[:5 - n_links]
            if not extra:
                continue
            add = ''.join('<a href="%s"><h3>%s</h3><p>%s</p><div class="meta">Calculator</div></a>'
                          % (c['url'], c['title'], shorten(c['desc'], 180)) for c in extra)
            cut = m0.end() + stop
            html = html[:cut] + add + html[cut:]
            io.open(p, 'w', encoding='utf-8').write(html)
            added += 1
            had += 1
            continue
        url = own_url(rel)
        group = guess_group(rel, group_of, url)
        country = by_url.get(url, {}).get('country', '')
        if group.startswith('country:'):
            cc = group.split(':', 1)[1]
            pool = [c for c in cards if c['url'].startswith(BASE + '/' + cc + '/') and c['url'] != url]
            chosen = pool[:5]
            if len(chosen) < 5:
                chosen += [c for c in pick(cards, url, 'salary', '') if c not in chosen][:5 - len(chosen)]
        else:
            chosen = pick(cards, url, group, country)
        if len(chosen) < 5:
            continue
        block = render(chosen)
        m = ANCHOR.search(html)
        if not m:
            continue
        html = html[:m.start()] + block + html[m.start():]
        io.open(p, 'w', encoding='utf-8').write(html)
        added += 1
        had += 1
    print('related blocks: %d of %d pages carry one (%d added this run)' % (had, pages, added))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
