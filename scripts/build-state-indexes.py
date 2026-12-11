#!/usr/bin/env python3
"""Give the state variants a proper index each.

Run from the repository root:  python3 scripts/build-state-indexes.py

The 51 state paycheck calculators and the 47 state overtime calculators are not
in the calculator manifest: they are variants of one calculator, and 98 cards
would swamp a list of 235. But "not in the main list" is not the same as
"hidden", so each family gets a page of its own that lists every one of them,
and the hubs link to it.
"""
import glob
import io
import os
import re
from textutil import shorten

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
TEMPLATE = "countries/index.html"


def clean(x):
    x = re.sub(r'<[^>]+>', ' ', x)
    for a, b in (('&amp;', '&'), ('&#8217;', "'"), ('&nbsp;', ' '), ('&rsquo;', "'")):
        x = x.replace(a, b)
    return re.sub(r'\s+', ' ', x).strip()


def entries(pattern, strip):
    out = []
    for p in sorted(glob.glob(pattern)):
        h = io.open(p, encoding='utf-8').read()
        t = clean(re.search(r'<title>(.*?)</title>', h, re.S).group(1)).split(' | ')[0]
        for a, b in strip:
            t = t.replace(a, b)
        d = re.search(r'<meta name="description" content="([^"]*)"', h)
        slug = p.split('/')[-2]
        out.append({'slug': slug, 'title': t.strip(), 'desc': shorten(clean(d.group(1)), 150) if d else '',
                    'url': '%s/%s/' % (BASE, os.path.dirname(p))})
    return out


def page(title, desc, url, h1, lede, groups, crumbs):
    tpl = io.open(os.path.join(ROOT, TEMPLATE), encoding='utf-8').read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n<meta name="robots" content="index,follow,max-image-preview:large">\n'
            '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Paycheck Brief">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s">\n<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="%s/assets/icon-32.png" sizes="32x32" type="image/png">\n'
            '<link rel="icon" href="%s/assets/logo.svg" type="image/svg+xml">\n'
            '<link rel="apple-touch-icon" href="%s/assets/icon-180.png">\n'
            '<meta property="og:image" content="%s/assets/og.png">\n'
            '<meta name="twitter:image" content="%s/assets/og.png">\n'
            '<link rel="stylesheet" href="%s/assets/style.css?v=791752ef">\n'
            '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>\n'
            '<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n'
            '<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>\n'
            '</head><body>\n') % (title, desc, url, title, desc, url, BASE, BASE, BASE, BASE, BASE, BASE)
    body = ['<nav class="crumbs" aria-label="Breadcrumb">%s</nav>\n' % crumbs,
            '  <h1>%s</h1>\n' % h1,
            '  <div class="byline">\n      <span>By <a href="%s/author/mohamed-ahmed/">Mohamed Ahmed</a></span>\n'
            '      <span>Updated <time datetime="2026-12-11">11 December 2026</time></span>\n'
            '      <span>2 min read</span>\n    </div>\n' % BASE,
            '  <p class="lede">%s</p>\n' % lede]
    for heading, note, items in groups:
        body.append('  <h2>%s <span class="card-count">%d calculators</span></h2>\n' % (heading, len(items)))
        if note:
            body.append('  <p>%s</p>\n' % note)
        body.append('  <div class="cards">\n')
        for it in items:
            body.append('    <a class="card" href="%s"><h3>%s</h3><p>%s</p></a>\n' % (it['url'], it['title'], it['desc']))
        body.append('  </div>\n')
    body.append('  <p>Every one of them runs on the same engine and the same 2026 figures, with the state figures that differ. '
                'The main calculator list is at <a href="%s/calculators/">all calculators</a>.</p>\n' % BASE)
    body.append('  <section class="related"><div class="wrap"><h2>Sources</h2><ul>\n')
    body.append('    <li>Each card above states that state\'s own rule, and the page behind the card names and links the statute or labour department document it comes from. This index holds no rate of its own.</li>\n')
    body.append('    <li>The federal baseline every state sits on: <a href="https://www.dol.gov/agencies/whd/fact-sheets/23-flsa-overtime-pay" rel="nofollow" target="_blank">U.S. Department of Labor, Fact Sheet #23: Overtime Pay Requirements of the FLSA</a>, read 11 December 2026.</li>\n')
    body.append('    <li>Where a state sets no daily overtime rule, the 40-hour week is the only test, which is why those cards say 1.5 times above 40 hours.</li>\n')
    body.append('  </ul></div></section>\n')
    return head + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + ''.join(body) + '  </div>\n</section>\n</main>\n\n' + footer


def write(path, html):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if os.path.isfile(full) and io.open(full, encoding='utf-8').read() == html:
        print('%s unchanged' % path)
        return
    io.open(full, 'w', encoding='utf-8').write(html)
    print('wrote %s' % path)


def main():
    pay = entries('paycheck/*-paycheck-calculator/index.html',
                  [(' Paycheck Calculator', ''), (' Paycheck', ''), (' 20' + '26', '')])
    ot = [e for e in entries('calculators/*-overtime-calculator/index.html',
                             [(' Overtime Calculator', ''), (' Overtime', ''), (' 20' + '26', '')])
          if e['slug'] not in ('overtime-calculator', 'daily-overtime-calculator')]
    for e in pay + ot:
        e['url'] = e['url'].replace('/index.html', '/')

    write('us/state-paycheck-calculators/index.html', page(
        'Every state paycheck calculator 2026 | Paycheck Brief',
        'All %d state paycheck calculators in one place: federal tax and FICA with that state\'s income tax, and the 2026 figures behind each one.' % len(pay),
        '%s/us/state-paycheck-calculators/' % BASE,
        'Every state paycheck calculator',
        'All %d of them, with the state income tax that applies in each. Nothing is hidden behind a picker.' % len(pay),
        [('The fifty states and DC', 'Each one takes the same federal calculation and adds that state\'s own income tax.', pay)],
        '<a href="%s/">Home</a> <span>/</span> <a href="%s/us/">United States</a> <span>/</span> <span aria-current="page">State paycheck calculators</span>' % (BASE, BASE)))

    write('calculators/overtime-by-state/index.html', page(
        'Every state overtime calculator 2026 | Paycheck Brief',
        'All %d state overtime calculators: the federal 40-hour rule plus the daily rule where the state has one, and the state income tax on the extra pay.' % len(ot),
        '%s/calculators/overtime-by-state/' % BASE,
        'Every state overtime calculator',
        'All %d of them, including the states that count overtime by the day rather than by the week.' % len(ot),
        [('The fifty states and DC', 'Each one applies its own daily or weekly threshold where it has one, and its own income tax to the extra pay.', ot)],
        '<a href="%s/">Home</a> <span>/</span> <a href="%s/calculators/">Calculators</a> <span>/</span> <span aria-current="page">Overtime by state</span>' % (BASE, BASE)))


if __name__ == '__main__':
    main()
