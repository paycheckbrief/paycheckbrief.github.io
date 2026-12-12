#!/usr/bin/env python3
"""Build the English Switzerland country page from the manifest.

Run from the repository root:  python3 scripts/build-switzerland.py

The calculator counts come from data/calculators.json, so the page cannot claim
a number the site does not have. The skeleton is the same masthead, nav and
footer as every other page.
"""
import io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
OUT = os.path.join(ROOT, "switzerland/index.html")
TEMPLATE = os.path.join(ROOT, "germany/index.html")

TITLES = {
    "ch/nettolohn-rechner/": ("Net pay calculator (Switzerland)", "AHV/IV/EO, the pension fund and withholding, from gross to net."),
    "ch/70000-franken-brutto-netto/": ("70,000 francs gross to net", "What 70,000 francs a year leaves after contributions and tax."),
    "ch/bundessteuer-rechner/": ("Federal income tax calculator", "The 2026 federal tariff on a taxable income, with the average and marginal rate."),
    "ch/quellensteuer-und-kantonale-steuern/": ("Cantonal, communal and withholding tax", "The federal tax on a taxable income, with the canton's and the capital's multipliers."),
    "ch/kantone/": ("The 26 cantons", "Every canton with its cantonal and communal multiplier."),
    "ch/grenzgaenger-besteuerung/": ("Cross-border workers", "The 4.5% source tax on Swiss pay for a cross-border commuter."),
    "ch/mehrwertsteuer-rechner/": ("VAT calculator", "Swiss VAT at 8.1%, 2.6% and 3.8%."),
    "ch/ahv-renten-rechner/": ("AHV pension calculator", "Contribution years and average income into a monthly pension."),
    "ch/saeule-3a-rechner/": ("Pillar 3a calculator", "The annual pillar 3a limit and the tax it saves."),
    "ch/hypothekarrechner/": ("Mortgage calculator", "Instalment, interest and amortisation on a Swiss mortgage."),
    "ch/sparzinsen-rechner/": ("Savings interest calculator", "Compound interest on a Swiss savings balance."),
    "ch/sozialversicherungen-2026/": ("Social insurance 2026", "The contribution rates and ceilings that apply in 2026."),
}


def main():
    data = json.load(io.open(os.path.join(ROOT, "data/calculators.json"), encoding="utf-8"))
    urls = [c["url"] for g in data["groups"] for c in g["calculators"]]
    ch = [u for u in urls if u.startswith(BASE + "/ch/")]
    ch_rel = [u[len(BASE) + 1:] for u in ch]
    listed = [u for u in ch_rel if u in TITLES]
    cards = []
    for rel in listed:
        t, d = TITLES[rel]
        cards.append('<a class="card" href="%s/%s"><h3>%s</h3><p>%s</p></a>' % (BASE, rel, t, d))
    n = len(listed)
    extra = len(ch_rel) - n

    head = io.open(TEMPLATE, encoding="utf-8").read()
    i = head.find("<main")
    foot = head[head.find("</main>") + len("</main>"):]
    head = head[:i]
    head = head.replace("<title>Income tax in Germany for expats 2026 | Paycheck Brief</title>",
                        "<title>Pay, tax and net pay in Switzerland 2026 | Paycheck Brief</title>")
    head = re.sub(r'<meta name="description" content="[^"]*"',
                  '<meta name="description" content="Swiss pay after AHV/IV/EO, the pension fund, and tax at three levels: federal, cantonal and communal. Every figure from the canton or the federal tariff."', head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*"',
                  '<link rel="canonical" href="https://paycheckbrief.github.io/switzerland/"', head, count=1)

    body = '''<main id="main">
<section class="page">
  <div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/countries/">Countries</a> <span>/</span> <span aria-current="page">Switzerland</span></nav>
  <h1><img class="h1flag" src="/assets/flags/ch.svg" alt="" width="34" height="24" loading="eager"> Pay and tax in Switzerland</h1>
  <p class="lede">Swiss pay is taxed three times: by the confederation, by the canton and by the commune. AHV/IV/EO and the pension fund come off the gross before any of that, which is why the same salary leaves different money in Zug and in Geneva.</p>
  <p>There are __N__ calculators for Switzerland below. Each one runs on the canton's own multiplier or the federal tariff, and each names the document it reads.</p>
  <h2>The calculators <span class="count">__N__</span></h2>
  <div class="cards">
    __CARDS__
  </div>
  <h2>Where to start if you have just arrived</h2>
  <p>The <a href="https://paycheckbrief.github.io/ch/quellensteuer-und-kantonale-steuern/">cantonal, communal and withholding tax page</a> explains the three levels and lets you put a taxable income against a canton. If you live abroad and commute in, the <a href="https://paycheckbrief.github.io/ch/grenzgaenger-besteuerung/">cross-border page</a> covers the 4.5% source tax. The <a href="https://paycheckbrief.github.io/expats/">expats hub</a> compares Switzerland with the rest of Europe.</p>
  <h2>Sources</h2>
  <p>The federal tariff and the withholding rules come from the Swiss federal tax administration and the Federal Act on Direct Federal Tax; the cantonal and communal multipliers come from each canton's published Steuerfuss, collected on <a href="https://paycheckbrief.github.io/ch/kantone/">the 26 cantons</a>. Each calculator page lists the document behind its own numbers.</p>
  <p class="calc-note">Where a canton has not published one of the two multipliers, the calculator does not offer that canton rather than estimate it.</p>
  </div>
</section>
</main>'''
    body = body.replace("__TOTAL__", str(n + extra)).replace("__N__", str(n)).replace("__CARDS__", "\n    ".join(cards))
    page = head + body + foot
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, "w", encoding="utf-8").write(page)
    print("switzerland page: %d calculators listed, %d more in the manifest" % (n, extra))


if __name__ == "__main__":
    main()
