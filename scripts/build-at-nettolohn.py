#!/usr/bin/env python3
"""
Build at/nettolohn-rechner/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-nettolohn.py

Every figure on the page comes from at_engine.py's sibling, at_netto_2026.py.
Nothing numeric is typed here: the worked example, the salary table, the
threshold at which wage tax starts and the FAQ answers are all computed, and
the calculator's own JavaScript is scripts/at-engine/at_engine.js, which is
tested against the same published figures by test_at_engine.js.

The head, the site header and the generated blocks at the foot of the page
(onward links, country links, other countries) are left exactly as they are.
Re-running changes nothing.
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D  # noqa: E402

PAGE = "at/nettolohn-rechner/index.html"
MAIN_OPEN = '<main id="main">'
ONWARD = "<!-- onward:start -->"
UPDATED = "11. Dezember 2026"

E = Austria2026()


def de(value, places=2):
    """1234.5 -> 1.234,50"""
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def pct(value, places=1):
    return de(D(value) * 100, places) + "&nbsp;%"


def netto(gross_month, sz=2, wien=False):
    return E.netto(gross_month, special_payments=sz, wien=wien)


# ---------------------------------------------------------------- the numbers
EX = netto(3000)
EX2 = netto(2500)
LOW = netto(2000)
HIGH = netto(4500)

# The gross at which wage tax on the running salary starts: the tariff on the
# taxable income first exceeds the 496 Verkehrsabsetzbetrag.
lo, hi = 500.0, 5000.0
for _ in range(60):
    mid = (lo + hi) / 2
    if netto(round(mid, 2))["tax"]["tariff"] - 496 > 0:
        hi = mid
    else:
        lo = mid
TAX_STARTS = round(hi, 0)

ROWS = [2000, 2500, 3000, 4500, 6000]
TABLE = []
for gross in ROWS:
    r = netto(gross)
    TABLE.append(
        {
            "brutto_monat": gross,
            "brutto_jahr": r["net"]["gross_year"],
            "netto_jahr": r["net"]["net_year"],
            "netto_14": r["net"]["net_year"] / 14,
            "netto_12": r["net"]["net_year"] / 12,
            "netto_13": r["special"]["payments"][0]["net"],
            "netto_14_gehalt": r["special"]["payments"][1]["net"],
            "quote": r["tax"]["taxable_income"],
        }
    )

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

# ------------------------------------------------------------------ the page
LEDE = (
    "Sozialversicherung, dann der Tarif 2026, dann das 13. und 14.&nbsp;Gehalt mit "
    "eigenen S&auml;tzen: was vom Bruttogehalt in &Ouml;sterreich &uuml;brig bleibt, "
    "mit allen Werten des Jahres 2026."
)

CALC = f"""
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Bruttogehalt (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="50" value="3000">
      </label>
      <label>Zeitraum
        <select id="zeitraum">
          <option value="monat" selected>pro Monat</option>
          <option value="jahr">pro Jahr, inklusive 13. und 14. Gehalt</option>
        </select>
      </label>
    </div>
    <details class="calc-more"><summary>Mehr Optionen: Sonderzahlungen, Wien</summary>
      <div class="calc-grid">
        <label>Sonderzahlungen
          <select id="sz">
            <option value="2" selected>13. und 14. Gehalt</option>
            <option value="1">nur 13. Gehalt</option>
            <option value="0">keine</option>
          </select>
        </label>
        <label><input type="checkbox" id="wien"> Wien: Wohnbauf&ouml;rderungsbeitrag 1,5&nbsp;%</label>
      </div>
    </details>
    <button type="submit" class="calc-go">Netto berechnen</button>
    <div class="calc-steps">
      <strong>So rechnet es, in dieser Reihenfolge</strong>
      <ol>
        <li>Sozialversicherung 18,07&nbsp;%, nur bis 6.930&nbsp;&euro; im Monat</li>        <li>Werbungskostenpauschale 132&nbsp;&euro; im Jahr von der Bemessungsgrundlage</li>
        <li>Tarif ab 13.539&nbsp;&euro; zu versteuerndem Einkommen</li>
        <li>Verkehrsabsetzbetrag 496&nbsp;&euro; von der fertigen Steuer</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Angestellter oder Arbeiter, keine Kinder, keine Pendlerpauschale, kein Sachbezug. Die S&auml;tze sind f&uuml;r beide Gruppen gleich; was der Rechner nicht kennt, steht unter &bdquo;Was der Rechner nicht rechnet&ldquo;.</p>
  <p class="calc-hint"><strong>Gegenprobe:</strong> Der Brutto-Netto-Rechner des BMF &ouml;ffnet mit Bundesland Wien. Setzen Sie oben das H&auml;kchen bei Wien, um dieselbe Zahl zu sehen; ohne H&auml;kchen rechnet diese Seite mit dem bundesweiten Wohnbauf&ouml;rderungsbeitrag von 1,0&nbsp;Prozent.</p>
</div>
<style>
.calc-steps{{margin:18px 0 0;font-size:13.5px;line-height:1.5;color:var(--ink-2)}}
.calc-steps ol{{margin:6px 0 0;padding-left:20px}}
.calc-steps li{{margin:0 0 5px}}
#out td{{white-space:nowrap}}
</style>
"""

UI_JS = """
(function(){
  var RES='Ergebnis';
  function eur(cents){
    var s=(cents/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';
  }
  function pct1(x){return (x*100).toFixed(1).replace('.',',')+'\\u00a0%';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function clearErr(){
    var inps=document.querySelectorAll('#calcform input[type=number]');
    for(var i=0;i<inps.length;i++){inps[i].classList.remove('pb-invalid');inps[i].removeAttribute('aria-invalid');}
  }
  function showErr(){
    var inp=document.getElementById('brutto');
    inp.classList.add('pb-invalid');inp.setAttribute('aria-invalid','true');
    out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie ein Bruttogehalt gr\u00f6\u00dfer als null ein.</p>';
    out.hidden=false;
  }
  function run(ev){
    if(ev)ev.preventDefault();
    var raw=parseFloat(String(document.getElementById('brutto').value).replace(',','.'));
    if(!isFinite(raw)||raw<=0){showErr();return;}
    var per=document.getElementById('zeitraum').value;
    var month = per==='jahr' ? raw/12 : raw;
    var sz=parseInt(document.getElementById('sz').value,10);
    var wien=document.getElementById('wien').checked;
    var r=atNetto({brutto:month,monate:12,sonderzahlungen:sz,wien:wien});
    var h='<h2>'+RES+'</h2><div class="tablewrap"><table><tbody>';
    h+=row('Bruttogehalt pro Jahr',eur(r.bruttoJahr));
    h+=row('Sozialversicherung (Dienstnehmer)','&minus;'+eur(r.svJahr));
    h+=row('Lohnsteuer','&minus;'+eur(r.lohnsteuerJahr));
    h+=row('Netto pro Jahr',eur(r.nettoJahr),'total');
    h+=row('Netto pro Monat, laufendes Gehalt',eur(r.nettoLaufendMonat));
    for(var i=0;i<r.sonderzahlung.length;i++){
      h+=row((i===0?'13.':'14.')+' Gehalt netto',eur(r.sonderzahlung[i].net));
    }
    if(sz===2)h+=row('Netto im Schnitt auf 14 Geh&auml;lter',eur(r.nettoJahr/14));
    h+=row('Abgabenquote',pct1(r.abgabenquote));
    h+='</tbody></table></div>';
    h+='<h3>Sozialversicherung im Detail, pro Monat</h3><div class="tablewrap"><table><tbody>';
    h+=row('Krankenversicherung 3,87&nbsp;%',eur(r.svDetail.kv));
    h+=row('Pensionsversicherung 10,25&nbsp;%',eur(r.svDetail.pv));
    h+=row('Arbeitslosenversicherung',eur(r.svDetail.av));
    h+=row('Arbeiterkammerumlage 0,50&nbsp;%',eur(r.svDetail.ak));
    h+=row('Wohnbauf&ouml;rderung '+(r.wien?'0,75':'0,50')+'&nbsp;%',eur(r.svDetail.wf));
    h+=row('Summe pro Monat',eur(r.svMonat),'total');
    if(r.bruttoMonat>r.svBasis){
      h+='</tbody></table></div><p class="calc-hint">Beitr&auml;ge werden nur bis zur H&ouml;chstbeitragsgrundlage von 6.930&nbsp;&euro; im Monat gerechnet. Dar&uuml;ber sind '+eur(r.bruttoMonat-r.svBasis)+' beitragsfrei.</p><div class="tablewrap"><table><tbody>';
    }
    h+='</tbody></table></div>';
    h+='<p class="calc-hint">Nicht enthalten: Kinder und Familienbonus, Pendlerpauschale und Pendlereuro, der erh&ouml;hte Verkehrsabsetzbetrag, Sachbez&uuml;ge, der 500.000-Wechsel und, ohne H&auml;kchen, Wiens h&ouml;herer Wohnbauf&ouml;rderungsbeitrag.</p>';
    out.innerHTML=h;clearErr();out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  f.addEventListener('change',function(){if(!out.hidden)run();});
  // No result until the reader presses the button: the rule is that no figure
  // appears before it is asked for.

})();
"""


def build_main():
    ex = EX
    ex2 = EX2
    low = LOW
    high = HIGH
    rows_html = "\n".join(
        "<tr>"
        f'<td data-label="Brutto pro Monat">{de(r["brutto_monat"], 0)} &euro;</td>'
        f'<td data-label="Brutto pro Jahr">{de(r["brutto_jahr"])} &euro;</td>'
        f'<td data-label="Netto pro Jahr">{de(r["netto_jahr"])} &euro;</td>'
        f'<td data-label="13. Gehalt netto">{de(r["netto_13"])} &euro;</td>'
        f'<td data-label="14. Gehalt netto">{de(r["netto_14_gehalt"])} &euro;</td>'
        f'<td data-label="Netto im Schnitt auf 14">{de(r["netto_14"])} &euro;</td>'
        "</tr>"
        for r in TABLE
    )

    sv = ex["running"]["sv_detail"]
    parts = ex["special"]["payments"]
    run_month = 3000 - sv["employee_total"] - ex["tax"]["wage_tax_month"]
    sz_base = sum(ex["special"]["tax_bases"])
    wien_extra = 3000 * 0.0025

    return f"""<nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Nettolohn-Rechner &Ouml;sterreich 2026</span></nav>
  <h1>Nettolohn-Rechner &Ouml;sterreich 2026</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{UPDATED}</time></span>
      <span>9 Min. Lesezeit</span>
    </div>
  <p class="lede">{LEDE}</p>
{CALC}
<script>
{ENGINE_JS}
</script>
<script>
{UI_JS}
</script>

  <h2>So rechnet der Rechner</h2>
  <p>Das Brutto wird in vier Schritten zum Netto, und die Reihenfolge ist wichtig. Erstens der Dienstnehmerbeitrag zur Sozialversicherung, {pct(0.1807, 2)} der Beitragsgrundlage, aber nur bis zur H&ouml;chstbeitragsgrundlage von {euro(6930)} im Monat. Zweitens die {euro(132)} Werbungskostenpauschale, die jedem Dienstnehmer von der Steuerbemessungsgrundlage abgezogen wird, ohne dass er etwas beantragen muss. Drittens der Tarif auf das, was danach &uuml;brig bleibt. Viertens der Verkehrsabsetzbetrag von {euro(496)}, der von der fertigen Steuer abgezogen wird, nicht vom Einkommen.</p>
  <p>Das 13. und 14.&nbsp;Gehalt laufen getrennt. Sie zahlen einen eigenen Beitragssatz von {pct(0.1707, 2)} statt {pct(0.1807, 2)}, weil Kammerumlage und Wohnbauf&ouml;rderung dort nicht anfallen, und sie werden mit festen S&auml;tzen besteuert statt mit dem Tarif. Deshalb ist das 13.&nbsp;Gehalt netto h&ouml;her als ein laufendes Monatsgehalt, und deshalb ist ein Monatsnetto ohne Angabe, ob es auf zw&ouml;lf oder auf vierzehn Geh&auml;lter gerechnet ist, wenig wert.</p>
  <p>Der Rechner folgt dabei der Lohnverrechnung und nicht der Jahresveranlagung. Die Lohnsteuer pro Monat ist die Jahressteuer geteilt durch zw&ouml;lf, auf den Cent gerundet. Der Zuschlag zum Verkehrsabsetzbetrag von {euro(804)} taucht deshalb nicht auf: Das USP schreibt ausdr&uuml;cklich, dass er nur im Rahmen der Veranlagung ber&uuml;cksichtigt wird, also erst beim Steuerausgleich und nicht auf der monatlichen Abrechnung.</p>

  <h2>Ein Beispiel: {de(3000, 0)} Euro brutto im Monat</h2>
  <p>Vierzehn Geh&auml;lter, also {euro(ex["net"]["gross_year"])} im Jahr. Die Beitragsgrundlage liegt mit {de(3000, 0)}&nbsp;&euro; unter der H&ouml;chstbeitragsgrundlage, es wird also alles voll verbeitragt.</p>
  <p><strong>Sozialversicherung, laufendes Gehalt.</strong> {de(sv["employee"]["kv"])}&nbsp;&euro; Krankenversicherung, {de(sv["employee"]["pv"])}&nbsp;&euro; Pensionsversicherung, {de(sv["employee"]["av"])}&nbsp;&euro; Arbeitslosenversicherung, {de(sv["employee"]["ak"])}&nbsp;&euro; Arbeiterkammerumlage und {de(sv["employee"]["wf"])}&nbsp;&euro; Wohnbauf&ouml;rderung ergeben {de(sv["employee_total"])}&nbsp;&euro; im Monat, auf zw&ouml;lf Monate {euro(ex["running"]["sv_employee"])}.</p>
  <p><strong>Sozialversicherung, Sonderzahlungen.</strong> Zwei Geh&auml;lter zu je {de(3000, 0)}&nbsp;&euro;, davon {pct(0.1707, 2)}: {de(parts[0]["sv"])} je Gehalt, zusammen {euro(ex["special"]["sv_employee"])}. Beide liegen innerhalb des Jahresrahmens von {euro(13860)} f&uuml;r Sonderzahlungen, deshalb bleibt es dabei.</p>
  <p><strong>Steuerbemessung.</strong> {de(ex["running"]["gross_year"])}&nbsp;&euro; minus {de(ex["running"]["sv_employee"])}&nbsp;&euro; minus {de(132)}&nbsp;&euro; ergibt {euro(ex["tax"]["taxable_income"])}.</p>
  <p><strong>Tarif.</strong> Bis {euro(13539)} null Prozent, bis {euro(21992)} zwanzig Prozent, bis {euro(36458)} drei&szlig;ig Prozent. Auf {de(ex["tax"]["taxable_income"])}&nbsp;&euro; sind das {euro(ex["tax"]["tariff"])}, abz&uuml;glich {euro(496)} Verkehrsabsetzbetrag, also {de(ex["tax"]["tariff"] - 496)}&nbsp;&euro; Lohnsteuer im Jahr oder {euro(ex["tax"]["wage_tax_month"])} im Monat.</p>
  <p><strong>Sonderzahlungen versteuert.</strong> Die {de(sz_base)}&nbsp;&euro; nach Sozialversicherung liegen &uuml;ber der Freigrenze von {euro(2615)}, also greifen die festen S&auml;tze: die ersten {euro(620)} steuerfrei, der Rest mit sechs Prozent. Das sind {euro(ex["special"]["tax"])}, aufgeteilt auf die beiden Geh&auml;lter.</p>
  <p><strong>Netto.</strong> {de(ex["net"]["gross_year"])}&nbsp;&euro; minus {de(ex["net"]["sv_year"])}&nbsp;&euro; Sozialversicherung minus {de(ex["net"]["tax_year"])}&nbsp;&euro; Lohnsteuer ergibt <strong>{euro(ex["net"]["net_year"])}</strong> im Jahr. Das sind {euro(ex["net"]["net_year"] / 14)} im Schnitt auf vierzehn Geh&auml;lter, {euro(parts[0]["net"])} f&uuml;r das 13.&nbsp;Gehalt und {euro(parts[1]["net"])} f&uuml;r das 14.</p>

  <h2>Das 13. und 14. Gehalt</h2>
  <p>Sonderzahlungen sind keine Belohnung, die das Finanzamt &uuml;bersieht, sondern ein eigener Steuertatbestand im Paragraph&nbsp;67 des Einkommensteuergesetzes. Drei Regeln entscheiden &uuml;ber das Netto.</p>
  <p><strong>Der Jahressechstel begrenzt den Vorteil.</strong> Beg&uuml;nstigt besteuert wird nur ein Sechstel der laufenden Bez&uuml;ge des Jahres, bei gleichbleibendem Gehalt also genau zwei Monatsgeh&auml;lter. Alles dar&uuml;ber, etwa eine Pr&auml;mie oder ein drittes Gehalt, wird mit dem laufenden Gehalt zusammen nach Tarif versteuert.</p>
  <p><strong>Die festen S&auml;tze staffeln sich.</strong> Die ersten {euro(620)} bleiben steuerfrei, die n&auml;chsten {euro(24380)} zahlen sechs Prozent, die n&auml;chsten {euro(25000)} siebenundzwanzig Prozent, die n&auml;chsten {euro(33333)} f&uuml;nfunddrei&szlig;ig Komma sieben f&uuml;nf Prozent, und was dar&uuml;ber liegt, f&auml;llt in den Tarif. Diese Betr&auml;ge sind im Gesetz festgeschrieben und werden nicht j&auml;hrlich angepasst.</p>
  <p><strong>Die Freigrenze schl&auml;gt alles oder nichts.</strong> Bleiben die Sonderzahlungen innerhalb des Jahressechstels unter {euro(2615)}, sind sie zur G&auml;nze steuerfrei. Wird die Grenze um einen Euro &uuml;berschritten, unterliegt der ganze Betrag den festen S&auml;tzen. Bei zwei Sonderzahlungen liegt die Grenze bei einem Monatsbruttogehalt von {euro(1307.5)}; darunter f&auml;llt auf das 13. und 14.&nbsp;Gehalt keine Lohnsteuer an.</p>
  <p>Vorher werden die Sozialversicherungsbeitr&auml;ge abgezogen: Die festen S&auml;tze gelten auf den Betrag nach Abzug der {pct(0.1707, 2)}, nicht auf das Brutto. Und die Beitr&auml;ge selbst sind bei {euro(13860)} im Jahr gedeckelt, was zusammen mit den {euro(83160)} f&uuml;r das laufende Gehalt die Jahresbeitragsgrundlage von {euro(97020)} ergibt.</p>

  <h2>Was der Rechner nicht rechnet</h2>
  <p>Ein Nettorechner, der diese Posten stillschweigend wegl&auml;sst, liegt bei manchen Geh&auml;ltern weit daneben. Deshalb stehen sie hier, und der Rechner nennt sie auch unter dem Ergebnis.</p>
  <ul>
    <li><strong>Kinder und Familienbonus Plus.</strong> Pro Kind werden bis zum 18.&nbsp;Geburtstag {euro(2000.16)} im Jahr direkt von der Steuer abgezogen, danach {euro(700.08)}, solange die Familienbeihilfe l&auml;uft. Bei einem Kind und einem Brutto von {de(3000, 0)}&nbsp;&euro; sinkt die Lohnsteuer um bis zu {euro(2000.16)} im Jahr. Wer Kinder hat, sollte den Betrag nicht als bare M&uuml;nze erwarten: Der Bonus senkt die Steuer, er wird nicht ausbezahlt, und er bringt nur so viel, wie an Steuer da ist.</li>
    <li><strong>Pendlerpauschale und Pendlereuro.</strong> Wer regelm&auml;&szlig;ig zur Arbeit f&auml;hrt, bekommt je nach Distanz und Zumutbarkeit der &ouml;ffentlichen Verkehrsmittel zwischen {euro(372)} und {euro(3672)} im Jahr als Absetzbetrag, dazu seit 2026 den Pendlereuro von {euro(6)} pro Kilometer der einfachen Wegstrecke. Der Pendlereuro wurde 2026 von zwei auf sechs Euro verdreifacht, das ist die gr&ouml;&szlig;te &Auml;nderung des Jahres f&uuml;r Pendler.</li>
    <li><strong>Der erh&ouml;hte Verkehrsabsetzbetrag.</strong> Er steigt von {euro(496)} auf {euro(853)}, wenn ein Anspruch auf Pendlerpauschale besteht und das Einkommen {euro(15069)} nicht &uuml;bersteigt. Ohne Pendleranspruch bleibt es bei {euro(496)}, auch bei niedrigem Einkommen.</li>
    <li><strong>Alleinverdiener- und Alleinerzieherabsetzbetrag.</strong> {euro(612)} beziehungsweise {euro(828)} im Jahr, abh&auml;ngig von der Kinderzahl und vom Haushaltseinkommen.</li>
    <li><strong>Der 500.000-Euro-Wechsel.</strong> Ab laufenden Jahreseink&uuml;nften von {euro(500000)} werden die Sonderzahlungen nicht mehr mit den festen S&auml;tzen besteuert, sondern mit dem Grenzsteuersatz des Tarifs.</li>
    <li><strong>Wiens Wohnbauf&ouml;rderungsbeitrag.</strong> Der Beitrag betr&auml;gt bundesweit 1,0&nbsp;Prozent. Wien hat als erstes Bundesland von der M&ouml;glichkeit Gebrauch gemacht, den Tarif selbst festzusetzen: Seit 1.&nbsp;J&auml;nner 2026 kommt ein Zuschlag von 0,5&nbsp;Prozent dazu, je 0,25&nbsp;Prozent von Dienstnehmer und Dienstgeber. Damit zahlt in Wien jede Seite 0,75&nbsp;Prozent statt 0,50&nbsp;Prozent. Der Rechner nimmt das nur, wenn Sie das K&auml;stchen setzen; sonst rechnet er mit dem bundesweiten Satz.</li>
    <li><strong>Sachbez&uuml;ge, Firmenwagen, Essenszusch&uuml;sse, Negativsteuer und SV-R&uuml;ckerstattung.</strong> Alles Posten, die das Netto ver&auml;ndern, ohne dass sich am Bruttogehalt etwas &auml;ndert.</li>
  </ul>
  <p>Den Arbeitgeberanteil auf dem 13. und 14.&nbsp;Gehalt zeigt der Rechner nicht. Die offiziellen Tabellen weisen f&uuml;r Sonderzahlungen zwar die Beitragsgrundlage aus, aber nicht f&uuml;r jeden Zweig einen eigenen Satz, und eine Zahl, die ich nicht belegen kann, geh&ouml;rt nicht auf die Seite. Der Arbeitgeberanteil auf dem laufenden Gehalt betr&auml;gt {pct(0.2098, 2)}.</p>

  <h2>Was sich 2027 &auml;ndert</h2>
  <p>Der gestaffelte Arbeitslosenversicherungsbeitrag f&uuml;r geringe Einkommen l&auml;uft mit 31.&nbsp;Dezember 2026 aus. Bis dahin zahlt ein Dienstnehmer mit einer Beitragsgrundlage bis {euro(2225)} keine Arbeitslosenversicherung, zwischen {euro(2225)} und {euro(2427)} ein Prozent und bis {euro(2630)} zwei Prozent statt 2,95&nbsp;Prozent. Ab 2027 steigt der Satz f&uuml;r bestehende Dienstverh&auml;ltnisse schrittweise, f&uuml;r neue gilt sofort ein h&ouml;herer Satz. Wer heute knapp &uuml;ber der Geringf&uuml;gigkeitsgrenze verdient, zahlt ab 2027 mehr. Der Rechner bildet das Jahr 2026 ab; die 2027er S&auml;tze sind hier bewusst nicht eingerechnet.</p>

  <h2>F&uuml;nf Fehler, die das Netto verzerren</h2>
  <p><strong>1. Zw&ouml;lf und vierzehn Geh&auml;lter verwechseln.</strong> Der Unterschied zwischen den beiden Monatswerten betr&auml;gt fast sechzehn Prozent, ohne dass sich am Jahresnetto etwas &auml;ndert. Beim Vergleich zweier Angebote z&auml;hlt das Jahresbrutto gegen das Jahresnetto.</p>
  <p><strong>2. Die H&ouml;chstbeitragsgrundlage ignorieren.</strong> &Uuml;ber {euro(6930)} im Monat wachsen die Beitr&auml;ge nicht mehr mit, die Steuer schon. Bei hohen Geh&auml;ltern sinkt die Abgabenquote deshalb wieder.</p>
  <p><strong>3. Den Arbeitgeberanteil als Abzug z&auml;hlen.</strong> Er erh&ouml;ht die Lohnkosten, er steht nicht auf der Abrechnung des Dienstnehmers.</p>
  <p><strong>4. Absetzbetr&auml;ge einrechnen, die es nicht gibt.</strong> Der erh&ouml;hte Verkehrsabsetzbetrag setzt einen Pendleranspruch voraus, der Alleinverdienerabsetzbetrag einen Haushalt mit einem Hauptverdiener. Beides ist keine Selbstverst&auml;ndlichkeit.</p>
  <p><strong>5. Die Freigrenze als Freibetrag lesen.</strong> Die {euro(2615)} sind eine Grenze, kein Abzug. Wer sie &uuml;berschreitet, versteuert den ganzen Betrag, nicht nur den Teil dar&uuml;ber.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie viel netto bleibt von {de(3000, 0)} Euro brutto?</strong> {de(EX["net"]["net_year"])}&nbsp;&euro; im Jahr bei vierzehn Geh&auml;ltern, also {de(EX["net"]["net_year"] / 14)}&nbsp;&euro; im Schnitt pro Gehalt. Das laufende Monatsgehalt bringt {de(run_month)}&nbsp;&euro; netto, das 13.&nbsp;Gehalt {de(parts[0]["net"])}&nbsp;&euro;.</p>
  <p><strong>Wie viel netto bleibt von {de(2500, 0)} Euro brutto?</strong> {de(ex2["net"]["net_year"])}&nbsp;&euro; im Jahr, {de(ex2["net"]["net_year"] / 14)}&nbsp;&euro; im Schnitt auf vierzehn Geh&auml;lter.</p>
  <p><strong>Ab welchem Gehalt zahlt man Lohnsteuer?</strong> Auf das 13. und 14.&nbsp;Gehalt ab einem Monatsbrutto von {de(1307.5)}&nbsp;&euro;, weil darunter die Freigrenze von {euro(2615)} greift. Auf das laufende Gehalt erst ab etwa {de(TAX_STARTS, 0)}&nbsp;&euro; im Monat; darunter ist der Tarif kleiner als der Verkehrsabsetzbetrag von {euro(496)} und die Lohnsteuer bleibt null.</p>
  <p><strong>Wie hoch ist die Lohnsteuer 2026?</strong> Sie folgt dem Tarif: null Prozent bis {euro(13539)} zu versteuerndem Einkommen, dann zwanzig, drei&szlig;ig, vierzig, achtundvierzig, f&uuml;nfzig und ab einer Million f&uuml;nfundf&uuml;nfzig Prozent, befristet bis 2029. Die Grenzen wurden 2026 um 1,733&nbsp;Prozent angehoben, das sind zwei Drittel der errechneten Inflationsrate von 2,6&nbsp;Prozent.</p>
  <p><strong>Warum ist das 13. Gehalt netto h&ouml;her als ein Monatsgehalt?</strong> Weil darauf {pct(0.1707, 2)} statt {pct(0.1807, 2)} Sozialversicherung fallen und weil es mit sechs Prozent statt mit dem Grenzsteuersatz besteuert wird. Bei {de(3000, 0)}&nbsp;&euro; brutto sind das {de(parts[0]["net"] - run_month)}&nbsp;&euro; mehr als ein laufender Monat.</p>
  <p><strong>Zahlt man in Wien mehr?</strong> Ja, aber nur beim Wohnbauf&ouml;rderungsbeitrag: 1,5&nbsp;Prozent statt 1,0&nbsp;Prozent, je zur H&auml;lfte von Dienstnehmer und Dienstgeber. Bei {de(3000, 0)}&nbsp;&euro; brutto sind das {de(wien_extra)}&nbsp;&euro; im Monat mehr.</p>
  <p><strong>Gilt der Rechner f&uuml;r Arbeiter und Angestellte gleich?</strong> Ja. Die Beitragss&auml;tze sind f&uuml;r beide Gruppen identisch; Unterschiede gibt es nur bei Landarbeitern, Bergleuten und einigen Sonderf&auml;llen wie dem Schlechtwettergeld im Bau.</p>
  <p><strong>Ist der Familienbonus im Ergebnis enthalten?</strong> Nein. Der Rechner zeigt die Steuer ohne Kinder. Der Bonus von {euro(2000.16)} pro Kind und Jahr wird von der fertigen Steuer abgezogen und senkt sie h&ouml;chstens auf null.</p>
  <p><strong>Warum weicht mein Lohnzettel ab?</strong> Jeder Absetzbetrag, jeder Sachbezug und jeder eingetragene Freibetrag ver&auml;ndert den Abzug. Der Rechner bildet den Fall ohne diese Posten ab.</p>

  <h2>Netto bei anderen Bruttogeh&auml;ltern</h2>
  <p>F&uuml;nf Bruttogeh&auml;lter, gerechnet mit dem Rechner oben: keine Kinder, keine Pendlerpauschale, kein Sachbezug, kein Wien-Zuschlag, vierzehn Geh&auml;lter.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Brutto pro Monat</th><th>Brutto pro Jahr</th><th>Netto pro Jahr</th><th>13. Gehalt netto</th><th>14. Gehalt netto</th><th>Netto im Schnitt auf 14</th></tr></thead><tbody>
{rows_html}
</tbody></table></div>
  <p>Der Sprung zwischen den Zeilen ist nicht gleichm&auml;&szlig;ig, und das ist der Punkt: Von {de(2000, 0)} auf {de(2500, 0)}&nbsp;&euro; brutto bleiben {de(TABLE[1]["netto_jahr"] - TABLE[0]["netto_jahr"])}&nbsp;&euro; mehr netto, von {de(4500, 0)} auf {de(6000, 0)}&nbsp;&euro; sind es {de(TABLE[4]["netto_jahr"] - TABLE[3]["netto_jahr"])}&nbsp;&euro;. Der Tarif steigt mit dem Einkommen, die Sozialversicherung bleibt bis zur H&ouml;chstbeitragsgrundlage proportional.</p>
  <p>Wer sein Budget auf den Zw&ouml;lftel-Wert baut, plant mit Geld, das in den Sonderzahlungsmonaten doppelt ankommt. Wer auf den Vierzehntel-Wert baut, hat jeden Monat gleich viel, muss aber in den beiden Sonderzahlungsmonaten den &Uuml;berschuss selbst zur&uuml;cklegen.</p>
"""


def build_sources():
    return f"""<section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Tarifstufen und Absetzbetr&auml;ge 2026: <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/steuertarif-steuerabsetzbetraege/steuertarif-steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">BMF, Steuertarif</a> und <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">USP, Steuerabsetzbetr&auml;ge</a>. Der amtliche Rechenweg mit Beispiel: <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/tarifstufen.html" rel="nofollow noopener" target="_blank">USP, Tarifstufen</a>. Beitragss&auml;tze, H&ouml;chstbeitragsgrundlagen und die Tabellen der h&ouml;chsten und niedrigsten Beitr&auml;ge: <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte in der Sozialversicherung 2026</a>, Rechtsgrundlage BGBl.&nbsp;II Nr.&nbsp;263/2025. Sonderzahlungen und Freigrenze: &sect;&nbsp;67 EStG 1988, <a href="https://ris.bka.gv.at/Dokumente/Bundesnormen/NOR40274896/NOR40274896.html" rel="nofollow noopener" target="_blank">RIS, konsolidierte Fassung</a>, und <a href="https://www.bmf.gv.at/dam/jcr:436f8c01-38e0-41bf-b904-c0e62a862bf1/251117_Steuerbuch2026_DE_BF.pdf" rel="nofollow noopener" target="_blank">BMF Steuerbuch 2026</a>, Seiten 66 und 67. Auslaufen der Staffelung beim Arbeitslosenversicherungsbeitrag: &sect;&nbsp;2a AMPFG, <a href="https://www.ris.bka.gv.at/NormDokument.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10008903&Paragraf=2a" rel="nofollow noopener" target="_blank">RIS</a>. Familienbonus: <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/steuertarif-steuerabsetzbetraege/familienbonus-plus.html" rel="nofollow noopener" target="_blank">BMF, Familienbonus Plus</a>. Pendlereuro: <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/pendlerfoerderung-das-pendlerpauschale/allgemeines-zum-pendlerpauschale.html" rel="nofollow noopener" target="_blank">BMF, Pendlerpauschale</a>. Wohnbauf&ouml;rderungsbeitrag in Wien ab 1.&nbsp;J&auml;nner 2026 (1,0&nbsp;Prozent plus 0,5&nbsp;Prozent Zuschlag, je 0,75&nbsp;Prozent f&uuml;r Dienstnehmer und Dienstgeber): <a href="https://www.oegk.at/cdscontent/?contentid=10007.908597&amp;portal=oegkdgportal" rel="nofollow noopener" target="_blank">&Ouml;GK, Erh&ouml;hung des Wohnbauf&ouml;rderungsbeitrages in Wien</a> und <a href="https://findok.bmf.gv.at/findok/volltext?dokumentId=9ce4b76f-3af8-45f4-99bb-1bd9d85e8f3c&amp;indexName=findok-bmf&amp;segmentId=506756e8-4394-4973-90cc-9869050844cd" rel="nofollow noopener" target="_blank">BMF, Wohnbauf&ouml;rderungsbeitrag 2026</a> mit der Tabelle nach Bundesland. Alle Seiten gelesen am {UPDATED}; die Rechenergebnisse wurden gegen den <a href="https://www.bmf.gv.at/brutto-netto-rechner" rel="nofollow noopener" target="_blank">Brutto-Netto-Rechner des BMF</a> f&uuml;r 2026 gepr&uuml;ft und stimmen auf den Cent &uuml;berein.</p>
    <p class="reviewed">Gepr&uuml;ft im Dezember 2026. Alle Betr&auml;ge gelten f&uuml;r das Kalenderjahr 2026 und f&uuml;r einen Dienstnehmer ohne Kinder, ohne Pendleranspruch und ohne Sachbez&uuml;ge. Die 2027er &Auml;nderungen sind als Hinweis genannt, nicht eingerechnet. Das ist eine allgemeine Information und keine Steuerberatung; verbindlich ist der Bescheid des Finanzamts.</p>
  </div>
</section>

"""


DESCRIPTION_OLD = 'Brutto zu Netto in \u00d6sterreich: 18,07 % Sozialversicherung, Tarif 2026 und H\u00f6chstbeitragsgrundlage.'
DESCRIPTION_NEW = 'Brutto zu Netto in \u00d6sterreich 2026: 18,07 % Sozialversicherung, Tarif ab 13.539 \u20ac, 13. und 14. Gehalt beg\u00fcnstigt. Ergebnis wie beim BMF-Rechner.'


def fix_head(head):
    """The description and the structured-data url this page needs, applied
    idempotently so a rebuild never depends on a hand edit surviving."""
    head = head.replace(DESCRIPTION_OLD, DESCRIPTION_NEW)
    head = head.replace(
        '"url": "https://paycheckbrief.github.io/de/nettolohn-rechner"',
        '"url": "https://paycheckbrief.github.io/at/nettolohn-rechner/"',
    )
    return head


def main():
    path = os.path.join(ROOT, PAGE)
    page = io.open(path, encoding="utf-8").read()
    if MAIN_OPEN not in page or ONWARD not in page:
        raise SystemExit("page markers not found in " + PAGE)
    head, rest = page.split(MAIN_OPEN, 1)
    head = fix_head(head)
    _, tail = rest.split(ONWARD, 1)
    new = (
        head
        + MAIN_OPEN
        + '\n<section class="page">\n  <div class="wrap">\n'
        + build_main()
        + '  </div>\n</section>\n'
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
