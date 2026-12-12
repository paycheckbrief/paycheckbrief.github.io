#!/usr/bin/env python3
"""Give every page a breadcrumb that matches its real place in the site.

Run from the repository root:  python3 scripts/build-breadcrumbs.py

The trail is derived from the path and the manifest, never typed by hand:
  Home > Calculators > Taxes > Ohio city income tax
  Home > Countries > Germany > Income tax calculator
  Home > Guides > <section> > <page>

The home page and the search tool are the only pages without a trail, because
they are the root and a tool rather than a place in the tree. Anything else
that is missing one gets it, and anything whose trail disagrees with its path
is rewritten, so the count can be reported honestly.
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
CRUMBS = re.compile(r'<nav class="crumbs".*?</nav>', re.S)
TITLE = re.compile(r'<title>(.*?)</title>', re.S)
H1 = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S)
MAIN = '<main id="main">'

COUNTRY = {
    'us': 'United States', 'uk': 'United Kingdom', 'de': 'Germany', 'lu': 'Luxembourg',
    'ch': 'Switzerland', 'ie': 'Ireland', 'nl': 'Netherlands', 'be': 'Belgium',
    'fr': 'France', 'es': 'Spain', 'it': 'Italy', 'pl': 'Poland', 'sv': 'Sweden',
    'dk': 'Denmark', 'no': 'Norway', 'fi': 'Finland', 'pt': 'Portugal', 'at': 'Austria',
}
# Top-level directories that are guides rather than calculators or countries.
GUIDE_SECTIONS = {
    'paycheck': 'Paycheck & cash flow', 'budgeting-systems': 'Budgeting systems',
    'fees-and-banks': 'Fees & banks', 'debt': 'Debt', 'insurance': 'Policies & claims',
    'money-law': 'Rights & rules', 'deductions-and-your-employer': 'Deductions & your employer',
    'insurance-and-paycheck': 'Insurance & your paycheck', 'capital-gains': 'Capital gains',
    'blog': 'Articles', 'guides': 'Guides',
}


# The trail is read by the reader of that page, so its labels are in the page's
# own language. English is the fallback; a label missing here stays English
# rather than turning into a half-translated trail.
L10N = {
    'de': {'Home': 'Startseite', 'Germany': 'Deutschland', 'Austria': 'Österreich', 'Switzerland': 'Schweiz',  'Countries': 'L\u00e4nder', 'Calculators': 'Rechner',
           'Guides': 'Ratgeber', 'States': 'Bundesstaaten', 'About': '\u00dcber uns',
           'Author': 'Autor', 'Local tax': 'Kommunalsteuer'},
    'fr': {'Home': 'Accueil', 'Countries': 'Pays', 'Calculators': 'Calculateurs',
           'Guides': 'Guides', 'States': '\u00c9tats', 'About': '\u00c0 propos',
           'Author': 'Auteur', 'Local tax': 'Imp\u00f4ts locaux', 'Expats': 'Expatri\u00e9s'},
    'nl': {'Home': 'Home', 'Netherlands': 'Nederland', 'Belgium': 'België',  'Countries': 'Landen', 'Calculators': 'Rekenmachines',
           'Guides': 'Gidsen', 'States': 'Staten', 'About': 'Over ons',
           'Author': 'Auteur', 'Local tax': 'Lokale belastingen'},
    'es': {'Home': 'Inicio', 'Spain': 'España',  'Countries': 'Pa\u00edses', 'Calculators': 'Calculadoras',
           'Guides': 'Gu\u00edas', 'States': 'Estados', 'About': 'Acerca de',
           'Author': 'Autor', 'Local tax': 'Impuestos locales', 'Expats': 'Expatriados'},
    'it': {'Home': 'Home', 'Italy': 'Italia',  'Countries': 'Paesi', 'Calculators': 'Calcolatrici',
           'Guides': 'Guide', 'States': 'Stati', 'About': 'Chi siamo',
           'Author': 'Autore', 'Local tax': 'Tributi locali'},
    'pt': {'Home': 'In\u00edcio', 'Countries': 'Pa\u00edses', 'Calculators': 'Calculadoras',
           'Guides': 'Guias', 'States': 'Estados', 'About': 'Sobre',
           'Author': 'Autor', 'Local tax': 'Impostos locais'},
    'pl': {'Home': 'Strona g\u0142\u00f3wna', 'Poland': 'Polska',  'Countries': 'Kraje', 'Calculators': 'Kalkulatory',
           'Guides': 'Poradniki', 'States': 'Stany', 'About': 'O nas',
           'Author': 'Autor', 'Local tax': 'Podatki lokalne'},
    'sv': {'Home': 'Hem', 'Sweden': 'Sverige',  'Countries': 'L\u00e4nder', 'Calculators': 'Kalkylatorer',
           'Guides': 'Guider', 'States': 'Delstater', 'About': 'Om oss',
           'Author': 'F\u00f6rfattare', 'Local tax': 'Lokala skatter'},
    'da': {'Home': 'Forside', 'Denmark': 'Danmark',  'Countries': 'Lande', 'Calculators': 'Beregnere',
           'Guides': 'Guider', 'States': 'Stater', 'About': 'Om',
           'Author': 'Forfatter', 'Local tax': 'Lokale skatter'},
    'no': {'Home': 'Hjem', 'Norway': 'Norge',  'Countries': 'Land', 'Calculators': 'Kalkulatorer',
           'Guides': 'Guider', 'States': 'Stater', 'About': 'Om',
           'Author': 'Forfatter', 'Local tax': 'Lokale skatter'},
    'fi': {'Home': 'Etusivu', 'Finland': 'Suomi',  'Countries': 'Maat', 'Calculators': 'Laskurit',
           'Guides': 'Oppaat', 'States': 'Osavaltiot', 'About': 'Tietoja',
           'Author': 'Tekij\u00e4', 'Local tax': 'Paikalliset verot'},
}


def clean(text):
    text = re.sub(r'<[^>]+>', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def label_for(path, html):
    h1 = H1.search(html)
    if h1:
        return clean(h1.group(1))
    t = TITLE.search(html)
    return clean(t.group(1)).split('|')[0].strip() if t else path


def trail(rel, html):
    parts = rel.split('/')[:-1]          # drop index.html
    if not parts:
        return None                      # the home page
    if parts[0] == 'search':
        return None                      # a tool, not a place
    first = parts[0]
    crumbs = [('Home', BASE + '/')]
    if first == 'calculators':
        crumbs.append(('Calculators', BASE + '/calculators/'))
        g = group_of_url().get(rel)
        if g:
            crumbs.append((g[0], BASE + '/calculators/%s/' % g[1]))
    elif first == 'local-tax':
        crumbs.append(('Calculators', BASE + '/calculators/'))
        crumbs.append(('Local tax', BASE + '/local-tax/'))
    elif first in COUNTRY:
        crumbs.append(('Countries', BASE + '/countries/'))
        crumbs.append((COUNTRY[first], BASE + '/%s/' % first))
    elif first in GUIDE_SECTIONS:
        crumbs.append(('Guides', BASE + '/guides/'))
        crumbs.append((GUIDE_SECTIONS[first], BASE + '/%s/' % first))
    elif first in ('guides',):
        crumbs.append(('Guides', BASE + '/guides/'))
    elif first in ('us', 'countries', 'expats', 'about', 'author', 'states'):
        name = {'us': 'United States', 'countries': 'Countries', 'expats': 'Expats',
                'about': 'About', 'author': 'Author', 'states': 'States'}[first]
        crumbs.append((name, BASE + '/%s/' % first))
    else:
        crumbs.append((first.replace('-', ' ').capitalize(), BASE + '/%s/' % first))
    label = label_for(rel, html)
    # a hub page's title is its section's name, and Home > Calculators > Calculators
    # is a trail that repeats itself
    if len(crumbs) > 1 and label.strip().lower() == crumbs[-1][0].strip().lower():
        crumbs[-1] = (crumbs[-1][0], None)
        return crumbs
    crumbs.append((label, None))
    return crumbs


def group_of_url():
    path = os.path.join(ROOT, 'data/calculators.json')
    out = {}
    if os.path.isfile(path):
        data = json.load(io.open(path, encoding='utf-8'))
        for g in data.get('groups', []):
            slug = g['path'].strip('/').split('/')[-1]
            for c in g.get('calculators', []):
                rel = c['url'].replace(BASE + '/', '').strip('/')
                out[rel + '/index.html'] = (re.sub(r'&amp;', '&', g['name']), slug)
    return out


def groups():
    path = os.path.join(ROOT, 'data/calculators.json')
    out = {}
    if os.path.isfile(path):
        data = json.load(io.open(path, encoding='utf-8'))
        for g in data.get('groups', []):
            slug = g['path'].strip('/').split('/')[-1]
            out[slug] = (re.sub(r'&amp;', '&', g['name']), g['path'])
    return out


def page_exists(url):
    """A crumb links only where a page is actually published."""
    if not url:
        return False
    rel = url.replace('https://paycheckbrief.github.io/', '').strip('/')
    target = os.path.join(ROOT, rel, 'index.html') if rel else os.path.join(ROOT, 'index.html')
    return os.path.isfile(target)


def render(crumbs, lang='en'):
    words = L10N.get(lang, {})
    bits = []
    for i, (name, url) in enumerate(crumbs):
        name = words.get(name, name)
        last = (i == len(crumbs) - 1)
        if last or not page_exists(url):
            bits.append('<span aria-current="page">%s</span>' % name)
        else:
            bits.append('<a href="%s">%s</a>' % (url, name))
    return '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span>/</span> '.join(bits) + '</nav>'


def main():
    total = 0
    have = 0
    added = 0
    fixed = 0
    skipped = []
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith(('assets/', 'search/')):
            continue
        html = io.open(p, encoding='utf-8').read()
        if '<html' not in html:
            continue
        total += 1
        want = trail(rel, html)
        if want is None:
            skipped.append(rel)
            continue
        lang = re.search(r'<html[^>]*lang="([a-z]{2})', html)
        new = render(want, lang.group(1) if lang else 'en')
        m = CRUMBS.search(html)
        if m:
            have += 1
            current = m.group(0)
            # an icon inside a crumb link has no size of its own and renders huge,
            # which breaks the trail across the page; the trail is text only
            if current != new:
                html = html[:m.start()] + new + html[m.end():]
                fixed += 1
                io.open(p, 'w', encoding='utf-8').write(html)
            continue
        if MAIN in html:
            html = html.replace(MAIN, MAIN + '\n' + new, 1)
        else:
            html = re.sub(r'(<body[^>]*>)', r'\1\n' + new, html, count=1)
        io.open(p, 'w', encoding='utf-8').write(html)
        added += 1
        have += 1
    print('breadcrumbs: %d of %d pages carry a trail (%d added, %d rewritten); no trail on %s'
          % (have, total, added, fixed, ', '.join(skipped) if skipped else 'none'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
