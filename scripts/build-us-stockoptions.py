#!/usr/bin/env python3
"""
Create calculators/stock-options-calculator/index.html.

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
PAGE = "calculators/stock-options-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("s-count", "count", "Options you are exercising", 0, None, 10000, None),
    ("s-strike", "strike", "Strike price per share", 0, None, 10, "What you pay for each share"),
    ("s-price", "price", "Share price now", 0, None, 45, "The current price, or the price you expect to sell at"),
    ("s-ord", "ord", "Your marginal tax rate on ordinary income (%)", 0, 60, 32, "Federal only: the top rate your next dollar of pay faces"),
    ("s-cg", "cg", "Long-term capital gains rate (%)", 0, 40, 15, "Federal only, for shares held over a year"),
    ("s-state", "state", "State income tax rate (%)", 0, 20, 0, "Zero in the nine states with no income tax"),
]

SELECTS = [
    ("s-type", "type", "Kind of option",
     [("iso", "Incentive stock option (ISO)"),
      ("nso", "Non-qualified option (NSO)")]),
    ("s-hold", "hold", "What you do with the shares",
     [("sell", "Sell straight away"),
      ("qualify", "Hold long enough to qualify (2 years from grant, 1 year from exercise)")]),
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
    <button type="button" id="c-go" class="calc-go">Work out the after-tax value</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not your grant. Replace them with your own strike, share count and tax rates, and check the plan documents and your employer's tax guide before exercising. Nothing you type is stored or sent. It is an estimate for planning, not financial advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  function compute(v,s){
    var bargain=(v.price-v.strike)*v.count;
    var cost=v.strike*v.count;
    var proceeds=v.price*v.count;
    var ordRate=(v.ord+v.state)/100, cgRate=(v.cg+v.state)/100;
    var ordinary=0, capGain=0, amt=0, hero, rows=[], note=[];
    var iso=s.type==='iso';
    if(bargain<0){return {error:'The share price is below the strike price, so these options are underwater. Exercising them would pay the strike for shares worth less than that; the tax questions only start when the price is above the strike.'};}
    if(iso && s.hold==='qualify'){
      capGain=bargain; ordinary=0;
      amt=bargain;
    } else {
      ordinary=bargain; capGain=0;
    }
    var ordTax=ordinary*ordRate, cgTax=capGain*cgRate;
    var net=proceeds-cost-ordTax-cgTax;
    hero=['Cash left after tax if you sell at '+money(v.price), money(net)];
    rows.push(['Shares',v.count.toLocaleString('en-US')]);
    rows.push(['Cash needed to exercise',money(cost)]);
    rows.push(['Value of the shares at '+money(v.price),money(proceeds)]);
    rows.push(['Bargain element',money(bargain)]);
    rows.push([iso&&s.hold==='qualify'?'Ordinary income at exercise':'Ordinary income',iso&&s.hold==='qualify'?'none':money(bargain)]);
    rows.push(['Federal and state tax on ordinary income',money(ordTax)]);
    rows.push(['Long-term capital gain',money(capGain)]);
    rows.push(['Tax on the capital gain',money(cgTax)]);
    rows.push(['Net after tax',money(net)]);
    rows.push(['Net per share',money(net/v.count)]);
    rows.push(['Tax as a share of the gain',bargain>0?pct((ordTax+cgTax)/bargain*100):'no gain']);
    var tr=[], mult=[0.5,0.75,1,1.25,1.5];
    mult.forEach(function(m){
      var p=v.price*m, b=(p-v.strike)*v.count, o=(iso&&s.hold==='qualify')?0:b, cg=(iso&&s.hold==='qualify')?b:0;
      var n=p*v.count-cost-o*ordRate-cg*cgRate;
      tr.push([money(p), money(b), money(n)]);
    });
    var table={title:'If the share price is not what you hoped',head:['Share price','Bargain element','Net after tax'],rows:tr};
    if(iso && s.hold==='qualify'){
      note.push('Exercising an ISO and holding it creates no ordinary income, but the '+money(amt)+' bargain element is an AMT preference item. If it is large enough to push you into the alternative minimum tax, you owe tax in April on shares you have not sold. The AMT exemption for 2026 is $90,100 for a single filer and $140,200 for a married couple, and it phases out above $500,000 and $1,000,000 respectively.');
      note.push('If the share price falls after you exercise, the AMT is still based on the exercise price, and the credit that carries forward may take years to recover. That is the risk in the hold-to-qualify route, and it is why people exercise early in the year and check the AMT before December.');
    }
    if(!iso){note.push('A non-qualified option is taxed as pay at exercise: the bargain element is ordinary income, reported on your W-2, and the shares get a cost basis equal to the price on the day you exercised. Your employer withholds at the flat supplemental rate, which is often lower than your marginal rate, so expect a shortfall at filing.');}
    if(iso && s.hold==='sell'){note.push('Selling an ISO straight away makes it a disqualifying disposition: the bargain element is ordinary income like an NSO, and the qualifying treatment is lost. That is not a mistake, it is a choice, but it is worth knowing which one you are making.');}
    note.push('This is the tax on the exercise alone. It does not model the rest of your return, so the AMT figure is an exposure, not a bill, and it ignores the 3.8% net investment income tax and any state alternative minimum tax.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Stock options</span></nav>
  <h1>Stock options calculator: what exercising costs and what is left after tax</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>7 min read</span>
    </div>
  <p class="lede">Exercising means paying the strike price for shares that may be worth more. What that leaves depends on the kind of option and on whether you sell or hold, and the difference between those two routes is often tens of thousands of dollars. Enter your grant and see the cash you need, the tax, and what is left per share.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What exercising actually is</h2>
  <p>An option is the right to buy a share at a fixed price, the strike, for a limited time. Exercising means using that right: you send the company the strike price for each share and receive the shares. The gap between the strike and the market price is the bargain element, and it is the thing the tax code cares about.</p>
  <p>Three numbers decide what you keep: how many shares, the strike, and the price you sell at. Everything else, the tax treatment, the withholding, the holding period, changes how that gain is split between you and the government, not whether there is a gain at all.</p>

  <h2>Incentive options and non-qualified options</h2>
  <p><strong>A non-qualified option (NSO)</strong> is taxed as pay the moment you exercise. The bargain element goes on your W-2 as ordinary income, your employer withholds at the flat supplemental rate, and the shares get a cost basis equal to the price on the day you exercised. Sell later for more and the extra is a capital gain; sell lower and the loss is a capital loss.</p>
  <p><strong>An incentive stock option (ISO)</strong> can escape ordinary income entirely, if you hold the shares for at least two years from the grant and one year from exercise. Do that and the whole gain is long-term capital gain. Sell sooner and it is a disqualifying disposition: the bargain element is ordinary income, exactly as if it had been an NSO.</p>
  <p>The catch in the middle is the alternative minimum tax. Exercising an ISO creates no ordinary income but does create an AMT preference item equal to the bargain element, so the tax can arrive before any cash does. That is the whole decision, and it is why people exercise ISOs early in the year and run the numbers before December.</p>

  <h2>A worked example</h2>
  <p>10,000 options at a $10 strike, shares worth $45. Exercising costs $100,000 in cash and the shares are worth $450,000, so the bargain element is $350,000. Assume a 32% marginal federal rate and a 15% long-term capital gains rate, no state tax.</p>
  <p><strong>As an NSO, or an ISO sold straight away:</strong> $350,000 of ordinary income, $112,000 of tax, and $238,000 left after the exercise cost. That is $23.80 a share.</p>
  <p><strong>As an ISO held long enough to qualify:</strong> no ordinary income, $350,000 of long-term gain, $52,500 of tax, and $297,500 left. That is $29.75 a share. The holding period is worth $59,500 here, and it is not free: you have to hold a concentrated position in one company's stock through whatever happens next, and the AMT may fall due in the meantime.</p>
  <p>Change the share price in the boxes and the table shows what each route is worth if the stock falls by a quarter or by half. That is the part a grant statement never shows.</p>

  <h2>The AMT trap, in plain terms</h2>
  <p>You exercise an ISO at a $350,000 bargain element, hold the shares, and the stock halves before you sell. For ordinary tax purposes you may have no gain at all. For the AMT you had $350,000 of income in the year of exercise, and the tax on it was real. That is the trap: the tax is calculated on a paper gain, and the credit that carries forward against future AMT only helps if you have future AMT to offset.</p>
  <p>The 2026 AMT exemption is $90,100 for a single filer and $140,200 for a married couple filing jointly, phasing out above $500,000 and $1,000,000 of AMT income respectively. Below those levels a moderate ISO exercise can pass without triggering AMT; a large one usually cannot. The calculator above does not compute your AMT, because that needs your whole return, and it says so rather than guessing.</p>

  <h2>Rules that change the arithmetic</h2>
  <p><strong>The $100,000 ISO limit.</strong> Only $100,000 of stock value, measured at the grant date, can become exercisable as ISOs in any calendar year. Anything above that is treated as an NSO, even if the paperwork calls it an incentive option.</p>
  <p><strong>The holding periods.</strong> Two years from grant and one year from exercise, both, for a qualifying disposition. A sale one day early is a disqualifying disposition.</p>
  <p><strong>Withholding is not the tax.</strong> Employers withhold at a flat supplemental rate on NSO income, which is usually below the marginal rate of someone with a large grant, so a shortfall at filing is normal. Plan for it rather than being surprised by it.</p>
  <p><strong>The 83(b) election.</strong> If you exercise early or receive restricted stock subject to vesting, you can elect within 30 days to be taxed on the value now rather than at vesting. It is a one-way door with a hard deadline, and it does not apply to RSUs.</p>
  <p><strong>Ten years, usually.</strong> Most options expire ten years from grant, and some plans cut that short when you leave. An expired option is worth nothing, whatever the share price.</p>

  <h2>Mistakes</h2>
  <p><strong>Exercising with money you cannot lose.</strong> The cash leaves your account on the day; the shares can fall before you sell.</p>
  <p><strong>Forgetting the exercise cost in the tax figure.</strong> The tax is on the bargain element, but the cash you need is the strike price times the shares, plus the tax.</p>
  <p><strong>Holding for the qualifying period without checking the AMT.</strong> The tax can be due in April on shares you still own.</p>
  <p><strong>Selling in the same year and assuming capital gains rates.</strong> A same-year sale of an NSO or an ISO sold inside the holding period is ordinary income, not capital gain.</p>
  <p><strong>Ignoring concentration.</strong> Holding a large position in the company that also pays your salary puts your savings and your income in the same bet.</p>
  <p><strong>Missing the deadline.</strong> Options and 83(b) elections both expire, and neither cares why you were busy.</p>

  <h2>Questions people ask</h2>
  <p><strong>Do I owe tax if I exercise and do not sell?</strong> For an NSO, yes: ordinary income at exercise. For an ISO, no ordinary income, but possibly AMT.</p>
  <p><strong>Can I exercise without the cash?</strong> Many brokers offer a cashless or same-day sale, which exercises and sells at once. It solves the cash problem and gives up the qualifying treatment.</p>
  <p><strong>What is a disqualifying disposition?</strong> Selling ISO shares before two years from grant or one year from exercise. The bargain element becomes ordinary income.</p>
  <p><strong>Should I exercise and hold?</strong> Only if you can pay the tax without selling the shares and you are comfortable holding one stock. The worked example shows what the holding period is worth; it does not show what the risk costs.</p>
  <p><strong>What if the price is below my strike?</strong> The options are underwater and exercising them pays more than the shares are worth. Wait, or let them expire.</p>
  <p><strong>How are RSUs different?</strong> Restricted stock units are taxed as ordinary income when they vest, with no exercise and no holding-period choice. They are a separate calculation.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/capital-gains-tax-calculator/">Capital gains tax</a> for the rate on the shares once they qualify. <a href="https://paycheckbrief.github.io/calculators/net-worth-calculator/">Net worth</a> for how a concentrated position sits in the rest of your balance sheet. <a href="https://paycheckbrief.github.io/paycheck-calculator/">Take-home pay</a> for what the extra W-2 income does to your withholding.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <p>The bargain element is the share price minus the strike, times the number of options. Ordinary income is taxed at the federal and state rates you enter; a qualifying ISO disposition is taxed as long-term capital gain at the rate you enter. The exercise cost is the strike times the shares and is not deductible.</p>
    <p>2026 AMT exemption and phase-out thresholds: IRS news release IR-2025-103 and Revenue Procedure 2025-32, <a href="https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2026-including-amendments-from-the-one-big-beautiful-bill">irs.gov</a>. ISO qualifying rules and the $100,000 annual limit: Internal Revenue Code sections 422 and 422(d). Section 83(b) elections: IRC 83(b).</p>
    <p>No share price, valuation or expected return is quoted, because a private company's 409A valuation and a public company's future price are both things this page cannot know. The 3.8% net investment income tax, state alternative minimum taxes and the rest of your return are not modelled.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not tax advice. Exercise decisions are worth taking to a tax adviser with your actual grant documents.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stock Options Calculator 2026: ISO and NSO Tax at Exercise | Paycheck Brief</title>
<meta name="description" content="Work out what exercising your stock options costs, what the tax is at exercise, and what is left if you sell, for incentive and non-qualified options, including the AMT exposure on an ISO you hold.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/stock-options-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="Stock options: what exercising them costs after tax">
<meta property="og:description" content="The cash to exercise, the bargain element, the tax on it, and what is left per share.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/stock-options-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "Stock Options Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/stock-options-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "Stock options calculator", "item": "https://paycheckbrief.github.io/calculators/stock-options-calculator/"}]}</script>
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
