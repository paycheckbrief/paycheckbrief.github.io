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
PAGE = "calculators/closing-costs-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("c-price", "price", "Home price", 1, None, 420000, None),
    ("c-down", "down", "Down payment", 0, None, 84000, None),
    ("c-orig", "orig", "Origination fee, from the Loan Estimate", 0, None, 1800, None),
    ("c-points", "points", "Points you pay to lower the rate", 0, None, 0, "One point is one percent of the loan"),
    ("c-appr", "appr", "Appraisal", 0, None, 650, None),
    ("c-credit", "credit", "Credit report and underwriting", 0, None, 85, None),
    ("c-title", "title", "Title search and lender's title insurance", 0, None, 2400, "Usually shoppable"),
    ("c-record", "record", "Recording and transfer fees", 0, None, 900, "Set by the state or county"),
    ("c-other", "other", "Survey, pest, flood check and anything else", 0, None, 500, None),
    ("c-prepaid", "prepaid", "Prepaid interest and the first escrow deposit", 0, None, 2600, "Cash at closing, not a fee"),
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
  function compute(v,s){
    if(v.price<=0){return {error:'Enter the home price.'};}
    if(v.down>v.price){return {error:'The down payment is larger than the home price.'};}
    var loan=v.price-v.down;
    var fees=v.orig+v.points+v.appr+v.credit+v.title+v.record+v.other;
    var cash=v.down+fees+v.prepaid;
    var pointsPct=loan>0?v.points/loan*100:0;
    var hero=['Cash you need at closing',money(cash)];
    var rows=[];
    rows.push(['Down payment',money(v.down)]);
    rows.push(['Lender fees: origination and points',money(v.orig+v.points)]);
    rows.push(['Third-party fees: appraisal, credit, title, recording, other',money(v.appr+v.credit+v.title+v.record+v.other)]);
    rows.push(['Closing costs in total',money(fees)]);
    rows.push(['Prepaid interest and escrow',money(v.prepaid)]);
    rows.push(['Cash at closing',money(cash)]);
    rows.push(['Closing costs as a share of the price',pct(fees/v.price*100)]);
    rows.push(['Points as a share of the loan',pct(pointsPct)]);
    var note=[];
    note.push('Prepaid interest and the escrow deposit are not fees: they are money set aside for the first months of interest, tax and insurance. They still leave your account at closing.');
    if(pointsPct>0){note.push('You are paying '+pct(pointsPct)+' of the loan in points. That buys a lower rate, and whether it pays off depends on how long you keep the loan.');}
    var table={title:'Which lines to check against the Loan Estimate',head:['Line','What it is','Shoppable'],
      rows:[['Origination','The lender charges this for making the loan','No, but negotiable'],
            ['Points','Prepaid interest to buy a lower rate','No, but optional'],
            ['Appraisal','A valuation the lender requires','Often from an approved panel'],
            ['Title search and insurance','Proves and insures the ownership history','Usually yes'],
            ['Recording and transfer','State and county charges','No'],
            ['Prepaid interest and escrow','Money set aside, not a fee','No']]};
    return {hero:hero,rows:rows,table:table,note:note};
  }
