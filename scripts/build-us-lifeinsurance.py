#!/usr/bin/env python3
"""
Create calculators/life-insurance-needs-calculator/index.html.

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
PAGE = "calculators/life-insurance-needs-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("l-income", "income", "Income to replace, per year", 0, None, 75000, "Your pay before tax, or the share of it the household relies on"),
    ("l-years", "years", "Years of income your family would need", 1, 60, 15, "Until the youngest child is independent, or until retirement"),
    ("l-mortgage", "mortgage", "Mortgage balance", 0, None, 250000, None),
    ("l-debts", "debts", "Other debts", 0, None, 25000, "Cards, car loans, student loans"),
    ("l-edu", "edu", "Education you want to fund, per child", 0, None, 50000, None),
    ("l-kids", "kids", "Children to fund", 0, 10, 1, None),
    ("l-final", "final", "Final expenses", 0, None, 10000, "Funeral, medical bills, probate"),
    ("l-savings", "savings", "Savings and investments your family could use", 0, None, 60000, "Not the house they live in"),
    ("l-existing", "existing", "Life insurance you already have", 0, None, 150000, "Including group cover through work"),
]

SELECTS = [
    ("l-disc", "disc", "Income replacement",
     [("0", "Add the years up, no investment return"),
      ("0.03", "Invested at 3% a year above inflation"),
      ("0.04", "Invested at 4% a year above inflation"),
      ("0.05", "Invested at 5% a year above inflation")]),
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
    <button type="button" id="c-go" class="calc-go">Work out the cover</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not advice about your family. Replace them with your own numbers. No premium is quoted, because life insurance prices depend on your age and health and any figure here would be invented. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function factor(years,r){
    if(!r) return years;
    return (1-Math.pow(1+r,-years))/r;
  }
  function needs(v,s){
    var f=factor(v.years, parseFloat(s.disc)||0);
    var inc=v.income*f;
    var total=inc+v.mortgage+v.debts+v.edu*v.kids+v.final;
    return {inc:inc,f:f,total:total,gap:total-v.savings-v.existing};
  }
  function compute(v,s){
    var n=needs(v,s);
    var gap=n.gap;
    var hero=[gap>0?'Coverage gap':'Covered by what you have',
      money(Math.abs(gap))];
    var rows=[];
    rows.push(['Income replaced over '+v.years+' years',money(n.inc)+(n.f!==v.years?' ('+n.f.toFixed(1)+' times income, not '+v.years+')':'')]);
    rows.push(['Mortgage',money(v.mortgage)]);
    rows.push(['Other debts',money(v.debts)]);
    rows.push(['Education for '+v.kids+' child'+(v.kids===1?'':'ren'),money(v.edu*v.kids)]);
    rows.push(['Final expenses',money(v.final)]);
    rows.push(['Total need',money(n.total)]);
    rows.push(['Less savings and investments','-'+money(v.savings)]);
    rows.push(['Less insurance already in place','-'+money(v.existing)]);
    rows.push([gap>0?'Coverage gap':'Surplus cover',money(Math.abs(gap))]);
    rows.push(['The gap as a multiple of income',v.income>0?(gap/v.income).toFixed(1)+' times':'no income entered']);
    rows.push(['Years of income the gap replaces',v.income>0?(gap/v.income).toFixed(1)+' years':'no income entered']);
    var tr=[], years=[5,10,15,20,25,30];
    years.forEach(function(Y){
      var g=needs({income:v.income,years:Y,mortgage:v.mortgage,debts:v.debts,edu:v.edu,kids:v.kids,final:v.final,savings:v.savings,existing:v.existing},s).gap;
      tr.push([Y+' years',money(g>0?g:0)]);
    });
    var table={title:'The gap at different lengths of income replacement',head:['Years of income','Coverage needed'],rows:tr};
    var note=[];
    if(gap<=0){note.push('Your savings and existing cover already meet this estimate of the need. Check that the existing cover is term or permanent cover you control, not group cover that ends with a job, and that the savings are not the house.');}
    if(n.f!==v.years){note.push('Invested money is why the income line is not simply income times years: a lump sum that is drawn down and grows needs less than the sum of the withdrawals.');}
    note.push('Group life insurance through work usually ends when the job does, or can be converted at a much higher price. Count only the cover that would still be there if you changed jobs.');
    note.push('Social Security pays survivor benefits to a spouse and children, with a family maximum, and a one-time payment of $255. This calculator does not subtract them, because the amount depends on your earnings record; the SSA page linked below shows what your family would get.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Life insurance needs</span></nav>
  <h1>Life insurance needs calculator: how much cover your family would need</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">The cover your household would need if your pay stopped, worked out from your own income, mortgage, debts and plans, minus what your family could already draw on. It gives you a number to take to a quote, and the multiple of your income it works out to, so you can see whether the "ten times your salary" shorthand is anywhere near right for you.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What the number is made of</h2>
  <p>Life insurance replaces money, so the question is what money would stop. Three things: the income the household lives on, the debts that would still have to be paid, and the costs that arrive with a death. Then you subtract what the family already has, because insurance only has to cover the gap.</p>
  <p>On the income side, the honest question is how many years of it your family would need, not how many years you would like. Until the youngest child is independent is the usual answer, and for a partner with no income of their own it can be longer. On the debt side, the mortgage is the big one, and the point of covering it is that the family does not have to sell the house in the worst year of their lives. Education is optional in the arithmetic and expensive in reality, which is exactly why it is a box you fill in rather than an assumption.</p>
  <p>What you subtract matters as much. Savings, investments and existing policies are money the family would actually have. The house they live in is not, which is why it is not in the list: selling it is not a plan.</p>

  <h2>The "ten times your salary" rule</h2>
  <p>Ten times income is a shorthand, and like most shorthands it is right often enough to be useful and wrong often enough to be dangerous. It ignores your mortgage, it ignores whether your partner earns, it ignores whether you have children, and it ignores what you already have. For a renter with no children and a working partner it is far too much; for the sole earner with three children and a large mortgage it is far too little.</p>
  <p>Use it as a sanity check on the number this page gives you, not the other way round. If the two are far apart, the reason is usually one of the things the shorthand leaves out, and the boxes above will show you which.</p>

  <h2>A worked example</h2>
  <p>Income $75,000, fifteen years of replacement, a $250,000 mortgage, $25,000 of other debts, $50,000 of education for one child, $10,000 of final expenses, $60,000 of savings and $150,000 of cover already in place, including group cover at work.</p>
  <p>Fifteen years of income is $1,125,000. Add the debts, the education and the final expenses and the need is $1,460,000. Subtract the savings and the existing cover and the gap is <strong>$1,250,000</strong>, which is 16.7 times income. That is a large number, and it is large because fifteen years of a salary is a large number: the arithmetic is not doing anything clever.</p>
  <p>Now change the income replacement to "invested at 4% a year above inflation". The same fifteen years of income becomes $833,850 instead of $1,125,000, the need falls to $1,118,850 and the gap to $908,850, or 12.1 times income. Both answers are defensible and they answer different questions: the first is what the withdrawals add up to, the second is what a lump sum would have to be if it were invested and drawn down. The second is the one that matches how a payout is actually used, and it is the reason a good adviser asks about the return assumption before quoting a figure.</p>

  <h2>What this calculator does not subtract</h2>
  <p><strong>Social Security survivor benefits.</strong> A surviving spouse can get a benefit from age 60, starting at 71.5% of the deceased's benefit and rising to 100% at the survivor full retirement age of 66 to 67, and children generally get 75% of the parent's benefit, subject to a family maximum. There is also a one-time payment of $255. These are real money and this page does not subtract them, because the amount depends on your own earnings record. The <a href="https://www.ssa.gov/benefits/survivors/">SSA survivor pages</a> will show what your family would get, and you can enter that as savings if you want the arithmetic to include it.</p>
  <p><strong>Group cover that ends with the job.</strong> Group life through an employer is usually a multiple of salary and usually stops, or becomes far more expensive to convert, when you leave. If you are counting it, count it, but know that it is not the same as a policy you own.</p>
  <p><strong>Anything a partner would earn.</strong> If your partner works, their income continues, and a careful calculation nets the two against household spending rather than replacing yours in full. This page keeps it simple and gives you the higher figure.</p>

  <h2>Term and permanent, in one paragraph each</h2>
  <p><strong>Term</strong> pays if you die during a set number of years, and costs a fraction of permanent cover for the same death benefit. It matches the need this page calculates, which is a need that shrinks as the mortgage is paid and the children grow up.</p>
  <p><strong>Permanent</strong> cover lasts your whole life, builds a cash value, and costs several times as much for the same death benefit. It has uses, mainly estate planning and covering a lifelong dependant, but it is not the cheap way to replace income for fifteen years.</p>

  <h2>Mistakes</h2>
  <p><strong>Insuring the wrong person.</strong> The cover belongs on the earner, or on the person whose unpaid work would have to be bought if they died. A stay-at-home parent's work is childcare and household work, and replacing it is a real cost.</p>
  <p><strong>Counting group cover as if it were yours.</strong> It usually is not portable.</p>
  <p><strong>Forgetting final expenses.</strong> A funeral, medical bills and probate costs arrive before any policy pays out.</p>
  <p><strong>Insuring children before the earner.</strong> A child's death is devastating and not a financial catastrophe; the earner's is both.</p>
  <p><strong>Buying a round number.</strong> A policy for exactly $1,000,000 when the gap is $640,000 is money spent on nothing.</p>
  <p><strong>Never reviewing it.</strong> A new mortgage, a new child or a new job changes the number, and the cheapest time to fix a gap is before anyone needs it.</p>

  <h2>Questions people ask</h2>
  <p><strong>How much life insurance do I need?</strong> The gap above: need minus what your family already has. For most households with a mortgage and children it lands between ten and twenty times income.</p>
  <p><strong>Do I need any if I am single with no children?</strong> Usually only enough to cover final expenses and any debts a cosigner or parent would inherit, unless someone else depends on your income.</p>
  <p><strong>Does a stay-at-home parent need cover?</strong> If their death would mean paying for childcare, yes. Enter the cost of replacing that work as the income figure.</p>
  <p><strong>Is mortgage protection insurance the same thing?</strong> No. It pays the lender a shrinking balance and is usually more expensive than term cover for the same job.</p>
  <p><strong>Can I have too much?</strong> You can pay for cover you do not need. Insurers will underwrite up to a level they can justify, but nothing stops you from buying more than the gap.</p>
  <p><strong>How long should the term be?</strong> Long enough to cover the years you entered: until the youngest child is independent and the mortgage is paid, whichever is later.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/health-plan-comparison-calculator/">Health plan comparison</a> for the other insurance decision at open enrollment. <a href="https://paycheckbrief.github.io/fees-and-banks/where-to-keep-an-emergency-fund/">Where to keep an emergency fund</a> for the cover you build yourself. <a href="https://paycheckbrief.github.io/calculators/mortgage-calculator/">Mortgage calculator</a> for the balance that drives the debt line.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The need is the income replacement plus mortgage, other debts, education and final expenses, minus savings and existing cover. Income replacement is either income times years, or the present value of that many years of withdrawals at the return you choose. Everything is in today's money: the years and the return are both real, after inflation.</p>
    <p>Survivor benefit figures and the $255 payment: Social Security Administration, <a href="https://www.ssa.gov/benefits/survivors/survivorchartred.html">What you could get from Survivor benefits</a>. Nothing on this page quotes a premium, because life insurance prices depend on age, health and term, and an average would be invented.</p>
    <p>No return on investments is promised: the 3%, 4% and 5% options are assumptions you choose, not forecasts, and a real return of 4% over decades is not guaranteed.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not financial or insurance advice. It does not model tax on the payout, estate taxes, or the cost of cover itself.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Life Insurance Needs Calculator 2026: How Much Cover Your Family Needs | Paycheck Brief</title>
<meta name="description" content="Work out how much life insurance your family would need from your income, mortgage, debts, education plans and the cover you already have, and see what the gap is worth as a multiple of your pay.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Life insurance needs: how much cover your family needs">
<meta property="og:description" content="The cover your family would need, minus what you already have, and what the gap is worth in years of income.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Life Insurance Needs Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Life insurance needs calculator", "item": "https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/"}]}</script>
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
