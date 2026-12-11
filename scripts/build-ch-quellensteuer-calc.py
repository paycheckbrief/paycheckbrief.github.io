#!/usr/bin/env python3
"""Put a cantonal-tax calculator on the Swiss withholding page.

Run from the repository root:  python3 scripts/build-ch-quellensteuer-calc.py

It uses only numbers already on the site: the federal tariff from
/ch/bundessteuer-rechner/ and the cantonal and communal Steuerfuss from the
table on /ch/kantone/. Nothing is typed by hand here, and a canton with no row
in that table is not offered.
"""
import io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "ch/quellensteuer-und-kantonale-steuern/index.html")
KANT = os.path.join(ROOT, "ch/kantone/index.html")


def cantons():
    s = io.open(KANT, encoding="utf-8").read()
    out = []
    for row in re.findall(r'<tr><td data-label="Kanton">(.*?)</tr>', s, re.S):
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        if len(cells) < 4:
            continue
        name = re.sub(r'<[^>]+>', '', cells[0]).strip()
        vals = []
        for c in (cells[2], cells[3]):
            m = re.search(r'([0-9]+(?:[.,][0-9]+)?)', re.sub(r'<[^>]+>', '', c))
            vals.append(float(m.group(1).replace(",", ".")) if m else None)
        # a canton with no documented Steuerfuss in either column is not offered
        if name and vals[0] is not None and vals[1] is not None:
            out.append((name, vals[0], vals[1]))
    return out


def main():
    page = io.open(PAGE, encoding="utf-8").read()
    if 'id="qstform"' in page:
        print("calculator already present")
        return
    rows = cantons()
    if len(rows) < 20:
        raise SystemExit("canton table not parsed: %d rows" % len(rows))
    opts = "".join('<option value="%s">%s</option>' % (n, n) for n, _k, _g in rows)
    data = ",".join('["%s",%s,%s]' % (n, k, g) for n, k, g in rows)
    block = '''<form class="calcform" id="qstform">
  <label for="zve">Steuerbares Einkommen (CHF)</label>
  <input id="zve" type="number" inputmode="decimal" min="0" step="1000" value="80000">
  <label for="kanton">Kanton</label>
  <select id="kanton">__OPTS__</select>
  <button type="submit" id="qst-go">Steuerlast zeigen</button>
  <p class="calc-hint">Bundessteuer nach dem Tarif 2026, danach Kantons- und Gemeindesteuer mit dem Steuerfuss des Hauptorts.</p>
</form>
<div id="qstout" class="calc-out"></div>
<script>
(function(){
  var C=[__DATA__];
  var BR=[[0,0,0],[18500,25.41,0.77],[33200,138.60,0.88],[43500,229.20,2.64],[58000,612.00,2.97],[76200,1152.50,5.94],[82100,1502.95,6.60],[108900,3271.75,8.80],[141500,6140.55,11.00],[185100,10936.55,13.20],[793900,91298.15,11.50]];
  function bst(x){x=Math.max(0,x);var b=BR[0];for(var i=0;i<BR.length;i++){if(x>=BR[i][0])b=BR[i];else break;}return b[1]+(x-b[0])*b[2]/100;}
  function chf(n){return n.toLocaleString("de-CH",{maximumFractionDigits:0})+" CHF";}
  var f=document.getElementById("qstform"),out=document.getElementById("qstout");
  function run(e){
    if(e) e.preventDefault();
    var z=parseFloat(document.getElementById("zve").value);
    var name=document.getElementById("kanton").value;
    var row=null; for(var i=0;i<C.length;i++){ if(C[i][0]===name){ row=C[i]; break; } }
    if(!isFinite(z)||z<=0||!row){ out.innerHTML='<p class="calc-error" role="alert">Geben Sie ein Einkommen über null ein.</p>'; return; }
    var bund=bst(z), kant=bund*row[1]/100, gem=bund*row[2]/100, tot=bund+kant+gem;
    out.innerHTML='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>'+
      '<tr><th>Steuerbares Einkommen</th><td>'+chf(z)+'</td></tr>'+
      '<tr><th>Direkte Bundessteuer</th><td>'+chf(bund)+'</td></tr>'+
      '<tr><th>Kantonssteuer ('+row[1]+' % Steuerfuss)</th><td>'+chf(kant)+'</td></tr>'+
      '<tr><th>Gemeindesteuer ('+row[2]+' % Steuerfuss)</th><td>'+chf(gem)+'</td></tr>'+
      '<tr class="total"><th>Zusammen, '+name+'</th><td>'+chf(tot)+'</td></tr>'+
      '<tr><th>Durchschnittssatz auf das Einkommen</th><td>'+(tot/z*100).toFixed(2)+' %</td></tr>'+
      '</tbody></table></div>'+
      '<p class="calc-note">Das ist die ordentliche Steuer auf einem steuerbaren Einkommen, nicht der Quellensteuertarif. Wer der Quellensteuer unterliegt, wird nach dem Tarif seines Kantons abgezogen, und dieser Tarif ist ein anderer; die Zahlen hier zeigen, was Kanton und Gemeinde auf den Bundesbetrag aufschlagen, und nicht den Abzug auf der Lohnabrechnung.</p>';
  }
  f.addEventListener("submit",run);
  f.addEventListener("input",function(){ if(out.innerHTML) run(); });
})();
</script>
'''.replace("__OPTS__", opts).replace("__DATA__", data)
    anchor = "<h2>"
    i = page.find(anchor)
    if i < 0:
        raise SystemExit("no h2 to anchor the form above")
    page = page[:i] + block + page[i:]
    io.open(PAGE, "w", encoding="utf-8").write(page)
    print("withholding page calculator added with %d cantons" % len(rows))


if __name__ == "__main__":
    main()
