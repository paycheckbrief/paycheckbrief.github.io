#!/usr/bin/env python3
"""
Create at/svs-beitraege-2026/index.html from the SVS engine.

Run from the repository root:  python3 scripts/build-at-svs.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_svs_2026 import PARAMS, monthly, D, cents  # noqa: E402

PAGE = "at/svs-beitraege-2026/index.html"
UPDATED = "11. Dezember 2026"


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


MIN = monthly(0)
MAX = monthly(10 ** 10)
MID = monthly(30000)
EX60 = monthly(60000)

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Jahresgewinn vor Beitr&auml;gen (&euro;)
        <input type="number" id="gewinn" inputmode="decimal" min="0" step="1000" value="30000">
      </label>
      <label>Versicherungszweig
        <select id="zweig">
          <option value="gsvg">Gewerbetreibende / neue Selbst&auml;ndige</option>
          <option value="fsvg">FSVG &ndash; &Auml;rzte, Apotheker, Rechtsanw&auml;lte, Ziviltechniker</option>
        </select>
      </label>
    </div>
    <button type="submit" class="calc-go">Beitr&auml;ge berechnen</button>
    <div class="calc-steps">
      <strong>Was hier passiert</strong>
      <ol>
        <li>Der Gewinn wird auf einen Monat umgelegt und zwischen Mindest- und H&ouml;chstbeitragsgrundlage begrenzt.</li>
        <li>Pension, Gesundheit und Vorsorge rechnen mit Prozenten dieser Grundlage.</li>
        <li>Die Unfallversicherung ist ein fester Betrag.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Vorl&auml;ufige Beitragsgrundlage, ohne Abschlusszahlung nach dem Steuerbescheid. Die Betr&auml;ge sind die amtlichen Werte 2026.</p>
</div>
<style>
#out td{white-space:nowrap}
</style>
"""

UI_JS = """
(function(){
  var MBG=551.10, HBG=8085.00, PV=0.1850, FSVG_PV=0.2000, KV=0.0680, SEVO=0.0153, UV=12.95;
  function cents(x){return Math.round(x*100);}
  function eur(c){var s=(c/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'), out=document.getElementById('out');
  function run(ev){
    if(ev) ev.preventDefault();
    var inp=document.getElementById('gewinn');
    var g=parseFloat(String(inp.value).replace(',','.'));
    if(!isFinite(g)||g<0){
      inp.classList.add('pb-invalid'); inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie einen Jahresgewinn ein.</p>';
      out.hidden=false; return;
    }
    inp.classList.remove('pb-invalid'); inp.removeAttribute('aria-invalid');
    var fsvg=document.getElementById('zweig').value==='fsvg';
    var base=Math.min(Math.max(g/12,MBG),HBG);
    var pv=cents(base*(fsvg?FSVG_PV:PV)), kv=cents(base*KV), sevo=cents(base*SEVO), uv=cents(UV);
    var tot=pv+kv+sevo+uv;
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Beitragsgrundlage im Monat',eur(cents(base)));
    h+=row('Pensionsversicherung ('+(fsvg?'20':'18,5')+'&nbsp;%)',eur(pv));
    h+=row('Krankenversicherung (6,8&nbsp;%)',eur(kv));
    h+=row('Selbst&auml;ndigenvorsorge (1,53&nbsp;%)',eur(sevo));
    h+=row('Unfallversicherung (fester Betrag)',eur(uv));
    h+=row('Beitr&auml;ge im Monat',eur(tot),'total');
    h+=row('Beitr&auml;ge im Jahr',eur(tot*12),'total');
    h+='</tbody></table></div>';
    if(g/12<MBG) h+='<p class="calc-hint">Der Gewinn liegt unter der Mindestbeitragsgrundlage von '+eur(cents(MBG))+'. Beitr&auml;ge werden trotzdem auf dieser Grundlage vorgeschrieben.</p>';
    if(g/12>HBG) h+='<p class="calc-hint">Der Gewinn liegt &uuml;ber der H&ouml;chstbeitragsgrundlage von '+eur(cents(HBG))+'. Dar&uuml;ber wachsen die Beitr&auml;ge nicht mehr mit.</p>';
    h+='<p class="calc-hint">Vorl&auml;ufige Grundlage. Nach dem Steuerbescheid rechnet die SVS nach, und die Differenz wird nachgefordert oder gutgeschrieben.</p>';
    out.innerHTML=h; out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button.
})();
"""

