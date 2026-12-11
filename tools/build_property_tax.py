#!/usr/bin/env python3
"""Builds the property tax family: calculator, hub and 51 state pages.

Every figure comes from assets/property-tax.json, which tools/make_property_tax_data.py
builds out of the ACS 2020-2024 five-year summary files (B25077 median value,
B25103 median real estate taxes paid). The effective rate is the ratio of those
two medians from the same release, computed here, and every dollar figure on the
pages is computed from it by this file.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pb_shell import ROOT, SITE, shell, table, faq, related, sources_block, money, pct, slug, esc, T

DATA = json.load(open(os.path.join(ROOT, 'assets/property-tax.json')))
ST = DATA['states']
ORDER = sorted(ST, key=lambda c: -ST[c]['rate'])
RANK = {c: i + 1 for i, c in enumerate(ORDER)}
US = DATA['us']
ACS = DATA['url']
SRC = [
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B25077, median value of owner-occupied housing units', ACS + 'acsdt5y2024-b25077.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B25103, median real estate taxes paid, owner-occupied housing units', ACS + 'acsdt5y2024-b25103.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B25003, tenure (owner-occupied share)', ACS + 'acsdt5y2024-b25003.dat'),
    ('U.S. Census Bureau, American Community Survey summary file documentation and table shells', 'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/'),
]


def js_states():
    return json.dumps({c: {'n': ST[c]['name'], 'r': round(ST[c]['rate'], 6), 't': ST[c]['tax'],
                           'k': '#%d of 51' % RANK[c]} for c in ST}, separators=(',', ':'))


def all_states_table(link=True):
    rows = []
    for c in ORDER:
        s = ST[c]
        name = '<a href="%s/property-tax/%s/">%s</a>' % (SITE, slug(s['name']), s['name']) if link else s['name']
        rows.append([name, pct(s['rate']), money(s['tax']), money(s['value']), '#%d' % RANK[c]])
    return table(['State', 'Effective rate', 'Median annual tax', 'Median home value', 'Rank of 51'], rows,
                 'Effective rate is the median annual tax divided by the median home value, both from the same '
                 'ACS 2020-2024 five-year release. Sorted from the highest rate to the lowest.')


# ---------------------------------------------------------------- calculator page
def calc_page():
    url = SITE + '/calculators/property-tax-calculator/'
    title = 'Property Tax Calculator: What a Home Costs You a Year, by State'
    desc = ('Estimate the yearly property tax on a home from the statewide average rate, with the median bill and '
            'median home value for all 51 states, from the Census Bureau American Community Survey.')
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">A property tax bill is set locally: the county assesses the home, the school district and the city set their own rates, and the bill is the sum. What a state gives you is the shape of it. Put in a home value and a state and this calculator applies that state's average effective rate, the median tax paid divided by the median home value, and shows what the bill comes to a month.</p>

<div class="calc" id="pt-calc">
  <div class="calc-grid">
    <div>
      <label for="c-value">Home value</label>
      <input id="c-value" type="number" inputmode="decimal" min="0" step="1000">
      <span class="calc-hint">Market value, not the assessed value on the notice</span>
    </div>
    <div>
      <label for="c-state">State</label>
      <select id="c-state">%(options)s</select>
    </div>
  </div>
  <div class="calc-actions">
    <button type="button" id="c-go" class="calc-go">Calculate the yearly tax</button>
    <span class="calc-hint">Press Calculate to see the result.</span>
  </div>
  <div id="c-out" hidden>
    <div class="calc-hero"><small>Property tax a year at this state's average rate</small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" style="margin-top:12px">
      <div class="calc-row"><span>A month</span><b id="o-month">&mdash;</b></div>
      <div class="calc-row"><span>Effective rate used</span><b id="o-rate">&mdash;</b></div>
      <div class="calc-row"><span>Median bill in this state</span><b id="o-median">&mdash;</b></div>
      <div class="calc-row"><span>Difference from the state median</span><b id="o-diff">&mdash;</b></div>
      <div class="calc-row"><span>Rank of this state by effective rate</span><b id="o-rank">&mdash;</b></div>
    </div>
    <p class="calc-hint" id="o-note">&mdash;</p>
  </div>
</div>

<h2 id="how">How a property tax bill is actually set</h2>
<p>Three things decide the bill, and only the last one is a rate you can look up. The assessor puts a value on the property. In some states that value is a fixed share of the market value, an assessment ratio, and the result is the assessed value. The taxing districts then apply their rates, usually quoted in mills, where one mill is one dollar of tax per thousand dollars of taxable value. The bill is the taxable value multiplied by the total millage, and exemptions come off before the multiplication rather than after.</p>
<p>That is why a statewide average cannot be a quote. Two homes on the same street can sit in different school districts, and two counties in the same state can differ by a factor of two. The number this calculator uses is a starting point for a budget, and the county's own rate card is the number that gets billed.</p>

<h2 id="numbers">The numbers behind it</h2>
<p>The effective rate is not published anywhere as a rate. It is worked out: the median annual real estate tax paid in a state, divided by the median value of an owner-occupied home in that state. Both come from the same release of the American Community Survey, the 2020-2024 five-year estimates, tables B25103 and B25077, so the two halves of the division describe the same set of homes at the same time.</p>
<p>Nationally the median owner-occupied home is valued at %(us_value)s and carries a median tax of %(us_tax)s a year, which is an effective rate of %(us_rate)s. The spread between states is wide: %(hi_name)s is highest at %(hi_rate)s and %(lo_name)s lowest at %(lo_rate)s.</p>
%(states_table)s

<h2 id="limits">What this number is not</h2>
<p>It is a ratio of medians, not a rate applied to your house. A state where expensive homes are taxed lightly and cheap homes heavily can show the same average as one where the opposite is true. New construction, a recent purchase and a long-held home in the same county can carry very different bills, because the assessment is not the market price and some states limit how fast it can rise.</p>
<p>Exemptions move the answer too. Homestead exemptions, senior and veteran provisions and agricultural classifications are set by state and county, and they reduce the taxable value before the rate is applied. A bill that looks wrong against the state average is usually explained by one of those, or by a district rate that changed.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/calculators/">Calculators</a> <span>/</span> <a href="%s/calculators/taxes/">Taxes</a> <span>/</span> <span aria-current="page">Property tax calculator</span></nav>' % (SITE, SITE, SITE),
        title=esc(title),
        options=''.join('<option value="%s">%s</option>' % (c, ST[c]['name']) for c in sorted(ST, key=lambda c: ST[c]['name'])),
        us_value=money(US['value']), us_tax=money(US['tax']), us_rate=pct(US['rate']),
        hi_name=ST[ORDER[0]]['name'], hi_rate=pct(ST[ORDER[0]]['rate']),
        lo_name=ST[ORDER[-1]]['name'], lo_rate=pct(ST[ORDER[-1]]['rate']),
        states_table=all_states_table(),
        faq=faq([
            ('Is the assessed value the same as the market value?', 'Not usually. The assessor sets a value on a cycle that can run several years, and some states apply a fixed assessment ratio to it. The taxable value after exemptions is what the rate is applied to.'),
            ('Why is my bill higher than the state average?', 'Three common reasons: your district rates are above the state average, your home is worth more than the median, or an exemption that applied last year no longer does. The county rate card and the assessment notice together explain it.'),
            ('Do I pay this monthly?', 'The bill is usually annual or semi-annual, and it is often collected through a mortgage escrow account, which spreads it over twelve payments. The monthly figure above is the annual bill divided by twelve.'),
            ('Can the bill be appealed?', 'Yes, in every state, on the assessed value rather than the rate. The deadline is set by the county and is usually short, and the strongest evidence is recent sales of comparable homes.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the two American Community Survey tables listed.'),
        related=related('Property tax by state', [
            ('Property tax by state: the full table', SITE + '/property-tax/', 'Hub'),
            ('Property tax in %s' % ST[ORDER[0]]['name'], SITE + '/property-tax/%s/' % slug(ST[ORDER[0]]['name']), 'Highest rate'),
            ('Property tax in %s' % ST[ORDER[-1]]['name'], SITE + '/property-tax/%s/' % slug(ST[ORDER[-1]]['name']), 'Lowest rate'),
            ('Property tax in California', SITE + '/property-tax/california/', 'State page'),
            ('Property tax in Texas', SITE + '/property-tax/texas/', 'State page'),
            ('Property tax in Florida', SITE + '/property-tax/florida/', 'State page'),
        ]))
    script = '''<script>var PB_PT=__DATA__;
(function(){
  var go=document.getElementById('c-go'); if(!go) return;
  function m(n){return '$'+Math.round(n).toLocaleString('en-US');}
  go.addEventListener('click',function(){
    var v=parseFloat(document.getElementById('c-value').value), c=document.getElementById('c-state').value;
    if(isNaN(v)||!PB_PT[c]) return;
    var s=PB_PT[c], annual=v*s.r, out=document.getElementById('c-out');
    out.hidden=false;
    document.getElementById('o-main').textContent=m(annual);
    document.getElementById('o-month').textContent=m(annual/12);
    document.getElementById('o-rate').textContent=(s.r*100).toFixed(2)+'%';
    document.getElementById('o-median').textContent=m(s.t);
    var d=annual-s.t;
    document.getElementById('o-diff').textContent=(d<0?'\\u2212':'+')+m(Math.abs(d));
    document.getElementById('o-rank').textContent=s.k;
    document.getElementById('o-note').textContent='A starting point, not a quote. The county assessor sets the value and the districts set the rates; the state average is the median tax divided by the median home value in '+s.n+'.';
  });
})();
</script>'''.replace('__DATA__', js_states())
    body = body.replace('<div class="calc" id="pt-calc">', '<div class="calc" id="pt-calc">')
    return shell(title, desc, url, [('Home', SITE + '/'), ('Calculators', SITE + '/calculators/'),
                                    ('Taxes', SITE + '/calculators/taxes/'), ('Property tax calculator', None)], body + script)


# ---------------------------------------------------------------- hub
def hub_page():
    url = SITE + '/property-tax/'
    title = 'Property Tax by State: Effective Rates and Median Bills'
    desc = ('Every state ranked by the property tax an owner actually pays: the effective rate, the median annual '
            'bill and the median home value, from the Census Bureau American Community Survey.')
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">Property tax is the one large tax a state does not set. Counties, cities and school districts each levy their own rate on a value an assessor decides, and the bill is the total. What can be compared across states is what owners actually pay: the median annual tax against the median home value. That ratio is the effective rate, and it is the number this page ranks.</p>

<h2 id="table">All 51, ranked by effective rate</h2>
%(states_table)s

<h2 id="read">How to read the table</h2>
<p>The effective rate is a division, not a published figure: the median annual real estate tax paid in the state, divided by the median value of an owner-occupied home there. Both come from the same American Community Survey release, the 2020-2024 five-year estimates, tables B25103 and B25077, so the two halves describe the same homes at the same time. Nationally the median home is valued at %(us_value)s with a median tax of %(us_tax)s, an effective rate of %(us_rate)s.</p>
<p>The bill and the rate do not move together. %(hi_name)s has the highest rate at %(hi_rate)s, but %(hi_tax)s on the median home there, because values in the state are close to the national median. %(lo_name)s has the lowest rate at %(lo_rate)s and still collects %(lo_tax)s on its median home, which is worth %(lo_value)s. A low rate on an expensive house can cost more than a high rate on a cheap one.</p>

<h2 id="decides">What decides your own bill</h2>
<p>Four things, and none of them is the state average. The assessor's value for the property, which may be a fraction of market value and may be capped in how fast it can rise. The total millage of the districts the property sits in, one mill being one dollar per thousand dollars of taxable value. The exemptions the owner qualifies for, taken off the taxable value before the rate is applied. And the assessment cycle, because a value set three years ago is not today's price.</p>

<h2 id="homestead">Homestead exemptions</h2>
<p>Most states offer something for an owner's main home, under names that differ: homestead exemption, homestead credit, owner-occupied reduction, or a cap on the taxable value instead of a deduction. The amounts and the eligibility rules are set by the state and, in many places, varied by county or by age and income. The state revenue department publishes the statewide rule and the county assessor applies it, so those two documents are where the exact figure for a property comes from.</p>

<h2 id="appeal">If the bill looks wrong</h2>
<p>The appeal is against the assessed value, not the rate, and the window is short. Most counties publish a notice date and a deadline measured in weeks, and the strongest evidence is recent sales of comparable homes in the same district. A successful appeal changes the value, and the rate stays as it is.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <span aria-current="page">Property tax</span></nav>' % SITE,
        title=esc(title),
        states_table=all_states_table(),
        us_value=money(US['value']), us_tax=money(US['tax']), us_rate=pct(US['rate']),
        hi_name=ST[ORDER[0]]['name'], hi_rate=pct(ST[ORDER[0]]['rate']), hi_tax=money(ST[ORDER[0]]['tax']),
        lo_name=ST[ORDER[-1]]['name'], lo_rate=pct(ST[ORDER[-1]]['rate']), lo_tax=money(ST[ORDER[-1]]['tax']),
        lo_value=money(ST[ORDER[-1]]['value']),
        faq=faq([
            ('Which state has the highest property tax?', '%s has the highest effective rate in the 2020-2024 estimates at %s, and %s the lowest at %s. Rates move slowly, but a state that changes its assessment rules or its school funding can shift several places in one reassessment cycle.' % (ST[ORDER[0]]['name'], pct(ST[ORDER[0]]['rate']), ST[ORDER[-1]]['name'], pct(ST[ORDER[-1]]['rate']))),
            ('Is property tax deductible?', 'It is an itemised deduction on the federal return, and the state and local tax deduction is capped, so many owners get nothing extra for it. The cap applies to the combined state and local tax figure.'),
            ('Does the state collect this tax?', 'No. Property tax goes to the county, the city and the school district. A state may run a credit or a relief programme, but the rate on the bill is local.'),
            ('Why does the median bill differ from my county?', 'Because counties differ from each other more than states do. The state figure is a median of the whole state, and a county with higher values or a bigger school levy will sit above it.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the two American Community Survey tables listed.'),
        related=related('Start here', [
            ('Property tax calculator', SITE + '/calculators/property-tax-calculator/', 'Calculator'),
            ('Property tax in %s' % ST[ORDER[0]]['name'], SITE + '/property-tax/%s/' % slug(ST[ORDER[0]]['name']), 'Highest rate'),
            ('Property tax in California', SITE + '/property-tax/california/', 'State page'),
            ('Property tax in Texas', SITE + '/property-tax/texas/', 'State page'),
            ('Property tax in Florida', SITE + '/property-tax/florida/', 'State page'),
            ('Property tax in New York', SITE + '/property-tax/new-york/', 'State page'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Property tax', None)], body)


# ---------------------------------------------------------------- state pages
def state_page(code):
    s = ST[code]
    label = s['name']
    name = 'the District of Columbia' if code == '11' else label
    url = SITE + '/property-tax/%s/' % slug(label)
    title = 'Property Tax in %s: %s Effective Rate and a %s Median Bill' % (name, pct(s['rate']), money(s['tax']))
    desc = ('What owners in %s pay: a median home value of %s, a median annual property tax of %s, an effective '
            'rate of %s, and what a bill looks like at other home values.' % (name, money(s['value']), money(s['tax']), pct(s['rate'])))
    vs_us = s['rate'] - US['rate']
    rows = [['Median home value', money(s['value'])],
            ['Median annual property tax', money(s['tax'])],
            ['Effective rate', pct(s['rate'])],
            ['United States, same release', pct(US['rate'])]]
    scale = []
    for v in (150000, 250000, 400000, 600000):
        scale.append([money(v), money(v * s['rate']), money(v * s['rate'] / 12)])
    near = [c for c in ORDER if c != code]
    near.sort(key=lambda c: abs(ST[c]['rate'] - s['rate']))
    near = near[:5]
    rank = RANK[code]
    rank_word = ('highest' if rank == 1 else 'lowest' if rank == 51 else '%d%s highest' % (
        rank, 'th' if 11 <= rank % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(rank % 10, 'th')))
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">The median owner-occupied home in %(name)s is valued at %(value)s and carries an annual property tax of %(tax)s. That works out to an effective rate of %(rate)s, which is the %(rank_word)s of the 51 states and the District of Columbia, against a national rate of %(us_rate)s.</p>

<h2 id="numbers">%(name)s at a glance</h2>
%(glance)s
<p>The rate is %(vs_text)s. Both halves of that ratio come from the same American Community Survey release, the 2020-2024 five-year estimates, tables B25077 and B25103, so they describe the same homes at the same moment rather than two surveys years apart.</p>

<h2 id="scale">What that rate means at other home values</h2>
<p>A bill is not a rate, it is a rate applied to a value. These are %(name)s values at the state's average effective rate, which is how a county's rate card would treat them if the district rates matched the state average.</p>
%(scale)s

<h2 id="local">Where the bill actually comes from</h2>
<p>In %(name)s, as in every state, the property tax is levied by local government: the county or city assessor sets a value, school districts and municipal districts set their own levies, and the bill adds them up. The state sets the framework and may run relief programmes, but it does not send the bill. That is why two homes in %(name)s can pay very different amounts on the same value, and why a statewide average is a starting point for a budget rather than a quote.</p>
<p>Three things move the number. The assessor's value, which is set on a cycle and in many states is a fraction of market value. The total millage of the districts the property sits in, where one mill is one dollar per thousand dollars of taxable value. And the exemptions the owner qualifies for, taken off the taxable value before the rate is applied.</p>

<h2 id="check">Checking your own bill</h2>
<p>The county's rate card lists every district levy separately, and the assessment notice states the value the rates were applied to. Comparing the two against the median above tells you whether the difference is the value, the rates, or an exemption. If the value is the problem, the appeal window is short and is measured from the notice date.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/property-tax/">Property tax</a> <span>/</span> <span aria-current="page">%s</span></nav>' % (SITE, SITE, esc(label)),
        title=esc(title), name=esc(name), value=money(s['value']), tax=money(s['tax']), rate=pct(s['rate']),
        rank_word=rank_word, us_rate=pct(US['rate']),
        glance=table(['Figure', 'Amount'], rows, '%s, American Community Survey 2020-2024 five-year estimates.' % label),
        scale=table(['Home value', 'Annual tax at %s' % pct(s['rate']), 'A month'], scale,
                    'Illustration: the state average effective rate applied to a value, not an assessment.'),
        vs_text=('above the national rate' if vs_us > 0 else 'below the national rate') + ' by ' + ('%.2f' % (abs(vs_us) * 100)) + ' percentage points',
        faq=faq([
            ('What is the property tax rate in %s?' % name,
             'There is no single rate. %s collects %s on its median home, which is an effective rate of %s against the median value, but the rate on any one bill is the sum of the local district levies applied to that property\'s assessed value.' % (name, money(s['tax']), pct(s['rate']))),
            ('Is %s a high property tax state?' % name,
             'On these estimates it ranks %d of 51 by effective rate, at %s against a national rate of %s. Whether that is high for a particular home depends on the county, the districts and the exemptions that apply.' % (rank, pct(s['rate']), pct(US['rate']))),
            ('How often is the value reassessed?', 'The cycle is set by state law and varies from annual to every several years. A long cycle means the assessed value can lag a fast-moving market in both directions.'),
            ('Can I appeal the bill?', 'You can appeal the assessed value, in every state. The deadline runs from the assessment notice, is usually measured in weeks, and recent sales of comparable homes are the evidence that matters.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the two American Community Survey tables listed.'),
        related=related('Property tax in nearby states and elsewhere', [
            ('Property tax calculator', SITE + '/calculators/property-tax-calculator/', 'Calculator'),
            ('Property tax by state', SITE + '/property-tax/', 'Hub'),
        ] + [('Property tax in %s' % ST[c]['name'], SITE + '/property-tax/%s/' % slug(ST[c]['name']), pct(ST[c]['rate'])) for c in near]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Property tax', SITE + '/property-tax/'), (label, None)], body)


def main():
    pages = [('calculators/property-tax-calculator/index.html', calc_page()),
             ('property-tax/index.html', hub_page())]
    for c in sorted(ST, key=lambda c: ST[c]['name']):
        pages.append(('property-tax/%s/index.html' % slug(ST[c]['name']), state_page(c)))
    for path, html in pages:
        out = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(html)
    print('wrote', len(pages), 'pages')
    print('NJ', pct(ST['34']['rate']), money(ST['34']['tax']), '| CA', pct(ST['06']['rate']), money(ST['06']['tax']), '| HI', pct(ST['15']['rate']))


if __name__ == '__main__':
    main()
