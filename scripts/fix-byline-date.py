#!/usr/bin/env python3
"""The date in the byline is written the way its language writes a date.

Run from the repository root:

    python3 scripts/fix-byline-date.py --dry-run   # counts only, writes nothing
    python3 scripts/fix-byline-date.py             # rewrite the pages
    python3 scripts/fix-byline-date.py --only es   # one <html lang>

fix-byline-lang.py put the month into the page's language, which was the big
half of the job. It left the day unmarked, and two languages need a word that
sits between the day and the month:

    Spanish    10 de diciembre de 2026      not 10 diciembre 2026
    Portuguese 10 de dezembro de 2026       not 10 dezembro 2026

and four need a full stop after the day:

    German (Austria too)  10. Dezember 2026     not 10 Dezember 2026
    Danish                10. december 2026     not 10 december 2026
    Norwegian             10. desember 2026     not 10 desember 2026
    Finnish               10. joulukuuta 2026   not 10 joulukuuta 2026

French, Dutch, Italian, Polish and Swedish write the bare form, so they are
left alone. Idempotent: a page already in its own shape is not touched.
"""
import argparse
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ENGLISH = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
           'August', 'September', 'October', 'November', 'December']

MONTHS = {
    'de': ['Januar', 'Februar', 'M\u00e4rz', 'April', 'Mai', 'Juni', 'Juli',
           'August', 'September', 'Oktober', 'November', 'Dezember'],
    'fr': ['janvier', 'f\u00e9vrier', 'mars', 'avril', 'mai', 'juin', 'juillet',
           'ao\u00fbt', 'septembre', 'octobre', 'novembre', 'd\u00e9cembre'],
    'nl': ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli',
           'augustus', 'september', 'oktober', 'november', 'december'],
    'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio',
           'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
    'it': ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno',
           'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
    'pt': ['janeiro', 'fevereiro', 'mar\u00e7o', 'abril', 'maio', 'junho',
           'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'],
    'pl': ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca',
           'lipca', 'sierpnia', 'wrze\u015bnia', 'pa\u017adziernika',
           'listopada', 'grudnia'],
    'sv': ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli',
           'augusti', 'september', 'oktober', 'november', 'december'],
    'da': ['januar', 'februar', 'marts', 'april', 'maj', 'juni', 'juli',
           'august', 'september', 'oktober', 'november', 'december'],
    'no': ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli',
           'august', 'september', 'oktober', 'november', 'desember'],
    'fi': ['tammikuuta', 'helmikuuta', 'maaliskuuta', 'huhtikuuta',
           'toukokuuta', 'kes\u00e4kuuta', 'hein\u00e4kuuta', 'elokuuta',
           'syyskuuta', 'lokakuuta', 'marraskuuta', 'joulukuuta'],
}

# Languages that mark the day with a full stop, and languages that join day
# and month with a word.
DOT = {'de', 'da', 'no', 'fi'}
JOIN = {'es': 'de', 'pt': 'de'}

TIME = re.compile(
    r'(<time datetime="[0-9]{4}-[0-9]{2}-[0-9]{2}">\s*)([0-9]{1,2})(\.?)\s+'
    r'(?:de\s+|de\s+los\s+)?([^\W\d_]+)\s+(?:de\s+)?([0-9]{4})(\s*</time>)',
    re.UNICODE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--only', default=None)
    args = ap.parse_args()

    touched = {}
    for path in sorted(glob.glob(os.path.join(ROOT, '**', 'index.html'),
                                 recursive=True)):
        rel = os.path.relpath(path, ROOT)
        if rel.startswith(('assets/', '.git/')):
            continue
        with io.open(path, encoding='utf-8') as fh:
            html = fh.read()
        lang = re.search(r'<html[^>]*lang="([a-z]{2})', html)
        if not lang:
            continue
        code = lang.group(1)
        if code not in MONTHS:
            continue
        if args.only and code != args.only:
            continue
        names = MONTHS[code]

        real = []

        def swap(m):
            day, month, year = m.group(2), m.group(4), m.group(5)
            if month not in names:
                return m.group(0)
            if code in JOIN:
                body = '%s %s %s %s %s' % (day, JOIN[code], month,
                                           JOIN[code], year)
            elif code in DOT:
                body = '%s. %s %s' % (day, month, year)
            else:
                body = '%s %s %s' % (day, month, year)
            out = m.group(1) + body + m.group(6)
            if out != m.group(0):
                real.append(1)
            return out

        new = TIME.sub(swap, html)
        n = len(real)
        if n:
            touched.setdefault(code, []).append((rel, n))
            if not args.dry_run:
                with io.open(path, 'w', encoding='utf-8') as fh:
                    fh.write(new)

    for code in sorted(touched):
        pages = touched[code]
        print('%-3s %3d pages  e.g. %s' % (code, len(pages), pages[0][0]))
    print('%s: %d pages' % ('would change' if args.dry_run else 'changed',
                            sum(len(v) for v in touched.values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
