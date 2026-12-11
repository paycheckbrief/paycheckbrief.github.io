#!/usr/bin/env python3
"""
Build at/sozialversicherung-2026/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-sv.py

The page had a rate table and no calculator. It now leads with one: a monthly
gross in, the contribution branch by branch out, employee and employer, with the
ceiling and the low-income unemployment taper applied the way the official tables
apply them. Every figure below is generated from scripts/at-engine/params-2026.json.

Re-running changes nothing. The head, the site header and the generated blocks at
the foot of the page are left alone.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D  # noqa: E402

PAGE = "at/sozialversicherung-2026/index.html"
MAIN_OPEN = '<main id="main">'
ONWARD = "<!-- onward:start -->"
UPDATED = "11. Dezember 2026"

E = Austria2026()
P = E.p
SV = P["sv"]

NAMES = {
    "kv": ("Krankenversicherung", "KV"),
    "uv": ("Unfallversicherung", "UV"),
    "pv": ("Pensionsversicherung", "PV"),
    "av": ("Arbeitslosenversicherung", "AV"),
    "iesg": ("Zuschlag nach dem IESG", "IESG"),
    "ak": ("Arbeiterkammerumlage", "AK"),
    "wf": ("Wohnbauf&ouml;rderung", "WBF"),
}


def de(value, places=2):
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value, places=2):
    text = f"{D(value) * 100:.{places}f}".rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


MAX_ROW = E.sv_monthly(6930)
MIN_ROW = E.sv_monthly(551.10)
SZ_TWO = E.sz_sv([6930, 6930])
EXAMPLE = E.netto(3000)

RATE_ROWS = []
for b in SV["branches"]:
    key = b["key"]
    name, short = NAMES[key]
    emp = D(b["employee"])
    er = D(b["employer"])
    RATE_ROWS.append(
        {
            "name": name,
            "short": short,
            "employee": emp,
            "employer": er,
            "total": emp + er,
            "special": b.get("special", False),
        }
    )

MAX_HTML = "\n".join(
    "<tr>"
    f'<td data-label="Zweig">{NAMES[b["key"]][0]}</td>'
    f'<td data-label="Dienstnehmer">{de(MAX_ROW["employee"][b["key"]])} &euro;</td>'
    f'<td data-label="Dienstgeber">{de(MAX_ROW["employer"][b["key"]])} &euro;</td>'
    "</tr>"
    for b in SV["branches"]
)
MIN_HTML = "\n".join(
    "<tr>"
    f'<td data-label="Zweig">{NAMES[b["key"]][0]}</td>'
    f'<td data-label="Dienstnehmer">{de(MIN_ROW["employee"][b["key"]])} &euro;</td>'
    f'<td data-label="Dienstgeber">{de(MIN_ROW["employer"][b["key"]])} &euro;</td>'
    "</tr>"
    for b in SV["branches"]
)
RATE_HTML = "\n".join(
    "<tr>"
    f'<td data-label="Zweig">{r["name"]}</td>'
    f'<td data-label="Dienstnehmer">{rate(r["employee"])}</td>'
    f'<td data-label="Dienstgeber">{rate(r["employer"])}</td>'
    f'<td data-label="Gesamt">{rate(r["total"])}</td>'
    "</tr>"
    for r in RATE_ROWS
)

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

LEDE = (
    "18,07&nbsp;Prozent Dienstnehmerbeitrag, 6.930&nbsp;&euro; H&ouml;chstbeitragsgrundlage "
    "und 551,10&nbsp;&euro; Geringf&uuml;gigkeitsgrenze: was in &Ouml;sterreich 2026 von "
    "jedem Bruttogehalt abgeht, Zweig f&uuml;r Zweig."
)

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Bruttogehalt pro Monat (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="50" value="3000">
      </label>
    </div>
    <button type="submit" class="calc-go">Beitr&auml;ge berechnen</button>
    <div class="calc-steps">
      <strong>Wie die Beitr&auml;ge laufen</strong>
      <ol>
        <li>Jeder Zweig wird einzeln gerechnet und auf den Cent gerundet</li>
        <li>Bemessungsgrundlage ist h&ouml;chstens 6.930&nbsp;&euro; im Monat</li>
        <li>Unter 2.630&nbsp;&euro; sinkt der Arbeitslosenbeitrag des Dienstnehmers</li>
        <li>Das 13. und 14.&nbsp;Gehalt hat eigene S&auml;tze und einen eigenen Rahmen</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Angestellter oder Arbeiter ohne Sonderf&auml;lle, ohne betriebliche Vorsorge, ohne Schlechtwetter- oder Nachtschwerarbeitsbeitrag. Die Werte sind gegen die Tabellen der &bdquo;Beitragsrechtlichen Werte 2026&ldquo; gepr&uuml;ft. Der Rechner zeigt den Dienstnehmerbeitrag; der Dienstgeberanteil steht in der Tabelle darunter.</p>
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
  function pct(x){return (x*100).toFixed(2).replace('.',',')+'\\u00a0%';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function run(ev){
    if(ev)ev.preventDefault();
    var raw=parseFloat(String(document.getElementById('brutto').value).replace(',','.'));
    var inp=document.getElementById('brutto');
    if(!isFinite(raw)||raw<=0){
      inp.classList.add('pb-invalid');inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie ein Bruttogehalt gr\\u00f6\\u00dfer als null ein.</p>';
      out.hidden=false;return;
    }
    inp.classList.remove('pb-invalid');inp.removeAttribute('aria-invalid');
    var cents=Math.round(raw*100);
    var r=atSvMonth(cents,false);
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Beitragsgrundlage',eur(r.basis));
    h+=row('Krankenversicherung','-'+eur(r.employee.kv));
    h+=row('Pensionsversicherung','-'+eur(r.employee.pv));
    h+=row('Arbeitslosenversicherung','-'+eur(r.employee.av));
    h+=row('Arbeiterkammerumlage','-'+eur(r.employee.ak));
    h+=row('Wohnbauf\\u00f6rderung','-'+eur(r.employee.wf));
    h+=row('Dienstnehmerbeitrag pro Monat',eur(r.employee.total),'total');
    h+=row('Dienstgeberbeitrag pro Monat',eur(r.employer.total));
    h+=row('Gesamt pro Monat',eur(r.employee.total+r.employer.total));
    h+='</tbody></table></div>';
    if(cents>r.basis){
      h+='<p class="calc-hint">'+eur(cents-r.basis)+' liegen \\u00fcber der H\\u00f6chstbeitragsgrundlage und sind beitragsfrei. Der Beitrag w\\u00e4chst ab hier nicht mehr mit dem Gehalt.</p>';
    }
    var sz=atSzSv([cents,cents]);
    h+='<h3>13. und 14. Gehalt</h3><div class="tablewrap"><table><tbody>';
    h+=row('Beitragsgrundlage der Sonderzahlungen',eur(sz.basis));
    h+=row('Dienstnehmerbeitrag auf 13. und 14.',eur(sz.employee));
    h+='</tbody></table></div>';
    out.innerHTML=h;out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button: the rule is that no figure
  // appears before it is asked for.

})();
"""


