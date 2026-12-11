#!/usr/bin/env python3
"""
Build at/einkommensteuer-tarif-2026/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-tarif.py

The band table, the cumulative tax at every edge, the worked example, the 2025
comparison and the marginal-rate table are all computed here from
scripts/at-engine/params-2026.json. The calculator's JavaScript is the same
tested at_engine.js the net pay page uses.

Re-running changes nothing. The head, the site header and the generated blocks
at the foot of the page are left alone.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D  # noqa: E402

PAGE = "at/einkommensteuer-tarif-2026/index.html"
MAIN_OPEN = '<main id="main">'
ONWARD = "<!-- onward:start -->"
UPDATED = "11. Dezember 2026"

E = Austria2026()
BANDS = E.p["tariff"]["bands"]


def de(value, places=2):
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value):
    text = f"{D(value) * 100:.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


def marginal(income):
    r = D(0)
    for b in BANDS:
        if D(income) > D(b["from"]):
            r = D(b["rate"])
    return r


# ------------------------------------------------------------------ numbers
EDGES = [(b["from"], b["to"], b["rate"]) for b in BANDS]
BAND_ROWS = []
for b in BANDS:
    lower = D(b["from"])
    upper = None if b["to"] is None else D(b["to"])
    BAND_ROWS.append(
        {
            "from": lower,
            "to": upper,
            "rate": D(b["rate"]),
            "cumulative": None if upper is None else E.tariff_tax(upper),
        }
    )

EXAMPLE = 40000
EX_ROWS = E.tariff_breakdown(EXAMPLE)["rows"]
EX_TOTAL = E.tariff_tax(EXAMPLE)

COMPARE = [20000, 30000, 40000, 60000, 90000]
COMPARE_ROWS = [
    {
        "income": x,
        "tax_2026": E.tariff_tax(x),
        "tax_2025": E.tariff_tax_2025(x),
        "saving": E.tariff_tax_2025(x) - E.tariff_tax(x),
    }
    for x in COMPARE
]

RATE_ROWS = []
for x in [20000, 30000, 40000, 60000, 90000, 150000]:
    m = marginal(x)
    RATE_ROWS.append(
        {
            "income": x,
            "marginal": m,
            "average": (E.tariff_tax(x) / D(x)).quantize(D("0.0001")),
            "raise_net": (D(1000) * (1 - m)),
        }
    )

# the gross at which wage tax on a running salary starts (employee, no children)
lo, hi = 500.0, 5000.0
for _ in range(60):
    mid = (lo + hi) / 2
    r = E.netto(round(mid, 2))
    if r["tax"]["tariff"] - 496 > 0:
        hi = mid
    else:
        lo = mid
TAX_STARTS = round(hi, 0)

AT3000 = E.netto(3000)
AT60000 = E.netto(5000)

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

LEDE = (
    "Sieben Stufen von null bis f&uuml;nfundf&uuml;nfzig Prozent, angehoben um zwei Drittel "
    "der Inflationsrate: der Tarif des Jahres 2026 mit dem amtlichen Rechenbeispiel und "
    "dem, was die Anpassung gegen&uuml;ber 2025 bringt."
)

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Zu versteuerndes Einkommen (&euro;)
        <input type="number" id="zve" inputmode="decimal" min="0" step="500" value="40000">
      </label>
    </div>
    <button type="submit" class="calc-go">Steuer berechnen</button>
    <div class="calc-steps">
      <strong>Was der Tarif nicht ist</strong>
      <ol>
        <li>Er gilt auf das zu versteuernde Einkommen, nicht auf das Bruttogehalt</li>
        <li>Sozialversicherung und die 132&nbsp;&euro; Werbungskostenpauschale sind vorher abgezogen</li>
        <li>Absetzbetr&auml;ge wie der Verkehrsabsetzbetrag kommen erst von der fertigen Steuer ab</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Tarifstufen 2026 nach &sect;&nbsp;33 EStG 1988, angepasst um zwei Drittel der errechneten Inflationsrate von 2,6&nbsp;Prozent. Die Rechenwege sind gegen das amtliche Beispiel und den Brutto-Netto-Rechner des BMF gepr&uuml;ft.</p>
  <p class="calc-hint"><strong>Vom Bruttogehalt ausgehen?</strong> Der <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner</a> zieht Sozialversicherung, Werbungskostenpauschale und Verkehrsabsetzbetrag in der richtigen Reihenfolge ab.</p>
</div>
<style>
#out td{white-space:nowrap}
</style>
"""

