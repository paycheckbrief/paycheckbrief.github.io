#!/usr/bin/env python3
"""Give every calculator page an onward block: related calculators and a next step.

Run from the repository root:  python3 scripts/build-onward.py

Every calculator listed in data/calculators.json gets, before </main>, a block
of up to six related calculators from its own group and one next step. The
links are built from the manifest, so a page can only ever point at a page that
exists, never at itself, and the block moves when the list moves.

A page that already carries six or more links to other calculators is left
alone: it is not a dead end. Re-running changes nothing.
"""
import glob
import io
import json
import os
import re
from textutil import shorten, clause

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
START = "<!-- onward:start -->"
END = "<!-- onward:end -->"
MIN_LINKS = 6
BLOCK = 6

manifest = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
group_of = {}
order = {}
for g in manifest["groups"]:
    for i, c in enumerate(g["calculators"]):
        group_of[c["url"]] = g
        order[c["url"]] = i

GROUP_NAME = {g["id"]: g["name"] for g in manifest["groups"]}

# The block is read at the bottom of the page it sits on, so it may only offer
# calculators written in that page's own language. A French reader offered a US
# calculator in English is worse than a page with no onward block: the card text
# cannot be translated, because the calculator itself is American.
LANG_ATTR = re.compile(r'<html[^>]*\blang="([a-zA-Z-]+)"')


def page_lang(html):
    m = LANG_ATTR.search(html)
    return m.group(1).split('-')[0].lower() if m else 'en'


_h1_re = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S)
_desc_re = re.compile(r'<meta name="description" content="([^"]*)"')


def card_text(x, lang):
    """The card's title and text in its own language. The manifest titles are
    English even for the French and German pages, so a page in another language
    is described from its own heading and its own meta description."""
    if lang == 'en':
        return x["title"], clause(x["desc"], 150)
    try:
        html = io.open(os.path.join(ROOT, path_of(x["url"])), encoding="utf-8").read()
    except (IOError, OSError):
        return x["title"], clause(x["desc"], 150)
    h1 = _h1_re.search(html)
    d = _desc_re.search(html)
    title = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else x["title"]
    desc = d.group(1).strip() if d else x["desc"]
    return title, clause(desc, 150)


_lang_cache = {}


def lang_of(rel):
    """A calculator's language, read from its own <html lang>. A missing file or
    a missing attribute is treated as English, which is the site default."""
    if rel not in _lang_cache:
        full = os.path.join(ROOT, rel)
        try:
            _lang_cache[rel] = page_lang(io.open(full, encoding="utf-8").read(4000))
        except (IOError, OSError):
            _lang_cache[rel] = 'en'
    return _lang_cache[rel]


# "More calculators" in the page's language. A language missing here falls back
# to the localised word for calculators already used in the breadcrumbs, never
# to the English sentence.
MORE = {
    'de': 'Weitere Rechner', 'fr': "D'autres calculateurs", 'nl': 'Meer rekenmachines',
    'es': 'M\u00e1s calculadoras', 'it': 'Altre calcolatrici', 'pt': 'Mais calculadoras',
    'pl': 'Wi\u0119cej kalkulator\u00f3w', 'sv': 'Fler kalkylatorer', 'da': 'Flere beregnere',
    'no': 'Flere kalkulatorer', 'fi': 'Lis\u00e4\u00e4 laskureita',
}
CALC_WORD = {
    'de': 'Rechner', 'fr': 'Calculateurs', 'nl': 'Rekenmachines', 'es': 'Calculadoras',
    'it': 'Calcolatrici', 'pt': 'Calculadoras', 'pl': 'Kalkulatory', 'sv': 'Kalkylatorer',
    'da': 'Beregnere', 'no': 'Kalkulatorer', 'fi': 'Laskurit',
}


COUNTRY_CODES = ('us', 'uk', 'de', 'lu', 'ch', 'ie', 'nl', 'be', 'fr', 'es', 'it',
                 'pl', 'sv', 'dk', 'no', 'fi', 'pt', 'at')


