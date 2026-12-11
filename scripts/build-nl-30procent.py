#!/usr/bin/env python3
"""
Create nl/30-procent-regeling/index.html.

Run from the repository root:  python3 scripts/build-us-refinance.py

A refinance calculator: what the new payment is, what it saves a month, how many
months of saving pay back the closing costs, and what the two loans cost over
their whole lives. No market rates are quoted anywhere on the page, because a
rate the reader did not get from their own lender would be invented.
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "nl/30-procent-regeling/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("n-gross", "gross", "Bruto jaarsalaris", 0, None, 80000, "Het salaris waarop de 30%-regeling wordt toegepast"),
    ("n-other", "other", "Overig belast loon in box 1", 0, None, 0, "Bijvoorbeeld een tweede dienstverband of een bonus elders"),
]

SELECTS = [
    ("n-age", "age", "Leeftijd en opleiding",
     [("normal", "30 jaar of ouder, of geen master"),
      ("young", "Jonger dan 30 met een (buitenlandse) master")]),
    ("n-rule", "rule", "Situatie",
     [("with", "Met de 30%-regeling"),
      ("without", "Zonder de regeling, om het verschil te zien")]),
]

SPEC = '{"fields": [%s], "selects": [%s]}' % (
    ", ".join('{"id": "%s", "k": "%s", "label": "%s", "min": %s%s}'
              % (i, k, label, mn, (", \"max\": %s" % mx) if mx else "")
              for i, k, label, mn, mx, _d, _h in FIELDS),
    ", ".join('{"id": "%s", "k": "%s", "label": "%s", "options": [%s]}'
              % (i, k, label, ", ".join('["%s", "%s"]' % (v, t) for v, t in opts))
              for i, k, label, opts in SELECTS))

FIELD_HTML = "".join(
    '<div><label for="%s">%s</label><input id="%s" type="number" inputmode="decimal" min="%s"%s step="%s" value="%s">%s</div>'
    % (i, label, i, mn, (' max="%s"' % mx) if mx else "",
       "1000" if k in ("balance", "costs") else ("1" if k in ("left", "term") else "0.01"),
       default, ('<span class="calc-hint">%s</span>' % hint) if hint else "")
    for i, k, label, mn, mx, default, hint in FIELDS)

SELECT_HTML = "".join(
    '<div><label for="%s">%s</label><select id="%s">%s</select></div>'
    % (i, label, i, "".join('<option value="%s">%s</option>' % (v, t) for v, t in opts))
    for i, k, label, opts in SELECTS)

CALC = """
<div class="calc" id="calc-widget">
  <div class="calc-grid">%s%s</div>
  <div class="calc-actions">
    <button type="button" id="c-go" class="calc-go">Bereken het netto loon</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">De bedragen in de vakjes zijn een voorbeeld. Vul uw eigen salaris in. Er wordt niets opgeslagen of verstuurd. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  var B2026=[[0,0.3575],[38883,0.3756],[78426,0.495]];
  function belasting(grondslag){
    var t=0;
    for(var i=0;i<B2026.length;i++){
      var lo=B2026[i][0], hi=(i+1<B2026.length)?B2026[i+1][0]:Infinity;
      if(grondslag>lo){ t+=(Math.min(grondslag,hi)-lo)*B2026[i][1]; }
    }
    return t;
  }
  function ahk(verz){
    if(verz<=29736) return 3115;
    if(verz<=78426) return Math.max(0, 3115-0.06398*(verz-29736));
    return 0;
  }
  function arbeids(arbeidsinkomen){
    var a=arbeidsinkomen;
    if(a<=11965) return 0.08324*a;
    if(a<=25845) return 996+0.31009*(a-11965);
    if(a<=45592) return 5300+0.01950*(a-25845);
    if(a<=132920) return Math.max(0, 5685-0.06510*(a-45592));
    return 0;
  }
  function compute(v,s){
    var norm=(s.age==='young')?36497:48013;
    var grondslag=v.gross+v.other;
    var vrijstelling=Math.min(0.30*Math.min(v.gross,262000),78600);
    var withRule=(s.rule==='with');
    var belastbaar=withRule?Math.max(0,grondslag-vrijstelling):grondslag;
    var bel=belasting(belastbaar);
    var kortingen=ahk(belastbaar)+arbeids(grondslag);
    var netto=grondslag-bel+Math.min(kortingen,bel);
    var belZ=belasting(grondslag);
    var kortZ=ahk(grondslag)+arbeids(grondslag);
    var nettoZ=grondslag-belZ+Math.min(kortZ,belZ);
    var voordeel=netto-nettoZ;
    var hero=[withRule?'Netto per jaar met de regeling':'Netto per jaar zonder de regeling', money(netto)];
    var rows=[];
    rows.push(['Bruto loon',money(grondslag)]);
    rows.push(['Vrijgestelde vergoeding (30%)',money(vrijstelling)]);
    rows.push(['Belastbaar loon',money(belastbaar)]);
    rows.push(['Inkomstenbelasting',money(bel)]);
    rows.push(['Heffingskortingen',money(Math.min(kortingen,bel))]);
    rows.push(['Netto per jaar',money(netto)]);
    rows.push(['Netto per maand',money(netto/12)]);
    rows.push(['Zonder de regeling: belastbaar loon',money(grondslag)]);
    rows.push(['Zonder de regeling: inkomstenbelasting',money(belZ)]);
    rows.push(['Zonder de regeling: netto per jaar',money(nettoZ)]);
    rows.push(['Voordeel van de regeling per jaar',money(voordeel)]);
    rows.push(['Dat is per maand',money(voordeel/12)]);
    rows.push(['Toets: salarisnorm '+money(norm),v.gross>norm?'gehaald':'niet gehaald']);
    rows.push(['Effectief tarief met de regeling',grondslag>0?pct(bel/grondslag*100):'0%']);
    var tr=[], levels=[50000,60000,70000,80000,100000,150000,262000];
    levels.forEach(function(g){
      var vrij=Math.min(0.30*Math.min(g,262000),78600);
      var b1=belasting(Math.max(0,g-vrij)), b2=belasting(g);
      var n1=g-b1+Math.min(ahk(Math.max(0,g-vrij))+arbeids(g),b1);
      var n2=g-b2+Math.min(ahk(g)+arbeids(g),b2);
      tr.push([money(g), money(n1), money(n2), money(n1-n2)]);
    });
    var table={title:'Wat de regeling oplevert bij verschillende salarissen',head:['Bruto salaris','Netto met regeling','Netto zonder','Voordeel per jaar'],rows:tr};
    var note=[];
    if(v.gross<=norm){note.push('Het salaris is '+money(v.gross)+' en de norm is '+money(norm)+'. De regeling geldt alleen als het belastbare loon zonder de vergoeding boven de norm uitkomt. Onder de norm is er geen recht, en dan is de uitkomst hierboven niet van toepassing.');}
    if(v.gross>262000){note.push('Boven '+money(262000)+' bruto groeit de vrijstelling niet mee: die is gemaximeerd op '+money(78600)+' per jaar, wat neerkomt op 30% van de WNT-grens.');}
    note.push('De berekening gebruikt de schijven en heffingskortingen van 2026 en laat pensioenpremie, eigen woning en andere aftrekposten buiten beschouwing. De uitkomst is een benadering van de inkomstenbelasting, geen loonstrook.');
    return {hero:hero,rows:rows,table:table,note:note};
  }
