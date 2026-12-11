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
PAGE = "calculators/rent-vs-buy-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("v-price", "price", "Home price", 1, None, 420000, None),
    ("v-down", "down", "Down payment", 0, None, 84000, None),
    ("v-rate", "rate", "Mortgage rate, % a year", 0, 25, 6.5, None),
    ("v-term", "term", "Loan term, years", 1, 50, 30, None),
    ("v-tax", "tax", "Property tax, % of value a year", 0, 10, 1.1, "Set by your county"),
    ("v-ins", "ins", "Homeowners insurance, a year", 0, None, 1800, None),
    ("v-hoa", "hoa", "HOA dues, a month", 0, None, 0, None),
    ("v-maint", "maint", "Maintenance, % of value a year", 0, 10, 1, "Roof, appliances, repairs"),
    ("v-rent", "rent", "Rent, a month", 1, None, 2200, None),
    ("v-rentgrow", "rentgrow", "Rent increase, % a year", 0, 25, 3, None),
    ("v-app", "app", "Home value growth, % a year", -10, 25, 3, None),
    ("v-inv", "inv", "Return on money not spent on the house, % a year", 0, 25, 5, None),
    ("v-buycost", "buycost", "Buying costs, % of price", 0, 10, 2, "Lender and title fees"),
    ("v-sellcost", "sellcost", "Selling costs, % of price", 0, 15, 7, "Commission and fees"),
    ("v-years", "years", "Years you stay", 1, 40, 7, None),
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
    var n=Math.round(v.years*12);
    var loan=v.price-v.down;
    if(loan<0){return {error:'The down payment is larger than the home price.'};}
    if(n<=0){return {error:'Enter at least one year.'};}
    var r=v.rate/100/12, inv=v.inv/100/12;
    var pay=pmt(loan,r,n>0?Math.round(v.term*12):1);
    var ownMonth=pay+v.price*v.tax/100/12+v.ins/12+v.hoa+v.price*v.maint/100/12;
    var buyerCash=v.down+v.price*v.buycost/100;
    var buyer=0, renter=buyerCash, rent=v.rent, bal=loan, value=v.price;
    for(var m=1;m<=n;m++){
      if(m>1&&((m-1)%12===0)){rent=rent*(1+v.rentgrow/100);value=value*(1+v.app/100);}
      var diff=ownMonth-rent;
      buyer=buyer*(1+inv)+(diff<0?(-diff):0);
      renter=renter*(1+inv)+(diff>0?diff:0);
      var interest=bal*r;
      var principal=pay-interest;
      if(principal<0)principal=0;
      bal=Math.max(0,bal-principal);
    }
    var sell=value*v.sellcost/100;
    var buyerNet=value-sell-bal+buyer;
    var renterNet=renter;
    var gap=buyerNet-renterNet;
    var hero=gap>=0?['Buying leaves you ahead after '+v.years+' years by',money(gap)]
                   :['Renting leaves you ahead after '+v.years+' years by',money(-gap)];
    var rows=[];
    rows.push(['Monthly cost of owning',money(ownMonth)]);
    rows.push(['Rent in the first year',money(v.rent)]);
    rows.push(['Home value after '+v.years+' years',money(value)]);
    rows.push(['Mortgage balance then',money(bal)]);
    rows.push(['Selling costs',money(sell)]);
    rows.push(['Net worth if you buy',money(buyerNet)]);
    rows.push(['Net worth if you rent and invest the difference',money(renterNet)]);
    var note=[];
    note.push('Both sides start with the same cash: the down payment plus the buying costs. The renter invests it, and whoever pays less each month invests the difference.');
    if(v.rentgrow>0){note.push('Rent rises '+v.rentgrow+'% a year in this model, and the home value '+v.app+'% a year. Change either one and the answer moves, which is the point: this is a model, not an answer.');}
    var table={title:'The same cash, two ways',head:['','Buy','Rent'],
      rows:[['Cash in at the start',money(buyerCash),money(buyerCash)],
            ['Paid over '+v.years+' years',money(ownMonth*n),money(v.rent*n)],
            ['Invested along the way',money(buyer),money(renter)],
            ['Net worth at the end',money(buyerNet),money(renterNet)]]};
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Rent or buy</span></nav>
  <h1>Rent or buy calculator: the same cash, two ways</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>8 min read</span>
    </div>
  <p class="lede">Both sides start with the same money and end with a net worth. The buyer puts the down payment and the buying costs into a house; the renter invests them, and whoever pays less each month invests the difference. Change one assumption and the answer moves, which is why every assumption is a box you can see.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Why this question needs a model rather than an answer</h2>
  <p>Rent versus buy has no single answer, because it is not a fact about houses. It depends on how long you stay, what the home does in value, what rent does, what the money would earn if it were not in the house, and what it costs to buy and to sell. Those are five assumptions, and a calculator that hides them is not answering your question, it is answering someone else's.</p>
  <p>This one puts them all on screen. The default figures are ordinary ones, not a prediction, and the page does not tell you which way to go: it tells you what your own numbers imply.</p>

  <h2>The comparison it makes</h2>
  <p>Both households start with the same cash: the down payment plus the buying costs. That matters, because the down payment is not money that disappears from the comparison; a renter who keeps it invested still has it later.</p>
  <p>Each month the buyer pays the mortgage, property tax, insurance, association dues and maintenance. The renter pays rent. Whoever pays less invests the difference at the return you enter, and both piles grow at that rate for as long as you stay. At the end, the buyer's net worth is the home value minus the selling costs minus whatever is left on the mortgage, plus anything invested along the way. The renter's net worth is the investment balance. The difference is the answer, and it can go either way.</p>

  <h2>The costs that decide it more often than the price</h2>
  <p><strong>Buying costs.</strong> Lender fees, appraisal, title, recording and escrow, usually a few percent of the price, and they are gone the day you close. A short stay cannot absorb them.</p>
  <p><strong>Selling costs.</strong> Commission and closing fees on the way out, and the largest single number in most short holds. A house that rises three percent a year for five years gains about sixteen percent; selling costs of seven percent take almost half of it back.</p>
  <p><strong>Maintenance.</strong> A roof, a water heater, an appliance, a tree. Budgeting a percentage of the value each year is crude, but it is closer to reality than zero, and it is the cost renters never see.</p>
  <p><strong>Property tax and insurance.</strong> Both follow the value of the home rather than the loan, so they rise as the house does.</p>

  <h2>What the model does not include</h2>
  <p>It does not model the mortgage interest deduction or any other tax effect, because that depends on your return and your bracket rather than on the house. It does not model mortgage insurance on a low down payment, closing costs paid by a seller, special assessments, or the value of being able to change the paint colour. It assumes the mortgage rate stays fixed and the investment return is steady, which no investment return is.</p>
  <p>It also assumes you sell at the end and pay the selling costs. If you stay thirty years those costs are spread over a much longer hold and the comparison tilts towards buying; if you stay three years they dominate it. That is why the years box changes the answer more than any other.</p>

  <h2>Five mistakes in this comparison</h2>
  <p><strong>1. Comparing the mortgage payment with the rent.</strong> The mortgage is not the cost of owning: tax, insurance, dues and maintenance are missing from that number, and principal is partly savings rather than cost.</p>
  <p><strong>2. Leaving out the down payment.</strong> The renter keeps that money and can invest it. A comparison that forgets it flatters buying.</p>
  <p><strong>3. Assuming the home always rises.</strong> The growth box is an assumption, not a law, and it can be set to zero or below.</p>
  <p><strong>4. Forgetting selling costs.</strong> They are the reason a three-year hold usually loses to renting at these assumptions.</p>
  <p><strong>5. Ignoring how long you stay.</strong> Almost every other assumption matters less than the years box, because the costs are paid up front and recovered over time.</p>

  <h2>Questions people ask</h2>
  <p><strong>Is buying always better in the long run?</strong> Not always, and this calculator will show you cases where it is not, particularly when the home grows slowly and the alternative investment does well.</p>
  <p><strong>What return should I use for the invested money?</strong> Whatever you would actually earn, after tax and fees, on money you would genuinely invest rather than spend.</p>
  <p><strong>Should I count the principal as a cost?</strong> No. Principal reduces the loan, so it becomes equity: money moved, not money spent. The calculator treats it that way.</p>
  <p><strong>Does a bigger down payment change the answer?</strong> It changes both sides: less mortgage interest, but more cash out of the investment. Try it.</p>
  <p><strong>How long should I stay to make buying worth it?</strong> Long enough for the buying and selling costs to be smaller than the difference between owning and renting over that time. The years box is the way to find out.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">Mortgage payment calculator</a> with taxes, insurance and mortgage insurance. <a href="https://paycheckbrief.github.io/calculators/refinance-calculator/">Refinance calculator</a> for the loan you already have. <a href="https://paycheckbrief.github.io/amortization-schedule-calculator/">Amortization schedule</a> year by year.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The arithmetic is a monthly cash-flow comparison, compounded monthly at the return you enter. No house price growth, rent growth, tax rate or fee is quoted as a fact: every one is a box with an example default, and the page says so. The only externally set numbers on the page are the ones you type.</p>
    <p class="reviewed">Last reviewed {updated}. This is a model for planning, not a prediction and not financial advice. It leaves out the tax treatment of mortgage interest and of gains, mortgage insurance, and any change in your circumstances over the period.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rent or Buy Calculator 2026: The Same Cash, Two Ways | Paycheck Brief</title>
<meta name="description" content="Compare renting and buying with the same starting cash: what each costs a month, what the house is worth when you sell, and which leaves you with more after the years you actually stay.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Rent or Buy Calculator: the same cash, two ways">
<meta property="og:description" content="The monthly cost of owning, the rent, and the net worth each path leaves you with after the years you stay.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Rent or Buy Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Rent or buy calculator", "item": "https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/"}]}</script>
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
