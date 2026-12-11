#!/usr/bin/env python3
"""
Refuse to leave a stale calculator count on any page.

Run last, after every generator:  python3 scripts/check-counts.py

The two phrasings below are the only places a visitor reads the size of the whole
site. Both have been typed by hand once already, which is how the homepage came
to say 203 while the manifest said 200. build-calc-index.py rewrites the number
from the manifest; this script proves no page was left behind, and exits non-zero
if one was, so a build cannot finish green with a wrong number on it.
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATTERN = re.compile(r"(all|Search) (\d+) calculators")


def main():
    manifest = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    total = manifest["total"]
    bad = []
    checked = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "scripts")]
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            text = io.open(path, encoding="utf-8").read()
            checked += 1
            for m in PATTERN.finditer(text):
                if int(m.group(2)) != total:
                    bad.append((os.path.relpath(path, ROOT), m.group(0)))
    if bad:
        for path, found in bad[:20]:
            print("STALE COUNT %s: %s" % (path, found))
        print("%d page(s) disagree with the manifest, which says %d" % (len(bad), total))
        return 1
    print("every count on the site agrees with the manifest: %d calculators, %d pages checked"
          % (total, checked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
