import glob
import io
import os
import re

BASE = 'https://paycheckbrief.github.io'
COUNTRIES = [
    ("United States", "us/", "us"), ("United Kingdom", "uk/", "gb"), ("Germany", "de/", "de"),
    ("Luxembourg", "lu/", "lu"), ("Switzerland", "ch/", "ch"), ("Ireland", "ie/", "ie"),
    ("Netherlands", "nl/", "nl"), ("Belgium", "be/", "be"), ("France", "fr/", "fr"),
    ("Spain", "es/", "es"), ("Italy", "it/", "it"), ("Poland", "pl/", "pl"),
    ("Sweden", "sv/", "se"), ("Denmark", "dk/", "dk"), ("Norway", "no/", "no"),
    ("Finland", "fi/", "fi"), ("Portugal", "pt/", "pt"), ("Austria", "at/", "at"),
    ("Canada", "canada/", "ca"), ("Australia", "australia-paycheck-calculator/", "au"),
]
MARK = '<!-- othercountries:start -->'

# 1. the flag goes next to the h1 on every country hub
flagged = 0
for name, hub, flag in COUNTRIES:
    rel = hub.rstrip('/') + '/index.html'
    if not os.path.isfile(rel):
        continue
    h = io.open(rel, encoding='utf-8').read()
    if 'h1flag' in h:
        continue
    img = '<img class="h1flag" src="/assets/flags/%s.svg" alt="" width="34" height="24" loading="eager">' % flag
    h2 = re.sub(r'<h1([^>]*)>', lambda m: '<h1%s>%s ' % (m.group(1), img), h, count=1)
    if h2 != h:
        io.open(rel, 'w', encoding='utf-8').write(h2)
        flagged += 1

# 3. every calculator page: the country hub and the other countries
def others_for(page):
    # a page must not list the country it is already on: the reader is there
    mine = None
    for name, hub, flag in COUNTRIES:
        if page.startswith(hub):
            mine = hub
            break
    return "".join('<a href="%s/%s">%s</a>' % (BASE, hub.rstrip('/'), name)
                   for name, hub, flag in COUNTRIES if hub != mine)
added = 0
for p in glob.glob('**/index.html', recursive=True):
    h = io.open(p, encoding='utf-8').read()
    if 'class="calc"' not in h and 'id="calc-go"' not in h:
        continue
    if MARK in h:
        h = re.sub(re.escape(MARK) + r'.*?<!-- othercountries:end -->', '', h, flags=re.S)
    block = (MARK + '<p class="onward-next othercountries">Other countries: ' + others_for(p) +
             '</p><!-- othercountries:end -->')
    h = h.replace('</main>', block + '\n</main>', 1)
    io.open(p, 'w', encoding='utf-8').write(h)
    added += 1

print('flags on country hubs: %d, other-country line on calculator pages: %d' % (flagged, added))
