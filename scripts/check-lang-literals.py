#!/usr/bin/env python3
"""Fail when a page's own language disagrees with English template text.

Run from the repository root:  python3 scripts/check-lang-literals.py

The breadcrumb trail and the onward block are generated from shared templates.
When a template carries an English literal, it lands on every page regardless of
the page's language: a Dutch page whose trail ends "... / Countries / Netherlands"
is the defect this guards against. The check reads the two template regions and
looks for the English words they must never contain on a page in another
language. Page prose is not checked, because a page may quote English words.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LANG = re.compile(r'<html[^>]*\blang="([a-zA-Z-]+)"')
CRUMBS = re.compile(r'<nav class="crumbs".*?</nav>', re.S)
ONWARD = re.compile(r'<!-- onward:start -->.*?<!-- onward:end -->', re.S)

# Words that exist only in the English template. 'Home' is left out on purpose:
# it is the correct word in Dutch and Italian, so it cannot be a signal.
FORBIDDEN = [
    'Countries', 'Calculators', 'Guides', 'States', 'About', 'Author',
    'Local tax', 'Related calculators', 'Next:',
    'Netherlands', 'Germany', 'Austria', 'Switzerland', 'Belgium', 'Spain',
    'Italy', 'Poland', 'Sweden', 'Denmark', 'Norway', 'Finland', 'Portugal',
    'Luxembourg', 'France', 'Ireland', 'Canada', 'Australia', 'United States',
    'United Kingdom',
]

# A name that is spelled the same in the page's language is not a defect.
SAME = {'fr': {'France', 'Luxembourg'}, 'pt': {'Portugal'}, 'nl': set(), 'de': set(),
        'es': set(), 'it': set(), 'pl': set(), 'sv': set(), 'da': set(), 'no': set(),
        'fi': set()}

MANIFEST = os.path.join(ROOT, 'data/calculators.json')


def text_of(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()


problems = []
pages = 0
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    m = LANG.search(html)
    lang = m.group(1).split('-')[0].lower() if m else 'en'
    if lang == 'en':
        continue
    pages += 1
    forbidden = [w for w in FORBIDDEN if w not in SAME.get(lang, set())]
    regions = CRUMBS.findall(html) + ONWARD.findall(html)
    for region in regions:
        body = text_of(region)
        for word in forbidden:
            if re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(word), body):
                problems.append('%s [%s]: "%s" in %s' % (rel, lang, word, body[:120]))

# The meta description is the line a reader sees in a search result, so an
# English one on a French page is the same defect in a different place. The
# manifest cannot be the reference: build-calc-index.py derives it from the
# pages, so it agrees with whatever the page says. The test is the words.
# 'of', 'to', 'for' and 'af' are ordinary words in Dutch, Danish, Norwegian
# and Swedish, so they cannot be signals.
ENGLISH_WORDS = re.compile(r'\b(the|and|what|how|your|with|that|from)\b', re.I)
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    m = LANG.search(html)
    lang = m.group(1).split('-')[0].lower() if m else 'en'
    if lang == 'en':
        continue
    d = re.search(r'<meta name="description" content="([^"]*)"', html)
    if not d:
        problems.append('%s [%s]: no meta description' % (rel, lang))
        continue
    hits = len(ENGLISH_WORDS.findall(d.group(1)))
    if hits >= 2:
        problems.append('%s [%s]: meta description reads English (%d English words): %s'
                        % (rel, lang, hits, d.group(1)[:90]))

# The onward block may only offer calculators of the page's own country: a
# Belgian payroll calculator on a Dutch page is the same defect as an English
# card on a French one. Two cards minimum, or no block at all.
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


CARD = re.compile(r'<a href="https://paycheckbrief\.github\.io/([^"]*)"')
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    m = ONWARD.search(html)
    if not m:
        continue
    listed = re.search(r'<div class="onward-list">(.*?)</div>', m.group(0), re.S)
    cards = CARD.findall(listed.group(1)) if listed else []
    if len(cards) < 2:
        problems.append('%s: onward block carries %d cards' % (rel, len(cards)))
    here = country_of(rel)
    for href in cards:
        there = country_of(href)
        if there != here:
            problems.append('%s [%s]: onward card points at %s (%s)'
                            % (rel, here or 'root', href, there or 'root'))

# Two strings printed one after the other with no separator: "... salary
# (Austria)Sonderzahlungen-Rechner". Two tests, both binary: a closing bracket
# followed straight away by a capital, and a card-native span that does not sit
# behind a space. Lower-case followed by a capital is not a signal on its own,
# because EveryDollar and iPhone are real titles.
GLUE = re.compile(r'\)(?=[A-Z\u00c0-\u00de])')
NATIVE = '<span class="card-native">'
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    for raw in re.findall(r'<h3[^>]*>(.*?)</h3>', html, re.S):
        title = re.sub(r'<[^>]+>', '', raw).strip()
        if GLUE.search(title):
            problems.append('%s: card title runs two strings together: %s' % (rel, title[:100]))
        elif NATIVE in raw:
            before = raw.split(NATIVE)[0]
            if before and not before[-1].isspace():
                problems.append('%s: card title runs into its native title: %s' % (rel, title[:100]))

# A date is generated, not typed, so it escaped the literal check: a Spanish page
# rendered "Actualizado el 10 December 2026". On a page in another language, an
# English month inside a date is the same defect as an English heading.
def _local_months():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        '_byline', os.path.join(ROOT, 'scripts/fix-byline-lang.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {lang: dict(zip(mod.EN_MONTHS, names)) for lang, names in mod.MONTHS.items()}


try:
    LOCAL_MONTHS = _local_months()
except Exception:
    LOCAL_MONTHS = {}

MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December')
EN_DATE = re.compile(r'\b(?:\d{1,2}\s+)?(%s)\s+\d{4}\b|\b\d{1,2}\s+(%s)\b'
                     % ('|'.join(MONTHS), '|'.join(MONTHS)))
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    m = LANG.search(html)
    lang = m.group(1).split('-')[0].lower() if m else 'en'
    if lang == 'en':
        continue
    text_only = re.sub(r'<[^>]+>', ' ', html)
    for hit in EN_DATE.finditer(text_only):
        month = hit.group(1) or hit.group(2)
        # November is November in German, French, Dutch, Swedish and Danish, so
        # a month that is spelled the same in the page's language is not a hit.
        if LOCAL_MONTHS.get(lang, {}).get(month, '').lower() == month.lower():
            continue
        problems.append('%s [%s]: English month in a date: "%s"' % (rel, lang, hit.group(0)))

# The month alone is not enough: localising it left the day unmarked, so Spanish
# read "10 diciembre 2026" instead of "10 de diciembre de 2026", and German,
# Danish, Norwegian and Finnish lost the full stop after the day. The whole
# shape is checked here, per language, against the table fix-byline-date.py
# writes with.
TIME_EL = re.compile(r'<time datetime="(\d{4})-(\d{2})-(\d{2})">\s*([^<]*?)\s*</time>')
DOT = {'de', 'da', 'no', 'fi'}
JOIN = {'es': 'de', 'pt': 'de'}
for path in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if rel.startswith(('assets/', 'search/')):
        continue
    html = io.open(path, encoding='utf-8').read()
    m = LANG.search(html)
    lang = m.group(1).split('-')[0].lower() if m else 'en'
    if lang == 'en' or lang not in LOCAL_MONTHS:
        continue
    names = list(LOCAL_MONTHS[lang].values())
    for hit in TIME_EL.finditer(html):
        year, month, day, shown = hit.groups()
        shown = ' '.join(shown.split())
        month_name = names[int(month) - 1]
        d = str(int(day))
        if lang in JOIN:
            want = '%s %s %s %s %s' % (d, JOIN[lang], month_name, JOIN[lang], year)
        elif lang in DOT:
            want = '%s. %s %s' % (d, month_name, year)
        else:
            want = '%s %s %s' % (d, month_name, year)
        if shown and shown != want:
            problems.append('%s [%s]: date reads "%s", this language writes "%s"'
                            % (rel, lang, shown, want))

print('language literals: %d non-English pages checked, %d problems' % (pages, len(problems)))
for p in problems[:40]:
    print('  ', p)
if problems:
    sys.exit(1)
