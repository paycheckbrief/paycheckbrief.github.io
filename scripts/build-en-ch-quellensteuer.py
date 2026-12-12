#!/usr/bin/env python3
"""Rewrite ch/quellensteuer-und-kantonale-steuern/ in English.

Run from the repository root:  python3 scripts/build-en-ch-quellensteuer.py

Same URL, same facts, English text, and the residence question separated from
the collection question: in Switzerland the permit decides how the tax is
collected, not whether you owe it.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "ch/quellensteuer-und-kantonale-steuern/index.html"
TEMPLATE = "ch/nettolohn-rechner/index.html"
URL = "https://paycheckbrief.github.io/ch/quellensteuer-und-kantonale-steuern/"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cantonal, communal and withholding tax in Switzerland 2026 | Paycheck Brief</title>
<meta name="description" content="Why there is no single Swiss net salary: the federal rate, the cantonal tariff, the communal multiplier, and what withholding tax does differently for foreign employees without a settlement permit.">
<link rel="canonical" href="{URL}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Cantonal, communal and withholding tax in Switzerland 2026">
<meta property="og:description" content="Three taxes, three levels: the federal rate, the cantonal tariff and the communal multiplier, plus what withholding tax changes.">
<meta property="og:url" content="{URL}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-16.png" sizes="16x16" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="https://paycheckbrief.github.io/assets/icon-180.png">
<meta property="og:image" content="https://paycheckbrief.github.io/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="https://paycheckbrief.github.io/assets/og.png">
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=791752ef">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Cantonal, communal and withholding tax in Switzerland 2026", "url": "{URL}", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Countries", "item": "https://paycheckbrief.github.io/countries/"}, {"@type": "ListItem", "position": 3, "name": "Switzerland", "item": "https://paycheckbrief.github.io/ch/"}, {"@type": "ListItem", "position": 4, "name": "Cantonal and withholding tax", "item": "{URL}"}]}</script>
</head><body>
""".replace("{URL}", URL)

