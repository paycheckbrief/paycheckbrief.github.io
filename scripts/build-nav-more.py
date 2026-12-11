#!/usr/bin/env python3
"""Fold the two least-used nav items into the More menu so the header fits one line.

Run from the repository root:  python3 scripts/build-nav-more.py

At 1280 the header wrapped onto two lines with Fees, Health and Countries
dropping below. Those three now sit in one More menu, which is what the big
sites do with secondary sections. The links are still plain anchors in the
HTML, so nothing depends on JavaScript.

Re-running changes nothing.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
FEES = BASE + "/calculators/fees-platform-costs/"
HEALTH = BASE + "/calculators/health-pregnancy/"

fees_link = '<a href="%s">Fees</a>' % FEES
health_link = '<a href="%s">Health</a>' % HEALTH
MORE = [("Hours", BASE + "/calculators/hours-dates-time/"),
        ("Loans", BASE + "/calculators/loans-mortgage/"),
        ("Retirement", BASE + "/calculators/retirement-benefits/"),
        ("Savings", BASE + "/calculators/interest-savings/")]
label = '<a href="%s/countries/" aria-haspopup="true">More</a>' % BASE

touched = 0
for p in glob.glob(os.path.join(ROOT, "**/index.html"), recursive=True):
    h = io.open(p, encoding="utf-8").read()
    if 'class="navdrop"' not in h or '>More</a>' in h:
        continue
    new = h
    # the two standalone links, with whatever whitespace sits around them
    for _text, href in MORE:
        new = re.sub(r'\s*<a href="%s">[^<]*</a>\s*' % re.escape(href), '\n      ', new, count=1)
    new = re.sub(r'\s*' + re.escape(fees_link) + r'\s*', '\n      ', new, count=1)
    new = re.sub(r'\s*' + re.escape(health_link) + r'\s*', '\n      ', new, count=1)
    # the Countries menu becomes More, and carries the two links as its first items
    new = new.replace('<a href="%s/countries/" aria-haspopup="true">Countries</a>' % BASE, label, 1)
    new = new.replace('<ul class="navsub"><li class="navlbl">Paycheck calculators</li>',
                      '<ul class="navsub"><li><a href="%s">Hours, dates and time</a></li>'
                      '<li><a href="%s">Loans and mortgage</a></li>'
                      '<li><a href="%s">Retirement and benefits</a></li>'
                      '<li><a href="%s">Interest and savings</a></li>'
                      '<li><a href="%s">Fees and platform costs</a></li>'
                      '<li><a href="%s">Health and pregnancy</a></li>'
                      '<li><a href="%s/countries/">All countries</a></li>'
                      '<li class="navlbl">Paycheck calculators</li>' % (BASE + "/calculators/hours-dates-time/", BASE + "/calculators/loans-mortgage/",
                         BASE + "/calculators/retirement-benefits/", BASE + "/calculators/interest-savings/",
                         FEES, HEALTH, BASE), 1)
    if new != h:
        io.open(p, "w", encoding="utf-8").write(new)
        touched += 1

print("headers changed:", touched)
