#!/usr/bin/env python3
"""Give every calculator all the topics it genuinely belongs to, from the data.

Run after build-calc-index.py:  python3 scripts/build-topics.py

A payroll tax calculator is both Salary & net pay and Taxes. A VAT calculator is
Taxes. A mortgage calculator is Loans & mortgage. The primary topic is the group
the card sits in; the extra topics come from the slug, so a new calculator gets
them without anyone editing a page. The same map rewrites the data-cat attribute
on the cards in calculators/index.html, which is what the filter reads.
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "calculators/index.html")

RULES = [
    ("tax", r"tax|steuer|impot|impuesto|irpef|skatt|vero|belasting|imposta|podatek|"
            r"vat|btw|tva|mwst|moms|iva|alv|gst|umsatzsteuer|mehrwertsteuer|"
            r"kapitalertrag|capital-gains|withholding|loonheffing|refund|net-to-gross|reverse-tax"),
    ("salary", r"paycheck|pay-|pay$|salary|wage|hourly|overtime|commission|bonus|raise|pto|"
               r"severance|shift|time-card|tips|payroll|take-home|netto|bruto|net-brut|loon|loen|"
               r"salaire|sueldo|stipendio|palkka|salaris|nettolohn|net-pay|net-pay"),
    ("loans", r"mortgage|loan|refinanc|heloc|equity|amorti|car-payment|debt|student|apr|"
              r"down-payment|affordab|rent-vs-buy|closing|lease|hypothek|pret|hypotekar"),
    ("savings", r"savings|interest|cd-|compound|inflation|emergency|net-worth|bond|annuity|"
                r"present-value|future-value|sparzins|epargne|interets"),
    ("retirement", r"401k|ira|roth|rmd|retirement|pension|social-security|hsa|insur|health-plan|"
                   r"rente|ahv|saeule|vorsorge"),
    ("fees", r"fee|stripe|paypal|etsy|platform"),
    ("health", r"bmi|calorie|pregnancy|due-date"),
    ("time", r"time-card|hours|overtime|due-date"),
]


def topics_for(url, group):
    slug = url.rstrip("/").rsplit("/", 1)[-1].lower()
    topics = [group]
    for tid, pattern in RULES:
        if re.search(pattern, slug) and tid not in topics:
            topics.append(tid)
    return topics


def main():
    path = os.path.join(ROOT, "data/calculators.json")
    data = json.load(io.open(path, encoding="utf-8"))
    mapping = {}
    multi = 0
    for group in data["groups"]:
        for calc in group["calculators"]:
            t = topics_for(calc["url"], group["id"])
            calc["topics"] = t
            mapping[calc["url"].rstrip("/")] = " ".join(t)
            if len(t) > 1:
                multi += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")

    html = io.open(INDEX, encoding="utf-8").read()
    changed = 0
    def fix(m):
        nonlocal changed
        href = m.group(2).rstrip("/")
        topics = mapping.get(href)
        if not topics:
            return m.group(0)
        if m.group(3) != topics:
            changed += 1
        return m.group(1) + 'data-cat="' + topics + '"' + m.group(4)
    html = re.sub(r'(<a class="calc-card" href="([^"]+)"[^>]*?)data-cat="([^"]*)"([^>]*>)', fix, html)
    io.open(INDEX, "w", encoding="utf-8").write(html)
    print("topics written for %d calculators, %d carry more than one, %d cards rewritten"
          % (len(mapping), multi, changed))


if __name__ == "__main__":
    main()