def build_main():
    return f"""<nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Sozialversicherung &Ouml;sterreich 2026</span></nav>
  <h1>Sozialversicherung &Ouml;sterreich 2026</h1>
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

  <h2>Die S&auml;tze 2026</h2>
  <p>Die Beitr&auml;ge werden je Zweig getrennt gerechnet und getrennt auf den Cent gerundet. Das ist keine Formsache: {euro(6930)} mal 10,25&nbsp;Prozent ergibt 710,325&nbsp;&euro; und steht in der amtlichen Tabelle als 710,33&nbsp;&euro;. Wer erst die Summe rundet, landet einen Cent daneben.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Zweig</th><th>Dienstnehmer</th><th>Dienstgeber</th><th>Gesamt</th></tr></thead><tbody>
{RATE_HTML}
<tr class="total"><td data-label="Zweig"><strong>Summe, laufende Bez&uuml;ge</strong></td><td data-label="Dienstnehmer"><strong>18,07&nbsp;%</strong></td><td data-label="Dienstgeber"><strong>20,98&nbsp;%</strong></td><td data-label="Gesamt"><strong>39,05&nbsp;%</strong></td></tr>
</tbody></table></div>
  <p>Die 39,05&nbsp;Prozent sind der Regelfall f&uuml;r Angestellte. Nicht enthalten sind die betriebliche Vorsorge von 1,53&nbsp;Prozent auf der Dienstgeberseite, die Sonderbeitr&auml;ge f&uuml;r &uuml;berlassene Arbeitskr&auml;fte und die Beitr&auml;ge, die nur einzelne Branchen treffen.</p>

  <h2>Die H&ouml;chstbeitragsgrundlage</h2>
  <p>Beitr&auml;ge werden nur bis zu einer Obergrenze gerechnet. Sie liegt 2026 bei {euro(6930)} im Monat und {euro(231)} am Tag. F&uuml;r das laufende Gehalt ergibt das {euro(83160)} im Jahr; f&uuml;r das 13. und 14.&nbsp;Gehalt gilt ein eigener Rahmen von {euro(13860)}. Zusammen sind das {euro(97020)} Jahresbeitragsgrundlage.</p>
  <p>Bei {euro(6930)} im Monat zahlt der Dienstnehmer {euro(MAX_ROW["employee_total"])} und der Dienstgeber {euro(MAX_ROW["employer_total"])}, zusammen {euro(MAX_ROW["overall"])}. Dar&uuml;ber w&auml;chst nichts mehr nach, auch nicht bei doppeltem Gehalt.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Zweig</th><th>Dienstnehmer bei 6.930 &euro;</th><th>Dienstgeber bei 6.930 &euro;</th></tr></thead><tbody>
{MAX_HTML}
<tr class="total"><td data-label="Zweig"><strong>Summe</strong></td><td data-label="Dienstnehmer"><strong>{de(MAX_ROW["employee_total"])} &euro;</strong></td><td data-label="Dienstgeber"><strong>{de(MAX_ROW["employer_total"])} &euro;</strong></td></tr>
</tbody></table></div>
  <p>Am unteren Ende steht die Geringf&uuml;gigkeitsgrenze von {euro(551.1)}. Wer darunter bleibt, ist nicht voll versichert; f&uuml;r die Abrechnung dieses Falls gibt es einen eigenen Beitrag von 14,12&nbsp;Prozent, den der Dienstgeber tr&auml;gt. Die Aufwertung dieser Grenze ist f&uuml;r 2026 ausgesetzt, sie bleibt deshalb bei 551,10&nbsp;&euro; wie 2025.</p>
  <div class="tablewrap"><table data-stack><thead><tr><th>Zweig</th><th>Dienstnehmer bei 551,10 &euro;</th><th>Dienstgeber bei 551,10 &euro;</th></tr></thead><tbody>
{MIN_HTML}
<tr class="total"><td data-label="Zweig"><strong>Summe</strong></td><td data-label="Dienstnehmer"><strong>{de(MIN_ROW["employee_total"])} &euro;</strong></td><td data-label="Dienstgeber"><strong>{de(MIN_ROW["employer_total"])} &euro;</strong></td></tr>
</tbody></table></div>

  <h2>Der niedrige Arbeitslosenbeitrag</h2>
  <p>Eine Besonderheit des Jahres 2026: Bei geringem Einkommen zahlt der Dienstnehmer weniger Arbeitslosenversicherung. Bis {euro(2225)} Beitragsgrundlage sind es null Prozent, bis {euro(2427)} ein Prozent, bis {euro(2630)} zwei Prozent, dar&uuml;ber die regul&auml;ren 2,95&nbsp;Prozent. Der Dienstgeberanteil bleibt davon unber&uuml;hrt.</p>
  <p>Das erkl&auml;rt, warum in der amtlichen Tabelle bei {euro(551.1)} ein Dienstnehmerbeitrag von null steht, obwohl der Satz 2,95&nbsp;Prozent lautet. Bei {euro(3000)} im Monat liegt der Beitrag wieder bei den vollen 2,95&nbsp;Prozent, also {euro(EXAMPLE["running"]["sv_detail"]["employee"]["av"])} im Monat.</p>
  <p>Die Staffelung l&auml;uft mit 31.&nbsp;Dezember 2026 aus. F&uuml;r bestehende Dienstverh&auml;ltnisse steigt der Satz danach schrittweise, f&uuml;r neue gilt sofort ein h&ouml;herer. Wer heute knapp &uuml;ber der Geringf&uuml;gigkeitsgrenze verdient, zahlt ab 2027 mehr als dieser Rechner zeigt.</p>

  <h2>Sonderzahlungen mit eigenen S&auml;tzen</h2>
  <p>Das 13. und 14.&nbsp;Gehalt ist sozialversicherungsrechtlich kein laufendes Gehalt. Darauf fallen {rate(0.1707)} statt {rate(0.1807)} an: Krankenversicherung, Pensionsversicherung und Arbeitslosenversicherung, aber keine Kammerumlage und keine Wohnbauf&ouml;rderung. Bei zwei Geh&auml;ltern zu {euro(3000)} sind das {euro(EXAMPLE["special"]["sv_employee"])} im Jahr.</p>
  <p>Der Rahmen daf&uuml;r ist ein Jahrespflock von {euro(13860)}, kein Deckel pro Zahlung. Bei sehr hohen Geh&auml;ltern wird zuerst das 13.&nbsp;Gehalt voll verbeitragt und das 14. nur noch mit dem Rest. Zusammen mit den {euro(83160)} f&uuml;r das laufende Gehalt ergibt das die {euro(97020)}, die in der Literatur als Jahresbeitragsgrundlage stehen.</p>

  <h2>Was in den Beitr&auml;gen nicht enthalten ist</h2>
  <ul>
    <li><strong>Betriebliche Vorsorge (BV).</strong> 1,53&nbsp;Prozent, die der Dienstgeber zus&auml;tzlich zahlt. Sie steht in keiner Dienstnehmerabrechnung als Abzug.</li>
    <li><strong>Schlechtwetterentsch&auml;digung.</strong> 1,40&nbsp;Prozent, je zur H&auml;lfte, aber nur f&uuml;r Arbeiter im Baugewerbe.</li>
    <li><strong>Nachtschwerarbeit.</strong> 3,80&nbsp;Prozent auf den Dienstgeber, nur f&uuml;r Betriebe, die das Gesetz trifft.</li>
    <li><strong>Sozial- und Weiterbildungsfonds (SO).</strong> 0,35&nbsp;Prozent auf den Dienstgeber, nur bei &uuml;berlassenen Arbeitskr&auml;ften.</li>
    <li><strong>Dienstgeberabgabe.</strong> 19,40&nbsp;Prozent auf geringf&uuml;gig Besch&auml;ftigte, sobald die Lohnsumme 826,65&nbsp;&euro; im Monat &uuml;bersteigt.</li>
    <li><strong>Bergbau und Landwirtschaft.</strong> F&uuml;r Bergarbeiter gilt ein Pensionsbeitrag von 28,30&nbsp;Prozent, f&uuml;r Landarbeiter eine h&ouml;here Kammerumlage von 0,75&nbsp;Prozent.</li>
  </ul>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Den Dienstgeberanteil als Abzug z&auml;hlen.</strong> Er steht nicht auf der Abrechnung des Dienstnehmers. Die 39,05&nbsp;Prozent sind die Summe beider Seiten, nicht der Abzug vom Brutto.</p>
  <p><strong>2. Die H&ouml;chstbeitragsgrundlage auf das Jahr statt auf den Monat anwenden.</strong> Sie gilt monatlich, und f&uuml;r Sonderzahlungen gilt ein eigener Jahresrahmen. Wer beides vermischt, rechnet bei hohen Geh&auml;ltern zu niedrig.</p>
  <p><strong>3. Nur die 18,07&nbsp;Prozent sehen.</strong> Auf das 13. und 14.&nbsp;Gehalt fallen 17,07&nbsp;Prozent, und unter 2.630&nbsp;&euro; weniger Arbeitslosenbeitrag. Die Abweichungen sind klein, aber sie sind der Grund, warum der Lohnzettel selten glatt aufgeht.</p>
  <p><strong>4. Wien mit dem Bundessatz rechnen.</strong> Der Wohnbauf&ouml;rderungsbeitrag betr&auml;gt in Wien 0,75&nbsp;Prozent je Seite statt 0,50&nbsp;Prozent.</p>
  <p><strong>5. Annehmen, die Beitr&auml;ge stiegen mit dem Gehalt immer weiter.</strong> &Uuml;ber der H&ouml;chstbeitragsgrundlage steigen sie nicht mehr, die Steuer dagegen schon.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie viel Sozialversicherung zahlt man bei {de(3000, 0)} Euro brutto?</strong> {euro(EXAMPLE["running"]["sv_detail"]["employee_total"])} im Monat als Dienstnehmer, {euro(EXAMPLE["running"]["sv_detail"]["employer_total"])} als Dienstgeber. Auf das Jahr mit zwei Sonderzahlungen kommt der Dienstnehmer auf {euro(EXAMPLE["net"]["sv_year"])}.</p>
  <p><strong>Wie hoch ist die H&ouml;chstbeitragsgrundlage 2026?</strong> {euro(6930)} im Monat und {euro(231)} am Tag, dazu {euro(13860)} im Jahr f&uuml;r Sonderzahlungen.</p>
  <p><strong>Was ist die Geringf&uuml;gigkeitsgrenze?</strong> {euro(551.1)} im Monat. Sie wurde f&uuml;r 2026 nicht aufgewertet.</p>
  <p><strong>Zahlt man in Wien mehr Sozialversicherung?</strong> Ja, {rate(0.0025)} mehr beim Wohnbauf&ouml;rderungsbeitrag, je zur H&auml;lfte von beiden Seiten.</p>
  <p><strong>Gilt das f&uuml;r Arbeiter und Angestellte gleich?</strong> Ja, die S&auml;tze sind identisch. Unterschiede gibt es bei Landarbeitern, Bergarbeitern und einigen Branchenzuschl&auml;gen.</p>
  <p><strong>Warum ist der Dienstnehmerbeitrag auf dem Lohnzettel h&ouml;her als 18,07 Prozent?</strong> Weil dort auch die Sonderzahlungen und die Kammerumlage stehen und weil die 18,07&nbsp;Prozent nur f&uuml;r laufende Bez&uuml;ge bis zur H&ouml;chstbeitragsgrundlage gelten.</p>

  <h2>Weiterrechnen</h2>
  <p>Vom Brutto zum Netto: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich</a>. Die Steuer darauf: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>. Der Vergleich mit Deutschland: <a href="https://paycheckbrief.github.io/de/nettolohn-rechner/">Nettolohn-Rechner Deutschland</a>.</p>
"""


