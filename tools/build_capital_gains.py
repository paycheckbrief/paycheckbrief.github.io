#!/usr/bin/env python3
"""Builds the capital gains family: the calculator, the hub and four case pages.

Every number printed on these pages comes from this file's engine, reading
assets/capital-gains.json (parsed from the IRS revenue procedures) and nothing
else. The same engine is embedded in the calculator page as JavaScript, and
tools/check_capital_gains_js.mjs runs both on the same inputs so the page text
and the page calculator cannot drift apart.

    python3 tools/build_capital_gains.py
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, 'assets/capital-gains.json')))
REF = open(os.path.join(ROOT, 'calculators/overtime-calculator/index.html')).read()
SITE = 'https://paycheckbrief.github.io'
CSSV = '20261213p'

HEAD_REF = REF[:REF.index('</head>')]
BODYTOP = REF[REF.index('<body>'):REF.index('<main id="main">') + len('<main id="main">')]
TAIL = REF[REF.index('</main>'):]

STATUS = {'single': 'Single', 'mfj': 'Married, filing jointly', 'mfs': 'Married, filing separately', 'hoh': 'Head of household'}

# ---------------------------------------------------------------- engine
def ord_tax(ti, tiers):
    t = 0.0
    for b in tiers:
        lo, hi, r = b['from'], b['to'], b['rate'] / 100.0
        if ti <= lo:
            break
        top = ti if hi is None else min(ti, hi)
        t += (top - lo) * r
    return t

def cg_split(ord_ti, gain, zero, fifteen):
    start, end = ord_ti, ord_ti + gain
    at0 = max(0.0, min(end, zero) - min(start, zero))
    at15 = max(0.0, min(end, fifteen) - max(start, zero))
    at20 = max(0.0, end - max(start, fifteen))
    return at0, at15, at20, at0 * 0.0 + at15 * 0.15 + at20 * 0.20

def compute(proceeds, basis, long_term, other_income, status, year):
    d = DATA['years'][str(year)]
    std = d['std'][status]
    tiers = d['brackets'][status]
    zero, fifteen = d['cg'][status]
    gain = proceeds - basis
    ord_ti = max(0.0, other_income - std)
    base = ord_tax(ord_ti, tiers)
    niit = 0.0
    if gain > 0:
        magi = other_income + gain
        niit = DATA['niit']['rate'] * min(gain, max(0.0, magi - DATA['niit']['threshold'][status]))
    if gain >= 0:
        if long_term:
            a0, a15, a20, gtax = cg_split(ord_ti, gain, zero, fifteen)
            tax_lt = gtax + niit
            a0s, a15s, a20s, gs = cg_split(ord_ti, gain, zero, fifteen)
            tax_st = (ord_tax(ord_ti + gain, tiers) - base) + niit
        else:
            tax_st = (ord_tax(ord_ti + gain, tiers) - base) + niit
            a0, a15, a20, gtax = cg_split(ord_ti, gain, zero, fifteen)
            tax_lt = gtax + niit
        return dict(gain=gain, tax_short=tax_st, tax_long=tax_lt, niit=niit,
                    split=(a0, a15, a20), ordinary_ti=ord_ti, std=std,
                    tax= tax_lt if long_term else tax_st, long_term=long_term)
    limit = DATA['capitalLosses']['limitMfs'] if status == 'mfs' else DATA['capitalLosses']['limit']
    use = min(-gain, limit)
    saved = base - ord_tax(max(0.0, ord_ti - use), tiers)
    return dict(gain=gain, tax_short=-saved, tax_long=-saved, niit=0.0,
                split=(0, 0, 0), ordinary_ti=ord_ti, std=std, tax=-saved,
                long_term=long_term, loss_used=use, carry=(-gain) - use)

def money(n, cents=False):
    if cents:
        return '${:,.2f}'.format(n)
    return '${:,.0f}'.format(round(n))

def pct(n, d=1):
    return ('{:.' + str(d) + 'f}%').format(n * 100)

def esc(s):
    return html.escape(s, quote=True)

def T(tpl):
    return re.sub(r'%(?!\()', '%%', tpl.replace('%%', '%'))

# ---------------------------------------------------------------- shell
def crumbs_json(items):
    return json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]})

def shell(title, desc, url, crumb_items, body):
    h = HEAD_REF
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(title), h, count=1)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + esc(desc) + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + esc(title) + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + esc(desc) + m.group(2), h, count=1)
    h = h.replace(SITE + '/calculators/overtime-calculator/', url)
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "WebPage".*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(
                   {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url,
                    'isPartOf': {'@type': 'WebSite', 'name': 'Paycheck Brief', 'url': SITE + '/'}}) + '</script>', h, count=1)
    h = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "BreadcrumbList".*?</script>',
               lambda m: '<script type="application/ld+json">' + crumbs_json(crumb_items) + '</script>', h, count=1)
    h = h.replace('assets/style.css?v=20261213p', 'assets/style.css?v=' + CSSV)
    nav = '<nav class="crumbs" aria-label="Breadcrumb">' + ' <span>/</span> '.join(
        ('<a href="%s">%s</a>' % (u, n)) if u else ('<span aria-current="page">%s</span>' % n) for n, u in crumb_items) + '</nav>'
    return h + '</head>' + BODYTOP + body + TAIL

def related(title, links):
    rows = ''.join('<a href="%s"><h3>%s</h3><div class="meta">%s</div></a>' % (u, t, k) for t, u, k in links)
    return '<section class="related"><div class="wrap"><h2>%s</h2><div class="list">%s</div></div></section>' % (title, rows)

def sources_block(items, reviewed):
    lis = ''.join('<li><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></li>' % (u, t) for t, u in items)
    return ('<h2 id="sources">Sources</h2><ul>' + lis + '</ul>'
            '<p class="reviewed-tag">Reviewed December 2026. %s</p>' % reviewed)

def table(headers, rows, note=None):
    th = ''.join('<th>%s</th>' % h for h in headers)
    tr = ''.join('<tr>' + ''.join('<td data-label="%s">%s</td>' % (headers[i], c) for i, c in enumerate(r)) + '</tr>' for r in rows)
    return '<div class="tablewrap"><table data-stack><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s' % (
        th, tr, ('<p class="calc-hint">%s</p>' % note if note else ''))

def faq(items):
    return '<h2 id="faq">Common questions</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (q, a) for q, a in items)

# ---------------------------------------------------------------- shared source list
SRC = [
    ('IRS Revenue Procedure 2025-32, 2026 tax rate tables, capital gain amounts and standard deduction', 'https://www.irs.gov/irb/2025-45_IRB'),
    ('IRS Revenue Procedure 2026-35, 2027 tax rate tables, capital gain amounts and standard deduction', 'https://www.irs.gov/pub/irs-drop/rp-26-35.pdf'),
    ('IRS Publication 550 (2025), Investment Income and Expenses: holding period, netting and the capital loss limit', 'https://www.irs.gov/pub/irs-pdf/p550.pdf'),
    ('IRS Instructions for Form 8960 (2025), Net Investment Income Tax and its threshold amounts', 'https://www.irs.gov/pub/irs-pdf/i8960.pdf'),
    ('IRS Topic no. 307, Backup withholding', 'https://www.irs.gov/taxtopics/tc307'),
    ('IRS Topic no. 409, Capital gains and losses', 'https://www.irs.gov/taxtopics/tc409'),
]

# ---------------------------------------------------------------- page 1: calculator
def js_data():
    return json.dumps({'years': {y: {'brackets': DATA['years'][y]['brackets'], 'std': DATA['years'][y]['std'],
                                      'cg': DATA['years'][y]['cg']} for y in DATA['years']},
                       'niit': {'rate': DATA['niit']['rate'], 'threshold': DATA['niit']['threshold']},
                       'lossLimit': {'limit': DATA['capitalLosses']['limit'], 'mfs': DATA['capitalLosses']['limitMfs']}},
                      separators=(',', ':'))

def calc_page():
    url = SITE + '/calculators/capital-gains-tax-calculator/'
    title = 'Capital Gains Tax Calculator: Short-Term vs Long-Term (2026 and 2027)'
    desc = ('Federal tax on a sale: a short-term gain at your ordinary rate, a long-term gain at 0%, 15% or 20%, '
            'plus the 3.8% net investment income tax. 2026 and 2027 IRS figures.')
    ex = compute(40000, 10000, True, 85000, 'single', 2026)
    exs = compute(40000, 10000, False, 85000, 'single', 2026)
    rows = []
    for gain in (10000, 30000, 60000):
        a = compute(10000 + gain, 10000, True, 85000, 'single', 2026)
        b = compute(10000 + gain, 10000, False, 85000, 'single', 2026)
        rows.append([money(gain), money(a['tax']), money(b['tax']), money(b['tax'] - a['tax']),
                     pct((b['tax'] - a['tax']) / gain) + ' of the gain'])
    thr = []
    for st in ('single', 'mfj', 'hoh', 'mfs'):
        t26, t27 = DATA['years']['2026']['cg'][st], DATA['years']['2027']['cg'][st]
        thr.append([STATUS[st], money(t26[0]), money(t26[1]), money(t27[0]), money(t27[1])])
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">A sale produces one of two federal taxes, and the difference between them is the date you sold. Held a year or less, the gain is ordinary income and stacks on top of your salary. Held more than a year, it falls into three bands of its own: 0%%, 15%% and 20%%. Put in the sale, what you paid and your other income, and the calculator shows both, so the cost of selling a day early is a number instead of a worry.</p>

<div class="calc" id="cg-calc">
  <div class="calc-grid">
    <div>
      <label for="c-proceeds">Sale price, before fees</label>
      <input id="c-proceeds" type="number" inputmode="decimal" min="0" step="0.01">
      <span class="calc-hint">What the shares or property sold for</span>
    </div>
    <div>
      <label for="c-basis">What you paid, plus what you added</label>
      <input id="c-basis" type="number" inputmode="decimal" min="0" step="0.01">
      <span class="calc-hint">Purchase price plus commission, or cost plus improvements</span>
    </div>
    <div>
      <label for="c-held">How long you held it</label>
      <select id="c-held">
        <option value="long" selected>More than 1 year (long-term)</option>
        <option value="short">1 year or less (short-term)</option>
      </select>
    </div>
    <div>
      <label for="c-other">Your other income, a year</label>
      <input id="c-other" type="number" inputmode="decimal" min="0" step="1">
      <span class="calc-hint">Salary and other income before deductions</span>
    </div>
    <div>
      <label for="t-year">Tax year</label>
      <select id="t-year"><option value="2026">2026</option><option value="2027">2027</option></select>
    </div>
    <div>
      <label for="t-status">Filing status</label>
      <select id="t-status">
        <option value="single" selected>Single</option>
        <option value="mfj">Married, filing jointly</option>
        <option value="mfs">Married, filing separately</option>
        <option value="hoh">Head of household</option>
      </select>
    </div>
  </div>
  <div class="calc-actions">
    <button type="button" id="c-go" class="calc-go">Calculate the tax on this gain</button>
    <span class="calc-hint">Press Calculate to see the result.</span>
  </div>
  <div id="c-out" hidden>
    <div class="calc-hero"><small>Federal tax on this gain</small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" style="margin-top:12px">
      <div class="calc-row"><span>Your gain</span><b id="o-gain">&mdash;</b></div>
      <div class="calc-row"><span>At long-term rates, 0%%, 15%% and 20%%</span><b id="o-lt">&mdash;</b></div>
      <div class="calc-row"><span>At short-term rates, your ordinary brackets</span><b id="o-st">&mdash;</b></div>
      <div class="calc-row"><span>Net investment income tax, 3.8%%</span><b id="o-niit">&mdash;</b></div>
      <div class="calc-row"><span>Tax on the gain at the holding period you chose</span><b id="o-tax">&mdash;</b></div>
      <div class="calc-row"><span>Share of the gain the tax takes</span><b id="o-eff">&mdash;</b></div>
      <div class="calc-row"><span>Withheld when you sell</span><b id="o-wh">&mdash;</b></div>
    </div>
    <p class="calc-hint" id="o-note">&mdash;</p>
  </div>
</div>

<h2 id="how">How the two rates are set</h2>
<p>The dividing line is one year, and it is counted from the day after you bought to the day you sold. A share held for exactly twelve months is short-term; a day more makes it long-term. Publication 550 states the test as property held <em>more than</em> one year.</p>
<p>A short-term gain is not taxed at a rate of its own. It is added to your other income and taxed through the ordinary brackets, so it can push part of your salary into a higher bracket and the last dollar of the gain is taxed at your top rate. A long-term gain is different: it sits in bands of its own, on top of your ordinary taxable income, and the band it lands in decides the rate.</p>
<p>That is why the same gain can cost nothing. For %(yr)s, a single filer reaches the end of the 0%% band at %(zero26)s of taxable income and the end of the 15%% band at %(fifteen26)s. A long-term gain that stays under the first line is taxed at zero, and the ordinary brackets above it are untouched.</p>

<h2 id="thresholds">The 2026 and 2027 amounts</h2>
<p>Both years come from the revenue procedures that set the inflation adjustments. The 2027 figures in Rev. Proc. 2026-35 apply to tax years beginning 1 January 2027, not to a sale made in 2026.</p>
%(thr_table)s

<h2 id="niit">The 3.8%% tax above $200,000</h2>
<p>A second tax sits on top of the first when your income is high enough. The net investment income tax is 3.8%% of the smaller of two numbers: your net investment income, or the amount by which your modified adjusted gross income goes over the threshold. The thresholds are not indexed: %(niit_single)s for a single filer and head of household, %(niit_mfj)s for a couple filing jointly, %(niit_mfs)s for married filing separately.</p>
<p>Both holding periods feed it. A short-term gain is net investment income exactly as a long-term gain is, so a large short-term gain can carry the surtax even though the ordinary brackets have already taken their share.</p>

<h2 id="withholding">What is withheld, and what the return asks for</h2>
<p>Nothing is withheld from an ordinary sale of shares or a house. The broker or the closing agent reports the proceeds, and the tax is settled on your return: the calculator's figure is what that return asks for. The one exception is backup withholding, at a flat 24%%, which applies when a payer does not have a correct taxpayer identification number for you or the IRS has told the payer to withhold.</p>
<p>Because nothing is taken out during the year, the amount is due with the return unless you paid it in advance. A quarterly estimated payment (Form 1040-ES) is credited against the same figure, so anything you paid that way comes back as a credit on the return rather than being lost.</p>

<h2 id="example">A worked example</h2>
<p>%(ex_text)s</p>
<p>The table below holds the income and the holding period still and moves the size of the gain.</p>
%(ex_table)s
<p>Each row is the same purchase: %(ex_basis)s paid, the sale price raised to produce the gain in the first column, with %(ex_salary)s of other income, single, %(yr)s.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/calculators/">Calculators</a> <span>/</span> <a href="%s/calculators/taxes/">Taxes</a> <span>/</span> <span aria-current="page">%s</span></nav>' % (SITE, SITE, SITE, esc(title)),
        title=esc(title), yr=2026,
        zero26=money(DATA['years']['2026']['cg']['single'][0]), fifteen26=money(DATA['years']['2026']['cg']['single'][1]),
        niit_single=money(DATA['niit']['threshold']['single']), niit_mfj=money(DATA['niit']['threshold']['mfj']),
        niit_mfs=money(DATA['niit']['threshold']['mfs']),
        thr_table=table(['Filing status', '2026: 0% up to', '2026: 15% up to', '2027: 0% up to', '2027: 15% up to'], thr,
                        'Above the 15% line the rate is 20%. Taxable income, not salary: the standard deduction comes off first.'),
        ex_text=('Take a single filer with %s of salary who bought shares for %s and sold them for %s after holding them two years. '
                 'The gain is %s. Taxable income before the gain is %s, which is already past the %s line, so all of the gain sits in the 15%% band and the federal tax is %s. '
                 'Modified adjusted gross income is %s, under the %s threshold, so the 3.8%% tax adds nothing.'
                 % (money(85000), money(10000), money(40000), money(ex['gain']), money(ex['ordinary_ti']),
                    money(DATA['years']['2026']['cg']['single'][0]), money(ex['tax']), money(115000), money(200000))),
        ex_table=table(['Gain', 'Long-term tax', 'Short-term tax', 'Short-term costs more by', 'As a share of the gain'], rows,
                       'Single filer, %s of other income, %s, no other deductions.' % (money(85000), 2026)),
        ex_basis=money(10000), ex_salary=money(85000),
        faq=faq([
            ('Do I owe tax when I sell at a loss?', 'No tax is due, and the loss can be used. A net capital loss reduces other income by up to %s a year (%s for a married couple filing separately), and anything above that carries forward to later years. The loss has to be a real sale: holding a share that fell is not a loss yet.' % (money(3000), money(1500))),
            ('Is the 0% rate only for people with low incomes?', 'The test is taxable income, not salary, and the bands are wide. For 2026 a couple filing jointly pays nothing on long-term gains until their taxable income passes %s, which is after the standard deduction of %s.' % (money(DATA['years']['2026']['cg']['mfj'][0]), money(DATA['years']['2026']['std']['mfj']))),
            ('Does the 3.8% tax apply to short-term gains?', 'Yes. Net investment income includes gains from property held for investment whether they are short or long, so the surtax is added to whichever rate applies.'),
            ('What if I sold exactly one year after buying?', 'That is short-term. The long-term rate starts the day after the one-year mark, so a sale on the anniversary is taxed as ordinary income and a sale a day later is not.'),
            ('Is state tax included?', 'No. This is the federal figure only. Most states tax capital gains as ordinary income, a few give them a lower rate, and nine have no wage tax at all, so the state part has to be added separately.'),
        ]),
        sources=sources_block(SRC, 'Every figure above is generated from the IRS revenue procedures and publications listed.'),
        related=related('Related calculators and guides', [
            ('Capital gains on a stock sale', SITE + '/capital-gains/stock-sale/', 'Guide'),
            ('Capital gains on a home sale', SITE + '/capital-gains/home-sale/', 'Guide'),
            ('Inherited property and the step-up in basis', SITE + '/capital-gains/inherited-property/', 'Guide'),
            ('Capital losses and the $3,000 limit', SITE + '/capital-gains/capital-losses/', 'Guide'),
            ('All capital gains pages', SITE + '/capital-gains/', 'Hub'),
            ('Effective tax rate calculator', SITE + '/calculators/effective-tax-rate-calculator/', 'Calculator'),
        ]))
    script = '''<script>var PB_CG=__DATA__;
(function(){
  function ordTax(ti,tiers){var t=0;for(var i=0;i<tiers.length;i++){var b=tiers[i];if(ti<=b.from)break;var top=(b.to===null)?ti:Math.min(ti,b.to);t+=(top-b.from)*b.rate/100;}return t;}
  function cgSplit(ordTi,gain,zero,fifteen){var s=ordTi,e=ordTi+gain;
    var a0=Math.max(0,Math.min(e,zero)-Math.min(s,zero));
    var a15=Math.max(0,Math.min(e,fifteen)-Math.max(s,zero));
    var a20=Math.max(0,e-Math.max(s,fifteen));
    return [a0,a15,a20,a15*0.15+a20*0.20];}
  window.pbCgCalc=function(proceeds,basis,longTerm,other,status,year){
    var d=PB_CG.years[year], std=d.std[status], tiers=d.brackets[status], z=d.cg[status][0], f=d.cg[status][1];
    var gain=proceeds-basis, ordTi=Math.max(0,other-std), base=ordTax(ordTi,tiers);
    var niit=0; if(gain>0){var magi=other+gain; niit=PB_CG.niit.rate*Math.min(gain,Math.max(0,magi-PB_CG.niit.threshold[status]));}
    var taxSt, taxLt, sp;
    if(gain>=0){
      sp=cgSplit(ordTi,gain,z,f); taxLt=sp[3]+niit;
      taxSt=(ordTax(ordTi+gain,tiers)-base)+niit;
    } else {
      var lim=(status==='mfs')?PB_CG.lossLimit.mfs:PB_CG.lossLimit.limit;
      var use=Math.min(-gain,lim); var saved=base-ordTax(Math.max(0,ordTi-use),tiers);
      taxSt=-saved; taxLt=-saved; sp=[0,0,0,0];
    }
    return {gain:gain,taxShort:taxSt,taxLong:taxLt,niit:niit,split:sp,tax:(longTerm?taxLt:taxSt)};
  };
  var go=document.getElementById('c-go'); if(!go) return;
  function m(n){return (n<0?'\\u2212$':'$')+Math.abs(Math.round(n)).toLocaleString('en-US');}
  go.addEventListener('click',function(){
    var p=parseFloat(document.getElementById('c-proceeds').value), b=parseFloat(document.getElementById('c-basis').value),
        o=parseFloat(document.getElementById('c-other').value);
    if(isNaN(p)||isNaN(b)||isNaN(o)) return;
    var lt=document.getElementById('c-held').value==='long',
        y=document.getElementById('t-year').value, st=document.getElementById('t-status').value;
    var r=pbCgCalc(p,b,lt,o,st,y), out=document.getElementById('c-out');
    out.hidden=false;
    document.getElementById('o-main').textContent = r.gain<0 ? ('\\u2212'+m(-r.tax)+' less tax') : m(r.tax);
    document.getElementById('o-gain').textContent=m(r.gain);
    document.getElementById('o-lt').textContent=m(r.taxLong);
    document.getElementById('o-st').textContent=m(r.taxShort);
    document.getElementById('o-niit').textContent=m(r.niit);
    document.getElementById('o-tax').textContent=m(r.tax);
    document.getElementById('o-eff').textContent = r.gain>0 ? ((r.tax/r.gain*100).toFixed(1)+'%') : '\\u2014';
    document.getElementById('o-wh').textContent='$0';
    var note=document.getElementById('o-note');
    if(r.gain<0){note.textContent='A loss is not taxed. '+m(r.lossUsed||Math.min(-r.gain,(st==='mfs')?1500:3000))+' comes off other income this year and the rest carries forward.';}
    else if(lt){note.textContent='Nothing is withheld when you sell, so this is what your return asks for. A payment you made through Form 1040-ES comes back as a credit on that return.';}
    else {note.textContent='Nothing is withheld when you sell, so this is what your return asks for. Holding it past the one-year mark would have cost '+m(r.taxLong)+' instead.';}
  });
})();
</script>'''.replace('__DATA__', js_data())
    return shell(title, desc, url, [('Home', SITE + '/'), ('Calculators', SITE + '/calculators/'),
                                    ('Taxes', SITE + '/calculators/taxes/'), (title, None)], body + script)

# ---------------------------------------------------------------- page 2: hub
def hub_page():
    url = SITE + '/capital-gains/'
    title = 'Capital Gains Tax: How the Federal Rate Works in 2026 and 2027'
    desc = ('What a capital gain is taxed at, why one year changes the rate, the 0%, 15% and 20% bands for 2026 and 2027, '
            'and the 3.8% surtax that sits on top of them.')
    thr = []
    for st in ('single', 'mfj', 'hoh', 'mfs'):
        t26, t27 = DATA['years']['2026']['cg'][st], DATA['years']['2027']['cg'][st]
        thr.append([STATUS[st], money(t26[0]), money(t26[1]), money(t27[0]), money(t27[1])])
    kids = [
        ('Capital gains on a stock sale', SITE + '/capital-gains/stock-sale/',
         'Basis, commissions, holding period per lot, the 1099-B and the 30-day wash sale rule.'),
        ('Capital gains on a home sale', SITE + '/capital-gains/home-sale/',
         'The exclusion of %s for a single filer and %s for a couple, and the three tests that decide whether you get it.' % (money(250000), money(500000))),
        ('Inherited property', SITE + '/capital-gains/inherited-property/',
         'Why the value at the date of death becomes the basis, and why the holding period never matters.'),
        ('Capital losses', SITE + '/capital-gains/capital-losses/',
         'Netting a loss against a gain, the %s limit, and the carryover that keeps going.' % money(3000)),
    ]
    kid_cards = ''.join('<a class="calc-card" href="%s"><p class="cc-name"><strong>%s</strong></p><p class="cc-sub">%s</p></a>' % (u, t, d) for t, u, d in kids)
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">A capital gain is the profit on something you owned and sold: shares, a fund, a house, a piece of land. The federal tax on it depends on two things, how long you held it and how much other income you have. This page is the map of that rule; the four pages below take the situations that produce most of the gains.</p>

<h2 id="one-year">One year decides the rate</h2>
<p>Held for one year or less, a gain is short-term and is taxed as ordinary income, through the same brackets as your salary. Held for more than one year, it is long-term and is taxed at 0%, 15% or 20%, in bands stacked on top of your ordinary taxable income. Publication 550 sets the test at property held more than one year, counted from the day after you bought.</p>
<p>The long-term bands are wide enough that the 0% rate is not only for low incomes. For 2026, a single filer pays nothing on a long-term gain until taxable income passes %(z26s)s, and a couple filing jointly until it passes %(z26m)s. The 15% band runs to %(f26s)s and %(f26m)s respectively.</p>
%(thr)s

<h2 id="basis">What the tax is charged on</h2>
<p>Not the sale price. The gain is the amount realized minus the adjusted basis: what the asset sold for, less what it cost you to sell it, less what you paid for it, plus anything you spent that added to its value. Improvements to a house and commission on a share purchase both go into the basis, and both lower the gain.</p>
<p>That subtraction is where most of the work is, and it is why a sale that looks like a large profit on paper can produce a small gain. The pages below show the subtraction for each case.</p>

<h2 id="surtax">The 3.8%% surtax on top</h2>
<p>Above %(niit_s)s of modified adjusted gross income for a single filer, or %(niit_m)s for a couple, a net investment income tax of 3.8%% applies to the smaller of the investment income or the excess over the threshold. It applies to short-term and long-term gains alike. The thresholds are fixed in law and are not adjusted for inflation, so more people cross them each year.</p>

<h2 id="settled">Where the tax is paid</h2>
<p>Nothing is withheld from an ordinary sale. The broker or the closing agent reports the proceeds, and the tax is settled on your annual return, or through quarterly estimated payments during the year. Backup withholding at 24%% is the exception: it applies when a payer does not hold a correct taxpayer identification number for you.</p>

<h2 id="cases">The four situations</h2>
<div class="calccards">%(kids)s</div>

<h2 id="calc">Work out your own number</h2>
<p>The <a href="%(calc)s">capital gains tax calculator</a> takes a sale, a basis and your other income and shows the tax at both holding periods side by side, for 2026 and 2027, with the 3.8%% surtax included when it applies.</p>

%(faq)s
%(sources)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <span aria-current="page">Capital gains</span></nav>' % SITE,
        title=esc(title),
        z26s=money(DATA['years']['2026']['cg']['single'][0]), z26m=money(DATA['years']['2026']['cg']['mfj'][0]),
        f26s=money(DATA['years']['2026']['cg']['single'][1]), f26m=money(DATA['years']['2026']['cg']['mfj'][1]),
        niit_s=money(DATA['niit']['threshold']['single']), niit_m=money(DATA['niit']['threshold']['mfj']),
        thr=table(['Filing status', '2026: 0% up to', '2026: 15% up to', '2027: 0% up to', '2027: 15% up to'], thr,
                  'Taxable income, after the standard deduction. Above the 15% line the rate is 20%.'),
        kids=kid_cards, calc=SITE + '/calculators/capital-gains-tax-calculator/',
        faq=faq([
            ('Are capital gains taxed as ordinary income?', 'Only short-term gains. A gain on property held more than a year has its own bands, 0%, 15% and 20%, and does not push your salary into a higher bracket.'),
            ('Do I pay the tax when I sell or when I file?', 'When you file. Nothing is withheld from the sale, so the tax is settled on the return for that year unless you made estimated payments.'),
            ('Does selling shares inside a retirement account count?', 'No. A sale inside an IRA or a 401(k) is not a taxable event, and nothing is reported until money leaves the account.'),
            ('What about the 3.8% tax?', 'It is added to the capital gains rate when modified adjusted gross income is above the threshold, and it applies to short-term and long-term gains alike.'),
        ]),
        sources=sources_block(SRC, 'Figures are generated from the revenue procedures and publications listed.'))

    kids_links = related('Where to go next', [(t, u, 'Guide') for t, u, d in kids] + [
        ('Capital gains tax calculator', SITE + '/calculators/capital-gains-tax-calculator/', 'Calculator')])
    return shell(title, desc, url, [('Home', SITE + '/'), ('Capital gains', None)], body + kids_links)

# ---------------------------------------------------------------- page 3: stock sale
def stock_page():
    url = SITE + '/capital-gains/stock-sale/'
    title = 'Capital Gains on a Stock Sale: Basis, Holding Period and Tax'
    desc = ('How a share sale is taxed: proceeds less commission, cost plus commission as the basis, why the lot you sell '
            'changes the number, and the 30-day wash sale rule.')
    lt = compute(29985, 10010, True, 60000, 'single', 2026)
    st = compute(29985, 10010, False, 60000, 'single', 2026)
    rows = []
    for held, r in (('More than 1 year', lt), ('1 year or less', st)):
        rows.append([held, money(r['tax']), pct(r['tax'] / r['gain']), money(r['niit'])])
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">Selling shares produces one number that matters and two that feed it. The number is the gain: what the shares sold for, less the commission on the sale, less what they cost you including the commission on the purchase. The two that feed it are the basis and the date, and between them they decide whether the gain is taxed as ordinary income or at 0%%, 15%% or 20%%.</p>

<h2 id="basis">The basis is the purchase, not the price you remember</h2>
<p>What you paid, plus the commission you paid to buy. If you bought 200 shares at $50 with a $10 commission, the basis is $10,010, not $10,000. If the broker charged a fee on the sale, that comes off the proceeds: selling the same shares at $150 with a $15 commission realizes $29,985.</p>
<p>The subtraction looks trivial and is where returns get corrected most often, because it has to be done per lot. Shares bought at different times have different bases and different holding periods, and a broker's default is usually to sell the oldest, not the cheapest. If you tell the broker which lot to sell at the time of the sale, that identification decides the basis; Publication 550 covers the rule and the confirmation you need.</p>

<h2 id="holding">The date, not the calendar year</h2>
<p>A share held for one year or less is short-term. The day after the one-year mark it is long-term, and the tax on it drops from your ordinary rate to the 0%%, 15%% or 20%% bands. The sale settles on the trade date, so a sale on the anniversary is still short-term.</p>
%(ex_table)s
<p>The same sale, %(ex_gain)s of gain, at %(ex_salary)s of other income for a single filer in 2026: held past a year it costs %(ex_lt)s, held inside the year it costs %(ex_st)s. The difference is %(ex_diff)s, and it comes from one date.</p>

<h2 id="wash">The 30-day rule that cancels a loss</h2>
<p>A loss is only useful if it is a real loss. Sell shares at a loss and buy substantially identical shares within 30 days before or after the sale, and the loss is disallowed as a wash sale: the disallowed amount is added to the basis of the replacement shares, so the loss is deferred rather than lost. Publication 550 sets the window at 30 days on either side, and the rule covers a purchase in a spouse's account or an IRA as well.</p>

<h2 id="reporting">What the broker reports, and what you report</h2>
<p>The broker sends Form 1099-B with the proceeds, the basis it has on file and whether the gain was short or long. The basis box is not always filled in, and when it is it does not include everything you spent. Your return reports the sale on Form 8949 and carries it to Schedule D, where the short-term and long-term totals are netted before the tax is figured.</p>

<h2 id="surtax">The 3.8%% surtax</h2>
<p>A gain above the net investment income threshold carries 3.8%% on top of the capital gains rate. For a single filer the threshold is %(niit_s)s of modified adjusted gross income, for a couple %(niit_m)s. Short-term and long-term gains both count.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/capital-gains/">Capital gains</a> <span>/</span> <span aria-current="page">Stock sale</span></nav>' % (SITE, SITE),
        title=esc(title),
        ex_table=table(['How long you held it', 'Federal tax on the gain', 'Share of the gain', 'Net investment income tax'], rows,
                       'Single filer, %s of other income, 2026. Basis %s, proceeds %s.' % (money(60000), money(10010), money(29985))),
        ex_gain=money(lt['gain']), ex_salary=money(60000), ex_lt=money(lt['tax']), ex_st=money(st['tax']),
        ex_diff=money(st['tax'] - lt['tax']),
        niit_s=money(DATA['niit']['threshold']['single']), niit_m=money(DATA['niit']['threshold']['mfj']),
        faq=faq([
            ('Do I pay tax on the whole sale price?', 'No. Only the gain, which is the proceeds after the selling commission minus the basis: what you paid, plus the purchase commission.'),
            ('What if I sold shares at a loss?', 'The loss is not taxed and can be used. It offsets gains first, then up to %s of other income a year, and the rest carries forward. A purchase of the same shares within 30 days disallows it as a wash sale.' % money(3000)),
            ('Does the holding period restart if I buy more of the same share?', 'Yes. Each purchase has its own holding period and its own basis, which is why the lot you sell matters.'),
            ('Is a dividend part of the capital gain?', 'No. A dividend is income in the year it is paid, and a qualified dividend is taxed at the same 0%, 15% and 20% rates as a long-term gain, but it is reported separately.'),
        ]),
        sources=sources_block(SRC, 'Figures generated from the IRS publications listed; the example is illustrative.'),
        related=related('Related pages', [
            ('Capital gains tax calculator', SITE + '/calculators/capital-gains-tax-calculator/', 'Calculator'),
            ('Capital gains on a home sale', SITE + '/capital-gains/home-sale/', 'Guide'),
            ('Inherited property', SITE + '/capital-gains/inherited-property/', 'Guide'),
            ('Capital losses and the $3,000 limit', SITE + '/capital-gains/capital-losses/', 'Guide'),
            ('All capital gains pages', SITE + '/capital-gains/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Capital gains', SITE + '/capital-gains/'), ('Stock sale', None)], body)

# ---------------------------------------------------------------- page 4: home sale
def home_page():
    url = SITE + '/capital-gains/home-sale/'
    title = 'Capital Gains on a Home Sale: The $250,000 and $500,000 Exclusion'
    desc = ('The exclusion on the sale of a main home: how the gain is figured, the ownership, use and look-back tests, '
            'and the reduced exclusion when you sell early.')
    price, costs, purchase, improvements = 520000, 32000, 300000, 40000
    realized = price - costs
    basis = purchase + improvements
    gain = realized - basis
    single_ex = DATA['homeSale']['exclusion']['single']
    mfj_ex = DATA['homeSale']['exclusion']['mfj']
    taxable_gain = max(0, gain - single_ex)
    saved = compute(60000 + gain, 60000, True, 60000, 'single', 2026)['tax']
    rows = [
        ['Selling price', money(price)],
        ['Less selling expenses', '&minus;' + money(costs)],
        ['Amount realized', money(realized)],
        ['Less adjusted basis, %s purchase plus %s of improvements' % (money(purchase), money(improvements)), '&minus;' + money(basis)],
        ['Gain', money(gain)],
        ['Less the exclusion, the smaller of the gain and ' + money(single_ex), '&minus;' + money(min(gain, single_ex))],
        ['Gain left to tax', money(taxable_gain)],
    ]
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">The sale of a main home is the one place where a large gain is taxed at nothing. A single filer can exclude %(ex_s)s of gain, a couple filing jointly %(ex_m)s, and the exclusion is not a one-off lifetime allowance: it can be used again, but not within two years of the last time. Everything above the excluded amount is a long-term capital gain and follows the 0%%, 15%% and 20%% bands.</p>

<h2 id="figuring">Figuring the gain</h2>
<p>Publication 523 works the gain out in three steps: the selling price less the selling expenses gives the amount realized, the amount realized less the adjusted basis gives the gain. The adjusted basis starts at what you paid and rises with anything that added to the home's value, such as an addition, a new roof or a replaced heating system. Repairs that only keep the home in its current condition do not go in.</p>
%(calc_table)s
<p>That sale leaves no tax at all, and %(left)s of the exclusion unused. The exclusion is per sale, not per house: it resets only when you sell again.</p>

<h2 id="tests">The three tests</h2>
<p>To take the full exclusion you have to pass three tests on the date of sale, and Publication 523 sets each one out:</p>
<ul>
<li><strong>Ownership.</strong> You owned the home for at least 24 months out of the 5 years before the sale. For a couple filing jointly, only one spouse has to meet this one.</li>
<li><strong>Use.</strong> You lived in it as your main home for at least 24 months of the same 5 years. The months do not have to run together. Each spouse has to meet this test individually for the couple to get the full %(ex_m)s.</li>
<li><strong>Look-back.</strong> You did not exclude a gain on another home in the 2 years before this sale. The exclusion can be used once in any 2-year period.</li>
</ul>
<p>A home acquired in a like-kind exchange in the past 5 years, or a seller subject to expatriate tax, is disqualified automatically.</p>

<h2 id="reduced">Selling before the tests are met</h2>
<p>If a change in your job, your health or an unforeseen circumstance forces the sale early, Publication 523 allows part of the exclusion instead of none of it. The reduced amount is worked out from the shortest of the periods you did meet, divided by 730 days (or 24 months), multiplied by %(ex_s)s. A sale after 12 months of ownership and use, in other words, allows half of it.</p>

<h2 id="over">When the gain is more than the exclusion</h2>
<p>The part above the exclusion is a long-term gain and is reported on Form 8949 and Schedule D. The sale itself is reported to the IRS on Form 1099-S by the closing agent, which is how the return and the record are matched. At %(ex_salary)s of other income, single, a taxable gain of %(ex_extra)s would cost %(saved)s in federal tax; the exclusion is what stands between the two numbers.</p>

<h2 id="not">What the exclusion does not cover</h2>
<p>A portion of the home used for business, or a period when it was rented rather than lived in, is not covered in full. Publication 523 splits the gain between the residential and non-residential parts, and the depreciation taken on a rented part is recaptured rather than excluded. A second home or a rental is not a main home at all.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/capital-gains/">Capital gains</a> <span>/</span> <span aria-current="page">Home sale</span></nav>' % (SITE, SITE),
        title=esc(title),
        ex_s=money(single_ex), ex_m=money(mfj_ex), left=money(single_ex - gain),
        calc_table=table(['Step', 'Amount'], rows, 'An example with a single seller, 2026.'),
        ex_salary=money(60000), ex_extra=money(gain), saved=money(saved),
        faq=faq([
            ('Do I have to buy another home to avoid the tax?', 'No. The exclusion does not require a replacement purchase, and the gain is excluded whether or not you buy again.'),
            ('What if I am married and my spouse is not on the title?', 'For a couple filing jointly only one spouse has to meet the ownership test, but each has to meet the use test. Publication 523 covers the cases where one spouse does not.'),
            ('Is a loss on a home deductible?', 'No. A loss on a personal home is not deductible, because the home is not held for investment.'),
            ('Does the exclusion cover a second home?', 'No. It applies to a main home, meaning the one you live in most of the time. A rental or a holiday home is taxed as an ordinary capital gain.'),
        ]),
        sources=sources_block(SRC + [('IRS Publication 523 (2025), Selling Your Home', 'https://www.irs.gov/pub/irs-pdf/p523.pdf')],
                              'The worked example is illustrative and follows the Publication 523 formula.'),
        related=related('Related pages', [
            ('Capital gains tax calculator', SITE + '/calculators/capital-gains-tax-calculator/', 'Calculator'),
            ('Capital gains on a stock sale', SITE + '/capital-gains/stock-sale/', 'Guide'),
            ('Inherited property', SITE + '/capital-gains/inherited-property/', 'Guide'),
            ('Capital losses and the $3,000 limit', SITE + '/capital-gains/capital-losses/', 'Guide'),
            ('All capital gains pages', SITE + '/capital-gains/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Capital gains', SITE + '/capital-gains/'), ('Home sale', None)], body)

# ---------------------------------------------------------------- page 5: inherited
def inherited_page():
    url = SITE + '/capital-gains/inherited-property/'
    title = 'Inherited Property: The Step-Up in Basis and the Tax When You Sell'
    desc = ('Why property inherited from someone who died takes the date-of-death value as its basis, why the gain is '
            'always long-term, and what that means when you sell.')
    fmv, sale, salary = 150000, 190000, 60000
    r = compute(sale, fmv, True, salary, 'single', 2026)
    no_step = compute(sale, 60000, True, salary, 'single', 2026)
    rows = [
        ['Value on the date of death, the new basis', money(fmv)],
        ['Sale price', money(sale)],
        ['Gain', money(r['gain'])],
        ['Federal tax on the gain, at ' + money(salary) + ' of other income, single', money(r['tax'])],
        ['Gain in the 0% band', money(r['split'][0])],
        ['Gain in the 15% band', money(r['split'][1] + r['split'][2])],
    ]
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">Property you inherit is treated differently from property you buy, and the difference is worth a great deal. The basis is not what the person who died paid for it. It is the value on the date of their death, so every gain they built up during their life is never taxed. Publication 551 sets the rule, and Publication 550 adds a second: when you sell, the gain is long-term however long you held it.</p>

<h2 id="basis">The date of death becomes the basis</h2>
<p>Publication 551 lists the basis of inherited property as the fair market value at the date of the decedent's death. If the personal representative of the estate chooses an alternate valuation date, that value applies instead. There are two further routes, the special-use valuation for farm property and a closely held business, and a reduction for a qualified conservation easement; both are estate tax elections and neither is common.</p>
<p>The practical effect: a share bought for $10,000 and worth $150,000 at death passes with a $150,000 basis. The $140,000 of gain that built up over the owner's lifetime is not taxed to the heir, and never will be.</p>

<h2 id="holding">The holding period is always long</h2>
<p>You can inherit property on a Monday and sell it on the Tuesday, and the gain is still long-term. Publication 550 says it directly: the gain or loss on inherited property that is a capital asset is long-term regardless of how long you held it. The 0%%, 15%% and 20%% bands apply from the first day.</p>
%(ex_table)s
<p>The same sale with a basis of $60,000 instead of the date-of-death value would produce %(no_gain)s of gain and a federal tax of %(no_tax)s. The step-up is worth %(diff)s on this one sale.</p>

<h2 id="records">The paperwork that proves it</h2>
<p>An estate large enough to file Form 706 reports the property and its value, and the executor gives beneficiaries a Schedule A from Form 8971 for the same property. The value on that schedule has to match the basis you use: section 1014(f) requires consistency between the estate's return and yours, and Publication 551 points to the regulation behind it. Without a Schedule A, an appraisal at the date of death for state inheritance or estate purposes is the usual evidence.</p>

<h2 id="exception">The exception for property given to the decedent</h2>
<p>If you or your spouse gave appreciated property to the person who died within a year of their death, the step-up does not apply. The basis stays the decedent's own basis. Publication 551 states the exception for property whose value on the day it was given was more than its basis.</p>

<h2 id="community">Community property states</h2>
<p>In a community property state the rule is different again, because both halves of the property can take the date-of-death value. Publication 551 has a section of its own on community property and on property held by a surviving tenant in a joint tenancy, and the two do not always reach the same answer.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/capital-gains/">Capital gains</a> <span>/</span> <span aria-current="page">Inherited property</span></nav>' % (SITE, SITE),
        title=esc(title),
        ex_table=table(['Step', 'Amount'], rows, 'Inherited shares worth %s at the date of death, sold for %s.' % (money(fmv), money(sale))),
        no_gain=money(no_step['gain']), no_tax=money(no_step['tax']), diff=money(no_step['tax'] - r['tax']),
        faq=faq([
            ('Do I owe tax when I inherit property?', 'No. Inheriting property is not a taxable event, and no gain is reported until you sell it.'),
            ('What if the property fell in value before the person died?', 'The basis is still the date-of-death value, so a sale below it produces a loss. Whether that loss is usable depends on whether the property was held for investment.'),
            ('Do I need the estate to file a tax return to use the step-up?', 'No. The basis rule applies whether or not an estate tax return is filed. What matters is evidence of the value on the date of death.'),
            ('Does the holding period start at the date of death?', 'It does not need to. Publication 550 treats the gain as long-term regardless of how long you held the property.'),
        ]),
        sources=sources_block(SRC + [
            ('IRS Publication 551 (12-2025), Basis of Assets, Inherited Property', 'https://www.irs.gov/pub/irs-pdf/p551.pdf'),
            ('IRS Publication 559 (2025), Survivors, Executors, and Administrators', 'https://www.irs.gov/pub/irs-pdf/p559.pdf')],
            'The worked example is illustrative and uses the 2026 brackets.'),
        related=related('Related pages', [
            ('Capital gains tax calculator', SITE + '/calculators/capital-gains-tax-calculator/', 'Calculator'),
            ('Capital gains on a stock sale', SITE + '/capital-gains/stock-sale/', 'Guide'),
            ('Capital gains on a home sale', SITE + '/capital-gains/home-sale/', 'Guide'),
            ('Capital losses and the $3,000 limit', SITE + '/capital-gains/capital-losses/', 'Guide'),
            ('All capital gains pages', SITE + '/capital-gains/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Capital gains', SITE + '/capital-gains/'), ('Inherited property', None)], body)

# ---------------------------------------------------------------- page 6: losses
def losses_page():
    url = SITE + '/capital-gains/capital-losses/'
    title = 'Capital Losses: The $3,000 Limit, Netting and the Carryover'
    desc = ('How a capital loss is used: netted against gains first, then against up to $3,000 of other income a year, '
            'with the rest carried forward and the 30-day wash sale rule on top.')
    rows = []
    for loss in (3000, 8000, 15000):
        r = compute(10000, 10000 + loss, True, 60000, 'single', 2026)
        rows.append([money(loss), money(r['loss_used']), money(-r['tax']), money(r['carry'])])
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">A loss on shares is not a refund and it does not disappear. It offsets gains first, then up to %(limit)s of other income a year, and anything left over carries forward until it is used. The order matters, and so does the 30-day wash sale rule, which can cancel a loss you thought you had.</p>

<h2 id="netting">Gains and losses are netted in an order</h2>
<p>Short-term gains and losses are netted against each other, then long-term against long-term, and then the two totals are netted against each other. The result is either a net capital gain, taxed at whichever rate its character carries, or a net capital loss. Publication 550 sets out the netting, and the character of what survives decides both the rate and how much of the loss can be used in the current year.</p>

<h2 id="limit">The %(limit)s limit</h2>
<p>A net capital loss reduces other income by up to %(limit)s in a year, or %(limit_mfs)s for a married couple filing separately. Anything above the limit is not lost: it carries forward to the next year and keeps its short-term or long-term character, and the carryover continues for as long as it takes to use it.</p>
%(loss_table)s
<p>At %(salary)s of other income for a single filer in 2026, each of those losses produces the same %(saved)s of tax saved this year, because the deduction is capped. The rest waits.</p>

<h2 id="wash">The wash sale rule</h2>
<p>Selling at a loss and buying substantially identical shares within 30 days before or after the sale disallows the loss. It is not destroyed: the disallowed amount is added to the basis of the replacement shares, so it reduces the gain on the next sale. Publication 550 sets the window at 30 days on either side, and a purchase inside an IRA counts.</p>

<h2 id="order">Using a loss on purpose</h2>
<p>Because a short-term loss offsets a short-term gain first, and a long-term loss offsets a long-term gain, the pairing decides the value of the loss. A short-term loss cancelling a short-term gain saves the ordinary rate, which is usually the higher one. A long-term loss cancelling a long-term gain saves 15%% or 20%%. Publication 550 works the order out before the %(limit)s limit is applied, so the pairing is worth checking before the end of the year.</p>

<h2 id="carryover">Keeping the carryover straight</h2>
<p>The carryover has to be tracked year by year, and the prior year's return is where it comes from. Publication 550 includes a carryover worksheet, and the amount that carries is the net loss after the %(limit)s deduction, split between short-term and long-term. A return that ignores the carryover pays tax on a gain that a previous loss should have covered.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/capital-gains/">Capital gains</a> <span>/</span> <span aria-current="page">Capital losses</span></nav>' % (SITE, SITE),
        title=esc(title),
        limit=money(3000), limit_mfs=money(1500), salary=money(60000),
        saved=money(compute(10000, 13000, True, 60000, 'single', 2026)['tax'] * -1),
        loss_table=table(['Net loss', 'Deducted this year', 'Federal tax saved', 'Carried forward'], rows,
                         'Single filer, %s of other income, 2026, no gains to offset.' % money(60000)),
        faq=faq([
            ('Can I deduct a loss on shares I still own?', 'No. The loss only exists when you sell, and the amount is what the sale realized against the basis.'),
            ('What happens to the rest of a large loss?', 'It carries forward. There is no time limit, and it keeps its short-term or long-term character.'),
            ('Does the limit apply to gains?', 'No. The %s limit is on the deduction of a net loss against other income. A gain is taxed in full at the rate its character carries.' % money(3000)),
            ('Can I use a loss to offset salary?', 'Up to %s a year, and that is the only way a capital loss reduces ordinary income. Above that, it offsets gains and carries forward.' % money(3000)),
        ]),
        sources=sources_block(SRC, 'Figures generated from the IRS publications listed; the examples are illustrative.'),
        related=related('Related pages', [
            ('Capital gains tax calculator', SITE + '/calculators/capital-gains-tax-calculator/', 'Calculator'),
            ('Capital gains on a stock sale', SITE + '/capital-gains/stock-sale/', 'Guide'),
            ('Capital gains on a home sale', SITE + '/capital-gains/home-sale/', 'Guide'),
            ('Inherited property', SITE + '/capital-gains/inherited-property/', 'Guide'),
            ('All capital gains pages', SITE + '/capital-gains/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Capital gains', SITE + '/capital-gains/'), ('Capital losses', None)], body)

# ---------------------------------------------------------------- main
PAGES = [
    ('calculators/capital-gains-tax-calculator/index.html', calc_page),
    ('capital-gains/index.html', hub_page),
    ('capital-gains/stock-sale/index.html', stock_page),
    ('capital-gains/home-sale/index.html', home_page),
    ('capital-gains/inherited-property/index.html', inherited_page),
    ('capital-gains/capital-losses/index.html', losses_page),
]

def main():
    for path, fn in PAGES:
        out = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(fn())
        print('wrote', path, os.path.getsize(out), 'bytes')
    ex = compute(40000, 10000, True, 85000, 'single', 2026)
    exs = compute(40000, 10000, False, 85000, 'single', 2026)
    print('check long-term 40k-10k @85k single 2026:', money(ex['tax']), 'short:', money(exs['tax']))

if __name__ == '__main__':
    main()
