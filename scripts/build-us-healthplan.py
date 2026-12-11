#!/usr/bin/env python3
"""
Create calculators/health-plan-comparison-calculator/index.html.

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
PAGE = "calculators/health-plan-comparison-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("a-prem", "aprem", "Plan A premium, your share, per month", 0, None, 210, "From the plan's rate sheet, not the total premium"),
    ("a-ded", "aded", "Plan A deductible", 0, None, 750, None),
    ("a-coins", "acoins", "Plan A coinsurance after the deductible (%)", 0, 100, 20, None),
    ("a-oop", "aoop", "Plan A out-of-pocket maximum", 1, None, 4500, None),
    ("a-hsa", "ahsa", "Plan A employer HSA or HRA money per year", 0, None, 0, "What the employer puts in, not what you do"),
    ("b-prem", "bprem", "Plan B premium, your share, per month", 0, None, 120, None),
    ("b-ded", "bded", "Plan B deductible", 0, None, 3500, None),
    ("b-coins", "bcoins", "Plan B coinsurance after the deductible (%)", 0, 100, 20, None),
    ("b-oop", "boop", "Plan B out-of-pocket maximum", 1, None, 7000, None),
    ("b-hsa", "bhsa", "Plan B employer HSA or HRA money per year", 0, None, 1000, None),
    ("spend", "spend", "What you expect to spend on care this year", 0, None, 2000, "The allowed amount, before insurance pays"),
]

SELECTS = [
    ("cov", "cov", "Coverage",
     [("self", "Self-only"), ("family", "Family")]),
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
    <button type="button" id="c-go" class="calc-go">Compare the two plans</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The premiums and plan figures in the boxes are an example, not a quote. Replace them with the figures on your own plan summary and rate sheet. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function oop(s,ded,coins,omax){
    var p=Math.min(s, ded+coins*Math.max(0,s-ded));
    return Math.min(p, omax);
  }
  function planCost(v,p,s){ return v[p+'prem']*12 - v[p+'hsa'] + oop(s, v[p+'ded'], v[p+'coins']/100, v[p+'oop']); }
  function compute(v,s){
    var a=planCost(v,'a',v.spend), b=planCost(v,'b',v.spend);
    var diff=Math.abs(a-b), win=a<b?'Plan A':(b<a?'Plan B':'Neither plan');
    var hero=[a===b?'The two plans cost the same at this spending':win+' costs less at this level of care',
      a===b?money(a):money(diff)+' a year less'];
    var rows=[];
    rows.push(['Plan A: premiums for the year',money(v.aprem*12)]);
    rows.push(['Plan A: what you pay for care',money(oop(v.spend,v.aded,v.acoins/100,v.aoop))]);
    rows.push(['Plan A: employer HSA or HRA money',(v.ahsa?'-'+money(v.ahsa):'none')]);
    rows.push(['Plan A: total cost',money(a)]);
    rows.push(['Plan B: premiums for the year',money(v.bprem*12)]);
    rows.push(['Plan B: what you pay for care',money(oop(v.spend,v.bded,v.bcoins/100,v.boop))]);
    rows.push(['Plan B: employer HSA or HRA money',(v.bhsa?'-'+money(v.bhsa):'none')]);
    rows.push(['Plan B: total cost',money(b)]);
    var fixedA=v.aprem*12-v.ahsa, fixedB=v.bprem*12-v.bhsa;
    rows.push(['Head start before any care is used',money(Math.abs(fixedA-fixedB))+' in favour of '+(fixedA<fixedB?'Plan A':(fixedB<fixedA?'Plan B':'neither'))]);
    rows.push(['Gap between the two out-of-pocket maxima',money(Math.abs(v.aoop-v.boop))]);
    var levels=[0,1000,2500,5000,10000,20000], tr=[];
    levels.forEach(function(L){
      var ca=planCost(v,'a',L), cb=planCost(v,'b',L);
      tr.push([money(L), money(ca), money(cb), ca<cb?'Plan A':(cb<ca?'Plan B':'the same')]);
    });
    var oa=planCost(v,'a',v.aoop), ob=planCost(v,'b',v.aoop);
    tr.push(['At Plan A\\u2019s out-of-pocket maximum ('+money(v.aoop)+' of care)', money(oa), money(ob), oa<ob?'Plan A':(ob<oa?'Plan B':'the same')]);
    var table={title:'The two plans at different levels of care',head:['Care used','Plan A','Plan B','Cheaper'],rows:tr};
    var note=[], prev=null, cross=null, hi=Math.max(v.aoop,v.boop);
    for(var x=0;x<=hi;x+=10){
      var d=planCost(v,'a',x)-planCost(v,'b',x);
      if(prev!==null && ((d>0)!==(prev>0))){cross=x;break;}
      prev=d;
    }
    if(cross!==null){
      note.push('The plans swap at about '+money(cross)+' of care. Below that '+(planCost(v,'a',0)<planCost(v,'b',0)?'Plan A':'Plan B')+' costs less; above it the other one does, because the plan with the lower out-of-pocket maximum stops charging sooner.');
    } else {
      note.push('One plan is cheaper at every level of spending: its head start (the premium difference plus any employer HSA money) is bigger than the gap between the two out-of-pocket maxima.');
    }
    if(Math.abs(v.aoop-v.boop) > Math.abs(fixedA-fixedB)){
      note.push('The out-of-pocket maxima are further apart ('+money(Math.abs(v.aoop-v.boop))+') than the head start ('+money(Math.abs(fixedA-fixedB))+'), so one bad year can overturn the cheaper premium.');
    }
    note.push('Employer HSA money is not cash: it pays only for qualified medical costs, and it rolls over if you do not spend it. It is counted here as a reduction in what the year costs you.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Health plan comparison</span></nav>
  <h1>Health plan comparison calculator: what two plans cost over a year</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">A lower premium and a higher deductible is a bet on your own health, and the bet has a price you can work out. Enter both plans from your open-enrollment sheet and see the year's cost at the spending you expect, then at every level either side of it, and the point where the cheaper plan changes.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>Why the premium is the wrong number to compare</h2>
  <p>A plan with a $120 premium and a $3,500 deductible can cost less than a plan with a $210 premium and a $750 deductible, or more, depending on one thing: how much care you use. The premium is fixed and the care is not, so comparing premiums answers a question nobody asked. What you want is the whole year: twelve premiums, plus what you actually pay for care, minus whatever the employer puts into an HSA or HRA.</p>
  <p>Three figures decide it. The annual premium difference. Any employer HSA or HRA money, which belongs to you and pays medical bills. And the gap between the two out-of-pocket maxima, which is the most the year can cost you above your premiums. The first two are a head start for one plan; the third is the size of the hole it could fall into.</p>

  <h2>Doing it in your head</h2>
  <p>Add the premium difference to the employer HSA money. That is the head start the cheaper-premium plan has before anyone sees a doctor. Then compare it with the gap between the two out-of-pocket maxima. If the head start is larger, the cheaper-premium plan wins at every level of spending, including a terrible year, and the decision is easy. If the gap between the maxima is larger, a bad year can overturn it, and you have to think about what you expect to spend.</p>
  <p>In the example set in the boxes, Plan B's head start is $2,080 a year ($1,080 of premium plus $1,000 of employer HSA money) and the gap between the maxima is $2,500. The head start is smaller, so the answer depends on the year, which is exactly the case worth calculating.</p>

  <h2>A worked year</h2>
  <p>Plan A: $210 a month, $750 deductible, 20% coinsurance, $4,500 out-of-pocket maximum, no HSA money. Plan B: $120 a month, $3,500 deductible, 20% coinsurance, $7,000 maximum, and the employer puts $1,000 in an HSA.</p>
  <p><strong>A quiet year, $2,000 of care.</strong> Plan A pays out $750 of deductible plus 20% of the remaining $1,250, so you pay $1,000 of care on top of $2,520 of premiums: $3,520. Plan B's $2,000 sits entirely inside the deductible, so you pay all of it, but the premium is $1,440 and the employer's $1,000 comes off: $2,440. Plan B is $1,080 cheaper.</p>
  <p><strong>A middling year, $5,000 of care.</strong> Plan A: $750 plus 20% of $4,250, which is $1,600, so $4,120 with premiums. Plan B: $3,500 plus 20% of $1,500, which is $3,800, so $4,240. Plan A is now $120 cheaper. The crossover is around $3,350 of care, and past it the low-premium plan loses by the same $120 until the out-of-pocket maxima start to bind.</p>
  <p><strong>A bad year, $20,000 of care.</strong> Plan A hits its $4,500 ceiling, so $7,020 all in. Plan B is at $3,500 of deductible plus 20% of $16,500, which is $6,800, so $7,240. Plan A is $220 cheaper. Plan B reaches its own ceiling at $21,000 of care, where the gap is $420, and that is as bad as it gets: above the two maxima the difference stops growing, because neither plan can charge more.</p>
  <p>The shape of that is the whole lesson. The high-deductible plan is cheaper in a healthy year, roughly level in the middle, and more expensive in a bad year by the gap between the two maxima, less the head start.</p>

  <h2>The rules behind the numbers</h2>
  <p><strong>Preventive care is free on both.</strong> Under the Affordable Care Act, in-network preventive services have to be covered with no deductible and no copay, so a check-up, a screening or a vaccination does not use up a high deductible. That is why an HDHP year is not automatically an expensive year.</p>
  <p><strong>An out-of-pocket maximum is a real ceiling, for in-network care.</strong> For 2026 the ACA cap on in-network cost sharing is $10,600 for self-only coverage and $21,200 for anything else, so no compliant plan can require more than that. The limit counts deductibles, copays and coinsurance, not premiums, and it does not cover out-of-network care or anything the plan does not cover at all.</p>
  <p><strong>A high-deductible plan is defined by the tax code.</strong> For 2026 a plan counts as an HDHP only if the deductible is at least $1,700 for self-only coverage or $3,400 for family coverage, and its out-of-pocket maximum is no more than $8,500 or $17,000 respectively. Below the minimum it is not an HDHP and you cannot put money in an HSA alongside it.</p>
  <p><strong>The HSA limits for 2026 are $4,400 for self-only coverage and $8,750 for family coverage</strong>, plus $1,000 of catch-up from age 55. Contributions through payroll avoid income tax and FICA, the balance rolls over every year, and withdrawals for qualified medical costs are tax-free. Money taken out for anything else before 65 is taxed and carries a 20% additional tax.</p>
  <p><strong>An HSA cannot normally pay your premiums.</strong> There are exceptions: COBRA coverage, coverage while you are receiving unemployment benefits, long-term care insurance, and Medicare premiums including Part B, Part D and Medicare Advantage.</p>

  <h2>Mistakes this page will not catch for you</h2>
  <p><strong>Counting the total premium instead of your share.</strong> Use what comes out of your paycheck; the employer's share is not your cost.</p>
  <p><strong>Ignoring employer HSA money.</strong> A $1,000 contribution is $1,000 of medical care you do not pay for, and it is often what makes the high-deductible plan win.</p>
  <p><strong>Comparing networks last.</strong> A cheaper plan that does not cover your doctor, your hospital or your drug is not cheaper. Check the formulary and the network before the arithmetic matters.</p>
  <p><strong>Forgetting that the deductible starts again on 1 January.</strong> A December bill and a January bill can cost very different amounts.</p>
  <p><strong>Assuming the family deductible is per person.</strong> Many family plans have a deductible that has to be met across the family before anyone gets coinsurance, with an embedded per-person limit. The two behave very differently in a year when one person is sick.</p>
  <p><strong>Spending the HSA on things you would have bought anyway.</strong> It is a real benefit either way, but a balance you leave invested is the reason the account is worth more than its contribution.</p>

  <h2>Questions people ask</h2>
  <p><strong>Is a high-deductible plan worth it?</strong> It is worth it when the premium saving plus the employer HSA money is larger than the extra you would pay in a bad year. The table above shows where that flips for your numbers.</p>
  <p><strong>What if I have a bad year?</strong> The out-of-pocket maximum is the answer: that is the most the plan can cost you for in-network care. Compare the two maxima, not the two deductibles.</p>
  <p><strong>Can I switch plans mid-year?</strong> Outside open enrollment, only with a qualifying life event such as a marriage, a birth, a move or losing other coverage. Otherwise you wait for the next open enrollment.</p>
  <p><strong>Does the HSA expire?</strong> No. It is yours, it rolls over, and it follows you when you change jobs. You can keep spending it after you leave the plan.</p>
  <p><strong>Is maternity cover included?</strong> Pregnancy and maternity care are essential health benefits, so they must be covered, but the deductible and coinsurance still apply to the delivery. Prenatal visits classed as preventive care are covered with no cost sharing.</p>
  <p><strong>What about a copay plan with office visits at $30?</strong> This calculator models a deductible followed by coinsurance. Copays for visits and drugs usually sit outside the deductible, which makes the real cost lower than the figure here. Use the figure as an upper bound for the care it does not model.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/hsa-calculator/">HSA calculator</a> for what the account is worth with the tax saving and growth. <a href="https://paycheckbrief.github.io/paycheck-calculator/">Take-home pay</a> for what the premium does to your paycheck. <a href="https://paycheckbrief.github.io/calculators/budget-calculator/">Budget calculator</a> for fitting the premium in.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>Each plan is costed as twelve premiums, plus what you pay for care at the spending you enter, minus any employer HSA or HRA contribution. Care costs are the deductible, then the coinsurance rate on the rest, capped at the plan's out-of-pocket maximum, and never more than the care itself. The model assumes in-network care, that all spending counts towards the deductible, and that nothing is covered by a fixed copay.</p>
    <p>2026 HSA and high-deductible plan figures: IRS Revenue Procedure 2025-19, <a href="https://www.irs.gov/pub/irs-drop/rp-25-19.pdf">irs.gov</a>. 2026 ACA limit on in-network cost sharing: CMS premium adjustment guidance for the 2027 benefit year, which restates the 2026 figures of $10,600 and $21,200, <a href="https://www.cms.gov/files/document/2027-papi-parameters-guidance-2026-01-29.pdf">cms.gov</a>. Preventive care and essential health benefits: Affordable Care Act sections 2713 and 1302. HSA rules on premiums and on non-medical withdrawals: Internal Revenue Code section 223.</p>
    <p>No premium, deductible or network is quoted on this page, because those are your plan's numbers and a national average would be invented. Nothing you type is stored or sent.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial or insurance advice. It does not model out-of-network care, drug tiers, embedded family deductibles or tax on the premiums.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Health Plan Comparison Calculator 2026: Two Plans, One Year | Paycheck Brief</title>
<meta name="description" content="Compare two health plans over a year: premiums, deductible, coinsurance, out-of-pocket maximum and employer HSA money, plus the level of care where the cheaper plan changes.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/health-plan-comparison-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Health Plan Comparison: two plans, one year">
<meta property="og:description" content="What each plan costs over a year, and the level of care where the cheaper one changes.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/health-plan-comparison-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Health Plan Comparison Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/health-plan-comparison-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Health plan comparison calculator", "item": "https://paycheckbrief.github.io/calculators/health-plan-comparison-calculator/"}]}</script>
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
