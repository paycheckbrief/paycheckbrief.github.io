#!/usr/bin/env python3
"""Give a country hub the source list its calculators already declare.

Run before build-country-sources.py:  python3 scripts/build-hub-sources.py

Three hubs (Netherlands, Austria, Ireland) carried no external source list, so the
country filter on /calculators/ had nothing to show. The documents are already on
the country's own calculator pages; this collects them, dedupes them, and writes
the list onto the hub under a heading in the country's language.
"""
import glob
import io
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {
    "nl": ("Bronnen", "De documenten waarop de bedragen op deze pagina's berusten. Elke rekenmachine noemt zijn eigen bron met de datum waarop die is gecontroleerd."),
    "at": ("Quellen", "Die Dokumente, aus denen die Beträge auf diesen Seiten stammen. Jeder Rechner nennt seine eigene Quelle mit dem Datum der Prüfung."),
    "ie": ("Sources", "The documents the figures on these pages come from. Each calculator names its own source with the date it was checked."),
}
MARK = "<!-- hub-sources:auto -->"

# A link whose anchor text is just a domain tells the reader nothing, and a link that
# cannot be opened tells them less. Both are fixed here, in the generator, so the next
# rebuild cannot undo it.
LABELS = {
    "inhoud_van_de_regeling/inhoud_van_de_regeling": "Belastingdienst, inhoud van de expatregeling (30%-regeling)",
    "voorwaarden_voor_de_30procentregeling1/deskundigheidsvereiste": "Belastingdienst, deskundigheidsvereiste: de salarisnorm",
    "boxen_en_tarieven/overzicht_tarieven_en_schijven": "Belastingdienst, tarieven en schijven box 1",
}
EXCLUDE = ("usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere",)


def collect(slug):
    seen = {}
    counts = Counter()
    for path in glob.glob(os.path.join(ROOT, slug, "*", "index.html")):
        text = io.open(path, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r'<a[^>]+href="(https?://[^"]+)"[^>]*>(.*?)</a>', text, re.S):
            href, label = m.group(1), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
            if "paycheckbrief.github.io" in href or len(label) < 12:
                continue
            if any(x in href for x in EXCLUDE):
                continue
            for frag, better in LABELS.items():
                if frag in href:
                    label = better
            counts[href] += 1
            seen.setdefault(href, label[:180])
    top = [h for h, _ in counts.most_common(8)]
    return [(seen[h], h) for h in top]


def main():
    for slug, (heading, note) in TARGETS.items():
        hub = os.path.join(ROOT, slug, "index.html")
        if not os.path.isfile(hub):
            continue
        docs = collect(slug)
        if not docs:
            print("no documents found for", slug)
            continue
        items = "".join('<li><a href="%s" rel="nofollow" target="_blank">%s</a></li>' % (h, t) for t, h in docs)
        block = '%s\n<section class="section" id="sources"><div class="wrap"><h2>%s</h2><p>%s</p><ul class="srclist">%s</ul></div></section>\n' % (MARK, heading, note, items)
        html = io.open(hub, encoding="utf-8").read()
        if MARK in html:
            html = re.sub(re.escape(MARK) + r".*?</section>\n", lambda m: block, html, flags=re.S)
        else:
            html = html.replace("</body>", block + "</body>")
        io.open(hub, "w", encoding="utf-8").write(html)
        print("%s: %d documents written to the hub" % (slug, len(docs)))


if __name__ == "__main__":
    main()
