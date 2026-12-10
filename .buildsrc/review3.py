import sys, os, re, json
sys.path.insert(0,'/tmp/build')
from probe import probe
SITE='/tmp/ghroot/site'; BASE='https://paycheckbrief.github.io'
CASES={
 'hourly-to-salary-calculator':[{'rate':'25','hrs':'40','wks':'52','freq':'26'},{'rate':'18.5','hrs':'32','wks':'50','freq':'24'}],
 'credit-card-payoff-calculator':[{'bal':'5000','apr':'24','pay':'250'},{'bal':'12000','apr':'19.99','pay':'400'}],
 'savings-goal-calculator':[{'goal':'20000','have':'2000','mo':'500','ret':'4'},{'goal':'60000','have':'0','mo':'800','ret':'0'}],
}
FIELDS={'hourly-to-salary-calculator':['rate','hrs','wks'],'credit-card-payoff-calculator':['bal','apr','pay'],'savings-goal-calculator':['goal','have','mo','ret']}
pat=re.compile(r'^(-?\$?[\d,]+(\.\d+)?%?(\s+[a-z]+)*|not included|—|&mdash;|Nothing owed|Payment never clears it|Never|No goal set|Already there|Over 100 years|Now)$')
out={}
for slug,cases in CASES.items():
    p=os.path.join(SITE,'calculators',slug,'index.html'); s=open(p,encoding='utf-8').read()
    r={}
    outs=[probe(p,c) for c in cases]
    r['R1']={'ok':all(o.get('o-hero') and o['o-hero'] not in ('—','&mdash;') for o in outs),'outs':outs}
    zero=dict(cases[0]); 
    for f in FIELDS[slug]: zero[f]='0'
    neg=dict(cases[0])
    for f in FIELDS[slug]: neg[f]='-100'
    huge=dict(cases[0])
    for f in FIELDS[slug]: huge[f]='99999999'
    empty={f:'' for f in FIELDS[slug]}
    bad=set()
    for c in (zero,neg,huge,empty):
        o=probe(p,c)
        bad.update(k for k,v in o.items() if isinstance(v,str) and ('NaN' in v or 'Infinity' in v or 'undefined' in v))
    r['R2']={'ok':not bad,'bad':sorted(bad),'zero':probe(p,zero),'neg_hero':probe(p,neg).get('o-hero'),'empty_hero':probe(p,empty).get('o-hero'),'huge_hero':probe(p,huge).get('o-hero')}
    vals=[v for o in outs for k,v in o.items() if k.startswith('o-')]
    r['R3']={'ok':all(pat.match(v.strip()) for v in vals),'bad':[v for v in vals if not pat.match(v.strip())]}
    title=re.search(r'<title>(.*?)</title>',s,re.S).group(1); desc=re.search(r'<meta name="description" content="(.*?)">',s,re.S).group(1)
    canon=re.search(r'<link rel="canonical" href="(.*?)">',s).group(1)
    r['R4']={'ok':25<=len(title)<=70 and 110<=len(desc)<=175 and canon==BASE+'/calculators/'+slug+'/','t':len(title),'d':len(desc)}
    body=s.split('<main')[1].split('</main>')[0]; body=re.sub(r'<script.*?</script>','',body,flags=re.S)
    w=len(re.sub(r'<[^>]+>',' ',body).split())
    r['R5']={'ok':w>=650 and s.count('<h2>')>=4 and 'Sources' in s,'words':w}
    internal=set(re.findall(r'href="(%s/[^"]*)"'%re.escape(BASE),s)); broken=[]
    for u in internal:
        path=u[len(BASE):].split('#')[0].split('?')[0]
        if path.startswith('/assets'): continue
        f=os.path.join(SITE,path.strip('/'),'index.html') if path.endswith('/') or path=='' else os.path.join(SITE,path)
        if not os.path.exists(f): broken.append(u)
    r['R6']={'ok':len(internal)>=5 and not broken,'n':len(internal),'broken':broken}
    out[slug]=r
json.dump(out,open('/tmp/review3.json','w'),indent=1)
for slug,r in out.items():
    print(slug,'|',' | '.join('%s=%s'%(k,r[k]['ok']) for k in ('R1','R2','R3','R4','R5','R6')),'t=%s d=%s w=%s'%(r['R4']['t'],r['R4']['d'],r['R5']['words']))
    print('   hero:',[o.get('o-hero') for o in r['R1']['outs']])
    for k in ('R2','R3','R4','R6'):
        if not r[k]['ok']: print('   FAIL',k,json.dumps(r[k])[:300])
