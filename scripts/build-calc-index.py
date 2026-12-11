#!/usr/bin/env python3
"""Build the calculator index from one list of calculators.

Run from the repository root:  python3 scripts/build-calc-index.py

The eight group pages under calculators/ are the list of record: every
calculator on the site is a card on exactly one of them. This script reads
those cards into data/calculators.json and then writes every count on the site
from that file, so no count can disagree with the list:

  calculators/index.html           group counts, "See all N", "Search N"
  calculators/<group>/index.html   "All N calculators in this group"
  calculators/all/index.html       heading, group counts, the complete lists
                                   and the ItemList schema

If a calculator is featured on calculators/index.html but missing from its
group page, the script adds the card to that group page first, so a calculator
can never be invisible on the complete list.

To add a calculator: add its card to its group page (or feature it on the index
with data-cat="<group>"), run this script, and every count moves with it. No
count is typed by hand anywhere. Re-running changes nothing.
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
TODAY = "11 December 2026"

GROUPS = [
    ("salary", "Salary &amp; net pay", "calculators/salary/"),
    ("tax", "Taxes", "calculators/taxes/"),
    ("time", "Hours, dates &amp; time", "calculators/hours-dates-time/"),
    ("loans", "Loans &amp; mortgage", "calculators/loans-mortgage/"),
    ("retirement", "Retirement &amp; benefits", "calculators/retirement-benefits/"),
    ("savings", "Interest &amp; savings", "calculators/interest-savings/"),
    ("fees", "Fees &amp; platform costs", "calculators/fees-platform-costs/"),
    ("health", "Health &amp; pregnancy", "calculators/health-pregnancy/"),
]
GROUP_PATHS = {gid: path for gid, _, path in GROUPS}

CARD = re.compile(r'<a class="card" href="([^"]+)"><h3>(.*?)</h3><p>(.*?)</p></a>', re.S)
FEATURED = re.compile(r'<a class="calc-card" href="([^"]+)"[^>]*data-cat="([a-z]+)"[^>]*>(.*?)</a>', re.S)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    full = os.path.join(ROOT, rel)
    parent = os.path.dirname(full)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    io.open(full, "w", encoding="utf-8").write(text)


def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&amp;", "&").replace("&hellip;", "\u2026").replace("&mdash;", "\u2014")
    s = s.replace("&nbsp;", " ").replace("&quot;", '"')
    return re.sub(r"\s+", " ", s).strip()


# ------------------------------------------------- reconcile index and groups
idx = read("calculators/index.html")
listed = set()
for gid, name, path in GROUPS:
    for url in re.findall(r'<a class="card" href="([^"]+)"', read(path + "index.html")):
        listed.add(url)

added = []
for url, cat, block in FEATURED.findall(idx):
    if url in listed or cat not in GROUP_PATHS:
        continue
    title = clean(re.search(r"<strong>(.*?)</strong>", block).group(1))
    desc = re.search(r'<p class="cc-(?:desc|sub)">(.*?)</p>', block, re.S)
    desc = desc.group(1) if desc else ""
    path = GROUP_PATHS[cat]
    page = read(path + "index.html")
    card = '<a class="card" href="%s"><h3>%s</h3><p>%s</p></a>\n  ' % (url, title, desc)
    start = page.find('<div class="cards">')
    if start < 0:
        raise SystemExit("no cards block on " + path + "index.html")
    end = page.find('</div>', start)
    if end < 0:
        raise SystemExit("unclosed cards block on " + path + "index.html")
    page = page[:end] + card + page[end:]
    write(path + "index.html", page)
    listed.add(url)
    added.append((cat, title))

# ---------------------------------------------------------------- the list
manifest = {"generated": "2026-12-11", "total": 0, "groups": []}
for gid, name, path in GROUPS:
    html = read(path + "index.html")
    cards = CARD.findall(html)
    if not cards:
        raise SystemExit("no cards found on " + path)
    seen = set()
    items = []
    for url, title, desc in cards:
        if url in seen:
            continue
        seen.add(url)
        items.append({"url": url, "title": clean(title), "desc": clean(desc)})
    manifest["groups"].append({"id": gid, "name": clean(name), "path": path,
                               "count": len(items), "calculators": items})
    manifest["total"] += len(items)

counts = {g["id"]: g["count"] for g in manifest["groups"]}
by_path = {g["path"]: g["count"] for g in manifest["groups"]}
total = manifest["total"]
write("data/calculators.json", json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")

# ---------------------------------------------------------------- index page
for gid, name, path in GROUPS:
    idx = re.sub(r'(<h3 class="calc-sec" id="%s">.*?<span class="count">)\d+(</span>)' % gid,
                 lambda m, n=counts[gid]: m.group(1) + str(n) + m.group(2), idx, flags=re.S)


def see_all(m):
    url, label = m.group(1), m.group(2)
    n = by_path.get(url.replace(BASE + "/", ""), total)
    return '<a href="%s">See all %d %s' % (url, n, label)


idx = re.sub(r'<a href="(%s/calculators/[a-z-]+/)">See all \d+ ([^<]*)' % re.escape(BASE), see_all, idx)
idx = re.sub(r"Search \d+ calculators", "Search %d calculators" % total, idx)
idx = re.sub(r"All \d+ calculators</a>", "All %d calculators</a>" % total, idx)
write("calculators/index.html", idx)

# ---------------------------------------------------------------- group pages
for gid, name, path in GROUPS:
    html = read(path + "index.html")
    html = re.sub(r"All \d+ calculators in this group",
                  "All %d calculators in this group" % counts[gid], html)
    write(path + "index.html", html)

# ---------------------------------------------------------------- all page
allrel = "calculators/all/index.html"
html = read(allrel)
html = re.sub(r"<h1>All \d+ calculators</h1>", "<h1>All %d calculators</h1>" % total, html)
for gid, name, path in GROUPS:
    html = re.sub(r'(<h2 id="%s">.*?<span class="count">)\d+(</span>)' % gid,
                  lambda m, n=counts[gid]: m.group(1) + str(n) + m.group(2), html, flags=re.S)
html = re.sub(r'<p class="calc-note">\d+ calculators in \d+ groups\. Reviewed [^<]*</p>',
              '<p class="calc-note">%d calculators in %d groups. Reviewed %s.</p>'
              % (total, len(GROUPS), TODAY), html)

lists = []
for g in manifest["groups"]:
    lis = "".join('<li><a href="%s">%s</a></li>' % (c["url"], c["title"]) for c in g["calculators"])
    lists.append('<ul class="idxlist">%s</ul>' % lis)
placeholders = re.findall(r'<ul class="idxlist">.*?</ul>', html, re.S)
if len(placeholders) != len(GROUPS):
    raise SystemExit("expected %d idxlist blocks, found %d" % (len(GROUPS), len(placeholders)))
out = html
for old, new in zip(placeholders, lists):
    out = out.replace(old, new, 1)
html = out

items = []
pos = 0
for g in manifest["groups"]:
    for c in g["calculators"]:
        pos += 1
        items.append({"@type": "ListItem", "position": pos, "name": c["title"], "url": c["url"]})
schema = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    "name": "All %d calculators" % total,
    "url": BASE + "/calculators/all/",
    "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": BASE + "/"},
    "mainEntity": {"@type": "ItemList", "numberOfItems": total, "itemListElement": items},
}
new_ld = '<script type="application/ld+json">%s</script>' % json.dumps(schema, ensure_ascii=False)
html = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "CollectionPage", "name": "All \d+ calculators".*?</script>',
              lambda m: new_ld, html, count=1, flags=re.S)
write(allrel, html)

print("total:", total)
for g in manifest["groups"]:
    print("  %-12s %3d  %s" % (g["id"], g["count"], g["name"]))
if added:
    print("added to their group page from the index:")
    for cat, title in added:
        print("   %-12s %s" % (cat, title))

known = set(c["url"] for g in manifest["groups"] for c in g["calculators"])
missing = sorted(set(u for u, _, _ in FEATURED.findall(read("calculators/index.html")) if u not in known))
if missing:
    print("WARNING: still on no group page:")
    for u in missing:
        print("   ", u)

print("wrote data/calculators.json and updated the index pages")
