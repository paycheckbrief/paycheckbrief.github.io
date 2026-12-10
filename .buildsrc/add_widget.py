# -*- coding: utf-8 -*-
import re, os, glob, gen
AB={'Alabama':'AL','Alaska':'AK','Arizona':'AZ','Colorado':'CO','Idaho':'ID','Kansas':'KS','Mississippi':'MS','New Hampshire':'NH','North Carolina':'NC','Rhode Island':'RI','South Dakota':'SD','Tennessee':'TN','Washington':'WA','Wyoming':'WY'}
FULL = 'var ST={' + ','.join(gen.jsentry(a) for a in gen.ST) + '};'

def replace_st(html, newlit):
    i = html.find('var ST=')
    if i < 0: return None
    vs = i + len('var ST=')
    d = 0; j = vs
    while j < len(html):
        c = html[j]
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
        j += 1
    return html[:vs] + newlit + html[j+1:]

done = []
for name, ab in AB.items():
    slug = name.lower().replace(' ', '-')
    p = '/tmp/mirror/site/paycheck/%s-paycheck-calculator/index.html' % slug
    s = open(p).read()
    if 'calc-amount' in s:
        done.append((slug, 'ALREADY HAS WIDGET')); continue
    w = gen.widget_for(ab)
    w2 = replace_st(w, FULL)
    assert w2 and w2 != w, slug
    k = s.find('<h2')
    assert k > 0, slug
    block = ('<h2 id="work-out-your-own-take-home-in-%s">Work out your own take-home in %s</h2>\n'
             '<p>Enter a salary, choose a state and a pay frequency to see what the check leaves after federal income tax, Social Security, Medicare and state income tax.</p>\n%s\n\n'
             % (slug, name, w2))
    s2 = s[:k] + block + s[k:]
    open(p, 'w').write(s2)
    done.append((slug, ab, len(s2)))
for d in done: print(d)