UI_JS = """
(function(){
  function eur(cents){
    var s=(cents/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';
  }
  function pct(x){return (x*100).toFixed(1).replace('.',',')+'\\u00a0%';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var UP=[1353900,2199200,3645800,7036500,10485900,100000000,Infinity];
  var RT=[0,2000,3000,4000,4800,5000,5500];
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function clearErr(){
    var inp=document.getElementById('zve');
    inp.classList.remove('pb-invalid');inp.removeAttribute('aria-invalid');
  }
  function run(ev){
    if(ev)ev.preventDefault();
    var raw=parseFloat(String(document.getElementById('zve').value).replace(',','.'));
    if(!isFinite(raw)||raw<=0){
      var inp=document.getElementById('zve');
      inp.classList.add('pb-invalid');inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie einen Betrag gr\\u00f6\\u00dfer als null ein.</p>';
      out.hidden=false;return;
    }
    var cents=Math.round(raw*100);
    var tax=atTarif(cents);
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    var lo=0,marg=0;
    for(var i=0;i<UP.length;i++){
      var hi=UP[i];
      if(cents>lo){
        var part=Math.min(cents,hi)-lo;
        var t=Math.floor((part*RT[i]+5000)/10000);
        h+=row(eur(part)+' \\u00d7 '+(RT[i]/100).toFixed(2).replace('.',',')+'&nbsp;%',eur(t));
        marg=RT[i];
      }
      lo=hi;
      if(cents<=hi)break;
    }
    h+=row('Einkommensteuer 2026',eur(tax),'total');
    h+=row('Grenzsteuersatz',pct(marg/10000));
    h+=row('Durchschnittssteuersatz',pct(tax/cents));
    h+=row('F&uuml;r Dienstnehmer: minus Verkehrsabsetzbetrag 496&nbsp;&euro;',eur(Math.max(0,tax-49600)));
    h+='</tbody></table></div>';
    out.innerHTML=h;clearErr();out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button: the rule is that no figure
  // appears before it is asked for.

})();
"""


