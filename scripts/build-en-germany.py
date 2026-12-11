#!/usr/bin/env python3
"""
Create germany/index.html: one English page for people who work in Germany and
are not German.

Run from the repository root:  python3 scripts/build-en-germany.py

Not a translation of /de/. The German pages are written for a German employee;
this page is written for someone with a foreign passport, possibly a foreign
employer, a home country to answer to, and questions about registration, tax
residency and double taxation. Same rates, different questions.

The rates are the ones already published on the German pages of this site. The
calculator is the engine from /de/nettolohn-rechner/, turned into a function so
it can run on this page too. Nothing here invents a figure.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "germany/index.html"
UPDATED = "11 December 2026"
URL = "https://paycheckbrief.github.io/germany/"

ENGINE_JS = r"""
function deNetto(o){
  var BBG_KV=69750, BBG_RV=101400;
  var b=o.brutto, zu=(o.zusatz===undefined?2.9:o.zusatz), kl=o.klasse||'I';
  var sn=(o.land==='sn'), klos=!!o.kinderlos, kir=o.kirche||0;
  function tarif(z){
    z=Math.floor(z);
    if(z<=12348) return 0;
    if(z<=17799){var y=(z-12348)/10000; return (914.51*y+1400)*y;}
    if(z<=69878){var q=(z-17799)/10000; return (173.10*q+2397)*q+1034.87;}
    if(z<=277825) return 0.42*z-11135.63;
    return 0.45*z-19470.38;
  }
  var bkv=Math.min(b,BBG_KV), brv=Math.min(b,BBG_RV);
  var kv=bkv*(7.3+zu/2)/100;
  var pv=bkv*((sn?2.3:1.8)+(klos?0.6:0))/100;
  var rv=brv*0.093, av=brv*0.013;
  var sv=kv+pv+rv+av;
  var zve=Math.max(0,b-sv-1230-36);
  var st=Math.floor(tarif(kl==='III'?zve/2:zve)*(kl==='III'?2:1));
  var kist=st*kir/100;
  var netto=b-sv-st-kist;
  return {kv:kv,pv:pv,rv:rv,av:av,sv:sv,zve:zve,tax:st,kirche:kist,
          net:netto,month:netto/12};
}
"""

UI_JS = r"""
(function(){
  function eur(x){return x.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2})+'\u00a0\u20ac';}
  function row(k,v,cls){return '<tr'+(cls?' class="'+cls+'"':'')+'><td data-label="Item">'+k+'</td><td data-label="Per year">'+v+'</td></tr>';}
  var f=document.getElementById('calcform'), out=document.getElementById('out');
  function read(id, fallback){var el=document.getElementById(id); return el?el:fallback;}
  function run(ev){
    if(ev) ev.preventDefault();
    var inp=document.getElementById('brutto');
    var b=parseFloat(String(inp.value).replace(',','.'));
    if(!isFinite(b)||b<=0){
      inp.classList.add('pb-invalid'); inp.setAttribute('aria-invalid','true');
      out.innerHTML='<p class="calc-error" role="alert" style="color:var(--err);font-weight:600;margin:8px 0">Enter a gross salary above zero.</p>';
      out.hidden=false; return;
    }
    inp.classList.remove('pb-invalid'); inp.removeAttribute('aria-invalid');
    var r=deNetto({brutto:b, zusatz:parseFloat(document.getElementById('zusatz').value)||2.9,
                   klasse:document.getElementById('klasse').value,
                   land:document.getElementById('land').value,
                   kinderlos:document.getElementById('kinderlos').checked,
                   kirche:parseFloat(document.getElementById('kirche').value)||0});
    var h='<h2 class="sr-only">Result</h2><div class="tablewrap"><table data-stack><thead><tr><th>Item</th><th>Per year</th></tr></thead><tbody>';
    h+=row('Health insurance (7.3% + half the additional contribution)','&minus;'+eur(r.kv));
    h+=row('Long-term care insurance','&minus;'+eur(r.pv));
    h+=row('Pension insurance (9.3%)','&minus;'+eur(r.rv));
    h+=row('Unemployment insurance (1.3%)','&minus;'+eur(r.av));
    h+=row('Your social contributions in total','&minus;'+eur(r.sv));
    h+=row('Taxable income after the standard allowances',eur(r.zve));
    h+=row('Income tax','&minus;'+eur(r.tax));
    if(r.kirche>0) h+=row('Church tax','&minus;'+eur(r.kirche));
    h+='</tbody></table></div>';
    h+='<p class="calc-big"><strong>'+eur(r.net)+'</strong> net a year, <strong>'+eur(r.month)+'</strong> a month.</p>';
    h+='<p class="calc-hint"><strong>The tax class is what makes this number.</strong> A colleague on class III takes home more on exactly the same salary and owes the same tax at the end of the year, because the class spreads the bill across the year rather than changing it.</p>';
    h+='<p class="calc-hint">Employee side only, tax class I unless you picked another, solidarity surcharge not applicable at these incomes, and no allowance for children beyond the care-insurance rate. Employer cost is not included.</p>';
    out.innerHTML=h; out.hidden=false;
  }
  f.addEventListener('submit',run);
  f.addEventListener('input',function(){ if(!out.hidden) run(); });
  run();
})();
"""

CALC = """
  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Gross salary per year (&euro;)
        <input type="number" id="brutto" inputmode="decimal" min="0" step="500" value="45000">
      </label>
      <label>Tax class
        <select id="klasse"><option>I</option><option>II</option><option>III</option><option>IV</option><option>V</option><option>VI</option></select>
      </label>
      <label>Health insurance additional contribution (%)
        <input type="number" id="zusatz" inputmode="decimal" min="0" max="4" step="0.1" value="2.9">
      </label>
      <label>Federal state
        <select id="land"><option value="other">Any other state</option><option value="sn">Saxony</option></select>
      </label>
    </div>
    <label class="calc-check"><input type="checkbox" id="kinderlos" checked> No children (care insurance surcharge)</label>
    <label class="calc-check">Church tax <input type="number" id="kirche" min="0" max="9" step="1" value="0" style="width:5em"> % of income tax</label>
    <button type="submit" class="calc-go">Work out the net</button>
    <div class="calc-steps">
      <strong>What this does</strong>
      <ol>
        <li>Social contributions come off the gross first.</li>
        <li>Then the two standard allowances, 1,230 and 36 euro.</li>
        <li>The 2026 tariff is applied band by band.</li>
        <li>The rest is what reaches your account.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Employee side only. Tax class I by default, average additional contribution of 2.9%, no children. The rates are the 2026 ones published on this site.</p>
