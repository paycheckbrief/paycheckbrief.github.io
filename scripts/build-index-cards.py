#!/usr/bin/env python3
"""Generate the cards on /calculators/ from data/calculators.json.

Run after build-calc-index.py and build-topics.py:  python3 scripts/build-index-cards.py

The index page used to carry hand-written cards, which is how a calculator could
be in the manifest and missing from the list. The cards are now generated per
topic from the manifest: title, description, topics, country. Cards that are not
in the manifest (the country-neutral guides) are kept, at the end of their topic.
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "calculators/index.html")
BASE = "https://paycheckbrief.github.io/"

COUNTRIES = [("at", "Austria"), ("de", "Germany"), ("nl", "Netherlands"), ("lu", "Luxembourg"),
             ("ie", "Ireland"), ("ch", "Switzerland"), ("uk", "United Kingdom"), ("be", "Belgium"),
             ("fr", "France"), ("es", "Spain"), ("it", "Italy"), ("pl", "Poland"),
             ("sv", "Sweden"), ("dk", "Denmark"), ("no", "Norway"), ("fi", "Finland"),
             ("pt", "Portugal")]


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


def esc(t):
    return (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def card(url, title, desc, topics, country, guide=False):
    key = re.sub(r"\s+", " ", (title + " " + desc).lower())
    return ('<a class="calc-card" href="%s" data-c="%s" data-cat="%s"%s data-k="%s">'
            '<p class="cc-name"><strong>%s</strong> <span class="cc-tag">%s</span></p>'
            '<p class="cc-desc">%s</p></a>'
            % (url, country, " ".join(topics), ' data-guide="1"' if guide else "",
               esc(key), esc(title), "All countries" if country == "General" else esc(country), esc(desc)))


def main():
    data = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    html = io.open(INDEX, encoding="utf-8").read()
    by_group = {}
    for g in data["groups"]:
        by_group[g["id"]] = g["calculators"]
    # keep the country tag a card already had: the hand-written page knew which
    # calculators are US ones under /calculators/, which the URL alone cannot say.
    old = io.open(os.path.join(ROOT, ".old-index.html"), encoding="utf-8").read() if os.path.isfile(os.path.join(ROOT, ".old-index.html")) else ""
    oldcountry = {u.rstrip("/"): c for u, c in re.findall(r'<a class="calc-card" href="([^"]+)"[^>]*data-c="([^"]*)"', old)}
    kept = re.findall(r'<a class="calc-card" href="([^"]+)"[^>]*>(?:<p class="cc-name"><strong>(.*?)</strong>.*?</p>)?.*?</a>', html, re.S)
    # keep the country-neutral cards that are not in the manifest, in their topic
    manifest_urls = {c["url"].rstrip("/") for g in data["groups"] for c in g["calculators"]}
    extras = {}
    for href, _t in kept:
        if href.rstrip("/") in manifest_urls:
            continue
        m = re.search(r'<a class="calc-card" href="' + re.escape(href) + r'".*?</a>', html, re.S)
        if not m:
            continue
        block = m.group(0)
        cat = (re.search(r'data-cat="([^"]*)"', block) or [None, "salary"])[1].split()[0]
        extras.setdefault(cat, []).append(block)

    def rebuild(match):
        cat = match.group(1)
        body = match.group(2)
        head = body[:body.index('<a class="calc-card"')] if '<a class="calc-card"' in body else body
        cards = []
        for c in by_group.get(cat, []):
            cards.append(card(c["url"], c["title"], c.get("desc", ""),
                              c.get("topics", [cat]),
                              oldcountry.get(c["url"].rstrip("/"), country_for(c["url"]))))
        # a section link is not a calculator: the hub lists calculators only, so the
        # number above a group is exactly the number of cards under it.
        pass
        count = len(cards)
        head = re.sub(r'(<span class="count">)\d+(</span>)', r'\g<1>%d\g<2>' % count, head)
        return '<section class="calcgroup" data-cat="%s">%s%s</section>' % (cat, head, "".join(cards))

    new = re.sub(r'<section class="calcgroup" data-cat="([a-z]+)">(.*?)</section>',
                 rebuild, html, flags=re.S)
    io.open(INDEX, "w", encoding="utf-8").write(new)
    total = len(re.findall(r'<a class="calc-card"', new))
    print("index cards generated: %d cards across %d topics" % (total, len(by_group)))


if __name__ == "__main__":
    main()
