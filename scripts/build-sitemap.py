#!/usr/bin/env python3
"""Regenerate sitemap.xml from the files in this repository.

Run from the repository root:  python3 scripts/build-sitemap.py

Every directory that holds an index.html becomes one URL. The file's last
commit date is used as <lastmod>. Pages that carry a noindex robots meta tag
are skipped, and so is 404.html.
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
SKIP_DIRS = {".git", "node_modules", "assets", ".github"}


def git_date(path):
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", path],
            cwd=ROOT, capture_output=True, text=True, check=False,
        ).stdout.strip()
        return out or None
    except Exception:
        return None


def main():
    urls = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        if "index.html" not in filenames:
            continue
        rel = os.path.relpath(dirpath, ROOT)
        rel = "" if rel == "." else rel.replace(os.sep, "/")
        path = os.path.join(dirpath, "index.html")
        with open(path, encoding="utf-8", errors="ignore") as fh:
            head = fh.read(4000)
        if re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex', head, re.I):
            continue
        loc = f"{BASE}/{rel}/" if rel else f"{BASE}/"
        loc = loc.replace("//", "/").replace("https:/", "https://")
        urls.append((loc, git_date(os.path.join(rel, "index.html") if rel else "index.html")))

    urls.sort(key=lambda u: u[0])
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod in urls:
        if lastmod:
            lines.append(f"<url><loc>{loc}</loc><lastmod>{lastmod}</lastmod></url>")
        else:
            lines.append(f"<url><loc>{loc}</loc></url>")
    lines.append("</urlset>")

    # Guard: the sitemap has to match the pages that are actually live, both ways.
    problems = []
    listed = {loc for loc, _ in urls}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in filenames:
            if not name.endswith(".html") or name == "404.html":
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/")
            with open(os.path.join(dirpath, name), encoding="utf-8", errors="ignore") as fh:
                head = fh.read(4000)
            if re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex', head, re.I):
                continue
            if name != "index.html":
                problems.append("loose page not in the sitemap: %s (only directories with an index.html are listed)" % rel)
                continue
            loc = f"{BASE}/{rel[:-len('/index.html')]}/" if rel != "index.html" else BASE + "/"
            if loc not in listed:
                problems.append("indexable page missing from the sitemap: %s" % rel)
    with open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    for group in manifest["groups"]:
        for calc in group["calculators"]:
            if calc["url"].rstrip("/") + "/" not in listed:
                problems.append("calculator in the manifest is not in the sitemap: %s" % calc["url"])
    if problems:
        for p in problems[:30]:
            print("SITEMAP GUARD: " + p)
        print("%d problem(s): sitemap.xml does not match the live pages" % len(problems))
        return 1

    out = os.path.join(ROOT, "sitemap.xml")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {len(urls)} urls to sitemap.xml, matching {len(listed)} live indexable pages")


if __name__ == "__main__":
    sys.exit(main())
