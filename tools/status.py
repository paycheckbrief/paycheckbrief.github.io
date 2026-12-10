import re
#!/usr/bin/env python3
"""Generate /status/ from the site tree. Run after every publish."""
import os, re, glob, datetime, html
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE='https://paycheckbrief.github.io'
STATES="""Alabama AL|Alaska AK|Arizona AZ|Arkansas AR|California CA|Colorado CO|Connecticut CT|Delaware DE|Florida FL|Georgia GA|Hawaii HI|Idaho ID|Illinois IL|Indiana IN|Iowa IA|Kansas KS|Kentucky KY|Louisiana LA|Maine ME|Maryland MD|Massachusetts MA|Michigan MI|Minnesota MN|Mississippi MS|Missouri MO|Montana MT|Nebraska NE|Nevada NV|New Hampshire NH|New Jersey NJ|New Mexico NM|New York NY|North Carolina NC|North Dakota ND|Ohio OH|Oklahoma OK|Oregon OR|Pennsylvania PA|Rhode Island RI|South Carolina SC|South Dakota SD|Tennessee TN|Texas TX|Utah UT|Vermont VT|Virginia VA|Washington WA|West Virginia WV|Wisconsin WI|Wyoming WY|District of Columbia DC""".split('|')

def words(f):
    s=open(f,encoding='utf-8').read()
    if '<main' not in s: return 0,''
    body=s.split('<main')[1].split('</main>')[0]
    body=re.sub(r'<script.*?</script>','',body,flags=re.S)
    return len(re.sub(r'<[^>]+>',' ',body).split()), s

def title_of(s):
    m=re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',m.group(1))).strip() if m else ''

sitemap=open(os.path.join(ROOT,'sitemap.xml'),encoding='utf-8').read()
rows=[]
for base,section in (('calculators','Money and pay'),('local-tax','Local tax')):
    for f in sorted(glob.glob(os.path.join(ROOT,base,'*','index.html'))):
        if os.path.basename(os.path.dirname(f)) in ('fees','time-card-calculators'): continue
        url=BASE+'/'+os.path.relpath(os.path.dirname(f),ROOT).replace(os.sep,'/')+'/'
        w,s=words(f)
        issues=[]
        if '<loc>%s</loc>'%url not in sitemap: issues.append('not in sitemap')
        if w<1000: issues.append('article %d words'%w)
        if 'pb-invalid' not in s: issues.append('no input guard')
        if '<h2' not in s: issues.append('no article')
        rows.append((title_of(s), section, url, 'live and verified' if not issues else 'waiting on a fix: '+', '.join(issues), issues))

# extra sections by path
for f in sorted(glob.glob(os.path.join(ROOT,'calculators','time-card-calculators','index.html'))):
    pass

have=set()
for name,ab in (x.rsplit(' ',1) for x in STATES):
    slug=name.lower().replace(' ','-')+'-paycheck-calculator'
    if os.path.isdir(os.path.join(ROOT,'paycheck',slug)): have.add(ab)
missing=[(n,ab) for n,ab in (x.rsplit(' ',1) for x in STATES) if ab not in have]

today=datetime.date.today().isoformat()
trs=''.join('<tr><td data-label="Calculator">%s</td><td data-label="Section">%s</td><td data-label="URL"><a href="%s">%s</a></td><td data-label="State">%s</td></tr>'%(
    html.escape(n or url), html.escape(sec), url, url.replace(BASE,''), html.escape(state)) for n,sec,url,state,_ in rows)
mis=''.join('<li>%s (%s)</li>'%(html.escape(n),ab) for n,ab in missing)

HEAD=open(os.path.join(ROOT,'calculators','index.html'),encoding='utf-8').read()
head=HEAD.split('</head>')[0].replace('<title>Calculators | Paycheck Brief</title>','<title>Build status | Paycheck Brief</title>')
head=head.replace('<link rel="canonical" href="%s/calculators/">'%BASE,'<link rel="canonical" href="%s/status/">'%BASE)
head=re.sub(r'<meta name="robots" content="[^"]*">','<meta name="robots" content="noindex,nofollow">',head,count=1)
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="Every calculator on Paycheck Brief with its live URL, its section and its current state, plus the state paycheck pages and the ones still missing.">',head)
head=re.sub(r'<meta property="og:url" content="[^"]*">','<meta property="og:url" content="%s/status/">'%BASE,head)
header=re.search(r'<header class="masthead">.*?</header>', HEAD, re.S).group(0)
page=head+'''</head>
<body>
<a class="skip" href="#main">Skip to content</a>
%s
<main id="main">
<section class="wrap">
  <h1>Build status</h1>
  <p class="lede">Every calculator on this site, with the URL it lives at and whether it has passed its checks. This page is generated from the site itself on every publish, so it cannot list something that is not live.</p>
  <p class="calc-note">Generated %s. %d calculator pages listed, %d state paycheck pages live, %d state pages still to build.</p>
  <div class="tablewrap"><table class="statetable">
    <thead><tr><th>Calculator</th><th>Section</th><th>URL</th><th>State</th></tr></thead>
    <tbody>%s</tbody>
  </table></div>
  <h2>State paycheck pages</h2>
  <p>%d of 51 live (50 states plus the District of Columbia). Still missing: %d.</p>
  <ul>%s</ul>
</section>
</main>
<footer class="foot"><div class="wrap"><p>Paycheck Brief &middot; <a href="%s/calculators/">Calculators</a> &middot; <a href="%s/">Home</a></p></div></footer>
</body>
</html>
'''%(header,today,len(rows),len(have),len(missing),trs,len(have),len(missing),mis or '<li>None</li>',BASE,BASE)
os.makedirs(os.path.join(ROOT,'status'),exist_ok=True)
open(os.path.join(ROOT,'status','index.html'),'w',encoding='utf-8').write(page)
print('status page written:',len(rows),'calculators,',len(have),'states,',len(missing),'missing')
