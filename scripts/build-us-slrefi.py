#!/usr/bin/env python3
"""
Create calculators/student-loan-refinance-calculator/index.html.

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
PAGE = "calculators/student-loan-refinance-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("r-bal", "bal", "Balance you would refinance", 0, None, 28000, None),
    ("r-rate", "rate", "Current interest rate (%)", 0, 30, 6.5, "The weighted average if you have several loans"),
    ("r-months", "months", "Months left on the current loan", 1, 480, 108, None),
    ("r-new", "new", "New interest rate (%)", 0, 30, 4.9, None),
    ("r-term", "term", "New term in months", 1, 480, 60, None),
    ("r-fees", "fees", "Fees paid to refinance", 0, None, 0, "Origination or processing fees, if any"),
]

SELECTS = [
    ("r-type", "type", "New loan rate type",
     [("fixed", "Fixed rate"), ("variable", "Variable rate")]),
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
  <p class="calc-note">The figures in the boxes are an example, not an offer. Replace them with your own balance and rate, and with the rate you were actually quoted, including any fees. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function pay(P,rate,n){
    var r=rate/1200;
    if(r<=0) return P/n;
    return P*r/(1-Math.pow(1+r,-n));
  }
  function compute(v,s){
    var p0=pay(v.bal,v.rate,v.months), p1=pay(v.bal,v.new,v.term);
    var i0=p0*v.months-v.bal, i1=p1*v.term-v.bal;
    var saveMonth=p0-p1;
    var saveTotal=i0-i1-v.fees;
    var hero=['New monthly payment',money(p1)];
    var rows=[];
    rows.push(['Current payment',money(p0)]);
    rows.push(['New payment',money(p1)]);
    rows.push([saveMonth>=0?'Lower payment':'Higher payment',money(Math.abs(saveMonth))+' a month']);
    rows.push(['Interest left on the current loan',money(i0)]);
    rows.push(['Interest on the new loan',money(i1)]);
    rows.push(['Fees',money(v.fees)]);
    rows.push([saveTotal>=0?'Interest saved over the life of the loan':'Extra interest over the life of the loan',money(Math.abs(saveTotal))]);
    rows.push(['Payments left on the current loan',v.months.toLocaleString('en-US')]);
    rows.push(['Payments on the new loan',v.term.toLocaleString('en-US')]);
    if(saveMonth>0){rows.push(['Months to recover the fees',v.fees>0?Math.ceil(v.fees/saveMonth).toLocaleString('en-US'):'no fees']);}
    var tr=[], rates=[v.new-1,v.new,v.new+1];
    rates.forEach(function(r){
      if(r<0) return;
      var p=pay(v.bal,r,v.term);
      tr.push([pct(r), money(p), money(p*v.term-v.bal)]);
    });
    var table={title:'If the rate you are offered is not the one you hoped for',head:['New rate','Monthly payment','Interest over the new term'],rows:tr};
    var note=[];
    if(saveTotal<0){note.push('This refinance lowers the payment and costs you more: the new term is long enough that the extra interest outweighs the lower rate. That can still be the right choice for cash flow, but it is not a saving, and the page will not call it one.');}
    if(v.term>v.months){note.push('The new term is longer than what is left on the current loan, so the payment falls partly because you are borrowing for more years, not only because the rate is lower. Compare the two interest figures, not the two payments.');}
    if(s.type==='variable'){note.push('A variable rate can rise. The payment shown is today\\u2019s, and the lender\\u2019s cap and adjustment schedule decide what it becomes; a variable refinance that starts below your fixed rate can end above it.');}
    note.push('Refinancing federal loans into a private loan is one way: you cannot refinance back into a federal loan, and the federal repayment plans, forgiveness programs and death or disability discharge do not come with it.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Student loan refinance</span></nav>
  <h1>Student loan refinance calculator: the payment, the interest, and what you give up</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">A lower rate is not the same as a saving. Enter your balance, your current loan and the offer you were quoted, and see the new payment, the interest over the life of each loan, and whether the term is doing the work the rate is taking credit for.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What refinancing is</h2>
  <p>A refinance is a new loan that pays off the old one. The old loan closes, the new loan starts, and everything you agreed to the first time is replaced by what you agree to now. That is why the rate is only half the question: the term, the fees, whether the rate is fixed, and what happens if you lose your job are all part of the new deal.</p>
  <p>Refinancing a private student loan is mostly arithmetic: a lower rate for the same term saves interest, and a shorter term saves more. Refinancing a federal loan is arithmetic plus a decision about insurance you already own, and it is the decision most people get wrong.</p>

  <h2>A worked example</h2>
  <p>$28,000 at 6.5% with 108 months left: the payment is $343.13 and the interest still to come is $9,057.65. An offer at 4.9% over 60 months gives a payment of $527.11 and $3,626.76 of interest, so the rate cut plus the shorter term saves $5,430.89. The payment goes up by $184 a month to get there, which is the trade most refinance offers actually are.</p>
  <p>Same 4.9% over the same 108 months and the payment falls to $321.13 with $6,682.54 of interest, a saving of $2,375. Over 120 months the payment falls further, to $295.62, and the interest rises to $7,474: still a saving against the current loan, but $3,847 less of one than the 108-month version. That is the whole reason this page shows both the payment and the interest. A lender quoting "lower your payment" is telling you about the term, not the rate.</p>
  <p>Fees work the same way. A $500 origination fee against a $184 monthly saving takes about three months to recover; against a $10 monthly saving it takes four years, by which time you may have refinanced again.</p>

  <h2>The part that is not arithmetic</h2>
  <p>If any of the balance is a federal loan, refinancing it into a private loan means giving up things that are not priced in the rate. The Consumer Financial Protection Bureau lists them plainly, and the list is worth reading before the offer:</p>
  <p><strong>Income-driven repayment.</strong> Payments based on your income, with a path to forgiveness after a set number of years, exist only on federal loans. Private loans have no equivalent.</p>
  <p><strong>Public Service Loan Forgiveness.</strong> A federal program that can wipe the remaining balance after 120 qualifying payments while you work for a qualifying employer. Refinance into a private loan and the clock stops mattering: you are no longer in the program.</p>
  <p><strong>Deferment and forbearance.</strong> Federal loans have options if you lose your job or go back to school. Private lenders may offer something similar, but it is their policy, not your right.</p>
  <p><strong>Death and disability discharge.</strong> Federal loans are discharged if the borrower dies or becomes permanently disabled. Many private lenders offer this too, but not all, and it is a contract term to check rather than assume.</p>
  <p><strong>The option to go back.</strong> There is none. Refinancing a federal loan into a private one cannot be reversed, so the decision is one-way.</p>
  <p>If you are working toward PSLF, are on an income-driven plan you could not afford to leave, or have a balance you expect to be forgiven, the honest answer is usually that the rate cut is not worth what it costs. If you have a steady income, private loans or federal loans you will repay in full anyway, and a genuinely lower fixed rate, refinancing is straightforward.</p>

  <h2>Fixed or variable</h2>
  <p>A fixed rate is the number you can plan around. A variable rate is usually lower at the start and moves with an index, within caps set by the contract. On a five-year loan a variable rate can work out; on a fifteen-year loan it is a bet that rates do not rise for fifteen years. The calculator shows today's payment either way, and the page will not pretend to know where the index goes.</p>

  <h2>What to compare, in order</h2>
  <p>First the APR, which includes the fees, not just the headline rate. Then the term, because that is what sets the payment and the total interest. Then whether the rate is fixed. Then the fee list: origination, processing, any prepayment penalty. Then the servicing, which is who you call when something goes wrong. Then, if a cosigner is being released, whether that happens at signing or after a run of on-time payments.</p>

  <h2>Mistakes</h2>
  <p><strong>Refinancing federal loans while working toward forgiveness.</strong> The most expensive mistake in this market, and the one the marketing never mentions.</p>
  <p><strong>Comparing payments instead of interest.</strong> A longer term always lowers the payment, and often raises the cost.</p>
  <p><strong>Ignoring the fees in the APR.</strong> A rate that is 0.3% lower with a 2% fee can take years to pay for itself.</p>
  <p><strong>Taking a variable rate for a long term.</strong> The initial payment is not the payment.</p>
  <p><strong>Refinancing into a home equity loan.</strong> It can be cheaper and it puts your home behind the debt. The CFPB's warning about this is not a formality.</p>
  <p><strong>Forgetting the student loan interest deduction.</strong> If you fold other debt into the refinance, the new loan may no longer qualify.</p>

  <h2>Questions people ask</h2>
  <p><strong>Is refinancing student loans worth it?</strong> On private loans with a lower fixed rate and the same term, usually yes. On federal loans, only if you are certain you will not need the federal protections or forgiveness.</p>
  <p><strong>Will refinancing hurt my credit?</strong> There is a hard inquiry and a new account, so a small short-term dip; shopping several lenders within a short window usually counts as one inquiry for scoring purposes.</p>
  <p><strong>Can I refinance only some of my loans?</strong> Usually yes, and it is often the right move: keep the federal loans you might want forgiveness on and refinance the rest.</p>
  <p><strong>Do I need a cosigner?</strong> It helps the rate if your credit or income is thin. Check when the cosigner is released, and get it in writing.</p>
  <p><strong>What happens to my credit history if I refinance?</strong> The old loans are paid off and closed, and the new one reports as a new account. The payment history on the closed loans stays.</p>
  <p><strong>Can I refinance again later?</strong> Yes, if rates fall or your credit improves. Each refinance is a new loan with its own fees.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/debt-consolidation-calculator/">Debt consolidation</a> for the wider version of this question. <a href="https://paycheckbrief.github.io/calculators/credit-card-payoff-calculator/">Credit card payoff</a> for the debt that costs more than any student loan. <a href="https://paycheckbrief.github.io/calculators/debt-to-income-ratio-calculator/">Debt-to-income ratio</a> for what a lender will see.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>Both loans are amortised at their own rate and term, and the interest figure is the total of the payments minus the balance. The saving is the current interest minus the new interest minus the fees. Nothing is discounted for inflation, and no rate is quoted as typical.</p>
    <p>What refinancing a federal loan gives up, the irreversibility, the PSLF figure of 120 qualifying payments, the variable-rate risk, the loss of the student loan interest deduction when other debt is folded in, and the home equity warning: Consumer Financial Protection Bureau, <a href="https://www.consumerfinance.gov/ask-cfpb/should-i-consolidate-refinance-student-loans-en-561/">Should I consolidate or refinance my student loans?</a>. Federal loan and PSLF programme pages: <a href="https://studentaid.gov/">studentaid.gov</a>.</p>
    <p>No lender rate, fee or offer is quoted, because refinance pricing depends on your credit and income and any figure here would be invented.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial advice. It does not model tax, cosigner arrangements, or any forgiveness you may already qualify for.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Student Loan Refinance Calculator 2026: Payment and Interest Saved | Paycheck Brief</title>
<meta name="description" content="Compare your current student loan with a refinance: the new payment, the interest saved or lost over the life of the loan, the months it takes to recover the fees, and what refinancing a federal loan gives up.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/student-loan-refinance-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Student loan refinance: the payment, the interest, and what you give up">
<meta property="og:description" content="The new payment, the interest saved or lost, and the federal protections that do not survive the move.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/student-loan-refinance-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Student Loan Refinance Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/student-loan-refinance-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Student loan refinance calculator", "item": "https://paycheckbrief.github.io/calculators/student-loan-refinance-calculator/"}]}</script>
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
