#!/usr/bin/env python3
"""Turn narrated arithmetic into sentences (rule 9 of the writing study).

"$60,000 &minus; $15,000 = $45,000" is working notes, not prose. The same fact
written as "$60,000 minus $15,000 leaves $45,000" reads as a sentence, keeps
every figure, and stops the page looking like a spreadsheet was pasted into it.

  python3 scripts/arithmetic-in-prose.py          dry run
  python3 scripts/arithmetic-in-prose.py --fix
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = [
    (re.compile(r'\$([\d,]+)\s*(?:&minus;|−|-)\s*\$([\d,]+)\s*=\s*(<strong>)?\$([\d,]+)'),
     r'$\1 minus $\2 leaves \3$\4'),
    (re.compile(r'\$([\d,]+)\s*(?:&times;|×)\s*([\d.]+)%\s*=\s*(<strong>)?\$([\d,]+)'),
     r'\2% of $\1 is \3$\4'),
    (re.compile(r'\$([\d,]+)\s*\+\s*\$([\d,]+)\s*=\s*(<strong>)?\$([\d,]+)'),
     r'$\1 plus $\2 is \3$\4'),
    (re.compile(r'\s+,\s+which'), ', which'),          # "$2,246 , which" -> "$2,246, which"
]


def main(fix):
    pages = 0
    hits = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        s = io.open(p, encoding='utf-8').read()
        parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<table\b.*?</table>|'
                         r'<div class="tablewrap".*?</div>)', s, flags=re.S)
        out = []
        n = 0
        for i, part in enumerate(parts):
            if i % 2:
                out.append(part)
                continue
            new = part
            for rx, rep in RULES:
                new, k = rx.subn(rep, new)
                n += k
            out.append(new)
        if n:
            pages += 1
            hits += n
            if fix:
                io.open(p, 'w', encoding='utf-8').write(''.join(out))
    print('arithmetic rewritten as sentences: %d across %d pages%s'
          % (hits, pages, '' if fix else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
