#!/usr/bin/env python3
"""The published minimum and maximum SVS contributions, and the clamp."""
import sys

from at_svs_2026 import monthly, D

RESULTS = []


def check(name, official, got):
    official, got = D(official), D(got)
    RESULTS.append((name, official, got, got - official, got - official == 0))


MIN = monthly(0)
MAX = monthly(10_000_000)
check("minimum pension", "101.95", MIN["pv"])
check("minimum health", "37.47", MIN["kv"])
check("minimum Selbststaendigenvorsorge", "8.43", MIN["sevo"])
check("minimum accident", "12.95", MIN["uv"])
check("minimum total", "160.80", MIN["total"])
check("maximum pension", "1495.73", MAX["pv"])
check("maximum health", "549.78", MAX["kv"])
check("maximum Selbststaendigenvorsorge", "123.70", MAX["sevo"])
check("maximum total", "2182.16", MAX["total"])
check("base clamps at the minimum", "551.10", monthly(0)["base"])
check("base clamps at the maximum", "8085.00", MAX["base"])
check("no clamp in the middle", "2500.00", monthly(30000)["base"])
check("FSVG pension rate 20 percent", "500.00", monthly(30000, fsvg=True)["pv"])
check("year is twelve months", str(D("160.80") * 12), MIN["year"])

width = max(len(r[0]) for r in RESULTS) + 2
for name, official, got, diff, ok in RESULTS:
    print("%-*s%12.2f%12.2f%10.2f%s" % (width, name, official, got, diff, "" if ok else "  <-- FAIL"))
bad = [r for r in RESULTS if not r[4]]
print("\n%d checks, %d not zero" % (len(RESULTS), len(bad)))
sys.exit(1 if bad else 0)
