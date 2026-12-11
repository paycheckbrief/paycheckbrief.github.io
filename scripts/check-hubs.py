#!/usr/bin/env python3
"""
A country hub's hand-written cards must agree with the count above them.

Run:  python3 scripts/check-hubs.py

The Austria hub said "5 calculators in 2 topics" while its card grid linked six.
The sentence and the generated country list both come from data/calculators.json;
the cards at the top of the hub are written by hand. sozialversicherung-2026 was
on a card but in no group page, so the manifest had never heard of it and the
sentence could not count it.

This checks the hubs whose cards are meant to be exactly their calculators.
Other hubs (ch, de, lu, us) put guide cards in the same grid as calculator cards,
so the same test does not hold there; those are left alone rather than made to
pass by weakening the test.

Exits non-zero on any disagreement.
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

# Hubs whose card grid is exactly the country's calculators.
CHECKED = ["at"]


def main():
    manifest = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    counted = {}
    for g in manifest["groups"]:
        for c in g["calculators"]:
            p = c["url"].replace(BASE + "/", "")
            root = p.split("/")[0]
            if p.startswith(("calculators/", "us/", "local-tax/")) or root in ("", "paycheck-calculator"):
                cc = "us"
            elif root == "canada-paycheck-calculator":
                cc = "ca"
            elif root == "australia-paycheck-calculator":
                cc = "au"
            else:
                cc = root
            counted.setdefault(cc, set()).add(c["url"].rstrip("/") + "/")

    problems = 0
    for cc in CHECKED:
        page = os.path.join(ROOT, cc, "index.html")
        html = io.open(page, encoding="utf-8").read()
        cards = set()
        for m in re.finditer(r'<a class="card" href="(%s/%s/[^"]+)"' % (re.escape(BASE), cc), html):
            cards.add(m.group(1).rstrip("/") + "/")
        known = counted.get(cc, set())

        sentence = re.search(r"(\d+) calculators in (\d+) topics", html)
        said = int(sentence.group(1)) if sentence else None

        ok = True
        if said != len(known):
            ok = False
            print("%s: sentence says %s calculators, the manifest has %d" % (cc, said, len(known)))
        for u in sorted(cards - known):
            ok = False
            print("%s: a card links %s, which no group page lists" % (cc, u))
        for u in sorted(known - cards):
            ok = False
            print("%s: the manifest counts %s, which the hub does not link" % (cc, u))
        if ok:
            print("%s: %d cards, %d in the manifest, sentence says %d - agree" % (cc, len(cards), len(known), said))
        else:
            problems += 1

    if problems:
        print("%d hub(s) disagree" % problems)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
