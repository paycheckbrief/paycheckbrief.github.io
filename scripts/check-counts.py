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
    rc = check_sitemap()
    if rc:
        return rc
    rc = check_defaults()
    if rc:
        return rc
    rc = check_asset_versions()
    if rc:
        return rc
    import subprocess
    return subprocess.run([sys.executable, os.path.join(ROOT, "scripts/check-links.py")]).returncode


def check_sitemap():
    """sitemap.xml has to list exactly the live, indexable pages. Not fewer, not more."""
    import html as _html
    path = os.path.join(ROOT, "sitemap.xml")
    if not os.path.isfile(path):
        print("SITEMAP MISSING: sitemap.xml is not in the repository")
        return 1
    text = io.open(path, encoding="utf-8").read()
    listed = {_html.unescape(u) for u in re.findall(r"<loc>(.*?)</loc>", text)}
    live = set()
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "scripts")]
        if "index.html" not in filenames:
            continue
        rel = os.path.relpath(dirpath, ROOT)
        rel = "" if rel == "." else rel.replace(os.sep, "/")
        head = io.open(os.path.join(dirpath, "index.html"), encoding="utf-8", errors="ignore").read(4000)
        if re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex', head, re.I):
            continue
        live.add("https://paycheckbrief.github.io/%s" % (rel + "/" if rel else ""))
    missing = sorted(live - listed)
    extra = sorted(listed - live)
    if missing or extra:
        for u in missing[:20]:
            print("NOT IN SITEMAP: %s" % u)
        for u in extra[:20]:
            print("IN SITEMAP BUT NOT LIVE: %s" % u)
        print("sitemap.xml does not match the live pages: %d missing, %d stale" % (len(missing), len(extra)))
        return 1
    print("sitemap.xml lists exactly the %d live indexable pages" % len(live))
    return 0


def check_asset_versions():
    """A changed asset has to get a new version string, or nobody's browser fetches it."""
    import hashlib
    css = os.path.join(ROOT, "assets/style.css")
    if not os.path.isfile(css):
        return 0
    stamp = hashlib.sha1(open(css, "rb").read()).hexdigest()[:8]
    bad = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "scripts")]
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            text = io.open(path, encoding="utf-8", errors="ignore").read()
            for m in re.finditer(r"style\.css\?v=([A-Za-z0-9]+)", text):
                if m.group(1) != stamp:
                    bad.append(os.path.relpath(path, ROOT))
                    break
    if bad:
        for b in bad[:10]:
            print("STALE ASSET VERSION %s: style.css is %s" % (b, stamp))
        print("%d page(s) reference a stale style.css version" % len(bad))
        return 1
    print("every page stamps style.css with the current hash (%s)" % stamp)
    return 0


def check_defaults():
    """A select must not rest on a place the reader never picked. See check-defaults.py."""
    import subprocess
    script = os.path.join(ROOT, "scripts/check-defaults.py")
    if not os.path.isfile(script):
        return 0
    rc = subprocess.call([sys.executable, script])
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
