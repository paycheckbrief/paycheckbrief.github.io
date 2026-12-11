/* Austria 2026 gross to net, in cents.
 *
 * The same rules as scripts/at-engine/at_netto_2026.py, and tested against the
 * same published figures by test_at_engine.js. Every amount is an integer number
 * of cents so that a half cent rounds the way the official tables round it:
 * 6.930 x 10,25 % = 710,325 appears as 710,33.
 *
 * Sources and read dates are in at/nettolohn-rechner/ and in the page's Quellen
 * block. Nothing here is a guess; each constant is marked where it is set.
 */
(function (root) {
  'use strict';

  /* ROUND_HALF_UP on positive integers: n / d, rounded to the nearest whole. */
  function div(n, d) {
    return Math.floor((n + Math.floor(d / 2)) / d);
  }

  /* cents x basis points, rounded to the cent. 387 bp = 3,87 %. */
  function pct(cents, bp) {
    return div(cents * bp, 10000);
  }

  var TARIFF = [
    /* BMF Steuertarif 2026, confirmed by usp.gv.at Tarifstufen, both updated 2026-01-01 */
    { upTo: 1353900, bp: 0 },
    { upTo: 2199200, bp: 2000 },
    { upTo: 3645800, bp: 3000 },
    { upTo: 7036500, bp: 4000 },
    { upTo: 10485900, bp: 4800 },
    { upTo: 100000000, bp: 5000 },
    { upTo: Infinity, bp: 5500 }
  ];

  var SV = {
    /* Beitragsrechtliche Werte in der Sozialversicherung 2026, tables 1, 3 and 8d */
    ceilingMonth: 693000,
    ceilingSpecialYear: 1386000,
    kvEmployee: 387,
    kvEmployer: 378,
    uvEmployer: 110,
    pvEmployee: 1025,
    pvEmployer: 1255,
    avEmployee: 295,
    avEmployer: 295,
    iesgEmployer: 10,
    akEmployee: 50,
    wfEmployee: 50,
    wfEmployer: 50,
    wfVienna: 75,
    /* section 2a AMPFG, employee unemployment share on low pay */
    avTaper: [
      { upTo: 222500, bp: 0 },
      { upTo: 242700, bp: 100 },
      { upTo: 263000, bp: 200 }
    ]
  };

  var SZ = {
    /* section 67 EStG 1988, BMF Steuerbuch 2026 pp. 66-67 */
    free: 62000,
    freigrenze: 261500,
    brackets: [
      { width: 2438000, bp: 600 },
      { width: 2500000, bp: 2700 },
      { width: 3333300, bp: 3575 }
    ]
  };

  var VAB = 49600;      /* usp.gv.at Steuerabsetzbetraege 2026 */
  var WK = 13200;       /* section 16 Abs 3 EStG, 132 a year */

  function avRate(basis) {
    for (var i = 0; i < SV.avTaper.length; i++) {
      if (basis <= SV.avTaper[i].upTo) return SV.avTaper[i].bp;
    }
    return SV.avEmployee;
  }

  function tariff(cents) {
    var tax = 0;
    var lower = 0;
    for (var i = 0; i < TARIFF.length; i++) {
      var top = Math.min(cents, TARIFF[i].upTo);
      if (top > lower) tax += pct(top - lower, TARIFF[i].bp);
      lower = TARIFF[i].upTo;
      if (cents <= TARIFF[i].upTo) break;
    }
    return tax;
  }

  function svMonth(grossCents, wien) {
    var basis = Math.min(grossCents, SV.ceilingMonth);
    var lines = {
      kv: pct(basis, SV.kvEmployee),
      pv: pct(basis, SV.pvEmployee),
      av: pct(basis, avRate(basis)),
      ak: pct(basis, SV.akEmployee),
      wf: pct(basis, SV.wfEmployee)
    };
    var er = {
      kv: pct(basis, SV.kvEmployer),
      uv: pct(basis, SV.uvEmployer),
      pv: pct(basis, SV.pvEmployer),
      av: pct(basis, SV.avEmployer),
      iesg: pct(basis, SV.iesgEmployer),
      wf: pct(basis, SV.wfEmployer)
    };
    if (wien) {
      /* Vienna's 1,5 % housing contribution has no published per-branch table,
       * so the branch total is rounded once and the housing line takes the
       * remainder, the way the ministry's calculator rounds it. */
      var nominal = SV.kvEmployee + SV.pvEmployee + avRate(basis) + SV.akEmployee + SV.wfVienna;
      var total = pct(basis, nominal);
      lines.wf = total - (lines.kv + lines.pv + lines.av + lines.ak);
      er.wf = total - (er.kv + er.uv + er.pv + er.av + er.iesg);
    }
    lines.total = lines.kv + lines.pv + lines.av + lines.ak + lines.wf;
    er.total = er.kv + er.uv + er.pv + er.av + er.iesg + er.wf;
    return { basis: basis, employee: lines, employer: er };
  }

  function szContributions(payments) {
    var pool = SV.ceilingSpecialYear;
    var out = [];
    var basisTotal = 0;
    var total = 0;
    for (var i = 0; i < payments.length; i++) {
      var pay = payments[i];
      var basis = Math.min(pay, pool);
      pool -= basis;
      var bp = SV.kvEmployee + SV.pvEmployee + avRate(pay);
      var amount = pct(basis, bp);
      basisTotal += basis;
      total += amount;
      out.push({ basis: basis, bp: bp, amount: amount });
    }
    return { parts: out, basis: basisTotal, employee: total };
  }

  /* The bracket schedule, which keeps its place from one payment to the next:
   * the 620 is used once, the bracket widths carry over, and each payment is
   * rounded on its own, as payroll does. */
  function bracketWalker() {
    var free = SZ.free;
    var index = 0;
    var left = SZ.brackets[0].width;
    return function (base) {
      var rest = Math.max(0, base);
      var tax = 0;
      var above = 0;
      if (free > 0) {
        var take = Math.min(rest, free);
        free -= take;
        rest -= take;
      }
      while (rest > 0 && index < SZ.brackets.length) {
        var bracket = SZ.brackets[index];
        var part = Math.min(rest, left);
        tax += div(part * bracket.bp, 10000);
        left -= part;
        rest -= part;
        if (left <= 0) {
          index += 1;
          if (index < SZ.brackets.length) left = SZ.brackets[index].width;
        }
      }
      if (rest > 0) above = rest;
      return { tax: tax, above: above };
    };
  }

  // Commuter allowance. The amounts are the ones printed on the BMF page; the
  // page shows them without a year, so they are carried as published (see
  // params-2026.json, pendlerpauschale.year_status).
  var PENDLER_KLEIN = [[2000, 4000, 5800], [4000, 6000, 11300], [6000, null, 16800]];
  var PENDLER_GROSS = [[200, 2000, 3100], [2000, 4000, 12300], [4000, 6000, 21400], [6000, null, 30600]];
  var PENDLEREURO_PER_KM = 600;
  var VAB_RAISED = 85300, VAB_RAISED_FROM = 1506900, VAB_RAISED_TO = 1605600;

  function pendlerPauschale(km, gross) {
    var cents = Math.round(km * 100);
    var bands = gross ? PENDLER_GROSS : PENDLER_KLEIN;
    for (var i = 0; i < bands.length; i++) {
      var low = bands[i][0], high = bands[i][1], amount = bands[i][2];
      var inside = i === 0 ? cents >= low : cents > low;
      if (inside && (high === null || cents <= high)) return amount;
    }
    return 0;
  }

  function raisedVab(taxable) {
    if (taxable <= VAB_RAISED_FROM) return VAB_RAISED;
    if (taxable >= VAB_RAISED_TO) return VAB;
    var share = (taxable - VAB_RAISED_FROM) / (VAB_RAISED_TO - VAB_RAISED_FROM);
    return Math.round(VAB_RAISED - (VAB_RAISED - VAB) * share);
  }

  // Familienbonus Plus: a credit against the tax, capped at the tax itself, and
  // not indexed for 2026 or 2027. See params-2026.json, familienbonus.
  var FB_UNDER18 = 200016, FB_OVER18 = 70008;

  function familienbonus(under, over, share) {
    var s = share === undefined ? 1 : share;
    return Math.round((FB_UNDER18 * (under || 0) + FB_OVER18 * (over || 0)) * s);
  }

  function netto(options) {
    var opts = options || {};
    var grossMonth = Math.round((opts.brutto || 0) * 100);
    var months = opts.monate || 12;
    var count = opts.sonderzahlungen === undefined ? 2 : opts.sonderzahlungen;
    var wien = !!opts.wien;

    var runningGross = grossMonth * months;
    var svOne = svMonth(grossMonth, wien);
    var svRunning = svOne.employee.total * months;

    var payments = [];
    for (var i = 0; i < count; i++) payments.push(grossMonth);
    var szGross = grossMonth * count;

    var jahressechstel = div(runningGross * 2, months);
    var within = Math.min(szGross, jahressechstel);
    var excess = szGross - within;

    var szSv = szContributions(payments);
    var remaining = within;
    var withinParts = [];
    var svParts = [];
    for (var j = 0; j < payments.length; j++) {
      var w = Math.min(payments[j], remaining);
      remaining -= w;
      withinParts.push(w);
      svParts.push(szSv.parts[j].amount);
    }

    var bases = [];
    var svWithin = 0;
    var svExcess = 0;
    for (var k = 0; k < payments.length; k++) {
      if (payments[k] <= 0) { bases.push(0); continue; }
      var share = withinParts[k] / payments[k];
      var svW = Math.round(svParts[k] * share);
      svWithin += svW;
      svExcess += svParts[k] - svW;
      bases.push(withinParts[k] - svW);
    }

    var taxParts = [];
    var szTax = 0;
    var unbracketed = 0;
    if (within > 0 && within <= SZ.freigrenze) {
      for (var m = 0; m < payments.length; m++) taxParts.push(0);
    } else if (within > 0) {
      var walk = bracketWalker();
      for (var n = 0; n < bases.length; n++) {
        var step = walk(bases[n]);
        taxParts.push(step.tax);
        szTax += step.tax;
        unbracketed += step.above;
      }
    } else {
      for (var q = 0; q < payments.length; q++) taxParts.push(0);
    }

    var wk = div(WK * months, 12);
    var taxable = runningGross - svRunning - wk + (excess - svExcess) + unbracketed;
    if (taxable < 0) taxable = 0;

    // the commuter allowance: a deduction, a credit, and the raised
    // Verkehrsabsetzbetrag that an entitlement unlocks
    var ppMonth = 0, peYear = 0, vab = VAB;
    if (opts.pendlerKm !== undefined && opts.pendlerKm !== null) {
      ppMonth = pendlerPauschale(opts.pendlerKm, !!opts.pendlerGross);
      if (ppMonth > 0) {
        peYear = Math.round(opts.pendlerKm * PENDLEREURO_PER_KM);
        taxable = Math.max(0, taxable - ppMonth * 12);
        vab = raisedVab(taxable);
      }
    }

    var taxYear = tariff(taxable);
    var afterVab = Math.max(0, taxYear - vab - peYear);
    var taxMonth = div(afterVab, 12);
    var taxPayroll = taxMonth * months + szTax;

    var totalGross = runningGross + szGross;
    var totalSv = svRunning + szSv.employee;
    var netYear = totalGross - totalSv - taxPayroll;

    var perPayment = [];
    for (var r = 0; r < payments.length; r++) {
      perPayment.push({
        gross: payments[r],
        sv: svParts[r],
        tax: taxParts[r],
        net: payments[r] - svParts[r] - taxParts[r]
      });
    }

    return {
      bruttoJahr: totalGross,
      bruttoMonat: grossMonth,
      sonderzahlungen: count,
      svJahr: totalSv,
      svMonat: svOne.employee.total,
      svDetail: svOne.employee,
      svBasis: svOne.basis,
      lohnsteuerJahr: taxPayroll,
      lohnsteuerMonat: taxMonth,
      steuerAufSonderzahlungen: szTax,
      bemessungsgrundlage: taxable,
      nettoJahr: netYear,
      nettoMonat: months === 12 ? netYear / 12 : netYear / months,
      nettoLaufendMonat: grossMonth - svOne.employee.total - taxMonth,
      sonderzahlung: perPayment,
      jahressechstel: jahressechstel,
      freigrenze: SZ.freigrenze,
      abgabenquote: totalGross > 0 ? (totalSv + taxPayroll) / totalGross : 0,
      wien: wien,
      pendlerPauschaleMonat: ppMonth,
      pendlerPauschaleJahr: ppMonth * 12,
      pendlereuro: peYear,
      verkehrsabsetzbetrag: vab
    };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { netto: netto, tariff: tariff, svMonth: svMonth, pendlerPauschale: pendlerPauschale, familienbonus: familienbonus };
  } else {
    root.atNetto = netto;
    root.atTarif = tariff;
    root.atSvMonth = svMonth;
    root.atSzSv = szContributions;
    root.atPendlerPauschale = pendlerPauschale;
    root.atFamilienbonus = familienbonus;
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
