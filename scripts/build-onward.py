#!/usr/bin/env python3
"""Give every calculator page an onward block: related calculators and a next step.

Run from the repository root:  python3 scripts/build-onward.py

Every calculator listed in data/calculators.json gets, before </main>, a block
of up to six related calculators from its own group and one next step. The
links are built from the manifest, so a page can only ever point at a page that
exists, never at itself, and the block moves when the list moves.

A page that already carries six or more links to other calculators is left
alone: it is not a dead end. Re-running changes nothing.
"""
import io
import json
import os
import re
from textutil import shorten

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
START = "<!-- onward:start -->"
END = "<!-- onward:end -->"
MIN_LINKS = 6
BLOCK = 6

manifest = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
group_of = {}
order = {}
for g in manifest["groups"]:
    for i, c in enumerate(g["calculators"]):
        group_of[c["url"]] = g
        order[c["url"]] = i

GROUP_NAME = {g["id"]: g["name"] for g in manifest["groups"]}


def path_of(url):
    """The file a manifest url lives in. The homepage is base + "/" and is
    index.html at the root, not "/index.html", which os.path.join would treat as
    an absolute path and never find."""
    rel = url.replace(BASE, "").strip("/")
    return rel + "/index.html" if rel else "index.html"


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).strip()


added = 0
skipped = 0
missing = []
no_main = []
for g in manifest["groups"]:
    for c in g["calculators"]:
        rel = path_of(c["url"])
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            missing.append(rel)
            continue
        html = io.open(full, encoding="utf-8").read()
        if START in html:
            html = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
        # removing a block leaves its blank lines behind, so every run used to add
        # one. Normalise the gap before </main> so a re-run changes nothing.
        html = re.sub(r"[ \t]*\n(?:[ \t]*\n)*[ \t]*(</main>)", r"\n\1", html)

        main = re.search(r'<main id="main">.*?</main>', html, re.S)
        if not main:
            no_main.append(rel)
            continue
        linked = set(re.findall(r'href="(%s/[^"]*)"' % re.escape(BASE), main.group(0)))
        others = [x for x in g["calculators"] if x["url"] != c["url"]]
        already = len([u for u in linked if u in order])
        if already >= MIN_LINKS:
            skipped += 1
            continue

        picks = [x for x in others if x["url"] not in linked][:BLOCK]
        if not picks:
            picks = others[:BLOCK]
        rows = "".join(
            '<a href="%s"><strong>%s</strong><span>%s</span></a>'
            % (x["url"], x["title"], shorten(x["desc"], 110)) for x in picks)
        hub = BASE + "/" + g["path"]
        block = (START + '\n<section class="related-onward">'
                 '<h2>More %s calculators</h2>'
                 '<div class="onward-list">%s</div>'
                 '<p class="onward-next">Next: <a href="%s">all %d %s calculators</a>, '
                 'with the rules each one runs on.</p></section>\n' % (GROUP_NAME[g["id"]].lower(), rows, hub, g["count"], GROUP_NAME[g["id"]].lower()) + END + "\n")
        html = html[:main.end() - len("</main>")] + block + html[main.end() - len("</main>"):]
        io.open(full, "w", encoding="utf-8").write(html)
        added += 1

print("onward blocks added: %d, pages already linked enough: %d" % (added, skipped))
if no_main:
    print("pages with no <main id=\"main\">, left alone: %d" % len(no_main))
    for rel in no_main[:10]:
        print("  ", rel)
if missing:
    print("MISSING PAGES: %d" % len(missing))
    for rel in missing[:20]:
        print("  ", rel)
    raise SystemExit("the manifest lists %d pages that are not on disk" % len(missing))
