#!/usr/bin/env python3
"""Rewrite ch/grenzgaenger-besteuerung/ in English, for the reader it is for.

Run from the repository root:  python3 scripts/build-en-ch-grenzgaenger.py

The page was German, which meant the only page on this site about a German
resident working in Switzerland could not be read by most of the people who
need it. Same URL, same calculator, same figures, English text, and a section
that separates the German residence test from the treaty day count.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "ch/grenzgaenger-besteuerung/index.html"
TEMPLATE = "ch/nettolohn-rechner/index.html"
UPDATED = "11 December 2026"
URL = "https://paycheckbrief.github.io/ch/grenzgaenger-besteuerung/"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cross-border commuters in Switzerland: the 4.5% and where the salary is taxed 2026 | Paycheck Brief</title>
<meta name="description" content="For a German resident working in Switzerland: who counts as a cross-border commuter, the 4.5% deduction under Article 15a, where the salary is really taxed, and what the German residence test actually says.">
<link rel="canonical" href="{URL}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Cross-border commuters in Switzerland: the 4.5% and where the salary is taxed">
<meta property="og:description" content="Who counts as a cross-border commuter, why Switzerland withholds 4.5%, where the salary is taxed, and the German residence test in full.">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Cross-border commuters in Switzerland: the 4.5% and where the salary is taxed", "url": "{URL}", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Countries", "item": "https://paycheckbrief.github.io/countries/"}, {"@type": "ListItem", "position": 3, "name": "Switzerland", "item": "https://paycheckbrief.github.io/ch/"}, {"@type": "ListItem", "position": 4, "name": "Cross-border commuters", "item": "{URL}"}]}</script>
</head><body>
""".replace("{URL}", URL)

