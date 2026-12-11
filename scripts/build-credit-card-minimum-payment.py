#!/usr/bin/env python3
"""
Create calculators/credit-card-minimum-payment-calculator/index.html.

Run from the repository root:  python3 scripts/build-ccmin-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/credit-card-minimum-payment-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("m-bal", "bal", "Balance on the card", 1, None, 5000, "The statement balance"),
    ("m-apr", "apr", "APR (%)", 0, 60, 22.9, "The purchase APR on the statement"),
    ("m-pct", "pct", "Minimum payment (% of the balance)", 0.5, 100, 2, "Most issuers ask for 1% to 3%"),
    ("m-floor", "floor", "Minimum payment floor", 0, None, 25, "The smallest payment the issuer accepts"),
    ("m-extra", "extra", "Extra you pay on top each month", 0, None, 0, "Anything above the minimum"),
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
  function payoff(bal, apr, pct, floor, extra){
    var r=apr/100/12, months=0, interest=0, paid=0, first=0;
    while(bal>0.005 && months<3600){
      var i=bal*r;
      var pay=Math.max(bal*pct/100, floor)+extra;
      if(months===0){first=Math.min(pay, bal+i);}
      if(pay>bal+i){pay=bal+i;}
      bal=bal+i-pay; interest+=i; paid+=pay; months++;
    }
    return {months:months, interest:interest, paid:paid, first:first, done:bal<=0.005};
  }
  function compute(v,s){
    if(v.bal<=0){return {error:'Enter the balance on the card.'};}
    if(v.apr<0){return {error:'The APR cannot be negative.'};}
    var min=payoff(v.bal, v.apr, v.pct, v.floor, 0);
    var withExtra=payoff(v.bal, v.apr, v.pct, v.floor, v.extra);
    var r=v.apr/100/12;
    var in36 = r>0 ? v.bal*r/(1-Math.pow(1+r,-36)) : v.bal/36;
    var hero=['Paid off in', min.done? (min.months>24? (Math.round(min.months/12)+' years') : (min.months+(min.months===1?' month':' months'))) : 'more than 300 years'];
    var rows=[];
    rows.push(['Balance', money(v.bal)]);
    rows.push(['APR', pct(v.apr)]);
    rows.push(['First minimum payment', money(min.first)]);
    rows.push(['Months to clear at the minimum', min.done?min.months.toLocaleString('en-US'):'more than 3,600']);
    rows.push(['Interest over that time', money(min.interest)]);
    rows.push(['Total you pay', money(min.paid)]);
    if(v.extra>0){
      rows.push(['WITH '+money(v.extra)+' EXTRA A MONTH','']);
      rows.push(['Months to clear', withExtra.done?withExtra.months.toLocaleString('en-US'):'more than 3,600']);
      rows.push(['Interest over that time', money(withExtra.interest)]);
      rows.push(['Interest saved', money(min.interest-withExtra.interest)]);
      rows.push(['Months saved', min.done&&withExtra.done?(min.months-withExtra.months).toLocaleString('en-US'):'-']);
    }
    rows.push(['TO CLEAR IT IN 36 MONTHS','']);
    rows.push(['Monthly payment that does it', money(in36)]);
    rows.push(['Interest you would pay', money(in36*36-v.bal)]);
    var note=[];
    note.push('The minimum payment is a formula, not a fixed amount: usually a percentage of the balance with a floor, so it falls as the balance falls. That is why a minimum-payment balance can take decades and cost more in interest than the original spending.');
    note.push('Your statement has to tell you this. Regulation Z, 12 CFR 1026.7, requires the issuer to show a minimum payment repayment estimate and a total cost estimate for paying only the minimum, and to say when a balance will not amortise in a fixed period at all.');
    note.push('This assumes no new spending, a fixed APR, and interest charged on the balance at the monthly rate. A real statement uses an average daily balance and your APR can change.');
    return {hero:hero,rows:rows,note:note};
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Minimum payment</span></nav>
  <h1>Credit card minimum payment calculator: how long the balance lasts and what it costs</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Paying the minimum is designed to keep the account open, not to clear the balance. The payment is a percentage of what you owe with a floor under it, so it shrinks as the balance shrinks and the last years take the longest. Enter the balance and the APR and see the months, the interest, and what an extra payment does to both.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Why the minimum is a trap rather than a payment plan</h2>
  <p>A minimum payment is usually 1% to 3% of the balance, or a flat floor such as $25, whichever is higher. Interest is charged on the balance first, and the payment covers that plus a slice of principal. As the balance falls, so does the payment, which slows the payoff further. The result is a payment that feels affordable every month and a balance that can outlast the purchase by decades.</p>
  <p>Your statement has to show you the arithmetic. Under Regulation Z, 12 CFR 1026.7, a card issuer must disclose a minimum payment repayment estimate and a total cost estimate for paying only the minimum, and must say when the balance will not amortise in a fixed period at all. This calculator is that arithmetic, on your own numbers.</p>

  <h2>A worked example</h2>
  <p>$5,000 at 22.9% APR, a 2% minimum with a $25 floor, and no new spending. The first payment is $100. At that formula the balance takes 1,675 months to clear, which is 140 years, and you pay $80,895 of interest on a $5,000 balance. Add $50 a month and it clears in 92 months with $4,507 of interest, so the extra $4,600 saves $76,388.</p>
  <p>The last figure on the page is the payment that clears it in three years: $193 a month, with $1,958 of interest. That is the number worth comparing against what the minimum asks for.</p>

  <h2>What changes the answer</h2>
  <p><strong>The APR.</strong> It is the whole answer. At 29.9% the same balance and formula runs years longer than at 19.9%.</p>
  <p><strong>The percentage.</strong> A 1% minimum instead of 2% roughly doubles the time on a large balance.</p>
  <p><strong>The floor.</strong> Once the percentage falls below the floor, the payment stops shrinking. That floor is the only reason a minimum-payment balance ever clears at all.</p>
  <p><strong>New spending.</strong> Any new charge resets the clock. A calculator that ignores new spending will always be optimistic.</p>
  <p><strong>Average daily balance.</strong> Issuers charge interest on an average daily balance, not the statement balance, so the real figure can differ by a few percent.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/credit-card-payoff-calculator/">Credit card payoff</a> for a fixed payment. <a href="https://paycheckbrief.github.io/calculators/credit-card-interest-calculator/">Credit card interest</a> for one billing cycle. <a href="https://paycheckbrief.github.io/calculators/balance-transfer-calculator/">Balance transfer</a> for the 0% route.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.ecfr.gov/current/title-12/chapter-X/part-1026/subpart-B/section-1026.7" rel="nofollow" target="_blank">12 CFR 1026.7, Periodic statement</a>: the requirement to disclose a minimum payment repayment estimate and a minimum payment total cost estimate, and to say when a balance will not amortise in a fixed period. Read 11 December 2026.</li>
      <li><a href="https://www.consumerfinance.gov/ask-cfpb/how-does-my-credit-card-company-calculate-the-amount-of-interest-i-owe-en-51/" rel="nofollow" target="_blank">CFPB, how my credit card company calculates the interest I owe</a>: interest is charged daily on the average daily balance at a daily periodic rate. Read 11 December 2026.</li>
    </ul>
    <p>The monthly rate is the APR divided by twelve. Each month the interest is the balance times that rate, the payment is the higher of the percentage of the balance and the floor, plus any extra you enter, and the balance falls by what the payment covers after interest. The 36-month payment is the standard amortisation formula at the same monthly rate.</p>
    <p class="reviewed">Last reviewed {updated}. An estimate for planning, not advice. Your statement is the authority on your own minimum and APR.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Credit Card Minimum Payment Calculator 2026: Months and Interest</title>
<meta name="description" content="Work out how long a credit card balance lasts at the minimum payment, what it costs in interest, and what an extra payment each month saves.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="minimum payment: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The months, the interest, and the payment that clears it in three years.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Credit card minimum payment calculator 2026", "url": "https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Minimum payment calculator", "item": "https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/"}]}</script>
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
