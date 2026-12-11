// Runs the calculator's own engine on the same inputs as the Python builder and
// compares the two, so page text and page calculator cannot drift apart.
import fs from 'node:fs';
const html = fs.readFileSync('calculators/capital-gains-tax-calculator/index.html', 'utf8');
const m = html.match(/<script>var PB_CG=([\s\S]*?)<\/script>/);
if (!m) { console.error('engine not found in page'); process.exit(1); }
const cases = JSON.parse(fs.readFileSync('/tmp/cg_expected.json', 'utf8'));
globalThis.document = { getElementById: () => null, querySelectorAll: () => [] };
globalThis.window = globalThis;
globalThis.localStorage = { getItem: () => null };
const code = 'var PB_CG=' + m[1];
eval(code);
let bad = 0;
for (const c of cases) {
  const r = globalThis.pbCgCalc(c.proceeds, c.basis, c.long, c.other, c.status, String(c.year));
  const pick = [r.gain, r.taxShort, r.taxLong, r.niit, r.tax];
  const want = [c.gain, c.tax_short, c.tax_long, c.niit, c.tax];
  for (let i = 0; i < want.length; i++) {
    if (Math.abs(pick[i] - want[i]) > 0.02) { bad++; console.log('MISMATCH', JSON.stringify(c), i, pick[i], want[i]); }
  }
}
console.log(bad === 0 ? `engine parity OK on ${cases.length} cases` : `${bad} mismatches`);
process.exit(bad === 0 ? 0 : 1);
