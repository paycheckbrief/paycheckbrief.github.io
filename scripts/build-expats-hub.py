#!/usr/bin/env python3
"""
Create expats/index.html: the English hub that owns the expat subject.

Run from the repository root:  python3 scripts/build-expats-hub.py

Not a calculator. It answers the questions that come before a rate: which
country taxes you and on what basis, what residence means, what a treaty does
about double taxation, and what changes when you work across a border. Then it
hands the reader to the country page that answers his case.

Every claim here is sourced to a text that was read, not to a link that opens.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "expats/index.html"
TEMPLATE = "countries/index.html"
UPDATED = "11 December 2026"
URL = "https://paycheckbrief.github.io/expats/"

TITLE = "Working in Europe: which country taxes your salary 2026 | Paycheck Brief"
DESC = ("If you work in Europe and were not born there: residence versus source, what the 183 days in a "
        "treaty really decide, how double taxation is removed, and every country page in one place.")

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Working in Europe: which country taxes your salary 2026">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-16.png" sizes="16x16" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="https://paycheckbrief.github.io/assets/icon-180.png">
<meta property="og:image" content="https://paycheckbrief.github.io/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="https://paycheckbrief.github.io/assets/og.png">
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=791752ef">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Working in Europe: which country taxes your salary 2026", "url": "%(url)s", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Countries", "item": "https://paycheckbrief.github.io/countries/"}, {"@type": "ListItem", "position": 3, "name": "Working in Europe", "item": "%(url)s"}]}</script>
</head><body>
""" % {"title": TITLE, "desc": DESC, "url": URL}


def card(name, who, href, link_text, note=""):
    n = ('\n    <p class="calc-hint">%s</p>' % note) if note else ""
    return ('  <div class="card">\n    <h3>%s</h3>\n    <p>%s</p>\n    <p><a href="%s">%s</a></p>%s\n  </div>\n'
            % (name, who, href, link_text, n))