"""
SCRIPT = """
(function(){
  var SPEC=__SPEC__;
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'\u20ac'+Math.abs(n).toLocaleString('de-DE',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
  function pct(x,d){var n=Math.round(x*Math.pow(10,d||2))/Math.pow(10,d||2);return n.toLocaleString('en-US',{maximumFractionDigits:d||2})+'%';}
  function hide(){g('c-out').hidden=true;}
__COMPUTE__
  g('c-go').addEventListener('click',function(){
    var v={},s={},missing=[],bad=[],range=[];
    SPEC.fields.forEach(function(f){
      var raw=g(f.id).value.trim(), x=parseFloat(raw);
      if(raw===''){missing.push(f.label);bad.push(f.id);return;}
      if(!isFinite(x)||(f.min!==undefined&&x<f.min)||(f.max!==undefined&&x>f.max)){bad.push(f.id);range.push(f.label);}
      v[f.k]=x;
    });
    SPEC.selects.forEach(function(f){s[f.k]=g(f.id).value;});
    var warn=g('c-note');
    if(bad.length){
      bad.forEach(function(i){g(i).classList.add('pb-invalid');});
      warn.textContent=(missing.length?'Fill in: '+missing.join(', ')+'. ':'')+(range.length?'Check the range for: '+range.join(', ')+'.':'');
      warn.hidden=false; hide(); return;
    }
    var r=compute(v,s);
    if(r.error){warn.textContent=r.error;warn.hidden=false;hide();return;}
    warn.hidden=true;
    g('o-hero-l').textContent=r.hero[0]; g('o-main').textContent=r.hero[1];
    var rows=r.rows.map(function(x){return '<div class="calc-row"><span>'+x[0]+'</span><b>'+x[1]+'</b></div>';});
    if(r.note&&r.note.length){rows=rows.concat(r.note.map(function(t){return '<p class="calc-hint">'+t+'</p>';}));}
    g('o-rows').innerHTML=rows.join('');
    var t=g('o-table');
    if(r.table){t.innerHTML='<h3 style="margin-top:20px">'+r.table.title+'</h3><div class="calc-out single-col"><table class="calc-table statetable"><thead><tr>'+r.table.head.map(function(h){return '<th>'+h+'</th>';}).join('')+'</tr></thead><tbody>'+r.table.rows.map(function(row){return '<tr>'+row.map(function(c,i){return '<td data-label="'+r.table.head[i]+'">'+c+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';}else{t.innerHTML='';}
    g('c-out').hidden=false;
  });
  SPEC.fields.concat(SPEC.selects).forEach(function(f){var e=g(f.id);e.addEventListener('input',hide);e.addEventListener('change',hide);});
})();
"""

BODY = """
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <a href="https://paycheckbrief.github.io/nl/">Nederland</a> <span>/</span> <span aria-current="page">30%-regeling</span></nav>
  <h1>30%-regeling: wat de vrijstelling uw netto loon oplevert</h1>
  <div class="byline">
      <span>Laatst nagekeken <time datetime="2026-12-11">{updated}</time></span>
      <span>7 minuten lezen</span>
    </div>
  <p class="lede">De 30%-regeling keert een deel van uw salaris onbelast uit. Hoeveel dat scheelt hangt af van uw salaris, van de vraag of u aan de salarisnorm voldoet, en van de heffingskortingen die door de vrijstelling juist omhooggaan. Deze pagina rekent het voor 2026 door, met de schijven en kortingen van dit jaar.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Wat de regeling doet</h2>
  <p>De werkgever mag een deel van het loon aanwijzen als vergoeding voor extraterritoriale kosten, en dat deel is dan niet belastbaar. In 2025 en 2026 is dat maximaal 30% van het loon. Het bedrag is gemaximeerd op 78.600 euro per jaar, wat neerkomt op 30% van de WNT-grens van 262.000 euro. Boven die grens groeit de vrijstelling dus niet mee.</p>
  <p>Twee dingen zijn daarbij makkelijk te vergeten. De vrijstelling verlaagt niet alleen de belasting, ze verlaagt ook het verzamelinkomen en het arbeidsinkomen, en daarmee stijgen de algemene heffingskorting en de arbeidskorting. En de regeling kent een salarisnorm: uw belastbare loon zonder de vergoeding moet boven een drempel uitkomen, anders geldt de regeling helemaal niet.</p>

  <h2>De salarisnorm in 2026</h2>
  <p>De normale norm is een belastbaar loon van meer dan 48.013 euro. Voor iemand jonger dan 30 met een Nederlandse of gelijkgestelde buitenlandse master geldt een verlaagde norm van 36.497 euro. Voor wetenschappelijk onderzoekers bij bepaalde instellingen en voor artsen in opleiding tot specialist geldt geen salarisnorm.</p>
  <p>De toets gaat over het loon zonder de vrijstelling. Een salaris van 70.000 euro met een vrijstelling van 21.000 euro voldoet dus aan de norm van 48.013 euro, want de toets kijkt naar de 70.000 en niet naar de 49.000 die overblijft.</p>

  <h2>Een rekenvoorbeeld</h2>
  <p>80.000 euro bruto, alleenstaand, geen ander inkomen. Met de regeling is 24.000 euro vrijgesteld en blijft 56.000 euro belastbaar. Over dat bedrag valt in 2026 20.330 euro inkomstenbelasting, en de heffingskortingen van 4.880 euro brengen dat naar 15.450 euro. Netto blijft er dan 64.550 euro over.</p>
  <p>Zonder de regeling is het hele bedrag belastbaar: 29.532 euro belasting, en omdat het inkomen boven 78.426 euro uitkomt valt de algemene heffingskorting weg. Netto blijft er 53.913 euro over. Het verschil van 10.636 euro per jaar is groter dan de 30% van de belasting die mensen verwachten, en dat komt door de kortingen: de vrijstelling laat ze stijgen.</p>
  <p>De calculator hierboven rekent beide situaties naast elkaar met uw eigen salaris, en de tabel eronder laat zien hoe het voordeel oploopt bij salarissen van 50.000 tot 262.000 euro.</p>

  <h2>Wat er in 2027 verandert</h2>
  <p>Vanaf 1 januari 2027 gaat het percentage van 30 naar 27. De salarisnormen worden geïndexeerd; de bedragen die daarover rondgaan zijn nog niet definitief vastgesteld, dus ze staan niet op deze pagina. Voor mensen die de regeling al hadden gelden overgangsregels: wie de regeling op 31 december 2023 al toepaste, houdt 30% voor de rest van de looptijd van de beschikking, en wie in 2024 instroomde gaat in 2027 naar 27% met de bestaande norm.</p>
  <p>De zogeheten 30-20-10-regeling, een aflopend percentage over 20 maanden, is nooit in werking getreden: die is met het Belastingplan 2025 komen te vervallen voordat iemand de eerste verlaging kon bereiken.</p>

  <h2>Wat deze berekening niet doet</h2>
  <p>Pensioenpremie, de eigen woning, andere aftrekposten en de inkomensafhankelijke regelingen blijven buiten beeld. De berekening gebruikt de schijven van 2026: 35,75% tot 38.883 euro, 37,56% tot 78.426 euro en 49,50% daarboven, met de algemene heffingskorting en de arbeidskorting van 2026. Het is een benadering van de inkomstenbelasting, geen loonstrook, en de werkgever verwerkt de vrijstelling in de loonadministratie.</p>

  <h2>Veelgestelde vragen</h2>
  <p><strong>Moet ik zelf iets doen voor de regeling?</strong> De werkgever en u vragen de beschikking samen aan bij de Belastingdienst; zonder beschikking geen vrijstelling.</p>
  <p><strong>Mag ik de regeling combineren met de 30%-regeling van een vorige baan?</strong> De regeling hangt aan de beschikking en aan de looptijd daarvan; bij een nieuwe werkgever hoort daar een nieuwe beoordeling bij.</p>
  <p><strong>Telt de vrijstelling mee voor mijn toeslagen?</strong> Nee, ze verlaagt het inkomen waarop de toeslagen worden berekend, dus het kan de toeslag juist verhogen.</p>
  <p><strong>Wat als ik halverwege het jaar begin?</strong> De vrijstelling en het maximum worden tijdsproportioneel toegepast.</p>
  <p><strong>Geldt de regeling ook voor een tweede baan?</strong> De vrijstelling hoort bij de dienstbetrekking waarvoor de beschikking is afgegeven.</p>

  <h2>Verder rekenen</h2>
  <p><a href="https://paycheckbrief.github.io/nl/nettoloon-berekenen/">Nettoloon berekenen</a> voor het volledige bruto-netto verhaal. <a href="https://paycheckbrief.github.io/nl/loonheffing-2026/">Loonheffing 2026</a> voor de schijven en kortingen. <a href="https://paycheckbrief.github.io/nl/vakantiegeld-berekenen/">Vakantiegeld</a> voor de uitbetaling in mei.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Bronnen en methode</h2>
    <p>De berekening past de schijven van box 1 en de heffingskortingen van 2026 toe op het belastbare loon met en zonder de vrijstelling, en trekt de kortingen af tot maximaal de verschuldigde belasting. De vrijstelling is 30% van het loon, gemaximeerd op 78.600 euro.</p>
    <ul class="srclist">
      <li>Rijksoverheid, Expatregeling voor hoogopgeleide buitenlandse werknemers: 30% in 2025 en 2026, 27% vanaf 2027, maximum 78.600 euro en de WNT-grens van 262.000 euro &mdash; <a href="https://www.rijksoverheid.nl/themes/werk/inkomstenbelasting/belastingvoordeel-buitenlandse-werknemers" rel="nofollow" target="_blank">rijksoverheid.nl</a></li>
      <li>Belastingdienst, inhoud van de expatregeling: de berekeningswijze en het maximum &mdash; <a href="https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/zakelijk/internationaal/personeel/u_bent_niet_in_nederland_gevestigd_loonheffingen_inhouden/als_u_loonheffingen_gaat_inhouden/extraterritoriale_kosten_en_de_30procentregeling/inhoud_van_de_regeling/inhoud_van_de_regeling" rel="nofollow" target="_blank">belastingdienst.nl</a></li>
      <li>Belastingdienst, deskundigheidsvereiste: de salarisnorm van 48.013 euro en 36.497 euro &mdash; <a href="https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/zakelijk/internationaal/personeel/u_bent_niet_in_nederland_gevestigd_loonheffingen_inhouden/als_u_loonheffingen_gaat_inhouden/extraterritoriale_kosten_en_de_30procentregeling/voorwaarden_voor_de_30procentregeling1/deskundigheidsvereiste" rel="nofollow" target="_blank">belastingdienst.nl</a></li>
      <li>Belastingdienst, tarieven box 1 2026: 35,75%, 37,56% en 49,50% &mdash; <a href="https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/prive/inkomstenbelasting/heffingskortingen_boxen_tarieven/boxen_en_tarieven/overzicht_tarieven_en_schijven" rel="nofollow" target="_blank">belastingdienst.nl</a></li>
      <li>Belastingdienst, tabellen algemene heffingskorting en arbeidskorting 2026 &mdash; <a href="https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/prive/inkomstenbelasting/heffingskortingen_boxen_tarieven/heffingskortingen/algemene_heffingskorting/tabel-algemene_heffingskorting-2026" rel="nofollow" target="_blank">algemene heffingskorting</a> en <a href="https://www.belastingdienst.nl/wps/wcm/connect/bldcontentnl/belastingdienst/prive/inkomstenbelasting/heffingskortingen_boxen_tarieven/heffingskortingen/arbeidskorting/tabel-arbeidskorting-2026" rel="nofollow" target="_blank">arbeidskorting</a></li>
    </ul>
    <p>De bedragen voor 2027 en de indexering van de normen zijn niet op deze pagina gezet omdat ze nog niet definitief zijn. De Engelse pagina van government.nl over dit onderwerp is verouderd en is hier niet gebruikt.</p>
    <p class="reviewed">Laatst nagekeken {updated}. Dit is een benadering voor planning, geen fiscaal advies.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>30%-regeling 2026: wat de vrijstelling u netto oplevert | Paycheck Brief | Paycheck Brief</title>
<meta name="description" content="Bereken wat de 30%-regeling in 2026 oplevert: vrijgestelde vergoeding, belastbaar loon, inkomstenbelasting met en zonder de regeling, en of u aan de salarisnorm voldoet.">
<link rel="canonical" href="https://paycheckbrief.github.io/nl/30-procent-regeling/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="30%-regeling: wat de vrijstelling netto oplevert">
<meta property="og:description" content="Vrijgestelde vergoeding, belastbaar loon en het verschil in netto loon.">
<meta property="og:url" content="https://paycheckbrief.github.io/nl/30-procent-regeling/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "30%-regeling 2026", "url": "https://paycheckbrief.github.io/nl/30-procent-regeling/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "30%-regeling", "item": "https://paycheckbrief.github.io/nl/30-procent-regeling/"}]}</script>
</head><body>
"""


def main():
    path = os.path.join(ROOT, PAGE)
    tpl = io.open(os.path.join(ROOT, "calculators/mortgage-calculator/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    script = SCRIPT.replace("__SPEC__", SPEC).replace("__COMPUTE__", COMPUTE)
    body = BODY.replace("{CALC}", CALC).replace("{SCRIPT}", script).replace("{updated}", UPDATED)
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged"); return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
