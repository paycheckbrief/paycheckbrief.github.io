#!/usr/bin/env python3
"""
Create calculators/term-vs-whole-life-calculator/index.html.

Run from the repository root:  python3 scripts/build-ccmin-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/term-vs-whole-life-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("t-term", "term", "Term policy premium a month", 0, None, 35, "For the coverage below, at your age and health"),
    ("t-years", "years", "Years the term policy lasts", 1, 40, 20, "The level term you were quoted"),
    ("t-whole", "whole", "Whole life premium a month", 0, None, 380, "For the same death benefit"),
    ("t-compare", "compare", "Years to compare", 1, 60, 30, "How long you would keep the whole life policy"),
    ("t-cash", "cash", "Cash value quoted at the end of that time", 0, None, 60000, "From the illustration, not a guess"),
    ("t-ret", "ret", "Return you would expect on the difference (%)", 0, 20, 5, "What the money would earn if you invested it"),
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
    var termYears=Math.min(v.years, v.compare);
    var termPaid=v.term*12*termYears;
    var wholePaid=v.whole*12*v.compare;
    var gap=v.whole-v.term;
    var months=v.compare*12;
    var r=v.ret/100/12;
    var invested=0;
    for(var i=0;i<months;i++){ invested=invested*(1+r)+gap; }
    var hero=['Buying term and investing the difference leaves', money(invested)];
    var rows=[];
    rows.push(['Term: premium a month', money(v.term)]);
    rows.push(['Term: years of cover', termYears.toLocaleString('en-US')]);
    rows.push(['Term: total paid', money(termPaid)]);
    rows.push(['Whole life: premium a month', money(v.whole)]);
    rows.push(['Whole life: total paid over '+v.compare+' years', money(wholePaid)]);
    rows.push(['The difference each month', money(gap)]);
    rows.push(['Invested at '+pct(v.ret)+' for '+v.compare+' years', money(invested)]);
    rows.push(['Cash value quoted at the end', money(v.cash)]);
    rows.push(['Cash value plus the premiums not paid', money(invested+v.cash)]);
    rows.push(['Which is ahead', invested>v.cash?'the term route by '+money(invested-v.cash):'whole life by '+money(v.cash-invested)]);
    if(v.compare>v.years){rows.push(['What the term route gives up','cover ends at year '+v.years+', with '+ (v.compare-v.years) +' years still to run']);}
    var tr=[], rets=[0,3,5,7,9];
    rets.forEach(function(x){
      var rr=x/100/12, bal=0;
      for(var i=0;i<months;i++){ bal=bal*(1+rr)+gap; }
      tr.push([pct(x), money(bal), money(bal+v.cash)]);
    });
    var table={title:'What the difference is worth at different returns',head:['Return','Invested difference','Plus quoted cash value'],rows:tr};
    var note=[];
    note.push('This compares money, not cover. A term policy pays nothing if you outlive it, and the comparison above assumes the term route invests every month of the difference and never touches it. Most people do not.');
    note.push('The cash value is an input, not a projection. Whole life illustrations are not guarantees, and the guaranteed column is the one to read; the NAIC buyer guide says the same thing in more words.');
    note.push('The term premium is the one you were quoted for that term. Renewing after the level period usually costs far more, and the calculator does not assume a renewal price it cannot know.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Term vs whole life</span></nav>
  <h1>Term versus whole life insurance calculator: the premiums against the difference</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Whole life costs many times what term costs for the same death benefit, and it builds a cash value. The honest comparison is not the premiums, it is what the difference would be worth if you invested it instead. Enter both quotes and see the money side by side, with the one thing arithmetic cannot settle named plainly: term cover ends.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What you are actually choosing between</h2>
  <p><strong>Term</strong> is pure insurance: a death benefit for a fixed number of years, and nothing back if you outlive it. <strong>Whole life</strong> is permanent cover with a cash value that grows and can be borrowed against or surrendered. The premium is level for life and set at the start, so it is much higher per dollar of cover.</p>
  <p>The NAIC's consumer guidance puts the split simply: term for a need that ends, permanent for a need that does not, and a policy's illustration is a projection rather than a promise. That is the frame this page works inside.</p>

  <h2>A worked example</h2>
  <p>$500,000 of cover. Term: $35 a month for 20 years. Whole life: $380 a month, kept for 30 years, with a quoted cash value of $60,000 at the end.</p>
  <p>Term pays $8,400 in total, then the cover stops. Whole life pays $136,800. The difference is $345 a month; invested at 5% for 30 years it becomes $287,129. Add the $60,000 of quoted cash value and the whole life side is $60,000 against $287,129, so the term-and-invest route is ahead by $227,129 on money alone.</p>
  <p>What that arithmetic does not price is the ten years after the term ends with no cover, and the discipline of investing $345 every month for thirty years without touching it. Both are real, and only one of them is in the boxes.</p>

  <h2>How to use it honestly</h2>
  <p><strong>Put in the guaranteed cash value, not the projected one.</strong> The illustration has both. The projected column assumes the insurer's current dividend scale continues for thirty years, which is not a promise.</p>
  <p><strong>Count the years without cover.</strong> If your need lasts longer than the term, the comparison is not like for like; either a longer term or a convertible policy changes it.</p>
  <p><strong>Be honest about the investing.</strong> The difference only exists if it is actually invested. Set the return to 0 and the calculator shows what happens to people who spend it.</p>
  <p><strong>Check the insurer, not just the price.</strong> State guaranty associations and the insurer's ratings matter, and a cheap policy from a company that cannot pay is not cheap.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/life-insurance-needs-calculator/">How much cover you need</a> first, because the right amount decides the comparison. <a href="https://paycheckbrief.github.io/insurance/deductible-vs-out-of-pocket-maximum/">Health deductibles</a> for the other insurance decision most people face.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://content.naic.org/sites/default/files/publication-lig-lp-consumer-life.pdf" rel="nofollow" target="_blank">NAIC, Life Insurance Buyer&rsquo;s Guide</a> (PDF): the difference between term and permanent cover, and that illustrations are not guarantees. Read 11 December 2026.</li>
      <li><a href="https://content.naic.org/consumer/life-insurance.htm" rel="nofollow" target="_blank">NAIC, Life insurance consumer page</a>: permanent policies include a death benefit and, in some cases, cash value. Read 11 December 2026.</li>
    </ul>
    <p>The term total is its monthly premium times twelve times the years it runs. The whole life total is its premium times twelve times the years you would keep it. The invested figure adds the monthly difference and compounds it at the return you enter. The cash value is the number you type from the illustration.</p>
    <p class="reviewed">Last reviewed {updated}. An estimate for planning, not advice, and not a recommendation of either product. An adviser who can see the actual illustrations and your own need is the authority.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Credit Card Minimum Payment Calculator 2026: Months and Interest</title>
<meta name="description" content="Compare term and whole life insurance: the premiums each costs, what the difference would be worth invested, and the quoted cash value at the end.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/term-vs-whole-life-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="minimum payment: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The premiums each costs, the invested difference, and what the cash value has to beat.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/term-vs-whole-life-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Term vs whole life calculator 2026", "url": "https://paycheckbrief.github.io/calculators/term-vs-whole-life-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Minimum payment calculator", "item": "https://paycheckbrief.github.io/calculators/term-vs-whole-life-calculator/"}]}</script>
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
