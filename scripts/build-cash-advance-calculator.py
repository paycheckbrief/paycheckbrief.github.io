#!/usr/bin/env python3
"""
Create calculators/cash-advance-calculator/index.html.

Run from the repository root:  python3 scripts/build-ccmin-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/cash-advance-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("a-amt", "amt", "Cash you take out", 1, None, 500, "The amount the ATM or bank hands you"),
    ("a-apr", "apr", "Cash advance APR (%)", 0, 80, 29.99, "On your statement, separate from the purchase APR"),
    ("a-fee", "fee", "Cash advance fee (% of the amount)", 0, 20, 5, "Usually 3% to 5%"),
    ("a-min", "min", "Smallest fee the card charges", 0, None, 10, "Many cards set a $10 floor"),
    ("a-atm", "atm", "ATM or bank fee", 0, None, 3, "Charged by the machine or the bank"),
    ("a-days", "days", "Days until you pay it back", 1, None, 30, "Interest starts the day you take the cash"),
]

SELECTS = []

SPEC = '{"fields": [%s], "selects": [%s]}' % (
    ", ".join('{"id": "%s", "k": "%s", "label": "%s", "min": %s%s}'
              % (i, k, label, mn, (', "max": %s' % mx) if mx else "")
              for i, k, label, mn, mx, _d, _h in FIELDS),
    ", ".join('{"id": "%s", "k": "%s", "label": "%s", "options": [%s]}'
              % (i, k, label, ", ".join('["%s", "%s"]' % (v, t) for v, t in opts))
              for i, k, label, opts in SELECTS))

FIELD_HTML = "".join(
    '<div><label for="%s">%s</label><input id="%s" type="number" inputmode="decimal" min="%s"%s step="%s" value="%s">%s</div>'
    % (i, label, i, mn, (' max="%s"' % mx) if mx else "",
       "1" if k == "count" else "0.01",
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
    <button type="button" id="c-go" class="calc-go">Work out what the shares leave</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not your plan. Replace them with your own purchase price and sale price. Nothing you type is stored or sent. It is an estimate for planning, not tax advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function compute(v,s){
    if(v.amt<=0){return {error:'Enter the amount of cash you took out.'};}
    var fee=Math.max(v.amt*v.fee/100, v.min);
    var principal=v.amt+v.atm;
    var interest=principal*(v.apr/100/365)*v.days;
    var cost=fee+v.atm+interest;
    var total=v.amt+cost;
    var eff=cost/v.amt*(365/v.days)*100;
    var hero=['What the cash really costs', money(cost)];
    var rows=[];
    rows.push(['Cash you get', money(v.amt)]);
    rows.push(['Cash advance fee', money(fee)]);
    rows.push(['ATM or bank fee', money(v.atm)]);
    rows.push(['Interest for '+v.days+' days at '+pct(v.apr), money(interest)]);
    rows.push(['Cost on top of the cash', money(cost)]);
    rows.push(['You pay back', money(total)]);
    rows.push(['That cost as an annual rate', pct(eff)]);
    var tr=[], days=[7,14,30,60,90];
    days.forEach(function(d){
      var it=(v.amt+v.atm)*(v.apr/100/365)*d;
      tr.push([d+' days', money(it), money(fee+v.atm+it)]);
    });
    var table={title:'The same cash, paid back sooner or later',head:['Paid back in','Interest','Total cost'],rows:tr};
    var note=[];
    note.push('A cash advance has no grace period. A purchase can sit on the statement interest-free until the due date; a cash advance starts charging interest the day the money leaves the machine, so there is no free window to use.');
    note.push('The fee is charged once, on the amount you take, not on the balance. That is why the annual-rate figure above is so high on a small amount: a $25 fee on $500 for a month is already a 60% annual rate before interest.');
    note.push('This assumes you pay the whole advance back on the day you enter, and that no new spending joins the balance. In practice a cash advance sits in the balance and is usually repaid last, because payments go to the lowest-rate balance first.');
    return {hero:hero,rows:rows,table:table,note:note};
  }
"""