BODY = """
  <h2>The question that decides everything: where are you resident?</h2>
  <p>Every country in Europe taxes two groups of people differently. The people who live there are taxed on their worldwide income. Everyone else is taxed only on the income that comes from that country. Which group you are in decides more about your bill than any rate on this site.</p>
  <p>Germany states the test in two parts, and it is a useful one to hold on to because the shape repeats across Europe. You are fully taxable if you have a home available to you there, or if you have your habitual abode there. The first is not a question of how many days you spend: a flat you keep and can use is enough. The second is a stay that shows you are not just passing through, and a continuous stay of more than six months counts from the first day, with short interruptions ignored.</p>
  <p>Neither part of that test is a day count you can game, and neither of them is the 183 days people talk about. Each country phrases its own version differently, and the country pages below state the version that applies to them.</p>

  <h2>The 183 days in a treaty is a different 183 days</h2>
  <p>This is the most common confusion in writing about expat tax, and this site had it too. The 183 days in a double taxation treaty is not a residence test. It is one of three conditions in Article 15 of the OECD Model Convention, and it decides only whether the country where you work may tax your salary while you stay resident at home.</p>
  <p>The three conditions are cumulative. The country where you work may not tax the salary if you are present there for no more than 183 days in the fiscal year concerned, the employer is not resident in that country, and the salary is not borne by a permanent establishment the employer has there. If all three hold, only your home country taxes the salary. If any one of them fails, the country where you work may tax it as well, and the treaty then decides how the second charge is removed.</p>
  <p>Two things follow. A treaty day count cannot make you a resident, and a residence test cannot be replaced by counting 183 days. The model says fiscal year; a number of treaties replace that with a rolling twelve-month period, so read the article in your own treaty rather than the summary.</p>

  <h2>What a treaty does about double taxation</h2>
  <p>A treaty divides the right to tax. For a salary it usually gives the country where you physically work the first claim, with an exception for short assignments and a separate rule for commuters. Where both countries end up with a claim, the treaty removes the second charge in one of two ways: your home country exempts the income and gives up its tax on it, or it taxes the income and credits the foreign tax against its own bill.</p>
  <p>The difference is not academic. Under a credit you still file at home and you may still owe something there. Under an exemption you may owe nothing at home, but you also lose the allowance that income would have used up. The same salary can therefore produce a different answer in two countries with the same rates, because the method differs and not the rate.</p>
  <p>No treaty rate is given on this page. The rate is not the point, and a wrong one would be worse than none. What you need from your own tax office is a certificate of residence proving where you are taxable, and the article of the treaty that applies to your income.</p>

  <h2>When you cross a border every day</h2>
  <p>The German-Swiss border has its own article rather than the general rule. Under Article 15a of that treaty the country where you live keeps the primary right to tax the salary, and Switzerland withholds 4.5 percent of the gross at source. Germany credits that amount and applies the progression method to the rest, which is why the Swiss deduction is a prepayment and not the bill.</p>
  <p>The Luxembourg border works the other way for most commuters: the salary stays taxable in Luxembourg, and what changes with the days is how much of the year still counts as Luxembourg work. Up to 34 days of telework a year, the whole salary remains taxable in Luxembourg for residents of Belgium, France and Germany; beyond that the excess days can be taxed where you live, with a recalculation in both countries.</p>
  <p>Both of those are day counts that decide money, which is why each has its own page below rather than a paragraph here.</p>

  <h2>The country pages, and who each one is for</h2>
  <div class="card">
    <h3>Germany</h3>
    <p>For someone with a foreign passport working in Germany: the 2026 bands and contributions, tax classes, the residence test, a foreign employer, and what the treaty does.</p>
    <p><a href="https://paycheckbrief.github.io/germany/">Income tax in Germany for expats 2026</a></p>
  </div>
  <div class="card">
    <h3>Switzerland, cross-border from Germany</h3>
    <p>For a German resident commuting to a Swiss job: who counts as a cross-border commuter, the 4.5 percent deduction under Article 15a, and where the salary is really taxed.</p>
    <p><a href="https://paycheckbrief.github.io/ch/grenzgaenger-besteuerung/">Cross-border commuters (Switzerland)</a></p>
    <p class="calc-hint">Written in German at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Switzerland, withholding and cantonal tax</h3>
    <p>For a foreign employee paid through Swiss payroll: why the withholding is not final, why the canton changes the bill, and when you are assessed on a return instead.</p>
    <p><a href="https://paycheckbrief.github.io/ch/quellensteuer-und-kantonale-steuern/">Kantonssteuern, Gemeindesteuern und Quellensteuer</a></p>
    <p class="calc-hint">Written in German at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Luxembourg, cross-border workers</h3>
    <p>For a resident of Belgium, France or Germany working in Luxembourg: the contributions, the 34-day telework threshold, and where the salary is taxed.</p>
    <p><a href="https://paycheckbrief.github.io/lu/frontaliers/">Travailler au Luxembourg en habitant à l'étranger</a></p>
    <p class="calc-hint">Written in French at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Luxembourg, tax classes</h3>
    <p>For a Luxembourg employee choosing a tax class, and for a cross-border worker working out which country's rules decide the net.</p>
    <p><a href="https://paycheckbrief.github.io/lu/classes-impot-et-frontaliers/">Classes d'impôt et frontaliers</a></p>
    <p class="calc-hint">Written in French at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Luxembourg, impatriate regime</h3>
    <p>For someone recruited to Luxembourg from abroad: the 50 percent exemption, the 400,000 euro ceiling, the salary floor and the conditions that decide whether you qualify at all.</p>
    <p><a href="https://paycheckbrief.github.io/lu/calculateur-impatries/">Impatriate regime (Luxembourg)</a></p>
    <p class="calc-hint">Written in French at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Netherlands, 30% ruling</h3>
    <p>For a new arrival in the Netherlands: what the 30 percent exemption is worth on a Dutch salary in 2026, and the salary norm you have to meet to get it.</p>
    <p><a href="https://paycheckbrief.github.io/nl/30-procent-regeling/">30%-regeling (Nederland)</a></p>
    <p class="calc-hint">Written in Dutch at the moment; an English version is being prepared.</p>
  </div>
  <div class="card">
    <h3>Ireland, residence and the split year</h3>
    <p>For someone who has just moved to Ireland or left it: the day tests that decide residence, and when split-year treatment applies in the year you arrive.</p>
    <p><a href="https://paycheckbrief.github.io/ie/residence-and-split-year/">Irish tax residence and split-year</a></p>
  </div>

  <h2>What this page does not do</h2>
  <p>It gives no rates, no treaty rates and no answer for your own case. Residence turns on facts about your home, your family and your days, and a treaty turns on the article that names your two countries. What this page does is put the questions in the order they are actually decided, so that the country page you open is the one that settles your case rather than the one that happens to rank.</p>
  <p>If you are arriving, the two things worth doing first are the ones people leave until later: register your address, and keep the tax identification number you are given. Payroll cannot run properly without it, and it follows you even if you leave and come back.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources</h2>
    <p>German residence test: &sect; 1 of the Income Tax Act (unlimited liability on a domicile or habitual abode) and &sect;&sect; 8 and 9 of the Fiscal Code (domicile as an available home; habitual abode, with a continuous stay of more than six months counting from the first day), at <a href="https://www.gesetze-im-internet.de/estg/__1.html" rel="nofollow noopener" target="_blank">gesetze-im-internet.de</a> and the Federal Ministry of Finance's official text of &sect; 9 AO at <a href="https://amtliche-handbuecher.bundesfinanzministerium.de/ao/2026/Abgabenordnung/Erster-Teil/Zweiter-Abschnitt/Paragraf-9/inhalt.html" rel="nofollow noopener" target="_blank">amtliche-handbuecher.bundesfinanzministerium.de</a>.</p>
    <p>Treaty rule for employment income: Article 15 of the OECD Model Tax Convention, read in the official text at <a href="https://legalinstruments.oecd.org/public/doc/471/471.en.pdf" rel="nofollow noopener" target="_blank">legalinstruments.oecd.org</a>. German-Swiss commuters: Article 15a of the treaty between Germany and Switzerland at <a href="https://www.fedlex.admin.ch/eli/cc/1972/3072_3123_2814/de" rel="nofollow noopener" target="_blank">fedlex.admin.ch</a>, and the Swiss certificate of residence for cross-border commuters Gre-1a from the <a href="https://www.estv.admin.ch" rel="nofollow noopener" target="_blank">Federal Tax Administration</a>.</p>
    <p>Luxembourg telework threshold: the 34-day rule for residents of Belgium, France and Germany, as published by the Luxembourg direct tax administration and read on our <a href="https://paycheckbrief.github.io/lu/frontaliers/">Luxembourg cross-border page</a>.</p>
    <p class="reviewed">Last reviewed {updated}. This is general information, not tax advice: your residence, your treaty and your home country's rules decide your case, and a tax adviser in the country where you are taxable should confirm it.</p>
  </div>
  </section>
"""


def main():
    tpl = io.open(os.path.join(ROOT, TEMPLATE), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    crumbs = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> '
              '<span>/</span> <a href="https://paycheckbrief.github.io/countries/">Countries</a> '
              '<span>/</span> <span aria-current="page">Working in Europe</span></nav>\n')
    top = (crumbs +
           '  <h1>Working in Europe: which country taxes your salary 2026</h1>\n'
           '  <div class="byline">\n'
           '      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>\n'
           '      <span>Updated <time datetime="2026-12-11">11 December 2026</time></span>\n'
           '      <span>8 min read</span>\n'
           '    </div>\n'
           '  <p class="lede">If you are moving to Europe to work, or already working somewhere you were not born, this page is the map. It gives no rates. It puts the questions in the order they are decided, then sends you to the country page that answers yours.</p>\n')

    body = BODY.replace("{updated}", UPDATED)
    new = (HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n'
           + top + body + '  </div>\n</section>\n</main>\n\n' + footer)

    path = os.path.join(ROOT, PAGE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
