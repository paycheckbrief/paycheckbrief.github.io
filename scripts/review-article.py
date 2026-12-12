#!/usr/bin/env python3
"""Mechanical half of an article review: links, sources block, figures list, style.

    python3 scripts/review-article.py <path/to/index.html>

Prints, in order: every link with its HTTP status, whether the page has a
sources block with links in it, a table of the figures the page prints with the
sentence each sits in (so the reviewer can check each one against its source by
hand), and the writing-style measurements. The figure-by-figure source check is
not automated on purpose: it means opening the document.
"""
import html as html_lib
import io
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r'href="(https?://[^"]+)"')
FIG = re.compile(r'(?:\$|€|£|CHF\s?|kr\.?\s?)[\d.,\u2019\'\s]+?(?:million|billion|francs?|kroner|kr)?', re.I)


def strip(html):
    h = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.S | re.I)
    return re.sub(r'<[^>]+>', ' ', h)


def status(url):
    # curl, not urllib: several tax authorities answer a plain Python request
    # with 404 while a browser gets the page. Follow redirects, send a browser UA.
    r = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-w", "%{http_code}",
                        "-A", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/126 Safari/537.36",
                        "--max-time", "20", url], capture_output=True, text=True)
    return r.stdout.strip() or "error"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    html = io.open(path, encoding="utf-8").read()
    text = strip(html)
    text = html_lib.unescape(text).replace('\xa0', ' ')
    text = re.sub(r'\s+', ' ', text)

    print("== links")
    bad = 0
    for u in sorted(set(LINK.findall(html))):
        if "paycheckbrief.github.io/assets" in u:
            continue
        s = status(u)
        if str(s) != "200":
            bad += 1
        print("  %-4s %s" % (s, u))
    print("  bad links: %d" % bad)

    print("== sources block")
    m = re.search(r'<(section|div)[^>]*id="sources".*?</\1>', html, re.S) or \
        re.search(r'<h2[^>]*id="sources".*?(?=<section|</main>)', html, re.S)
    if not m:
        print("  MISSING sources section")
    else:
        n = len(LINK.findall(m.group(0)))
        print("  sources links: %d" % n)

    print("== tables")
    print("  tables on the page: %d" % len(re.findall(r'<table', html)))

    print("== figures, with the sentence each sits in")
    seen = set()
    for m in FIG.finditer(text):
        fig = m.group(0).strip()
        if fig in seen:
            continue
        seen.add(fig)
        s = max(0, m.start() - 90)
        print("  %-12s ... %s" % (fig, text[s:m.end() + 60].strip()))

    print("== style")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts/check-writing-style.py"), path],
                       capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())


if __name__ == "__main__":
    main()