COUNTRY_PREFIX = {'canada': 'ca', 'canada-paycheck-calculator': 'ca',
                  'australia-paycheck-calculator': 'au', 'australia-stamp-duty': 'au',
                  'australia-payroll-tax': 'au', 'new-zealand': 'nz'}


def country_of(rel):
    """The country a page belongs to, from its path. A page at the root belongs
    to no country, and the root pages are the ones written for the US reader."""
    first = rel.split('/')[0]
    if first in COUNTRY_PREFIX:
        return COUNTRY_PREFIX[first]
    return first if first in COUNTRY_CODES else ''


def path_of(url):
    """The file a manifest url lives in. The homepage is base + "/" and is
    index.html at the root, not "/index.html", which os.path.join would treat as
    an absolute path and never find."""
    rel = url.replace(BASE, "").strip("/")
    return rel + "/index.html" if rel else "index.html"


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).strip()


added = 0
skipped = 0
dropped = []
missing = []
no_main = []
handled = set()
for g in manifest["groups"]:
    for c in g["calculators"]:
        rel = path_of(c["url"])
        handled.add(rel)
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            missing.append(rel)
            continue
        html = io.open(full, encoding="utf-8").read()
        had_block = START in html
        if START in html:
            html = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
        # removing a block leaves its blank lines behind, so every run used to add
        # one. Normalise the gap before </main> so a re-run changes nothing.
        html = re.sub(r"[ \t]*\n(?:[ \t]*\n)*[ \t]*(</main>)", r"\n\1", html)

        main = re.search(r'<main id="main">.*?</main>', html, re.S)
        if not main:
            no_main.append(rel)
            continue
        lang = page_lang(html)
        linked = set(re.findall(r'href="(%s/[^"]*)"' % re.escape(BASE), main.group(0)))
        country = country_of(rel)
        others = [x for x in g["calculators"]
                  if x["url"] != c["url"] and lang_of(path_of(x["url"])) == lang
                  and country_of(path_of(x["url"])) == country]
        if len(others) < 2:
            # A country with fewer than two calculators of its own gets no block:
            # a Belgian payroll calculator on a Dutch page costs more trust than
            # an empty space does.
            dropped.append(rel)
            if had_block:
                io.open(full, "w", encoding="utf-8").write(html)
            continue
        already = len([u for u in linked if u in order])
        if already >= MIN_LINKS:
            skipped += 1
            if had_block:      # a stale block still has to go
                io.open(full, "w", encoding="utf-8").write(html)
            continue

        picks = [x for x in others if x["url"] not in linked][:BLOCK]
        if not picks:
            picks = others[:BLOCK]
        if not picks:
            # Nothing to offer in this page's language yet. No block, and no
            # English fallback.
            dropped.append(rel)
            if had_block:
                io.open(full, "w", encoding="utf-8").write(html)
            continue
        rows = "".join(
            '<a href="%s"><strong>%s</strong><span>%s</span></a>'
            % ((x["url"],) + card_text(x, lang)) for x in picks)
        hub = BASE + "/" + g["path"]
        if lang == 'en':
            head = "More %s calculators" % GROUP_NAME[g["id"]].lower()
            tail = ('<p class="onward-next">Next: <a href="%s">all %d %s calculators</a>, '
                    'with the rules each one runs on.</p>' % (hub, g["count"], GROUP_NAME[g["id"]].lower()))
        else:
            # The group hub is an English page, so the next step is not offered
            # here. The heading is in the page's own language.
            head = MORE.get(lang) or CALC_WORD.get(lang) or GROUP_NAME[g["id"]]
            tail = ''
        block = (START + '\n<section class="related-onward">'
                 '<h2>%s</h2>'
                 '<div class="onward-list">%s</div>'
                 '%s</section>\n' % (head, rows, tail) + END + "\n")
        html = html[:main.end() - len("</main>")] + block + html[main.end() - len("</main>"):]
        io.open(full, "w", encoding="utf-8").write(html)
        added += 1

