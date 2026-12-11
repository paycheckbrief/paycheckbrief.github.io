#!/usr/bin/env python3
"""
Create at/familienbonus-2026/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-familienbonus.py

Every figure comes from scripts/at-engine. The credit is capped at the tax, so
the page shows the tax before, the credit, and the tax after, and says where the
cap bites.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D, cents  # noqa: E402

PAGE = "at/familienbonus-2026/index.html"
UPDATED = "11. Dezember 2026"

E = Austria2026()
F = E.p["familienbonus"]
KM = F["kindermehrbetrag"]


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


def effect(monthly, children_under=1, children_over=0, share=1.0):
    r = E.netto(monthly)
    tax_before = cents(r["net"]["tax_year"])
    bonus = E.familienbonus(children_under, children_over, share)
    credit = min(bonus, tax_before)
    return {
        "tax_before": tax_before,
        "bonus": bonus,
        "credit": credit,
        "tax_after": cents(tax_before - credit),
        "net_before": cents(r["net"]["net_year"]),
        "net_after": cents(D(r["net"]["net_year"]) + D(credit)),
        "capped": bonus > tax_before,
    }


CASES = [(1500, effect(1500)), (2000, effect(2000)), (3000, effect(3000)),
         (4000, effect(4000)), (5000, effect(5000))]
ONE = effect(3000)
TWO = effect(3000, 2, 0)
OVER = effect(3000, 0, 1)
HALF = effect(3000, 1, 0, 0.5)

with io.open(os.path.join(ROOT, "scripts/at-engine/at_engine.js"), encoding="utf-8") as fh:
    ENGINE_JS = fh.read()

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Monatsbrutto (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="50" value="3000">
      </label>
      <label>Kinder unter 18
        <select id="unter18"><option>0</option><option selected>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option></select>
      </label>
      <label>Kinder ab 18 (mit Familienbeihilfe)
        <select id="ueber18"><option selected>0</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option></select>
      </label>
      <label>Ihr Anteil
        <select id="anteil">
          <option value="1">100&nbsp;% &ndash; ich beantrage alles</option>
          <option value="0.5">50&nbsp;% &ndash; halbe Teilung</option>
        </select>
      </label>
    </div>
    <button type="submit" class="calc-go">Was bringt der Familienbonus?</button>
    <div class="calc-steps">
      <strong>Was hier passiert</strong>
      <ol>
        <li>Der Bonus ist ein Absetzbetrag: er senkt die Steuer, nicht das Einkommen.</li>
        <li>Er ist gedeckelt: mehr als die Steuer geht nicht.</li>
        <li>Was &uuml;brig bleibt, steht netto mehr auf dem Konto.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Angestellter, keine Pendlerpauschale, kein Wien-Zuschlag. Der Bonus wird hier auf die Jahressteuer einschlie&szlig;lich der Sonderzahlungen gerechnet.</p>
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
    var brutto=num('brutto'), u=num('unter18'), o=num('ueber18');
    var share=parseFloat(document.getElementById('anteil').value);
    var inp=document.getElementById('brutto');
    if(brutto<=0){
      inp.classList.add('pb-invalid'); inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie ein Bruttogehalt gr&ouml;&szlig;er als null ein.</p>';
      out.hidden=false; return;
    }
    inp.classList.remove('pb-invalid'); inp.removeAttribute('aria-invalid');
    var r=atNetto({brutto:brutto,monate:12,sonderzahlungen:2,wien:false});
    var bonus=atFamilienbonus(u,o,share);
    var credit=Math.min(bonus,r.lohnsteuerJahr);
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Lohnsteuer im Jahr ohne Bonus',eur(r.lohnsteuerJahr));
    h+=row('Familienbonus ('+(u+o)+' Kinder)',eur(bonus));
    h+=row('Davon wirksam',eur(credit),'total');
    h+=row('Lohnsteuer im Jahr mit Bonus',eur(r.lohnsteuerJahr-credit));
    h+=row('Netto im Jahr ohne Bonus',eur(r.nettoJahr));
    h+=row('Netto im Jahr mit Bonus',eur(r.nettoJahr+credit),'total');
    h+=row('Mehr im Monat','+'+eur(Math.round(credit/12)));
    h+='</tbody></table></div>';
    if(bonus>r.lohnsteuerJahr){
      h+='<p class="calc-hint">Der Bonus ist h&ouml;her als die Steuer. Wirksam ist nur '+eur(credit)+', der Rest verf&auml;llt: der Familienbonus ist kein Zuschuss und wird nicht ausbezahlt. F&uuml;r niedrige Einkommen gibt es stattdessen den Kindermehrbetrag.</p>';
    }
    if(u+o===0){
      h+='<p class="calc-hint">Ohne Kind gibt es keinen Familienbonus. Geben Sie die Zahl der Kinder ein, f&uuml;r die Familienbeihilfe bezogen wird.</p>';
    }
    h+='<p class="calc-hint">Gerechnet auf die Jahressteuer einschlie&szlig;lich der Sonderzahlungen. Im Lohnsteuerabzug wirkt der Bonus monatlich, die Endabrechnung kommt mit der Veranlagung.</p>';
    out.innerHTML=h; out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button.
})();
"""

