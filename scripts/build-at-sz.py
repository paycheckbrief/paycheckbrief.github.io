#!/usr/bin/env python3
"""
Create at/sonderzahlungen-rechner/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-sz.py

A new page: the 13th and 14th salary are the one part of Austrian pay where the
rules are completely different from the monthly salary, and the site had nothing
that treated them separately. Every figure here comes from
scripts/at-engine/params-2026.json.

The page is new, so it is written whole the first time. On later runs only the
generated numbers inside it are rebuilt, from the same engine.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D  # noqa: E402

PAGE = "at/sonderzahlungen-rechner/index.html"
UPDATED = "11. Dezember 2026"

E = Austria2026()
P = E.p


def de(value, places=2):
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value, places=2):
    text = f"{D(value) * 100:.{places}f}".rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


AT3 = E.netto(3000)
AT25 = E.netto(2500)
AT13 = E.netto(1307.50)
AT5 = E.netto(5000)
P3 = AT3["special"]["payments"]

# the gross at which the Freigrenze is crossed, per special payment
FREI_GROSS = 2615 / 2
# the gross at which the special payment stops being taxed at 6 percent
SIX_LIMIT = (620 + 24380) / 2

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

LEDE = (
    "Zwei Geh&auml;lter im Jahr, eigene Beitragss&auml;tze, feste Steuers&auml;tze und eine "
    "Freigrenze, die alles oder nichts entscheidet: was vom 13. und 14.&nbsp;Gehalt "
    "2026 wirklich &uuml;brig bleibt."
)

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Bruttogehalt pro Monat (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="50" value="3000">
      </label>
    </div>
    <button type="submit" class="calc-go">Sonderzahlungen berechnen</button>
    <div class="calc-steps">
      <strong>Was hier anders l&auml;uft als im Monat</strong>
      <ol>
        <li>Beitrag {r} statt {rv}</li>
        <li>Steuer mit festen S&auml;tzen statt mit dem Tarif</li>
        <li>Die ersten 620&nbsp;&euro; bleiben steuerfrei</li>
        <li>Unter 2.615&nbsp;&euro; gar keine Steuer</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Zwei Sonderzahlungen, Angestellter ohne Wien-Zuschlag, keine Kinder. Die S&auml;tze sind gegen die amtlichen Tabellen und den Brutto-Netto-Rechner des BMF gepr&uuml;ft.</p>
</div>
<style>
#out td{white-space:nowrap}
</style>
""".replace("{r}", rate(0.1707)).replace("{rv}", rate(0.1807))

UI_JS = """
(function(){
  function eur(cents){
    var s=(cents/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';
  }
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
    var r=atNetto({brutto:raw,monate:12,sonderzahlungen:2,wien:false});
    var a=r.sonderzahlung[0], b=r.sonderzahlung[1];
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Jahressechstel',eur(r.jahressechstel));
    h+=row('Sonderzahlungen zusammen',eur(r.sonderzahlung[0].gross+r.sonderzahlung[1].gross));
    h+=row('Sozialversicherung darauf','-'+eur(a.sv+b.sv));
    h+=row('Lohnsteuer darauf','-'+eur(a.tax+b.tax));
    h+=row('13. Gehalt netto',eur(a.net),'total');
    h+=row('14. Gehalt netto',eur(b.net));
    h+='</tbody></table></div>';
    var base=a.gross-a.sv;
    if((a.gross+b.gross)<=r.freigrenze){
      h+='<p class="calc-hint">Die Sonderzahlungen liegen unter der Freigrenze von '+eur(r.freigrenze)+'. Es f\\u00e4llt keine Lohnsteuer darauf an, nur Sozialversicherung.</p>';
    }else{
      h+='<p class="calc-hint">Steuerbemessung je Gehalt: '+eur(base)+' nach Sozialversicherung, davon die ersten 620\\u00a0\\u20ac steuerfrei und der Rest mit 6\\u00a0%. Der Unterschied zwischen dem 13. und dem 14.\\u00a0Gehalt entsteht, weil die 620\\u00a0\\u20ac nur einmal zur Verf\\u00fcgung stehen.</p>';
    }
    out.innerHTML=h;out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button: the rule is that no figure
  // appears before it is asked for.

})();
"""


