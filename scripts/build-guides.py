#!/usr/bin/env python3
"""Build /guides/, the index of everything on the site that is not a calculator.

Run from the repository root:  python3 scripts/build-guides.py

Each entry is checked against the file system before it is printed, so the index
cannot link to a page that does not exist, and the count in the heading is the
number of entries actually printed.
"""
import io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
OUT = os.path.join(ROOT, "guides/index.html")
TEMPLATE = os.path.join(ROOT, "germany/index.html")

SECTIONS = [
    ("Working abroad", "What changes when you are paid in one country and taxed in another.", [
        ("expats/", "Expats in Europe", "Which country taxes the salary, what residence means, and how the treaties split it."),
        ("germany/", "Germany for expats", "Tax classes, the federal tariff, social contributions and the 183-day rule."),
        ("switzerland/", "Switzerland", "Federal, cantonal and communal tax, AHV and the withholding rules."),
        ("ch/grenzgaenger-besteuerung/", "Swiss cross-border workers", "The 4.5% source tax for commuters into Switzerland."),
        ("ch/quellensteuer-und-kantonale-steuern/", "Swiss withholding and cantonal tax", "The three levels of Swiss tax on one salary."),
        ("lu/frontaliers/", "Luxembourg cross-border workers", "Which country taxes the pay, and what the treaty changes."),
        ("lu/classes-impot-et-frontaliers/", "Luxembourg tax classes", "Class 1 against class 2 at the same salary."),
        ("nl/30-procent-regeling/", "The Dutch 30% ruling", "Who qualifies, for how long, and what it leaves net."),
        ("ie/residence-and-split-year/", "Irish residence and split-year", "The 183-day and 280-day tests, and the 30-day exception."),
    ]),
    ("Countries", "Every country the site covers, with its calculators.", [
        ("countries/", "All countries", "Flags, hubs and the calculators behind each one."),
    ]),
    ("How pay works", "The rules behind the numbers, explained without a calculator.", [
        ("income/", "Income", "What counts as pay, and what comes off it."),
        ("deductions-and-your-employer/", "Deductions and your employer", "What your employer takes out, and why."),
        ("capital-gains/", "Capital gains", "How gains are taxed, and where the rate comes from."),
        ("debt/", "Debt", "Interest, minimums and what a balance really costs."),
        ("insurance/", "Insurance", "Premiums, cover and the parts that pay out."),
        ("budgeting-systems/", "Budgeting systems", "The main ways of splitting a paycheck, and what each assumes."),
        ("cost-of-living/", "Cost of living", "Why the same salary is not the same money in two places."),
        ("fees-and-banks/", "Fees and banks", "The charges that eat a paycheck quietly."),
        ("money-law/", "Money and the law", "The rules that decide what an employer may deduct."),
    ]),
]


def main():
    rows = []
    total = 0
    for title, sub, items in SECTIONS:
        cards = []
        for rel, name, desc in items:
            if not os.path.isfile(os.path.join(ROOT, rel, "index.html")):
                continue
            cards.append('<a class="card" href="%s/%s"><h3>%s</h3><p>%s</p></a>' % (BASE, rel, name, desc))
        if not cards:
            continue
        total += len(cards)
        rows.append('<h2>%s <span class="count">%d</span></h2>\n  <p class="sub">%s</p>\n  <div class="cards">\n    %s\n  </div>'
                    % (title, len(cards), sub, "\n    ".join(cards)))

    tpl = io.open(TEMPLATE, encoding="utf-8").read()
    i = tpl.find("<main")
    head = tpl[:i]
    foot = tpl[tpl.find("</main>") + len("</main>"):]
    head = head.replace("<title>Income tax in Germany for expats 2026 | Paycheck Brief</title>",
                        "<title>Guides: pay, tax and residence explained | Paycheck Brief</title>")
    head = re.sub(r'<meta name="description" content="[^"]*"',
                  '<meta name="description" content="Every guide on Paycheck Brief: working abroad, residence tests, tax classes and the rules behind the calculators."', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*"',
                  '<link rel="canonical" href="https://paycheckbrief.github.io/guides/"', head, count=1)

    body = ('<main id="main">\n<section class="page">\n  <div class="wrap">\n'
            '  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <span aria-current="page">Guides</span></nav>\n'
            '  <h1>Guides</h1>\n'
            '  <p class="lede">Everything on the site that explains a rule rather than calculating it: %d guides, grouped by the question they answer.</p>\n'
            '  %s\n'
            '  <h2>Looking for a calculator instead?</h2>\n'
            '  <p><a href="https://paycheckbrief.github.io/calculators/all/">All %d calculators</a>, or <a href="https://paycheckbrief.github.io/calculators/">browse by country and kind</a>.</p>\n'
            '  </div>\n</section>\n</main>' % (total, "\n  ".join(rows), 0))
    import json
    data = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    body = body.replace("All 0 calculators", "All %d calculators" % data["total"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, "w", encoding="utf-8").write(head + body + foot)
    print("guides index: %d entries" % total)


if __name__ == "__main__":
    main()
