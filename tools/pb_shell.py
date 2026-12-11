"""Shared page shell for generated pages: the site's own head, masthead and footer."""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://paycheckbrief.github.io'
CSSV = '20261214e'
REF = open(os.path.join(ROOT, 'calculators/overtime-calculator/index.html')).read()
HEAD_REF = REF[:REF.index('</head>')]
BODYTOP = REF[REF.index('<body>'):REF.index('<main id="main">') + len('<main id="main">')]
TAIL = REF[REF.index('</main>'):]


def esc(s):
    return html.escape(s, quote=True)


def T(tpl):
    return re.sub(r'%(?!\()', '%%', tpl.replace('%%', '%'))


def money(n, cents=False):
    return ('${:,.2f}' if cents else '${:,.0f}').format(n)


def pct(n, d=2):
    return ('{:.' + str(d) + 'f}%').format(n * 100)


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


def table(headers, rows, note=None):
    th = ''.join('<th>%s</th>' % h for h in headers)
    tr = ''.join('<tr>' + ''.join('<td data-label="%s">%s</td>' % (headers[i], c) for i, c in enumerate(r)) + '</tr>' for r in rows)
    return '<div class="tablewrap"><table data-stack><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s' % (
        th, tr, ('<p class="calc-hint">%s</p>' % note if note else ''))


def faq(items):
    return '<h2 id="faq">Common questions</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (q, a) for q, a in items)


def related(title, links):
    rows = ''.join('<a href="%s"><h3>%s</h3><div class="meta">%s</div></a>' % (u, t, k) for t, u, k in links)
    return '<section class="related"><div class="wrap"><h2>%s</h2><div class="list">%s</div></div></section>' % (title, rows)


def sources_block(items, reviewed):
    lis = ''.join('<li><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></li>' % (u, t) for t, u in items)
    return ('<h2 id="sources">Sources</h2><ul>' + lis + '</ul>'
            '<p class="reviewed-tag">Reviewed December 2026. %s</p>' % reviewed)


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
