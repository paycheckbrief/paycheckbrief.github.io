import json
import subprocess
import sys

sys.path.insert(0, '/tmp/pb/scripts/at-engine')
from at_netto_2026 import Austria2026

E = Austria2026()
rows = E.p['cross_check_bmf_calculator']['rows']

print('gross | reported (table) | engine wien=True | engine wien=False (page default) | ministry')
print('-' * 110)
for r in rows:
    w = E.netto(r['gross_month'], special_payments=2, wien=True)['net']['net_year']
    n = E.netto(r['gross_month'], special_payments=2, wien=False)['net']['net_year']
    print('%6d | %12.2f | %12.2f | %12.2f | %12.2f   wien-match=%s'
          % (r['gross_month'], r['net_year'], w, n, r['net_year'], 'yes' if abs(w - r['net_year']) < 0.005 else 'NO'))

print()
print('decomposition at 3.000 a month')
w = E.netto(3000, special_payments=2, wien=True)
n = E.netto(3000, special_payments=2, wien=False)
print('  social insurance  Vienna %.2f   national %.2f   difference %.2f'
      % (w['net']['sv_year'], n['net']['sv_year'], w['net']['sv_year'] - n['net']['sv_year']))
print('  taxable income    Vienna %.2f   national %.2f' % (w['tax']['taxable_income'], n['tax']['taxable_income']))
print('  wage tax          Vienna %.2f   national %.2f   difference %.2f'
      % (w['net']['tax_year'], n['net']['tax_year'], w['net']['tax_year'] - n['net']['tax_year']))
print('  net               Vienna %.2f   national %.2f   difference %.2f'
      % (w['net']['net_year'], n['net']['net_year'], w['net']['net_year'] - n['net']['net_year']))
print('  marginal rate on the 90 euro: %.0f percent, so 90.00 - %.2f = %.2f'
      % (n['tax']['marginal_rate'] * 100,
         n['net']['sv_year'] - w['net']['sv_year'],
         (n['net']['net_year'] - w['net']['net_year']) - (n['net']['sv_year'] - w['net']['sv_year'])))

print()
print('why the gap flattens near 108: the housing contribution is charged on the ceiling, not the salary')
cap = E.netto(10000, special_payments=2, wien=True)
capn = E.netto(10000, special_payments=2, wien=False)
print('  at 10.000 a month  extra social insurance %.2f  (0,25 percent of 6.930 x 12 = %.2f)'
      % (cap['net']['sv_year'] - capn['net']['sv_year'], 6930 * 0.0025 * 12))
print('  tax relief at the 48 percent marginal rate %.2f' % (capn['net']['tax_year'] - cap['net']['tax_year']))
print('  net difference %.2f' % (cap['net']['net_year'] - capn['net']['net_year']))

print()
print('the JavaScript engine, same two options, for the eight rows')
js = subprocess.run(['node', '-e', '''
const e=require('/tmp/pb/scripts/at-engine/at_engine.js');
const rows=%s;
for (const r of rows){
  const w=e.netto({brutto:r.gross_month,sonderzahlungen:2,wien:true}).nettoJahr/100;
  const n=e.netto({brutto:r.gross_month,sonderzahlungen:2,wien:false}).nettoJahr/100;
  console.log(r.gross_month, w.toFixed(2), n.toFixed(2));
}
''' % json.dumps([{'gross_month': r['gross_month']} for r in rows])], capture_output=True, text=True)
print(js.stdout.strip())
if js.stderr.strip():
    print('node stderr:', js.stderr.strip()[:400])
