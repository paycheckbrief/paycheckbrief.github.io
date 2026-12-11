#!/usr/bin/env python3
"""
Create calculators/zero-apr-promo-calculator/index.html.

Run from the repository root:  python3 scripts/build-ccmin-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/zero-apr-promo-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("z-bal", "bal", "Balance you moved or are carrying", 1, None, 6000, "The amount on the promotional rate"),
    ("z-mo", "mo", "Months the 0% rate lasts", 1, 36, 18, "The offer has to hold at least six months"),
    ("z-pay", "pay", "You pay each month", 1, None, 250, "The payment you can keep up"),
    ("z-after", "after", "APR when the offer ends (%)", 0, 60, 27.99, "The go-to rate in the terms"),
    ("z-buy", "buy", "Purchase APR on the same card (%)", 0, 60, 27.99, "For the comparison: paying the same amount without the offer"),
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
  function amortise(bal, apr, pay){
    var r=apr/100/12, months=0, interest=0;
    while(bal>0.005 && months<1200){
      var i=bal*r;
      var p=Math.min(pay, bal+i);
      if(p<=i && pay<=i){return {months:Infinity, interest:Infinity, stuck:true};}
      bal=bal+i-p; interest+=i; months++;
    }
    return {months:months, interest:interest, done:bal<=0.005};
  }
  function compute(v,s){
    if(v.bal<=0){return {error:'Enter the balance.'};}
    if(v.pay<=0){return {error:'Enter what you pay each month.'};}
    var paidInPromo=Math.min(v.pay*v.mo, v.bal);
    var leftAfterPromo=Math.max(0, v.bal-paidInPromo);
    var promoInterest=0;
    var tail = leftAfterPromo>0 ? amortise(leftAfterPromo, v.after, v.pay) : {months:0,interest:0,done:true};
    var totalInterest=promoInterest+(tail.interest||0);
    var totalMonths=(leftAfterPromo>0 ? v.mo+tail.months : Math.ceil(v.bal/v.pay));
    var noPromo=amortise(v.bal, v.buy, v.pay);
    var hero=['Interest you pay with the offer', money(totalInterest)];
    var rows=[];
    rows.push(['Balance', money(v.bal)]);
    rows.push(['Paid during the 0% period', money(paidInPromo)]);
    rows.push(['Left when the offer ends', money(leftAfterPromo)]);
    rows.push(['Interest during the offer', money(0)]);
    rows.push(['Months to clear after the offer', leftAfterPromo>0?(tail.done?tail.months.toLocaleString('en-US'):'never at this payment'):'none, cleared inside the offer']);
    rows.push(['Interest after the offer', money(tail.interest||0)]);
    rows.push(['Total interest with the offer', money(totalInterest)]);
    rows.push(['Total months', totalMonths.toLocaleString('en-US')]);
    rows.push(['SAME PAYMENT WITHOUT THE OFFER','']);
    rows.push(['Interest at the purchase APR', money(noPromo.interest)]);
    rows.push(['Months', noPromo.months.toLocaleString('en-US')]);
    rows.push(['The offer saves', money(Math.max(0,noPromo.interest-totalInterest))]);
    var tr=[], pays=[150,200,250,350,500];
    pays.forEach(function(p){
      var inPromo=Math.min(p*v.mo, v.bal), left=Math.max(0, v.bal-inPromo);
      var t=left>0?amortise(left, v.after, p):{interest:0};
      tr.push([money(p), money(left), money(t.interest||0), money((t.interest||0))]);
    });
    var table={title:'What the payment does to the interest after the offer',head:['Payment a month','Left when the offer ends','Interest after the offer','Total interest'],rows:tr};
    var note=[];
    note.push('The offer is only free if you clear the balance inside it. What you pay each month decides that, not the rate: at $250 a month a $6,000 balance is still $1,500 short after 18 months, and the go-to rate then applies to what is left.');
    note.push('The rate after the offer is the one that matters, and the terms have to show it. Under Regulation Z a card has to disclose the rate that applies when a promotional rate ends, along with how long the promotional rate lasts.');
    note.push('Purchases are a separate trap. If you carry a balance, new purchases start accruing interest from the transaction date even while a 0% balance sits on the same card, so the free period does not cover them.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">0% promo</span></nav>
  <h1>0% promo calculator: whether the offer is free, and what it costs if it is not</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>5 min read</span>
    </div>
  <p class="lede">A 0% offer is free only if the balance is gone before the offer ends. What you pay each month decides that, not the rate. Enter the balance, the length of the offer and the rate that follows, and see whether you clear it in time and what the tail costs if you do not.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>The two numbers that decide it</h2>
  <p>The first is the balance divided by the months in the offer: the payment that clears it exactly in time. Anything less leaves a balance when the promotional rate expires, and that balance is charged at the go-to rate from then on.</p>
  <p>The second is the go-to rate itself. It has to be disclosed in the terms, and the promotional rate has to hold for at least six months unless you are more than 60 days late on a payment. A short offer with a high rate behind it is a deadline, not a discount.</p>

  <h2>A worked example</h2>
  <p>$6,000 moved to a card with 18 months at 0%, paying $250 a month, and a go-to rate of 27.99% afterwards. You pay $4,500 during the offer and $1,500 is left when it ends. At the same $250 the tail takes 7 months and costs $135.40 of interest, so the offer costs $135.40 in total and the balance is gone in 25 months.</p>
  <p>Paying the same $250 against a 27.99% card from the start would have cost $2,897.36 of interest over 36 months. So the offer saves $2,761.96, provided you keep paying. Drop to $150 a month and $3,300 is still there when the offer ends; the tail then takes 32 months and costs $1,383.01, and the whole thing takes 50 months instead of 25.</p>

  <h2>Where the offers go wrong</h2>
  <p><strong>The transfer fee.</strong> Most 0% balance transfers charge 3% to 5% up front, which is not interest and is not avoided by paying in time. It is not in the boxes above, so subtract it from the saving yourself.</p>
  <p><strong>New purchases.</strong> If you carry a balance, purchases start accruing interest from the transaction date even while the 0% balance sits there. Use a different card for spending, or the free period quietly stops being free.</p>
  <p><strong>The minimum payment trap.</strong> A 2% minimum will not clear the balance in 18 months. The offer only works if you pay a fixed amount that does.</p>
  <p><strong>The rate after.</strong> Check it before you move the balance, not after. It applies to whatever is left.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/balance-transfer-calculator/">Balance transfer</a> for the fee against the interest saved. <a href="https://paycheckbrief.github.io/calculators/credit-card-minimum-payment-calculator/">Minimum payment</a> for why the minimum will not do it. <a href="https://paycheckbrief.github.io/calculators/credit-card-payoff-calculator/">Credit card payoff</a> for a fixed payment plan.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.consumerfinance.gov/ask-cfpb/how-long-can-i-keep-a-low-rate-on-a-balance-transfer-or-other-introductory-rate-en-15/" rel="nofollow" target="_blank">CFPB, how long can I keep a low rate on a balance transfer or other introductory rate?</a>: the introductory rate must stay in effect for at least six months unless you are more than 60 days late. Read 11 December 2026.</li>
      <li><a href="https://www.consumerfinance.gov/ask-cfpb/do-i-pay-interest-on-new-purchases-after-i-get-a-zero-or-low-rate-balance-transfer-en-49/" rel="nofollow" target="_blank">CFPB, do I pay interest on new purchases after a zero or low rate balance transfer?</a>: purchases accrue interest from the transaction date if you carry a balance. Read 11 December 2026.</li>
      <li>The requirement to disclose the rate that applies when a promotional rate ends: <a href="https://www.ecfr.gov/current/title-12/chapter-X/part-1026/subpart-B/section-1026.60" rel="nofollow" target="_blank">12 CFR 1026.60</a>, read 11 December 2026.</li>
    </ul>
    <p>Interest during the offer is zero on the balance you moved. After the offer the balance is amortised at the go-to rate with the same payment. The comparison amortises the same balance at the purchase APR with the same payment from the first month. The transfer fee is not modelled, and the page says so.</p>
    <p class="reviewed">Last reviewed {updated}. An estimate for planning, not advice. Your card's terms are the authority on the offer, the fee and the rate that follows.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Credit Card Minimum Payment Calculator 2026: Months and Interest</title>
<meta name="description" content="Work out whether a 0% APR offer clears before it ends at the payment you can make, and what the go-to rate costs on whatever is left.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/zero-apr-promo-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="minimum payment: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The payment that clears it in time, and the interest if you do not.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/zero-apr-promo-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "0% promo calculator 2026", "url": "https://paycheckbrief.github.io/calculators/zero-apr-promo-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Minimum payment calculator", "item": "https://paycheckbrief.github.io/calculators/zero-apr-promo-calculator/"}]}</script>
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
