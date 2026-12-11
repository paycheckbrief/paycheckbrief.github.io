#!/usr/bin/env python3
"""
Create calculators/car-lease-calculator/index.html.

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
PAGE = "calculators/car-lease-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("c-msrp", "msrp", "Sticker price (MSRP)", 0, None, 38000, "The residual is a percentage of this, not of the price you negotiate"),
    ("c-price", "price", "Negotiated price (capitalized cost)", 0, None, 36000, "What the dealer agrees the car is worth"),
    ("c-down", "down", "Cash down", 0, None, 3000, None),
    ("c-trade", "trade", "Trade-in credit", 0, None, 0, None),
    ("c-res", "res", "Residual value (% of MSRP)", 0, 100, 58, "Set by the lender, not negotiable"),
    ("c-mf", "mf", "Money factor", 0, 0.02, 0.00125, "Multiply by 2,400 to get the APR"),
    ("c-term", "term", "Term in months", 12, 60, 36, None),
    ("c-tax", "tax", "Sales tax rate (%)", 0, 20, 7, None),
    ("c-fees", "fees", "Fees due at signing", 0, None, 800, "Acquisition, title, registration, dealer fees"),
    ("c-allow", "allow", "Miles allowed per year", 0, None, 12000, None),
    ("c-miles", "miles", "Miles you expect to drive per year", 0, None, 15000, None),
    ("c-permile", "permile", "Excess mileage charge per mile", 0, 2, 0.25, "From the lease contract"),
]
SELECTS = [
    ("c-taxmode", "taxmode", "How your state taxes the lease",
     [("payment", "On each monthly payment (most states)"),
      ("upfront", "On the full price up front (a few states)")]),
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
    <button type="button" id="c-go" class="calc-go">Work out the payment</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not a quote from a dealer. Replace them with the numbers on the lease worksheet, and check the contract for the residual, the money factor and the excess mileage charge before you sign. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function lease(v,price){
    var residual=v.msrp*v.res/100;
    var cap=price-v.down-v.trade;
    var dep=cap-residual;
    var rent=(cap+residual)*v.mf;
    var base=dep/v.term+rent;
    var pay=base*(1+v.tax/100);
    return {residual:residual,cap:cap,dep:dep,rent:rent,base:base,pay:pay,term:v.term};
  }
  function compute(v,s){
    var L=lease(v,v.price);
    var upfront=(s.taxmode==='upfront');
    var pay=upfront?L.base:L.pay;
    var upfrontTax=upfront?v.price*v.tax/100:0;
    var totalPayments=pay*v.term;
    var dueAtSigning=v.down+v.fees+pay+upfrontTax;
    var totalCost=totalPayments+v.down+v.fees+upfrontTax;
    var eff=totalCost/v.term;
    var excessMiles=Math.max(0,v.miles-v.allow)*v.term/12;
    var excessCost=excessMiles*v.permile;
    var hero=['Monthly payment',money(pay)];
    var rows=[];
    rows.push(['Residual value ('+v.res+'% of sticker)',money(L.residual)]);
    rows.push(['Capitalized cost after cash and trade',money(L.cap)]);
    rows.push(['Depreciation you pay over the term',money(L.dep)]);
    rows.push(['Rent charge over the whole term',money(L.rent*v.term)]);
    rows.push(['Money factor as an APR',pct(v.mf*2400)]);
    rows.push(['Payment before tax',money(L.base)]);
    rows.push(['Monthly payment'+(upfront?'':' with tax'),money(pay)]);
    rows.push(['Due at signing',money(dueAtSigning)]);
    if(upfront){rows.push(['Sales tax paid up front',money(upfrontTax)]);}
    rows.push(['Total of the payments',money(totalPayments)]);
    rows.push(['Total cost of the lease',money(totalCost)]);
    rows.push(['That is, per month over the term',money(eff)]);
    rows.push(['Cost per mile at your expected mileage',v.miles>0?money(totalCost/(v.miles*v.term/12)):'no mileage entered']);
    rows.push(['Miles over the allowance',Math.round(excessMiles).toLocaleString('en-US')]);
    rows.push(['Excess mileage charge at the end',money(excessCost)]);
    var tr=[], mult=[0.95,1,1.05];
    mult.forEach(function(m){
      var p=v.price*m, l=lease(v,p);
      tr.push([money(p), money(pay), money(pay*v.term+v.down+v.fees+upfrontTax)]);
    });
    var table={title:'What the negotiated price does to the payment',head:['Price','Monthly payment','Total cost of the lease'],rows:tr};
    var note=[];
    note.push('A $1,000 discount on the price cuts the monthly payment by about '+money(1000/v.term*(1+v.tax/100))+' here, because only the depreciation changes: the residual is a fixed percentage of the sticker price, so it does not move when you negotiate.');
    if(v.down>0){note.push('Cash down on a lease does not buy equity. If the car is written off early, that money is usually gone, which is why gap insurance and a smaller down payment are worth considering.');}
    if(excessCost>0){note.push('At '+Math.round(v.miles).toLocaleString('en-US')+' miles a year against an allowance of '+Math.round(v.allow).toLocaleString('en-US')+', you are on course for '+money(excessCost)+' of excess mileage charges at the end of the lease.');}
    note.push(upfront?'Your state is set to tax the whole price up front, which is the rule in a handful of states. It is added to what you pay at signing and to the total, and the monthly payment carries no tax.':'Most states tax each monthly payment, which is what this assumes. A few states charge the tax on the full price up front; switch the box if yours does.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Car lease</span></nav>
  <h1>Car lease calculator: the payment, the total, and what the discount is worth</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">A lease payment is depreciation plus interest plus tax, and only one of those three responds to negotiation. Enter the worksheet numbers and see the payment, what the whole term actually costs, and the excess mileage bill that arrives at the end.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>How a lease payment is built</h2>
  <p>Three pieces. <strong>Depreciation:</strong> the price you negotiated, minus any cash or trade-in, minus the residual value, spread over the months. <strong>Rent charge:</strong> the lender's interest, calculated on the average of the price and the residual. <strong>Tax:</strong> your state's sales tax, in most states applied to the monthly payment rather than to the car.</p>
  <p>The residual is the part people miss. It is a percentage of the sticker price set by the lender, and it is not negotiable: a car with a 58% residual after three years is expected to be worth 58% of its sticker, whoever buys it. That is why the price you negotiate matters so much on a lease. Every dollar off the price comes straight off the depreciation you pay, and the residual does not move.</p>
  <p>The interest is quoted as a money factor, a small decimal that looks like nothing. Multiply it by 2,400 and you have the APR: 0.00125 is 3% a year. Dealers can mark the money factor up above the lender's buy rate, which is why the same lease can be quoted at two different rates on the same afternoon.</p>

  <h2>A worked example</h2>
  <p>A $38,000 sticker, negotiated to $36,000, with $3,000 down, a 58% residual, a 0.00125 money factor, 36 months and 7% tax.</p>
  <p>The residual is $22,040. After the $3,000 down the capitalized cost is $33,000, so depreciation is $10,960 over 36 months: $304.44 a month. The rent charge is 0.00125 times the sum of $33,000 and $22,040, which is $68.80. The payment before tax is $373.24, and with 7% tax it is <strong>$399.37</strong>.</p>
  <p>Now the part the dealer's worksheet does not put in one line. Thirty-six payments of $399.37 is $14,377, plus $3,000 down and $800 of fees: <strong>$18,177</strong> to drive the car for three years, or $505 a month. Drive 15,000 miles a year against a 12,000 allowance and 9,000 excess miles at 25 cents adds $2,250 at the end, which takes it to $20,427, or 40 cents a mile.</p>
  <p>And the negotiation: taking $1,000 more off the price cuts the payment by about $30 a month, not because the car is worth less but because there is $1,000 less depreciation to spread.</p>

  <h2>What happens at the end</h2>
  <p>You hand the car back, or you buy it for the residual plus any fees. The buyout is set at the start, so it is a known number, and it is worth comparing against what the car is actually worth on that day. If the market value is below the residual, handing it back is the better deal; if it is above, the residual is a bargain and the lease was effectively a cheap option on the car.</p>
  <p>Handing it back comes with a bill if the car has damage beyond normal wear, or if you are over the mileage. Both are defined in the contract, and both are worth reading before you sign rather than at the counter three years later.</p>

  <h2>Leasing and buying, without the sales pitch</h2>
  <p>A lease buys the depreciation; a loan buys the car and leaves you the equity. Neither is cheaper in the abstract. Leasing usually costs less per month for the same car and leaves you with nothing at the end; buying costs more per month and leaves an asset whose value you can capture by selling or by keeping the car for years after the loan ends. The honest comparison is total cost over the years you will actually keep the car, and the calculator above gives you the lease half of it.</p>
  <p>The case for leasing is usually cash flow and warranty coverage. The case against it is the permanent payment: a lease rolls into another lease, and fifteen years of payments buys nothing. The case against buying is depreciation on a new car in the first three years, which is exactly what a lease charges you for, plus the risk of being underwater on the loan.</p>

  <h2>Mistakes</h2>
  <p><strong>Negotiating the monthly payment instead of the price.</strong> The dealer can hit any payment by stretching the term or changing the residual. Negotiate the capitalized cost, then the money factor.</p>
  <p><strong>Putting money down.</strong> Cash down lowers the payment and buys no equity. If the car is totaled early, gap insurance may cover the difference, but the down payment itself is usually gone.</p>
  <p><strong>Ignoring the money factor markup.</strong> Ask what the buy rate is and what rate you are being charged. It is a legitimate question.</p>
  <p><strong>Signing a 12,000-mile allowance when you drive 15,000.</strong> The excess charge is in the contract, and it is not small.</p>
  <p><strong>Forgetting the fees.</strong> Acquisition, disposition, title and registration are real money and mostly due at signing.</p>
  <p><strong>Assuming the residual is a promise of value.</strong> It is a forecast the lender made, and it can be wrong in either direction.</p>

  <h2>Questions people ask</h2>
  <p><strong>Is a lease a good idea?</strong> It is a good idea if you want a new car every few years, drive within the allowance and would rather not own the depreciation. It is a bad idea if you keep cars for a decade.</p>
  <p><strong>What is a good money factor?</strong> Multiply by 2,400 and compare the APR with a car loan or a savings rate. A money factor quoted as 0.003 is a 7.2% APR.</p>
  <p><strong>Can I negotiate a lease?</strong> The capitalized cost, yes. The residual and the buy rate are set by the lender, though a dealer can mark the rate up.</p>
  <p><strong>What happens if I want out early?</strong> You can usually transfer the lease or buy it out. Both cost money, and the early-termination formulas in the contract are not generous.</p>
  <p><strong>Do I pay tax twice if I buy it at the end?</strong> Usually you pay sales tax on the buyout in states that tax the monthly payment, so check your state's rule before counting the residual as the final price.</p>
  <p><strong>Is gap insurance worth it?</strong> On a lease with a small down payment, often yes: it covers the difference between what insurance pays and what the lease says you owe if the car is written off.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/loan-calculator/">Loan calculator</a> for the buying comparison. <a href="https://paycheckbrief.github.io/calculators/budget-calculator/">Budget calculator</a> for whether the payment fits. <a href="https://paycheckbrief.github.io/calculators/net-worth-calculator/">Net worth</a> for what a car does to a balance sheet either way.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The payment is the capitalized cost minus the residual, divided by the term, plus the money factor times the sum of the capitalized cost and the residual, then tax. The money factor is converted to an APR by multiplying by 2,400, which is the industry convention for expressing it. Total cost is every payment plus cash down and fees, with any up-front sales tax if you select that basis.</p>
    <p>No residual value, money factor, dealer discount or manufacturer offer is quoted on this page, because those change monthly and by region, and a figure from anywhere but your own worksheet would be invented. Residuals and buy rates come from the lender, and the contract is the only document that binds them.</p>
    <p>Not modelled: disposition fees charged at return, wear-and-tear charges, early-termination costs, insurance differences between leasing and owning, and any state incentive or registration difference.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial advice. Read the lease contract before signing it, and treat the dealer's worksheet as a claim to check, not a fact.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Car Lease Calculator 2026: Monthly Payment and Total Cost | Paycheck Brief</title>
<meta name="description" content="Work out a car lease payment from the price, residual, money factor and tax, then the total the lease costs over the term, the excess mileage bill and what negotiating the price is worth.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/car-lease-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Car lease: the payment, the total cost, and what the discount is worth">
<meta property="og:description" content="The monthly payment, the total over the term, and the mileage bill waiting at the end.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/car-lease-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Car Lease Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/car-lease-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Car lease calculator", "item": "https://paycheckbrief.github.io/calculators/car-lease-calculator/"}]}</script>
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