BODY = """
  <nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">SVS-Beitr&auml;ge</span></nav>
  <h1>SVS-Beitr&auml;ge 2026: was Selbst&auml;ndige zahlen</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{updated}</time></span>
      <span>6 Min. Lesezeit</span>
    </div>
  <p class="lede">Pension {rate(PARAMS["pv_rate"])}, Gesundheit {rate(PARAMS["kv_rate"])}, Vorsorge {rate(PARAMS["sevo_rate"])} und ein fester Unfallbeitrag: wie die SVS die Beitr&auml;ge 2026 aus dem Gewinn rechnet, warum es einen Mindestbeitrag von {euro(MIN["total"])} gibt und was in den ersten drei Jahren passiert.</p>
{CALC}
<script>
{UI}
</script>

  <h2>Die vier Posten</h2>
  <p>Selbst&auml;ndige zahlen nicht wie Angestellte einen Prozentsatz des Bruttolohns, sondern vier getrennte Posten auf eine Beitragsgrundlage, die aus dem Gewinn abgeleitet wird.</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Posten</th><th>Satz 2026</th><th>Grundlage</th></tr></thead>
    <tbody>
      <tr><td data-label="Posten">Pensionsversicherung</td><td data-label="Satz 2026">{rate(PARAMS["pv_rate"])}</td><td data-label="Grundlage">Beitragsgrundlage</td></tr>
      <tr><td data-label="Posten">Krankenversicherung</td><td data-label="Satz 2026">{rate(PARAMS["kv_rate"])}</td><td data-label="Grundlage">Beitragsgrundlage</td></tr>
      <tr><td data-label="Posten">Selbst&auml;ndigenvorsorge (SeVo)</td><td data-label="Satz 2026">{rate(PARAMS["sevo_rate"])}</td><td data-label="Grundlage">Beitragsgrundlage</td></tr>
      <tr><td data-label="Posten">Unfallversicherung</td><td data-label="Satz 2026">{euro(PARAMS["uv_monthly"])}</td><td data-label="Grundlage">fester Betrag im Monat</td></tr>
    </tbody>
  </table></div>
  <p>F&uuml;r die Berufsgruppe der FSVG &ndash; &Auml;rzte, Apotheker, Rechtsanw&auml;lte, Wirtschaftstreuh&auml;nder und Ziviltechniker &ndash; liegt der Pensionssatz bei {rate(PARAMS["fsvg_pv_rate"])} statt {rate(PARAMS["pv_rate"])}. Der Rechner hat daf&uuml;r einen eigenen Eintrag.</p>

  <h2>Die Beitragsgrundlage: zwischen {euro(PARAMS["mbg_monthly"])} und {euro(PARAMS["hbg_monthly"])}</h2>
  <p>Die Grundlage ist der Gewinn geteilt durch zw&ouml;lf, begrenzt durch zwei Grenzen. Nach unten gilt die Mindestbeitragsgrundlage von {euro(PARAMS["mbg_monthly"])} im Monat, nach oben die H&ouml;chstbeitragsgrundlage von {euro(PARAMS["hbg_monthly"])}.</p>
  <p>Daraus ergeben sich die beiden Extreme, die in den amtlichen Tabellen stehen:</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Posten</th><th>Mindestbeitrag im Monat</th><th>H&ouml;chstbeitrag im Monat</th></tr></thead>
    <tbody>
      <tr><td data-label="Posten">Pensionsversicherung</td><td data-label="Mindestbeitrag im Monat">{euro(MIN["pv"])}</td><td data-label="H&ouml;chstbeitrag im Monat">{euro(MAX["pv"])}</td></tr>
      <tr><td data-label="Posten">Krankenversicherung</td><td data-label="Mindestbeitrag im Monat">{euro(MIN["kv"])}</td><td data-label="H&ouml;chstbeitrag im Monat">{euro(MAX["kv"])}</td></tr>
      <tr><td data-label="Posten">Selbst&auml;ndigenvorsorge</td><td data-label="Mindestbeitrag im Monat">{euro(MIN["sevo"])}</td><td data-label="H&ouml;chstbeitrag im Monat">{euro(MAX["sevo"])}</td></tr>
      <tr><td data-label="Posten">Unfallversicherung</td><td data-label="Mindestbeitrag im Monat">{euro(MIN["uv"])}</td><td data-label="H&ouml;chstbeitrag im Monat">{euro(MAX["uv"])}</td></tr>
      <tr><td data-label="Posten">Zusammen</td><td data-label="Mindestbeitrag im Monat">{euro(MIN["total"])}</td><td data-label="H&ouml;chstbeitrag im Monat">{euro(MAX["total"])}</td></tr>
    </tbody>
  </table></div>
  <p>Der Mindestbeitrag ist der Punkt, an dem viele Selbst&auml;ndige im ersten Jahr stolpern: Er f&auml;llt auch dann an, wenn der Gewinn bei null liegt. Wer wenig verdient, zahlt {euro(MIN["total"])} im Monat, also {euro(MIN["year"])} im Jahr, unabh&auml;ngig davon, wie das Jahr l&auml;uft.</p>

  <h2>Ein Beispiel mit {euro(30000)} Gewinn</h2>
  <p>{euro(30000)} im Jahr sind {euro(D(30000) / 12)} im Monat und liegen zwischen den beiden Grenzen. Die Beitr&auml;ge betragen dann {euro(MID["pv"])} Pension, {euro(MID["kv"])} Gesundheit, {euro(MID["sevo"])} Vorsorge und {euro(MID["uv"])} Unfall, zusammen {euro(MID["total"])} im Monat oder {euro(MID["year"])} im Jahr. Das sind {rate(D(MID["year"]) / D(30000))} des Gewinns.</p>
  <p>Bei {euro(60000)} Gewinn steigt der Beitrag auf {euro(EX60["total"])} im Monat, also {euro(EX60["year"])} im Jahr. Der Anteil am Gewinn sinkt dabei, weil die Unfallversicherung ein fester Betrag bleibt und die Grenzen erst sp&auml;ter greifen.</p>

  <h2>Die ersten drei Jahre</h2>
  <p>Wer neu gr&uuml;ndet, zahlt in den ersten drei Jahren nicht nach dem tats&auml;chlichen Gewinn, sondern vorl&auml;ufig auf der Mindestbeitragsgrundlage von {euro(PARAMS["mbg_monthly"])}. Erst wenn der Steuerbescheid vorliegt, rechnet die SVS nach. F&uuml;r 2026 gilt dabei ein Aktualisierungsfaktor von 1,181 auf das Einkommen aus 2023.</p>
  <p>Das hat zwei Folgen, die man kennen sollte: In den ersten Jahren ist der Beitrag niedriger als der endg&uuml;ltige, und die Nachzahlung kommt sp&auml;ter und auf einmal. Wer in dieser Zeit R&uuml;cklagen bildet, muss sie nicht aus dem laufenden Jahr nehmen.</p>

  <h2>Der Unfallbeitrag: eine Unstimmigkeit in den Quellen</h2>
  <p>Das SVS-Kursbuch und die amtlichen Tabellen nennen {euro(PARAMS["uv_monthly"])} im Monat, die Website der SVS an einer Stelle {euro(12.96)}. Diese Seite rechnet mit {euro(PARAMS["uv_monthly"])}, weil das Kursbuch und die Tabellen die amtlichen Werte sind. Der Unterschied betr&auml;ge zw&ouml;lf Cent im Jahr.</p>

  <h2>Was hier nicht gerechnet wird</h2>
  <p>Die Einkommensteuer auf den Gewinn steht nicht in dieser Rechnung; sie kommt auf das zu versteuernde Einkommen nach Abzug der Beitr&auml;ge. Die Beitr&auml;ge selbst sind Betriebsausgaben und senken die Steuer deshalb indirekt.</p>
  <p>Nicht enthalten sind au&szlig;erdem die freiwillige H&ouml;herversicherung, Beitr&auml;ge f&uuml;r mehrere Versicherungszweige gleichzeitig, die Kammerumlage der Wirtschaftskammer und Sonderf&auml;lle wie Nebenerwerb oder Ruhendmeldung. Wer eine GmbH betreibt, ist &uuml;ber die gewerbliche Sozialversicherung anders geregelt als ein Einzelunternehmen.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Den Mindestbeitrag vergessen.</strong> Er f&auml;llt auch bei niedrigem Gewinn an.</p>
  <p><strong>2. Den Gewinn als Beitragsgrundlage nehmen.</strong> Die Grundlage ist der Gewinn geteilt durch zw&ouml;lf, begrenzt durch Mindest- und H&ouml;chstbeitragsgrundlage.</p>
  <p><strong>3. Den FSVG-Satz &uuml;bersehen.</strong> F&uuml;r &Auml;rzte und Anw&auml;lte gilt {rate(PARAMS["fsvg_pv_rate"])} statt {rate(PARAMS["pv_rate"])}.</p>
  <p><strong>4. Die Nachzahlung in den ersten Jahren einplanen.</strong> Die vorl&auml;ufige Grundlage ist die Mindestbeitragsgrundlage, nicht das Ergebnis.</p>
  <p><strong>5. Die Beitr&auml;ge als Endbetrag lesen.</strong> Der Steuerbescheid f&uuml;hrt zu einer Nachrechnung.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie hoch sind die SVS-Beitr&auml;ge mindestens?</strong> {euro(MIN["total"])} im Monat, {euro(MIN["year"])} im Jahr, auf der Mindestbeitragsgrundlage von {euro(PARAMS["mbg_monthly"])}.</p>
  <p><strong>Und h&ouml;chstens?</strong> {euro(MAX["total"])} im Monat, {euro(MAX["year"])} im Jahr.</p>
  <p><strong>Was zahlt man bei {euro(30000)} Gewinn?</strong> {euro(MID["total"])} im Monat, {euro(MID["year"])} im Jahr.</p>
  <p><strong>Gilt der Pensionssatz auch f&uuml;r &Auml;rzte?</strong> Nein, f&uuml;r die FSVG-Berufe gilt {rate(PARAMS["fsvg_pv_rate"])}.</p>
  <p><strong>Warum zahle ich im ersten Jahr weniger?</strong> Weil die SVS vorl&auml;ufig auf der Mindestbeitragsgrundlage vorschreibt und erst nach dem Steuerbescheid nachrechnet.</p>
  <p><strong>Zahlt man den Unfallbeitrag auch bei null Gewinn?</strong> Ja, er ist ein fester Betrag und h&auml;ngt nicht vom Gewinn ab.</p>

  <h2>Weiterrechnen</h2>
  <p>Angestellte: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich 2026</a>. Die Beitr&auml;ge der Angestellten: <a href="https://paycheckbrief.github.io/at/sozialversicherung-2026/">Sozialversicherung 2026</a>. Der Tarif auf den Gewinn: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Beitragss&auml;tze, Mindest- und H&ouml;chstbeitragsgrundlagen und der feste Unfallbeitrag: SVS, <a href="https://www.svs.at/cdscontent/load?contentid=10008.763406" rel="nofollow noopener" target="_blank">Beitr&auml;ge Pensions-, Kranken- und Unfallversicherung</a> (Daten 2026), und <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte 2026</a>, Abschnitt B. Vorl&auml;ufige Berechnung in den ersten drei Jahren und Aktualisierungsfaktor: <a href="https://www.svs.at/cdscontent/?contentid=10007.816638" rel="nofollow noopener" target="_blank">SVS</a>. Alle Seiten gelesen am {updated}.</p>
    <p class="reviewed">Gepr&uuml;ft am {updated}. Die Betr&auml;ge gelten f&uuml;r Einzelunternehmer und neue Selbst&auml;ndige in der gewerblichen Sozialversicherung, ohne Nebenerwerb, ohne H&ouml;herversicherung und ohne gleichzeitige Pflichtversicherung aus einer Anstellung. Das ist eine allgemeine Information und keine Steuer- oder Sozialversicherungsberatung.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SVS-Beitr&auml;ge 2026: Mindestbeitrag und Rechner | Paycheck Brief</title>
<meta name="description" content="SVS-Beitr&auml;ge 2026 f&uuml;r Selbst&auml;ndige: Pension 18,5 Prozent, Gesundheit 6,8 Prozent, Vorsorge 1,53 Prozent, Unfall 12,95 Euro, Mindestbeitrag 160,80 Euro im Monat.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/svs-beitraege-2026/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="SVS-Beitr&auml;ge 2026: was Selbst&auml;ndige zahlen">
<meta property="og:description" content="Die vier Posten, die Mindest- und H&ouml;chstbeitragsgrundlage und die vorl&auml;ufige Berechnung in den ersten drei Jahren.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/svs-beitraege-2026/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "SVS-Beitraege 2026", "url": "https://paycheckbrief.github.io/at/svs-beitraege-2026/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Austria", "item": "https://paycheckbrief.github.io/at/"}, {"@type": "ListItem", "position": 3, "name": "SVS-Beitraege 2026", "item": "https://paycheckbrief.github.io/at/svs-beitraege-2026/"}]}</script>
</head><body>
"""


def fill(text):
    def rep(m):
        expr = m.group(1)
        if expr in ("CALC", "UI", "updated"):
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

    body = fill(BODY).replace("{CALC}", CALC).replace("{UI}", UI_JS).replace("{updated}", UPDATED)
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
