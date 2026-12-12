#!/usr/bin/env python3
"""Build the calculator index from one list of calculators.

Run from the repository root:  python3 scripts/build-calc-index.py

The eight group pages under calculators/ are the list of record: every
calculator on the site is a card on exactly one of them. This script reads
those cards into data/calculators.json and then writes every count on the site
from that file, so no count can disagree with the list:

  calculators/index.html           group counts, "See all N", "Search N"
  calculators/<group>/index.html   "All N calculators in this group"
  calculators/all/index.html       heading, group counts, the complete lists
                                   and the ItemList schema

If a calculator is featured on calculators/index.html but missing from its
group page, the script adds the card to that group page first, so a calculator
can never be invisible on the complete list.

To add a calculator: add its card to its group page (or feature it on the index
with data-cat="<group>"), run this script, and every count moves with it. No
count is typed by hand anywhere. Re-running changes nothing.
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
TODAY = "11 December 2026"

GROUPS = [
    ("salary", "Salary &amp; net pay", "calculators/salary/"),
    ("tax", "Taxes", "calculators/taxes/"),
    ("time", "Hours, dates &amp; time", "calculators/hours-dates-time/"),
    ("loans", "Loans &amp; mortgage", "calculators/loans-mortgage/"),
    ("retirement", "Retirement &amp; benefits", "calculators/retirement-benefits/"),
    ("savings", "Interest &amp; savings", "calculators/interest-savings/"),
    ("fees", "Fees &amp; platform costs", "calculators/fees-platform-costs/"),
    ("health", "Health &amp; pregnancy", "calculators/health-pregnancy/"),
]
GROUP_PATHS = {gid: path for gid, _, path in GROUPS}

# ---------------------------------------------------------------- the order
# Every group page leads with the United States, then a separate section for
# other countries. The rule lives here, not in the pages, so a rebuild cannot
# undo it. Ordering is by what people search for, never alphabetically.
US_PREFIXES = (
    "paycheck-calculator", "paycheck/", "net-pay-by-state-calculator", "us/", "local-tax/",
    "income-tax-calculator", "w4-withholding-calculator", "self-employment-tax-calculator",
    "amortization-schedule-calculator", "car-payment-calculator", "student-loan-calculator",
    "debt-payoff-calculator", "401k-calculator", "retirement-calculator", "fees-and-banks",
    "budgeting-systems", "debt/", "insurance/", "calculators/",
)
COUNTRY_OF_ROOT = {"canada-paycheck-calculator": "ca", "australia-paycheck-calculator": "au",
                   "uk-paycheck-calculator": "uk"}
COUNTRY_ORDER = ["uk", "ie", "de", "fr", "es", "it", "nl", "be", "at", "ch", "lu",
                 "dk", "fi", "no", "pl", "pt", "sv", "ca", "au", "nz"]
COUNTRY_NAME = {"uk": "United Kingdom", "ie": "Ireland", "de": "Germany", "fr": "France",
                "es": "Spain", "it": "Italy", "nl": "Netherlands", "be": "Belgium",
                "at": "Austria", "ch": "Switzerland", "lu": "Luxembourg", "dk": "Denmark",
                "fi": "Finland", "no": "Norway", "pl": "Poland", "pt": "Portugal",
                "sv": "Sweden", "ca": "Canada", "au": "Australia", "nz": "New Zealand"}
# most-wanted first, per group
PRIORITY = {
    "salary": ["paycheck-calculator", "net-pay-by-state-calculator", "cost-of-living", "uk-paycheck-calculator",
               "canada-paycheck-calculator", "australia-paycheck-calculator", "local-tax"],
    "tax": ["income-tax-calculator", "w4-withholding-calculator", "self-employment-tax-calculator", "bonus-tax",
            "california", "pennsylvania", "illinois", "local-tax", "detroit", "ohio"],
    "time": ["hourly-to-salary-calculator", "salary-to-hourly", "overtime", "time-card", "pto", "holiday"],
    "loans": ["mortgage-calculator", "down-payment-calculator", "credit-card-interest",
              "balance-transfer", "car-payment-calculator", "student-loan-calculator",
              "amortization-schedule-calculator", "debt-payoff-calculator"],
    "retirement": ["401k-calculator", "retirement-calculator", "ira", "hsa", "annuity", "pension"],
    "savings": ["compound-interest-calculator", "savings-goal", "cd-", "high-yield", "bond"],
    "fees": ["etsy", "paypal", "stripe", "upwork", "platform"],
    "health": ["bmi", "calorie", "pregnancy", "due-date"],
}
LABELS = json.loads(io.open(os.path.join(ROOT, "data/calculator-labels.json"), encoding="utf-8").read())
NATIVE = re.compile(r'<span class="card-native">(.*?)</span>', re.S)
# Cards that point at a guide section rather than a calculator. They stay
# on the page, under a Guides line, but they are not counted as calculators.
# A card title has to work on its own: on a phone the group heading is often
# off screen, so "FICA" or "RMD" tells a first-time reader nothing.
TITLES = {
    "Take-home pay (US)": "Take-home pay after tax (US)",
    "FICA": "FICA tax (Social Security and Medicare)",
    "RMD": "Required minimum distribution (RMD)",
    "HSA": "HSA contribution limit",
    "Net to gross": "Net to gross pay (the salary behind a take-home figure)",
    "Income tax (US)": "Federal income tax calculator (US)",
    "W-4 withholding": "W-4 withholding calculator",
    "Self-employment tax (1099)": "Self-employment tax calculator (1099)",
    "Bonus tax": "Bonus tax calculator",
    "Mortgage (US)": "Mortgage payment calculator (US)",
    "401(k)": "401(k) balance at retirement",
    "IRA": "IRA contribution calculator",
    "Roth IRA": "Roth IRA contribution calculator",
    "Compound interest": "Compound interest calculator",
    "CD earnings": "CD earnings calculator",
    "Bond price": "Bond price calculator",
    "BMI": "BMI calculator",
    "Due date": "Pregnancy due date calculator",
    "Calories a day": "Daily calorie needs",
    "Mortgage": "Mortgage payment calculator",
    "Paycheck": "Paycheck calculator",
}
GUIDE_ROOTS = ("paycheck", "budgeting-systems", "fees-and-banks", "debt", "insurance",
               "money-law", "deductions-and-your-employer", "insurance-and-paycheck")
GUIDES = {}


def split_country(url):
    p = url.replace(BASE + "/", "")
    root = p.split("/")[0]
    if root in COUNTRY_OF_ROOT:
        return COUNTRY_OF_ROOT[root], p
    if p.startswith(US_PREFIXES) or root == "":
        return "us", p
    return root, p


# How much people search for a calculator, in order, across every group. The
# order follows the order the market leaders use on their own hubs (calculator.net
# lists mortgage, loan, auto loan, interest, payment, retirement, amortization,
# investment, inflation, tax, compound interest, salary first), which is the
# closest public evidence of demand we have. Group priority wins first, this
# list decides inside a group, and the alphabet is only the last tie-break.
GLOBAL = ["paycheck-calculator", "take-home", "income-tax", "mortgage", "auto-loan",
          "car-payment", "loan-calculator", "interest-calculator", "retirement-calculator",
          "401k", "compound", "sales-tax", "inflation", "credit-card", "debt", "student-loan",
          "budget", "cd-calculator", "savings", "overtime", "raise", "bonus", "calorie", "bmi"]


STATE_ORDER = ["california", "texas", "florida", "new-york", "pennsylvania", "illinois",
               "ohio", "georgia", "north-carolina", "michigan", "new-jersey", "virginia",
               "washington", "arizona", "massachusetts", "tennessee", "indiana", "missouri",
               "maryland", "wisconsin", "colorado", "minnesota", "south-carolina", "alabama",
               "louisiana", "kentucky", "oregon", "oklahoma", "connecticut", "utah", "iowa",
               "nevada", "arkansas", "mississippi", "kansas", "new-mexico", "nebraska", "idaho",
               "west-virginia", "hawaii", "new-hampshire", "maine", "montana", "rhode-island",
               "delaware", "south-dakota", "north-dakota", "alaska", "vermont", "wyoming"]


def demand(gid, url):
    """Lower comes first. Group order, then the state order, then the general order."""
    p = url.replace(BASE + "/", "")
    for i, k in enumerate(PRIORITY.get(gid, [])):
        if p.startswith(k) or p.startswith("calculators/" + k) or p.startswith("us/states/" + k):
            return i
    if p.startswith("us/states/"):
        st = p.split("/")[2]
        if st in STATE_ORDER:
            return 40 + STATE_ORDER.index(st)
    for i, k in enumerate(GLOBAL):
        if p.startswith(k) or p.startswith("calculators/" + k):
            return 100 + i
    return 999


def render_group(gid, items):
    """US first, then other countries under their own heading, in demand order."""
    us, other = [], []
    for c in items:
        cc, p = split_country(c["url"])
        if cc == "us":
            us.append(c)
        else:
            other.append((cc, p, c))
    us.sort(key=lambda c: (demand(gid, c["url"]), c["title"].lower()))
    other.sort(key=lambda t: (COUNTRY_ORDER.index(t[0]) if t[0] in COUNTRY_ORDER else 99,
                              t[2]["title"].lower()))
    def card(c, native=None):
        h3 = c["title"] + (' <span class="card-native">%s</span>' % native if native else "")
        return '  <a class="card" href="%s"><h3>%s</h3><p>%s</p></a>\n' % (c["url"], h3, c["desc"])
    out = ['<h2 id="united-states">United States <span class="card-count">%d calculators</span></h2>\n' % len(us),
           '<div class="cards">\n', "".join(card(c) for c in us), '</div>\n']
    out.append('<h2 id="other-countries">Other countries <span class="card-count">%d calculators</span></h2>\n' % len(other))
    out.append('<p class="sectionnote">These pages are in the country\u2019s own language; the title and summary here are in English.</p>\n')
    out.append('<div class="cards">\n')
    last = None
    for cc, p, c in other:
        if cc != last:
            out.append('  <p class="card-country">%s</p>\n' % COUNTRY_NAME.get(cc, cc.upper()))
            last = cc
        native = None
        label = LABELS.get(p)
        if label:
            native = c["native"] if c.get("native") else None
        elif not re.search(r"\b(the|and|for|with|your|what|how|work|pay|tax)\b", c["desc"], re.I):
            # no English label and the page's own summary is not in English: say in
            # English what the card is rather than showing the country's language
            c = dict(c, desc="How it works out on %s\u2019s 2026 rules, with the official source cited."
                     % COUNTRY_NAME.get(cc, cc.upper()))
        out.append(card(c, native))
    out.append('</div>\n')
    gl = GUIDES.get(gid) or []
    if gl:
        out.append('<p class="groupguides">Guides for this group: %s</p>\n'
                   % " \u00b7 ".join('<a href="%s">%s</a>' % (u, t) for u, t in gl))
    return "".join(out)

# Section guide hubs are not calculators: they are cards on a group page so the
# group can be browsed, but they must not be counted as tools.
GUIDE_HUBS = {"paycheck/", "budgeting-systems/", "fees-and-banks/", "debt/", "insurance/",
              "deductions-and-your-employer/", "money-law/", "insurance-and-paycheck/"}

CARD = re.compile(r'<a class="card" href="([^"]+)"[^>]*><h3>(.*?)</h3><p>(.*?)</p></a>', re.S)
FEATURED = re.compile(r'<a class="calc-card" href="([^"]+)"[^>]*data-cat="([a-z]+)"[^>]*>(.*?)</a>', re.S)


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def write(rel, text):
    full = os.path.join(ROOT, rel)
    parent = os.path.dirname(full)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    io.open(full, "w", encoding="utf-8").write(text)


def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&amp;", "&").replace("&hellip;", "\u2026").replace("&mdash;", "\u2014")
    s = s.replace("&nbsp;", " ").replace("&quot;", '"')
    return re.sub(r"\s+", " ", s).strip()


# ------------------------------------------------- reconcile index and groups
idx = read("calculators/index.html")
listed = set()
for gid, name, path in GROUPS:
    for url in re.findall(r'<a class="card" href="([^"]+)"', read(path + "index.html")):
        listed.add(url)

added = []
for url, cat, block in FEATURED.findall(idx):
    if url in listed or cat not in GROUP_PATHS:
        continue
    title = clean(re.search(r"<strong>(.*?)</strong>", block).group(1))
    desc = re.search(r'<p class="cc-(?:desc|sub)">(.*?)</p>', block, re.S)
    desc = desc.group(1) if desc else ""
    path = GROUP_PATHS[cat]
    page = read(path + "index.html")
    card = '<a class="card" href="%s"><h3>%s</h3><p>%s</p></a>\n  ' % (url, title, desc)
    start = page.find('<div class="cards">')
    if start < 0:
        raise SystemExit("no cards block on " + path + "index.html")
    end = page.find('</div>', start)
    if end < 0:
        raise SystemExit("unclosed cards block on " + path + "index.html")
    page = page[:end] + card + page[end:]
    write(path + "index.html", page)
    listed.add(url)
    added.append((cat, title))

# ---------------------------------------------------------------- the list
manifest = {"generated": "2026-12-11", "total": 0, "groups": []}
for gid, name, path in GROUPS:
    html = read(path + "index.html")
    cards = CARD.findall(html)
    if not cards:
        raise SystemExit("no cards found on " + path)
    seen = set()
    items = []
    guides = []
    for url, title, desc in cards:
        if url in seen:
            continue
        if url.replace(BASE + "/", "") in GUIDE_HUBS:
            continue
        seen.add(url)
        root = url.replace(BASE + "/", "").split("/")[0]
        if root in GUIDE_ROOTS and not url.replace(BASE + "/", "").startswith("calculators/"):
            guides.append((url, clean(NATIVE.sub("", title))))
            continue
        native = NATIVE.search(title)
        native = clean(native.group(1)) if native else None
        title_clean = clean(NATIVE.sub("", title))
        label = LABELS.get(url.replace(BASE + "/", ""))
        if label:
            title_clean, desc = label["title"], label["desc"]
            native = label.get("native") or native
        # the summary always comes from the page itself or from the label file,
        # never from the card text, so a rebuilt card cannot feed on its own output
        own = ""
        rel = url.replace(BASE + "/", "").rstrip("/") + "/index.html"
        full = os.path.join(ROOT, rel)
        if os.path.isfile(full):
            meta = re.search(r'<meta name="description" content="([^"]*)"',
                             io.open(full, encoding="utf-8").read())
            if meta:
                own = clean(meta.group(1))
        if not label and own:
            desc = own
        title_clean = TITLES.get(title_clean, title_clean)
        item = {"url": url, "title": title_clean, "desc": clean(desc)}
        if native:
            item["native"] = native
        items.append(item)
    manifest["groups"].append({"id": gid, "name": clean(name), "path": path,
                               "count": len(items), "calculators": items,
                               "guides": [{"url": u, "title": t} for u, t in guides]})
    manifest["total"] += len(items)

for g in manifest["groups"]:
    GUIDES[g["id"]] = [(x["url"], x["title"]) for x in g.get("guides", [])]
counts = {g["id"]: g["count"] for g in manifest["groups"]}
by_path = {g["path"]: g["count"] for g in manifest["groups"]}
total = manifest["total"]
write("data/calculators.json", json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")

# ---------------------------------------------------------------- index page
for gid, name, path in GROUPS:
    idx = re.sub(r'(<h3 class="calc-sec" id="%s">.*?<span class="count">)\d+(</span>)' % gid,
                 lambda m, n=counts[gid]: m.group(1) + str(n) + m.group(2), idx, flags=re.S)


def see_all(m):
    url, label = m.group(1), m.group(2)
    n = by_path.get(url.replace(BASE + "/", ""), total)
    return '<a href="%s">See all %d %s' % (url, n, label)


idx = re.sub(r'<a href="(%s/calculators/[a-z-]+/)">See all \d+ ([^<]*)' % re.escape(BASE), see_all, idx)
idx = re.sub(r"Search \d+ calculators", "Search %d calculators" % total, idx)
idx = re.sub(r"All \d+ calculators</a>", "All %d calculators</a>" % total, idx)
write("calculators/index.html", idx)

# ---------------------------------------------------------------- group pages
for g in manifest["groups"]:
    gid, path = g["id"], g["path"]
    html = read(path + "index.html")
    html = re.sub(r"All \d+ calculators in this group",
                  "All %d calculators in this group" % g["count"], html)
    start = re.search(r'<h2 id="(?:united-states|all)">', html)
    if not start:
        raise SystemExit("no card section on " + path)
    end = None
    for m in re.finditer(r'\n<h2 ', html[start.start():]):
        pos = start.start() + m.start()
        tag = html[pos:pos + 90]
        if 'id="united-states"' in tag or 'id="other-countries"' in tag:
            continue
        end = pos
        break
    if end is None:
        raise SystemExit("no closing heading after the cards on " + path)
    html = html[:start.start()] + render_group(gid, g["calculators"]) + html[end:]
    write(path + "index.html", html)

# ---------------------------------------------------------------- all page
allrel = "calculators/all/index.html"
html = read(allrel)
html = re.sub(r"<h1>All \d+ calculators</h1>", "<h1>All %d calculators</h1>" % total, html)
html = re.sub(r"<title>All \d+ Calculators, by Group",
              "<title>All %d Calculators, by Group" % total, html)
for gid, name, path in GROUPS:
    html = re.sub(r'(<h2 id="%s">.*?<span class="count">)\d+(</span>)' % gid,
                  lambda m, n=counts[gid]: m.group(1) + str(n) + m.group(2), html, flags=re.S)
html = re.sub(r'<p class="calc-note">\d+ calculators in \d+ groups\. Reviewed [^<]*</p>',
              '<p class="calc-note">%d calculators in %d groups. Reviewed %s.</p>'
              % (total, len(GROUPS), TODAY), html)

lists = []
for g in manifest["groups"]:
    lis = "".join('<li><a href="%s">%s</a></li>' % (c["url"], c["title"]) for c in g["calculators"])
    lists.append('<ul class="idxlist">%s</ul>' % lis)
placeholders = re.findall(r'<ul class="idxlist">.*?</ul>', html, re.S)
if len(placeholders) != len(GROUPS):
    raise SystemExit("expected %d idxlist blocks, found %d" % (len(GROUPS), len(placeholders)))
out = html
for old, new in zip(placeholders, lists):
    out = out.replace(old, new, 1)
html = out

items = []
pos = 0
for g in manifest["groups"]:
    for c in g["calculators"]:
        pos += 1
        items.append({"@type": "ListItem", "position": pos, "name": c["title"], "url": c["url"]})
schema = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    "name": "All %d calculators" % total,
    "url": BASE + "/calculators/all/",
    "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": BASE + "/"},
    "mainEntity": {"@type": "ItemList", "numberOfItems": total, "itemListElement": items},
}
new_ld = '<script type="application/ld+json">%s</script>' % json.dumps(schema, ensure_ascii=False)
html = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "CollectionPage", "name": "All \d+ calculators".*?</script>',
              lambda m: new_ld, html, count=1, flags=re.S)
write(allrel, html)

print("total:", total)
for g in manifest["groups"]:
    print("  %-12s %3d  %s" % (g["id"], g["count"], g["name"]))
if added:
    print("added to their group page from the index:")
    for cat, title in added:
        print("   %-12s %s" % (cat, title))

known = set(c["url"] for g in manifest["groups"] for c in g["calculators"])
missing = sorted(set(u for u, _, _ in FEATURED.findall(read("calculators/index.html")) if u not in known))
if missing:
    print("WARNING: still on no group page:")
    for u in missing:
        print("   ", u)

# ---------------------------------------------------------------- home page
# The home page carries the same counts as the index: the hero search box, the
# countries heading, one number on each country card, and the two section
# headings. All of them come from the same manifest, so they cannot drift.
country_counts = {}
for g in manifest["groups"]:
    for c in g["calculators"]:
        cc, _ = split_country(c["url"])
        country_counts[cc] = country_counts.get(cc, 0) + 1
n_countries = len(country_counts)
other_total = sum(n for cc, n in country_counts.items() if cc != "us")

homerel = "index.html"
home = read(homerel)
home = re.sub(r"Paycheck and tax calculators for \d+ countries",
              "Paycheck and tax calculators for %d countries" % n_countries, home)
home = re.sub(r'placeholder="Search \d+ calculators"',
              'placeholder="Search %d calculators"' % total, home)
# The hero sentence "Or start from all N calculators" carries the same count.
# It is written here as well as by build-home-hero.py, so a run of this script
# alone cannot leave the two numbers disagreeing.
home = re.sub(r'all \d+ calculators', 'all %d calculators' % total, home)
home = re.sub(r'<span class="count">\d+ countries &middot; \d+ country calculators</span>',
              '<span class="count">%d countries &middot; %d country calculators</span>'
              % (n_countries, other_total), home)


def fix_country_card(m):
    cc, _ = split_country(m.group(1))
    n = country_counts.get(cc, 0)
    return m.group(0).replace('<span class="ccount">%s</span>' % m.group(2),
                              '<span class="ccount">%d</span>' % n, 1)


home = re.sub(r'<a class="countrycard" href="([^"]+)">.*?<span class="ccount">(\d+)</span></a>',
              fix_country_card, home, flags=re.S)

popular = re.search(r'<section class="section" id="popular">.*?</section>', home, re.S)
if popular:
    n = len(re.findall(r'<a class="calc-card"', popular.group(0)))
    block = re.sub(r'Most used <span class="count">\d+ calculators</span>',
                   'Most used <span class="count">%d calculators</span>' % n, popular.group(0))
    home = home[:popular.start()] + block + home[popular.end():]
home = re.sub(r'Browse by topic <span class="count">\d+ groups</span>',
              'Browse by topic <span class="count">%d groups</span>' % len(GROUPS), home)
write(homerel, home)
print("home page: %d countries, %d country calculators, %d total" % (n_countries, other_total, total))

print("wrote data/calculators.json and updated the index pages")

# The nav search field on every page carries the count too. It was frozen into
# the pages by build-mobile-search.py, so it is rewritten here from the same
# manifest, for every page, every run.
nav_fixed = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in ("node_modules", "scripts")]
    for name in filenames:
        if not name.endswith(".html"):
            continue
        path = os.path.join(dirpath, name)
        text = io.open(path, encoding="utf-8").read()
        new = re.sub(r"Search \d+ calculators and guides",
                     "Search %d calculators and guides" % total, text)
        if new != text:
            io.open(path, "w", encoding="utf-8").write(new)
            nav_fixed += 1
print("nav search count rewritten on %d pages" % nav_fixed)


