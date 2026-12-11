#!/usr/bin/env python3
"""Fold the /calculators/fees/ stub into the real group page.

Run from the repository root:  python3 scripts/build-fees-redirect.py

/calculators/fees/ held fourteen words and a link, and nothing linked to it.
The five fee calculators live on /calculators/fees-platform-costs/, so the stub
becomes a one-second redirect to that page, with a visible link for anyone the
redirect does not fire for. Re-running changes nothing.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pb_shell  # noqa: E402

BASE = "https://paycheckbrief.github.io"
TARGET = BASE + "/calculators/fees-platform-costs/"

body = """<section class="page"><div class="wrap">
<h1>Fees and platform costs: the calculators</h1>
<p class="lede">This page has moved. The fee calculators are on one page now, with what each fee takes and the source for the rate.</p>
<p><a class="calc-go" href="%s">Go to the fee calculators</a></p>
</div></section>
<script>location.replace("%s");</script>""" % (TARGET, TARGET)

page = pb_shell.shell("Fees and platform costs calculators",
                      "The fee calculators on Paycheck Brief: PayPal, Stripe, Etsy and the platform comparison.",
                      TARGET,
                      [("Home", BASE + "/"), ("Calculators", BASE + "/calculators/"), ("Fees and platform costs", None)],
                      body)
page = page.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                    '<meta name="robots" content="noindex,follow">')
page = page.replace("</head>", '<meta http-equiv="refresh" content="0; url=%s">\n</head>' % TARGET, 1)
io.open(os.path.join(ROOT, "calculators/fees/index.html"), "w", encoding="utf-8").write(page)
print("fees stub now redirects to", TARGET)
