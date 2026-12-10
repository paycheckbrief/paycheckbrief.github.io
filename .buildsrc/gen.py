# -*- coding: utf-8 -*-
import json, re, html, os, sys, math

BASE = '/tmp/mirror/site/paycheck/illinois-paycheck-calculator/index.html'
OUT = '/tmp/mirror/site'
D = json.load(open('/tmp/build/engine.json'))
Y = D['Y']['2026']; ST = D['ST']
AM = {'single':200000,'mfj':250000,'mfs':125000,'hoh':200000}

def tax(ti, br):
    out = 0
    for row in br:
        if ti > row[0]:
            out = row[2] + (ti - row[0]) * row[1]
    return max(0.0, out)

def netcalc(gross, state, status='single', kids=0):
    ti = max(0.0, gross - Y['std'][status])
    fed = max(0.0, tax(ti, Y['b'][status]) - min(kids * Y['ctc'], tax(ti, Y['b'][status])))
    ss = min(gross, Y['ssb']) * 0.062
    med = gross * 0.0145 + max(0.0, gross - AM[status]) * 0.009
    sd = ST[state]; stax = None
    if sd:
        if sd['t'] == 'none':
            stax = 0.0
        else:
            if 'sciad' in sd:
                sc = sd['sciad'].get(status) or sd['sciad']['single']
                red = min(sc[0], int(sc[0] * (gross - sc[1]) / sc[2] / 10) * 10) if gross > sc[1] else 0
                base = max(0.0, gross - (sc[0] - red))
            elif 'stdc' in sd:
                rows = sd['stdc'].get(status) or sd['stdc']['single']
                v = rows[-1][1]
                for r in rows:
                    if gross <= r[0]:
                        v = r[1]; break
                base = max(0.0, gross - v)
            elif sd.get('std'):
                base = max(0.0, gross - sd['std'][status])
            else:
                base = gross
            ex = 0.0
            if sd.get('ex'):
                ex = sd['ex'] * (2 if status == 'mfj' else 1)
                if sd.get('exp') and gross > (sd['expj'] if status == 'mfj' else sd['exp']):
                    ex = 0.0
            base = max(0.0, base - ex)
            if sd['t'] == 'scp':
                n = 2 if status == 'mfj' else 1
                pstd = min(sd.get('pcap', 7500.0), sd.get('pr', 0.10) * gross)
                base = max(0.0, gross - sd['ex'] * n - pstd)
                stax = tax(base, sd['b'][status] if isinstance(sd['b'], dict) else sd['b'])
            elif sd['t'] == 'ct':
                gg = gross
                if gg <= 24000: ex2 = 12000.0
                elif gg >= 35000: ex2 = 0.0
                else: ex2 = max(0.0, 12000 - math.ceil((gg - 24000) / 1000.0) * 1000)
                ti2 = max(0.0, gg - ex2)
                if ti2 <= 0:
                    stax = 0.0
                else:
                    init = tax(ti2, sd['b'])
                    ab = 0.0 if gg <= 50250 else min(250.0, 25 * math.ceil((gg - 50250) / 2500.0))
                    rec = 0.0
                    for up, amt in sd['d']:
                        if gg <= up:
                            rec = float(amt); break
                    dec = 0.0
                    for lo, up, dv in sd['e']:
                        if lo < gg <= up:
                            dec = dv; break
                    stax = (init + ab + rec) * (1.0 - dec)
            elif sd['t'] == 'flat':
                stax = base * sd['r']
            else:
                br = sd['b'][status] if isinstance(sd['b'], dict) else sd['b']
                stax = tax(base, br)
            if sd.get('c'):
                stax = max(0.0, stax - sd['c'].get(status, 0))
    net = gross - fed - ss - med - (stax or 0.0)
    return dict(gross=gross, fed=fed, fica=ss + med, state=stax, net=net)

def m(n, dp=0):
    return '$' + format(round(n, dp), ',.%df' % dp)

def m2(n):
    return m(n, 2)

base = open(BASE).read()
HEAD = base[:base.find('<main id="main">')]
wi = base.find('<div class="calc" id="paycheck-calculator-widget">')
we = base.find('</script>', base.find('<script', wi)) + len('</script>')
WIDGET = base[wi:we]
TAIL = base[base.find('</main>'):]