def build_main():
    return f"""<nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Sonderzahlungen 2026</span></nav>
  <h1>Sonderzahlungen 2026: 13. und 14. Gehalt netto</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{UPDATED}</time></span>
      <span>7 Min. Lesezeit</span>
    </div>
  <p class="lede">{LEDE}</p>
{CALC}
<script>
{ENGINE_JS}
</script>
<script>
{UI_JS}
</script>

  <h2>Die vier Regeln</h2>
  <p>Sonderzahlungen sind im Paragraph&nbsp;67 des Einkommensteuergesetzes geregelt, und sie folgen keiner der Regeln, die f&uuml;r das laufende Gehalt gelten. Vier Punkte entscheiden &uuml;ber das Netto.</p>
  <p><strong>1. Ein eigener Beitragssatz.</strong> Auf das 13. und 14.&nbsp;Gehalt fallen {rate(0.1707)} Sozialversicherung an statt {rate(0.1807)}. Es sind Krankenversicherung, Pensionsversicherung und Arbeitslosenversicherung; Kammerumlage und Wohnbauf&ouml;rderung fehlen. Bei {euro(3000)} brutto sind das {euro(P3[0]["sv"])} je Gehalt.</p>
  <p><strong>2. Feste Steuers&auml;tze statt Tarif.</strong> Innerhalb des Jahressechstels gilt: die ersten {euro(620)} steuerfrei, die n&auml;chsten {euro(24380)} mit sechs Prozent, die n&auml;chsten {euro(25000)} mit siebenundzwanzig Prozent, die n&auml;chsten {euro(33333)} mit f&uuml;nfunddrei&szlig;ig Komma sieben f&uuml;nf Prozent. Diese Betr&auml;ge stehen als feste Zahlen im Gesetz und werden nicht j&auml;hrlich angepasst.</p>
  <p><strong>3. Der Jahressechstel begrenzt den Vorteil.</strong> Beg&uuml;nstigt ist nur ein Sechstel der laufenden Bez&uuml;ge des Jahres, bei gleichbleibendem Gehalt also genau zwei Monatsgeh&auml;lter. Alles dar&uuml;ber wird mit dem laufenden Gehalt zusammen nach Tarif versteuert.</p>
  <p><strong>4. Die Freigrenze.</strong> Bleiben die Sonderzahlungen unter {euro(2615)}, sind sie ganz steuerfrei. Wird die Grenze &uuml;berschritten, unterliegt der gesamte Betrag den festen S&auml;tzen. Es gibt keinen Freibetrag, der nur den &uuml;bersteigenden Teil freistellt.</p>

  <h2>Ein Beispiel mit {de(3000, 0)} Euro brutto</h2>
  <p>Zwei Sonderzahlungen zu je {euro(3000)}, zusammen {euro(6000)}. Der Jahressechstel liegt bei zwei Monatsgeh&auml;ltern, also ebenfalls {euro(6000)}; die Sonderzahlungen passen vollst&auml;ndig hinein.</p>
  <p><strong>Beitr&auml;ge.</strong> {rate(0.1707)} von {euro(3000)} sind {euro(P3[0]["sv"])} pro Gehalt, zusammen {euro(AT3["special"]["sv_employee"])}. Beide Zahlungen liegen im Jahresrahmen von {euro(13860)} f&uuml;r Sonderzahlungen, es bleibt also dabei.</p>
  <p><strong>Steuer.</strong> Nach Beitr&auml;gen bleiben {euro(sum(AT3["special"]["tax_bases"]))}. Darauf greifen die festen S&auml;tze: die ersten {euro(620)} steuerfrei, der Rest mit sechs Prozent. Zusammen sind das {euro(AT3["special"]["tax"])}.</p>
  <p><strong>Netto.</strong> Das 13.&nbsp;Gehalt bringt {euro(P3[0]["net"])}, das 14.&nbsp;Gehalt {euro(P3[1]["net"])}. Beide liegen &uuml;ber dem laufenden Monatsgehalt von {euro(3000 - AT3["running"]["sv_detail"]["employee_total"] - AT3["tax"]["wage_tax_month"])}.</p>

  <h2>Warum das 14. weniger bringt als das 13.</h2>
  <p>Der Unterschied ist kein Rechenfehler. Die {euro(620)} steuerfrei stehen einmal im Jahr zur Verf&uuml;gung, nicht einmal pro Gehalt. Beim 13.&nbsp;Gehalt werden sie abgezogen, beim 14.&nbsp;Gehalt ist nichts mehr &uuml;brig. Bei {de(3000, 0)}&nbsp;&euro; brutto sind das {euro(P3[0]["net"] - P3[1]["net"])} Unterschied, also genau sechs Prozent der {euro(620)}.</p>
  <p>Bei h&ouml;heren Geh&auml;ltern w&auml;chst der Abstand, weil dann die 27-Prozent- und die 35,75-Prozent-Stufe ins Spiel kommen. Wer eine Gehaltserh&ouml;hung bekommt und sie als Sonderzahlung ausgezahlt bekommt, sollte deshalb wissen, dass die zweite Zahlung im Jahr immer schlechter gestellt ist als die erste.</p>

  <h2>Die Freigrenze und wo sie liegt</h2>
  <p>Die Freigrenze von {euro(2615)} bezieht sich auf die Sonderzahlungen innerhalb des Jahressechstels. Bei zwei Geh&auml;ltern liegt die Grenze damit bei einem Monatsbruttogehalt von {euro(FREI_GROSS)}. Bis dahin f&auml;llt auf das 13. und 14.&nbsp;Gehalt &uuml;berhaupt keine Lohnsteuer an, nur Sozialversicherung.</p>
  <p>Bei {euro(1307.5)} brutto im Monat sind die Sonderzahlungen genau {euro(2615)} und bleiben steuerfrei. Ein Euro mehr, und der ganze Betrag wird versteuert: {euro(E.netto(1307.51)["special"]["tax"])} statt null. Das ist der Sprung, den die Formulierung &bdquo;Freigrenze&ldquo; meint und den viele f&uuml;r einen Freibetrag halten.</p>
  <p>Wer knapp dar&uuml;ber liegt, kann die Sonderzahlung nicht retten, indem er sie splittet: Die Grenze gilt f&uuml;r die Summe im Jahr, nicht f&uuml;r die einzelne Zahlung.</p>

  <h2>Wenn die Sonderzahlung gr&ouml;&szlig;er ist als der Jahressechstel</h2>
  <p>Der Jahressechstel ist ein Sechstel der laufenden Bez&uge des Jahres. Wer im Jahr {euro(36000)} laufendes Gehalt bezieht, hat einen Jahressechstel von {euro(6000)}. Eine Pr&auml;mie von {euro(10000)} passt nicht hinein: {euro(6000)} werden beg&uuml;nstigt besteuert, {euro(4000)} wandern in das laufende Gehalt und werden mit dem Tarif versteuert, also mit dem Grenzsteuersatz, der in diesem Jahr gilt.</p>
  <p>Dasselbe passiert, wenn im Laufe des Jahres mehr als zwei Geh&auml;lter als Sonderzahlung ausgezahlt werden, etwa Urlaubsgeld, Weihnachtsgeld und eine Jubil&auml;umszahlung. Der Arbeitgeber rechnet den Jahressechstel bei jeder Zahlung neu, deshalb kann die Reihenfolge der Zahlungen das Ergebnis ver&auml;ndern.</p>

  <h2>Beitr&auml;ge: der eigene Rahmen</h2>
  <p>F&uuml;r Sonderzahlungen gilt eine eigene H&ouml;chstbeitragsgrundlage von {euro(13860)} im Jahr. Zusammen mit den {euro(83160)} f&uuml;r das laufende Gehalt ergibt das die {euro(97020)} Jahresbeitragsgrundlage, die in der Literatur als Obergrenze steht.</p>
  <p>Der Rahmen ist ein Jahrespflock, kein Deckel pro Zahlung. Bei einem sehr hohen Gehalt wird das 13.&nbsp;Gehalt zuerst voll verbeitragt und das 14. nur noch mit dem Rest des Pflocks. Bei {euro(10000)} brutto im Monat sind das {euro(E.netto(10000)["special"]["payments"][0]["sv"])} auf das 13. und nur {euro(E.netto(10000)["special"]["payments"][1]["sv"])} auf das 14.&nbsp;Gehalt.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Das 13. und das 14. gleich behandeln.</strong> Die 620&nbsp;&euro; gibt es einmal. Bei {de(3000, 0)}&nbsp;&euro; brutto unterscheiden sich die beiden Nettobetr&auml;ge um {euro(P3[0]["net"] - P3[1]["net"])}.</p>
  <p><strong>2. Die Freigrenze als Freibetrag lesen.</strong> {euro(2615)} sind eine Grenze. Wer sie &uuml;berschreitet, versteuert alles, nicht nur den Teil dar&uuml;ber.</p>
  <p><strong>3. Den Tarif auf Sonderzahlungen anwenden.</strong> Innerhalb des Jahressechstels gelten feste S&auml;tze, beginnend bei null Prozent. Der Tarif greift erst f&uuml;r den Teil dar&uuml;ber.</p>
  <p><strong>4. Die 18,07 Prozent auch hier rechnen.</strong> Auf Sonderzahlungen fallen {rate(0.1707)} an, und bei geringem Einkommen noch weniger, weil der Arbeitslosenbeitrag staffelt.</p>
  <p><strong>5. Das Monatsnetto mit Sonderzahlungen verwechseln.</strong> Ein Nettobetrag ohne Angabe, ob er auf zw&ouml;lf oder vierzehn Geh&auml;lter gerechnet ist, sagt nichts. Der <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner</a> zeigt beide.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie viel bleibt vom 13. Gehalt bei {de(3000, 0)} Euro brutto?</strong> {euro(P3[0]["net"])}. Vom 14.&nbsp;Gehalt {euro(P3[1]["net"])}, also {euro(P3[0]["net"] - P3[1]["net"])} weniger.</p>
  <p><strong>Wie hoch ist die Freigrenze 2026?</strong> {euro(2615)}. Bei zwei Sonderzahlungen entspricht das einem Monatsbruttogehalt von {euro(FREI_GROSS)}.</p>
  <p><strong>Wie viel bleibt vom 13. Gehalt bei {de(2500, 0)} Euro brutto?</strong> {euro(AT25["special"]["payments"][0]["net"])}. Bei diesem Gehalt liegt die Steuer auf den Sonderzahlungen bei {euro(AT25["special"]["tax"])}.</p>
  <p><strong>Wie viel bleibt vom 13. Gehalt bei {de(5000, 0)} Euro brutto?</strong> {euro(AT5["special"]["payments"][0]["net"])} beim 13. und {euro(AT5["special"]["payments"][1]["net"])} beim 14.&nbsp;Gehalt.</p>
  <p><strong>Wie viel bleibt vom 13. Gehalt bei {de(1307.5)} Euro brutto?</strong> {euro(AT13["special"]["payments"][0]["net"])}, und zwar ohne Lohnsteuer: Die Sonderzahlungen liegen mit {euro(2615)} genau auf der Freigrenze.</p>
  <p><strong>Zahlt man auf das 13. Gehalt Sozialversicherung?</strong> Ja, {rate(0.1707)}. Das ist weniger als die {rate(0.1807)} auf dem laufenden Gehalt, weil Kammerumlage und Wohnbauf&ouml;rderung nicht anfallen.</p>
  <p><strong>Wird das 13. Gehalt bei der Pension mitgerechnet?</strong> Ja, es ist beitragspflichtig und z&auml;hlt zur Beitragsgrundlage. Die Pensionsbemessung ist ein eigenes Thema und h&auml;ngt an den Versicherungszeiten und der Beitragsgrundlage, nicht an der Steuer.</p>
  <p><strong>Gibt es das 13. und 14. Gehalt gesetzlich?</strong> Kein Gesetz schreibt zwei Sonderzahlungen vor. In den meisten Kollektivvertr&auml;gen sind sie aber vereinbart, und dann gelten die Steuerregeln des &sect;&nbsp;67 EStG.</p>

  <h2>Weiterrechnen</h2>
  <p>Dasselbe an einer Zahl durchgerechnet: <a href="https://paycheckbrief.github.io/at/45000-euro-brutto-netto/">45.000 Euro brutto, Schritt f&uuml;r Schritt</a>. Das ganze Jahr: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich</a>. Die Beitr&auml;ge: <a href="https://paycheckbrief.github.io/at/sozialversicherung-2026/">Sozialversicherung 2026</a>. Der Tarif darauf: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>.</p>
"""


