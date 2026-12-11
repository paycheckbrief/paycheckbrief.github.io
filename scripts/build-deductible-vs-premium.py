#!/usr/bin/env python3
"""
Create calculators/deductible-vs-premium-calculator/index.html.

Run from the repository root:  python3 scripts/build-ccmin-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/deductible-vs-premium-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("d-prem1", "prem1", "Plan A: premium a month", 0, None, 320, "What comes out of your pay each month"),
    ("d-ded1", "ded1", "Plan A: deductible", 0, None, 500, "What you pay before the plan pays"),
    ("d-oop1", "oop1", "Plan A: out-of-pocket maximum", 0, None, 4500, "The most the plan lets you pay in a year"),
    ("d-prem2", "prem2", "Plan B: premium a month", 0, None, 210, "The cheaper premium"),
    ("d-ded2", "ded2", "Plan B: deductible", 0, None, 3000, "The higher deductible that comes with it"),
    ("d-oop2", "oop2", "Plan B: out-of-pocket maximum", 0, None, 7000, "The higher ceiling"),
    ("d-care", "care", "Care you expect to use this year", 0, None, 2000, "Billed charges before the plan pays anything"),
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
  function spend(prem, ded, oop, care){
    // the plan pays nothing until the deductible, then covers the rest until the
    // out-of-pocket maximum; coinsurance is not modelled, and the page says so
    var medical=Math.min(Math.min(care, ded), oop);
    var year=prem*12+medical;
    return {premium:prem*12, medical:medical, year:year};
  }
  function compute(v,s){
    var a=spend(v.prem1, v.ded1, v.oop1, v.care);
    var b=spend(v.prem2, v.ded2, v.oop2, v.care);
    var hero=['Plan A costs this year', money(a.year)];
    var rows=[];
    rows.push(['PLAN A','']);
    rows.push(['Premiums for the year', money(a.premium)]);
    rows.push(['Deductible', money(v.ded1)]);
    rows.push(['Out-of-pocket maximum', money(v.oop1)]);
    rows.push(['What you pay for care', money(a.medical)]);
    rows.push(['Total for the year', money(a.year)]);
    rows.push(['PLAN B','']);
    rows.push(['Premiums for the year', money(b.premium)]);
    rows.push(['Deductible', money(v.ded2)]);
    rows.push(['Out-of-pocket maximum', money(v.oop2)]);
    rows.push(['What you pay for care', money(b.medical)]);
    rows.push(['Total for the year', money(b.year)]);
    rows.push(['THE COMPARISON','']);
    var diff=a.year-b.year;
    rows.push([diff>0?'Plan B is cheaper by':'Plan A is cheaper by', money(Math.abs(diff))]);
    var extraPrem=(v.prem1-v.prem2)*12, extraRisk=v.oop2-v.oop1;
    rows.push(['Extra premium Plan A costs a year', money(extraPrem)]);
    rows.push(['Lower ceiling Plan A protects you with', money(extraRisk)]);
    var tr=[], cares=[0,500,1000,2000,4000,8000,15000];
    cares.forEach(function(c){
      var x=spend(v.prem1,v.ded1,v.oop1,c), y=spend(v.prem2,v.ded2,v.oop2,c);
      tr.push([money(c), money(x.year), money(y.year), money(x.year-y.year)]);
    });
    var table={title:'Which plan wins at different amounts of care',head:['Care used','Plan A','Plan B','A minus B'],rows:tr};
    var note=[];
    note.push('The cheap premium is a bet that you will not use much care. The expensive premium is a bet that you will. The table shows the amount of care at which the bet flips, which is the only number that matters when you choose.');
    note.push('This models the deductible and the out-of-pocket maximum only. Coinsurance between the two, copays for visits and drugs, and networks are not in it, so a real plan comparison needs the summary of benefits for each plan.');
    note.push('A deductible is what you pay before the plan pays; the out-of-pocket maximum is the most you pay in a year for covered care. Both are defined by the plan and published in its summary.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Deductible vs premium</span></nav>
  <h1>Deductible versus premium calculator: which plan costs less over a year</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>5 min read</span>
    </div>
  <p class="lede">A low premium with a high deductible is a bet that you will not use much care. A high premium with a low deductible is the opposite bet. Enter both plans and the care you expect, and see the year's total for each, then the table that shows the amount of care where the answer flips.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What the two numbers mean</h2>
  <p>The <strong>deductible</strong> is what you pay for covered care before the plan starts paying. The <strong>out-of-pocket maximum</strong> is the most you pay in a year for covered care; after that the plan pays everything in its network. Between the two sits coinsurance, a share of each bill, which this calculator leaves out and says so.</p>
  <p>That is why a plan comparison is not a premium comparison. The premium is certain and monthly. The deductible is conditional: you pay it only if you use care, and you stop paying it once the out-of-pocket maximum is reached.</p>

  <h2>A worked example</h2>
  <p>Plan A: $320 a month, $500 deductible, $4,500 out-of-pocket maximum. Plan B: $210 a month, $3,000 deductible, $7,000 maximum. You expect $2,000 of care.</p>
  <p>Plan A costs $3,840 in premiums plus $500 of care, $4,340. Plan B costs $2,520 plus $2,000, $4,520. Plan A is cheaper by $180 in a year when you use $2,000 of care, even though its premium is $1,320 higher, because the deductible difference is larger than the premium difference.</p>
  <p>Use nothing and Plan B saves $1,320. Use $8,000 and Plan A saves $1,180, because its ceiling is lower. The table in the calculator shows every point between.</p>

  <h2>How to choose with it</h2>
  <p><strong>Compare the worst case, not the best.</strong> The out-of-pocket maximum plus the premiums is the most a plan can cost you in a year. A plan with a low ceiling can be cheaper overall even when its premium is higher.</p>
  <p><strong>Count what you already know.</strong> Regular prescriptions, a planned procedure, a chronic condition: those are not risks, they are spending. Put them in the care box.</p>
  <p><strong>Check the network and the drugs.</strong> Neither appears in this arithmetic, and either can decide the answer.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/insurance-and-paycheck/health-premium-before-or-after-tax/">Health premium before or after tax</a> for what the premium does to your pay. <a href="https://paycheckbrief.github.io/calculators/hsa-calculator/">HSA</a> for the account that usually comes with a high deductible. <a href="https://paycheckbrief.github.io/insurance/deductible-vs-out-of-pocket-maximum/">Deductible vs out-of-pocket maximum</a> for the difference in plain words.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.healthcare.gov/glossary/deductible/" rel="nofollow" target="_blank">HealthCare.gov glossary, deductible</a>: the amount you pay for covered health care services before your plan begins to pay. Read 11 December 2026.</li>
      <li><a href="https://www.healthcare.gov/glossary/out-of-pocket-maximum-limit/" rel="nofollow" target="_blank">HealthCare.gov glossary, out-of-pocket maximum</a>: the most you could pay in a year for covered services. Read 11 December 2026.</li>
    </ul>
    <p>The year's cost is twelve premiums plus the care you pay for yourself, capped at the plan's out-of-pocket maximum. Coinsurance between the deductible and the maximum, copays, and anything out of network are not modelled, and the page says so rather than pretending to a precision it does not have.</p>
    <p class="reviewed">Last reviewed {updated}. An estimate for planning, not advice. The summary of benefits for each plan is the authority.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Credit Card Minimum Payment Calculator 2026: Months and Interest</title>
<meta name="description" content="Compare two health plans over a year: premiums, deductibles and out-of-pocket maximums, and the amount of care at which the cheaper plan changes.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/deductible-vs-premium-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="minimum payment: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The year total for each plan, and the point where the answer flips.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/deductible-vs-premium-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Deductible vs premium calculator 2026", "url": "https://paycheckbrief.github.io/calculators/deductible-vs-premium-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Minimum payment calculator", "item": "https://paycheckbrief.github.io/calculators/deductible-vs-premium-calculator/"}]}</script>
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
