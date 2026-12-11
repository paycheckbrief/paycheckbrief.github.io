#!/usr/bin/env python3
"""
Create calculators/rsu-vesting-calculator/index.html.

Run from the repository root:  python3 scripts/build-rsu-calculator.py

An RSU vesting calculator: the value that lands on the W-2 at vest, what the
employer withholds at the flat supplemental rate plus FICA, how many shares are
sold to cover it, how many are actually yours, and the gap between withholding
and the tax your marginal rate says you owe.

Every rate on the page is a published one and is cited: 22% and 37% supplemental
withholding and the FICA rates from IRS Publication 15, the Social Security wage
base from the SSA, and the vesting rule itself from 26 CFR 1.83-1.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "calculators/rsu-vesting-calculator/index.html"
UPDATED = "11 December 2026"
WAGE_BASE = 184500      # SSA, 2026 contribution and benefit base
SUPP_CAP = 1000000      # IRS Publication 15, 37% above $1 million of supplemental wages

FIELDS = [
    ("r-count", "count", "Shares vesting", 1, None, 1000, "The number on the vesting statement"),
    ("r-price", "price", "Share price on the vest date", 0.01, None, 50, "The closing price on the day the shares vest"),
    ("r-marg", "marg", "Your federal marginal rate (%)", 0, 60, 24, "The rate your next dollar of pay faces, not your average rate"),
    ("r-state", "state", "State income tax rate (%)", 0, 20, 0, "Zero in the nine states with no wage tax"),
    ("r-ytd", "ytd", "Wages you have already been paid this year", 0, None, 100000, "Before this vest, from your last pay stub"),
]

SELECTS = [
    ("r-status", "status", "Filing status",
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
    <button type="button" id="c-go" class="calc-go">Work out what the vest leaves</button>
    <span class="calc-hint">Press the button to see the result.</span>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <div id="c-out" hidden>
    <div class="calc-hero"><small id="o-hero-l"></small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" id="o-rows" style="margin-top:12px"></div>
    <div id="o-table"></div>
  </div>
  <p class="calc-note">The figures in the boxes are an example, not your grant. Replace them with your own share count, price and rates. Nothing you type is stored or sent. It is an estimate for planning, not tax advice.</p>
</div>
""" % (FIELD_HTML, SELECT_HTML)