TABLE_ROWS = "".join(
    '<tr><td data-label="Monatsbrutto">%s</td><td data-label="Steuer ohne Bonus">%s</td>'
    '<td data-label="Bonus">%s</td><td data-label="Wirksam">%s</td><td data-label="Netto mehr im Jahr">%s</td></tr>'
    % (euro(m), euro(c["tax_before"]), euro(c["bonus"]), euro(c["credit"]), euro(c["credit"]))
    for m, c in CASES)

BODY = """
  <nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Familienbonus</span></nav>
  <h1>Familienbonus Plus 2026: was er wirklich bringt</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{updated}</time></span>
      <span>6 Min. Lesezeit</span>
    </div>
  <p class="lede">{euro(F["under18_year"])} im Jahr f&uuml;r jedes Kind unter 18, {euro(F["over18_year"])} dar&uuml;ber: was der Familienbonus 2026 von der Steuer abzieht, warum er nicht ausbezahlt wird, wie Eltern ihn aufteilen und wo die Grenze liegt.</p>
{CALC}
<script>
{ENGINE}
</script>
<script>
{UI}
</script>

  <h2>Die Betr&auml;ge: seit 2024 unver&auml;ndert</h2>
  <p>Der Familienbonus Plus betr&auml;gt {euro(F["under18_year"])} im Jahr je Kind bis 18, das sind {euro(F["under18_month"])} im Monat. F&uuml;r Kinder ab 18, f&uuml;r die noch Familienbeihilfe bezogen wird, sind es {euro(F["over18_year"])} im Jahr, also {euro(F["over18_month"])} im Monat.</p>
  <p>Neu ist 2026 nichts. Das Finanzministerium f&uuml;hrt die Betr&auml;ge unter den Jahren 2024 bis 2026, und die Kinderleistungen sind f&uuml;r 2026 und 2027 ausdr&uuml;cklich nicht indexiert, obwohl andere Grenzbetr&auml;ge im selben Jahr um 1,733&nbsp;Prozent gestiegen sind. Wer eine Erh&ouml;hung erwartet, wartet vergeblich.</p>

  <h2>Wie er wirkt: ein Absetzbetrag, kein Zuschuss</h2>
  <p>Der Familienbonus senkt die Lohnsteuer direkt, nicht das zu versteuernde Einkommen. Das ist der Unterschied zu einer Werbungskostenposition: Von {euro(F["under18_year"])} Werbungskosten bliebe bei einem Grenzsteuersatz von {rate(0.30, 0)} nur ein Drittel &uuml;brig, vom Familienbonus bleibt der ganze Betrag.</p>
  <p>Er ist aber gedeckelt: Mehr als die geschuldete Steuer geht nicht. Wer {euro(2000)} im Monat verdient, zahlt {euro(CASES[1][1]["tax_before"])} Lohnsteuer im Jahr und hat Anspruch auf {euro(F["under18_year"])}. Wirksam sind davon nur {euro(CASES[1][1]["credit"])}; der Rest verf&auml;llt. Der Familienbonus ist keine Negativsteuer und wird nicht &uuml;berwiesen.</p>

  <h2>Wer ihn bekommt</h2>
  <p>Anspruch hat, wer f&uuml;r ein Kind Familienbeihilfe bezieht. Die Altersgrenze h&auml;ngt deshalb an der Familienbeihilfe und nicht am Familienbonus selbst: Sie endet, wenn die Beihilfe endet, bei Kindern in Ausbildung etwa mit dem 24.&nbsp;Lebensjahr. F&uuml;r Kinder mit Behinderung und erh&ouml;hter Familienbeihilfe gibt es keine Altersgrenze.</p>
  <p>Der Bonus steht pro Kind einmal zur Verf&uuml;gung, nicht pro Elternteil. Er kann vollst&auml;ndig von einem Elternteil beansprucht werden oder geteilt werden.</p>

  <h2>Aufteilung zwischen den Eltern</h2>
  <p>Bei geteilter Beanspruchung bekommt jeder die H&auml;lfte, also {euro(HALF["credit"])} je Kind. Die Aufteilung ist keine Steueroptimierung im eigentlichen Sinn, sondern eine Frage, wer die Steuer zahlt: Der Bonus wirkt dort, wo Steuer anf&auml;llt. Verdient ein Elternteil wenig oder gar nichts, verf&auml;llt sein Anteil, w&auml;hrend der andere ihn nutzen k&ouml;nnte.</p>
  <p>Deshalb ist die h&auml;ufigste Konstellation in der Praxis: ein Elternteil beantragt den vollen Bonus, der andere nichts. Bei &auml;hnlichen Einkommen ist die h&auml;lftige Teilung meist die einfachere L&ouml;sung.</p>

  <h2>Was er bei welchem Gehalt bringt</h2>
  <p>Ein Kind unter 18, voller Bonus, keine weiteren Absetzbetr&auml;ge. Die Steuer ist die Jahreslohnsteuer einschlie&szlig;lich der Sonderzahlungen:</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Monatsbrutto</th><th>Steuer ohne Bonus</th><th>Bonus</th><th>Wirksam</th><th>Netto mehr im Jahr</th></tr></thead>
    <tbody>{TABLE_ROWS}</tbody>
  </table></div>
  <p class="calc-note">Bei {euro(1500)} im Monat ist die Steuer kleiner als der Bonus: wirksam sind {euro(CASES[0][1]["credit"])} von {euro(CASES[0][1]["bonus"])}. Genau dort greift der Kindermehrbetrag.</p>

  <h2>Der Kindermehrbetrag: die Alternative bei niedrigem Einkommen</h2>
  <p>Wer wenig verdient, kann den Familienbonus nicht aussch&ouml;pfen. F&uuml;r diese F&auml;lle gibt es den Kindermehrbetrag von {euro(KM["amount_per_child"])} im Jahr je Kind. Er ist an Einkommensgrenzen gebunden, die mit der Zahl der Kinder steigen: {euro(KM["income_limits"]["1"])} bei einem Kind, {euro(KM["income_limits"]["2"])} bei zwei, {euro(KM["income_limits"]["3"])} bei drei und {euro(KM["income_limits"]["4"])} bei vier.</p>
  <p>Der Kindermehrbetrag ist die einzige der beiden Leistungen, die zu einer Auszahlung f&uuml;hren kann. Der Rechner auf dieser Seite bildet ihn nicht nach; er zeigt nur, wie viel vom Familienbonus wirksam wird.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Den Bonus als Auszahlung erwarten.</strong> Er senkt die Steuer und wird nicht &uuml;berwiesen; nur der Kindermehrbetrag kann das.</p>
  <p><strong>2. Die Deckelung &uuml;bersehen.</strong> Bei niedrigem Einkommen verf&auml;llt der Rest des Bonus.</p>
  <p><strong>3. Beide Eltern beantragen den vollen Bonus.</strong> Er steht pro Kind einmal zur Verf&uuml;gung.</p>
  <p><strong>4. Eine Erh&ouml;hung f&uuml;r 2026 erwarten.</strong> Die Betr&auml;ge sind seit 2024 unver&auml;ndert und f&uuml;r 2026 und 2027 nicht indexiert.</p>
  <p><strong>5. Die Altersgrenze am 18.&nbsp;Geburtstag annehmen.</strong> Sie h&auml;ngt an der Familienbeihilfe, bei Kindern in Ausbildung also am 24.&nbsp;Lebensjahr.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie hoch ist der Familienbonus 2026?</strong> {euro(F["under18_year"])} im Jahr je Kind unter 18, {euro(F["over18_year"])} ab 18. Unver&auml;ndert seit 2024.</p>
  <p><strong>Bekomme ich den Bonus ausbezahlt?</strong> Nein. Er senkt die Steuer, h&ouml;chstens bis auf null. Eine Auszahlung gibt es nur &uuml;ber den Kindermehrbetrag.</p>
  <p><strong>Was bringt er bei {euro(3000)} brutto?</strong> {euro(ONE["credit"])} im Jahr, also {euro(cents(D(ONE["credit"]) / 12))} im Monat. Die Steuer sinkt von {euro(ONE["tax_before"])} auf {euro(ONE["tax_after"])}.</p>
  <p><strong>Was bringt er bei zwei Kindern?</strong> {euro(TWO["credit"])} im Jahr bei {euro(3000)} brutto, also {euro(cents(D(TWO["credit"]) / 12))} im Monat.</p>
  <p><strong>Und f&uuml;r ein Kind ab 18?</strong> {euro(OVER["credit"])} im Jahr, solange Familienbeihilfe bezogen wird.</p>
  <p><strong>Wie teilen Eltern den Bonus?</strong> Voll bei einem Elternteil oder h&auml;lftig. Bei halber Teilung sind es {euro(HALF["credit"])} je Kind und Elternteil.</p>
  <p><strong>Wirkt der Bonus sofort im Monat?</strong> Ja, er wird im Lohnsteuerabzug ber&uuml;cksichtigt, wenn er dem Arbeitgeber bekannt ist. Die endg&uuml;ltige Abrechnung kommt mit der Veranlagung.</p>

  <h2>Weiterrechnen</h2>
  <p>Das Netto ohne Kinder: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich 2026</a>. Der Arbeitsweg: <a href="https://paycheckbrief.github.io/at/pendlerpauschale-2026/">Pendlerpauschale 2026</a>. Das 13. und 14.&nbsp;Gehalt: <a href="https://paycheckbrief.github.io/at/sonderzahlungen-rechner/">Sonderzahlungen-Rechner</a>. Der Tarif: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Betr&auml;ge, Altersgrenze und Aufteilung: Bundesministerium f&uuml;r Finanzen, <a href="https://www.bmf.gv.at/themen/steuern/arbeitnehmerveranlagung/steuertarif-steuerabsetzbetraege/familienbonus-plus.html" rel="nofollow noopener" target="_blank">Familienbonus Plus &ndash; alle Informationen</a>, Stand 1.&nbsp;J&auml;nner 2026. Kindermehrbetrag und Einkommensgrenzen: dieselbe Seite und <a href="https://www.usp.gv.at/themen/steuern-finanzen/einkommensteuer-ueberblick/weitere-informationen-est/steuerabsetzbetraege.html" rel="nofollow noopener" target="_blank">usp.gv.at, Steuerabsetzbetr&auml;ge</a>. Die Steuer, auf die der Bonus wirkt, ist mit dem Tarif 2026 gerechnet. Alle Seiten gelesen am {updated}.</p>
    <p class="reviewed">Gepr&uuml;ft am {updated}. Die Beispiele gelten f&uuml;r einen Angestellten ohne Pendlerpauschale, ohne Wien-Zuschlag und ohne weitere Absetzbetr&auml;ge. Der Kindermehrbetrag wird auf dieser Seite erkl&auml;rt, aber nicht gerechnet. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Familienbonus Plus 2026: 2.000,16 Euro je Kind | Paycheck Brief</title>
<meta name="description" content="Familienbonus Plus 2026 in &Ouml;sterreich: 2.000,16 Euro je Kind unter 18, 700,08 ab 18, nicht indexiert. Was er von der Steuer abzieht und wo die Deckelung greift.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/familienbonus-2026/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Familienbonus Plus 2026: was er wirklich bringt">
<meta property="og:description" content="2.000,16 Euro je Kind unter 18, 700,08 ab 18, nicht indexiert. Was er von der Steuer abzieht und wo die Deckelung greift.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/familienbonus-2026/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Familienbonus Plus 2026", "url": "https://paycheckbrief.github.io/at/familienbonus-2026/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Austria", "item": "https://paycheckbrief.github.io/at/"}, {"@type": "ListItem", "position": 3, "name": "Familienbonus 2026", "item": "https://paycheckbrief.github.io/at/familienbonus-2026/"}]}</script>
</head><body>
"""


def fill(text):
    def rep(m):
        expr = m.group(1)
        if expr in ("CALC", "ENGINE", "UI", "TABLE_ROWS", "updated"):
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
                .replace("{UI}", UI_JS).replace("{TABLE_ROWS}", TABLE_ROWS)
                .replace("{updated}", UPDATED))
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