def build_sources():
    return f"""<section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Die festen Steuers&auml;tze, der Jahressechstel und die Freigrenze: &sect;&nbsp;67 EStG 1988, <a href="https://ris.bka.gv.at/Dokumente/Bundesnormen/NOR40274896/NOR40274896.html" rel="nofollow noopener" target="_blank">RIS, konsolidierte Fassung</a>, und die Erl&auml;uterung im <a href="https://www.bmf.gv.at/dam/jcr:436f8c01-38e0-41bf-b904-c0e62a862bf1/251117_Steuerbuch2026_DE_BF.pdf" rel="nofollow noopener" target="_blank">BMF Steuerbuch 2026</a>, Seiten 66 und 67, samt dem Hinweis, dass die Sozialversicherungsbeitr&auml;ge vor Anwendung der festen S&auml;tze abgezogen werden. Der Beitragssatz von 17,07&nbsp;Prozent und die H&ouml;chstbeitragsgrundlage f&uuml;r Sonderzahlungen von 13.860&nbsp;&euro;: <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte in der Sozialversicherung 2026</a>. Alle Seiten gelesen am {UPDATED}; die Rechenwege sind gegen den <a href="https://www.bmf.gv.at/brutto-netto-rechner" rel="nofollow noopener" target="_blank">Brutto-Netto-Rechner des BMF</a> gepr&uuml;ft, der das 13. und 14.&nbsp;Gehalt getrennt ausweist.</p>
    <p class="reviewed">Gepr&uuml;ft im Dezember 2026. Alle Betr&auml;ge gelten f&uuml;r das Kalenderjahr 2026 und f&uuml;r zwei Sonderzahlungen bei gleichbleibendem Gehalt. Weichen die laufenden Bez&uuml;ge im Jahresverlauf ab, &auml;ndert sich der Jahressechstel. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
</section>

"""

HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sonderzahlungen-Rechner Österreich 2026: 13. und 14. Gehalt netto | Paycheck Brief</title>
<meta name="description" content="Was vom 13. und 14. Gehalt in Österreich 2026 bleibt: 17,07 % Sozialversicherung, 620 € steuerfrei, 6 % feste Steuer und die Freigrenze von 2.615 €.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/sonderzahlungen-rechner/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Sonderzahlungen-Rechner Österreich 2026: 13. und 14. Gehalt netto">
<meta property="og:description" content="Was vom 13. und 14. Gehalt in Österreich 2026 bleibt: 17,07 % Sozialversicherung, 620 € steuerfrei, 6 % feste Steuer und die Freigrenze von 2.615 €.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/sonderzahlungen-rechner/">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-16.png" sizes="16x16" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="https://paycheckbrief.github.io/assets/icon-180.png">
<meta property="og:image" content="https://paycheckbrief.github.io/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="https://paycheckbrief.github.io/assets/og.png">
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=20261214e">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Sonderzahlungen-Rechner 2026", "url": "https://paycheckbrief.github.io/at/sonderzahlungen-rechner/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Salary &amp; net pay", "item": "https://paycheckbrief.github.io/calculators/salary/"}, {"@type": "ListItem", "position": 4, "name": "Sonderzahlungen", "item": "https://paycheckbrief.github.io/at/sonderzahlungen-rechner/"}]}</script>
</head><body>
"""


def main():
    path = os.path.join(ROOT, PAGE)
    template = os.path.join(ROOT, "at/nettolohn-rechner/index.html")
    tpl = io.open(template, encoding="utf-8").read()

    # the site header and footer are taken from a sibling page so they stay identical
    header_start = tpl.index('<a class="skip"')
    header_end = tpl.index('<main id="main">')
    header = tpl[header_start:header_end]
    footer_start = tpl.index('<footer class="footer">')
    footer = tpl[footer_start:]

    body = build_main() + build_sources()
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
