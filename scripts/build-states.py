#!/usr/bin/env python3
"""Make every state page reachable: the states hub lists all of them.

Run from the repository root:  python3 scripts/build-states.py

The hub at us/states/ listed nine cards while twenty-one state pages exist, so
fifteen pages had no link into them at all. This script reads the state pages
off disk, rebuilds the hub's card list with all of them in demand order, adds
the same list to /us/, and gives every state page a link back to the hub.

Re-running changes nothing.
"""
import glob
import io
import os
import re
from textutil import shorten

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
HUB = "us/states/index.html"
US = "us/index.html"
MARK_START = "<!-- all-states:start -->"
MARK_END = "<!-- all-states:end -->"

STATE_ORDER = ["california", "texas", "florida", "new-york", "pennsylvania", "illinois",
               "ohio", "georgia", "north-carolina", "michigan", "new-jersey", "virginia",
               "washington", "arizona", "massachusetts", "tennessee", "indiana", "missouri",
               "maryland", "wisconsin", "colorado", "minnesota", "south-carolina", "alabama",
               "louisiana", "kentucky", "oregon", "oklahoma", "connecticut", "utah", "iowa",
               "nevada", "arkansas", "mississippi", "kansas", "new-mexico", "nebraska", "idaho",
               "west-virginia", "hawaii", "new-hampshire", "maine", "montana", "rhode-island",
               "delaware", "south-dakota", "north-dakota", "alaska", "vermont", "wyoming",
               "district-of-columbia"]


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&amp;", "&").replace("&#8217;", "'").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", s).strip()


def rank(slug):
    return STATE_ORDER.index(slug) if slug in STATE_ORDER else 99


states = []
for p in sorted(glob.glob(os.path.join(ROOT, "us/states/*/index.html"))):
    slug = p.split("/")[-2]
    h = io.open(p, encoding="utf-8").read()
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', h)
    title = clean(t.group(1)).split(" | ")[0] if t else slug
    title = re.sub(r"\s*20\d\d.*$", "", title).strip() or title
    desc = shorten(clean(d.group(1)), 150) if d else ""
    states.append({"slug": slug, "title": title, "desc": desc,
                   "url": "%s/us/states/%s/" % (BASE, slug)})
states.sort(key=lambda s: (rank(s["slug"]), s["title"]))

cards = "".join('<a class="card" href="%s"><h3>%s</h3><p>%s</p></a>\n' % (s["url"], s["title"], s["desc"])
                for s in states)
listrows = "".join('<li><a href="%s">%s</a></li>' % (s["url"], s["title"]) for s in states)

# the hub: replace its card list with every state page
hub = io.open(os.path.join(ROOT, HUB), encoding="utf-8").read()
start = hub.find('<div class="cards">')
if start < 0:
    raise SystemExit("no cards block on the states hub")
end = hub.find("</div>", start) + len("</div>")
hub = hub[:start] + '<div class="cards">\n' + cards + "</div>" + hub[end:]
hub = re.sub(r"(This page lists all fifty states[^.]*\.)", r"\1", hub)
io.open(os.path.join(ROOT, HUB), "w", encoding="utf-8").write(hub)

# /us/: the same list, so the country page reaches every state
us = io.open(os.path.join(ROOT, US), encoding="utf-8").read()
block = (MARK_START + '\n<section class="section"><div class="wrap">'
         '<h2>Every state, A to Z</h2>'
         '<ul class="statelist">' + listrows + "</ul></div></section>\n" + MARK_END)
if MARK_START in us:
    us = re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END), lambda m: block, us, flags=re.S)
else:
    us = us.replace("</main>", block + "\n</main>", 1)
io.open(os.path.join(ROOT, US), "w", encoding="utf-8").write(us)

# every state page: one link back to the hub, inside the onward area
back = ('<p class="onward-next">All states: <a href="%s/us/states/">the state by state list</a>, '
        'with what each one takes and the calculator for it.</p>' % BASE)
touched = 0
for s in states:
    rel = "us/states/%s/index.html" % s["slug"]
    h = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
    if '/us/states/"' in h or "us/states/\">" in h:
        continue
    h = h.replace("</main>", back + "\n</main>", 1)
    io.open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(h)
    touched += 1

print("state pages: %d, hub cards rebuilt, /us/ list rebuilt, hub link added to %d pages"
      % (len(states), touched))