BODY = """
<nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/ch/">Switzerland</a> <span>/</span> <span aria-current="page">Cross-border commuters</span></nav>
  <h1><svg viewBox="0 0 32 32" aria-hidden="true" focusable="false" style="height:.62em;width:auto;vertical-align:-.04em;margin-right:.35em;border-radius:2px;box-shadow:0 0 0 1px rgba(0,0,0,.08)"><rect width="32" height="32" fill="#d52b1e"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#fff"/></svg>Cross-border commuters: where a German resident's Swiss salary is taxed</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Updated <time datetime="2026-12-11">11 December 2026</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">If you live in Germany and work in Switzerland, Switzerland withholds 4.5 percent of the salary and Germany taxes it at home. Here is who that applies to, what the deduction is and is not, and which of the two countries has the first claim.</p>
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Gross salary a year (CHF)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="5000" value="95000">
      </label>
    </div>
    <button type="submit" class="calc-go">Work out the 4.5% deduction</button>
  </form>
  <div id="out" class="calc-out single-col" hidden></div>
  <p class="calc-hint">The calculator shows the Swiss side only: the 4.5 percent withheld at source under Article 15a of the treaty. The German tax on top depends on your whole income and is not estimated here.</p>
</div>
<script>
(function(){
  function chf(x){var neg=x<0;var p=Math.abs(x).toFixed(2).split('.');p[0]=p[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,"'");return 'CHF '+(neg?'-':'')+p[0]+'.'+p[1];}
  function row(k,v){return '<tr><th>'+k+'</th><td>'+v+'</td></tr>';}
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function showErr(){
    var inp=document.querySelector('#calcform input[type=number]');
    if(inp){inp.classList.add('pb-invalid');inp.setAttribute('aria-invalid','true');}
    out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Enter a number above zero to see the result.</p>';
    out.hidden=false;
  }
  function run(ev){
    if(ev) ev.preventDefault();
    var b=parseFloat(document.getElementById('brutto').value)||0;
    if(b<=0){showErr();return;}
    var q=b*0.045;
    var h='<h2>Swiss side</h2><div class="tablewrap"><table><tbody>';
    h+=row('Gross salary',chf(b));
    h+='<tr class="total"><th>Withholding at 4.5% (deducted at source)</th><td>'+chf(q)+'</td></tr>';
    h+=row('Salary after that deduction',chf(b-q));
    h+='</tbody></table></div>';
    h+='<p class="calc-hint">That is not the whole tax bill. The salary is taxable in Germany, at a rate set by your total income, and the 4.5 percent is credited against it.</p>';
    out.innerHTML=h;out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){if(!out.hidden)run();});
})();
</script>

  <h2>Who counts as a cross-border commuter</h2>
  <p>Article 15a of the treaty between Switzerland and Germany sets four conditions, and all four have to hold: you live in one of the two countries and work in the other, the work is dependent employment, you return to your home after each working period, and you spend no more than 60 days a year away from home without returning.</p>
  <p>The return has to be regular, and in practice it is asked for on at least 20 percent of your contractual working days. Fail it, for example by working permanently at a client's site, and you fall out of the commuter rule and are taxed under the general rules, which can mean a higher deduction at source.</p>

  <h2>Where the salary is taxed</h2>
  <p>For a commuter the country where you live has the first claim, so Germany. Switzerland withholds 4.5 percent of the gross and Germany credits that amount. The Swiss salary still counts towards the rate Germany applies to the rest of your income even though it is not itself in the German tax base, which is the progression method, and it is why a second income pushes your other income into a higher band.</p>
  <p>Social contributions are a different question and are usually paid where you work, so in Switzerland: AHV, IV, EO, ALV and the compulsory accident insurance. German pension contributions stay out of it, and an AHV entitlement builds up instead.</p>

  <h2>Resident or non-resident: the rule that decides everything else</h2>
  <p>Two separate tests sit behind this page, and mixing them up is the usual mistake. The German one decides whether Germany taxes you on your worldwide income: you are fully taxable there if you have a home available to you, or if you have your habitual abode in Germany, which a continuous stay of more than six months establishes from the first day.</p>
  <p>The treaty one decides which country may tax this particular salary, and it is not a residence test. Article 15a gives the residence state the first claim only for someone who meets the four commuter conditions. If you do not meet them, the general rule applies, and the Swiss withholding is then the ordinary rate for your situation rather than 4.5 percent.</p>
  <p>What that costs when you are on the wrong side is cash and paperwork: a higher amount withheld in Switzerland during the year, and a German return that still has to reconcile it. The deduction is not a final tax in either case.</p>

  <h2>What changes from canton to canton</h2>
  <p>The 4.5 percent is federal law and the same everywhere. What differs is the office that collects it, and whether you have to register at your place of residence and file a return. Working in a high-tax canton changes little for a commuter, because Switzerland withholds only the 4.5 percent and the cantonal tax does not reach you.</p>
  <p>On the German side you need the residence certificate Gre-1 a from the Swiss Federal Tax Administration for the reduced deduction to be recognised. Without that form the ordinary withholding rate is taken instead.</p>

  <h2>A worked example</h2>
  <p>Take a gross salary of 80,000 francs with a Swiss employer and a home in Germany.</p>
  <p><strong>Step 1, the Swiss deduction:</strong> 4.5 percent of 80,000 is 3,600 francs a year, or 300 francs a month.</p>
  <p><strong>Step 2, social insurance:</strong> AHV, IV, EO and unemployment insurance come off as well, at the same rates as for anyone else working in Switzerland.</p>
  <p><strong>Step 3, the German tax:</strong> the salary is taxed in Germany and the 3,600 francs are credited against it. How much German tax is due depends on your total income, including income from other sources.</p>
  <p><strong>Step 4, the result:</strong> Switzerland keeps 3,600 francs, Germany credits them, and the salary is not taxed twice. The bill, though, arises at home.</p>

  <h2>What the 4.5 percent is not</h2>
  <p>It is not a final payment and not a social contribution. On a salary of 60,000 francs it is 2,700 francs a year, withheld and paid over by the Swiss employer, and credited against the German tax. Read the deduction as the final burden and you understate the bill by the whole German share.</p>
  <p>It is also no substitute for the return. Without a German return the credit does not happen, and the deduction becomes an extra cost rather than an advance payment.</p>
  <p>In practice that means looking at the two sides separately: the Swiss deduction as an advance, the German tax as the actual burden. Knowing only one of the two numbers is planning with half the picture, and on a move or a job change that is the expensive mistake.</p>

  <h2>Five common mistakes</h2>
  <p><strong>One:</strong> assuming the 4.5 percent settles the tax. It is an advance; the return follows in Germany.</p>
  <p><strong>Two:</strong> ignoring the day rule. If you do not return home regularly you fall out of the commuter rule.</p>
  <p><strong>Three:</strong> not checking home-office days. They count towards the return, and too many can break the rule.</p>
  <p><strong>Four:</strong> confusing social contributions with tax. AHV contributions are not credited; they are contributions.</p>
  <p><strong>Five:</strong> leaving a mid-year change of residence out of it. The rule applies day by day, not to the year as a whole.</p>

  <h2>Questions people ask</h2>
  <p><strong>How much is withheld in Switzerland?</strong> 4.5 percent of the gross salary under Article 15a of the treaty, once the commuter conditions are met.</p>
  <p><strong>Where do I file?</strong> In Germany, where you live. The Swiss deduction is credited there.</p>
  <p><strong>Does this apply to French and Italian commuters?</strong> No. France and Italy have their own treaties with different rules. This page covers Germany only.</p>

  <section id="sources" class="page">
  <div class="wrap">
  <h2>Sources</h2>
  <ul>
    <li>Swiss Federal Tax Administration (ESTV), residence certificate for cross-border commuters Gre-1 a, the form that authorises the reduced deduction under Article 15a paragraph 1 sentence 3 of the Germany/Switzerland treaty: <a href="https://www.estv.admin.ch/dam/de/sd-web/Sb9Ofgpkg3np/int-laender-de-dba-gre-1-abc-de.pdf" rel="nofollow" target="_blank">estv.admin.ch (PDF)</a></li>
    <li>Treaty between the Swiss Confederation and the Federal Republic of Germany for the avoidance of double taxation, Article 15a (cross-border commuters): 4.5 percent of the gross salary withheld by the work state, first taxing right with the residence state: <a href="https://www.fedlex.admin.ch/eli/cc/1972/3072_3123_2814/de" rel="nofollow" target="_blank">fedlex.admin.ch (SR 0.672.913.62)</a></li>
    <li>German residence test: &sect; 1 of the Income Tax Act (unlimited liability on a domicile or habitual abode) and &sect;&sect; 8 and 9 of the Fiscal Code, the latter in the Federal Ministry of Finance's official text at <a href="https://amtliche-handbuecher.bundesfinanzministerium.de/ao/2026/Abgabenordnung/Erster-Teil/Zweiter-Abschnitt/Paragraf-9/inhalt.html" rel="nofollow" target="_blank">amtliche-handbuecher.bundesfinanzministerium.de</a></li>
  </ul>
  <p class="calc-hint">Every figure on this page was read from these documents on 11 December 2026.</p>
  <p class="reviewed">This is general information, not tax advice. The binding answer comes from the tax office responsible for your case.</p>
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