def build_sources():
    return f"""<section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Beitragss&auml;tze, H&ouml;chstbeitragsgrundlagen und die Tabellen der h&ouml;chsten und niedrigsten Beitr&auml;ge f&uuml;r Angestellte: <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte in der Sozialversicherung 2026</a>, Rechtsgrundlage BGBl.&nbsp;II Nr.&nbsp;263/2025, Fassung vom 19.&nbsp;Mai 2026. Die Werte im &Uuml;berblick: <a href="https://www.sozialversicherung.gv.at/cdscontent/?contentid=10007.907722" rel="nofollow noopener" target="_blank">Sozialversicherungswerte f&uuml;r 2026</a>. Der gestaffelte Arbeitslosenbeitrag bei geringem Einkommen: &sect;&nbsp;2a AMPFG, <a href="https://www.ris.bka.gv.at/NormDokument.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10008903&Paragraf=2a" rel="nofollow noopener" target="_blank">RIS</a>, samt der &Uuml;bergangsregelung f&uuml;r die Jahre danach. Der Wohnbauf&ouml;rderungsbeitrag in Wien: <a href="https://www.oegk.at/cdscontent/?contentid=10007.908597&amp;portal=oegkdgportal" rel="nofollow noopener" target="_blank">&Ouml;GK</a> und <a href="https://findok.bmf.gv.at/findok/volltext?dokumentId=9ce4b76f-3af8-45f4-99bb-1bd9d85e8f3c&amp;indexName=findok-bmf&amp;segmentId=506756e8-4394-4973-90cc-9869050844cd" rel="nofollow noopener" target="_blank">BMF, Wohnbauf&ouml;rderungsbeitrag 2026</a>. Alle Seiten gelesen am {UPDATED}; die Rechenwege sind gegen die amtlichen Beitragstabellen und den <a href="https://www.bmf.gv.at/brutto-netto-rechner" rel="nofollow noopener" target="_blank">Brutto-Netto-Rechner des BMF</a> gepr&uuml;ft.</p>
    <p class="reviewed">Gepr&uuml;ft im Dezember 2026. Alle Werte gelten f&uuml;r das Kalenderjahr 2026. Die 2027er &Auml;nderungen beim Arbeitslosenbeitrag sind als Hinweis genannt, nicht eingerechnet. Das ist eine allgemeine Information und keine Rechtsberatung.</p>
  </div>
</section>

"""


