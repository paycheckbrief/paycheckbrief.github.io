#!/usr/bin/env python3
"""
Create at/pendlerpauschale-2026/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-pendler.py

Every figure comes from scripts/at-engine. The two things the sources do not
settle are said on the page rather than smoothed over: the Pauschale amounts are
printed by the BMF without a year, and the Pendlereuro's entitlement condition
is an assumption recorded in params-2026.json.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D, cents  # noqa: E402

PAGE = "at/pendlerpauschale-2026/index.html"
UPDATED = "11. Dezember 2026"

E = Austria2026()
P = E.p["pendlerpauschale"]


def de(value, places=2):
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value, places=2):
    text = f"{D(value) * 100:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


BASE = E.netto(3000)
EX30 = E.netto(3000, pendler_km=30)
EX45 = E.netto(3000, pendler_km=45)
EX10G = E.netto(3000, pendler_km=10, pendler_gross=True)
GAIN30 = cents(D(EX30["net"]["net_year"]) - D(BASE["net"]["net_year"]))
GAIN45 = cents(D(EX45["net"]["net_year"]) - D(BASE["net"]["net_year"]))
GAIN10G = cents(D(EX10G["net"]["net_year"]) - D(BASE["net"]["net_year"]))
MARGINAL = BASE["tax"]["marginal_rate"]


def rows(bands, kind):
    out = []
    for index, (low, high, amount) in enumerate(bands):
        if high is None:
            label = "&uuml;ber %d&nbsp;km" % low
        elif index == 0:
            label = "%d bis %d&nbsp;km" % (low, high)
        else:
            label = "&uuml;ber %d bis %d&nbsp;km" % (low, high)
        out.append(
            '<tr><td data-label="Entfernung">%s</td><td data-label="Im Monat">%s</td>'
            '<td data-label="Im Jahr">%s</td></tr>' % (label, euro(amount), euro(D(amount) * 12)))
    return "".join(out)


KLEIN_ROWS = rows(P["klein"], "klein")
GROSS_ROWS = rows(P["gross"], "gross")

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Entfernung zur Arbeit, einfach (km)
        <input type="number" id="km" inputmode="decimal" min="0" step="1" value="30">
      </label>
      <label>Arbeitstage im Monat
        <input type="number" id="tage" inputmode="numeric" min="0" max="31" step="1" value="20">
      </label>
      <label>Monatsbrutto (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="50" value="3000">
      </label>
      <label>Welche Pauschale?
        <select id="variante">
          <option value="klein">klein &ndash; &ouml;ffentliche Verkehrsmittel zumutbar</option>
          <option value="gross">gro&szlig; &ndash; unzumutbar</option>
        </select>
      </label>
    </div>
    <button type="submit" class="calc-go">Ersparnis berechnen</button>
    <div class="calc-steps">
      <strong>Was hier passiert</strong>
      <ol>
        <li>Die Pauschale senkt das zu versteuernde Einkommen.</li>
        <li>Der Pendlereuro ist ein Absetzbetrag, er senkt die Steuer direkt.</li>
        <li>Die Differenz zum Netto ohne Pauschale ist die Ersparnis.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Angestellter, keine Kinder, kein Wien-Zuschlag, volle Ersparnis im Lohnsteuerabzug. Die Tage-Regel und der Firmenwagen sind im Text erkl&auml;rt.</p>
</div>
<style>
#out td{white-space:nowrap}
</style>
"""

