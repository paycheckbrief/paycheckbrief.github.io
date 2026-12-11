#!/usr/bin/env python3
"""Address the reader as "you" where the prose describes them in the third person.

Rule 7 of the writing study: ban "a single filer", "the taxpayer", "an employee"
where "you" is what we mean. This is the conservative half of that rule: it only
rewrites noun phrases that can only mean the person reading the page, and leaves
sentences about employers, states or other people alone.

  python3 scripts/address-the-reader.py          dry run
  python3 scripts/address-the-reader.py --fix
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [
    (r'\bThe taxpayer\b', 'You'),
    (r'\bthe taxpayer\b', 'you'),
    (r'\bA taxpayer\b', 'You'),
    (r'\ba taxpayer\b', 'you'),
    (r'\bThe filer\b', 'You'),
    (r'\bthe filer\b', 'you'),
    (r'\bA single filer\b', 'You, filing single,'),
    (r'\bthe person reading this\b', 'you'),
    (r'\bThe reader\b', 'You'),
    (r'\bthe reader\b', 'you'),
    # the reader's own money, described as if it belonged to nobody
    (r'\bThe (take-home|state line|federal line|withholding|refund|bill|paycheck|paycheque)\b', r'Your \1'),
    (r'\bthe (take-home|state line|federal line|refund|bill|paycheck|paycheque)\b', r'your \1'),
    (r'\bA (take-home|refund|bill)\b', r'Your \1'),
    # verbs that hand money to somebody: that somebody is the reader
    (r'\bleaves \$', 'leaves you $'),
    (r'\bcosts \$', 'costs you $'),
    (r'\bgives \$', 'gives you $'),
    (r'\bkeeps \$', 'keeps you $'),
]


def main(fix):
    pages = 0
    total = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        s = io.open(p, encoding='utf-8').read()
        parts = re.split(r'(<script\b.*?</script>|<table\b.*?</table>|<div class="tablewrap".*?</div>|'
                         r'<p class="calc-(?:note|warn)".*?</p>)', s, flags=re.S)
        n = 0
        out = []
        for i, part in enumerate(parts):
            if i % 2:
                out.append(part)
                continue
            new = part
            for pat, rep in PAIRS:
                new, k = re.subn(pat, rep, new)
                n += k
            out.append(new)
        if n:
            pages += 1
            total += n
            if fix:
                io.open(p, 'w', encoding='utf-8').write(''.join(out))
    print('third-person references to the reader rewritten: %d across %d pages%s'
          % (total, pages, '' if fix else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
