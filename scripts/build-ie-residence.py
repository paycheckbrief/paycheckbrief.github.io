#!/usr/bin/env python3
"""
Create ie/residence-and-split-year/index.html.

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
PAGE = "ie/residence-and-split-year/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("i-days", "days", "Days in Ireland this tax year", 0, 366, 200, "A day counts if you are here for any part of it"),
    ("i-prev", "prev", "Days in Ireland last tax year", 0, 366, 120, None),
    ("i-years", "years", "Years you have been resident before this one", 0, 60, 0, "Consecutive years of residence"),
]

SELECTS = [
    ("i-move", "move", "This year you are",
     [("none", "Neither arriving nor leaving"),
      ("arrive", "Arriving in Ireland"),
      ("leave", "Leaving Ireland")]),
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
    <button type="button" id="c-go" class="calc-go">Work out the residence</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example. Enter your own days. Nothing you type is stored or sent. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function compute(v,s){
    var two=v.days+v.prev;
    var resident=(v.days>=183);
    var twoYear=(two>=280 && v.days>30);
    var exempt=(v.days<=30);
    var status;
    if(exempt){ status='Not resident: 30 days or fewer in the tax year, whatever the two-year total.'; }
    else if(resident){ status='Resident: 183 days or more in this tax year.'; }
    else if(twoYear){ status='Resident: fewer than 183 days this year, but '+two+' days across this year and last, which is 280 or more.'; }
    else { status='Not resident on the day count: '+v.days+' this year and '+two+' across two years.'; }
    var ordinary=(v.years>=3);
    var hero=[resident||twoYear?'Resident for tax purposes':'Not resident on these figures', (resident||twoYear)?'resident':'not resident'];
    var rows=[];
    rows.push(['Days this tax year', v.days.toLocaleString('en-US')]);
    rows.push(['Days last tax year', v.prev.toLocaleString('en-US')]);
    rows.push(['Two-year total', two.toLocaleString('en-US')]);
    rows.push(['183-day test', v.days>=183?'met':'not met']);
    rows.push(['280-day test', (two>=280 && v.days>30)?'met':'not met']);
    rows.push(['30-day exception', exempt?'applies: not resident':'does not apply']);
    rows.push(['Status this year', status]);
    rows.push(['Ordinary residence', ordinary?'Yes: three or more consecutive years of residence, so you stay ordinarily resident even after you stop being resident.':'Not yet: ordinary residence starts after three consecutive years of residence.']);
    var split='';
    if(s.move==='arrive'){
      var ok=(v.days>=183)||(two>=280 && v.days>30);
      split='Split-year treatment applies to employment income only. It needs three things: you are resident this year, you were not resident last year, and you will be resident next year. On these figures the first is '+(ok?'met':'not met')+', the second depends on your last-year days ('+(v.prev>=183?'which on their own would have made you resident':'which would not have made you resident')+'), and the third is a statement about next year that this calculator cannot check.';
      rows.push(['Split-year, arrival year', ok?'possible if last year was not resident and next year will be':'not available on these figures']);
    } else if(s.move==='leave'){
      split='Split-year treatment also exists in the year you leave, on employment income, where you stop being resident and do not intend to return. The conditions are set out by Revenue and are checked on the return, not here.';
      rows.push(['Split-year, departure year','possible if you stop being resident and do not intend to return']);
    } else {
      split='If you are neither arriving nor leaving, split-year treatment is not in play this year.';
      rows.push(['Split-year','not applicable this year']);
    }
    var tr=[], cases=[[120,120],[150,140],[183,0],[200,120],[20,300]];
    cases.forEach(function(c){
      var t=c[0]+c[1];
      var res=(c[0]>=183)||(t>=280 && c[0]>30);
      tr.push([c[0].toLocaleString('en-US'), c[1].toLocaleString('en-US'), t.toLocaleString('en-US'), res?'resident':'not resident']);
    });
    var table={title:'How the two tests combine',head:['Days this year','Days last year','Two-year total','Result'],rows:tr};
    var note=[];
    note.push('A day counts if you are present for any part of it. Time spent airside in an airport or port does not count, and Revenue allows a departure delayed by unforeseen circumstances to be disregarded.');
    note.push('Residence is not the same as ordinary residence or domicile. Ordinary residence begins after three consecutive years of residence and continues for three years after you stop being resident. Domicile is a separate legal concept and is not decided by days.');
    note.push(split);
    return {hero:hero,rows:rows,table:table,note:note};
  }
"""
SCRIPT = """
(function(){
  var SPEC=__SPEC__;
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'\u20ac'+Math.abs(n).toLocaleString('de-DE',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <a href="https://paycheckbrief.github.io/ie/">Ireland</a> <span>/</span> <span aria-current="page">Residence and split-year</span></nav>
  <h1>Irish tax residence: the day tests, and when split-year treatment applies</h1>
  <div class="byline">
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Ireland decides tax residence by counting days, and it counts two years at a time. Enter how many days you have been here this year and last, and see whether you are resident, whether the 30-day exception saves you, and whether split-year treatment is available in the year you arrived or left.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>The two tests</h2>
  <p>You are resident in Ireland for a tax year if you are present for 183 days or more in that year. If you are not, you are still resident if you are present for 280 days or more across the current tax year and the preceding one together. There is one exception that runs the other way: if you are present for 30 days or less in a tax year, you are not resident for that year, whatever the two-year total says.</p>
  <p>A day counts if you are present for any part of it. Revenue disregards time spent airside in an airport or port, and a departure prevented by unforeseen and unavoidable circumstances such as severe weather or a breakdown. A tax year is 1 January to 31 December.</p>

  <h2>Worked examples</h2>
  <p>200 days this year and 120 last year: 320 across the two years, so resident on the 280-day test even though the 183-day test is not met on its own. 120 this year and 120 last year: 240, so not resident. 183 days exactly: resident, because the test is 183 or more. 20 days this year and 300 last year: not resident, because the 30-day exception applies to the current year.</p>
  <p>The trap in the two-year test is that last year's days count against you this year. A person who spent 200 days in Ireland last year and 100 this year is resident this year on 300 days across the two, even though they were not resident last year.</p>

  <h2>Resident, ordinarily resident, domiciled</h2>
  <p>These are three different things and people use them interchangeably. <strong>Resident</strong> is the day count above. <strong>Ordinarily resident</strong> begins after three consecutive years of residence, and it continues for three years after you stop being resident, which is why a person who leaves can still be ordinarily resident. <strong>Domicile</strong> is a legal concept about your permanent home and is not decided by days at all.</p>
  <p>The practical difference: a resident is taxed on worldwide income, an ordinarily resident but not domiciled person is taxed on worldwide income other than income from a foreign trade or profession, and a non-resident is taxed on Irish-source income only.</p>

  <h2>Split-year treatment</h2>
  <p>In the year you arrive, or the year you leave, split-year treatment can stop part of your employment income being taxed in Ireland. In the arrival year it needs three things at once: you are resident in Ireland that year, you were not resident in the previous year, and you will be resident in the following year. It applies to employment income only.</p>
  <p>What it does in practice: your employment income from the date you arrive is taxed normally, employment income you earned abroad before you arrived is ignored for Irish tax, and you usually get full tax credits for the year of arrival. You apply in writing through MyEnquiries in myAccount or to your Revenue office; if you moved to Ireland after 31 December 2024 you can claim it by filing an Income Tax Return.</p>

  <h2>Choosing to be resident</h2>
  <p>If you arrive with the intention of being resident the following year, and barring the unforeseen you will be, you can choose to be treated as resident in the year you arrive. That means worldwide income and gains come into Irish tax for that year, and full tax credits are available. It is a choice, made in writing to Revenue, and it is not always the cheaper one.</p>

  <h2>What this calculator does not decide</h2>
  <p>It counts days and applies the two tests and the exception. It does not decide domicile, it does not apply a double taxation agreement, and it cannot check the third split-year condition, which is a statement about next year. The UK and Ireland share a Common Travel Area, which affects movement between them but does not change the day counts above. Where a double taxation agreement gives a different answer from the domestic day count, the agreement and the facts decide, and that is a question for Revenue or an adviser.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/ie/net-pay-calculator/">Irish net pay calculator</a> for what a salary leaves after PAYE, USC and PRSI. <a href="https://paycheckbrief.github.io/ie/usc-calculator/">USC calculator</a> for the universal social charge on its own. <a href="https://paycheckbrief.github.io/ie/prsi-calculator/">PRSI calculator</a> for the social insurance classes.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The calculator applies the two statutory day tests and the 30-day exception to the days you enter. It does not use an average, an assumption or a rate.</p>
    <ul class="srclist">
      <li>Revenue, How to know if you are resident for tax purposes: the 183-day test, the 280-day two-year test, the 30-day exception, the definition of a day, the tax year, and the choice to be tax resident in the year of arrival &mdash; <a href="https://www.revenue.ie/en/jobs-and-pensions/tax-residence/resident-for-tax-purposes.aspx" rel="nofollow" target="_blank">revenue.ie</a></li>
      <li>Revenue, Split-year treatment in your year of arrival: the three conditions, employment income only, what is ignored, and how to apply &mdash; <a href="https://www.revenue.ie/en/life-events-and-personal-circumstances/moving-to-or-from-ireland/moving-or-returning-to-ireland/split-year-treatment-in-your-year-of-arrival.aspx" rel="nofollow" target="_blank">revenue.ie</a></li>
    </ul>
    <p>Ordinary residence and domicile are described in general terms on this page and are not calculated, because neither is a day count. The three-year rule for ordinary residence is stated by Revenue in its residence guidance; this page does not quote a figure for it beyond the three years.</p>
    <p class="reviewed">Last reviewed {updated}. This is an explanation of the day tests, not tax advice. A double taxation agreement, your domicile and your intentions all sit outside it.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Irish Tax Residence and Split-Year Treatment | Paycheck Brief | Paycheck Brief</title>
<meta name="description" content="Work out whether you are resident in Ireland for tax purposes from your days here, and whether split-year treatment applies in your year of arrival or departure.">
<link rel="canonical" href="https://paycheckbrief.github.io/ie/residence-and-split-year/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Irish tax residence: the day tests and split-year treatment">
<meta property="og:description" content="The 183-day and 280-day tests, ordinary residence, and when split-year treatment applies.">
<meta property="og:url" content="https://paycheckbrief.github.io/ie/residence-and-split-year/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Irish Tax Residence", "url": "https://paycheckbrief.github.io/ie/residence-and-split-year/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Irish tax residence", "item": "https://paycheckbrief.github.io/ie/residence-and-split-year/"}]}</script>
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