"""

SCRIPT = """
(function(){
  var SPEC=__SPEC__;
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'$'+Math.abs(n).toLocaleString('en-US',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Closing costs</span></nav>
  <h1>Closing costs calculator: what you bring to the table</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Closing costs are not one number, they are a list. Enter the lines from your Loan Estimate and this adds them up with the down payment, so you can see the cash you actually need on the day, and which lines are worth arguing about.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Why this page asks you to type the numbers</h2>
  <p>A closing cost estimate that prints a national average is describing somebody else's loan. Fees vary by state, by county, by lender and by loan size, and the one figure that matters is on your own Loan Estimate. So this page does the arithmetic and explains the lines rather than inventing a percentage of the price.</p>
  <p>The defaults in the boxes are example amounts so the calculator has something to work with on arrival. Replace every one of them.</p>

  <h2>The three groups, and only one of them is really a fee</h2>
  <p><strong>Lender fees.</strong> Origination and points. The lender charges origination for making the loan, and points are prepaid interest that buys a lower rate. Both are negotiable in the sense that you can compare offers, and points are optional.</p>
  <p><strong>Third-party fees.</strong> Appraisal, credit report, title search and insurance, recording, survey, pest and flood checks. Some of these you are allowed to shop for, and the Loan Estimate tells you which: the ones marked as shoppable can be taken to a provider of your choosing, and the lender has to accept a reasonable one.</p>
  <p><strong>Prepaids and escrow.</strong> Prepaid interest from the closing day to the end of the month, the first year of insurance if it is escrowed, and the property tax reserve. These are not fees and they are not the lender's revenue: they are your money set aside to pay your own bills. They still leave your account at closing, which is why they belong in the cash figure.</p>

  <h2>The Loan Estimate and the three-day rule</h2>
  <p>A lender has to give you a Loan Estimate within three business days of receiving your application. It puts every one of these lines on three pages and tells you which charges can change and by how much. Compare two Loan Estimates side by side by line rather than by the bottom total: a lower total that hides a higher rate is not cheaper.</p>
  <p>Before closing you get a Closing Disclosure, and it has to be in your hands at least three business days before you sign. If a number moved between the two documents, that is the moment to ask why.</p>

  <h2>What people get wrong</h2>
  <p><strong>1. Budgeting for the down payment only.</strong> Closing costs and prepaids are separate cash on the same day.</p>
  <p><strong>2. Treating escrow as a fee.</strong> It is your money for your tax and insurance, and it is still cash out of your account.</p>
  <p><strong>3. Not shopping the shoppable lines.</strong> Title insurance in particular can differ a lot between providers, and the lender has to accept a reasonable alternative.</p>
  <p><strong>4. Paying points without doing the arithmetic.</strong> Points pay off only if you keep the loan long enough for the lower rate to repay them.</p>
  <p><strong>5. Assuming the seller pays.</strong> Who pays which line is negotiated, and it belongs in the contract rather than in an assumption.</p>

  <h2>Questions people ask</h2>
  <p><strong>How much are closing costs?</strong> There is no honest single number: it depends on the loan, the state and the fees. Use the lines on your Loan Estimate, which is the document the lender is required to give you.</p>
  <p><strong>Can closing costs be rolled into the loan?</strong> Sometimes, and it raises the balance and the interest over the term. Ask for both versions of the quote.</p>
  <p><strong>What is prepaid interest?</strong> Interest from the day you close to the end of that month. Closing late in the month means less of it.</p>
  <p><strong>Is the escrow deposit refundable?</strong> It is not a fee at all: it sits in escrow and pays your tax and insurance bills.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">Mortgage payment calculator</a>. <a href="https://paycheckbrief.github.io/calculators/refinance-calculator/">Refinance calculator</a>, which uses the same costs on the other side. <a href="https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/">Rent or buy</a>, where these costs are the reason a short stay usually loses.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The arithmetic is addition: the lines you enter, plus the down payment, is the cash you bring. No fee, average or percentage of the price is quoted as a fact on this page, because those are set by lenders, states and counties and change. The documents that govern the real numbers are the Loan Estimate and the Closing Disclosure, and the three-business-day rules described here are the ones those documents carry.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial advice.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Closing Costs Calculator 2026: The Cash You Bring | Paycheck Brief</title>
<meta name="description" content="Add up the lines on your Loan Estimate with the down payment: lender fees, third-party fees, prepaid interest and escrow, and the cash you need on closing day.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/closing-costs-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Closing Costs Calculator: the cash you bring">
<meta property="og:description" content="Lender fees, third-party fees, prepaids and escrow, added up with the down payment.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/closing-costs-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Closing Costs Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/closing-costs-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Closing costs calculator", "item": "https://paycheckbrief.github.io/calculators/closing-costs-calculator/"}]}</script>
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