BODY = """
<nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/ch/">Switzerland</a> <span>/</span> <span aria-current="page">Cantonal, communal and withholding tax</span></nav>
  <h1><svg viewBox="0 0 32 32" aria-hidden="true" focusable="false" style="height:.62em;width:auto;vertical-align:-.04em;margin-right:.35em;border-radius:2px;box-shadow:0 0 0 1px rgba(0,0,0,.08)"><rect width="32" height="32" fill="#d52b1e"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#fff"/></svg>Cantonal, communal and withholding tax in Switzerland</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Updated <time datetime="2026-12-11">11 December 2026</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">There is no single Swiss net salary, because income tax is levied three times: by the confederation, by the canton and by the commune. Here is how the three fit together, and what withholding tax does differently if you are not a Swiss citizen with a settlement permit.</p>

<form class="calcform" id="qstform">
  <label for="zve">Taxable income (CHF)</label>
  <input id="zve" type="number" inputmode="decimal" min="0" step="1000" value="80000">
  <label for="kanton">Canton</label>
  <select id="kanton" data-preset="Zürich"><option value="Zürich">Zürich</option><option value="Bern">Bern</option><option value="Luzern">Luzern</option><option value="Uri">Uri</option><option value="Schwyz">Schwyz</option><option value="Obwalden">Obwalden</option><option value="Nidwalden">Nidwalden</option><option value="Glarus">Glarus</option><option value="Zug">Zug</option><option value="Freiburg">Freiburg</option><option value="Solothurn">Solothurn</option><option value="Basel-Stadt">Basel-Stadt</option><option value="Basel-Landschaft">Basel-Landschaft</option><option value="Schaffhausen">Schaffhausen</option><option value="Appenzell Ausserrhoden">Appenzell Ausserrhoden</option><option value="Appenzell Innerrhoden">Appenzell Innerrhoden</option><option value="St. Gallen">St. Gallen</option><option value="Graubünden">Graubünden</option><option value="Aargau">Aargau</option><option value="Thurgau">Thurgau</option><option value="Tessin">Tessin</option><option value="Waadt">Waadt</option><option value="Wallis">Wallis</option><option value="Neuenburg">Neuenburg</option><option value="Genf">Genf</option><option value="Jura">Jura</option></select>
  <button type="submit" id="qst-go">Show the tax</button>
  <p class="calc-hint">The direct federal tax on the 2026 tariff, then the canton's own tariff and the two multipliers, for the cantons whose tariff this page carries. It opens on Zürich; pick your canton.</p>
</form>
<div id="qstout" class="calc-out"></div>
<script>
(function(){
  var C=[["Zürich","Zürich",95,119],["Bern","Bern",297.5,154],["Luzern","Luzern",145,145],["Uri","Altdorf",100,95],["Schwyz","Schwyz",110,175],["Obwalden","Sarnen",325,386],["Nidwalden","Stans",266,235],["Glarus","Glarus",58,61],["Zug","Zug",78,52.11],["Freiburg","Freiburg",96,80],["Solothurn","Solothurn",104,107],["Basel-Stadt","Basel",100,null],["Basel-Landschaft","Liestal",100,65],["Schaffhausen","Schaffhausen",76,83],["Appenzell Ausserrhoden","Herisau",330,410],["Appenzell Innerrhoden","Appenzell",96,56],["St. Gallen","St. Gallen",105,138],["Graubünden","Chur",92,88],["Aargau","Aarau",103,96],["Thurgau","Frauenfeld",109,142],["Tessin","Bellinzona",100,93],["Waadt","Lausanne",155,78.5],["Wallis","Sitten",900,110],["Neuenburg","Neuenburg",124,65],["Genf","Genf",48.5,45.49],["Jura","Delsberg",285,190]];
  var TARIFF={"Zürich":{s:[[7000,0],[5000,2],[4800,3],[8000,4],[9700,5],[11200,6],[13100,7],[17600,8],[34000,9],[33700,10],[53300,11],[69300,12],[null,13]]},"Bern":{s:[[3300,1.95],[3300,2.9],[9800,3.6],[16100,4.15],[26900,4.45],[26900,5],[26900,5.6],[26900,5.75],[26900,5.9],[26900,6.05],[37700,6.15],[86900,6.3],[152100,6.4],[null,6.5]]},"Aargau":{s:[[4300,0],[3800,1],[3900,2],[4200,3],[4300,4],[5200,5],[7400,6],[8600,7],[9600,8],[11800,8.5],[11700,9],[35300,9.5],[66300,10],[176300,10.5],[null,11]]},"Basel-Stadt":{s:[[212500,21],[103800,27.25],[null,28.25]]},"St. Gallen":{s:[[11600,0],[4200,4],[18000,6],[26500,8],[38100,9.2],[166100,9.4]],f:[264500,8.5]},"Luzern":{s:[[9900,0],[2400,0.5],[3200,1],[1200,2],[1200,3],[2900,4],[4300,4.5],[85000,5],[53800,5.25],[26200,5.5],[1906700,5.8]],f:[2096800,5.7]},"Solothurn":{s:[[12400,0],[4100,4.5],[4100,5],[3100,6.5],[2100,8],[3100,9],[11300,9.5],[15500,10],[45400,10.5],[218800,11.5]],f:[319900,10.5]},"Waadt":{s:[[1600,1],[1800,2],[1700,3],[3200,4],[3600,5],[3200,6],[8500,7],[16900,8],[16700,9],[17200,10],[16800,11],[16900,12],[26900,12.5],[27000,13],[30500,13.5],[30500,14],[33000,14.5],[35700,15],[null,15.5]],cf:0.95},"Genf":{s:[[18700,0],[3830,7.3],[2254,8.2],[2252,9.1],[2254,10],[5632,10.9],[4506,11.3],[4507,12.3],[4506,12.8],[29289,13.2],[49567,14.2],[43934,15],[22531,15.6],[83363,15.8],[18025,16],[120538,16.8],[235443,17.6],[null,18]],kf:130.68,gf:45.49,kl:"Kantonszuschlag 48,5 Rappen je Franken, abz\u00fcglich 12 Prozent"},"Tessin":{s:[[12500,0.16],[4900,5.232],[3400,5.949],[5200,3.923],[4100,7.499],[9800,9.461],[12800,10.377],[5400,10.988],[14900,11.8],[18400,11.597],[22500,12.47],[113900,13.08],[152800,14.04],[null,14]]},"Zug":{s:[[1100,0.5],[2200,1],[2800,2],[4000,3],[5200,3.25],[5800,3.5],[5800,4],[8000,4.5],[11500,5.5],[13300,5.5],[15000,6.5],[20100,8],[25300,10],[29800,9],[null,8]]},"Obwalden":{s:[[null,1.8]]},"Glarus":{s:[[10300,8],[10300,11],[10300,13],[20700,15],[51600,16],[51500,17.5],[103200,19],[154700,21]],f:[464200,17]},"Schaffhausen":{s:[[6300,0],[300,1],[1700,2],[2100,3],[2300,4],[7900,5],[7900,6],[7900,7],[7900,8],[12600,9],[12600,10],[71500,11],[69100,12]],f:[210100,9.9]},"Uri":{s:[[null,7.1]]},"Graub\u00fcnden":{s:[[16895,0],[1090,2.5],[1090,4],[1090,5],[1090,6],[1090,6.5],[2180,7],[6540,8],[4360,8.5],[4360,9],[4360,9.5],[21800,10.3],[21800,10.6],[21800,10.7],[109000,11.2],[109000,11.3],[109000,11.4],[343895,11.6]],f:[780440,11]},"Thurgau":{s:[[12200,0],[2400,2],[2200,3],[2100,4],[2100,5],[15800,6],[47600,7],[74000,7.5],[null,8]]},"Nidwalden":{s:[[11600,0],[2400,0.5],[1200,1],[1200,1.2],[1200,1.4],[1200,1.6],[1200,1.8],[1200,2],[1200,2.2],[1200,2.4],[1200,2.6],[8000,2.8],[17300,2.9],[31200,3],[34700,3.1],[32800,3.2],[17200,3.3],[null,3.3]],f:[166300,2.75]},"Appenzell Innerrhoden":{s:[[3000,0],[3000,1],[3000,2],[3000,3],[3000,4],[3000,5],[4000,6],[4000,7],[4000,7.5],[10000,8],[34000,8.5],[66000,9],[60000,8.5]],f:[200000,8]},"Appenzell Ausserrhoden":{s:[[8300,0],[1600,0.6],[1600,1],[4200,1.5],[11500,1.8],[14600,2.2],[12500,2.4],[19800,2.6],[14600,2.7],[36500,2.8],[135600,2.9]],f:[260800,2.6]},"Neuenburg":{s:[[7700,0],[2600,2],[5200,4],[5100,8],[10300,11.6],[10300,11.9],[10300,12.3],[10300,12.8],[10300,13.3],[10300,13.8],[10300,14.2],[10300,14.5],[10300,14.8],[10300,15.1],[10300,15.4],[10300,15.5],[10300,15.6],[10300,15.7],[10300,15.9],[10300,16.1],[10300,16.2],[10300,16.2],[103000,13.5],[103000,13.75]],f:[412000,14]},"Jura":{s:[[6900,0],[7800,1.667],[14000,3.149],[21800,4.029],[42200,4.909],[112500,5.558],[null,5.789]]}};
  var BR=[[0,0,0],[15200,0,0.77],[33200,138.60,0.88],[43500,229.20,2.64],[58000,612.00,2.97],[76200,1152.50,5.94],[82100,1502.95,6.60],[108900,3271.75,8.80],[141500,6140.55,11.00],[185100,10936.55,13.20],[793900,91298.15,11.50]];
  function bst(x){x=Math.max(0,x);var b=BR[0];for(var i=0;i<BR.length;i++){if(x>=BR[i][0])b=BR[i];else break;}return b[1]+(x-b[0])*b[2]/100;}
  function einfach(name,x){
    var t=TARIFF[name]; if(!t) return null;
    if(t.f && x>t.f[0]) return x*t.f[1]/100;
    var tax=0,rest=Math.max(0,x);
    for(var i=0;i<t.s.length;i++){
      var w=t.s[i][0]===null?rest:Math.min(rest,t.s[i][0]);
      tax+=w*t.s[i][1]/100;
      rest-=w;
      if(rest<=0) break;
    }
    return tax;
  }
  function chf(n){return n.toLocaleString("de-CH",{maximumFractionDigits:0})+" CHF";}
  var f=document.getElementById("qstform"),out=document.getElementById("qstout");
  function run(e){
    if(e) e.preventDefault();
    var z=parseFloat(String(document.getElementById("zve").value).replace(/[\s\u00a0\u2019']/g,"").replace(",","."));
    var name=document.getElementById("kanton").value;
    var row=null; for(var i=0;i<C.length;i++){ if(C[i][0]===name){ row=C[i]; break; } }
    if(!isFinite(z)||z<=0||!row){ out.innerHTML='<p class="calc-error" role="alert">Enter an income above zero.</p>'; return; }
    var bund=bst(z);
    var einf=einfach(name,z);
    var h='<h2>Result</h2><div class="tablewrap"><table><tbody>';
    h+='<tr><th>Taxable income</th><td>'+chf(z)+'</td></tr>';
    h+='<tr><th>Direct federal tax</th><td>'+chf(bund)+'</td></tr>';
    if(einf===null){
      h+='<tr><th>Cantonal multiplier, '+name+'</th><td>'+row[2]+' % of the cantonal simple tax</td></tr>';
      if(row[3]===null){
        h+='<tr><th>Communal multiplier</th><td>none: the communal tax is included in the cantonal tax</td></tr>';
      } else {
        h+='<tr><th>Communal multiplier, '+row[1]+'</th><td>'+row[3]+' % of the same simple tax</td></tr>';
      }
      h+='</tbody></table></div>';
      h+='<p class="calc-note">This page does not carry the cantonal tariff of '+name+' yet, so it gives the two multipliers instead of a franc amount. Turning them into francs needs the canton\u2019s own tariff on this income, which is not the federal one. The official ESTV Swiss Tax Calculator adds all three levels: <a href="https://swisstaxcalculator.estv.admin.ch" rel="nofollow noopener" target="_blank">swisstaxcalculator.estv.admin.ch</a>.</p>';
    } else {
      var t=TARIFF[name]||{};
      var kf=(t.kf===undefined?row[2]:t.kf);
      var gf=(t.gf===undefined?row[3]:t.gf);
      var kant=einf*kf/100*(t.cf||1);
      var gem=gf===null?0:einf*gf/100;
      var tot=bund+kant+gem;
      h+='<tr><th>Cantonal simple tax, '+name+' 2026 tariff</th><td>'+chf(einf)+'</td></tr>';
      var klab=t.kl?t.kl:(row[2]+' % multiplier'+(t.cf?' less the 5 % cut for 2026':''));
      h+='<tr><th>Cantonal tax ('+klab+')</th><td>'+chf(kant)+'</td></tr>';
      if(row[3]===null){
        h+='<tr><th>Communal tax</th><td>included in the cantonal tax</td></tr>';
      } else {
        h+='<tr><th>Communal tax, '+row[1]+' ('+gf+' % multiplier)</th><td>'+chf(gem)+'</td></tr>';
      }
      h+='<tr class="total"><th>Total tax, '+name+'</th><td>'+chf(tot)+'</td></tr>';
      h+='<tr><th>Average rate on the income</th><td>'+(tot/z*100).toFixed(2)+' %</td></tr>';
      h+='</tbody></table></div>';
      h+='<p class="calc-note">Federal tax on the 2026 federal tariff, cantonal and communal tax on the canton\u2019s own 2026 tariff at the multipliers of the canton and its capital. Church tax is not included, and neither is the wealth tax. The cantonal deductions that produce a cantonal taxable income are not the federal ones, so this is the tax on the income you typed, not a full return.</p>';
    }
    if(bund===0){
      h+='<p class="calc-hint"><strong>No direct federal tax.</strong> The 2026 federal tariff starts above 15,200 CHF of taxable income.</p>';
    }
    out.innerHTML=h;
  }
  f.addEventListener("submit",run);
  f.addEventListener("input",function(){ if(out.innerHTML) run(); });
})();
</script>

  <h2>Three taxes, three masters</h2>
  <p>Income tax in Switzerland is collected three times over. The confederation has one tariff for the whole country. Each canton has its own tariff. Each commune then adds a percentage on top of the cantonal tax, and that percentage is the <em>Steuerfuss</em>.</p>
  <p>The consequence: two people on the same salary in the same situation pay different amounts, purely because they live in different communes. The gap can run to several thousand francs a year. The direct federal tax is usually the smallest of the three.</p>

  <h2>Which cantons the calculator can price</h2>
  <p>Twenty-two cantons have their own tariff in the calculator: Zürich, Bern, Luzern, Uri, Zug, Glarus, Obwalden, Nidwalden, Schaffhausen, Appenzell Ausserrhoden, Appenzell Innerrhoden, Aargau, St. Gallen, Solothurn, Basel-Stadt, Vaud, Geneva, Ticino, Graubünden, Thurgau, Neuchâtel and Jura, each from its cantonal tax law as the Federal Tax Administration prints it in the cantonal sheet for 2026. For those twenty-two the multipliers become francs. For the other 4 the calculator shows the federal tax and the two multipliers and says that the franc amount is missing, rather than estimating one. Four cantons stay out on purpose. Schwyz prints two tariffs, one for the canton and one for the communal base tax, and the calculator works with one tariff per canton. Freiburg and Wallis print a rate that rises inside each income class, and Basel-Landschaft prints a logarithmic formula. For those four the calculator shows the two multipliers and nothing else. Three of them need more than a band list: Vaud carries the 5 % cut of its cantonal base tax for the 2026 tax year, Geneva adds 48.5 centimes per franc and then takes 12 % off the cantonal tax, and Ticino works in categories with a top rate of 14 % for 2026 under art. 309g of its law, not the 14.5 % printed in its tariff table. Uri is the plainest of the twenty-two: a flat 7.1 % of the taxable income, with no bands at all.</p>
  <p>The tariff is the canton's own tariff on the taxable income you type in. The deductions that produce a cantonal taxable income are not the federal ones, and the wealth tax and the church tax are outside the figure.</p>
  <p>The comparison behind these figures, canton by canton and with the reason for the gap, is in <a href="https://paycheckbrief.github.io/ch/steuerfuss-vergleich-2026/">Steuerfuss und Tarif: derselbe Lohn, sechzehn Rechnungen</a>.</p>

  <h2>What that means for a calculator</h2>
  <p>Our <a href="https://paycheckbrief.github.io/ch/nettolohn-rechner/">Swiss net pay calculator</a> shows the social contributions and the federal tax. It deliberately shows no cantonal or communal tax, because every figure for those needs a home address. If you want the whole bill, use the official Swiss Tax Calculator from the Federal Tax Administration, which does count canton and commune.</p>

  <h2>Withholding tax</h2>
  <p>A foreign employee without a settlement permit does not pay income tax by invoice but through the salary: the employer deducts the withholding tax and passes it on. The rate depends on the canton, marital status, children and the size of the salary.</p>
  <p>At higher incomes, and after a longer stay, you are assessed on a return instead. Then a tax return is filed and the amount withheld is credited against it, which can mean a payment on account of the difference. Most people only notice in their second year.</p>

  <h2>Resident or non-resident: the rule that decides everything else</h2>
  <p>In Switzerland the permit decides how the tax is collected, not whether you owe it. Someone with a B or L permit is taxed at source on the salary; someone with a C settlement permit is assessed on a return from the start, like a Swiss national. Being taxed at source is a collection method, not a separate kind of tax.</p>
  <p>The other half of the question is where you are resident for tax purposes, and that is decided by the treaty with your home country. If you live in Germany and commute, the treaty gives your home country the first claim on the salary and Switzerland withholds a fixed percentage instead of the ordinary rate; our <a href="https://paycheckbrief.github.io/ch/grenzgaenger-besteuerung/">page on cross-border commuters</a> works that through. Live in Switzerland and you are taxed here on your worldwide income, with the three levels above applying to it.</p>
  <p>What that costs when you are on the wrong side is a return you did not expect and a payment on account: taxed at source during the year, assessed afterwards, with the difference settled in one direction or the other.</p>

  <h2>What the place you live is worth</h2>
  <p>A commune's multiplier is set in its own tax regulation and can change at a communal assembly. Whether a move pays is not only the multiplier: commuting time and rent count too. Running both addresses through the official calculator answers the tax half of that question in two minutes.</p>

  <h2>How the three levels interact</h2>
  <p>The federal tax follows a single tariff for the whole country, and on taxable income of 63,343 francs that is 770.69 francs a year. The cantonal tax follows the tariff of the canton you live in, and the commune adds a percentage of it.</p>
  <p>At a multiplier of 100 percent of the cantonal tax, the communal charge doubles the cantonal bill; at 120 percent it adds a fifth.</p>
  <p>That explains why moving across a cantonal border can do more for your finances than a pay rise. A 20 percentage point difference in the multiplier is not rare, and at middle incomes it quickly runs to several thousand francs a year.</p>

  <h2>What withholding tax does differently</h2>
  <p>A foreign employee without a settlement permit pays through the salary rather than by invoice. The employer deducts it and passes it to the canton. The rate sits in a tariff the canton maintains, and it depends on marital status, children and salary.</p>
  <p>The decisive difference is that withholding is not final. Above 120,000 francs of salary, or where there is wealth or other income, a full return is required. The amount withheld is then credited, and a further payment can follow.</p>
  <p>With a C settlement permit, by contrast, you are assessed on a return from the start. Withholding tax is therefore not a tax of its own but a collection procedure for a defined group of people.</p>

  <h2>Five common mistakes</h2>
  <p><strong>One:</strong> treating the net figure from a calculator as final. Canton and commune are missing from it.</p>
  <p><strong>Two:</strong> assuming the canton has one flat rate. It has a tariff, and the commune sets its multiplier on top.</p>
  <p><strong>Three:</strong> treating withholding as final. At a high salary or with other assets, the assessment follows.</p>
  <p><strong>Four:</strong> carrying on with the old canton's tariff after a move. Liability follows where you live at the end of the period.</p>
  <p><strong>Five:</strong> forgetting the church tax. It is regulated by the canton and falls only on members of a recognised church.</p>

  <h2>Questions people ask</h2>
  <p><strong>Why does the calculator show no cantonal tax?</strong> Because it would need a home address. It shows the social contributions and the federal tax, which are the same across the country.</p>
  <p><strong>Who pays withholding tax?</strong> Foreign employees without a settlement permit, normally with a B or L permit, and cross-border commuters under the rules of the treaty that applies to them.</p>
  <p><strong>When is withholding replaced by an assessment?</strong> When the gross salary passes a cantonal threshold, or when there is relevant wealth or income beside the salary. The threshold differs by canton.</p>
  <p><strong>Do I pay Swiss tax as a cross-border commuter?</strong> That depends on the treaty with your country of residence. Germany has one rule, France another. This page gives no rates, because they differ by treaty.</p>
  <p><strong>What is the multiplier?</strong> The percentage of the cantonal tax that the commune adds. At 100 percent the communal tax equals the cantonal tax.</p>
  <p><strong>Where do I find the total?</strong> In the official Swiss Tax Calculator from the Federal Tax Administration, which adds confederation, canton and commune together.</p>

  <h2>Where to go next</h2>
  <p>Social contributions and federal tax: <a href="https://paycheckbrief.github.io/ch/nettolohn-rechner/">the Swiss net pay calculator</a>. The federal tariff: <a href="https://paycheckbrief.github.io/ch/bundessteuer-tarif-2026/">federal tax bands 2026</a>. The contributions in detail: <a href="https://paycheckbrief.github.io/ch/sozialversicherungen-2026/">social insurance 2026</a>. One salary worked through: <a href="https://paycheckbrief.github.io/ch/70000-franken-brutto-netto/">70,000 francs gross to net</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
  <h2>Sources</h2>
  <ul>
    <li>Federal Tax Administration (ESTV), tariffs for the direct federal tax: <a href="https://www.estv.admin.ch" rel="nofollow noopener" target="_blank">estv.admin.ch</a></li>
    <li>ESTV, Swiss Tax Calculator, the official calculator for federal, cantonal and communal tax: <a href="https://swisstaxcalculator.estv.admin.ch" rel="nofollow noopener" target="_blank">swisstaxcalculator.estv.admin.ch</a></li>
    <li>ESTV, cantonal sheets (Kantonsblätter) of the tax documentation, 2026: Zürich <a href="https://www.estv2.admin.ch/stp/kb/zh-de.pdf" rel="nofollow noopener" target="_blank">zh-de.pdf</a>, Bern <a href="https://www.estv2.admin.ch/stp/kb/be-de.pdf" rel="nofollow noopener" target="_blank">be-de.pdf</a>, Aargau <a href="https://www.estv2.admin.ch/stp/kb/ag-de.pdf" rel="nofollow noopener" target="_blank">ag-de.pdf</a>, Basel-Stadt <a href="https://www.estv2.admin.ch/stp/kb/bs-de.pdf" rel="nofollow noopener" target="_blank">bs-de.pdf</a>, St. Gallen <a href="https://www.estv2.admin.ch/stp/kb/sg-de.pdf" rel="nofollow noopener" target="_blank">sg-de.pdf</a>, Luzern <a href="https://www.estv2.admin.ch/stp/kb/lu-de.pdf" rel="nofollow noopener" target="_blank">lu-de.pdf</a>, Solothurn <a href="https://www.estv2.admin.ch/stp/kb/so-de.pdf" rel="nofollow noopener" target="_blank">so-de.pdf</a>, Waadt <a href="https://www.estv2.admin.ch/stp/kb/vd-fr.pdf" rel="nofollow noopener" target="_blank">vd-fr.pdf</a>, Genf <a href="https://www.estv2.admin.ch/stp/kb/ge-fr.pdf" rel="nofollow noopener" target="_blank">ge-fr.pdf</a>, Tessin <a href="https://www.estv2.admin.ch/stp/kb/ti-it.pdf" rel="nofollow noopener" target="_blank">ti-it.pdf</a>, Zug <a href="https://www.estv2.admin.ch/stp/kb/zg-de.pdf" rel="nofollow noopener" target="_blank">zg-de.pdf</a>, Glarus <a href="https://www.estv2.admin.ch/stp/kb/gl-de.pdf" rel="nofollow noopener" target="_blank">gl-de.pdf</a>, Obwalden <a href="https://www.estv2.admin.ch/stp/kb/ow-de.pdf" rel="nofollow noopener" target="_blank">ow-de.pdf</a>, Schaffhausen <a href="https://www.estv2.admin.ch/stp/kb/sh-de.pdf" rel="nofollow noopener" target="_blank">sh-de.pdf</a>, Uri <a href="https://www.estv2.admin.ch/stp/kb/ur-de.pdf" rel="nofollow noopener" target="_blank">ur-de.pdf</a>, Graubünden <a href="https://www.estv2.admin.ch/stp/kb/gr-de.pdf" rel="nofollow noopener" target="_blank">gr-de.pdf</a>, Thurgau <a href="https://www.estv2.admin.ch/stp/kb/tg-de.pdf" rel="nofollow noopener" target="_blank">tg-de.pdf</a>, Nidwalden <a href="https://www.estv2.admin.ch/stp/kb/nw-de.pdf" rel="nofollow noopener" target="_blank">nw-de.pdf</a>, Appenzell Innerrhoden <a href="https://www.estv2.admin.ch/stp/kb/ai-de.pdf" rel="nofollow noopener" target="_blank">ai-de.pdf</a>, Appenzell Ausserrhoden <a href="https://www.estv2.admin.ch/stp/kb/ar-de.pdf" rel="nofollow noopener" target="_blank">ar-de.pdf</a>, Neuenburg <a href="https://www.estv2.admin.ch/stp/kb/ne-fr.pdf" rel="nofollow noopener" target="_blank">ne-fr.pdf</a>, Jura <a href="https://www.estv2.admin.ch/stp/kb/ju-fr.pdf" rel="nofollow noopener" target="_blank">ju-fr.pdf</a>, each with the tariff for single taxpayers valid from tax period 2026</li>
    <li>ESTV, Steuersatz und Steuerfuss, section 3.4.1, cantonal and municipal multipliers in the cantonal capitals 2026: <a href="https://www.estv2.admin.ch/stp/ds/e-steuersatz-steuerfuss-de.pdf" rel="nofollow noopener" target="_blank">estv2.admin.ch (PDF)</a>. Zug, Appenzell Innerrhoden and Solothurn carry a star in that document: their multipliers are the 2025 values, and the ESTV does not print newer ones there.</li>
    <li>Federal Social Insurance Office (BSV), contributions to the social insurance schemes: AHV 4.35%, IV 0.7%, EO 0.25%, ALV 1.1% up to an insured salary of 148,200 francs, with average values of 7.9% for the occupational pension and 1.06% for non-occupational accident insurance: <a href="https://www.bsv.admin.ch" rel="nofollow noopener" target="_blank">bsv.admin.ch</a></li>
  </ul>
  <p class="calc-hint">Every figure on this page was read from these sources on 10 December 2026.</p>
  <p class="reviewed">This is general information, not tax advice. Your canton, your commune and your permit decide your case.</p>
  </div>
  </section>
"""


def main():
    tpl = io.open(os.path.join(ROOT, TEMPLATE), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + BODY + '  </div>\n</section>\n</main>\n\n' + footer
    path = os.path.join(ROOT, PAGE)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
