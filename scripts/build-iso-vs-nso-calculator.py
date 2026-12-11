#!/usr/bin/env python3
"""
Create calculators/iso-vs-nso-calculator/index.html.

Run from the repository root:  python3 scripts/build-iso-vs-nso-calculator.py

An ISO versus NSO calculator: the same grant exercised and sold, taxed as an
incentive option held to qualify and as a non-qualified option, including the
AMT exposure on the ISO. The AMT exemption and phase-out are the 2026 figures
from the IRS inflation release; the ordinary and capital gains rates are yours.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/iso-vs-nso-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("i-count", "count", "Options you hold", 1, None, 10000, "The number on the grant statement"),
    ("i-strike", "strike", "Strike price per share", 0, None, 10, "What you pay for each share"),
    ("i-ex", "ex", "Share price when you exercise", 0, None, 45, "The price on the day you exercise"),
    ("i-sell", "sell", "Share price when you sell", 0, None, 45, "The price on the day you sell"),
    ("i-marg", "marg", "Your federal marginal rate (%)", 0, 60, 32, "The rate on ordinary income, federal only"),
    ("i-cg", "cg", "Long-term capital gains rate (%)", 0, 40, 15, "Federal only, for shares held over a year"),
    ("i-state", "state", "State income tax rate (%)", 0, 20, 0, "Zero in the nine states with no wage tax"),
]

SELECTS = [
    ("i-status", "status", "Filing status",
     [("single", "Single"), ("joint", "Married filing jointly")]),
]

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
    <button type="button" id="c-go" class="calc-go">Compare the two routes</button>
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
  var AMT_EX={single:90100, joint:140200}, AMT_PH={single:500000, joint:1000000}, AMT_28=239100;
  function compute(v,s){
    if(v.count<=0){return {error:'Enter the number of options.'};}
    if(v.ex<v.strike){return {error:'The share price is below the strike, so the options are underwater. Exercising would pay more than the shares are worth, and neither route has a tax to compare.'};}
    var cost=v.strike*v.count;
    var proceeds=v.sell*v.count;
    var bargain=(v.ex-v.strike)*v.count;
    var ordRate=(v.marg+v.state)/100, cgRate=(v.cg+v.state)/100;
    // NSO: the bargain is pay at exercise, the rest is a capital gain from the exercise price
    var nsoOrdTax=bargain*ordRate;
    var nsoGain=(v.sell-v.ex)*v.count;
    var nsoCgTax=Math.max(0,nsoGain)*cgRate;
    var nsoTax=nsoOrdTax+nsoCgTax;
    var nsoNet=proceeds-cost-nsoTax;
    // ISO held to qualify: no ordinary income, the bargain is an AMT preference item,
    // and the whole gain from the strike is capital gain at sale
    var ex=AMT_EX[s.status], ph=AMT_PH[s.status];
    var amti=bargain;
    var exemption=Math.max(0, ex - Math.max(0, amti-ph)*0.25);
    var amtBase=Math.max(0, amti-exemption);
    var amtLow=Math.min(amtBase, AMT_28), amtHigh=Math.max(0, amtBase-AMT_28);
    var amt=amtLow*0.26+amtHigh*0.28;
    var isoGain=(v.sell-v.strike)*v.count;
    var isoCgTax=Math.max(0,isoGain)*cgRate;
    var isoTax=isoCgTax+amt;
    var isoNet=proceeds-cost-isoTax;
    var hero=['ISO held to qualify leaves', money(isoNet)];
    var rows=[];
    rows.push(['Options', v.count.toLocaleString('en-US')]);
    rows.push(['Cash to exercise', money(cost)]);
    rows.push(['Bargain element at exercise', money(bargain)]);
    rows.push(['Value at sale', money(proceeds)]);
    rows.push(['AS A NON-QUALIFIED OPTION','']);
    rows.push(['Ordinary income at exercise', money(bargain)]);
    rows.push(['Tax on it at '+pct(v.marg+v.state), money(nsoOrdTax)]);
    rows.push(['Capital gain from the exercise price', money(nsoGain)]);
    rows.push(['Tax on it at '+pct(v.cg+v.state), money(nsoCgTax)]);
    rows.push(['Total tax, NSO', money(nsoTax)]);
    rows.push(['Net after tax, NSO', money(nsoNet)]);
    rows.push(['AS AN INCENTIVE OPTION HELD TO QUALIFY','']);
    rows.push(['Ordinary income at exercise', 'none']);
    rows.push(['AMT exemption left for this exercise', money(exemption)]);
    rows.push(['AMT base it creates', money(amtBase)]);
    rows.push(['AMT exposure at 26% and 28%', money(amt)]);
    rows.push(['Capital gain from the strike price', money(isoGain)]);
    rows.push(['Tax on it at '+pct(v.cg+v.state), money(isoCgTax)]);
    rows.push(['Total tax, ISO', money(isoTax)]);
    rows.push(['Net after tax, ISO', money(isoNet)]);
    rows.push([isoNet>=nsoNet?'The ISO route is ahead by':'The NSO route is ahead by', money(Math.abs(isoNet-nsoNet))]);
    var tr=[], mult=[0.5,0.75,1,1.25,1.5];
    mult.forEach(function(m){
      var p=v.sell*m, pr=v.count*p;
      var gN=(p-v.ex)*v.count;
      var netN=pr-cost-(bargain*ordRate+Math.max(0,gN)*cgRate);
      var gI=(p-v.strike)*v.count;
      var netI=pr-cost-(Math.max(0,gI)*cgRate+amt);
      tr.push([money(p), money(netN), money(netI), money(netI-netN)]);
    });
    var table={title:'If the share price at sale is not what you hoped',head:['Sale price','Net as NSO','Net as ISO','ISO minus NSO'],rows:tr};
    var note=[];
    note.push('The AMT figure is an exposure, not a bill. It assumes the rest of your return already sits at the point where the alternative minimum tax takes over, so the exercise is what pushes you into it. If your other income is well below that point, the exemption absorbs part or all of the bargain element and the real AMT is lower.');
    note.push('The AMT you pay on an exercise is creditable against future years in which your regular tax exceeds your tentative minimum tax. That credit can take years to use, which is why the ISO route can look better on paper and feel worse in April.');
    note.push('Two rules decide whether the ISO route exists at all: only $100,000 of stock value at grant can become exercisable as ISOs in any calendar year, and the shares must be held two years from grant and one year from exercise. Sell early and it is a disqualifying disposition, taxed as an NSO.');
    note.push('This compares the exercise and the sale alone. It does not model the rest of your return, the 3.8% net investment income tax, or any state alternative minimum tax.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">ISO vs NSO</span></nav>
  <h1>ISO versus NSO calculator: the same grant, taxed two ways</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">The same options, exercised and sold on the same day, can be taxed as pay or as capital gain. The difference is the kind of option and how long you hold the shares, and the price of the capital gain route is a tax you may have to pay in April on stock you have not sold. Enter the grant and see both routes side by side.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What separates the two</h2>
  <p><strong>A non-qualified option (NSO)</strong> is pay at exercise. The gap between the strike and the share price is ordinary income, reported on your W-2, withheld at the flat supplemental rate, and taxed at your marginal rate. The shares then get a cost basis at the exercise-date price, and anything above that when you sell is a capital gain.</p>
  <p><strong>An incentive stock option (ISO)</strong> held for two years from grant and one year from exercise produces no ordinary income at all. The whole gain from the strike to the sale price is long-term capital gain. That is a large difference on a large grant, and it is the reason people exercise and hold.</p>
  <p>The catch is the alternative minimum tax. Exercising an ISO creates an AMT preference item equal to the bargain element, and the AMT is calculated on a return you have not finished yet. The calculator shows the exposure at the 26% and 28% AMT rates on the part of the bargain above the exemption you have left, which is the worst case rather than a promise.</p>

  <h2>A worked example</h2>
  <p>10,000 options at a $10 strike, exercised when the shares are $45, sold at $45. 32% marginal federal rate, 15% capital gains, no state tax, single.</p>
  <p><strong>As an NSO:</strong> $350,000 of ordinary income, $112,000 of tax, no capital gain, net $238,000.</p>
  <p><strong>As an ISO held to qualify:</strong> the exemption for a single filer is $90,100, so the AMT base is $259,900, taxed at 26% on the first $239,100 and 28% above it, which is $67,990. The capital gain is $350,000 at 15%, $52,500. Total tax $120,490, net $229,510, so the NSO route is $8,490 ahead on this example.</p>
  <p>At that size the ISO route is behind, because the AMT lands in the same year while the capital gains rate only helps later. Change the sale price in the boxes and the table shows where the two cross: the ISO route wins when the share price rises a lot after exercise and you hold, and loses when the AMT exposure is large relative to the gain.</p>

  <h2>The rules that decide which route you even have</h2>
  <p><strong>The $100,000 ISO limit.</strong> Only $100,000 of stock value, measured at grant, can become exercisable as an ISO in any calendar year. Above that the options are treated as NSOs whatever the paperwork says.</p>
  <p><strong>Both holding periods.</strong> Two years from grant and one year from exercise. A sale one day early is a disqualifying disposition and the bargain element becomes ordinary income.</p>
  <p><strong>The AMT credit.</strong> AMT paid on an exercise is creditable in later years when your regular tax exceeds your tentative minimum tax. It is real money, but it can take years to recover, and it is worth nothing if you never cross back.</p>
  <p><strong>Withholding is not the tax.</strong> Employers withhold 22% on NSO income. If your marginal rate is 32%, the difference is due at filing.</p>
  <p><strong>The price can fall.</strong> The AMT was calculated on the exercise-date value. If the stock halves before you sell, the AMT does not.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/stock-options-calculator/">Stock options</a> for the exercise alone. <a href="https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/">RSU vesting</a> for grants taxed at vest. <a href="https://paycheckbrief.github.io/calculators/espp-calculator/">ESPP</a> for the purchase-plan discount.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill" rel="nofollow" target="_blank">IRS, tax inflation adjustments for tax year 2026</a>: the alternative minimum tax exemption of $90,100 for a single filer and $140,200 for a married couple filing jointly, phasing out at $500,000 and $1,000,000. Read 11 December 2026.</li>
      <li><a href="https://www.irs.gov/irb/2025-45_IRB" rel="nofollow" target="_blank">IRS Revenue Procedure 2025-32</a>: the 2026 brackets and standard deduction behind the ordinary and capital gains rates you enter. Read 11 December 2026.</li>
      <li>The ISO rules, the $100,000 a year limit and the holding periods: Internal Revenue Code section 422. The AMT rates of 26% and 28%: Internal Revenue Code section 55.</li>
    </ul>
    <p>The NSO route is the bargain element at the ordinary rate you enter, plus the gain from the exercise price to the sale price at the capital gains rate. The ISO route is the AMT exposure on the bargain above your remaining exemption, plus the whole gain from the strike at the capital gains rate. The AMT figure assumes the rest of your return already sits at the break-even point, which is the most it can be rather than a forecast.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not tax advice. Your grant documents and a tax adviser who can see your whole return are the authority on your own exercise.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ISO vs NSO Calculator 2026: The Same Grant Taxed Two Ways</title>
<meta name="description" content="Compare an incentive stock option held to qualify against a non-qualified option on the same grant: the ordinary income, the AMT exposure, the capital gain and what is left after tax.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/iso-vs-nso-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="ISO vs NSO: the same grant, taxed two ways">
<meta property="og:description" content="Ordinary income against AMT exposure on the same options, side by side.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/iso-vs-nso-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "ISO vs NSO Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/iso-vs-nso-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "ISO vs NSO calculator", "item": "https://paycheckbrief.github.io/calculators/iso-vs-nso-calculator/"}]}</script>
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
