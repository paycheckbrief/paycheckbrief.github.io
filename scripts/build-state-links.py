#!/usr/bin/env python3
"""Put every state paycheck calculator one tap from the US pages that need them.

Run from the repository root:  python3 scripts/build-state-links.py

The US paycheck calculator and the all-states net pay page are the two pages a
visitor lands on when they want their own state. Each one now carries the full
list of state pages, generated from the directories that exist, so the list can
never name a page that is not there. Re-running changes nothing.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["paycheck-calculator/index.html", "net-pay-by-state-calculator/index.html"]
START = "<!-- state-links:start -->"
END = "<!-- state-links:end -->"

NAME_FIX = {"dc": "District of Columbia"}


def states():
    out = []
    for d in sorted(os.listdir(os.path.join(ROOT, "paycheck"))):
        m = re.match(r"^([a-z-]+)-paycheck-calculator$", d)
        if not m or not os.path.isfile(os.path.join(ROOT, "paycheck", d, "index.html")):
            continue
        slug = m.group(1)
        name = NAME_FIX.get(slug, " ".join(w.capitalize() for w in slug.split("-")))
        out.append((name, "/paycheck/%s/" % d))
    return out


def block(rows):
    links = "".join('<li><a href="%s">%s</a></li>' % (href, name) for name, href in rows)
    return (START +
            '\n<section class="state-links">\n<h2>Every state paycheck calculator</h2>\n'
            '<p>The same calculator, with that state\'s withholding method and its own figures.</p>\n'
            '<ul class="state-list">' + links + '</ul>\n'
            '<p class="state-all"><a href="/us/states/">All states, with the rate table for each</a></p>\n'
            '</section>\n' + END)


def main():
    rows = states()
    if len(rows) < 50:
        sys.exit("build-state-links: found only %d state pages" % len(rows))
    text = block(rows)
    for rel in PAGES:
        path = os.path.join(ROOT, rel)
        h = io.open(path, encoding="utf-8").read()
        if START in h and END in h:
            h = re.sub(re.escape(START) + r".*?" + re.escape(END), text, h, flags=re.S)
        else:
            # A page can legitimately have no onward block now: the block only
            # renders where the page's own country has two calculators to offer.
            anchor = '<section class="related-onward">'
            if anchor not in h:
                anchor = '</main>'
            if anchor not in h:
                sys.exit("build-state-links: nowhere to put the state links in %s" % rel)
            h = h.replace(anchor, text + "\n" + anchor, 1)
        io.open(path, "w", encoding="utf-8").write(h)
    print("state links: %d states on %d pages" % (len(rows), len(PAGES)))


if __name__ == "__main__":
    main()
