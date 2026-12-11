#!/usr/bin/env python3
"""Fail if any internal link on the site points at a page or file that is not there.

Run after every generator:  python3 scripts/check-links.py

A page that links to a path with no live page hands Google a 404 from a page we
are asking it to crawl. This scans every .html file in the repository, resolves
every internal href and src to a file on disk, and exits non-zero naming each one
that does not resolve.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
SKIP_DIRS = {".git", "node_modules", "scripts", ".github"}

HREF = re.compile(r'(?:href|src)="([^"]+)"')
SKIP_PREFIX = ("mailto:", "tel:", "sms:", "javascript:", "data:", "#", "//")


def target_file(url):
    """Map an internal URL to the file that has to exist, or None if not internal."""
    u = url.split("#")[0].split("?")[0]
    if not u:
        return None
    # Skip URLs built inside JavaScript: they are not links this build can resolve.
    if "'+" in u or "${" in u or "{{" in u or "+e." in u or "\'+" in u:
        return None
    if u.startswith(SKIP_PREFIX):
        return None
    if u.startswith(BASE):
        u = u[len(BASE):]
    elif u.startswith("http://") or u.startswith("https://"):
        return None
    elif u.startswith("/"):
        pass
    else:
        # relative link: resolved against the page's directory by the caller
        return ("relative", u)
    if u == "" or u == "/":
        return os.path.join(ROOT, "index.html")
    rel = u.lstrip("/")
    if rel.endswith("/"):
        return os.path.join(ROOT, rel, "index.html")
    path = os.path.join(ROOT, rel)
    if os.path.isfile(path):
        return path
    if os.path.isfile(path + ".html"):
        return path + ".html"
    if os.path.isdir(path) and os.path.isfile(os.path.join(path, "index.html")):
        return os.path.join(path, "index.html")
    return path


def main():
    problems = []
    pages = 0
    links = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            pages += 1
            text = io.open(path, encoding="utf-8", errors="ignore").read()
            for url in HREF.findall(text):
                links += 1
                t = target_file(url)
                if t is None:
                    continue
                if isinstance(t, tuple):
                    t = os.path.join(dirpath, t[1])
                if not os.path.isfile(t):
                    problems.append((os.path.relpath(path, ROOT), url, os.path.relpath(t, ROOT)))
    if problems:
        for page, url, want in problems[:40]:
            print("BROKEN LINK %s -> %s (no file at %s)" % (page, url, want))
        print("%d broken internal link(s) across %d pages, %d links checked"
              % (len(problems), pages, links))
        return 1
    print("every internal link resolves: %d pages, %d links checked" % (pages, links))
    return 0


if __name__ == "__main__":
    sys.exit(main())
