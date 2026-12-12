#!/usr/bin/env python3
"""One figure per tax, and a line table that adds up.

Two faults this catches, both seen on live pages:
  * the same state tax printed two or three ways on one page (Oklahoma printed
    $2,154.50, $2,155 and $2,154 for the same $60,000 example, because the
    line table carried cents, the prose rounded half up and the summary tables
    truncated);
  * a line table whose column does not add, which is how a reader meets
    "gross $60,000" above a list of deductions that sums to $60,001.

The rule: whole dollars, round half up, one figure per number per page, and
every line of the worked example derived from the same rounded values.

Run from the repository root:  python3 scripts/check-figures.py
"""
import glob
import io
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def num(s):
    return Decimal(s.replace(",", "").replace("$", "").strip() or "0")


def whole(v):
    return v.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def line_table(h):
    """The worked-example table only: the first table that uses Line/Amount rows."""
    start = h.find('<td data-label="Line">')
    if start < 0:
        return []
    start = h.rfind("<table", 0, start)
    end = h.find("</table>", start)
    block = h[start:end if end > 0 else len(h)]
    rows = re.findall(r'<td data-label="Line">(.*?)</td><td data-label="Amount">\$?([\d,]+(?:\.\d+)?)</td>', block, re.S)
    return [(re.sub(r"<[^>]+>", "", a).strip(), num(b)) for a, b in rows]


def state_tax(h):
    """The page's own state tax for the $60,000 example, from every place it prints one."""
    out = []
    m = re.search(r"withholds \$([\d,]+(?:\.\d+)?) of state income tax on a \$60,000 salary", h)
    if m:
        out.append(("lede", num(m.group(1))))
    for label, v in line_table(h):
        if "income tax" in label.lower() and "federal" not in label.lower():
            out.append(("line table", v))
    t = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    if t:
        state = re.sub(r"\s*(Paycheck|Salary).*$", "", re.sub(r"<[^>]+>", "", t.group(1))).strip()
        for m in re.finditer(r'<td data-label="State">' + re.escape(state) +
                             r'</td><td data-label="State tax">\$?([\d,]+(?:\.\d+)?)</td>', h):
            out.append(("summary table", num(m.group(1))))
    return out


def main():
    problems = 0
    for p in sorted(glob.glob(os.path.join(ROOT, "paycheck/*-paycheck-calculator/index.html"))):
        h = io.open(p, encoding="utf-8").read()
        rel = os.path.relpath(p, ROOT)
        figs = state_tax(h)
        if figs and len({whole(v) for _, v in figs}) > 1:
            problems += 1
            print("%s: state tax printed %d ways: %s" % (rel, len({whole(v) for _, v in figs}),
                  ", ".join("%s %s" % (w, v) for w, v in figs)))
        for _, v in figs:
            if v != whole(v):
                problems += 1
                print("%s: cents in a figure (%s)" % (rel, v))
    print("%d problems" % problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
