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
PAGE = "calculators/net-worth-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("n-cash", "cash", "Cash and savings accounts", 0, None, 12000, None),
    ("n-invest", "invest", "Investments you could sell", 0, None, 45000, "Brokerage, not retirement"),
    ("n-retire", "retire", "Retirement accounts", 0, None, 88000, "401(k), IRA, pension value"),
    ("n-home", "home", "Home value", 0, None, 420000, "What it would sell for, not what you paid"),
    ("n-other", "other", "Other assets", 0, None, 6000, "Car, jewellery, anything with a resale value"),
    ("n-mortgage", "mortgage", "Mortgage balance", 0, None, 336000, None),
    ("n-cards", "cards", "Credit card balances", 0, None, 4200, None),
    ("n-student", "student", "Student loans", 0, None, 18000, None),
    ("n-auto", "auto", "Auto loans", 0, None, 11000, None),
    ("n-debts", "debts", "Any other debt", 0, None, 0, None),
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
    var assets=v.cash+v.invest+v.retire+v.home+v.other;
    var debts=v.mortgage+v.cards+v.student+v.auto+v.debts;
    var net=assets-debts;
    var equity=v.home-v.mortgage;
    var liquid=v.cash+v.invest;
    var hero=[net>=0?'Your net worth':'You owe more than you own',money(net)];
    var rows=[];
    rows.push(['Total assets',money(assets)]);
    rows.push(['Total debts',money(debts)]);
    rows.push(['Net worth',money(net)]);
    rows.push(['Home equity',money(equity)]);
    rows.push(['Net worth without the house',money(net-equity)]);
    rows.push(['Liquid assets',money(liquid)]);
    rows.push(['Debts as a share of assets',assets>0?pct(debts/assets*100):'no assets entered']);
    rows.push(['Debts as a share of liquid assets',liquid>0?pct(debts/liquid*100):'nothing liquid entered']);
    var note=[];
    if(equity>0){note.push('The house is doing a lot of the work here: '+money(equity)+' of the net worth is home equity, which you cannot spend without selling or borrowing against it.');}
    if(debts>liquid){note.push('Debts are larger than everything you could turn into cash quickly. That is the number to watch, more than the net worth total.');}
    var table={title:'The same figure, with and without the house',head:['','With the house','Without it'],
      rows:[['Assets',money(assets),money(assets-v.home)],
            ['Debts',money(debts),money(debts-v.mortgage)],
            ['Net worth',money(net),money(net-equity)]]};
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Net worth</span></nav>
  <h1>Net worth calculator: what you own minus what you owe</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Everything you own at a resale value, minus everything you owe. Enter your own figures and see the total, plus the two numbers that say more than the total: how much of it is the house, and whether your debts are bigger than the money you could raise quickly.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What net worth is, and what it is not</h2>
  <p>Net worth is a snapshot: assets at what they would fetch, minus debts at what they would take to clear. It is not income, it is not a credit score, and it says nothing about whether you are doing well this month. Someone with a large mortgage and a new job can have a negative net worth and be perfectly fine; someone with a paid-off house and no savings can have a healthy one and no way to pay for a new roof.</p>
  <p>That is why this page shows three figures and not one. The total is the headline. Home equity is the part you cannot spend without selling or borrowing. Liquid assets against debts is the part that decides whether a bad month is an inconvenience or a crisis.</p>

  <h2>What to count, and at what value</h2>
  <p>Cash and savings, investments you could sell, retirement accounts, the resale value of your home, and anything else with a real resale value. On the other side: mortgage, card balances, student loans, auto loans, personal loans, and anything else you owe.</p>
  <p>The value that matters is the one you could actually get, not the one you paid and not the one an estimate website prints. For a house that means a realistic selling price less what it would cost to sell. For a car it means trade-in or private sale, not the sticker price. For retirement accounts it means the balance, which for a traditional 401(k) or IRA is before the tax you will eventually pay on withdrawals.</p>

  <h2>The house question</h2>
  <p>Whether to count the home at all is the argument everyone has about net worth. Count it, and a homeowner looks far ahead of a renter with the same savings. Leave it out, and you get a picture of the money you could actually deploy. Both are useful, which is why the table at the end shows the same figure with and without the house.</p>
  <p>What is not useful is counting the house at its purchase price. A home that has doubled makes you wealthier on paper, and one that has fallen does the opposite; using the original price hides both.</p>

  <h2>Why it is worth tracking rather than calculating once</h2>
  <p>The number itself is not the point; the direction is. A net worth calculated on the same day each year, with the same rules, shows whether the gap between what you own and what you owe is widening for the right reason. It also catches the quiet cases: a car loan that never seems to fall, a card balance that refills, a retirement account that has not been looked at since it was opened.</p>
  <p>Two rules make the comparison honest. Use the same categories every time, and use resale values rather than hopes. A net worth that moves because the estimate changed is not a net worth that moved.</p>

  <h2>Five mistakes</h2>
  <p><strong>1. Counting the house at what you paid.</strong> Use what it would sell for.</p>
  <p><strong>2. Counting gross retirement balances as spendable.</strong> Withdrawals from a traditional account are taxed, so the cash value is lower.</p>
  <p><strong>3. Leaving out the small debts.</strong> Cards and buy-now-pay-later balances are debts, and they are usually the expensive ones.</p>
  <p><strong>4. Counting a car at its sticker price.</strong> Cars are worth trade-in, and they fall faster than the loan does.</p>
  <p><strong>5. Reading one number as a verdict.</strong> The total without the composition tells you very little.</p>

  <h2>Questions people ask</h2>
  <p><strong>Is a negative net worth bad?</strong> Not by itself. A recent graduate with student loans and a new job usually has one, and the direction over the next few years matters more than the level.</p>
  <p><strong>Should I include my pension?</strong> If it has a cash value or a stated transfer value, yes; if it is a promise of future income, it is not an asset you can spend today and counting it flatters the total.</p>
  <p><strong>Should I include the house?</strong> Count it, and look at the figure without it too. The table shows both.</p>
  <p><strong>How often should I calculate it?</strong> Once a year on the same date, with the same rules, is enough to see the direction.</p>
  <p><strong>Does net worth affect my credit?</strong> No. Lenders look at income, debts and payment history; net worth is not on a credit report.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/credit-card-payoff-calculator/">Credit card payoff</a> for the expensive debt. <a href="https://paycheckbrief.github.io/calculators/rent-vs-buy-calculator/">Rent or buy</a> for the housing decision. <a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">Mortgage calculator</a> for the biggest line on most balance sheets.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The arithmetic is addition and subtraction: assets at the values you enter, minus debts. No average net worth, benchmark or target is quoted on this page, because a net worth benchmark without your age, income and location says nothing useful. Every figure is yours.</p>
    <p class="reviewed">Last reviewed {updated}. This is a snapshot for planning and not financial advice. It does not account for the tax due on retirement withdrawals or on investment gains, and it values nothing you could not sell.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Net Worth Calculator 2026: What You Own Minus What You Owe | Paycheck Brief</title>
<meta name="description" content="Work out your net worth from your own figures, with the two numbers that matter alongside the total: how much of it is home equity, and whether your debts are bigger than your liquid assets.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/net-worth-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Net Worth Calculator: what you own minus what you owe">
<meta property="og:description" content="Your total, your home equity, and your debts against the money you could raise quickly.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/net-worth-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Net Worth Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/net-worth-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Net worth calculator", "item": "https://paycheckbrief.github.io/calculators/net-worth-calculator/"}]}</script>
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
