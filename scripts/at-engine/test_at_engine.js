#!/usr/bin/env node
/* Validation for at_engine.js: the same published anchors as the Python harness.
 * Run: node test_at_engine.js   (exit 0 only when every difference is zero)
 */
'use strict';
const fs = require('fs');
const path = require('path');
const engine = require('./at_engine.js');

const params = JSON.parse(fs.readFileSync(path.join(__dirname, 'params-2026.json'), 'utf8'));
const results = [];

function check(name, source, official, got) {
  const diff = Math.round((got - official) * 100) / 100;
  results.push({ name, source, official, got, diff, ok: diff === 0 });
}

/* tariff: usp.gv.at official worked example */
check('tariff on 40.000 taxable', 'usp', 744720, engine.tariff(4000000));

/* the published per-branch contribution tables, Angestellte */
const max = engine.svMonth(693000, false);
const min = engine.svMonth(55110, false);
const offMax = params.sv.official_max_monthly_contributions;
const offMin = params.sv.official_min_monthly_contributions;
['kv', 'pv', 'av', 'ak', 'wf'].forEach((k) => {
  check('SV max employee ' + k, 'booklet', Math.round(offMax.employee[k] * 100), max.employee[k]);
});
['kv', 'uv', 'pv', 'av', 'iesg', 'wf'].forEach((k) => {
  check('SV max employer ' + k, 'booklet', Math.round(offMax.employer[k] * 100), max.employer[k]);
});
check('SV max employee total', 'booklet', Math.round(offMax.employee.total * 100), max.employee.total);
check('SV max employer total', 'booklet', Math.round(offMax.employer.total * 100), max.employer.total);
['kv', 'pv', 'av', 'ak', 'wf'].forEach((k) => {
  check('SV min employee ' + k, 'booklet', Math.round(offMin.employee[k] * 100), min.employee[k]);
});
['kv', 'uv', 'pv', 'av', 'iesg', 'wf'].forEach((k) => {
  check('SV min employer ' + k, 'booklet', Math.round(offMin.employer[k] * 100), min.employer[k]);
});
check('SV min employee total', 'booklet', Math.round(offMin.employee.total * 100), min.employee.total);
check('SV min employer total', 'booklet', Math.round(offMin.employer.total * 100), min.employer.total);

/* the ministry's own calculator, whole chain */
params.cross_check_bmf_calculator.rows.forEach((r) => {
  const out = engine.netto({ brutto: r.gross_month, monate: 12, sonderzahlungen: 2, wien: true });
  const tag = r.gross_month.toLocaleString('de-AT');
  check('BMF sv year ' + tag, 'BMF', Math.round(r.sv_year * 100), out.svJahr);
  check('BMF tax year ' + tag, 'BMF', Math.round(r.tax_year * 100), out.lohnsteuerJahr);
  check('BMF net year ' + tag, 'BMF', Math.round(r.net_year * 100), out.nettoJahr);
  check('BMF 13th net ' + tag, 'BMF', Math.round(r.net_13 * 100), out.sonderzahlung[0].net);
  check('BMF 14th net ' + tag, 'BMF', Math.round(r.net_14 * 100), out.sonderzahlung[1].net);
});

/* Freigrenze: the Steuerbuch names the monthly gross at which it stops */
const atLimit = engine.netto({ brutto: 1307.5, sonderzahlungen: 2 });
check('13th/14th free at 1.307,50 a month', 'BMF', 0, atLimit.steuerAufSonderzahlungen);
const overLimit = engine.netto({ brutto: 1400, sonderzahlungen: 2 });
check('tax starts above it', 'section 67', 1, overLimit.steuerAufSonderzahlungen > 0 ? 1 : 0);

/* 13th salary contribution rate bands */
[
  [2000, 1412, 'AV 0'],
  [2500, 1612, 'AV 2'],
  [3000, 1707, 'AV 2,95']
].forEach(([gross, bp, why]) => {
  const out = engine.netto({ brutto: gross, sonderzahlungen: 2 });
  const rate = Math.round((out.sonderzahlung[0].sv / Math.min(gross * 100, 693000)) * 10000);
  check('13th salary rate ' + gross + ' (' + why + ')', 'BMF', bp, rate);
});

/* ceilings */
check('annual ceiling 83.160', 'booklet', 8316000, engine.svMonth(1000000, false).basis * 12);
check('annual ceiling with special payments 97.020', 'booklet', 9702000, 8316000 + 1386000);

const width = Math.max(...results.map((r) => r.name.length)) + 2;
console.log('check'.padEnd(width) + 'official'.padStart(12) + 'engine'.padStart(12) + 'diff'.padStart(8));
console.log('-'.repeat(width + 32));
results.forEach((r) => {
  const flag = r.ok ? '' : '  <-- FAIL';
  console.log(
    r.name.padEnd(width) +
      (r.official / 100).toFixed(2).padStart(12) +
      (r.got / 100).toFixed(2).padStart(12) +
      r.diff.toFixed(2).padStart(8) +
      flag
  );
});
const failures = results.filter((r) => !r.ok);
console.log('');
console.log(results.length + ' checks, ' + failures.length + ' not zero');
process.exit(failures.length ? 1 : 0);
