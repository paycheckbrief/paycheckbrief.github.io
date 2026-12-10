import sys, os, re, json, subprocess
sys.path.insert(0,'/tmp/build')
from probe import probe
SITE='/tmp/ghroot/site'
BASE='https://paycheckbrief.github.io'
SLUGS=['raise-calculator','bonus-tax-calculator','net-to-gross-calculator','refund-estimator','effective-tax-rate-calculator']
TAX={'t-state':'TX','t-status':'single','t-kids':'0','t-year':'2026'}

def text_of(path):
    s=open(path,encoding='utf-8').read()
    body=s.split('<main')[1].split('</main>')[0]
    body=re.sub(r'<script.*?</script>','',body,flags=re.S)
    return re.sub(r'<[^>]+>',' ',body)

def check_pattern(v):
    return bool(re.match(r'^(-?\$?[\d,]+(\.\d+)?%?(\s+[a-z]+)*|not included|—|)$', v.strip()))

T=dict(TAX)
CASES={
 'raise-calculator': [dict(T, cur='60000', **{'raise':'5'}, freq='26'), dict(T, cur='120000', **{'raise':'10'}, freq='24')],
 'bonus-tax-calculator': [dict(T, sal='60000', bonus='5000'), dict(T, sal='150000', bonus='20000')],
 'net-to-gross-calculator': [dict(T, target='50000', freq='26'), dict(T, target='90000', freq='12')],
 'refund-estimator': [dict(T, sal='60000', wh='180', freq='26'), dict(T, sal='90000', wh='400', freq='24')],
 'effective-tax-rate-calculator': [dict(T, sal='60000'), dict(T, sal='150000')],
}
EDGE={
 'raise-calculator': dict(T, cur='0', **{'raise':'0'}, freq='26'),
 'bonus-tax-calculator': dict(T, sal='0', bonus='0'),
 'net-to-gross-calculator': dict(T, target='0', freq='26'),
 'refund-estimator': dict(T, sal='0', wh='0', freq='26'),
 'effective-tax-rate-calculator': dict(T, sal='0'),
}
results={}
for slug in SLUGS:
    p=os.path.join(SITE,'calculators',slug,'index.html')
    s=open(p,encoding='utf-8').read()
    r={}
    # R1 calculation runs
    outs=[probe(p,c) for c in CASES[slug]]
    r['R1']={'ok': all(o.get('o-hero') and o.get('o-hero')!='\u2014' for o in outs), 'outs':outs}
    # R2 edge: zero
    e=probe(p,EDGE[slug]); bad=[k for k,v in e.items() if isinstance(v,str) and ('NaN' in v or 'Infinity' in v or 'undefined' in v)]
    # R2b: huge and negative and empty
    huge=dict(CASES[slug][0]); 
    for k in list(huge.keys()):
        if k.startswith(('cur','sal','bonus','target','wh')): huge[k]='99999999'
    h=probe(p,huge)
    neg=dict(CASES[slug][0])
    for k in list(neg.keys()):
        if k.startswith(('cur','sal','bonus','target','wh')): neg[k]='-5000'
    ng=probe(p,neg)
    empty=dict(CASES[slug][0])
    for k in list(empty.keys()):
        if k.startswith(('cur','sal','bonus','target','wh')): empty[k]=''
    em=probe(p,empty)
    bads=set(bad)
    for src in (h,ng,em):
        bads.update(k for k,v in src.items() if isinstance(v,str) and ('NaN' in v or 'Infinity' in v or 'undefined' in v))
    r['R2']={'ok': not bads, 'bad':sorted(bads), 'edge_zero':e, 'huge_hero':h.get('o-hero'), 'neg_hero':ng.get('o-hero'), 'empty_hero':em.get('o-hero')}
    # R3 formatting
    allvals=[v for o in outs for k,v in o.items() if k.startswith('o-')]
    r['R3']={'ok': all(check_pattern(v) for v in allvals), 'sample':allvals[:6]}
    # R4 meta
    title=re.search(r'<title>(.*?)</title>',s,re.S).group(1)
    desc=re.search(r'<meta name="description" content="(.*?)">',s,re.S).group(1)
    canon=re.search(r'<link rel="canonical" href="(.*?)">',s).group(1)
    r['R4']={'ok': 25<=len(title)<=70 and 110<=len(desc)<=175 and canon==BASE+'/calculators/'+slug+'/', 'title_len':len(title),'desc_len':len(desc),'canon':canon}
    # R5 article depth
    t=text_of(p); words=len(t.split())
    r['R5']={'ok': words>=700 and s.count('<h2>')>=4 and 'Sources' in s, 'words':words,'h2':s.count('<h2>')}
    # R6 links
    internal=re.findall(r'href="(%s/[^"]*)"'%re.escape(BASE), s)
    ext=[u for u in re.findall(r'href="(https?://[^"]+)"', s) if not u.startswith(BASE)]
    broken=[]
    for u in set(internal):
        path=u[len(BASE):].split('#')[0].split('?')[0]
        if path.startswith('/assets'): continue
        f=os.path.join(SITE,path.strip('/'),'index.html') if path.endswith('/') or path=='' else os.path.join(SITE,path)
        if not os.path.exists(f): broken.append(u)
    r['R6']={'ok': len(set(internal))>=5 and not broken, 'internal':len(set(internal)),'broken':broken,'external':len(ext)}
    # R9a overlap
    r['_text']=t
    results[slug]=r

# R9a: n-gram overlap against dqydj corpus
corpus=''
for f in ['/tmp/dqydj.html']:
    if os.path.exists(f): corpus+=open(f,encoding='utf-8',errors='ignore').read()
corpus=re.sub(r'<[^>]+>',' ',corpus)
def shingles(txt,n=8):
    w=re.findall(r'[a-z0-9$%]+', txt.lower())
    return set(' '.join(w[i:i+n]) for i in range(len(w)-n+1))
cs=shingles(corpus)
for slug,r in results.items():
    ps=shingles(r['_text'])
    r['R9a']={'overlap_shingles':len(ps&cs),'page_shingles':len(ps)}

for slug,r in results.items():
    del r['_text']
json.dump(results,open('/tmp/review.json','w'),indent=1)
for slug,r in results.items():
    print(slug, ' | '.join('%s=%s'%(k,r[k]['ok']) for k in ('R1','R2','R3','R4','R5','R6')), 'R4t=%s R4d=%s'%(r['R4']['title_len'],r['R4']['desc_len']), 'words=%s'%r['R5']['words'], 'ovl=%s/%s'%(r['R9a']['overlap_shingles'],r['R9a']['page_shingles']))
    for k in ('R1','R2','R3','R4','R6'):
        if not r[k]['ok']: print('   FAIL',k,json.dumps({kk:vv for kk,vv in r[k].items() if kk!='outs'})[:400])
    print('   hero1=%r hero2=%r'%(r['R1']['outs'][0].get('o-hero'),r['R1']['outs'][1].get('o-hero')))
