import sys, os, re, json
sys.path.insert(0,'/tmp/build')
import gen_core, specs

SITE=gen_core.SITE; BASE=gen_core.BASE
written=[]
for spec in specs.SPECS:
    page,url=gen_core.build_page(spec)
    try:
        import articles
        art=articles.ARTICLES.get(spec['slug'])
        if art:
            page=page.replace('<p class="calc-note">By Mohamed Ahmed', art+'\n<p class="calc-note">By Mohamed Ahmed',1)
    except ImportError:
        pass
    # other calculators block
    other=specs.other_calc_block({spec['slug']})
    page=page.replace('</main>', other+'\n</main>')
    d=os.path.join(SITE,'calculators',spec['slug'])
    os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(page)
    written.append((spec['slug'],url,spec['h1'],spec['desc']))

# sitemap
sp=os.path.join(SITE,'sitemap.xml')
s=open(sp,encoding='utf-8').read()
added=0
for slug,url,h1,desc in written:
    if '<loc>%s</loc>'%url in s: continue
    entry='<url><loc>%s</loc><lastmod>2026-12-10</lastmod></url>\n'%url
    s=s.replace('</urlset>',entry+'</urlset>')
    added+=1
open(sp,'w',encoding='utf-8').write(s)

# calculators index cards
ip=os.path.join(SITE,'calculators','index.html')
idx=open(ip,encoding='utf-8').read()
cards_added=0
for slug,url,h1,desc in written:
    if 'href="%s"'%url in idx: continue
    card='<a href="%s"><h3>%s</h3><p>%s</p><div class="meta">Calculator</div></a>'%(url,h1,desc)
    idx=idx.replace('<a href="%s/paycheck-calculator/">'%BASE, card+'<a href="%s/paycheck-calculator/">'%BASE,1)
    cards_added+=1
open(ip,'w',encoding='utf-8').write(idx)

print(json.dumps({'pages':len(written),'sitemap_added':added,'index_cards_added':cards_added,'slugs':[w[0] for w in written]},indent=1))