UI_JS = """
(function(){
  function eur(c){
    var s=(c/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';
  }
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'), out=document.getElementById('out');
  function num(id){var v=parseFloat(String(document.getElementById(id).value).replace(',','.')); return isFinite(v)?v:0;}
  function run(ev){
    if(ev) ev.preventDefault();
    var km=num('km'), tage=num('tage'), brutto=num('brutto');
    var gross=document.getElementById('variante').value==='gross';
    var inp=document.getElementById('km');
    if(km<=0||brutto<=0){
      inp.classList.add('pb-invalid'); inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie eine Entfernung und ein Bruttogehalt gr&ouml;&szlig;er als null ein.</p>';
      out.hidden=false; return;
    }
    inp.classList.remove('pb-invalid'); inp.removeAttribute('aria-invalid');
    var share = tage>=11 ? 1 : (tage>=8 ? 2/3 : (tage>=4 ? 1/3 : 0));
    var full=atPendlerPauschale(km, gross);
    var pp=Math.round(full*share);
    var pe=Math.round(km*600);
    var withP=atNetto({brutto:brutto,monate:12,sonderzahlungen:2,wien:false,pendlerKm:km,pendlerGross:gross});
    var without=atNetto({brutto:brutto,monate:12,sonderzahlungen:2,wien:false});
    var gain=withP.nettoJahr-without.nettoJahr;
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Pendlerpauschale im Monat',eur(pp));
    h+=row('Pendlerpauschale im Jahr',eur(pp*12));
    h+=row('Pendlereuro im Jahr (6&nbsp;&euro; je km)','+'+eur(pe));
    h+=row('Netto im Jahr ohne Pauschale',eur(without.nettoJahr));
    h+=row('Netto im Jahr mit Pauschale',eur(withP.nettoJahr),'total');
    h+=row('Ersparnis im Jahr','+'+eur(gain),'total');
    h+=row('Ersparnis im Monat','+'+eur(Math.round(gain/12)));
    h+='</tbody></table></div>';
    if(share<1){
      h+='<p class="calc-hint">Bei '+tage+' Arbeitstagen im Monat steht nur '+Math.round(share*100)+'&nbsp;Prozent der Pauschale zu: 11 Tage und mehr f&uuml;r den vollen Betrag, 8 bis 10 f&uuml;r zwei Drittel, 4 bis 7 f&uuml;r ein Drittel.</p>';
    }
    if(full===0){
      h+='<p class="calc-hint">Bei '+km+'&nbsp;km gibt es in dieser Variante keine Pauschale: die kleine beginnt bei 20&nbsp;km, die gro&szlig;e bei 2&nbsp;km. Ohne Pauschale steht auch kein Pendlereuro zu.</p>';
    }
    h+='<p class="calc-hint">Die Ersparnis ist die Differenz zum Netto ohne Pauschale, gerechnet mit dem Tarif 2026 auf dieses Gehalt. Der Arbeitgeber zieht sie nur ab, wenn ihm die Pauschale gemeldet ist.</p>';
    out.innerHTML=h; out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button: the rule is that no figure
  // appears before it is asked for.

})();
"""