COMPUTE = """
  var WAGE_BASE=__WB__, SUPP_CAP=__SC__;
  function compute(v,s){
    if(v.count<=0){return {error:'Enter the number of shares vesting.'};}
    var value=v.count*v.price;
    var marg=(v.marg+v.state)/100;
    var ssBase=Math.max(0,Math.min(value, WAGE_BASE-v.ytd));
    var ss=ssBase*0.062;
    var med=value*0.0145;
    var addlThresh=(s.status==='joint')?250000:200000;
    var addl=Math.max(0,(v.ytd+value)-addlThresh)*0.009;
    var fedBelow=Math.min(value, Math.max(0, SUPP_CAP-v.ytd))*0.22;
    var fedAbove=Math.max(0,(v.ytd+value)-SUPP_CAP)*0.37;
    var fed=fedBelow+fedAbove;
    var st=value*(v.state/100);
    var withheld=fed+st+ss+med+addl;
    var sold=withheld>0?Math.min(v.count, Math.ceil(withheld/v.price)):0;
    var kept=v.count-sold;
    var keptValue=kept*v.price;
    var cashOut=withheld-sold*v.price;
    var taxAtMarg=value*marg+ss+med+addl;
    var gap=taxAtMarg-withheld;
    var hero=['Value of the vest before tax', money(value)];
    var rows=[];
    rows.push(['Shares vesting', v.count.toLocaleString('en-US')]);
    rows.push(['Price on the vest date', money(v.price)]);
    rows.push(['Value that lands on your W-2 as pay', money(value)]);
    rows.push(['Federal withholding at 22%', money(fed)]);
    rows.push(['State withholding at '+pct(v.state), money(st)]);
    rows.push(['Social Security at 6.2%', money(ss)]);
    rows.push(['Medicare at 1.45%'+(addl>0?' plus 0.9% above the threshold':''), money(med+addl)]);
    rows.push(['Total withheld', money(withheld)]);
    rows.push(['Shares sold to cover the withholding', sold.toLocaleString('en-US')]);
    rows.push(['Shares you keep', kept.toLocaleString('en-US')]);
    rows.push(['Worth at the vest price', money(keptValue)]);
    if(cashOut>0.005){rows.push(['Extra cash you have to add', money(cashOut)]);}
    rows.push(['Tax you owe at your marginal rate plus FICA', money(taxAtMarg)]);
    rows.push([gap>=0?'Shortfall to plan for at filing':'Refund of over-withholding', money(Math.abs(gap))]);
    var tr=[], mult=[0.5,0.75,1,1.25,1.5];
    mult.forEach(function(m){
      var p=v.price*m, val=kept*p, after=val-(gap>0?gap:0);
      tr.push([money(p), money(val), money(after)]);
    });
    var table={title:'What the shares you keep are worth if the price moves',head:['Share price','Value of your shares','After the tax gap'],rows:tr};
    var note=[];
    note.push('Two different rates are at work here. The employer withholds at the flat 22% supplemental rate, which is a withholding rule, not your tax. The tax is your marginal rate on the whole value of the vest, plus FICA. When your marginal rate is above 22%, the difference is due at filing, and the boxes above show how much.');
    note.push('FICA is withheld on RSUs at vest, unlike incentive stock options. Social Security stops at the '+money(WAGE_BASE)+' wage base for 2026, which is why the wages you have already been paid change the answer.');
    note.push('Sell-to-cover sells shares to pay the withholding, so the share count you keep is always lower than the share count that vested. Some plans withhold by taking cash from your pay instead, and some let you choose.');
    return {hero:hero,rows:rows,table:table,note:note};
  }
""".replace("__WB__", str(WAGE_BASE)).replace("__SC__", str(SUPP_CAP))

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
  <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.github.io/">Home</a> <span>/</span> <a href="https://paycheckbrief.github.io/calculators/">Calculators</a> <span>/</span> <span aria-current="page">RSU vesting</span></nav>
  <h1>RSU vesting calculator: what the vest pays and what you actually keep</h1>
  <div class="byline">
      <span>By <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Last reviewed <time datetime="2026-12-11">{updated}</time></span>
      <span>6 min read</span>
    </div>
  <p class="lede">Restricted stock units are taxed as pay on the day they vest, at the share price that day, whether or not you sell a single share. Your employer withholds at a flat rate that is usually lower than your real rate, and often sells some of your shares to cover it. Enter the vest and see the value, the withholding, the shares you keep and the gap you settle at filing.</p>
{CALC}
<script>
{SCRIPT}
</script>

  <h2>What actually happens on the vest date</h2>
  <p>On the vest date the shares become yours, and the value of that vest becomes wages. The rule is in 26 CFR 1.83-1: property transferred for services is included in your gross income in the year it becomes substantially vested, at its fair market value on that date. There is no choice about it and no election to defer it, because an RSU is not stock until it vests.</p>
  <p>From that moment the shares are ordinary shares with a cost basis equal to the vest price. If you sell later for more, the difference is a capital gain, long term if you have held the shares over a year from the vest. If you sell for less, it is a capital loss, and the tax already paid at vest does not come back.</p>

  <h2>Why the number of shares goes down</h2>
  <p>Most plans use sell-to-cover: the broker sells enough shares to pay the withholding and sends the rest to you. That is why a 1,000-share vest can leave you with 700. Nothing was lost; the shares were sold to pay tax you owed anyway. The boxes above show the sale and the share count that remains.</p>
  <p>Some plans take the withholding out of your next paycheck instead, which keeps the share count whole but takes the cash from your pay. Some let you choose. Either way the withholding is the same money.</p>

  <h2>22% is a withholding rate, not your tax</h2>
  <p>RSU income is supplemental wages. Under IRS Publication 15 an employer withholds 22% on supplemental wages, and 37% on the part of supplemental wages above $1 million in a year. The tax you actually owe is your marginal rate on that income, plus Social Security and Medicare.</p>
  <p>If you are in the 24% bracket, 2 points of every vested dollar were never withheld and arrive as a bill in April. In the 32% bracket it is 10 points, and on a $50,000 vest that is $5,000. In the 12% bracket the employer over-withheld and you get it back. The calculator shows the gap for the rate you enter.</p>
  <p>FICA is different from an incentive stock option: RSUs are wages for Social Security and Medicare from the moment they vest, at 6.2% up to the wage base and 1.45% above it, plus the additional 0.9% Medicare tax on wages over $200,000 single or $250,000 joint. That is why the wages you have already been paid this year change the answer.</p>

  <h2>A worked example</h2>
  <p>1,000 shares vest at $50, so $50,000 of wages. Already paid this year: $100,000. Federal marginal rate 24%, no state tax, single.</p>
  <p>Withholding: 22% federal, $11,000. Social Security 6.2% on the full $50,000, because the wage base is not reached, $3,100. Medicare 1.45%, $725. Total withheld $14,825, which is 297 shares sold to cover at $50, leaving 703 shares worth $35,150.</p>
  <p>The tax your rate says you owe is 24% of $50,000 plus FICA, $15,825, so $1,000 is short at filing. Raise the marginal rate to 32% and the shortfall becomes $5,000 on the same vest. That is the whole point of the page: the flat rate is not your rate.</p>

  <h2>Rules worth knowing before you plan around a vest</h2>
  <p><strong>No 83(b) election.</strong> A section 83(b) election lets the recipient of restricted stock be taxed early on the value at grant. It does not apply to RSUs, because there is no property to elect on until the shares are issued. Anyone offering you an 83(b) on an RSU is describing something else.</p>
  <p><strong>The vest price is your basis.</strong> Keep the statement. If the price falls after vest and you sell lower, you have a capital loss, and it can offset other gains, but only if you can show the basis.</p>
  <p><strong>Holding after vest is an investment decision.</strong> The tax is already paid. Whether to keep the shares is now a question about one company's stock, not about tax.</p>
  <p><strong>State rules differ.</strong> Some states use the 22% federal rate as their supplemental rate, some use a flat state rate, and a few require the aggregate method. The state box takes the rate that applies to you.</p>
  <p><strong>The $1 million rule.</strong> Once supplemental wages to one employee pass $1 million in a year, the rate on the excess is 37%. If a large vest crosses that line, the calculator applies it.</p>

  <h2>Questions people ask</h2>
  <p><strong>Do I pay tax if I do not sell?</strong> Yes. The vest is wages on the vest date, sold or not.</p>
  <p><strong>Why did I get fewer shares than vested?</strong> Sell-to-cover. The missing shares paid the withholding.</p>
  <p><strong>Is the whole vest taxed at 22%?</strong> It is withheld at 22%. It is taxed at your marginal rate, plus FICA, and the difference lands at filing.</p>
  <p><strong>What if the share price drops before I sell?</strong> You still owe tax on the vest-date value, and the fall becomes a capital loss. That is the risk in holding.</p>
  <p><strong>Do RSUs count towards the Social Security wage base?</strong> Yes, as wages, which is why a vest late in the year can carry less Social Security than one in January.</p>
  <p><strong>How is this different from stock options?</strong> An option is a right to buy at a strike, taxed on the gain when exercised. An RSU is shares given to you, taxed on their full value at vest. <a href="https://paycheckbrief.github.io/calculators/stock-options-calculator/">The stock options calculator</a> covers the option side.</p>

  <h2>Where to go next</h2>
  <p><a href="https://paycheckbrief.github.io/calculators/stock-options-calculator/">Stock options</a> for ISOs, NSOs and the AMT question. <a href="https://paycheckbrief.github.io/calculators/capital-gains-tax-calculator/">Capital gains tax</a> for the rate on the shares once you sell. <a href="https://paycheckbrief.github.io/paycheck-calculator/">Take-home pay</a> for what the extra W-2 income does to the rest of your withholding.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Sources and method</h2>
    <ul>
      <li><a href="https://www.ecfr.gov/current/title-26/chapter-I/subchapter-A/part-1/subject-group-ECFR6f8b3a2a1e0d0f4/section-1.83-1" rel="nofollow" target="_blank">26 CFR 1.83-1, Property transferred in connection with the performance of services</a>: the value of property transferred for services is included in gross income in the year it becomes substantially vested, at fair market value. Read 11 December 2026.</li>
      <li><a href="https://www.irs.gov/publications/p15" rel="nofollow" target="_blank">IRS Publication 15 (Circular E)</a>: supplemental wages are withheld at 22%, and at 37% on the part of supplemental wages above $1 million in a year; Social Security at 6.2% and Medicare at 1.45%; the additional 0.9% Medicare tax above the threshold. Read 11 December 2026.</li>
      <li><a href="https://www.ssa.gov/oact/COLA/cbb.html" rel="nofollow" target="_blank">Social Security Administration, contribution and benefit base</a>: $184,500 for 2026, where the 6.2% stops. Read 11 December 2026.</li>
    </ul>
    <p>The calculation is the vest value times the share price, withholding at the flat 22% and the state rate you enter, Social Security up to the remaining wage base, Medicare at 1.45% plus the 0.9% above the threshold, and the shares sold to cover the total. The tax at your marginal rate is the value times the federal and state rates you enter. Nothing on this page quotes a share price or a forecast, because neither is knowable.</p>
    <p class="reviewed">Last reviewed {updated}. This is an estimate for planning and not tax advice. Your plan documents and a tax adviser who can see your whole return are the authority on your own vest.</p>
  </div>
  </section>
"""

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RSU Vesting Calculator 2026: Tax at Vest and Shares You Keep</title>
<meta name="description" content="Work out what an RSU vest is worth, what the employer withholds at 22% plus FICA, how many shares sell to cover it, and the gap between that withholding and the tax your marginal rate says you owe.">
<link rel="canonical" href="https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="RSU vesting: the value at vest, the shares you keep, the tax gap">
<meta property="og:description" content="The vest value, the flat 22% withholding, the shares sold to cover it and the shortfall at filing.">
<meta property="og:url" content="https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/">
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
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "RSU Vesting Calculator 2026", "url": "https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Calculators", "item": "https://paycheckbrief.github.io/calculators/"}, {"@type": "ListItem", "position": 3, "name": "RSU vesting calculator", "item": "https://paycheckbrief.github.io/calculators/rsu-vesting-calculator/"}]}</script>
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
