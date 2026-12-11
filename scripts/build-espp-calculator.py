#!/usr/bin/env python3
"""
Create calculators/espp-calculator/index.html.

Run from the repository root:  python3 scripts/build-espp-calculator.py

An employee stock purchase plan calculator: the discount you were given, what
happens to it at sale on the qualifying route and on the disqualifying one, and
what is left after tax. The 85% price and the plan rules come from 26 CFR
1.423-2 and IRC 423; the rates you enter are your own.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/espp-calculator/index.html"
UPDATED = "11 December 2026"

FIELDS = [
    ("e-count", "count", "Shares you bought", 1, None, 500, "The number on the purchase statement"),
    ("e-offer", "offer", "Share price when the offering began", 0.01, None, 40, "The price the 15% discount is measured from"),
    ("e-paid", "paid", "Price you actually paid per share", 0.01, None, 34, "Usually 85% of the lower of the offering and purchase prices"),
    ("e-sell", "sell", "Price you sell at", 0, None, 55, "The price on the day you sell"),
    ("e-marg", "marg", "Your federal marginal rate (%)", 0, 60, 24, "The rate on the ordinary income part"),
    ("e-cg", "cg", "Long-term capital gains rate (%)", 0, 40, 15, "Federal only, for the gain above the ordinary part"),
    ("e-state", "state", "State income tax rate (%)", 0, 20, 0, "Zero in the nine states with no wage tax"),
]

SELECTS = [
    ("e-hold", "hold", "How long you held the shares",
     [("qualify", "Long enough to qualify (2 years from the offering, 1 year from purchase)"),
      ("disq", "Sold sooner than that")]),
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
    if(v.count<=0){return {error:'Enter the number of shares you bought.'};}
    var cost=v.count*v.paid;
    var proceeds=v.count*v.sell;
    var discount=Math.max(0,v.count*(v.offer-v.paid));
    var ordRate=(v.marg+v.state)/100, cgRate=(v.cg+v.state)/100;
    var gain=proceeds-cost;
    var ordinary, capital, note=[];
    if(s.hold==='qualify'){
      ordinary=Math.max(0,Math.min(discount,gain));
      capital=Math.max(0,gain-ordinary);
      note.push('On the qualifying route the ordinary income is the smaller of the discount you were given and the gain you actually made. Anything above that is long-term capital gain.');
    } else {
      ordinary=discount;
      capital=gain-discount;
      note.push('Selling before two years from the offering or one year from the purchase makes it a disqualifying disposition: the whole discount is ordinary income, taxed at your marginal rate plus state, and it is reported on your W-2. The rest of the gain is a capital gain, or a capital loss if the price fell.');
    }
    var ordTax=ordinary*ordRate, cgTax=Math.max(0,capital)*cgRate;
    var tax=ordTax+cgTax;
    var net=proceeds-cost-tax;
    var hero=['Cash left after tax if you sell at '+money(v.sell), money(net)];
    var rows=[];
    rows.push(['Shares', v.count.toLocaleString('en-US')]);
    rows.push(['You paid', money(cost)]);
    rows.push(['Discount you were given', money(discount)]);
    rows.push(['The shares are worth at sale', money(proceeds)]);
    rows.push(['Gain before tax', money(gain)]);
    rows.push([s.hold==='qualify'?'Ordinary income (the smaller of discount and gain)':'Ordinary income (the whole discount)', money(ordinary)]);
    rows.push(['Tax on the ordinary part at '+pct(v.marg+v.state), money(ordTax)]);
    rows.push([capital<0?'Capital loss (not given tax relief on this page)':'Capital gain', money(capital)]);
    rows.push(['Tax on the capital gain at '+pct(v.cg+v.state), money(cgTax)]);
    rows.push(['Total tax', money(tax)]);
    rows.push(['Net after tax', money(net)]);
    rows.push(['Net per share', money(net/v.count)]);
    rows.push(['Tax as a share of the gain', gain>0?pct(tax/gain*100):'no gain']);
    var tr=[], mult=[0.5,0.75,1,1.25,1.5];
    mult.forEach(function(m){
      var p=v.sell*m, pr=v.count*p, g=pr-cost;
      var o=s.hold==='qualify'?Math.max(0,Math.min(discount,g)):discount;
      var c=s.hold==='qualify'?Math.max(0,g-o):g-discount;
      var t=o*ordRate+Math.max(0,c)*cgRate;
      tr.push([money(p), money(g), money(pr-cost-t)]);
    });
    var table={title:'If the share price is not what you hoped',head:['Sale price','Gain before tax','Net after tax'],rows:tr};
    note.push('Two limits shape what a plan can give you. The option price cannot be below 85% of the share price, and no employee may buy more than $25,000 of stock at the offering price in any calendar year. Both are in the statute, not in your employer\\'s discretion.');
    note.push('A capital loss is shown as it stands and is not offset against anything here. In a real return it can offset other capital gains, and up to $3,000 of ordinary income a year.');
    note.push('This is the tax on the purchase and sale alone. It does not model the rest of your return, and it ignores the 3.8% net investment income tax on the capital gain.');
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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">ESPP</span></nav>
  <h1>ESPP calculator: the discount, the holding period and what the shares leave after tax</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">An employee stock purchase plan sells you your own company's shares at a discount, usually 15%. Whether that discount is taxed as pay or as capital gain depends on one thing: how long you hold the shares after you buy them. Enter the purchase and the sale and see both routes.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What the plan actually gives you</h2>
  <p>A qualified plan under IRC section 423 must let employees buy stock at no less than 85% of its fair market value, and no employee may buy more than $25,000 of stock, measured at the offering price, in any calendar year. Many plans also use a look-back: the price is 85% of the lower of the price at the start of the offering and the price at the end, which is worth more when the stock has risen.</p>
  <p>The box for the price you actually paid takes the result of either rule. If you paid 85% of the offering price, enter that. If your plan used the lower purchase-date price, enter that instead. The calculator does not assume a formula, because plans differ and the statement you have is the authority.</p>

  <h2>Two routes, two tax answers</h2>
  <p><strong>Qualifying disposition.</strong> Hold for at least two years from the offering date and one year from the purchase date, then sell. The ordinary income is the smaller of the discount you were given and the gain you actually made. Anything above that is long-term capital gain. If the stock fell, the ordinary income shrinks with it, which is the one place an ESPP is kinder than an RSU.</p>
  <p><strong>Disqualifying disposition.</strong> Sell sooner and the whole discount is ordinary income, taxed at your marginal rate plus state, and reported on your W-2. The rest of the gain, the part from the offering price to your sale price, is a capital gain, or a capital loss if the price fell below what you paid.</p>
  <p>The difference between the two routes is not the discount. It is the rate applied to everything above it, and whether you were willing to hold a single stock for that long.</p>

  <h2>A worked example</h2>
  <p>500 shares. The offering price was $40, you paid $34, a 15% discount, so $17,000 out of your account and a $3,000 discount. You sell at $55, which is $27,500.</p>
  <p><strong>Disqualifying:</strong> $3,000 ordinary income at 24%, $720 of tax. The capital gain is $7,500 at 15%, $1,125. Total tax $1,845, net $8,655.</p>
  <p><strong>Qualifying:</strong> the ordinary income is still the smaller of $3,000 and the $10,500 gain, so $3,000 at 24%, $720. The capital gain is $7,500 at 15%, $1,125. Total tax $1,845, net $8,655.</p>
  <p>Same answer here because the discount is smaller than the gain, which is the usual case when the stock rises. The routes separate when the stock falls or barely moves: on the qualifying route the ordinary income is capped by the actual gain, so a flat year produces little or no ordinary income, while the disqualifying route taxes the full discount whatever the price did.</p>

  <h2>What people get wrong</h2>
  <p><strong>Assuming the discount is free.</strong> It is either pay or gain, and the tax arrives in the year you sell, not the year you bought.</p>
  <p><strong>Forgetting the W-2 entry.</strong> A disqualifying disposition puts the discount on your W-2 as compensation, and your employer may not withhold enough for your marginal rate.</p>
  <p><strong>Counting the holding period from the purchase.</strong> It is two years from the offering date, which is usually the start of the purchase period, and one year from the purchase date. Both, not either.</p>
  <p><strong>Ignoring concentration.</strong> A plan that pays your salary and holds your savings in the same stock is one bet, not two.</p>
  <p><strong>Forgetting the $25,000 cap.</strong> It is a plan-level limit measured at the offering price, so a rising stock does not let you buy more.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/">RSU vesting</a> for grants that are taxed at vest. <a href="https://paycheckbrief.github.io/calculators/stock-options-calculator/">Stock options</a> for ISOs and NSOs. <a href="https://paycheckbrief.github.io/calculators/capital-gains-tax-calculator/">Capital gains tax</a> for the rate on the shares once they qualify.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.ecfr.gov/current/title-26/chapter-I/subchapter-A/part-1/subject-group-ECFR2b7577e2af5412b/section-1.423-2" rel="nofollow" target="_blank">26 CFR 1.423-2, Employee stock purchase plan defined</a>: the plan rules and the 85% option price. Read 11 December 2026.</li>
      <li><a href="https://www.law.cornell.edu/uscode/text/26/423" rel="nofollow" target="_blank">Internal Revenue Code section 423</a>: the qualified plan requirements, including the $25,000 a year limit in section 423(b)(8). Read 11 December 2026.</li>
      <li>Your marginal and capital gains rates are the ones you enter, from the 2026 federal brackets; the site's <a href="https://paycheckbrief.github.io/us/states/">state pages</a> name the document behind each state rate.</li>
    </ul>
    <p>The discount is the offering price minus the price you paid, times the shares. On a qualifying disposition the ordinary income is the smaller of that discount and the actual gain; on a disqualifying disposition it is the whole discount. The rest of the gain is taxed at the capital gains rate you enter, and a loss is not offset on this page.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not tax advice. Your plan's own documents and a tax adviser who can see your whole return are the authority on your purchase.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ESPP Calculator 2026: Discount, Holding Period and Tax</title>
<meta name="description" content="Work out what an employee stock purchase plan leaves after tax: the 15% discount, the qualifying and disqualifying routes, the capital gain above it, and the difference between them.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/espp-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="ESPP: the discount, the holding period, and what is left after tax">
<meta property="og:description" content="The 15% discount taxed as pay or as gain, depending on how long you hold.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/espp-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "ESPP Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/espp-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "ESPP calculator", "item": "https://paycheckbrief.github.io/calculators/espp-calculator/"}]}</script>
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
