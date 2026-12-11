#!/usr/bin/env python3
"""Create at/kapitalertragsteuer-2026/index.html. Run: python3 scripts/build-at-kest.py"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "at/kapitalertragsteuer-2026/index.html"
UPDATED = "11. Dezember 2026"

KES = {"standard": 0.275, "savings": 0.25}


def de(value, places=2):
    text = f"{float(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value, places=2):
    text = f"{float(value) * 100:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


def interest(amount, percent, years, kest):
    gross = amount * (percent / 100) * years
    tax = gross * kest
    return {"gross": gross, "tax": tax, "net": gross - tax}


A = interest(20000, 3.0, 1, KES["savings"])
B = interest(20000, 3.0, 1, KES["standard"])
DIFF = B["tax"] - A["tax"]

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Anlagebetrag (&euro;)
        <input type="number" id="betrag" inputmode="decimal" min="0" step="1000" value="20000">
      </label>
      <label>Zinssatz pro Jahr (%)
        <input type="number" id="zins" inputmode="decimal" min="0" step="0.1" value="3">
      </label>
      <label>Jahre
        <input type="number" id="jahre" inputmode="numeric" min="1" step="1" value="1">
      </label>
      <label>Art der Ertr&auml;ge
        <select id="art">
          <option value="0.25">Sparbuch oder Kontozinsen (25&nbsp;%)</option>
          <option value="0.275">Aktien, Fonds, Anleihen (27,5&nbsp;%)</option>
        </select>
      </label>
    </div>
    <button type="submit" class="calc-go">Nettozinsen berechnen</button>
    <div class="calc-steps">
      <strong>Was hier passiert</strong>
      <ol>
        <li>Die KESt wird vom Ertrag abgezogen, nicht vom Kapital.</li>
        <li>Sie ist mit dem Abzug abgegolten.</li>
        <li>Ein Freibetrag wird nicht abgezogen, weil es keinen gibt.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Einfache Zinsen ohne Zinseszins, keine Spesen, keine Auslandskonten. Die S&auml;tze sind die amtlichen Werte 2026.</p>
</div>
<style>
#out td{white-space:nowrap}
</style>
"""

UI_JS = """
(function(){
  function eur(c){var s=(c/100).toFixed(2).split('.');
    s[0]=s[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
    return s[0]+','+s[1]+'\\u00a0\\u20ac';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'), out=document.getElementById('out');
  function num(id){var v=parseFloat(String(document.getElementById(id).value).replace(',','.')); return isFinite(v)?v:0;}
  function run(ev){
    if(ev) ev.preventDefault();
    var betrag=num('betrag'), zins=num('zins'), jahre=num('jahre');
    var satz=parseFloat(document.getElementById('art').value);
    var inp=document.getElementById('betrag');
    if(betrag<=0||jahre<=0){
      inp.classList.add('pb-invalid'); inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Geben Sie einen Betrag und mindestens ein Jahr ein.</p>';
      out.hidden=false; return;
    }
    inp.classList.remove('pb-invalid'); inp.removeAttribute('aria-invalid');
    var brutto=betrag*(zins/100)*jahre;
    var kest=brutto*satz;
    var netto=brutto-kest;
    var h='<h2>Ergebnis</h2><div class="tablewrap"><table><tbody>';
    h+=row('Zinsertrag brutto',eur(Math.round(brutto*100)));
    h+=row('Kapitalertragsteuer ('+(satz*100).toFixed(1).replace('.',',')+'&nbsp;%)','&minus;'+eur(Math.round(kest*100)));
    h+=row('Zinsertrag netto',eur(Math.round(netto*100)),'total');
    h+=row('Effektiver Steuersatz auf den Ertrag',(satz*100).toFixed(1).replace('.',',')+'&nbsp;%');
    h+=row('Kapital nach '+jahre+(jahre===1?' Jahr':' Jahren'),eur(Math.round((betrag+netto)*100)));
    h+='</tbody></table></div>';
    h+='<p class="calc-hint">Die KESt wird direkt an der Quelle abgezogen, bei einer inl&auml;ndischen Bank ohne Ihr Zutun. Sie ist damit abgegolten: In der Regel kommt sie nicht mehr in die Steuererkl&auml;rung.</p>';
    out.innerHTML=h; out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
  // No result until the reader presses the button.
})();
"""

