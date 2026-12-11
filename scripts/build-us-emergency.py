#!/usr/bin/env python3
"""
Create calculators/emergency-fund-calculator/index.html.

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
PAGE = "calculators/emergency-fund-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("e-housing", "housing", "Housing: rent or mortgage", 0, None, 1500, "The payment, plus tax and insurance if you pay them monthly"),
    ("e-food", "food", "Food and groceries", 0, None, 600, None),
    ("e-util", "util", "Utilities and phone", 0, None, 250, None),
    ("e-transport", "transport", "Transport", 0, None, 300, "Car payment, fuel, insurance, transit"),
    ("e-ins", "ins", "Insurance you pay yourself", 0, None, 200, "Health, renters, life, anything not in the boxes above"),
    ("e-debt", "debt", "Minimum debt payments", 0, None, 250, "Cards, student loans, personal loans"),
    ("e-other", "other", "Everything else you cannot cut", 0, None, 150, "Childcare, medication, subscriptions you are stuck with"),
    ("e-savings", "savings", "What you have set aside now", 0, None, 4000, "Only money you would actually spend on an emergency"),
    ("e-months", "months", "Months of cover you want", 1, 24, 6, None),
    ("e-monthly", "monthly", "What you can put aside each month", 0, None, 400, None),
    ("e-rate", "rate", "Interest rate on the account (%)", 0, 15, 4, "APY, not the teaser rate"),
]

SELECTS = [
    ("e-income", "income", "Household income",
     [("one", "One income"), ("two", "Two incomes"), ("variable", "Commission, contract or self-employed")]),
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
    <button type="button" id="c-go" class="calc-go">Work out the fund</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not your budget. Replace them with your own bills and your own savings rate. Nothing you type is stored or sent. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function monthsToFill(target,savings,c,i){
    if(savings>=target) return 0;
    if(c<=0) return Infinity;
    if(i<=0) return (target-savings)/c;
    return Math.log((target*i+c)/(savings*i+c))/Math.log(1+i);
  }
  function compute(v,s){
    var ess=v.housing+v.food+v.util+v.transport+v.ins+v.debt+v.other;
    var target=ess*v.months;
    var gap=Math.max(0,target-v.savings);
    var i=v.rate/1200;
    var n=monthsToFill(target,v.savings,v.monthly,i);
    var hero=[gap>0?'Still to build':'Cover in place', gap>0?money(gap):money(v.savings)];
    var rows=[];
    rows.push(['Essential spending a month',money(ess)]);
    rows.push(['Target fund for '+v.months+' months',money(target)]);
    rows.push(['You have now',money(v.savings)]);
    rows.push(['Cover you have today',ess>0?(v.savings/ess).toFixed(1)+' months':'no expenses entered']);
    rows.push(['Gap to the target',money(gap)]);
    if(gap>0){
      rows.push(['Months to fill it at '+money(v.monthly)+' a month',isFinite(n)?Math.ceil(n).toLocaleString('en-US'):'never at this rate']);
      if(isFinite(n)){
        var d=new Date(); d.setMonth(d.getMonth()+Math.ceil(n));
        rows.push(['On course to be there by',d.toLocaleDateString('en-US',{month:'long',year:'numeric'})]);
        rows.push(['Interest doing the work',money(Math.max(0,target-v.savings-v.monthly*n))]);
      }
    } else {
      rows.push(['Months of cover you could add with the same money',ess>0?(v.monthly/ess).toFixed(1):'no expenses entered']);
    }
    var tr=[], opts=[Math.max(50,Math.round(v.monthly/2/50)*50),v.monthly,v.monthly*2,v.monthly*4];
    opts.forEach(function(c){
      var m=monthsToFill(target,v.savings,c,i);
      tr.push([money(c)+' a month', isFinite(m)?Math.ceil(m).toLocaleString('en-US')+' months':'never']);
    });
    var table={title:'How long the same target takes at different contributions',head:['Put aside','Time to fill the gap'],rows:tr};
    var note=[];
    if(s.income==='variable'){note.push('With commission, contract or self-employed income, the usual advice is six to twelve months rather than three to six: the risk is not only losing the job but a slow quarter.');}
    if(s.income==='two'){note.push('With two steady incomes the lower end of the range is usually enough, because both would have to fail at once for the household to lose everything.');}
    if(v.rate>0){note.push('The interest rate helps far less than the monthly contribution at this size: at '+pct(v.rate)+' the account adds a few percent a year, and the payments do the rest.');}
    note.push('Count only money you would actually spend on an emergency. A retirement account, a credit limit or a house you would have to sell are not an emergency fund.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Emergency fund</span></nav>
  <h1>Emergency fund calculator: how much you need, and how long it takes</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">The target is your essential bills times the months of cover you want, not a round number someone said on a podcast. Enter your own bills and see the fund, the cover you already have, and how long the gap takes at what you can actually put aside.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What the money is for</h2>
  <p>An emergency fund covers an income shock: a layoff, a medical bill, a car that dies the week the rent is due. It is not a holiday fund with a serious name, and it is not an investment. Its job is to be there, in cash, on the day you need it, without a penalty, a market timing problem or a credit application.</p>
  <p>That is why the amount is set by your bills rather than by your income. Two households with the same salary can need very different funds, because one has a $2,400 mortgage and the other rents a room.</p>

  <h2>How many months</h2>
  <p>Three to six months of essential spending is the usual range, and it is a convention rather than a rule anyone proved. The useful version is to ask what could go wrong and how long it would take to fix. A stable salaried job with a working partner is the three-month case. A single earner with children, a commission-based income, a contract that renews annually, or a specialised job in a thin market is the six-to-twelve case.</p>
  <p>This calculator takes the months you choose and tells you the truth about it: a six-month fund on a tight budget takes years, not months, and the page shows the date. A three-month fund you actually build beats a six-month fund you abandon.</p>

  <h2>A worked example</h2>
  <p>Essential spending of $3,250 a month: $1,500 housing, $600 food, $250 utilities, $300 transport, $200 insurance, $250 minimum debt payments and $150 of things that cannot be cut. Six months of that is $19,500.</p>
  <p>With $4,000 already set aside, the cover is 1.2 months and the gap is $15,500. At $400 a month in an account paying 4%, the gap closes in about 36 months, three years, and about $1,340 of that total comes from interest rather than from you. Double the contribution to $800 and it takes 19 months; halve it to $200 and it takes 66.</p>
  <p>That table is the most useful thing on the page, because it turns an abstract target into a decision about the next twelve months. If 36 months is too slow, the answer is either a smaller target or a bigger contribution, and both are legitimate.</p>

  <h2>Where to keep it</h2>
  <p>A savings account you can reach in a day, at a bank insured by the FDIC, which covers at least $250,000 per depositor per bank. High-yield savings and money market deposit accounts usually pay more than the account you have had since college; the difference is not going to make you rich, but a few percent on $15,000 is a few hundred dollars a year for no extra risk.</p>
  <p>Keep it somewhere slightly annoying to reach. A separate account at a different bank is the standard trick, and it works because the friction is the point. Investing it does not: an emergency fund that can be down 20% on the day you need it is not an emergency fund.</p>

  <h2>What order to do things in</h2>
  <p>The order most people land on, and the one this page would defend: contribute enough to the employer retirement match first, because that is an instant return no savings account can match; then build a starter fund of about one month; then clear high-interest debt; then finish the full fund. The exact sequence is argued about, but the two things that are not in doubt are the match and the high-interest debt, because both cost more than the fund earns.</p>

  <h2>Mistakes</h2>
  <p><strong>Counting a credit limit.</strong> A card is a loan at 20-something percent, not savings, and issuers can cut the limit when your circumstances change.</p>
  <p><strong>Counting retirement accounts.</strong> Withdrawals are taxed, may carry a penalty, and selling at the wrong moment can cost more than the emergency.</p>
  <p><strong>Investing the fund.</strong> The one moment you need it is the moment markets are most likely to be down.</p>
  <p><strong>Spending it on non-emergencies.</strong> A sale is not an emergency. A holiday is not an emergency. The fund only works if the definition holds.</p>
  <p><strong>Leaving it in a 0.01% account.</strong> Convenience is not worth a percentage point a year on a balance you keep for years.</p>
  <p><strong>Building it before the 401(k) match.</strong> The match is free money and the fund can wait a few months.</p>

  <h2>Questions people ask</h2>
  <p><strong>How much emergency fund do I need?</strong> Three to six months of essential spending for most people, more if your income is variable or you are the only earner.</p>
  <p><strong>Should I include my rent in the calculation?</strong> Yes. Housing is the bill that cannot be skipped, and it is usually the biggest line.</p>
  <p><strong>Do I need six months if my job is stable?</strong> Three is defensible if the job is genuinely secure and a second income exists. Six is the safer default.</p>
  <p><strong>Should I pay off debt or build the fund first?</strong> A small starter fund first, then high-interest debt, then the full fund. Credit cards at 20% cost more than the fund earns.</p>
  <p><strong>Where is the best place to keep it?</strong> An FDIC-insured savings or money market deposit account, separate from your current account.</p>
  <p><strong>Does interest on the fund get taxed?</strong> Yes, as ordinary interest income, and the bank reports it on a 1099-INT.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/fees-and-banks/where-to-keep-an-emergency-fund/">Where to keep an emergency fund</a> for the account question in detail. <a href="https://paycheckbrief.github.io/calculators/budget-calculator/">Budget calculator</a> to find the monthly contribution. <a href="https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/">Life insurance needs</a> for the cover you cannot build yourself. <a href="https://paycheckbrief.github.io/calculators/credit-card-payoff-calculator/">Credit card payoff</a> for the debt that competes with the fund.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The target is essential monthly spending times the months you choose. The time to fill the gap compounds the balance monthly at the rate you enter and adds your contribution each month; with a zero rate it is simply the gap divided by the contribution. Interest earned is the target minus what you had minus what you paid in.</p>
    <p>Deposit insurance of at least $250,000 per depositor per FDIC-insured bank: <a href="https://www.fdic.gov/resources/deposit-insurance/">FDIC, Deposit Insurance</a>.</p>
    <p>The three-to-six month range is a widely used convention, not a finding from a study, and the page says so rather than presenting it as research. No average savings balance, interest rate or inflation figure is quoted, because those vary by account and by household.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial advice. It does not model tax on the interest, and it assumes the contribution stays the same every month.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Emergency Fund Calculator 2026: How Much You Need and How Long It Takes | Paycheck Brief</title>
<meta name="description" content="Work out how much emergency fund you need from your own essential spending, how many months of cover you have today, and how long the gap takes to fill at what you can put aside.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/emergency-fund-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Emergency fund: how much, and how long it takes to build">
<meta property="og:description" content="The target from your own bills, the cover you have now, and the months it takes to close the gap.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/emergency-fund-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Emergency Fund Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/emergency-fund-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Emergency fund calculator", "item": "https://paycheckbrief.github.io/calculators/emergency-fund-calculator/"}]}</script>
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