def widget_for(abbr):
    w = WIDGET
    w = w.replace('<option value="IL" selected>', '<option value="IL">')
    w = w.replace('<option value="%s">' % abbr, '<option value="%s" selected>' % abbr, 1)
    w = re.sub(r'(<option value="%s" selected>[^<]*) \u2014 not yet' % abbr, r'\1', w)
    return w


def jsentry(abbr):
    sd = ST[abbr]
    def js(v):
        if isinstance(v, dict):
            return '{' + ','.join('%s:%s' % (k, js(x)) for k, x in v.items()) + '}'
        if isinstance(v, list):
            return '[' + ','.join(js(x) for x in v) + ']'
        if isinstance(v, bool):
            return 'true' if v else 'false'
        if v is None:
            return 'null'
        return repr(v) if isinstance(v, (int, float)) else '"%s"' % v
    return '%s:%s' % (abbr, js(sd))

BYLINE_DATE='2026-12-10'

def build(s):
    st = s['abbr']
    r60 = netcalc(60000, st)
    rows = []
    for g in (40000, 60000, 90000, 120000):
        r = netcalc(g, st)
        rows.append('<tr><td data-label="Salary">%s</td><td data-label="Federal income tax">%s</td>'
                    '<td data-label="Social Security + Medicare">%s</td><td data-label="%s tax">%s</td>'
                    '<td data-label="Take-home"><strong>%s</strong></td><td data-label="Share taken">%.1f%%</td></tr>'
                    % (m(g), m(r['fed']), m(r['fica']), s['name'], m(r['state']), m(r['net']), (1 - r['net'] / g) * 100))
    comp = []
    for code, nm in s['compare']:
        r = netcalc(60000, code)
        diff = r['net'] - r60['net']
        difftxt = '&mdash;' if code == st else ('+' if diff >= 0 else '&minus;') + m(abs(diff))
        comp.append('<tr><td>%s</td><td data-label="State tax">%s</td><td data-label="Take-home">%s</td><td data-label="Difference">%s</td></tr>' % (nm, m(r['state']), m(r['net']), difftxt))
    s = dict(s)
    comp_table = '<div class="tablewrap"><table class="statetable"><thead><tr><th>State</th><th>State tax on $60,000</th><th>Take-home</th><th>Difference from ' + s['name'] + '</th></tr></thead><tbody>' + ''.join(comp) + '</tbody></table></div>'
    s['sections'] = [(h, t, [x.replace('{{COMPARE}}', comp_table) for x in ps]) for h, t, ps in s['sections']]
    s['intro'] = [x.replace('{{COMPARE}}', comp_table) for x in s['intro']]
    s['caveat'] = s['caveat'].replace('{{COMPARE}}', comp_table)
    s['compare_rows'] = comp

    faq_html = '\n'.join('<h3>%s</h3>\n<p>%s</p>' % (q, a) for q, a in s['faqs'])
    src_html = '\n'.join('  <li>%s &mdash; <a href="%s" rel="nofollow" target="_blank">%s</a></li>' % (t, u, d) for t, u, d in s['sources'])
    toc = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in s['toc'])
    rel = ''.join('<a href="https://paycheckbrief.pages.dev/paycheck/%s/"><h3>%s</h3><p>%s</p><div class="meta">Paycheck &amp; cash flow</div></a>' % (h, t, d) for h, t, d in s['related'])
    sections = ''
    for hid, title, paras in s['sections']:
        sections += '<h2 id="%s">%s</h2>\n%s\n\n' % (hid, title, '\n'.join(paras))

    body = '''<main id="main">
<article class="article">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="https://paycheckbrief.pages.dev/">Home</a> <span>/</span> <a href="https://paycheckbrief.pages.dev/paycheck/">Paycheck &amp; cash flow</a> <span>/</span> <span aria-current="page">%(h1)s</span></nav>
<div class="ad-slot" data-ad-slot="below-header" hidden></div>
    <p class="eyebrow">Paycheck &amp; cash flow</p>
    <h1>%(h1)s</h1>
    <p class="lede">%(lede)s</p>
    <p class="sourceline">Every figure and rule on this page has a source &mdash; <a href="#sources">see Sources below</a>.</p>
    <div class="byline">
      <span>By <a href="https://paycheckbrief.pages.dev/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Updated <time datetime="2026-12-09">2026-12-09</time></span>
      <span>%(readtime)s min read</span>
    </div>
    <div class="article-grid">
    <div class="body">
%(intro)s

<h2 id="work-out-your-own-take-home-in-%(slugword)s">Work out your own take-home in %(name)s</h2>
<p>%(calcintro)s</p>
%(widget)s

%(pretable)s

<div class="tablewrap"><table class="statetable">
<thead><tr><th>Salary</th><th>Federal income tax</th><th>Social Security + Medicare</th><th>%(name)s tax</th><th>Take-home</th><th>Share taken</th></tr></thead>
<tbody>
%(rows)s
</tbody></table></div>

<p>%(note)s</p>

%(caveat)s

%(sections)s
<h2 id="frequently-asked-questions">Frequently asked questions</h2>
%(faq)s

<div class="sources">
<h2 id="sources">Sources</h2>
<ul>
%(sources)s
</ul>
</div>

<p class="reviewed">%(reviewed)s</p>
    </div>
    <aside class="rail"><p class="railtitle">In this guide</p>%(toc)s<p class="railtitle rail-sep">Share</p><p class="railnote">Copy the address bar to share this guide.</p></aside>
    </div>
  </div>
</article>
<section class="related">
  <div class="wrap">
    <h2>Keep reading</h2>
    <div class="list">%(related)s</div>
  </div>
</section>
''' % dict(h1=s['h1'], lede=s['lede'], readtime=s['readtime'], slugword=s['slugword'], name=s['name'],
           intro='\n'.join(s['intro']), calcintro=s['calcintro'], widget=widget_for(st), pretable=s['pretable'],
           rows='\n'.join(rows), note=s['note'], caveat=s['caveat'], sections=sections, faq=faq_html,
           sources=src_html, reviewed=s['reviewed'], toc=toc, related=rel)

    head = HEAD
    url = 'https://paycheckbrief.pages.dev/paycheck/%s-paycheck-calculator/' % s['slug']
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(s['title'], quote=False), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(s['meta'], quote=True), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(s['title'], quote=True), head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(s['meta'], quote=True), head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, head, count=1)
    art = {"@context": "https://schema.org", "@type": "Article", "headline": s['title'], "description": s['meta'],
           "datePublished": "2026-12-10", "dateModified": "2026-12-10",
           "author": {"@type": "Organization", "name": "Paycheck Brief", "url": "https://paycheckbrief.pages.dev/"},
           "publisher": {"@type": "Organization", "name": "Paycheck Brief", "url": "https://paycheckbrief.pages.dev/"},
           "mainEntityOfPage": {"@type": "WebPage", "@id": url}}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.pages.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Paycheck & cash flow", "item": "https://paycheckbrief.pages.dev/paycheck/"},
        {"@type": "ListItem", "position": 3, "name": s['title'], "item": url}]}
    faqld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in s['faqs']]}
    lds = re.findall(r'<script type="application/ld\+json">.*?</script>', head, flags=re.S)
    assert len(lds) == 3, len(lds)
    head = head.replace(lds[0], '<script type="application/ld+json">%s</script>' % json.dumps(art, ensure_ascii=False))
    head = head.replace(lds[1], '<script type="application/ld+json">%s</script>' % json.dumps(crumb, ensure_ascii=False))
    head = head.replace(lds[2], '<script type="application/ld+json">%s</script>' % json.dumps(faqld, ensure_ascii=False))
    head = head.replace('datetime="2026-12-09">2026-12-09', 'datetime="%s">%s' % (BYLINE_DATE, BYLINE_DATE))
    page = head + body + TAIL
    key = '"%s":{' % st
    if key not in page:
        # rebuild the widget's state table from the current engine so a page never inherits
        # a stale copy of its own state from the base page
        _need = [st] + [c for c, _ in s.get('compare', [])]
        _lit = 'var ST={' + ','.join(jsentry(a) for a in _need if a in ST) + '};'
        _i = page.find('var ST={')
        if _i >= 0:
            _d = 0; _j = _i + len('var ST=')
            while _j < len(page):
                _c = page[_j]
                if _c == '{': _d += 1
                elif _c == '}':
                    _d -= 1
                    if _d == 0: break
                _j += 1
            page = page[:_i] + _lit + page[_j+1:]
    return page

if __name__ == '__main__':
    import importlib
    mod = importlib.import_module(sys.argv[1])
    for s in mod.STATES:
        page = build(s)
        p = os.path.join(OUT, 'paycheck', '%s-paycheck-calculator' % s['slug'], 'index.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(page)
        print('wrote', p, len(page))
