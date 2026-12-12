#!/usr/bin/env python3
"""Put each country's own source documents behind the country filter on /calculators/.

Run after build-index-cards.py:  python3 scripts/build-country-sources.py

The lists come from the country hub pages themselves, which are where the documents
are already declared, so a filtered view shows the same documents as the hub with
the same dates, and nothing is retyped.
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "calculators/index.html")

HUBS = {
    "Germany": "de", "Austria": "at", "Netherlands": "nl", "Luxembourg": "lu",
    "Ireland": "ie", "Switzerland": "ch", "United Kingdom": "uk", "Belgium": "be",
    "France": "fr", "Spain": "es", "Italy": "it", "Poland": "pl", "Sweden": "sv",
    "Denmark": "dk", "Norway": "no", "Finland": "fi", "Portugal": "pt",
    "Canada": "canada-paycheck-calculator", "Australia": "australia-paycheck-calculator",
    "New Zealand": "nz",
}
START = "<!-- country-sources:start -->"
END = "<!-- country-sources:end -->"


def sources_for(path):
    text = io.open(path, encoding="utf-8", errors="ignore").read()
    best = []
    for ul in re.findall(r"<ul[^>]*>(.*?)</ul>", text, re.S):
        items = []
        for li in re.findall(r"<li[^>]*>(.*?)</li>", ul, re.S):
            href = re.search(r'href="(https?://[^"]+)"', li)
            if not href or "paycheckbrief.github.io" in href.group(1):
                continue
            label = re.sub(r"<[^>]+>", "", li)
            label = re.sub(r"\s+", " ", label).strip()
            if len(label) < 12:
                continue
            items.append({"t": label[:220], "h": href.group(1)})
        if len(items) > len(best):
            best = items
    return best[:8]


def main():
    data = {}
    for name, slug in HUBS.items():
        path = os.path.join(ROOT, slug, "index.html")
        if os.path.isfile(path):
            items = sources_for(path)
            if items:
                data[name] = items
    payload = json.dumps(data, ensure_ascii=False)
    html = io.open(INDEX, encoding="utf-8").read()
    block = '%s\n<script id="country-sources" type="application/json">%s</script>\n%s' % (START, payload, END)
    if START in html:
        html = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, html, flags=re.S)
    else:
        html = html.replace("</body>", block + "\n</body>")
    io.open(INDEX, "w", encoding="utf-8").write(html)
    print("country source lists embedded: %d countries, %d documents"
          % (len(data), sum(len(v) for v in data.values())))


if __name__ == "__main__":
    main()
