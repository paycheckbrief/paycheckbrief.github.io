#!/usr/bin/env python3
"""
SVS contributions for the self-employed, 2026.

Separate from the employee engine on purpose: a different scheme, different
rates, a fixed accident contribution, and a base that is clamped between a
minimum and a maximum rather than derived from a salary.

Figures from the SVS booklet "Beitraege Pensions-, Kranken- und
Unfallversicherung" (2026 data) and the "Beitragsrechtliche Werte 2026" booklet,
both read 2026-12-11. The one conflict in the sources is recorded below.
"""
import json
import os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
CENT = Decimal("0.01")


def D(value):
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def cents(value):
    return D(value).quantize(CENT, rounding=ROUND_HALF_UP)


PARAMS = {
    "year": 2026,
    "source": ("SVS, Beitraege Pensions-, Kranken- und Unfallversicherung 2026, "
               "https://www.svs.at/cdscontent/load?contentid=10008.763406 ; "
               "Beitragsrechtliche Werte 2026, section B (GSVG/FSVG)"),
    "read_date": "2026-12-11",
    "pv_rate": 0.1850,
    "kv_rate": 0.0680,
    "fsvg_pv_rate": 0.2000,
    "sevo_rate": 0.0153,
    "uv_monthly": 12.95,
    "uv_conflict": ("SVS booklet and the official tables print 12.95; the SVS website "
                    "prints 12.96. The booklet and the tables are the official ones, so "
                    "12.95 is used and the difference is 12 cents a year."),
    "mbg_monthly": 551.10,
    "hbg_monthly": 8085.00,
    "status": "OFFICIAL",
    "first_years": ("New founders: the provisional base for the first three years is the "
                    "minimum, 551.10, and is reassessed once the tax decision is issued. "
                    "Update factor for 2026 is 1.181, applied to 2023 income."),
}


def monthly(profit_year, fsvg=False, sevo=True):
    """Monthly SVS contributions from a yearly profit."""
    base = D(profit_year) / 12
    if base < D(PARAMS["mbg_monthly"]):
        base = D(PARAMS["mbg_monthly"])
    if base > D(PARAMS["hbg_monthly"]):
        base = D(PARAMS["hbg_monthly"])
    pv = cents(base * D(PARAMS["fsvg_pv_rate"] if fsvg else PARAMS["pv_rate"]))
    kv = cents(base * D(PARAMS["kv_rate"]))
    sv = cents(base * D(PARAMS["sevo_rate"])) if sevo else D("0.00")
    uv = cents(PARAMS["uv_monthly"])
    return {
        "base": cents(base),
        "pv": pv,
        "kv": kv,
        "sevo": sv,
        "uv": uv,
        "total": cents(pv + kv + sv + uv),
        "year": cents((pv + kv + sv + uv) * 12),
        "clamped": "min" if D(profit_year) / 12 < D(PARAMS["mbg_monthly"])
                   else ("max" if D(profit_year) / 12 > D(PARAMS["hbg_monthly"]) else None),
    }


if __name__ == "__main__":
    import sys
    profit = float(sys.argv[1]) if len(sys.argv) > 1 else 30000
    r = monthly(profit)
    print("profit %.2f -> base %.2f, total %.2f a month, %.2f a year"
          % (profit, r["base"], r["total"], r["year"]))