# Pages outside the manifest - articles, hubs, country pages - can still carry a
# block from an older run, which is how a US card ended up on a French article.
# Re-render each one in its own language, or take it off when that language has
# nothing to offer yet. Never an English fallback.
ALL = [c for g in manifest["groups"] for c in g["calculators"]]
rebuilt = 0
removed = []
for full in sorted(glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True)):
    rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
    if rel.startswith(("assets/", "search/")) or rel in handled:
        continue
    html = io.open(full, encoding="utf-8").read()
    if START not in html:
        continue
    lang = page_lang(html)
    stripped = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
    stripped = re.sub(r"[ \t]*\n(?:[ \t]*\n)*[ \t]*(</main>)", r"\n\1", stripped)
    main = re.search(r'<main id="main">.*?</main>', stripped, re.S)
    picks = []
    if main:
        linked = set(re.findall(r'href="(%s/[^"]*)"' % re.escape(BASE), main.group(0)))
        country = country_of(rel)
        cand = [x for x in ALL if lang_of(path_of(x["url"])) == lang
                and country_of(path_of(x["url"])) == country]
        if len(cand) < 2:
            cand = []
        picks = [x for x in cand if x["url"] not in linked][:BLOCK] or cand[:BLOCK]
    if picks and main:
        rows = "".join(
            '<a href="%s"><strong>%s</strong><span>%s</span></a>'
            % ((x["url"],) + card_text(x, lang)) for x in picks)
        head = MORE.get(lang) or CALC_WORD.get(lang) or "More calculators"
        block = (START + '\n<section class="related-onward"><h2>%s</h2>'
                 '<div class="onward-list">%s</div></section>\n' % (head, rows) + END + "\n")
        stripped = (stripped[:main.end() - len("</main>")] + block
                    + stripped[main.end() - len("</main>"):])
        rebuilt += 1
    else:
        removed.append(rel)
    io.open(full, "w", encoding="utf-8").write(stripped)

# Last pass: a block left by an older run can break today's rule - one card, or a
# card from another country. Take it off rather than leave it.
CARD = re.compile(r'<a href="https://paycheckbrief\.github\.io/([^"]*)"')
cleaned = 0
for full in sorted(glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True)):
    rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
    if rel.startswith(("assets/", "search/")):
        continue
    html = io.open(full, encoding="utf-8").read()
    m = re.search(re.escape(START) + r".*?" + re.escape(END), html, re.S)
    if not m:
        continue
    listed = re.search(r'<div class="onward-list">(.*?)</div>', m.group(0), re.S)
    cards = CARD.findall(listed.group(1)) if listed else []
    here = country_of(rel)
    bad = len(cards) < 2 or any(country_of(h) != here for h in cards)
    if not bad:
        continue
    html = html[:m.start()] + html[m.end():]
    html = re.sub(r"[ \t]*\n(?:[ \t]*\n)*[ \t]*(</main>)", r"\n\1", html)
    io.open(full, "w", encoding="utf-8").write(html)
    cleaned += 1

print("onward blocks taken off by the country rule: %d" % cleaned)
print("onward blocks added: %d, pages already linked enough: %d" % (added, skipped))
print("outside the manifest: rebuilt in the page's language %d, taken off %d" % (rebuilt, len(removed)))
for rel in removed:
    print("   off:", rel)
if dropped:
    print("pages with no same-language calculators, block left off: %d" % len(dropped))
    for rel in dropped:
        print("  ", rel)
if no_main:
    print("pages with no <main id=\"main\">, left alone: %d" % len(no_main))
    for rel in no_main[:10]:
        print("  ", rel)
if missing:
    print("MISSING PAGES: %d" % len(missing))
    for rel in missing[:20]:
        print("  ", rel)
    raise SystemExit("the manifest lists %d pages that are not on disk" % len(missing))