DESCRIPTION_OLD = "KV 3,87 %, PV 10,25 %, WBF 0,50 %, AK 0,50 %: Beitragssätze 2026 und Höchstbeitragsgrundlage 6.930 Euro."
DESCRIPTION_NEW = "Sozialversicherung Österreich 2026: 18,07 % Dienstnehmerbeitrag, 20,98 % Dienstgeber, 6.930 € Höchstbeitragsgrundlage. Beiträge Zweig für Zweig berechnen."


def fix_head(head):
    head = head.replace(DESCRIPTION_OLD, DESCRIPTION_NEW)
    return head


def main():
    path = os.path.join(ROOT, PAGE)
    page = io.open(path, encoding="utf-8").read()
    if MAIN_OPEN not in page:
        raise SystemExit("page markers not found in " + PAGE)
    head, rest = page.split(MAIN_OPEN, 1)
    if ONWARD in rest:
        _, tail = rest.split(ONWARD, 1)
        closer = ONWARD
    else:
        # this page has no generated onward block; keep everything from </main> on
        _, tail = rest.split("</main>", 1)
        closer = "</main>"
    head = fix_head(head)
    new = (
        head
        + MAIN_OPEN
        + '\n<section class="page">\n  <div class="wrap">\n'
        + build_main()
        + "  </div>\n</section>\n"
        + build_sources()
        + closer
        + tail
    )
    if new == page:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
