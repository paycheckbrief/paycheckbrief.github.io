#!/usr/bin/env python3
"""
Validation harness for the Austria 2026 engine.

Every expected figure below is published by an Austrian authority, or is
arithmetic on published figures where the source prints the result. Nothing is
checked against my own idea of what the number ought to be.

Three kinds of anchor:
  usp      the official worked example on usp.gv.at Tarifstufen (page updated 2026-01-01)
  booklet  Beitragsrechtliche Werte in der Sozialversicherung 2026, the per-branch
           minimum and maximum contribution tables for Angestellte
  BMF      the finance ministry's own Brutto-Netto-Rechner, read 2026-12-11

Run:  python3 test_at_netto.py
Exit code is 0 only when every difference is exactly zero.
"""

import sys

from at_netto_2026 import Austria2026, D

ENGINE = Austria2026()
RESULTS = []


def check(name, source, basis, official, engine):
    official = D(official)
    engine = D(engine)
    diff = engine - official
    RESULTS.append(
        {
            "name": name,
            "source": source,
            "basis": basis,
            "official": official,
            "engine": engine,
            "diff": diff,
            "ok": diff == 0,
        }
    )
    return diff == 0


def money(x):
    return f"{D(x):>12,.2f}"


def main():
    p = ENGINE.p

    # ---------------------------------------------------------------- tariff
    ex = ENGINE.tariff_breakdown(40000)
    check("tariff 40.000, band 8.453 at 20 %", "usp", "8.453 x 20 %", "1690.60", ex["rows"][1]["tax"])
    check("tariff 40.000, band 14.466 at 30 %", "usp", "14.466 x 30 %", "4339.80", ex["rows"][2]["tax"])
    check("tariff 40.000, band 3.542 at 40 %", "usp", "3.542 x 40 %", "1416.80", ex["rows"][3]["tax"])
    check("tariff 40.000, income tax", "usp", "taxable 40.000", "7447.20", ex["tax"])
    for edge, published in [
        (21992, "1690.60"),
        (36458, "6030.40"),
        (70365, "19593.20"),
        (104859, "36150.32"),
        (1000000, "483720.82"),
    ]:
        check(
            f"tariff cumulative at {edge:,}",
            "booklet-derived",
            f"taxable {edge:,}",
            published,
            ENGINE.tariff_tax(edge),
        )
    check("tariff 2025 on 40.000", "usp 2025 example", "taxable 40.000", "7593.10", ENGINE.tariff_tax_2025(40000))
    check("tariff at the zero band", "usp", "taxable 13.539", "0.00", ENGINE.tariff_tax(13539))
    check("tariff one euro over it", "usp", "taxable 13.540", "0.20", ENGINE.tariff_tax(13540))

    # ------------------------------------------------- social insurance, ceiling
    maxo = ENGINE.sv_monthly(6930)
    off = p["sv"]["official_max_monthly_contributions"]
    emp_labels = {"kv": "health 3,87", "pv": "pension 10,25", "av": "unemployment 2,95", "ak": "chamber 0,50", "wf": "housing 0,50"}
    er_labels = {"kv": "health 3,78", "uv": "accident 1,10", "pv": "pension 12,55", "av": "unemployment 2,95", "iesg": "IESG 0,10", "wf": "housing 0,50"}
    for key, label in emp_labels.items():
        check(f"SV at 6.930, employee {label}", "booklet", "base 6.930", off["employee"][key], maxo["employee"][key])
    for key, label in er_labels.items():
        check(f"SV at 6.930, employer {label}", "booklet", "base 6.930", off["employer"][key], maxo["employer"][key])
    check("SV at 6.930, employee total", "booklet", "base 6.930", off["employee"]["total"], maxo["employee_total"])
    check("SV at 6.930, employer total", "booklet", "base 6.930", off["employer"]["total"], maxo["employer_total"])
    check("SV at 6.930, overall", "booklet", "base 6.930", off["overall"], maxo["overall"])

    # --------------------------------------------------- social insurance, floor
    mino = ENGINE.sv_monthly(551.10)
    off = p["sv"]["official_min_monthly_contributions"]
    for key, label in emp_labels.items():
        check(f"SV at 551,10, employee {label}", "booklet", "base 551,10", off["employee"][key], mino["employee"][key])
    for key, label in er_labels.items():
        check(f"SV at 551,10, employer {label}", "booklet", "base 551,10", off["employer"][key], mino["employer"][key])
    check("SV at 551,10, employee total", "booklet", "base 551,10", off["employee"]["total"], mino["employee_total"])
    check("SV at 551,10, employer total", "booklet", "base 551,10", off["employer"]["total"], mino["employer_total"])
    check("SV at 551,10, overall", "booklet", "base 551,10", off["overall"], mino["overall"])

    # ------------------------------------------------------- published rates
    nominal_employee = sum(
        D(b["employee"]) for b in ENGINE.branches if b["key"] != "av"
    ) + D(p["sv"]["av_low_income_taper"]["above_rate"])
    nominal_employer = sum(D(b["employer"]) for b in ENGINE.branches)
    check("rate, employee 18,07 %", "booklet", "sum of branches", "18.07", nominal_employee * 100)
    check("rate, employer 20,98 %", "booklet", "sum of branches", "20.98", nominal_employer * 100)
    check("rate, total 39,05 %", "booklet", "sum of branches", "39.05", (nominal_employee + nominal_employer) * 100)

    # --------------------------------------------------------------- ceilings
    check("annual running ceiling 83.160", "booklet-derived", "6.930 x 12", "83160.00", D(ENGINE.ceiling_monthly) * 12)
    check("annual ceiling with special payments 97.020", "booklet-derived", "83.160 + 13.860", "97020.00", D(ENGINE.ceiling_monthly) * 12 + D(ENGINE.ceiling_special_yearly))
    above = ENGINE.sv_monthly(10000)
    check("contribution above the ceiling is capped", "booklet", "gross 10.000", "1252.26", above["employee_total"])
    check("the base above the ceiling is capped", "booklet", "gross 10.000", "6930.00", above["basis"])
    sz_two = ENGINE.sz_sv([6930, 6930])
    check("special payments reach the 13.860 ceiling", "booklet", "2 x 6.930", "13860.00", sz_two["basis"])
    check("special payment contributions at that ceiling", "booklet-derived", "13.860 x 17,07 %", "2365.90", sz_two["employee"])

    # ------------------------------------------ 13th/14th: the three rate bands
    for gross, rate, label in [(2000, "14.12", "AV 0 under 2.225"), (2500, "16.12", "AV 2 between 2.427 and 2.630"), (3000, "17.07", "AV 2,95 above 2.630")]:
        got = D(ENGINE.sz_sv([gross, gross])["parts"][0]["employee_rate"]) * 100
        check(f"13th salary rate at {gross:,}, {label}", "BMF", f"gross {gross:,}", rate, got)

    # ------------------------------------------------------------ Freigrenze
    at_limit = ENGINE.netto(1307.50, special_payments=2)
    check("13th/14th at 1.307,50 a month pay no tax", "BMF", "2 x 1.307,50", "0.00", at_limit["special"]["tax"])
    check("that is exactly the 2.615 Freigrenze", "BMF", "2 x 1.307,50", "2615.00", at_limit["special"]["gross_year"])
    over = ENGINE.netto(1400, special_payments=2)
    check("crossing it starts the tax", "section 67", "2 x 1.400", "1", "0" if over["special"]["within_freigrenze"] else "1")

    # ------------------------------------------- bracket arithmetic, one payment
    for base, published, why in [
        (620, "0.00", "the free slice"),
        (3000, "142.80", "(3.000 - 620) x 6 %"),
        (25000, "1462.80", "620 free, 24.380 x 6 %"),
        (50000, "8212.80", "620 free, 24.380 x 6 %, 25.000 x 27 %"),
        (84000, "20129.35", "all three brackets, 667 left over"),
    ]:
        check(f"bracket tax on {base:,}", "section 67", why, published, ENGINE.sz_bracket_tax(base)["tax"])

    # ------------------------------------------------------- Jahressechstel
    check("Jahressechstel, constant pay", "BMF", "36.000 / 12 x 2", "6000.00", ENGINE.jahressechstel(36000, 12))
    check("Jahressechstel after six months", "BMF", "18.000 / 6 x 2", "6000.00", ENGINE.jahressechstel(18000, 6))

    # --------------------------------------- the 132 Werbungskostenpauschale
    at3 = ENGINE.netto(3000, special_payments=2, wien=True)
    check("taxable income at 3.000 a month", "BMF", "36.000 - 6.595,20 - 132", "29272.80", at3["tax"]["taxable_income"])

    # --------------------------- the ministry's own calculator, whole chain
    rows = p["cross_check_bmf_calculator"]["rows"]
    for r in rows:
        out = ENGINE.netto(r["gross_month"], special_payments=2, wien=True)
        tag = f"{r['gross_month']:,} a month"
        check(f"BMF calculator, social insurance, {tag}", "BMF", "year", r["sv_year"], out["net"]["sv_year"])
        check(f"BMF calculator, wage tax, {tag}", "BMF", "year", r["tax_year"], out["net"]["tax_year"])
        check(f"BMF calculator, net, {tag}", "BMF", "year", r["net_year"], out["net"]["net_year"])
        check(f"BMF calculator, 13th salary contributions, {tag}", "BMF", "13th", r["sv_13"], out["special"]["sv_parts"][0]["employee"])
        check(f"BMF calculator, 14th salary contributions, {tag}", "BMF", "14th", r["sv_14"], out["special"]["sv_parts"][1]["employee"])
        check(f"BMF calculator, 13th salary net, {tag}", "BMF", "13th", r["net_13"], out["special"]["payments"][0]["net"])
        check(f"BMF calculator, 14th salary net, {tag}", "BMF", "14th", r["net_14"], out["special"]["payments"][1]["net"])

    # ------------------------------------------------------- Pendlerpauschale
    # The seven amounts on the BMF page, their monthly-to-annual arithmetic, the
    # band edges, the Pendlereuro, and the effect on the net at 3.000 a month.
    bmf_klein = [(20.5, 58.0, 696.0), (40.0, 58.0, 696.0), (40.5, 113.0, 1356.0),
                 (60.0, 113.0, 1356.0), (60.5, 168.0, 2016.0)]
    bmf_gross = [(2.0, 31.0, 372.0), (20.0, 31.0, 372.0), (20.5, 123.0, 1476.0),
                 (40.0, 123.0, 1476.0), (40.5, 214.0, 2568.0), (60.0, 214.0, 2568.0),
                 (60.5, 306.0, 3672.0)]
    for km, month, year in bmf_klein:
        check(f"small commuter allowance, {km} km, monthly", "BMF", "per month",
              month, ENGINE.pendlerpauschale_monthly(km))
        check(f"small commuter allowance, {km} km, annual", "BMF", "per year",
              year, ENGINE.pendlerpauschale_monthly(km) * 12)
    for km, month, year in bmf_gross:
        check(f"large commuter allowance, {km} km, monthly", "BMF", "per month",
              month, ENGINE.pendlerpauschale_monthly(km, gross=True))
        check(f"large commuter allowance, {km} km, annual", "BMF", "per year",
              year, ENGINE.pendlerpauschale_monthly(km, gross=True) * 12)
    check("small commuter allowance starts at 20 km", "BMF", "per month",
          58.0, ENGINE.pendlerpauschale_monthly(20.0))
    check("no small commuter allowance below 20 km", "BMF", "per month",
          0.0, ENGINE.pendlerpauschale_monthly(19.5))
    check("no small commuter allowance at 5 km", "BMF", "per month",
          0.0, ENGINE.pendlerpauschale_monthly(5.0))

    check("Pendlereuro, 30 km", "usp", "per year", 180.0, ENGINE.pendlereuro(30))
    check("Pendlereuro, 45 km", "usp", "per year", 270.0, ENGINE.pendlereuro(45))

    # the net effect at 3.000 a month, where the marginal band is 30 percent:
    # 696.00 x 30 percent = 208.80 of tax, plus the 180.00 credit = 388.80
    base_net = ENGINE.netto(3000)["net"]["net_year"]
    with_30 = ENGINE.netto(3000, pendler_km=30)["net"]["net_year"]
    check("net gain from 30 km, small allowance, at 3.000 a month", "derived",
          "30% band plus credit", 388.80, D(with_30) - D(base_net))
    check("no allowance and no Pendlereuro below the first band", "derived",
          "10 km, small", 0.0, D(ENGINE.netto(3000, pendler_km=10)["net"]["net_year"]) - D(base_net))
    check("large allowance at 10 km still gives the Pendlereuro", "derived",
          "10 km, large", 60.0 + 372.0 * 0.30,
          D(ENGINE.netto(3000, pendler_km=10, pendler_gross=True)["net"]["net_year"]) - D(base_net))

    # ---------------------------------------------------------- Familienbonus
    check("Familienbonus, one child under 18", "BMF", "per year", 2000.16, ENGINE.familienbonus(1, 0))
    check("Familienbonus, two children under 18", "BMF", "per year", 4000.32, ENGINE.familienbonus(2, 0))
    check("Familienbonus, one child over 18", "BMF", "per year", 700.08, ENGINE.familienbonus(0, 1))
    check("Familienbonus, half share, one child", "BMF", "per year", 1000.08, ENGINE.familienbonus(1, 0, 0.5))
    check("Familienbonus, one under and one over", "BMF", "per year", 2700.24, ENGINE.familienbonus(1, 1))
    check("Kindermehrbetrag, one child, income at the limit", "BMF", "per year",
          700.0, ENGINE.kindermehrbetrag(1, 17038))
    check("Kindermehrbetrag, one child, one euro over", "BMF", "per year",
          0.0, ENGINE.kindermehrbetrag(1, 17039))
    check("Kindermehrbetrag, three children, at their limit", "BMF", "per year",
          2100.0, ENGINE.kindermehrbetrag(3, 23356))

    # ------------------------------------------------------------------ print
    width = max(len(r["name"]) for r in RESULTS) + 2
    print(f"{'check':<{width}}{'source':>14}{'basis':>26}{'official':>13}{'engine':>13}{'diff':>8}")
    print("-" * (width + 74))
    for r in RESULTS:
        flag = "" if r["ok"] else "  <-- FAIL"
        print(
            f"{r['name']:<{width}}{r['source']:>14}{r['basis']:>26}{money(r['official'])}{money(r['engine'])}{money(r['diff'])}{flag}"
        )

    failures = [r for r in RESULTS if not r["ok"]]
    print()
    print(f"{len(RESULTS)} checks, {len(failures)} not zero")
    if failures:
        for r in failures:
            print(f"  FAIL {r['name']}: official {r['official']} engine {r['engine']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