BODY = """
  <nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Pendlerpauschale</span></nav>
  <h1>Pendlerpauschale 2026: was Pendler wirklich sparen</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{updated}</time></span>
      <span>7 Min. Lesezeit</span>
    </div>
  <p class="lede">Zwei Pauschalen, ein Absetzbetrag und eine Tage-Regel: was der Arbeitsweg 2026 steuerlich bringt, warum der Pendlereuro von 2 auf 6&nbsp;Euro je Kilometer gestiegen ist und was davon auf der Abrechnung ankommt.</p>
{CALC}
<script>
{ENGINE}
</script>
<script>
{UI}
</script>

  <h2>Zwei Pauschalen, zwei Voraussetzungen</h2>
  <p>Ob die kleine oder die gro&szlig;e Pauschale zusteht, entscheidet nicht die Entfernung, sondern die Frage, ob Sie zumutbar mit &ouml;ffentlichen Verkehrsmitteln zur Arbeit kommen. Ist das der Fall, gilt die kleine Pauschale. Ist es nicht der Fall, gilt die gro&szlig;e, und die beginnt schon bei zwei Kilometern.</p>
  <p><strong>Kleine Pendlerpauschale</strong>, wenn &ouml;ffentliche Verkehrsmittel zumutbar sind:</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Entfernung</th><th>Im Monat</th><th>Im Jahr</th></tr></thead>
    <tbody>{KLEIN_ROWS}</tbody>
  </table></div>
  <p><strong>Gro&szlig;e Pendlerpauschale</strong>, wenn sie unzumutbar sind:</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Entfernung</th><th>Im Monat</th><th>Im Jahr</th></tr></thead>
    <tbody>{GROSS_ROWS}</tbody>
  </table></div>
  <p class="calc-note">Die Betr&auml;ge stehen so auf der Seite des Finanzministeriums. Sie sind dort ohne Jahresangabe abgedruckt, und nichts Offizielles sagt, dass sie sich 2026 ge&auml;ndert haben; deshalb stehen sie hier als die ver&ouml;ffentlichten Betr&auml;ge und nicht als &bdquo;die Werte 2026&ldquo;.</p>

  <h2>Der Pendlereuro: die &Auml;nderung, die 2026 wirklich Geld bringt</h2>
  <p>Der Pendlereuro ist kein Pauschale, sondern ein Absetzbetrag: {euro(P["pendlereuro"]["per_km_year"])} je Kilometer der einfachen Entfernung, und er senkt die Steuer direkt statt nur die Bemessungsgrundlage. Bis 2025 waren es {euro(P["pendlereuro"]["previous_year"])}, seit 2026 sind es {euro(P["pendlereuro"]["per_km_year"])}. Bei 30&nbsp;km sind das {euro(EX30["pendler"]["pendlereuro"])} im Jahr, bei 45&nbsp;km {euro(EX45["pendler"]["pendlereuro"])}.</p>
  <p>Das ist der Punkt, an dem die meisten Rechner im Netz veraltet sind: Sie zeigen die Pauschale richtig und den Pendlereuro mit zwei Euro. Der Unterschied ist bei 30&nbsp;km genau {euro(D(EX30["pendler"]["pendlereuro"]) - D(EX30["pendler"]["km"]) * 2)} im Jahr, und den merkt man erst, wenn die Abrechnung kommt.</p>
  <p>Der Pendlereuro h&auml;ngt an der Pauschale: Wer keine Pauschale bekommt, bekommt auch keinen Pendlereuro. Diese Bedingung steht in der amtlichen Kurzfassung nicht ausdr&uuml;cklich, sie folgt aber aus dem Aufbau der Norm; die Seite sagt es deshalb als Bedingung und nicht als Geschenk.</p>

  <h2>Die Tage-Regel: elf, acht, vier</h2>
  <p>Die Pauschale steht nicht jedem zu, der weit f&auml;hrt. Sie steht dem zu, der regelm&auml;&szlig;ig f&auml;hrt: bei mindestens {P["days"]["full"]} Arbeitstagen im Monat voll, bei {P["days"]["two_thirds"]} bis {P["days"]["full"] - 1} Tagen zu zwei Dritteln, bei {P["days"]["one_third"]} bis {P["days"]["two_thirds"] - 1} Tagen zu einem Drittel. Wer weniger als vier Tage im Monat zur Arbeit f&auml;hrt, bekommt nichts.</p>
  <p>Und ein Ausschluss, der oft &uuml;bersehen wird: Steht ein Firmenwagen zur Verf&uuml;gung, den Sie f&uuml;r den Arbeitsweg nutzen k&ouml;nnen, entf&auml;llt die Pauschale. Das gilt auch dann, wenn Sie ihn freiwillig stehen lassen.</p>
  <p>Verbindlich ist nicht diese Seite und nicht der Steuerberater, sondern der <strong>Pendlerrechner des Finanzministeriums</strong>. Er fragt die Zumutbarkeit, die Fahrzeiten und die Tage ab und gibt den Betrag aus, den das Finanzamt anerkennt. F&uuml;r den Lohnsteuerabzug melden Sie das Ergebnis dem Arbeitgeber; in der Arbeitnehmerveranlagung setzt das Finanzamt es durch.</p>

  <h2>Ein Beispiel: 30 Kilometer, {de(3000, 0)} Euro brutto</h2>
  <p>Bei &ouml;ffentlichen Verkehrsmitteln, die zumutbar sind, und 20 Arbeitstagen im Monat steht die kleine Pauschale zu: {euro(EX30["pendler"]["pauschale_month"])} im Monat, {euro(EX30["pendler"]["pauschale_year"])} im Jahr. Dazu kommt der Pendlereuro von {euro(EX30["pendler"]["pendlereuro"])}.</p>
  <p>Die Pauschale senkt das zu versteuernde Einkommen um {euro(EX30["pendler"]["pauschale_year"])}. In dieser Gehaltsklasse liegt der Grenzsteuersatz bei {rate(MARGINAL, 0)}, also spart das {euro(D(EX30["pendler"]["pauschale_year"]) * D(MARGINAL))} Steuer. Mit dem Pendlereuro sind das zusammen {euro(GAIN30)} im Jahr, also {euro(cents(D(GAIN30) / 12))} im Monat.</p>
  <p>Bei 45&nbsp;km sind es {euro(EX45["pendler"]["pauschale_month"])} im Monat und {euro(GAIN45)} Ersparnis im Jahr. Und bei 10&nbsp;km, wo die kleine Pauschale nicht greift, die gro&szlig;e aber schon: {euro(EX10G["pendler"]["pauschale_month"])} im Monat, {euro(EX10G["pendler"]["pendlereuro"])} Pendlereuro und {euro(GAIN10G)} im Jahr.</p>

  <h2>Was die Pauschale nicht ist</h2>
  <p>Sie ist kein Zuschuss vom Arbeitgeber und kein Geld, das zus&auml;tzlich &uuml;berwiesen wird. Sie ist ein Betrag, der vom steuerpflichtigen Einkommen abgezogen wird, und deshalb ist die Ersparnis kleiner als die Pauschale selbst: Sie entspricht dem Grenzsteuersatz, nicht dem Betrag. Bei einem Spitzensteuersatz von 48&nbsp;Prozent bringt dieselbe Pauschale mehr als bei 30&nbsp;Prozent, und wer wenig verdient, spart wenig.</p>
  <p>Der Pendlereuro ist anders gebaut: Er wird direkt von der Steuer abgezogen und bringt deshalb seinen vollen Betrag, unabh&auml;ngig vom Grenzsteuersatz.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Die Pauschale als Zuschuss lesen.</strong> Sie senkt die Bemessungsgrundlage; die Ersparnis ist ein Teil davon, nicht der ganze Betrag.</p>
  <p><strong>2. Den Pendlereuro mit zwei Euro rechnen.</strong> Seit 2026 sind es {euro(P["pendlereuro"]["per_km_year"])} je Kilometer. Bei 30&nbsp;km ist der Unterschied {euro(D(EX30["pendler"]["pendlereuro"]) - D(EX30["pendler"]["km"]) * 2)} im Jahr.</p>
  <p><strong>3. Die Tage-Regel &uuml;bersehen.</strong> Wer im Monat nur an sieben Tagen f&auml;hrt, bekommt ein Drittel, nicht die volle Pauschale.</p>
  <p><strong>4. Den Firmenwagen vergessen.</strong> Steht er f&uuml;r den Arbeitsweg zur Verf&uuml;gung, entf&auml;llt die Pauschale.</p>
  <p><strong>5. Die Kilometer falsch z&auml;hlen.</strong> Gez&auml;hlt wird die einfache Entfernung, nicht Hin- und R&uuml;ckweg.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie viel bringt die Pendlerpauschale bei 30 km?</strong> {euro(EX30["pendler"]["pauschale_month"])} im Monat und {euro(EX30["pendler"]["pauschale_year"])} im Jahr, dazu {euro(EX30["pendler"]["pendlereuro"])} Pendlereuro. Bei {de(3000, 0)}&nbsp;&euro; brutto sind das {euro(GAIN30)} mehr netto im Jahr.</p>
  <p><strong>Ab wie vielen Kilometern gibt es eine Pauschale?</strong> Die gro&szlig;e ab 2&nbsp;km, die kleine ab 20&nbsp;km.</p>
  <p><strong>Was ist der Unterschied zwischen Pauschale und Pendlereuro?</strong> Die Pauschale senkt das zu versteuernde Einkommen, der Pendlereuro wird direkt von der Steuer abgezogen. Die Pauschale wirkt deshalb nur mit dem Grenzsteuersatz, der Pendlereuro voll.</p>
  <p><strong>Bekomme ich beides?</strong> Ja, wenn eine Pauschale zusteht. Ohne Pauschale gibt es keinen Pendlereuro.</p>
  <p><strong>Z&auml;hlt der Arbeitsweg mit dem Rad?</strong> F&uuml;r die Pauschale z&auml;hlt die Entfernung, nicht das Verkehrsmittel. Ob &ouml;ffentliche Verkehrsmittel zumutbar sind, entscheidet &uuml;ber die Variante, nicht dar&uuml;ber, ob Sie sie benutzen.</p>
  <p><strong>Was &auml;ndert sich bei Homeoffice?</strong> Tage im Homeoffice sind keine Arbeitstage im Sinne der Tage-Regel, und sie k&uuml;rzen die Pauschale. Der Pendlerrechner fragt sie ab.</p>
  <p><strong>Muss ich das dem Arbeitgeber sagen?</strong> Ja. Der Lohnsteuerabzug ber&uuml;cksichtigt die Pauschale nur, wenn sie gemeldet ist. Sonst holen Sie sich das Geld &uuml;ber die Arbeitnehmerveranlagung zur&uuml;ck.</p>

  <h2>Weiterrechnen</h2>
  <p>Das Netto ohne Pendlerwege: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich 2026</a>. Der Tarif, mit dem die Ersparnis gerechnet wird: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>. Das 13. und 14.&nbsp;Gehalt: <a href="https://paycheckbrief.github.io/at/sonderzahlungen-rechner/">Sonderzahlungen-Rechner</a>. Eine Zahl durchgerechnet: <a href="https://paycheckbrief.github.io/at/45000-euro-brutto-netto/">45.000 Euro brutto</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Pendlerpauschale, Pendlereuro, Tage-Regel und der Hinweis auf den Pendlerrechner: Bundesministerium f&uuml;r Finanzen, <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/pendlerfoerderung-das-pendlerpauschale/allgemeines-zum-pendlerpauschale.html" rel="nofollow noopener" target="_blank">Allgemeines zum Pendlerpauschale</a>. Pendlereuro und Verkehrsabsetzbetrag 2026: <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">usp.gv.at, Steuerabsetzbetr&auml;ge</a>, und das <a href="https://www.bmf.gv.at/dam/jcr:436f8c01-38e0-41bf-b904-c0e62a862bf1/251117_Steuerbuch2026_DE_BF.pdf" rel="nofollow noopener" target="_blank">BMF Steuerbuch 2026</a>. Alle Seiten gelesen am {updated}.</p>
    <p class="reviewed">Gepr&uuml;ft am {updated}. Die Ersparnis wird mit dem Tarif 2026 auf das eingegebene Gehalt gerechnet; sie gilt f&uuml;r einen Angestellten ohne Kinder, ohne Wien-Zuschlag und ohne weitere Absetzbetr&auml;ge. Die Pauschalenbetr&auml;ge sind die auf der BMF-Seite ver&ouml;ffentlichten; die Bedingung beim Pendlereuro ist als Bedingung formuliert, weil die amtliche Kurzfassung sie nicht ausdr&uuml;cklich nennt. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pendlerpauschale 2026 &Ouml;sterreich: Betr&auml;ge, Pendlereuro, Ersparnis | Paycheck Brief</title>
<meta name="description" content="Pendlerpauschale 2026 in &Ouml;sterreich: die Betr&auml;ge f&uuml;r kleine und gro&szlig;e Pauschale, der Pendlereuro mit 6 Euro je Kilometer, die Tage-Regel und die Ersparnis im Netto.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/pendlerpauschale-2026/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Pendlerpauschale 2026: was Pendler wirklich sparen">
<meta property="og:description" content="Kleine und gro&szlig;e Pauschale, Pendlereuro mit 6 Euro je Kilometer, Tage-Regel und die Ersparnis im Netto.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/pendlerpauschale-2026/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Pendlerpauschale 2026", "url": "https://paycheckbrief.github.io/at/pendlerpauschale-2026/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Austria", "item": "https://paycheckbrief.github.io/at/"}, {"@type": "ListItem", "position": 3, "name": "Pendlerpauschale 2026", "item": "https://paycheckbrief.github.io/at/pendlerpauschale-2026/"}]}</script>
</head><body>
"""



def fill(text):
    """BODY is a plain string, so the numbers inside it are written as expressions
    like {euro(GAIN30)}. This evaluates them, leaving the template tokens for the
    substitutions that follow."""
    def rep(m):
        expr = m.group(1)
        if expr in ("CALC", "ENGINE", "UI", "KLEIN_ROWS", "GROSS_ROWS", "updated"):
            return m.group(0)
        try:
            return str(eval(expr, globals()))
        except Exception:
            return m.group(0)
    return re.sub(r"\{([^{}]+)\}", rep, text)


def main():
    path = os.path.join(ROOT, PAGE)
    tpl = io.open(os.path.join(ROOT, "at/nettolohn-rechner/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    body = fill(BODY)
    body = (body.replace("{CALC}", CALC).replace("{ENGINE}", ENGINE_JS)
                .replace("{UI}", UI_JS).replace("{KLEIN_ROWS}", KLEIN_ROWS)
                .replace("{GROSS_ROWS}", GROSS_ROWS).replace("{updated}", UPDATED))
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
