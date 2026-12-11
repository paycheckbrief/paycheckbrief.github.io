#!/usr/bin/env python3
"""
Create calculators/refinance-calculator/index.html.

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
PAGE = "calculators/refinance-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("r-bal", "balance", "Current loan balance", 1, None, 320000, "The payoff figure, not the original loan"),
    ("r-rate", "rate", "Current interest rate, % a year", 0, 25, 7.25, None),
    ("r-left", "left", "Years left on the current loan", 0.5, 50, 27, None),
    ("r-newrate", "newrate", "New interest rate, % a year", 0, 25, 6.25, None),
    ("r-term", "term", "New loan term, years", 1, 50, 30, None),
    ("r-costs", "costs", "Closing costs you pay", 0, None, 5200, "From the Loan Estimate"),
]

SELECTS = [
    ("r-roll", "roll", "Closing costs",
     [("0", "Paid in cash at closing"), ("1", "Rolled into the new loan")]),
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
    <button type="button" id="c-go" class="calc-go">Compare the two loans</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The rates and costs in the boxes are example assumptions, not quotes. Replace them with the figures on your own Loan Estimate and your current statement. A lender's Loan Estimate is the number to rely on. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function pmt(P,r,n){if(n<=0)return 0;if(r===0)return P/n;return P*r/(1-Math.pow(1+r,-n));}
  function compute(v,s){
    var nOld=Math.round(v.left*12), nNew=Math.round(v.term*12);
    if(nOld<=0||nNew<=0){return {error:'The loan terms have to be more than zero years.'};}
    if(v.balance<=0){return {error:'Enter the balance you still owe.'};}
    var roll=(s.roll==='1');
    var principalNew=v.balance+(roll?v.costs:0);
    var payOld=pmt(v.balance,v.rate/100/12,nOld);
    var payNew=pmt(principalNew,v.newrate/100/12,nNew);
    var intOld=payOld*nOld-v.balance;
    var intNew=payNew*nNew-principalNew;
    var cashOld=v.balance+intOld;
    var cashNew=principalNew+intNew+(roll?0:v.costs);
    var saving=payOld-payNew;
    var months=saving>0?Math.ceil(v.costs/saving):null;
    var rows=[];
    rows.push(['Payment now, principal and interest',money(payOld)]);
    rows.push(['Payment after refinancing',money(payNew)]);
    rows.push([saving>=0?'Saving a month':'More a month',money(Math.abs(saving))]);
    rows.push(['Interest left on the current loan',money(intOld)]);
    rows.push(['Interest on the new loan',money(intNew)]);
    rows.push(['Interest saved over the life of the loan',money(intOld-intNew)]);
    rows.push(['Closing costs',money(v.costs)+(roll?' (added to the loan)':' (paid in cash)')]);
    rows.push(['All-in cost: current loan',money(cashOld)]);
    rows.push(['All-in cost: new loan',money(cashNew)]);
    var hero;
    if(saving>0&&months!==null){
      hero=['Closing costs are paid back after',months+' months'+(months>nNew?' (after the new loan ends)':'')];
    }else if(saving>0){
      hero=['Monthly saving',money(saving)];
    }else{
      hero=['No monthly saving','the gain is in the interest, not the payment'];
    }
    var note=[];
    if(roll){note.push('The closing costs are rolled into the new loan, so the new payment is on '+money(principalNew)+' rather than '+money(v.balance)+'.');}
    if(saving<=0){note.push('The new payment is not lower. That happens when the new term is shorter, and the saving then shows up as interest and as years without a payment.');}
    if(months!==null&&months>nNew){note.push('The closing costs take longer to pay back than the new loan lasts, so this refinance does not pay for itself on the monthly saving alone.');}
    var table={title:'What happens over the years',head:['','Current loan','New loan'],
      rows:[['Years of payments',String(Math.round(nOld/12)),String(Math.round(nNew/12))],
            ['Interest over the whole loan',money(intOld),money(intNew)],
            ['Costs on top',money(0),money(roll?0:v.costs)],
            ['All-in',money(cashOld),money(cashNew)]]};
    return {hero:hero,rows:rows,table:table,note:note};
  }
"""

