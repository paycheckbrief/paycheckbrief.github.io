#!/usr/bin/env python3
"""
Austria 2026 gross-to-net engine.

Figures come from params-2026.json in this directory. Every one is transcribed
from /downloads/austria-2026-facts-c69aca6e.md (read 2026-12-11) with its source,
or from the official source that file cites, and is marked OFFICIAL, DERIVED or
UNCONFIRMED.

What this models
  - the progressive tariff with the 13.539 zero band
  - social insurance on running pay: per-branch rates, the 6.930 monthly ceiling,
    the employee unemployment-insurance taper below 2.630 (section 2a AMPFG)
  - social insurance on the 13th and 14th salary against the 13.860 annual
    ceiling, which is what makes the yearly contribution base 97.020
  - the 13th/14th salary tax: Jahressechstel, the 620 free slice, the 6 / 27 /
    35,75 percent brackets, the 2.615 Freigrenze
  - the 132 Werbungskostenpauschale and the 496 Verkehrsabsetzbetrag, both of
    which come off before the tax is read off the tariff

What this does not model is listed under "not_modelled" in the params file. The
one that surprises people: the 804 Zuschlag zum Verkehrsabsetzbetrag is granted
only in the annual assessment, never in the monthly payroll, so it is not in the
payroll path here. The official usp page says so in terms: "Beruecksichtigung nur
im Rahmen der Veranlagung".

Rounding, which is where a page looks right and is wrong by a cent
  - each social insurance branch amount is rounded to the cent with ROUND_HALF_UP,
    which is what the official tables show: 6.930 x 10,25 percent = 710,325
    appears as 710,33 and 6.930 x 12,55 percent = 869,715 appears as 869,72
  - the monthly wage tax is the annual tax divided by twelve and rounded to the
    cent, and the payroll year is twelve times that figure. The ministry's own
    calculator works this way: at 3.000 a month the year's wage tax is 3.640,18,
    which is 12 x 281,57, not 12 x 281,57 rounded once at the end.

Usage
  python3 at_netto_2026.py --brutto 3000
  python3 at_netto_2026.py --brutto 3000 --sz 2 --json
  python3 at_netto_2026.py --brutto 3000 --sz 2 --wien
  python3 at_netto_2026.py --brutto 3000 --veranlagung
"""

import argparse
import json
import os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS_PATH = os.path.join(HERE, "params-2026.json")

CENT = Decimal("0.01")


