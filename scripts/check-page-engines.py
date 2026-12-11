#!/usr/bin/env python3
"""
Every calculator function a page calls has to be defined in that same page.

Run:  python3 scripts/check-page-engines.py

This exists because /at/sozialversicherung-2026/ shipped with a dead button: its
script called atSvMonth and atSzSv, and the browser branch of the engine never
set either one, so the click threw ReferenceError. The page looked finished and
the prose was right, which is exactly why reading it did not catch it.

The pages carry the engine inline, so the test is simple: collect every atXxx(
call in a page and check that the page also assigns that name (root.atXxx = ...).
A page that calls something it does not define fails here instead of in a reader's
browser.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"node_modules", ".git", "scripts", "assets", "downloads"}

CALL = re.compile(r"\b(at[A-Z][A-Za-z]*|pct|money|money0|pmt)\((?!=)")
# helpers a page has to define itself if it calls them
HELPERS = ("pct", "money", "money0", "pmt")
DEF = re.compile(r"\b(?:root|module\.exports)\b[^\n]*")


def pages():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in files:
            if name.endswith(".html"):
                yield os.path.join(base, name)


def main():
    problems = 0
    checked = 0
    for path in sorted(pages()):
        html = io.open(path, encoding="utf-8", errors="replace").read()
        if not any(marker in html for marker in ("atNetto", "atSvMonth", "var SPEC=", "function compute(")):
            continue
        checked += 1
        # only the page's own scripts count, and the engine is inline, so the whole
        # document is the scope
        called = set(CALL.findall(html))
        defined = set()
        for line in DEF.findall(html):
            defined.update(re.findall(r"\b(at[A-Z][A-Za-z]*)\s*=", line))
            defined.update(re.findall(r"\broot\.(at[A-Z][A-Za-z]*)", line))
        defined.update(h for h in HELPERS if re.search(r"function\s+%s\s*\(" % h, html))
        missing = sorted(c for c in called if c not in defined)
        if missing:
            problems += 1
            print("%s: calls %s but never defines it" % (os.path.relpath(path, ROOT), ", ".join(missing)))
    print("%d pages with an inline engine, %d with a call to something undefined" % (checked, problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