def build_main():
    band_html = "\n".join(
        "<tr>"
        f'<td data-label="Stufe">{de(r["from"], 0)} bis {"darüber" if r["to"] is None else de(r["to"], 0)} &euro;</td>'
        f'<td data-label="Grenzsteuersatz">{rate(r["rate"])}</td>'
        f'<td data-label="Steuer bis zur Obergrenze">{"—" if r["cumulative"] is None else de(r["cumulative"]) + " &euro;"}</td>'
        "</tr>"
        for r in BAND_ROWS
    )
    example_html = "\n".join(
        "<tr>"
        f'<td data-label="Stufe">{de(r["amount"])} &euro; &times; {de(D(r["rate"]) * 100, 0)}&nbsp;%</td>'
        f'<td data-label="Steuer">{de(r["tax"])} &euro;</td>'
        "</tr>"
        for r in EX_ROWS
    )
    compare_html = "\n".join(
        "<tr>"
        f'<td data-label="Zu versteuerndes Einkommen">{de(r["income"], 0)} &euro;</td>'
        f'<td data-label="Steuer 2025">{de(r["tax_2025"])} &euro;</td>'
        f'<td data-label="Steuer 2026">{de(r["tax_2026"])} &euro;</td>'
        f'<td data-label="Weniger Steuer">{de(r["saving"])} &euro;</td>'
        "</tr>"
        for r in COMPARE_ROWS
    )
    rate_html = "\n".join(
        "<tr>"
        f'<td data-label="Zu versteuerndes Einkommen">{de(r["income"], 0)} &euro;</td>'
        f'<td data-label="Grenzsteuersatz">{de(D(r["marginal"]) * 100, 0)}&nbsp;%</td>'
        f'<td data-label="Durchschnittssteuersatz">{de(D(r["average"]) * 100, 1)}&nbsp;%</td>'
        f'<td data-label="Von 1.000 Euro mehr brutto bleiben">{de(r["raise_net"])} &euro;</td>'
        "</tr>"
        for r in RATE_ROWS
    )

    return f"""<nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Einkommensteuertarif &Ouml;sterreich 2026</span></nav>
  <h1>Einkommensteuertarif &Ouml;sterreich 2026</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{UPDATED}</time></span>
      <span>8 Min. Lesezeit</span>
    </div>
  <p class="lede">{LEDE}</p>
{CALC}
<script>
{ENGINE_JS}
</script>
<script>
{UI_JS}
</script>

  <h2>Die Stufen 2026</h2>
  <p>Der Tarif ist ein Stufentarif, kein Freibetrag mit einem Satz. Jede Stufe gilt nur f&uuml;r den Teil des Einkommens, der in sie f&auml;llt; die letzte Spalte zeigt, wie viel Steuer bis zur Obergrenze der Stufe zusammengekommen ist. Die letzte Stufe hat keine Obergrenze.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Stufe</th><th>Grenzsteuersatz</th><th>Steuer bis zur Obergrenze</th></tr></thead><tbody>
{band_html}
</tbody></table></div>
  <p>Die Grenzbetr&auml;ge sind 2026 um 1,7333&nbsp;Prozent h&ouml;her als 2025. Die Bundesregierung rechnet daf&uuml;r mit einer Inflationsrate von 2,6&nbsp;Prozent und passt die Stufen um zwei Drittel davon an; das ist die Regel gegen die kalte Progression, die seit 2023 jedes Jahr greift. Der Spitzensteuersatz von 55&nbsp;Prozent gilt nur f&uuml;r den Teil &uuml;ber einer Million Euro und ist bis 2029 befristet.</p>

  <h2>Das amtliche Beispiel: {de(EXAMPLE, 0)} Euro</h2>
  <p>Die Tarifstufen-Seite der USP rechnet ein zu versteuerndes Einkommen von {de(EXAMPLE, 0)}&nbsp;&euro; vor. Der Rechner hier kommt auf dieselben Zahlen, Stufe f&uuml;r Stufe:</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Stufe</th><th>Steuer</th></tr></thead><tbody>
{example_html}
<tr class="total"><td data-label="Summe"><strong>Einkommensteuer 2026</strong></td><td data-label="Steuer"><strong>{de(EX_TOTAL)} &euro;</strong></td></tr>
</tbody></table></div>
  <p>Der Durchschnittssteuersatz liegt bei {de(D(EX_TOTAL) / D(EXAMPLE) * 100, 1)}&nbsp;Prozent, obwohl der Grenzsteuersatz in der vierten Stufe 40&nbsp;Prozent betr&auml;gt. Der Unterschied zwischen den beiden Zahlen ist der h&auml;ufigste Grund, warum Menschen ihre Steuerlast falsch einsch&auml;tzen: Die 40&nbsp;Prozent gelten nur f&uuml;r den Teil &uuml;ber {euro(36458)}.</p>

  <h2>Wie aus dem Tarif die Lohnsteuer wird</h2>
  <p>Bei einem Dienstverh&auml;ltnis steht der Tarif nicht am Anfang der Rechnung, sondern am Ende. Vorher passiert dreierlei.</p>
  <p><strong>Erstens die Sozialversicherung.</strong> {rate(0.1807)} des Bruttogehalts, h&ouml;chstens aber von der H&ouml;chstbeitragsgrundlage von {euro(6930)} im Monat. Diese Beitr&auml;ge mindern die Steuerbemessungsgrundlage.</p>
  <p><strong>Zweitens die Werbungskostenpauschale.</strong> {euro(132)} im Jahr werden jedem Dienstnehmer abgezogen, ohne Antrag.</p>
  <p><strong>Drittens der Tarif</strong> auf das, was dann &uuml;brig bleibt.</p>
  <p>Danach kommen die Absetzbetr&auml;ge von der fertigen Steuer ab, in erster Linie der Verkehrsabsetzbetrag von {euro(496)}. Bei {de(3000, 0)}&nbsp;&euro; brutto im Monat bleiben nach Sozialversicherung und Pauschale {euro(AT3000["tax"]["taxable_income"])} zu versteuern, der Tarif darauf ist {euro(AT3000["tax"]["tariff"])}, und nach dem Verkehrsabsetzbetrag bleiben {euro(AT3000["tax"]["wage_tax_month"])} Lohnsteuer im Monat. Auf das laufende Gehalt f&auml;llt &uuml;berhaupt erst ab etwa {de(TAX_STARTS, 0)}&nbsp;&euro; brutto im Monat Lohnsteuer an, weil darunter der Tarif kleiner ist als der Absetzbetrag.</p>
  <p>Der Zuschlag zum Verkehrsabsetzbetrag von {euro(804)} taucht in dieser Rechnung nicht auf. Das USP schreibt, dass er nur im Rahmen der Veranlagung ber&uuml;cksichtigt wird; auf der monatlichen Abrechnung erscheint er nicht.</p>

  <h2>Was die Anpassung gegen&uuml;ber 2025 bringt</h2>
  <p>Dieselben Einkommen, einmal mit dem Tarif 2025 und einmal mit dem Tarif 2026 gerechnet. Die Ersparnis ist der Betrag, den die Anhebung der Grenzbetr&auml;ge wert ist.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Zu versteuerndes Einkommen</th><th>Steuer 2025</th><th>Steuer 2026</th><th>Weniger Steuer</th></tr></thead><tbody>
{compare_html}
</tbody></table></div>
  <p>Zwei Dinge fallen auf. Die Ersparnis ist in der Mitte am gr&ouml;&szlig;ten und w&auml;chst oben wieder, weil dort der Grenzsteuersatz h&ouml;her ist. Und sie ist nirgends proportional zum Einkommen: Wer wenig verdient, merkt die Anpassung am st&auml;rksten am Rand der n&auml;chsten Stufe, weil dort die ganze Verschiebung wirkt.</p>
  <p>2025 war ein Ausnahmejahr: Die Inflationsrate wurde mit 5,0&nbsp;Prozent angenommen, und die ersten f&uuml;nf Stufen wurden um 3,8333&nbsp;Prozent angehoben, also st&auml;rker als die zwei Drittel. 2024 waren es 6,6&nbsp;Prozent, und die erste Stufe wurde zus&auml;tzlich um 9,6&nbsp;Prozent angehoben.</p>

  <h2>Grenzsteuersatz und Durchschnittssteuersatz</h2>
  <p>Der Grenzsteuersatz sagt, was der n&auml;chste Euro kostet. Der Durchschnittssteuersatz sagt, was das ganze Einkommen im Schnitt tr&auml;gt. F&uuml;r die Frage &bdquo;lohnt sich die Gehaltserh&ouml;hung&ldquo; ist der erste ma&szlig;geblich, f&uuml;r den Vergleich zweier Einkommen der zweite.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Zu versteuerndes Einkommen</th><th>Grenzsteuersatz</th><th>Durchschnittssteuersatz</th><th>Von 1.000 Euro mehr brutto bleiben</th></tr></thead><tbody>
{rate_html}
</tbody></table></div>
  <p>Die letzte Spalte ist der Punkt, an dem die meisten Rechnungen scheitern: Von 1.000&nbsp;&euro; mehr brutto bleibt nicht der Grenzsteuersatz &uuml;brig, sondern der Grenzsteuersatz plus Sozialversicherung. Bei {de(60000, 0)}&nbsp;&euro; sind das 48&nbsp;Prozent Steuer und {rate(0.1807)} Sozialversicherung, zusammen rund zwei Drittel. Wer eine Erh&ouml;hung verhandelt, sollte mit dem Nettobetrag rechnen, nicht mit dem Bruttobetrag.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Den Grenzsteuersatz auf das ganze Einkommen anwenden.</strong> Bei {de(60000, 0)}&nbsp;&euro; sind 48&nbsp;Prozent der Satz f&uuml;r den letzten Euro, nicht f&uuml;r alle. Die tats&auml;chliche Last liegt bei {de(D(E.tariff_tax(60000)) / D(60000) * 100, 1)}&nbsp;Prozent.</p>
  <p><strong>2. Den Tarif auf das Bruttogehalt anwenden.</strong> Die Sozialversicherung und die {euro(132)} Pauschale kommen vorher weg. Bei {de(3000, 0)}&nbsp;&euro; brutto sind das {euro(AT3000["running"]["sv_employee"])} im Jahr.</p>
  <p><strong>3. Absetzbetr&auml;ge von der Bemessungsgrundlage abziehen.</strong> Der Verkehrsabsetzbetrag mindert die Steuer, nicht das Einkommen. Das ist ein Unterschied von 20 bis 55 Cent je Euro Absetzbetrag.</p>
  <p><strong>4. Die Befristung des Spitzensteuersatzes &uuml;bersehen.</strong> Die 55&nbsp;Prozent gelten bis 2029, danach wieder 50&nbsp;Prozent.</p>
  <p><strong>5. Steuer und Sozialversicherung vermischen.</strong> Die Sozialversicherung ist proportional bis zur H&ouml;chstbeitragsgrundlage und danach gedeckelt, die Steuer steigt weiter. Bei hohen Einkommen sinkt die Abgabenquote deshalb.</p>

  <h2>&Ouml;sterreich und Deutschland im Vergleich</h2>
  <p>Deutschland beginnt 2026 mit einem Grundfreibetrag von {euro(12348)} und arbeitet danach mit zwei Progressionszonen, in denen der Grenzsteuersatz gleitend steigt. &Ouml;sterreich arbeitet mit festen Stufen und festen S&auml;tzen, was die Rechnung einfacher macht: Jede Stufe hat einen klaren Prozentsatz, und der &Uuml;bergang ist ein Sprung, kein Gleitpfad.</p>
  <p>Auch an der Spitze unterscheiden sich die beiden: Deutschland endet bei 45&nbsp;Prozent, &Ouml;sterreich geht bis 50&nbsp;Prozent und bis 2029 bis 55&nbsp;Prozent f&uuml;r Einkommensteile &uuml;ber einer Million Euro. Daf&uuml;r beginnt die &ouml;sterreichische Steuerpflicht sp&auml;ter, bei {euro(13539)} statt bei {euro(12348)}.</p>
  <p>Wer in beiden L&auml;ndern gearbeitet hat, sollte die Tarife nicht direkt nebeneinanderlegen: Die Sozialversicherungssysteme unterscheiden sich st&auml;rker als die Tarife, und das Netto h&auml;ngt mehr von den Beitr&auml;gen ab als von ein bis zwei Prozentpunkten Steuer.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie hoch ist die Einkommensteuer bei {de(EXAMPLE, 0)} Euro?</strong> {euro(EX_TOTAL)}, so rechnet es auch die USP vor. Der Durchschnittssatz liegt bei {de(D(EX_TOTAL) / D(EXAMPLE) * 100, 1)}&nbsp;Prozent.</p>
  <p><strong>Wie hoch ist die Steuer bei {de(60000, 0)} Euro?</strong> {euro(E.tariff_tax(60000))} nach Tarif, Durchschnitt {de(D(E.tariff_tax(60000)) / D(60000) * 100, 1)}&nbsp;Prozent.</p>
  <p><strong>Ab welchem Einkommen zahlt man Steuer?</strong> Der Tarif beginnt bei {euro(13539)} zu versteuerndem Einkommen. Bei Dienstnehmern kommt der Verkehrsabsetzbetrag dazu, deshalb f&auml;llt Lohnsteuer erst ab etwa {de(TAX_STARTS, 0)}&nbsp;&euro; brutto im Monat an.</p>
  <p><strong>Was ist der Grenzsteuersatz bei {de(3000, 0)} Euro brutto?</strong> {de(marginal(AT3000["tax"]["taxable_income"]) * 100, 0)}&nbsp;Prozent, weil das zu versteuernde Einkommen nach Sozialversicherung und Pauschale bei {euro(AT3000["tax"]["taxable_income"])} liegt.</p>\n  <p><strong>Warum steigen die Stufen jedes Jahr?</strong> Wegen der kalten Progression: Steigt das Einkommen nur mit der Inflation, w&uuml;rde es ohne Anpassung in h&ouml;here Stufen rutschen, obwohl die Kaufkraft gleich bleibt. Seit 2023 werden die Grenzbetr&auml;ge j&auml;hrlich um zwei Drittel der Inflationsrate angehoben.</p>
  <p><strong>Gilt der Tarif auch f&uuml;r Selbst&auml;ndige?</strong> Ja, der Tarif nach &sect;&nbsp;33 EStG gilt f&uuml;r alle Einkunftsarten. Was sich unterscheidet, sind die Absetzbetr&auml;ge und Pauschalen: Selbst&auml;ndige ziehen Betriebsausgaben ab und haben keinen Verkehrsabsetzbetrag in dieser Form.</p>
  <p><strong>Zahlt man auf das 13. und 14. Gehalt den Tarif?</strong> Nein. Sonderzahlungen werden innerhalb des Jahressechstels mit festen S&auml;tzen besteuert, beginnend mit 620&nbsp;&euro; steuerfrei und dann sechs Prozent. Erst was dar&uuml;ber hinausgeht, f&auml;llt in den Tarif. Der <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner</a> zeigt beide Wege getrennt.</p>
  <p><strong>Wo pr&uuml;fe ich das Ergebnis?</strong> Mit dem Brutto-Netto-Rechner des BMF f&uuml;r Dienstnehmer und mit der Einkommensteuertabelle f&uuml;r Selbst&auml;ndige.</p>

  <h2>Weiterrechnen</h2>
  <p>Vom Bruttogehalt zum Netto: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich</a>. Die Beitr&auml;ge im Detail: <a href="https://paycheckbrief.github.io/at/sozialversicherung-2026/">Sozialversicherung 2026</a>. Der Vergleich mit Deutschland: <a href="https://paycheckbrief.github.io/de/nettolohn-rechner/">Nettolohn-Rechner Deutschland</a>.</p>
"""


