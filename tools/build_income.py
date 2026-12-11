#!/usr/bin/env python3
"""Builds the income family: percentile calculator, hub and two data pages.

Anchors only: every percentile comes from the published quintile upper limits in
B19080 (20th, 40th, 60th, 80th, 95th) and is interpolated between them. Nothing
is typed, and nothing above the 95th percentile is claimed, because the top
boundary is top-coded in the source.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pb_shell import ROOT, SITE, shell, table, faq, related, sources_block, money, pct, slug, esc, T

D = json.load(open(os.path.join(ROOT, 'assets/income.json')))
US = D['us']
ST = D['states']
ORDER = sorted(ST, key=lambda c: -ST[c]['median'])
ACS = D['url']
SRC = [
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B19080, household income quintile upper limits', ACS + 'acsdt5y2024-b19080.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B19001, household income in 16 brackets', ACS + 'acsdt5y2024-b19001.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B19049, median household income by age of householder', ACS + 'acsdt5y2024-b19049.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B19025, aggregate household income', ACS + 'acsdt5y2024-b19025.dat'),
    ('U.S. Census Bureau, American Community Survey 2020-2024 five-year estimates, table B19301, per capita income', ACS + 'acsdt5y2024-b19301.dat'),
]
QS = [0.2, 0.4, 0.6, 0.8, 0.95]


def anchors(d):
    return [[0.0, 0.0]] + [[d['quintiles'][i], QS[i]] for i in range(5)]


def percentile(d, income):
    a = anchors(d)
    if income <= 0:
        return 0.0
    for i in range(1, len(a)):
        x0, y0 = a[i - 1]
        x1, y1 = a[i]
        if income <= x1:
            return y0 + (y1 - y0) * (income - x0) / (x1 - x0)
    return None  # above the top published boundary


def pct_text(p):
    if p is None:
        return 'above the 95th'
    if p >= 0.995:
        return 'the 95th or above'
    n = int(round(p * 100))
    if n < 1:
        return 'below the 1st'
    suffix = 'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return 'the %d%s' % (n, suffix)


def js_data():
    return json.dumps({'us': anchors(US), 'st': {c: anchors(ST[c]) for c in ST},
                       'names': {c: ST[c]['name'] for c in ST},
                       'med': dict({'US': US['median']}, **{c: ST[c]['median'] for c in ST})}, separators=(',', ':'))


def age_table():
    rows = []
    for c in sorted(ST, key=lambda c: ST[c]['name']):
        a = ST[c]['byAge']
        rows.append([ST[c]['name'], money(a['under25']), money(a['25to44']), money(a['45to64']), money(a['65plus'])])
    return table(['State', 'Under 25', '25 to 44', '45 to 64', '65 and over'], rows,
                 'Median household income by age of householder, American Community Survey 2020-2024 five-year estimates, table B19049.')


def state_table():
    rows = []
    for c in ORDER:
        s = ST[c]
        rows.append([s['name'], money(s['median']), money(s['mean']), money(s['perCapita']), money(s['quintiles'][3])])
    return table(['State', 'Median household income', 'Mean household income', 'Per capita income', '80th percentile boundary'], rows,
                 'All figures from the American Community Survey 2020-2024 five-year estimates. Sorted from the highest median household income.')


# ---------------------------------------------------------------- calculator
def calc_page():
    url = SITE + '/calculators/income-percentile-calculator/'
    title = 'Income Percentile Calculator: Where a Household Income Ranks'
    desc = ('See where a household income sits in the national distribution and inside a state, using the Census '
            'Bureau published quintile boundaries for 2020-2024.')
    rows = [[('20th' if i == 0 else ['20th', '40th', '60th', '80th', '95th'][i]), money(US['quintiles'][i])] for i in range(5)]
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">A percentile is a position, not a grade. It says what share of households earn less than this one, in the country or in a single state, and it moves with both the income and the place. The anchors behind this calculator are the Census Bureau's own published cut points, not an estimate fitted to a curve.</p>

<div class="calc" id="ip-calc">
  <div class="calc-grid">
    <div>
      <label for="c-income">Household income, a year</label>
      <input id="c-income" type="number" inputmode="decimal" min="0" step="1000">
      <span class="calc-hint">Before tax, all earners in the household added together</span>
    </div>
    <div>
      <label for="c-state">Compare inside</label>
      <select id="c-state">
        <option value="US" selected>United States</option>
        %(options)s
      </select>
    </div>
  </div>
  <div class="calc-actions">
    <button type="button" id="c-go" class="calc-go">Find the percentile</button>
    <span class="calc-hint">Press Calculate to see the result.</span>
  </div>
  <div id="c-out" hidden>
    <div class="calc-hero"><small>This income is at about</small><span class="calc-big" id="o-main">&mdash;</span></div>
    <div class="calc-out" style="margin-top:12px">
      <div class="calc-row"><span>Inside the place you picked</span><b id="o-place">&mdash;</b></div>
      <div class="calc-row"><span>In the United States</span><b id="o-us">&mdash;</b></div>
      <div class="calc-row"><span>Median household income there</span><b id="o-median">&mdash;</b></div>
      <div class="calc-row"><span>Income needed for the 80th percentile there</span><b id="o-p80">&mdash;</b></div>
      <div class="calc-row"><span>Income needed for the 95th percentile there</span><b id="o-p95">&mdash;</b></div>
    </div>
    <p class="calc-hint" id="o-note">&mdash;</p>
  </div>
</div>

<h2 id="anchors">The cut points it reads from</h2>
<p>The Census Bureau publishes the income at the top of each fifth of households, and one more at the 95th percentile. Those five figures, from table B19080 of the American Community Survey, are the anchors: the calculator places the income between two of them and reports the position in between. The national cut points are below.</p>
%(anchors)s
<p>Between the anchors the position is interpolated in a straight line, which is an approximation. At the anchors themselves it is exact, and above the 95th percentile boundary the calculator says so rather than inventing a number, because that boundary is published as a top-coded figure.</p>

<h2 id="place">Why the state matters</h2>
<p>The same income is a different position in a different state, and the gap is wide. %(hi_name)s has the highest median household income at %(hi_median)s and %(lo_name)s the lowest at %(lo_median)s. A household at %(mid_income)s sits near the middle nationally, higher than that in %(lo_name)s and lower than that in %(hi_name)s.</p>

<h2 id="what">What the percentile does not say</h2>
<p>It is a household measure, not an individual one: two earners in one home count together, and a single earner living alone is compared against both. It is before tax and before any adjustment for household size, so a household of one and a household of five at the same income are treated the same. And it is a five-year average, the 2020-2024 estimates, so it describes the period rather than this month.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/calculators/">Calculators</a> <span>/</span> <a href="%s/calculators/salary/">Salary &amp; net pay</a> <span>/</span> <span aria-current="page">Income percentile calculator</span></nav>' % (SITE, SITE, SITE),
        title=esc(title),
        options=''.join('<option value="%s">%s</option>' % (c, ST[c]['name']) for c in sorted(ST, key=lambda c: ST[c]['name'])),
        anchors=table(['Percentile', 'Household income at or below'], rows,
                      'United States, all households, American Community Survey 2020-2024 five-year estimates, table B19080.'),
        hi_name=ST[ORDER[0]]['name'], hi_median=money(ST[ORDER[0]]['median']),
        lo_name=ST[ORDER[-1]]['name'], lo_median=money(ST[ORDER[-1]]['median']),
        mid_income=money(US['median']),
        faq=faq([
            ('Is this individual or household income?', 'Household. Every earner in the home is added together, which is the unit the Census Bureau uses for these tables.'),
            ('Why does the percentile stop at 95?', 'Because the top boundary is published as a top-coded figure, at %s nationally. Above it the source does not support a finer position, so the calculator reports the 95th or above rather than guessing.' % money(US['quintiles'][4])),
            ('Is the income before or after tax?', 'Before tax. These are money income figures, so federal and state tax, and any credits, are not deducted.'),
            ('Which income counts?', 'Wages, salary, self-employment income, interest, dividends, rent and the cash benefits the survey counts. Capital gains are not part of the money income definition used here.'),
        ]),
        sources=sources_block(SRC, 'Percentiles are read from the published B19080 boundaries and interpolated between them.'),
        related=related('Income pages', [
            ('Median household income by age', SITE + '/income/percentile-by-age/', 'Data'),
            ('Average and median income by state', SITE + '/income/average-income-by-state/', 'Data'),
            ('All income pages', SITE + '/income/', 'Hub'),
        ]))
    script = '''<script>var PB_IP=__DATA__;
(function(){
  var go=document.getElementById('c-go'); if(!go) return;
  function m(n){return '$'+Math.round(n).toLocaleString('en-US');}
  function pctOf(a,x){
    if(x<=0) return 0;
    for(var i=1;i<a.length;i++){ if(x<=a[i][0]){ var y0=a[i-1][1], y1=a[i][1]; return y0+(y1-y0)*(x-a[i-1][0])/(a[i][0]-a[i-1][0]); } }
    return null;
  }
  function word(p){
    if(p===null) return 'above the 95th';
    var n=Math.round(p*100);
    if(n<1) return 'below the 1st';
    var s=(n%100>=11&&n%100<=13)?'th':({1:'st',2:'nd',3:'rd'}[n%10]||'th');
    return 'the '+n+s;
  }
  go.addEventListener('click',function(){
    var x=parseFloat(document.getElementById('c-income').value), k=document.getElementById('c-state').value;
    if(isNaN(x)) return;
    var a=(k==='US')?PB_IP.us:PB_IP.st[k], ua=PB_IP.us;
    var p=pctOf(a,x), pu=pctOf(ua,x), out=document.getElementById('c-out');
    out.hidden=false;
    document.getElementById('o-main').textContent=word(p)+' percentile';
    document.getElementById('o-place').textContent=(k==='US')?'United States':PB_IP.names[k];
    document.getElementById('o-us').textContent=word(pu);
    document.getElementById('o-median').textContent=m(PB_IP.med[k]);
    document.getElementById('o-p80').textContent=m(a[4][0]);
    document.getElementById('o-p95').textContent=m(a[5][0]);
    document.getElementById('o-note').textContent='Between the published cut points the position is interpolated; at the cut points it is exact. Above the 95th percentile boundary the source is top-coded.';
  });
})();
</script>'''.replace('__DATA__', js_data())
    return shell(title, desc, url, [('Home', SITE + '/'), ('Calculators', SITE + '/calculators/'),
                                    ('Salary & net pay', SITE + '/calculators/salary/'), ('Income percentile calculator', None)], body + script)


def hub_page():
    url = SITE + '/income/'
    title = 'Household Income in the United States: Percentiles, Medians and Averages'
    desc = ('What American households earn, by percentile, by state and by age of householder, from the Census '
            'Bureau American Community Survey 2020-2024.')
    rows = [['Median household income', money(US['median'])],
            ['Mean household income', money(US['mean'])],
            ['Per capita income', money(US['perCapita'])],
            ['20th percentile boundary', money(US['quintiles'][0])],
            ['40th percentile boundary', money(US['quintiles'][1])],
            ['60th percentile boundary', money(US['quintiles'][2])],
            ['80th percentile boundary', money(US['quintiles'][3])],
            ['95th percentile boundary', money(US['quintiles'][4])]]
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">The median household in the United States earned %(median)s in the 2020-2024 estimates, and the mean was %(mean)s. The gap between those two numbers is the shape of the distribution: a small number of very high incomes pull the average above the middle. This page is the map, and the calculator turns any income into a position.</p>

<h2 id="national">The national picture</h2>
%(national)s
<p>Median and mean answer different questions. The median is the middle household: half earn less, half earn more, and it is barely moved by the extremes. The mean is the total divided by the number of households, so it rises with every very large income and sits %(gap)s above the median here.</p>

<h2 id="percentiles">Percentiles</h2>
<p>The Census Bureau publishes the income at the top of each fifth of households, plus the 95th percentile. Those boundaries are what the <a href="%(calc)s">income percentile calculator</a> uses: it places an income between two published cut points rather than assuming a distribution shape.</p>

<h2 id="state">By state</h2>
<p>Median household income runs from %(lo_median)s in %(lo_name)s to %(hi_median)s in %(hi_name)s. The <a href="%(states)s">state table</a> lists every state with its median, mean, per capita income and 80th percentile boundary.</p>

<h2 id="age">By age</h2>
<p>Income rises with age through the working years and falls after retirement. Nationally the median household headed by someone under 25 is %(u25)s, by someone 25 to 44 it is %(a25)s, by someone 45 to 64 it is %(a45)s, and by someone 65 or over it is %(a65)s. The <a href="%(age)s">age table</a> breaks that down by state.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <span aria-current="page">Income</span></nav>' % SITE,
        title=esc(title), median=money(US['median']), mean=money(US['mean']),
        gap=money(US['mean'] - US['median']), national=table(['Figure', 'Amount'], rows, 'United States, all households, American Community Survey 2020-2024 five-year estimates.'),
        calc=SITE + '/calculators/income-percentile-calculator/',
        states=SITE + '/income/average-income-by-state/', age=SITE + '/income/percentile-by-age/',
        lo_median=money(ST[ORDER[-1]]['median']), lo_name=ST[ORDER[-1]]['name'],
        hi_median=money(ST[ORDER[0]]['median']), hi_name=ST[ORDER[0]]['name'],
        u25=money(US['byAge']['under25']), a25=money(US['byAge']['25to44']),
        a45=money(US['byAge']['45to64']), a65=money(US['byAge']['65plus']),
        faq=faq([
            ('Is this household or individual income?', 'Household, unless the page says per capita. Every earner in the home counts together, which is why household figures run well above what one person earns.'),
            ('Why is the mean higher than the median?', 'Because income is concentrated. The top few percent earn far more than the middle, and the mean includes them while the median only counts how many households are on each side.'),
            ('Does this include capital gains?', 'No. The Census money income definition covers wages, self-employment, interest, dividends, rent and counted cash benefits, but not capital gains.'),
            ('Why 2020-2024 and not this year?', 'The five-year estimates are the smallest geography for which these tables are published with usable precision. They describe the period as a whole, not a single month.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the American Community Survey tables listed.'),
        related=related('Income pages', [
            ('Income percentile calculator', SITE + '/calculators/income-percentile-calculator/', 'Calculator'),
            ('Average and median income by state', SITE + '/income/average-income-by-state/', 'Data'),
            ('Median household income by age', SITE + '/income/percentile-by-age/', 'Data'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Income', None)], body)


def states_page():
    url = SITE + '/income/average-income-by-state/'
    title = 'Average and Median Household Income by State'
    desc = ('Median, mean and per capita income for every state, with the 80th percentile boundary, from the Census '
            'Bureau American Community Survey 2020-2024.')
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">Median household income runs from %(lo_median)s in %(lo_name)s to %(hi_median)s in %(hi_name)s in the 2020-2024 estimates, and the national median is %(median)s. The mean sits above the median in every state, because a small number of very large incomes pull it up.</p>
%(state_table)s

<h2 id="read">Median, mean and per capita</h2>
<p>Three numbers, three different questions. The median is the middle household, so it describes what a typical household earns. The mean divides all household income by all households, so it rises with the top of the distribution. Per capita divides income by every person, including children, so it is much lower than either and is the right figure for comparing places with different household sizes.</p>
<p>A state can rank high on one and lower on another. A state with many single-earner households can have a high median and a modest mean, and a state with large households can have a high mean and a lower per capita figure. The table gives all three so the ranking can be read rather than assumed.</p>

<h2 id="percentile">Where a given income lands</h2>
<p>The 80th percentile boundary in the last column is the income above which a household is in the top fifth of that state. The <a href="%(calc)s">income percentile calculator</a> places any income against the full set of published boundaries, nationally or inside one state.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/income/">Income</a> <span>/</span> <span aria-current="page">Income by state</span></nav>' % (SITE, SITE),
        title=esc(title),
        lo_median=money(ST[ORDER[-1]]['median']), lo_name=ST[ORDER[-1]]['name'],
        hi_median=money(ST[ORDER[0]]['median']), hi_name=ST[ORDER[0]]['name'], median=money(US['median']),
        state_table=state_table(), calc=SITE + '/calculators/income-percentile-calculator/',
        faq=faq([
            ('Which state has the highest median income?', '%s, at %s, against %s in %s at the other end.' % (ST[ORDER[0]]['name'], money(ST[ORDER[0]]['median']), money(ST[ORDER[-1]]['median']), ST[ORDER[-1]]['name'])),
            ('Why is the mean so much higher than the median?', 'Income is concentrated at the top. In the national figures the mean is %s above the median, and the gap is wider in states with more very high earners.' % money(US['mean'] - US['median'])),
            ('Does a high median income mean a better standard of living?', 'Not by itself. Housing costs, tax and the number of earners per household differ, which is why a median income buys less in some high-income states than in low-income ones.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the American Community Survey tables listed.'),
        related=related('Income pages', [
            ('Income percentile calculator', SITE + '/calculators/income-percentile-calculator/', 'Calculator'),
            ('Median household income by age', SITE + '/income/percentile-by-age/', 'Data'),
            ('All income pages', SITE + '/income/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Income', SITE + '/income/'), ('Income by state', None)], body)


def age_page():
    url = SITE + '/income/percentile-by-age/'
    title = 'Median Household Income by Age of Householder, Every State'
    desc = ('Median household income for under 25, 25 to 44, 45 to 64 and 65 and over, for the United States and '
            'every state, from the Census Bureau American Community Survey 2020-2024.')
    a = US['byAge']
    rows = [['Under 25', money(a['under25'])], ['25 to 44', money(a['25to44'])],
            ['45 to 64', money(a['45to64'])], ['65 and over', money(a['65plus'])]]
    body = T('''
<section class="page">
  <div class="wrap">
    %(nav)s
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <h1>%(title)s</h1>
    <div class="body">
<p class="lede">Income climbs through the working years and falls once the household stops earning a wage. Nationally the median household headed by someone under 25 earns %(u25)s, one headed by someone 25 to 44 earns %(a25)s, 45 to 64 earns %(a45)s, and 65 or over %(a65)s. The table below gives the same four figures for every state.</p>

<h2 id="national">The national shape</h2>
%(national)s
<p>The peak is the 45 to 64 group, and the drop after 65 is not a fall in pay for the same person: it is what happens to a household when a wage is replaced by Social Security and a pension. Comparing one age group across states is the fairer comparison than comparing the state medians as a whole.</p>

<h2 id="states">Every state, by age of householder</h2>
%(age_table)s

<h2 id="read">How to use it</h2>
<p>Age of householder is not age of earner, so a household headed by a 50-year-old can include a 25-year-old earning the larger salary. The figures describe the household, and the median inside each age band is the middle of that band rather than a typical career path. For a position rather than a median, the <a href="%(calc)s">income percentile calculator</a> places any income against the published boundaries.</p>

%(faq)s
%(sources)s
%(related)s
    </div>
  </div>
</section>
''') % dict(
        nav='<nav class="crumbs" aria-label="Breadcrumb"><a href="%s/">Home</a> <span>/</span> <a href="%s/income/">Income</a> <span>/</span> <span aria-current="page">Income by age</span></nav>' % (SITE, SITE),
        title=esc(title), u25=money(a['under25']), a25=money(a['25to44']), a45=money(a['45to64']), a65=money(a['65plus']),
        national=table(['Age of householder', 'Median household income'], rows, 'United States, American Community Survey 2020-2024 five-year estimates, table B19049.'),
        age_table=age_table(), calc=SITE + '/calculators/income-percentile-calculator/',
        faq=faq([
            ('Why does income drop after 65?', 'Because the household usually stops receiving wages. Social Security, pensions and savings replace part of the pay, and the survey counts only the income it defines, so the median falls even where the household is comfortable.'),
            ('Which age group earns the most?', 'The 45 to 64 group, nationally and in most states: %s at the national median.' % money(a['45to64'])),
            ('Is this the age of the person earning the most?', 'No. It is the age of the householder, the person the survey records as the head of the household.'),
        ]),
        sources=sources_block(SRC, 'Every figure on this page is computed from the American Community Survey tables listed.'),
        related=related('Income pages', [
            ('Income percentile calculator', SITE + '/calculators/income-percentile-calculator/', 'Calculator'),
            ('Average and median income by state', SITE + '/income/average-income-by-state/', 'Data'),
            ('All income pages', SITE + '/income/', 'Hub'),
        ]))
    return shell(title, desc, url, [('Home', SITE + '/'), ('Income', SITE + '/income/'), ('Income by age', None)], body)


def main():
    pages = [('calculators/income-percentile-calculator/index.html', calc_page()),
             ('income/index.html', hub_page()),
             ('income/average-income-by-state/index.html', states_page()),
             ('income/percentile-by-age/index.html', age_page())]
    for path, html in pages:
        out = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write(html)
    print('wrote', len(pages), 'pages')
    print('US median', money(US['median']), 'p80', money(US['quintiles'][3]),
          '| 80k national percentile', pct_text(percentile(US, 80000)),
          '| 80k in MS', pct_text(percentile(ST['28'], 80000)),
          '| 80k in NJ', pct_text(percentile(ST['34'], 80000)))


if __name__ == '__main__':
    main()
