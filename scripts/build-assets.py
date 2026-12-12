#!/usr/bin/env python3
"""Stamp a content hash on asset URLs so a changed file is actually re-fetched.

Run after every build:  python3 scripts/build-assets.py

The version string was typed once and never moved, so a CSS change shipped to the
repo and nobody's browser asked for the new file. The hash is computed from the
asset itself, so it changes exactly when the asset changes.
"""
import hashlib
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = ["assets/style.css", "assets/states.js", "assets/filter-panel.js", "assets/header-search.js", "assets/nav-toggle.js", "assets/num-input.js", "assets/compare-states.js"]


def digest(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()[:8]


def main():
    stamps = {os.path.basename(a): digest(a) for a in ASSETS}
    changed = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "scripts")]
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            text = io.open(path, encoding="utf-8").read()
            new = text
            for asset, stamp in stamps.items():
                new = re.sub(re.escape(asset) + r"\?v=[A-Za-z0-9]+", "%s?v=%s" % (asset, stamp), new)
            if new != text:
                io.open(path, "w", encoding="utf-8").write(new)
                changed += 1
    print("asset versions: %s, %d pages stamped"
          % (", ".join("%s=%s" % (a, s) for a, s in stamps.items()), changed))
    return stamps


if __name__ == "__main__":
    main()
