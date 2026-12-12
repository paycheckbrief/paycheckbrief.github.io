#!/usr/bin/env python3
"""Keep the homepage's site-ownership meta tags in the head.

Run from the repository root:  python3 scripts/build-home-meta.py

Bing's ownership tag belongs in the head of index.html and nowhere else. The
homepage is rewritten by several generators, so the tag is put back here rather
than by hand: re-running changes nothing, and a rebuild cannot drop it.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = "index.html"

TAG = '<meta name="msvalidate.01" content="3B0EA50FA4D1048BD6741E80010E053B" />'


def main():
    path = os.path.join(ROOT, HOME)
    h = io.open(path, encoding="utf-8").read()
    if TAG in h:
        print("homepage meta unchanged")
        return
    anchor = '<meta name="google-site-verification"'
    i = h.rfind(anchor)
    if i < 0:
        sys.exit("build-home-meta: no site-verification tag to anchor on in %s" % HOME)
    end = h.index("\n", i) + 1
    io.open(path, "w", encoding="utf-8").write(h[:end] + TAG + "\n" + h[end:])
    print("added the Bing ownership tag to %s" % HOME)


if __name__ == "__main__":
    main()
