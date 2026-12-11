#!/usr/bin/env python3
"""Give the hand-written country and group pages the attributes the shared
filter needs.

Every card on a country page or a group page gets data-c (the country it is
about) and data-cat (its topics), taken from the manifest, so one script can
filter the page by country and by kind. Cards whose URL is not in the manifest
are left alone and always stay visible.
"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io/"
COUNTRIES = [("at", "Austria"), ("de", "Germany"), ("nl", "Netherlands"), ("lu", "Luxembourg"),
             ("ie", "Ireland"), ("ch", "Switzerland"), ("uk", "United Kingdom"), ("be", "Belgium"),
             ("fr", "France"), ("es", "Spain"), ("it", "Italy"), ("pl", "Poland"),
             ("se", "Sweden"), ("sv", "Sweden"), ("dk", "Denmark"), ("no", "Norway"),
             ("fi", "Finland"), ("pt", "Portugal")]
GROUPS = ["salary", "taxes", "hours-dates-time", "loans-mortgage", "retirement-benefits",
          "interest-savings", "fees-platform-costs", "health-pregnancy", "all"]


def country_for(url):
    rest = url[len(BASE):] if url.startswith(BASE) else url
    head = rest.split("/")[0]
    for code, name in COUNTRIES:
        if head == code:
            return name
    if head.startswith("canada"):
        return "Canada"
    if head.startswith("australia"):
        return "Australia"
    if head in ("us", "local-tax") or head.endswith("-calculator") or head in (
            "paycheck-calculator", "income-tax-calculator", "retirement-calculator", "401k-calculator"):
        return "United States"
    return "General"


def pages():
    out = []
    for code, _n in COUNTRIES:
        p = os.path.join(ROOT, code, "index.html")
        if os.path.isfile(p):
            out.append(p)
    for g in GROUPS:
        p = os.path.join(ROOT, "calculators", g, "index.html")
        if os.path.isfile(p):
            out.append(p)
    return out


def main():
    data = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    facts = {}
    for g in data["groups"]:
        for c in g["calculators"]:
            facts[c["url"].rstrip("/")] = (country_for(c["url"]), " ".join(c.get("topics") or [g["id"]]))
    tag = '<script src="/assets/filter-panel.js?v=0" defer></script>'
    NAMES = {"United States", "Germany", "Austria", "Belgium", "France", "Spain", "Italy", "Poland",
             "Sweden", "Denmark", "Norway", "Finland", "Portugal", "Netherlands", "Luxembourg",
             "Ireland", "Switzerland", "United Kingdom", "Canada", "Australia"}
    touched = cards = 0
    for p in pages():
        s = io.open(p, encoding="utf-8").read()
        # the section heading on a group page knows the country; the URL does not
        heads = [(m.start(), re.sub(r'<[^>]+>', '', m.group(1)).strip()) for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', s, re.S)]
        def heading_country(pos):
            name = None
            for at, text in heads:
                if at < pos:
                    name = text
            if not name:
                return None
            for n in NAMES:
                if name.startswith(n):
                    return n
            return None
        def add(m):
            nonlocal cards
            url = m.group(2).rstrip("/")
            f = facts.get(url)
            if not f:
                return m.group(0)
            country = heading_country(m.start()) or f[0]
            cards += 1
            return '%s data-c="%s" data-cat="%s"%s' % (m.group(1), country, f[1], m.group(4))
        new = re.sub(r'(<a class="card" href="([^"]+)")((?: data-c="[^"]*")?(?: data-cat="[^"]*")?)((?: [^>]*)?>)', add, s)
        new = re.sub(r'<script src="/assets/filter-panel\.js[^"]*" defer></script>', tag, new)
        if tag not in new:
            new = new.replace("</body>", "  " + tag + "\n</body>", 1)
        if new != s:
            io.open(p, "w", encoding="utf-8").write(new)
            touched += 1
    print("page filters: %d pages touched, %d cards tagged" % (touched, cards))


if __name__ == "__main__":
    main()