def build_sources():
    return f"""<section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Tarifstufen 2026 mit Grenzbetr&auml;gen, dem amtlichen Rechenbeispiel und den Werten f&uuml;r 2025: <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/tarifstufen.html" rel="nofollow noopener" target="_blank">USP, Tarifstufen</a>, Stand 1.&nbsp;J&auml;nner 2026. Dieselben Stufen und die Anpassung um zwei Drittel der Inflationsrate: <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/steuertarif-steuerabsetzbetraege/steuertarif-steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">BMF, Steuertarif</a>. Absetzbetr&auml;ge 2026, darunter der Verkehrsabsetzbetrag und der nur in der Veranlagung zu ber&uuml;cksichtigende Zuschlag: <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">USP, Steuerabsetzbetr&auml;ge</a>. Beitragss&auml;tze und H&ouml;chstbeitragsgrundlage: <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte in der Sozialversicherung 2026</a>. Rechtsgrundlage des Tarifs: &sect;&nbsp;33 EStG 1988. Der deutsche Grundfreibetrag 2026 von {euro(12348)}: <a href="https://www.bundesfinanzministerium.de/Content/DE/Standardartikel/Themen/Steuern/das-aendert-sich-2026.html" rel="nofollow noopener" target="_blank">BMF Deutschland, Die wichtigsten steuerlichen &Auml;nderungen 2026</a>. Alle Seiten gelesen am {UPDATED}; die Rechenwege sind gegen das amtliche Beispiel und den <a href="https://www.bmf.gv.at/brutto-netto-rechner" rel="nofollow noopener" target="_blank">Brutto-Netto-Rechner des BMF</a> f&uuml;r 2026 gepr&uuml;ft.</p>
    <p class="reviewed">Gepr&uuml;ft im Dezember 2026. Alle Betr&auml;ge gelten f&uuml;r das Kalenderjahr 2026. Der Tarif wird auf das zu versteuernde Einkommen angewendet, nicht auf das Bruttogehalt; die Beispiele nennen deshalb immer, welche Gr&ouml;&szlig;e gemeint ist. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
</section>

"""


DESCRIPTION_OLD = "Die sieben Tarifstufen 2026 von 0 bis 55 Prozent mit Grenzbeträgen und Rechner."
DESCRIPTION_NEW = "Einkommensteuertarif Österreich 2026: sieben Stufen von 0 bis 55 %, das amtliche Beispiel mit 40.000 € und was die Anpassung gegenüber 2025 bringt."


def fix_head(head):
    head = head.replace(DESCRIPTION_OLD, DESCRIPTION_NEW)
    return head


def main():
    path = os.path.join(ROOT, PAGE)
    page = io.open(path, encoding="utf-8").read()
    if MAIN_OPEN not in page or ONWARD not in page:
        raise SystemExit("page markers not found in " + PAGE)
    head, rest = page.split(MAIN_OPEN, 1)
    _, tail = rest.split(ONWARD, 1)
    head = fix_head(head)
    new = (
        head
        + MAIN_OPEN
        + '\n<section class="page">\n  <div class="wrap">\n'
        + build_main()
        + "  </div>\n</section>\n"
        + build_sources()
        + ONWARD
        + tail
    )
    if new == page:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