SCRIPT = """
(function(){
  var SPEC=__SPEC__;
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'$'+Math.abs(n).toLocaleString('en-US',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
  function pct(x){var n=Math.round(x*100)/100;return n.toLocaleString('en-US',{maximumFractionDigits:2})+'%';}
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Cash advance</span></nav>
  <h1>Cash advance calculator: what the money from your card actually costs</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>5 min read</span>
    </div>
  <p class="lede">Cash from a credit card is a loan at the most expensive rate the card has, with a fee on top and no grace period. A $500 withdrawal for a month can cost more than a payday loan's worth of annualised interest. Enter the amount, the fee and how long you need, and see the real price before you press the button.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Why the cost is higher than it looks</h2>
  <p>Three charges land at once. The cash advance fee is a percentage of the amount with a floor, often 5% or $10, whichever is higher. The ATM or bank charges its own fee. And interest begins on the day of the withdrawal, at the cash advance APR, which is usually several points above the purchase APR.</p>
  <p>The grace period is the part people miss. A purchase can sit on the statement interest-free until the due date; a cash advance cannot. The CFPB puts it plainly: unlike other purchases that have a grace period, interest on a cash advance starts as soon as you take it.</p>

  <h2>A worked example</h2>
  <p>$500 out of an ATM, 29.99% cash advance APR, 5% fee with a $10 floor, a $3 ATM fee, repaid after 30 days. The fee is $25, the ATM $3, and the interest is $12.41 on the $503 that is actually owed. The cost on top of the cash is $40.41, you pay back $540.41, and that cost works out at 98.3% a year.</p>
  <p>Pay it back in a week and the interest falls to $2.90, so the cost is $30.90. Leave it three months and the interest is $37.22, so the cost is $65.22. The fee does not change; the interest does.</p>

  <h2>What to do instead</h2>
  <p><strong>Check the card's terms first.</strong> The cash advance APR and fee are on your statement and in the agreement, and they differ from the purchase terms on the same card.</p>
  <p><strong>Repay it first, not last.</strong> Payments are usually applied to the lowest-rate balance first, so a cash advance can sit in the balance for months while you pay down purchases. Pay the advance directly and check it cleared.</p>
  <p><strong>Compare the real alternatives.</strong> A small personal loan or a credit union overdraft is often cheaper than a card advance at 30% with a 5% fee.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/credit-card-interest-calculator/">Credit card interest</a> for a normal billing cycle. <a href="https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/">Minimum payment</a> for what happens if you only pay the minimum. <a href="https://paycheckbrief.github.io/calculators/personal-loan-calculator/">Personal loan</a> for the cheaper route.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.consumerfinance.gov/ask-cfpb/can-i-withdraw-money-from-my-credit-card-at-an-atm-en-34/" rel="nofollow" target="_blank">CFPB, can I withdraw money from my credit card at an ATM?</a>: the fee is a flat charge or a percentage of the advance, the rate is usually higher than the purchase rate, and interest starts as soon as the cash is taken. Read 11 December 2026.</li>
      <li><a href="https://www.consumerfinance.gov/ask-cfpb/what-is-a-grace-period-for-a-credit-card-en-47/" rel="nofollow" target="_blank">CFPB, what is a grace period for a credit card?</a>: the grace period applies to purchases paid in full, which is why an advance has none. Read 11 December 2026.</li>
    </ul>
    <p>The fee is the higher of the percentage and the floor. Interest is the amount plus any ATM fee, times the APR over 365, times the days you take to repay. The annual-rate line is the total cost divided by the cash, scaled to a year, which is the honest comparison against a loan.</p>
    <p class="reviewed">Last reviewed {updated}. An estimate for planning, not advice. Your card agreement is the authority on your own APR and fees.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Credit Card Minimum Payment Calculator 2026: Months and Interest</title>
<meta name="description" content="Work out what a credit card cash advance really costs: the fee, the ATM charge, the interest from day one, and the annual rate that adds up to.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/cash-advance-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="minimum payment: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The fee, the interest from day one, and the cost as an annual rate.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/cash-advance-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Cash advance calculator 2026", "url": "https://paycheckbrief.github.io/calculators/cash-advance-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Minimum payment calculator", "item": "https://paycheckbrief.github.io/calculators/cash-advance-calculator/"}]}</script>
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