BODY = """
  <nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">Kapitalertragsteuer</span></nav>
  <h1>Kapitalertragsteuer 2026: was von Zinsen und Ertr&auml;gen bleibt</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{updated}</time></span>
      <span>5 Min. Lesezeit</span>
    </div>
  <p class="lede">{rate(KES["standard"])} auf Aktien, Fonds und Anleihen, {rate(KES["savings"])} auf Sparbuch- und Kontozinsen, kein Freibetrag: was von Kapitalertr&auml;gen in &Ouml;sterreich 2026 abgeht, warum zwei S&auml;tze nebeneinander stehen und wann die Steuer mit dem Abzug erledigt ist.</p>
{CALC}
<script>
{UI}
</script>

  <h2>Zwei S&auml;tze, und der Unterschied ist keine Kleinigkeit</h2>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Art des Ertrags</th><th>Satz</th></tr></thead>
    <tbody>
      <tr><td data-label="Art des Ertrags">Sparbuch- und Kontozinsen</td><td data-label="Satz">{rate(KES["savings"])}</td></tr>
      <tr><td data-label="Art des Ertrags">Dividenden, Aussch&uuml;ttungen, Anleihenzinsen, Gewinne aus dem Verkauf</td><td data-label="Satz">{rate(KES["standard"])}</td></tr>
    </tbody>
  </table></div>
  <p>Der niedrigere Satz gilt nur f&uuml;r Zinsen aus Spareinlagen und laufenden Konten. Alles andere &ndash; Aktien, Fonds, Anleihen, Derivate &ndash; liegt beim h&ouml;heren Satz. Bei {euro(20000)} und {rate(3)} Zins sind das {euro(A["tax"])} Steuer auf der einen und {euro(B["tax"])} auf der anderen Seite, ein Unterschied von {euro(DIFF)} im Jahr f&uuml;r dieselbe Summe.</p>

  <h2>Kein Freibetrag &ndash; anders als in Deutschland</h2>
  <p>In &Ouml;sterreich gibt es keinen Sparerfreibetrag. Die Steuer f&auml;llt ab dem ersten Euro Zins an. Wer aus Deutschland kommt, bringt oft die Erwartung mit, dass ein paar hundert Euro Zinsen steuerfrei bleiben; in &Ouml;sterreich stimmt das nicht, und die Differenz ist bei kleinen Betr&auml;gen genau der Betrag, den man sonst behalten h&auml;tte.</p>
  <p>Der Abzug passiert an der Quelle: Eine inl&auml;ndische Bank beh&auml;lt die Steuer ein und f&uuml;hrt sie ab. Der Betrag, der am Konto ankommt, ist bereits netto.</p>

  <h2>Wann die Steuer mit dem Abzug erledigt ist</h2>
  <p>Die KESt ist eine Endbesteuerung. F&uuml;r die meisten privaten Anleger hei&szlig;t das: Der Abzug erledigt die Steuer, und die Ertr&auml;ge m&uuml;ssen nicht mehr in die Einkommensteuererkl&auml;rung. Das ist der Grund, warum Kapitalertr&auml;ge in &Ouml;sterreich f&uuml;r viele Haushalte steuerlich unsichtbar bleiben.</p>
  <p>Ausnahmen gibt es, und sie sind der Grund, warum diese Seite keine Steuerberatung ist: Bei ausl&auml;ndischen Konten und Depots wird nicht immer an der Quelle abgezogen, und wer will, kann bestimmte Ertr&auml;ge freiwillig in die Veranlagung ziehen, etwa um Verluste zu verrechnen. Was davon im Einzelfall gilt, h&auml;ngt an der Art des Ertrags und am Depot.</p>

  <h2>Ein Beispiel: {euro(20000)} zu {rate(3)}</h2>
  <p>Ein Jahr, einfache Zinsen, keine Spesen. Bei einem Sparbuch: {euro(A["gross"])} Zins, {euro(A["tax"])} KESt, {euro(A["net"])} bleiben. Bei einem Fonds mit derselben Rendite: {euro(B["gross"])} Zins, {euro(B["tax"])} KESt, {euro(B["net"])} bleiben.</p>
  <p>Der Unterschied von {euro(DIFF)} wirkt klein. Auf zehn Jahre mit derselben Annahme sind es {euro(DIFF * 10)}, und mit Zinseszins mehr, weil die Steuer jedes Jahr auch auf den Ertrag des Vorjahres anf&auml;llt.</p>

  <h2>Was diese Seite nicht rechnet</h2>
  <p>Kein Zinseszins, keine Spesen, keine Verlustverrechnung, keine ausl&auml;ndischen Konten und keine Sonderf&auml;lle wie Kryptowerte oder Immobilienfonds. Die Betr&auml;ge sind eine Rechnung auf den Ertrag, nicht eine Steuererkl&auml;rung.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Einen Freibetrag annehmen.</strong> Es gibt keinen; die Steuer f&auml;llt ab dem ersten Euro an.</p>
  <p><strong>2. Den Satz auf das Kapital rechnen.</strong> Die KESt greift den Ertrag, nicht die Einlage.</p>
  <p><strong>3. Den niedrigen Satz f&uuml;r Fonds erwarten.</strong> {rate(KES["savings"])} gilt nur f&uuml;r Sparbuch- und Kontozinsen.</p>
  <p><strong>4. Die Steuer doppelt erkl&auml;ren.</strong> Was an der Quelle abgezogen wurde, ist in der Regel abgegolten.</p>
  <p><strong>5. Auslandsdepots wie Inlandsdepots behandeln.</strong> Dort wird nicht immer einbehalten, und dann kommt die Steuer sp&auml;ter.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie hoch ist die KESt 2026?</strong> {rate(KES["standard"])} auf die meisten Kapitalertr&auml;ge, {rate(KES["savings"])} auf Sparbuch- und Kontozinsen. 2026 hat sich daran nichts ge&auml;ndert.</p>
  <p><strong>Gibt es einen Freibetrag?</strong> Nein.</p>
  <p><strong>Was bleibt von {euro(20000)} bei {rate(3)} Zins?</strong> Bei einem Sparbuch {euro(A["net"])} netto, bei einem Fonds {euro(B["net"])}.</p>
  <p><strong>Muss ich die Ertr&auml;ge in die Steuererkl&auml;rung schreiben?</strong> Bei einer inl&auml;ndischen Bank in der Regel nicht, weil die Steuer mit dem Abzug abgegolten ist.</p>
  <p><strong>Zahle ich die Steuer auch, wenn ich nichts verkaufe?</strong> Bei Aussch&uuml;ttungen ja, bei thesaurierenden Fonds kommt die Steuer sp&auml;ter beim Verkauf.</p>

  <h2>Weiterrechnen</h2>
  <p>Das Netto vom Gehalt: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich 2026</a>. Der Tarif: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>. Die Umsatzsteuer: <a href="https://paycheckbrief.github.io/at/mehrwertsteuer-rechner/">Mehrwertsteuer-Rechner</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Die beiden S&auml;tze und ihre Abgrenzung: Bundesministerium f&uuml;r Finanzen, <a href="https://www.bmf.gv.at/themen/steuern/sparen-veranlagen/besteuerung-kapitalertraege-inland.html" rel="nofollow noopener" target="_blank">Besteuerung inl&auml;ndischer sowie im Inland bezogener Kapitalertr&auml;ge</a>, Stand 1.&nbsp;J&auml;nner 2026, gelesen am {updated}. Auf dieser Seite steht kein Satz, der nicht dort steht.</p>
    <p class="reviewed">Gepr&uuml;ft am {updated}. Die Rechnung ist eine einfache Zinsrechnung ohne Zinseszins, Spesen und Verlustverrechnung. Sie gilt f&uuml;r private Anleger mit einem inl&auml;ndischen Depot. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kapitalertragsteuer 2026: 27,5 Prozent auf Ertr&auml;ge | Paycheck Brief</title>
<meta name="description" content="Kapitalertragsteuer 2026 in &Ouml;sterreich: 27,5 Prozent auf Aktien, Fonds und Anleihen, 25 Prozent auf Sparbuch- und Kontozinsen, kein Freibetrag, Endbesteuerung.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/kapitalertragsteuer-2026/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Kapitalertragsteuer 2026: was von Zinsen bleibt">
<meta property="og:description" content="27,5 Prozent auf Aktien, Fonds und Anleihen, 25 Prozent auf Sparbuchzinsen, kein Freibetrag.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/kapitalertragsteuer-2026/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Kapitalertragsteuer 2026", "url": "https://paycheckbrief.github.io/at/kapitalertragsteuer-2026/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Austria", "item": "https://paycheckbrief.github.io/at/"}, {"@type": "ListItem", "position": 3, "name": "Kapitalertragsteuer 2026", "item": "https://paycheckbrief.github.io/at/kapitalertragsteuer-2026/"}]}</script>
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
        print("page unchanged"); return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
