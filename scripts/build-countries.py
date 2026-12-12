#!/usr/bin/env python3
"""One page per country: flag, a short opening, its calculators by topic, onward links.

Run from the repository root:  python3 scripts/build-countries.py

Everything comes from data/calculators.json, so a country page can only list
calculators that exist and the counts cannot drift. The section is inserted
before </main> between the markers below, so the hand-written country pages
keep everything they already had above it.

A region picker is printed only where the region changes the number: the United
States, Switzerland and the United Kingdom. Germany has no picker because
income tax there is federal and identical across the 16 Länder.

The same script puts a link back to the country on every one of that country's
calculators. Re-running changes nothing.
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
START = "<!-- country:start -->"
END = "<!-- country:end -->"
BACK = "<!-- countrylink:start -->"

COUNTRIES = {
    "us": ("United States", "us/", "us", "Federal income tax, Social Security and Medicare come out the same way in every state. What changes is the state line, and a handful of states have none.",
           ("us/states/", "Pick your state", "State income tax is set state by state, so the same salary leaves different money in each one.")),
    "uk": ("United Kingdom", "uk/", "gb", "Income tax runs in bands, and Scotland sets its own rates and bands. National Insurance and any student loan repayment come out on top of it.",
           ("uk/nations/", "Pick your nation", "Scotland's rates and bands differ from England, Wales and Northern Ireland.")),
    "de": ("Germany", "de/", "de", "Income tax is federal and identical in all 16 Länder. What changes by Land is church tax and part of the care insurance.", None),
    "lu": ("Luxembourg", "lu/", "lu", "A tax class decides the tariff that applies, and social contributions come off the gross before income tax is worked out.", None),
    "ch": ("Switzerland", "ch/", "ch", "AHV/IV/EO and the pension fund come off first. Income tax is then set by the canton and the commune, on top of the federal rate.",
           ("ch/kantone/", "Pick your canton", "The cantonal and municipal multipliers change the tax on the same salary.")),
    "ie": ("Ireland", "ie/", "ie", "Income tax runs at the standard and higher rates, with USC bands and PRSI on top.", None),
    "nl": ("Netherlands", "nl/", "nl", "Tax runs in brackets with the general and employment tax credits taken off the bill.", None),
    "be": ("Belgium", "be/", "be", "Social contributions come off the gross, then a progressive tax with a personal allowance applies.", None),
    "fr": ("France", "fr/", "fr", "Contributions come off the gross, an allowance is applied, and the scale is worked out band by band.", None),
    "es": ("Spain", "es/", "es", "Social contributions come off first, then central income tax bands, with regional rules on top.", None),
    "it": ("Italy", "it/", "it", "INPS contributions come off the gross, then IRPEF bands apply with employee deductions.", None),
    "pl": ("Poland", "pl/", "pl", "ZUS contributions and the health contribution come off first, then PIT at its two rates.", None),
    "sv": ("Sweden", "sv/", "se", "Municipal income tax is set locally, and the state takes a share above a threshold.", None),
    "dk": ("Denmark", "dk/", "dk", "Labour market contribution and municipal tax come first, with a top bracket for higher incomes.", None),
    "no": ("Norway", "no/", "no", "A flat rate applies to ordinary income, with social contributions on top and standard deductions below it.", None),
    "fi": ("Finland", "fi/", "fi", "Earnings-related pension and health contributions come off first, then state and municipal tax.", None),
    "pt": ("Portugal", "pt/", "pt", "Social security comes off the gross, then IRS bands with the specific deduction.", None),
    "at": ("Austria", "at/", "at", "Social insurance comes off first, then a progressive tariff, with the 13th and 14th salary taxed separately.", None),
    "ca": ("Canada", "canada/", "ca", "Federal tax applies with the basic personal amount, and the province adds its own tax on top.", None),
    "au": ("Australia", "australia-paycheck-calculator/", "au", "Resident brackets apply, with the Medicare levy and the low income offset.", None),
    "nz": ("New Zealand", "nz/", "nz", "One income tax scale covers the whole country, with the ACC earners' levy collected through PAYE and KiwiSaver on top.", None),
}

manifest = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
GROUP_NAME = {g["id"]: g["name"] for g in manifest["groups"]}

by_country = {}
for g in manifest["groups"]:
    for c in g["calculators"]:
        p = c["url"].replace(BASE + "/", "")
        root = p.split("/")[0]
        if root in ("canada-paycheck-calculator",):
            cc = "ca"
        elif root in ("australia-paycheck-calculator",):
            cc = "au"
        elif p.startswith("calculators/") or p.startswith("us/") or p.startswith("local-tax/") or root in ("", "paycheck-calculator"):
            cc = "us"
        else:
            cc = root
        by_country.setdefault(cc, {}).setdefault(g["id"], []).append(c)

written = 0
for cc, groups in sorted(by_country.items()):
    if cc not in COUNTRIES:
        continue
    name, hub, flag, opening, picker = COUNTRIES[cc]
    total = sum(len(v) for v in groups.values())
    parts = [START,
             '<section class="section countrypage"><div class="wrap">',
             '<h2><img class="flag" src="/assets/flags/%s.svg" alt="" width="28" height="20" loading="lazy"> Everything in %s</h2>' % (flag, name),
             '<p class="sub">%s</p>' % opening]
    if picker:
        purl, plabel, pnote = picker
        opts = []
        base_dir = os.path.join(ROOT, purl)
        for slug in sorted(os.listdir(base_dir)):
            d = os.path.join(base_dir, slug, "index.html")
            if not os.path.isfile(d):
                continue
            page = io.open(d, encoding="utf-8").read()
            t = re.search(r"<title>(.*?)</title>", page, re.S)
            label = re.sub(r"\s*\|.*$", "", re.sub(r"<[^>]+>", "", t.group(1))).strip() if t else slug
            label = re.sub(r"\s*(Income Tax|Paycheck|Tax|Calculator|20\d\d).*$", "", label).strip() or slug
            opts.append('<option value="%s/%s/">%s</option>' % (BASE, purl.rstrip("/") + "/" + slug, label))
        # the US hub carries its own picker at the top of the page; a second one
        # on the same page is a trap, and one of the two ends up dead
        if cc != 'us':
            parts.append('<div class="regionpick"><label for="region-%s">%s</label>'
                         '<select id="region-%s" onchange="if(this.value)location.href=this.value">'
                         '<option value="">Choose</option>%s</select>'
                         '<p class="calc-hint">%s</p></div>'
                         % (cc, plabel, cc, "".join(opts), pnote))
    # one calculator is one calculator: the note reads "1 calculator in 1 topic"
    cw = "calculator" if total == 1 else "calculators"
    tw = "topic" if len(groups) == 1 else "topics"
    parts.append('<p class="calc-note">%d %s in %d %s on this site for %s.</p>'
                 % (total, cw, len(groups), tw, name))
    for gid in [g["id"] for g in manifest["groups"] if g["id"] in groups]:
        items = groups[gid]
        # the US hub lists calculators as plain links rather than cards, so the
        # shared filter needs the country and topic on the list item itself
        lis = "".join('<li data-c="%s" data-cat="%s"><a href="%s">%s</a></li>'
                      % (name, gid, c["url"], c["title"]) for c in items)
        parts.append('<h3 class="countrygroup">%s <span class="count">%d</span></h3><ul class="countrylist">%s</ul>'
                     % (GROUP_NAME[gid], len(items), lis))
    parts.append('<p class="onward-next">Not sure which one? <a href="%s/calculators/all/">All %d calculators</a>, '
                 'grouped by what they answer.</p>' % (BASE, manifest["total"]))
    if cc == 'us':
        parts.append('<script src="/assets/filter-panel.js" defer></script>')
    parts.append("</div></section>")
    parts.append(END)
    block = "\n".join(parts)

    rel = hub.rstrip("/") + "/index.html"
    full = os.path.join(ROOT, rel)
    if not os.path.isfile(full):
        print("NO HUB PAGE", rel)
        continue
    h = io.open(full, encoding="utf-8").read()
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, h, flags=re.S)
    else:
        h = h.replace("</main>", block + "\n</main>", 1)
    io.open(full, "w", encoding="utf-8").write(h)
    written += 1

# every calculator links back to its country
backed = 0
for cc, groups in by_country.items():
    if cc not in COUNTRIES:
        continue
    name, hub, flag, _, _ = COUNTRIES[cc]
    line = ('<p class="onward-next countryback">Country: <a href="%s/%s"><img class="flag" src="/assets/flags/%s.svg" '
            'alt="" width="18" height="13" loading="lazy"> %s</a></p>'
            % (BASE, hub.rstrip("/"), flag, name))
    for gid, items in groups.items():
        for c in items:
            rel = c["url"].replace(BASE + "/", "").rstrip("/") + "/index.html"
            full = os.path.join(ROOT, rel)
            if not os.path.isfile(full):
                continue
            h = io.open(full, encoding="utf-8").read()
            # exactly one country line, ever: drop every previous copy first
            h = re.sub(r'\s*' + re.escape(BACK) + r'.*?</p>', '', h, flags=re.S)
            h = re.sub(r'\s*<p class="onward-next countryback">.*?</p>', '', h, flags=re.S)
            h = re.sub(r'\s*<p class="onward-next">Country: <a .*?</p>', '', h, flags=re.S)
            if rel == hub.rstrip("/") + "/index.html":
                io.open(full, "w", encoding="utf-8").write(h)
                continue
            h = h.replace("</main>", BACK + line + "\n</main>", 1)
            io.open(full, "w", encoding="utf-8").write(h)
            backed += 1

print("country sections written: %d, calculators linked back to their country: %d" % (written, backed))
