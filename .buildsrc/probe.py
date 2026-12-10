import subprocess, re, json, sys, os

def probe(path, values, wait=600):
    html=open(path,encoding='utf-8').read()
    js = """<script>window.addEventListener('load',function(){setTimeout(function(){
var vals=%s;
Object.keys(vals).forEach(function(k){var e=document.getElementById(k); if(e){e.value=vals[k]; e.dispatchEvent(new Event('change')); e.dispatchEvent(new Event('input'));}});
var b=document.getElementById('c-go'); if(b) b.click();
setTimeout(function(){var out={};var els=document.querySelectorAll('[id^="o-"]');for(var i=0;i<els.length;i++){out[els[i].id]=els[i].textContent;}
var n=document.getElementById('c-note'); out['_note']=(n&&!n.hidden)?n.textContent:''; document.title='RES'+JSON.stringify(out);},%d);},300);});</script>""" % (json.dumps(values), wait)
    tmp='/tmp/build/_p.html'
    open(tmp,'w',encoding='utf-8').write(html.replace('</body>',js+'</body>'))
    out=subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--virtual-time-budget=9000','--dump-dom','file://'+tmp],capture_output=True,text=True).stdout
    m=re.search(r'<title>RES(.*?)</title>',out,re.S)
    if not m: return {'error':'no result','raw':out[:300]}
    return json.loads(m.group(1))

if __name__=='__main__':
    SITE='/tmp/ghroot/site/calculators/'
    cases=[
      ('raise-calculator',{'cur':'60000','raise':'5','t-state':'IL','t-status':'single','t-kids':'0','t-year':'2026','freq':'26'}),
      ('bonus-tax-calculator',{'sal':'60000','bonus':'5000','t-state':'TX','t-status':'single','t-kids':'0','t-year':'2026'}),
      ('net-to-gross-calculator',{'target':'50000','t-state':'TX','t-status':'single','t-kids':'0','t-year':'2026','freq':'26'}),
      ('refund-estimator',{'sal':'60000','wh':'180','freq':'26','t-state':'TX','t-status':'single','t-kids':'0','t-year':'2026'}),
      ('effective-tax-rate-calculator',{'sal':'60000','t-state':'TX','t-status':'single','t-kids':'0','t-year':'2026'}),
    ]
    for slug,vals in cases:
        print('==',slug, json.dumps(probe(SITE+slug+'/index.html',vals)))