def D(value):
    """Decimal from anything, without binary float noise."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def cents(value):
    return D(value).quantize(CENT, rounding=ROUND_HALF_UP)


def load_params(path=PARAMS_PATH):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


class Austria2026:
    def __init__(self, params=None):
        self.p = params if params is not None else load_params()
        self.tariff_bands = [
            (D(b["from"]), None if b["to"] is None else D(b["to"]), D(b["rate"]))
            for b in self.p["tariff"]["bands"]
        ]
        sv = self.p["sv"]
        self.ceiling_monthly = D(sv["ceiling"]["monthly"])
        self.ceiling_special_yearly = D(sv["ceiling"]["special_payments_yearly"])
        self.branches = sv["branches"]
        self.av_taper = sv["av_low_income_taper"]
        self.sz = self.p["sonderzahlungen"]
        self.absetz = self.p["absetzbetraege"]
        self.wk = D(self.p["werbungskostenpauschale"]["amount"])

    # ------------------------------------------------------------------ tariff

    def tariff_tax(self, taxable_income):
        """Annual income tax on a taxable income, before any Absetzbetraege."""
        income = max(D(0), D(taxable_income))
        total = D(0)
        for lower, upper, rate in self.tariff_bands:
            if income <= lower:
                break
            top = income if upper is None else min(income, upper)
            total += (top - lower) * rate
        return cents(total)

    def tariff_tax_2025(self, taxable_income):
        """The 2025 tariff, used only to show what the 2026 adjustment is worth."""
        income = max(D(0), D(taxable_income))
        total = D(0)
        lower = D(0)
        for band in self.p["tariff_2025"]["bands"]:
            upper = None if band["to"] is None else D(band["to"])
            if income <= lower:
                break
            top = income if upper is None else min(income, upper)
            total += (top - lower) * D(band["rate"])
            lower = top if upper is None else upper
        return cents(total)

    def tariff_breakdown(self, taxable_income):
        """The same calculation band by band, the way the official example prints it."""
        income = max(D(0), D(taxable_income))
        rows = []
        for lower, upper, rate in self.tariff_bands:
            if income <= lower:
                break
            top = income if upper is None else min(income, upper)
            part = top - lower
            rows.append(
                {
                    "band": f"{cents(lower)} to {'above' if upper is None else cents(upper)}",
                    "amount": float(cents(part)),
                    "rate": float(rate),
                    "tax": float(cents(part * rate)),
                }
            )
        total = sum(cents(D(r["tax"])) for r in rows)
        return {"rows": rows, "tax": float(cents(total))}

    def marginal_rate(self, taxable_income):
        income = D(taxable_income)
        rate = D(0)
        for lower, upper, band_rate in self.tariff_bands:
            if income > lower:
                rate = band_rate
        return float(rate)

    # ------------------------------------------------------- social insurance

    def _employee_av_rate(self, basis):
        for band in self.av_taper["bands"]:
            if basis <= D(band["up_to"]):
                return D(band["employee_rate"])
        return D(self.av_taper["above_rate"])

    def sv_monthly(self, gross_monthly, wien=False):
        """Contributions on one month of running pay, per branch, to the cent."""
        gross = D(gross_monthly)
        basis = min(gross, self.ceiling_monthly)
        employee = {}
        employer = {}
        emp_rates = {}
        for branch in self.branches:
            key = branch["key"]
            emp_rate = D(branch["employee"])
            if key == "av":
                emp_rate = self._employee_av_rate(basis)
            er_rate = D(branch["employer"])
            if key == "wf" and wien:
                emp_rate = er_rate = D(branch["vienna"])
            emp_rates[key] = emp_rate
            employee[key] = cents(basis * emp_rate)
            employer[key] = cents(basis * er_rate)
        if wien:
            # Vienna's 1.5 percent housing contribution has no published per-branch
            # table, so its line is taken as the remainder of the branch total,
            # rounded once the way the ministry's calculator rounds it.
            emp_nominal = sum(v for k, v in emp_rates.items() if k != "wf") + emp_rates["wf"]
            er_nominal = sum(
                D(b["employer"]) for b in self.branches if b["key"] != "wf"
            ) + emp_rates["wf"]
            emp_total = cents(basis * emp_nominal)
            er_total = cents(basis * er_nominal)
            employee["wf"] = emp_total - sum(v for k, v in employee.items() if k != "wf")
            employer["wf"] = er_total - sum(v for k, v in employer.items() if k != "wf")
        emp_total = cents(sum(employee.values()))
        er_total = cents(sum(employer.values()))
        return {
            "gross": float(cents(gross)),
            "basis": float(cents(basis)),
            "capped": gross > self.ceiling_monthly,
            "employee": {k: float(v) for k, v in employee.items()},
            "employer": {k: float(v) for k, v in employer.items()},
            "employee_total": float(emp_total),
            "employer_total": float(er_total),
            "overall": float(cents(emp_total + er_total)),
        }

    def sz_sv(self, special_payments):
        """Contributions on the 13th/14th salary.

        The 13.860 ceiling is an annual pool, not a per-payment cap: the ministry's
        calculator gives a 10.000 payment the full 17,07 percent and leaves only
        3.860 of the pool for the next one. The employee rate is the health,
        pension and unemployment shares only, and the unemployment share follows
        the same low-income taper as running pay, which the calculator shows at
        2.000 a month (14,12 percent on the special payment, not 17,07).
        """
        pool = self.ceiling_special_yearly
        kv = D(next(b["employee"] for b in self.branches if b["key"] == "kv"))
        pv = D(next(b["employee"] for b in self.branches if b["key"] == "pv"))
        er_rate = D(self.p["sv"]["special_payment_rates"]["employer_rate"])

        basis_total = D(0)
        employee_total = D(0)
        parts = []
        for payment in special_payments:
            payment = D(payment)
            basis = min(payment, pool)
            pool -= basis
            rate = kv + pv + self._employee_av_rate(payment)
            amount = cents(basis * rate)
            basis_total += basis
            employee_total += amount
            parts.append(
                {
                    "paid": float(cents(payment)),
                    "basis": float(cents(basis)),
                    "employee_rate": float(rate),
                    "employee": float(amount),
                }
            )
        return {
            "paid": float(cents(sum(D(x) for x in special_payments))),
            "basis": float(cents(basis_total)),
            "employee": float(cents(employee_total)),
            "employer": float(cents(basis_total * er_rate)),
            "employer_rate": float(er_rate),
            "parts": parts,
        }

    # ------------------------------------------------- 13th / 14th salary tax

    def jahressechstel(self, running_gross_year, months):
        months = max(1, int(months))
        return cents(D(running_gross_year) / months * 2)

    def sz_bracket_tax(self, base):
        """Tax on one special payment's base, walked through the brackets."""
        walker = self._bracket_walker()
        tax, leftover = walker(base)
        return {"tax": float(tax), "rows": walker.rows, "unbracketed": float(leftover)}

    def _bracket_walker(self):
        """A bracket schedule that keeps its place across payments.

        Each special payment is taxed as it is paid: the 620 free slice is used up
        once, the bracket widths carry over from one payment to the next, and each
        payment's tax is rounded to the cent on its own. That is how the ministry's
        calculator behaves, and it is why its 13th and 14th figures differ by a
        cent from one calculation over the yearly total.
        """
        state = {
            "free": D(self.sz["tax_free_first"]),
            "index": 0,
            "left": D(self.sz["brackets"][0]["width"]),
            "rows": [],
        }

        def walk(base):
            rest = max(D(0), D(base))
            tax = D(0)
            if state["free"] > 0:
                take = min(rest, state["free"])
                state["free"] -= take
                rest -= take
                state["rows"].append(
                    {"slice": "first 620", "amount": float(cents(take)), "rate": 0.0, "tax": 0.0}
                )
            while rest > 0 and state["index"] < len(self.sz["brackets"]):
                bracket = self.sz["brackets"][state["index"]]
                rate = D(bracket["rate"])
                take = min(rest, state["left"])
                part_tax = take * rate
                tax += part_tax
                state["left"] -= take
                rest -= take
                state["rows"].append(
                    {
                        "slice": "next %s at %s percent"
                        % (float(cents(D(bracket["width"]))), float(rate * 100)),
                        "amount": float(cents(take)),
                        "rate": float(rate),
                        "tax": float(cents(part_tax)),
                    }
                )
                if state["left"] <= 0:
                    state["index"] += 1
                    if state["index"] < len(self.sz["brackets"]):
                        state["left"] = D(self.sz["brackets"][state["index"]]["width"])
            if rest > 0:
                state["rows"].append(
                    {
                        "slice": "above the brackets, at the tariff",
                        "amount": float(cents(rest)),
                        "rate": None,
                        "tax": None,
                    }
                )
            return cents(tax), cents(rest)

        walk.rows = state["rows"]
        return walk

    # ----------------------------------------------------------- Absetzbetraege

    def verkehrsabsetzbetrag(self, taxable_income, pendlerpauschale=False):
        """496, or 853 with a commuter allowance at low income, tapering to 496."""
        base = D(self.absetz["verkehrsabsetzbetrag"]["amount"])
        if not pendlerpauschale:
            return cents(base)
        raised = self.absetz["verkehrsabsetzbetrag_raised"]
        income = D(taxable_income)
        low = D(raised["from_income"])
        high = D(raised["taper_to_income"])
        top = D(raised["amount"])
        if income <= low:
            return cents(top)
        if income >= high:
            return cents(base)
        share = (income - low) / (high - low)
        return cents(top - (top - base) * share)

    def pendlerpauschale_monthly(self, km, gross=False):
        """The monthly Pendlerpauschale for a one-way distance in kilometres.

        Zero below the first band. `gross=True` picks the grosses
        Pendlerpauschale, the one for people who cannot reasonably use public
        transport. The amounts are the ones printed on the BMF page; see the
        year_status note in params-2026.json.
        """
        km = D(km)
        bands = self.p["pendlerpauschale"]["gross" if gross else "klein"]
        for index, (low, high, amount) in enumerate(bands):
            # the published rows read "2 bis 20", "ueber 20 bis 40": the first row
            # includes its lower bound, the later ones start above it
            inside_low = km >= D(low) if index == 0 else km > D(low)
            if inside_low and (high is None or km <= D(high)):
                return cents(amount)
        return cents(0)

    def pendlereuro(self, km):
        """6 euro a year per kilometre of one-way distance, a credit on the tax."""
        return cents(D(km) * D(self.p["pendlerpauschale"]["pendlereuro"]["per_km_year"]))

    def familienbonus(self, children_under=0, children_over=0, share=1.0):
        """The Familienbonus Plus as a credit, before the cap at the tax itself."""
        f = self.p["familienbonus"]
        total = D(f["under18_year"]) * D(children_under) + D(f["over18_year"]) * D(children_over)
        return cents(total * D(share))

    def kindermehrbetrag(self, children, income):
        """700 a year per child, but only up to the published income limits."""
        if children <= 0:
            return cents(0)
        limits = self.p["familienbonus"]["kindermehrbetrag"]["income_limits"]
        key = str(min(int(children), 4))
        if D(income) > D(limits[key]):
            return cents(0)
        return cents(D(self.p["familienbonus"]["kindermehrbetrag"]["amount_per_child"]) * D(children))

    def zuschlag(self, taxable_income):
        """804, granted only in the annual assessment (Veranlagung)."""
        z = self.absetz["zuschlag_zum_vab"]
        income = D(taxable_income)
        full = D(z["amount"])
        low = D(z["from_income"])
        high = D(z["taper_to_income"])
        if income <= low:
            return cents(full)
        if income >= high:
            return cents(0)
        return cents(full * (1 - (income - low) / (high - low)))

    # ------------------------------------------------------------------- netto

    def netto(
        self,
        gross_monthly,
        special_payments=2,
        months=12,
        wien=False,
        veranlagung=False,
        pendlerpauschale=False,
        pendler_km=None,
        pendler_gross=False,
        extra_special=None,
    ):
        """One calendar year from a monthly gross and a number of special payments.

        `special_payments` is how many monthly salaries the 13th/14th amount to.
        `veranlagung=True` adds the 804 Zuschlag, which the annual assessment
        grants and the monthly payroll does not.
        """
        gross_monthly = D(gross_monthly)
        months = int(months)
        running_gross_year = cents(gross_monthly * months)

        sv_one_month = self.sv_monthly(gross_monthly, wien=wien)
        sv_running_year = cents(D(sv_one_month["employee_total"]) * months)
        er_running_year = cents(D(sv_one_month["employer_total"]) * months)

        payments = [D(gross_monthly) for _ in range(int(special_payments))]
        if extra_special:
            payments.extend(D(x) for x in extra_special)
        sz_gross = cents(sum(payments))

        js = self.jahressechstel(running_gross_year, months)
        within = min(sz_gross, js)
        excess = sz_gross - within

        # Each payment is split between the Jahressechstel and what runs over it,
        # and carries its own share of the social insurance with it.
        sv_all = self.sz_sv(payments)
        remaining = within
        within_parts, excess_parts, sv_parts = [], [], []
        for payment, detail in zip(payments, sv_all["parts"]):
            w = min(payment, remaining)
            remaining -= w
            within_parts.append(w)
            excess_parts.append(payment - w)
            sv_parts.append(D(detail["employee"]))

        sv_within = D(0)
        sv_excess = D(0)
        bases = []
        for index, payment in enumerate(payments):
            if payment <= 0:
                bases.append(D(0))
                continue
            share = within_parts[index] / payment
            share_sv = sv_parts[index] * share
            sv_within += share_sv
            sv_excess += sv_parts[index] - share_sv
            bases.append(cents(within_parts[index] - share_sv))
        sv_within = cents(sv_within)
        sv_excess = cents(sv_excess)

        tax_parts = [D(0) for _ in payments]
        if within <= D(self.sz["freigrenze"]):
            sz_tax = D(0)
            sz_rows = []
            within_freigrenze = True
            unbracketed = D(0)
        else:
            walker = self._bracket_walker()
            total = D(0)
            unbracketed = D(0)
            tax_parts = []
            for base in bases:
                if base <= 0:
                    tax_parts.append(D(0))
                    continue
                paid, left = walker(base)
                tax_parts.append(paid)
                total += paid
                unbracketed += left
            sz_tax = cents(total)
            sz_rows = walker.rows
            within_freigrenze = False

        # Taxable income: running pay, any special payment over the Jahressechstel,
        # and anything above the top bracket, less social insurance and less the
        # 132 flat allowance.
        wk = cents(self.wk * D(months) / 12)
        taxable = (
            running_gross_year
            - sv_running_year
            - wk
            + (excess - sv_excess)
            + unbracketed
        )

        # the commuter allowance: a deduction from taxable income, the Pendlereuro
        # as a credit, and the raised Verkehrsabsetzbetrag an entitlement unlocks
        pp_year = D(0)
        pe_year = D(0)
        if pendler_km is not None:
            pp_year = cents(self.pendlerpauschale_monthly(pendler_km, gross=pendler_gross) * 12)
            if pp_year > 0:
                pendlerpauschale = True
                # the Pendlereuro rides on the entitlement, not on the distance alone
                pe_year = self.pendlereuro(pendler_km)
            taxable = cents(taxable - pp_year)

        tariff = self.tariff_tax(taxable)
        vab = self.verkehrsabsetzbetrag(taxable, pendlerpauschale=pendlerpauschale)
        zuschlag = self.zuschlag(taxable) if veranlagung else D(0)
        absetz_total = cents(vab + zuschlag + pe_year)

        tax_month = cents(max(D(0), tariff - absetz_total) / 12)
        tax_payroll_year = cents(tax_month * months + sz_tax)
        tax_annual_exact = cents(max(D(0), tariff + sz_tax - absetz_total))

        total_gross = cents(running_gross_year + sz_gross)
        total_sv_employee = cents(sv_running_year + D(sv_all["employee"]))
        net_year = cents(total_gross - total_sv_employee - tax_payroll_year)

        return {
            "year": self.p["year"],
            "inputs": {
                "gross_monthly": float(cents(gross_monthly)),
                "special_payments": float(special_payments),
                "months": months,
                "wien": bool(wien),
                "veranlagung": bool(veranlagung),
            },
            "running": {
                "gross_year": float(running_gross_year),
                "sv_basis_year": float(
                    cents(min(gross_monthly, self.ceiling_monthly) * months)
                ),
                "sv_employee": float(sv_running_year),
                "sv_employer": float(er_running_year),
                "sv_detail": sv_one_month,
            },
            "special": {
                "gross_year": float(sz_gross),
                "sv_basis": float(D(sv_all["basis"])),
                "sv_employee": float(D(sv_all["employee"])),
                "sv_employer": float(D(sv_all["employer"])),
                "sv_parts": sv_all["parts"],
                "jahressechstel": float(js),
                "within_jahressechstel": float(cents(within)),
                "above_jahressechstel": float(cents(excess)),
                "freigrenze": float(D(self.sz["freigrenze"])),
                "within_freigrenze": within_freigrenze,
                "tax_bases": [float(b) for b in bases],
                "payments": [
                    {
                        "gross": float(cents(pay)),
                        "sv": float(cents(sv_parts[i])),
                        "tax": float(cents(tax_parts[i])),
                        "net": float(
                            cents(pay - sv_parts[i] - tax_parts[i])
                        ),
                    }
                    for i, pay in enumerate(payments)
                ],
                "tax": float(cents(sz_tax)),
                "tax_rows": sz_rows,
            },
            "pendler": {
                "km": float(pendler_km) if pendler_km is not None else None,
                "pauschale_year": float(pp_year),
                "pauschale_month": float(cents(pp_year / 12)),
                "pendlereuro": float(pe_year),
                "gross_variant": bool(pendler_gross),
            },
            "tax": {
                "taxable_income": float(cents(taxable)),
                "werbungskosten": float(wk),
                "tariff": float(tariff),
                "tariff_breakdown": self.tariff_breakdown(taxable)["rows"],
                "absetzbetraege": {
                    "vab": float(vab),
                    "zuschlag": float(zuschlag),
                    "total": float(absetz_total),
                },
                "special_payment_tax": float(cents(sz_tax)),
                "wage_tax_year": float(tax_payroll_year),
                "wage_tax_year_exact": float(tax_annual_exact),
                "wage_tax_month": float(tax_month),
                "marginal_rate": self.marginal_rate(taxable),
            },
            "net": {
                "gross_year": float(total_gross),
                "sv_year": float(total_sv_employee),
                "tax_year": float(tax_payroll_year),
                "net_year": float(net_year),
                "net_month": float(cents(net_year / 12)),
                "employer_cost_year": float(
                    cents(D(total_gross) + D(er_running_year) + D(sv_all["employer"]))
                ),
            },
        }


def main():
    parser = argparse.ArgumentParser(description="Austria 2026 gross to net")
    parser.add_argument("--brutto", required=True, help="monthly gross in euros")
    parser.add_argument("--sz", default="2", help="special payments, in monthly salaries (default 2)")
    parser.add_argument("--months", default="12", help="months of running pay (default 12)")
    parser.add_argument("--wien", action="store_true", help="Vienna housing contribution 1.5 percent")
    parser.add_argument("--veranlagung", action="store_true", help="add the 804 Zuschlag (annual assessment only)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    engine = Austria2026()
    result = engine.netto(
        args.brutto,
        special_payments=float(args.sz),
        months=int(args.months),
        wien=args.wien,
        veranlagung=args.veranlagung,
    )

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    n = result["net"]
    print(f"Gross {n['gross_year']:,.2f} a year ({result['inputs']['gross_monthly']:,.2f} a month)")
    print(f"  social insurance (employee) {n['sv_year']:,.2f}")
    print(f"  wage tax                    {n['tax_year']:,.2f}")
    print(f"  net                         {n['net_year']:,.2f}  = {n['net_month']:,.2f} a month")
    print(f"  employer cost               {n['employer_cost_year']:,.2f}")


if __name__ == "__main__":
    main()