SCRIPT = """
(function(){
  var SPEC=__SPEC__;
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'$'+Math.abs(n).toLocaleString('en-US',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Refinance</span></nav>
  <h1>Refinance calculator: payment, break-even and lifetime cost</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">What a refinance does to the payment, how many months of saving pay back the closing costs, and what the two loans cost over their whole lives. Enter your own figures from the statement and the Loan Estimate; the calculator does the arithmetic and takes no view on whether you should do it.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>The three numbers that decide it</h2>
  <p>A refinance replaces one loan with another. The balance stays the same, the rate and the term change, and the closing costs are new money. Three comparisons decide whether it is worth doing, and they do not always point the same way.</p>
  <p><strong>The monthly payment.</strong> Lower rate, same term: the payment falls. Lower rate, longer term: the payment falls more, but you pay for more years. Lower rate, shorter term: the payment can rise even though you will pay less in total.</p>
  <p><strong>The break-even.</strong> Divide the closing costs by the monthly saving. That is how many months it takes before the refinance has paid for itself. If you sell or refinance again before that month, you are behind, which is why the number matters more than the rate.</p>
  <p><strong>The lifetime interest.</strong> A lower payment is not the same as less interest. Stretching a remaining 27 years back out to 30 lowers the payment and can raise the total interest, because you are paying for three more years.</p>

  <h2>What the calculator does with your figures</h2>
  <p>It takes the balance you still owe, your current rate and the years left on the current loan, then the new rate, the new term and the closing costs. From that it computes the payment on each loan, the difference, the interest remaining on each, and the all-in cost including the costs you pay.</p>
  <p>Closing costs can be paid in cash or rolled into the new loan, and the calculator has both. Rolled in, the new payment is computed on the larger balance, which is why the saving looks smaller than the rate difference suggests. Paid in cash, the payment is computed on the old balance but the costs leave your account on the closing day, so the all-in comparison adds them back.</p>

  <h2>What closing costs are, and where your number comes from</h2>
  <p>Closing costs are the fees to originate and close the new loan: origination, appraisal, title search and insurance, recording, credit and flood checks, and any points you pay to buy the rate down. They vary by lender, by state and by loan size, which is why this page does not print a typical percentage or a typical dollar figure. The number you should type is the one on the Loan Estimate your lender is required to give you within three business days of your application.</p>
  <p>Two of those lines are worth reading twice. Points are prepaid interest: paying one point buys a lower rate, and whether that pays off depends on how long you keep the loan, which is the same break-even question in a different dress. And some costs are third-party fees that do not change if you shop around, while others are the lender's own and do.</p>

  <h2>Rate and term, or cash out</h2>
  <p>A rate-and-term refinance replaces the loan on the same balance with a better rate, a different term, or both. A cash-out refinance borrows more than the balance and gives you the difference, which turns home equity into cash at mortgage rates rather than at the higher rates of a personal loan or a card.</p>
  <p>The arithmetic is the same and the risk is not. Cash out increases the debt secured by the house, and if the value falls you can end up owing more than the home is worth. If you are comparing cash out against a home equity loan or a line of credit, compare the all-in cost over the same number of years rather than the monthly payment.</p>

  <h2>Five mistakes people make with a refinance</h2>
  <p><strong>1. Comparing rates and not payments.</strong> A rate is only comparable at the same term and the same balance.</p>
  <p><strong>2. Forgetting the break-even.</strong> If the costs take 40 months to come back and you move in 24, the lower rate cost you money.</p>
  <p><strong>3. Restarting the clock without noticing.</strong> Twenty-seven years left refinanced into thirty is three more years of payments, and often more interest in total.</p>
  <p><strong>4. Rolling the costs in and calling it free.</strong> Nothing is free: the costs become principal and accrue interest for the whole term.</p>
  <p><strong>5. Ignoring what else changes.</strong> Escrow for taxes and insurance, mortgage insurance if the loan-to-value is above 80 percent, and any prepayment penalty on the old loan all move the real cost.</p>

  <h2>Questions people ask</h2>
  <p><strong>How long should I stay to make a refinance worth it?</strong> Longer than the break-even. That is the closing costs divided by the monthly saving, and the calculator shows it in months.</p>
  <p><strong>Is a lower payment always better?</strong> No. A longer term lowers the payment and can raise the total interest. The calculator shows both so the two cannot be confused.</p>
  <p><strong>Should I pay points?</strong> Only if you keep the loan past the point where the lower rate has repaid what the points cost, which is a break-even on the points alone.</p>
  <p><strong>Does refinancing cost anything if the lender says no closing costs?</strong> The costs are still there; they are either rolled into the balance or recovered through a higher rate. Ask for the Loan Estimate and compare the rate with and without.</p>
  <p><strong>Can I refinance with less than 20 percent equity?</strong> It depends on the loan programme, and mortgage insurance usually applies. This calculator does not model mortgage insurance; add it to the payment comparison yourself.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">Mortgage payment calculator</a>, including taxes, insurance and mortgage insurance. <a href="https://paycheckbrief.github.io/amortization-schedule-calculator/">Amortization schedule</a>, year by year. <a href="https://paycheckbrief.github.io/calculators/home-equity-loan-calculator/">Home equity loan calculator</a> for the cash-out comparison.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The arithmetic is the standard fixed-rate amortization formula, the same one behind our mortgage and amortization pages, and it is the only method used here. No rate, fee or market average is quoted on this page: the rates and costs you see are example assumptions you are meant to replace. The document that governs the real figures is the Loan Estimate your lender must provide, and the closing disclosure you receive before closing.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial advice, and it does not model mortgage insurance, escrow changes, prepayment penalties, taxes or the tax treatment of points and interest.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Refinance Calculator 2026: Payment, Break-Even and Interest Saved | Paycheck Brief</title>
<meta name="description" content="Compare your current mortgage with a refinance: the new payment, the monthly saving, how many months of saving pay back the closing costs, and the interest over the life of each loan.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/refinance-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Refinance Calculator: payment, break-even and lifetime cost">
<meta property="og:description" content="The new payment, the break-even in months, and what each loan costs over its whole life.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/refinance-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Refinance Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/refinance-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Refinance calculator", "item": "https://paycheckbrief.github.io/calculators/refinance-calculator/"}]}</script>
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
