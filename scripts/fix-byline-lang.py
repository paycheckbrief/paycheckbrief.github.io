#!/usr/bin/env python3
"""The byline speaks the language of the page it sits on.

Run from the repository root:  python3 scripts/fix-byline-lang.py

Twenty-five pages carried the Polish byline ("Autor: ... Zaktualizowano") on
Danish, Portuguese, Norwegian, Swedish and Finnish pages, because one builder
was copied between countries. The page's <html lang> decides the words here.
Re-running changes nothing.
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BY = {
    'en': ('Written by', 'Updated'), 'de': ('Von', 'Aktualisiert'),
    'fr': ('Par', 'Mis &agrave; jour le'), 'nl': ('Door', 'Bijgewerkt'),
    'es': ('Por', 'Actualizado el'), 'it': ('Scritto da', 'Aggiornato il'),
    'pt': ('Por', 'Atualizado em'), 'pl': ('Autor:', 'Zaktualizowano'),
    'sv': ('Av', 'Uppdaterad'), 'da': ('Af', 'Opdateret'),
    'no': ('Av', 'Oppdatert'), 'fi': ('Tekij&auml;:', 'P&auml;ivitetty'),
}
LEAD = re.compile(r'(Written by|Von|Par|Door|Por|Scritto da|Autor:|Tekij&auml;:|Av|Af)(\s*)')
WHEN = re.compile(r'(Updated|Aktualisiert|Mis &agrave; jour le|Bijgewerkt|Actualizado el|Aggiornato il|Atualizado em|Zaktualizowano|Uppdaterad|Opdateret|Oppdatert|P&auml;ivitetty)')
BYLINE = re.compile(r'<(div|p) class="byline"[^>]*>.*?</\1>', re.S)


def fix(m):
    block = m.group(0)
    return block


def main():
    changed = 0
    for path in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True):
        with io.open(path, encoding='utf-8') as fh:
            html = fh.read()
        lang = re.search(r'<html[^>]*lang="([a-z]{2})', html)
        if not lang or lang.group(1) not in BY:
            continue
        by, when = BY[lang.group(1)]
        new = html
        for bm in BYLINE.finditer(html):
            block = bm.group(0)
            fixed = LEAD.sub(lambda mm: by + ' ', block, count=1)
            fixed = WHEN.sub(when, fixed, count=1)
            if fixed != block:
                new = new.replace(block, fixed, 1)
        if new != html:
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(new)
            changed += 1
    print('bylines localised: %d pages' % changed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