</div>
"""


BODY = """
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/countries/">Countries</a> <span>/</span> <span aria-current="page">Germany</span></nav>
  <h1>Income tax in Germany for expats 2026</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">11 December 2026</time></span>
      <span>9 min read</span>
    </div>
  <p class="lede">For people who work in Germany and are not German: what you pay on a German salary in 2026, the bands and contributions, what changes when you are not a citizen, and how the treaty with your home country decides who taxes what. The calculator uses the same 2026 rates as our German pages.</p>
{CALC}
<script>
{ENGINE}
</script>
<script>
{UI}
</script>

  <h2>The rates you are working with in 2026</h2>
  <p>Four things come off a German salary, in this order: income tax, the solidarity surcharge, church tax if you are in a church that levies it, and social insurance. Only the first is progressive.</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Item</th><th>2026</th></tr></thead>
    <tbody>
      <tr><td data-label="Item">Tax-free allowance (Grundfreibetrag)</td><td data-label="2026">12,348 &euro;</td></tr>
      <tr><td data-label="Item">First band, 20% rising</td><td data-label="2026">to 17,799 &euro;</td></tr>
      <tr><td data-label="Item">Second band, 30% rising</td><td data-label="2026">to 69,878 &euro;</td></tr>
      <tr><td data-label="Item">Third band, 42%</td><td data-label="2026">to 277,825 &euro;</td></tr>
      <tr><td data-label="Item">Top band, 45%</td><td data-label="2026">above that</td></tr>
      <tr><td data-label="Item">Health insurance, employee share</td><td data-label="2026">7.3% plus half the fund's additional contribution</td></tr>
      <tr><td data-label="Item">Long-term care, employee share</td><td data-label="2026">1.8%, plus 0.6% if you have no children</td></tr>
      <tr><td data-label="Item">Pension and unemployment, employee share</td><td data-label="2026">9.3% and 1.3%</td></tr>
      <tr><td data-label="Item">Ceiling for health and care contributions</td><td data-label="2026">69,750 &euro; a year</td></tr>
      <tr><td data-label="Item">Ceiling for pension and unemployment</td><td data-label="2026">101,400 &euro; a year</td></tr>
      <tr><td data-label="Item">Standard allowances before the tariff</td><td data-label="2026">1,230 &euro; and 36 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>Above the ceilings the contribution stops growing while the tax does not, which is why a salary of 90,000 euro and one of 110,000 euro are further apart in net terms than the gross numbers suggest. The exact bands and the arithmetic behind them are on our <a href="https://paycheckbrief.github.io/de/einkommensteuer-tarif-2026/">German tariff page</a>.</p>

  <h2>Resident or non-resident: the rule that decides everything else</h2>
  <p>Germany taxes you on your worldwide income if you are resident here, and the German test has two separate limbs. You are resident if you have a home available to you in Germany: a flat you keep and can use is enough, whatever the calendar says about days. You are also resident if you have your habitual abode here, which the Fiscal Code defines as a stay that shows you are not just passing through, and it adds that a continuous stay of more than six months counts from the first day, with short interruptions ignored.</p>
  <p>Both limbs are German law, not the treaty. The 183 days people quote is a third thing and is not a residence test at all: Article 15 of the OECD Model Convention uses a 183-day count only to decide whether the country where you work may tax the salary of someone who is resident in the other country. Treating it as the residence rule is behind most of the bad advice on this subject, including some of ours before this page was corrected.</p>
  <p>If neither limb applies you are usually a limited taxpayer: Germany taxes only the income that comes from Germany, and your home country taxes the rest.</p>
  <p>The difference is not academic. A limited taxpayer cannot normally claim the allowances a resident gets, cannot file jointly with a spouse, and cannot offset foreign income. If your assignment in Germany is short, the treaty with your home country and the number of days you spend here decide the outcome far more than any withholding rate.</p>
  <p>Two practical steps come first when you arrive: register your address with the local registration office, and keep the tax identification number they issue. Payroll cannot run without it, and it follows you for life even if you leave and come back.</p>

  <h2>Your tax class is not your tax rate</h2>
  <p>Your employer withholds tax according to your tax class. A single employee arriving from abroad is normally class I. Married couples can choose between class IV and IV, or class III and V, and the choice moves money between the two payslips over the year; it does not change the tax on the year as a whole, which is settled when you file. Class VI is for a second job and has no allowance at all.</p>
  <p>This is the single most common misunderstanding among people who have just arrived: a colleague on class III takes home more each month on the same salary, and at the end of the year the two of them owe the same tax. Our <a href="https://paycheckbrief.github.io/de/lohnsteuerklassen-und-kirchensteuer/">page on the tax classes</a> goes through the combinations.</p>

  <h2>If your employer is not German</h2>
  <p>A German employer withholds through German payroll and the question is simple. A foreign employer is where it gets complicated: if you live and work in Germany, German tax is generally due on that employment income even though no German payroll exists, and you pay it through a return rather than through withholding. Whether your employer has to register a German payroll presence, and whether social insurance is paid here or in your home country, depends on how long you are posted and on the social security coordination rules rather than on the tax treaty.</p>
  <p>If you are posted to Germany for a limited period by a foreign employer, ask for the certificate that documents which country's social security applies before you start, not after. Getting it wrong is expensive and slow to unwind.</p>

  <h2>Living in one country and working in another</h2>
  <p>Cross-border commuters are the group the treaties were written for. If you live in France, Belgium, the Netherlands, Luxembourg, Austria, Switzerland, Poland, the Czech Republic or Denmark and work in Germany, the treaty decides which country taxes the salary, and the answer differs by border rather than following one pattern.</p>
  <p>With Switzerland the country where you live keeps the primary right to tax the salary and Switzerland withholds 4.5 percent at source under Article 15a of that treaty; our <a href="https://paycheckbrief.github.io/ch/grenzgaenger-besteuerung/">page on German-Swiss commuters</a> works that through. With Luxembourg the salary stays taxable where you work, and telework days count against a 34-day threshold for residents of Germany, Belgium and France, as our <a href="https://paycheckbrief.github.io/lu/frontaliers/">Luxembourg cross-border page</a> sets out. For the other borders the common pattern is the place of work with a daily-return rule for commuters, and several of those treaties have been renegotiated since remote work became normal, so the details differ from country to country.</p>
  <p>Do not assume your neighbour's arrangement applies to you. The same commute across a different border can produce a different answer, and the answer can change with the number of days you work from home.</p>

  <h2>Double taxation: what the treaty actually does</h2>
  <p>Germany has a double taxation agreement, a Doppelbesteuerungsabkommen or DBA, with well over ninety countries. The Federal Ministry of Finance publishes the current list, and it is the only list worth checking for whether a treaty exists with your country.</p>
  <p>This page gives no treaty rate for any country, because the rate is not the point and a wrong one would be worse than none. What it can do is name the article your case turns on. For employment income that is normally Article 15 of the OECD Model Convention, which most German treaties follow: the country where you work may tax the salary once you are there more than 183 days in the fiscal year, or when the employer is resident there, or when a permanent establishment there bears the cost.</p>
  <p>What a treaty does is divide the right to tax. For employment income the usual pattern is that the country where you physically work taxes the salary, with an exception for short assignments and for cross-border commuters. Where both countries end up with a claim, the treaty removes the double charge in one of two ways: the home country exempts the income and gives up its tax on it, or it taxes it and credits the German tax against its own bill. Which of the two applies depends on the treaty and on the type of income, and it changes the answer completely: under a credit system your German tax reduces a bill you still have to file, under an exemption you may owe nothing at home but lose the allowance.</p>
  <p>This page gives no rates for any treaty, because the rate is not the point and a wrong one would be worse than none. What you need from your own tax office is the certificate of residence that proves where you are taxable, and the treaty article that applies to your income. Ask for both before you sign a contract that pays you in two countries.</p>

  <h2>Filing at home while you live here</h2>
  <p>Whether you still have to file in your home country depends on your citizenship and on your home country's rules, not on Germany. The clearest case is the United States, which taxes its citizens on worldwide income wherever they live, so an American in Germany files in both places and uses the treaty and the foreign tax credit to avoid paying twice. Most other countries tax residence rather than citizenship, so leaving usually ends the obligation, with exceptions for income from property or investments you kept behind.</p>
  <p>Germany itself expects a return from you in some situations even when tax is already withheld, for example if you have income from more than one employer, if you claim expenses above the standard allowances, or if you are a limited taxpayer with German income.</p>

  <h2>Five mistakes expats make in the first year</h2>
  <p><strong>1. Reading the withholding as the final bill.</strong> The monthly figure is an estimate. What you owe is settled on the year.</p>
  <p><strong>2. Assuming the 183 days is a free pass.</strong> Having a home available in Germany can make you resident from day one, whatever the day count says.</p>
  <p><strong>3. Not registering, or losing the tax ID.</strong> Without it payroll cannot run correctly and the first payslip is wrong.</p>
  <p><strong>4. Claiming treaty relief without the paperwork.</strong> The exemption or the credit is applied when you show the certificate, not when you explain the situation.</p>
  <p><strong>5. Forgetting the home country's filing.</strong> A German return does not replace a home-country return for anyone whose home country taxes citizenship or worldwide income.</p>

  <h2>Questions people actually ask</h2>
  <p><strong>How much tax do I pay on a German salary of 45,000 euro?</strong> With the standard assumptions on this page, the calculator above shows it. That salary is below both contribution ceilings, so every euro is fully charged for social insurance.</p>
  <p><strong>Do I pay German tax if I am here for less than six months?</strong> Usually only on German-source income, as a limited taxpayer. Having a home available here can change that, and the treaty decides how your home country treats the rest.</p>
  <p><strong>Is the solidarity surcharge still charged?</strong> Only on income tax above a threshold that most salaries never reach. For ordinary salaries it is zero, which is why the calculator does not add it.</p>
  <p><strong>Can I claim the German allowances as a foreigner?</strong> As a resident, the standard allowances and the tariff apply to you exactly as they do to a German employee. As a limited taxpayer, generally not.</p>
  <p><strong>What is the church tax?</strong> A surcharge on income tax, 8 or 9 percent depending on the state, paid only by members of a church that levies it. Leaving the church ends it; it is not automatic for anyone else.</p>
  <p><strong>Does my foreign employer have to pay German social insurance?</strong> It depends on the length of the posting and the coordination rules, not on the tax treaty. Get the certificate that states which system applies before you start.</p>
  <p><strong>Will Germany tax my savings and investments abroad?</strong> As a resident, worldwide income is in scope, with the treaty deciding how the other country's tax is treated. This page covers salary only.</p>

  <h2>Where to go next</h2>
  <p>If you are still deciding which country, or moving between two of them, start with <a href="https://paycheckbrief.github.io/expats/">working in Europe</a>, which puts the residence question and the treaty question in the order they are decided and links every country page on this site.</p>
  <p>The German pages behind this one: <a href="https://paycheckbrief.github.io/de/nettolohn-rechner/">the net pay calculator in German</a>, <a href="https://paycheckbrief.github.io/de/einkommensteuer-tarif-2026/">the 2026 tariff band by band</a>, <a href="https://paycheckbrief.github.io/de/sozialversicherungsbeitraege-2026/">the social contribution rates</a>, <a href="https://paycheckbrief.github.io/de/lohnsteuerklassen-und-kirchensteuer/">tax classes and church tax</a>, and <a href="https://paycheckbrief.github.io/de/45000-euro-brutto-netto/">45,000 euro worked through in full</a>.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources</h2>
    <p>Tariff and allowances: Bundesministerium der Finanzen, Lohnsteuer-Handbuch 2026, &sect; 32a EStG, at <a href="https://lsth.bundesfinanzministerium.de" rel="nofollow noopener" target="_blank">lsth.bundesfinanzministerium.de</a>. Contribution rates and ceilings: Sozialversicherungsrechengr&ouml;&szlig;en-Verordnung 2026 at <a href="https://www.bmas.de" rel="nofollow noopener" target="_blank">bmas.de</a>, and the contribution rates at <a href="https://www.bundesgesundheitsministerium.de" rel="nofollow noopener" target="_blank">bundesgesundheitsministerium.de</a> and <a href="https://www.deutsche-rentenversicherung.de" rel="nofollow noopener" target="_blank">deutsche-rentenversicherung.de</a>. Double taxation: the list of German treaties published by the <a href="https://www.bundesfinanzministerium.de" rel="nofollow noopener" target="_blank">Bundesministerium der Finanzen</a> for which treaties exist, and the article they use for employment income, Article 15 of the OECD Model Convention, in its official text at <a href="https://legalinstruments.oecd.org/public/doc/471/471.en.pdf" rel="nofollow noopener" target="_blank">legalinstruments.oecd.org</a>. The German-Swiss commuter rule quoted above is Article 15a of that treaty at <a href="https://www.fedlex.admin.ch/eli/cc/1972/3072_3123_2814/de" rel="nofollow noopener" target="_blank">fedlex.admin.ch</a>.</p>
    <p class="reviewed">Last reviewed {updated}. Every rate on this page is the 2026 rate already published on the German pages of this site. This is general information, not tax advice: your treaty, your residence and your home country's rules decide your case, and a tax adviser in the country you are taxable in should confirm it.</p>
  </div>
  </section>
"""


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Income tax in Germany for expats 2026 | Paycheck Brief</title>
<meta name="description" content="German income tax for foreigners in 2026: the bands, the social contributions and ceilings, tax residency, cross-border work and what a double taxation treaty does, with a calculator.">
<link rel="canonical" href="https://paycheckbrief.github.io/germany/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Income tax in Germany for expats 2026">
<meta property="og:description" content="The 2026 bands and contributions in English, tax residency, cross-border work, and what a double taxation treaty actually does.">
<meta property="og:url" content="https://paycheckbrief.github.io/germany/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Income tax in Germany for expats 2026", "url": "https://paycheckbrief.github.io/germany/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Countries", "item": "https://paycheckbrief.github.io/countries/"}, {"@type": "ListItem", "position": 3, "name": "Germany", "item": "https://paycheckbrief.github.io/germany/"}]}</script>
</head><body>
"""


def main():
    path = os.path.join(ROOT, PAGE)
    tpl = io.open(os.path.join(ROOT, "de/nettolohn-rechner/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    body = BODY.replace("{CALC}", CALC).replace("{ENGINE}", ENGINE_JS).replace("{UI}", UI_JS)
    body = body.replace("{updated}", UPDATED)
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
