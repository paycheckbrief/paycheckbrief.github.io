#!/usr/bin/env python3
"""Break long sentences at the joints that are already in them.

Two joints are safe because the second half already stands on its own: a dash
(which the study bans anyway) and a semicolon. Each becomes a full stop, so one
30-word sentence becomes two shorter ones without a word being invented.

HTML entities end in a semicolon, so they are swapped for a placeholder first and
put back afterwards: "Paycheck &amp; cash flow" must never become "&amp. Cash flow".

  python3 scripts/split-long-sentences.py          dry run
  python3 scripts/split-long-sentences.py --fix
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASH = re.compile(r'\s+[—–]\s+([a-zA-Z])')
SEMI = re.compile(r';\s+([a-zA-Z])')
ENTITY = re.compile(r'&(?:[a-zA-Z]{2,10}|#\d{2,6});')


def split_part(text):
    saved = []

    def stash(m):
        saved.append(m.group(0))
        return '\x00%d\x00' % (len(saved) - 1)

    text = ENTITY.sub(stash, text)
    n = 0
    for rx in (DASH, SEMI):
        text, k = rx.subn(lambda m: '. ' + m.group(1).upper(), text)
        n += k
    text = re.sub(r'\x00(\d+)\x00', lambda m: saved[int(m.group(1))], text)
    return text, n


def main(fix):
    pages = 0
    hits = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '**/index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('assets/'):
            continue
        s = io.open(p, encoding='utf-8').read()
        parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<table\b.*?</table>|'
                         r'<div class="tablewrap".*?</div>|<p class="calc-(?:note|warn)".*?</p>)',
                         s, flags=re.S)
        out = []
        n = 0
        for i, part in enumerate(parts):
            if i % 2:
                out.append(part)
                continue
            new, k = split_part(part)
            out.append(new)
            n += k
        if n:
            pages += 1
            hits += n
            if fix:
                io.open(p, 'w', encoding='utf-8').write(''.join(out))
    print('sentences split at a dash or semicolon: %d across %d pages%s'
          % (hits, pages, '' if fix else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
