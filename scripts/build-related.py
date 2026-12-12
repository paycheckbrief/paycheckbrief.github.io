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
from textutil import shorten, clause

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
        % (c['url'], c['title'], clause(c['desc'], 200)) for c in chosen)
    return ('<section class="related"><div class="wrap"><h2>Related calculators</h2>'
            '<div class="list">%s</div></div></section>\n' % items)


LANG_ATTR = re.compile(r'<html[^>]*\blang="([a-zA-Z-]+)"')


def page_lang(html):
    m = LANG_ATTR.search(html)
    return m.group(1).split('-')[0].lower() if m else 'en'


H3 = re.compile(r'<h3[^>]*>(.*?)</h3>', re.S)
# The card heading prints the English title and then the page's own title in a
# span. Without a separator the two read as one word: "... (Austria)Sonderzah-
# lungen-Rechner". Repair what an older run already wrote.
GLUE = re.compile(r'\)(?=[A-Z\u00c0-\u00de])')


def repair_glued(html):
    def fix(m):
        return '<h3%s>%s</h3>' % ('', GLUE.sub(') ', m.group(1)))
    return H3.sub(lambda m: '<h3>' + GLUE.sub(') ', m.group(1)) + '</h3>', html)


COUNTRY_CODES = ('us', 'uk', 'de', 'lu', 'ch', 'ie', 'nl', 'be', 'fr', 'es', 'it',
                 'pl', 'sv', 'dk', 'no', 'fi', 'pt', 'at')


COUNTRY_PREFIX = {'canada': 'ca', 'canada-paycheck-calculator': 'ca',
                  'australia-paycheck-calculator': 'au', 'australia-stamp-duty': 'au',
                  'australia-payroll-tax': 'au', 'new-zealand': 'nz'}


def country_of(rel):
    first = rel.split('/')[0]
    if first in COUNTRY_PREFIX:
        return COUNTRY_PREFIX[first]
    return first if first in COUNTRY_CODES else ''


# The Sources block uses the same section class, so this must match the
# related block by its heading and nothing else.
RELATED_SECTION = re.compile(
    r'<section class="related"><div class="wrap"><h2>Related calculators</h2>.*?</section>\s*',
    re.S)



def drop_legacy_lists(html):
    """Older pages carry a second "Related calculators" list inside the Sources
    section, without a section of its own. Rebuilding the block would leave two
    headings on the page, so the old list goes first. The list is a div that
    contains divs, so it is closed by counting."""
    out = html
    while True:
        i = out.find('<h2>Related calculators</h2>')
        if i < 0:
            return out
        j = out.find('<div class="list">', i)
        if j < 0:
            return out
        k = j + len('<div class="list">')
        depth = 1
        while k < len(out) and depth:
            nxt_open = out.find('<div', k)
            nxt_close = out.find('</div>', k)
            if nxt_close < 0:
                return out
            if 0 <= nxt_open < nxt_close:
                depth += 1
                k = nxt_open + 4
            else:
                depth -= 1
                k = nxt_close + 6
        out = out[:i] + out[k:]


def choose(pool, url, group, country):
    """Up to five cards, same group first, then the rest of the country's own
    calculators, in a fixed order so a run either changes nothing or changes it
    once."""
    same = [c for c in pool if c['group'] == group and c['url'] != url]
    same.sort(key=lambda c: (0 if country and c['country'] == country else 1, c['url']))
    chosen = same[:5]
    if len(chosen) < 5:
        rest = sorted((c for c in pool if c['url'] != url and c not in chosen),
                      key=lambda c: c['url'])
        chosen += rest[:5 - len(chosen)]
    return chosen[:5]


def main():
    cards = load_cards()
    data = json.load(io.open(os.path.join(ROOT, 'data/calculators.json'), encoding='utf-8'))
    group_of = {}
    for g in data['groups']:
        for c in g['calculators']:
            group_of[c['url']] = g['id']

    by_country = {}
    for c in cards:
        by_country.setdefault(country_of(c['url'].replace(BASE + '/', '').strip('/')), []).append(c)

    pages = 0
    with_block = 0
    written = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        if '<html' not in html:
            continue
        pages += 1
        before = html
        html = RELATED_SECTION.sub('', html) if RELATED_SECTION.search(html) else html
        html = drop_legacy_lists(html)

        if page_lang(html) == 'en':
            here = country_of(rel)
            pool = by_country.get(here, [])
            chosen = choose(pool, own_url(rel), guess_group(rel, group_of, own_url(rel)), here) \
                if len(pool) >= 2 else []
            if chosen:
                anchor = ANCHOR.search(html)
                if anchor:
                    html = html[:anchor.start()] + render(chosen) + html[anchor.start():]
                    with_block += 1
        if html != before:
            io.open(p, 'w', encoding='utf-8').write(html)
            written += 1
    print('related blocks: %d of %d pages carry one (%d pages rewritten this run)'
          % (with_block, pages, written))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
