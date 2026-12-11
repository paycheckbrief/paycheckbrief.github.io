#!/usr/bin/env python3
"""Break long sentences at the joints that are already in them.

Two joints are safe because the second half already stands on its own: a dash
(which the study bans anyway) and a semicolon. Each becomes a full stop, so one
30-word sentence becomes two shorter ones without a word being invented.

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


def main(fix):
    pages = 0
    hits = 0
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
            for rx in (DASH, SEMI):
                new, k = rx.subn(lambda m: '. ' + m.group(1).upper(), new)
                n += k
            out.append(new)
        if n:
            pages += 1
            hits += n
            if fix:
                io.open(p, 'w', encoding='utf-8').write(''.join(out))
    print('long sentences split at a dash or semicolon: %d across %d pages%s'
          % (hits, pages, '' if fix else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
