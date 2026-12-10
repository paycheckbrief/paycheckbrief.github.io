import subprocess, os, time, re, shutil
SITE='/tmp/ghroot/site'; PORT='8099'
import sys
slugs=sys.argv[1].split(',') if len(sys.argv)>1 else ['raise-calculator']
m=os.path.join(SITE,'_m'); os.makedirs(m,exist_ok=True)
srv=subprocess.Popen(['python3','-m','http.server',PORT,'--directory',SITE],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1.2)
wrap='''<!doctype html><html><body style="margin:0;background:#fff">
<iframe id="f" src="/calculators/%s/" style="width:390px;height:1800px;border:0"></iframe>
<script>
document.getElementById('f').addEventListener('load',function(){
 setTimeout(function(){
  var w=document.getElementById('f').contentWindow, d=w.document;
  var sw=Math.max(d.documentElement.scrollWidth,d.body.scrollWidth);
  var over=[];
  d.querySelectorAll('body *').forEach(function(e){var r=e.getBoundingClientRect();if(r.right>391&&r.width>0){over.push(e.tagName+'.'+(e.className||'').split(' ')[0]+'@'+Math.round(r.right));}});
  document.title='SW='+sw+' IW='+w.innerWidth+' OVER='+over.slice(0,5).join('|');
 },900);});
</script></body></html>'''
for s in slugs:
    open(os.path.join(m,'w-'+s+'.html'),'w',encoding='utf-8').write(wrap%s)
    url='http://localhost:%s/_m/w-%s.html?v=%d'%(PORT,s,int(time.time()))
    dom=subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--window-size=520,1900','--virtual-time-budget=4000','--dump-dom',url],capture_output=True,text=True).stdout
    t=re.search(r'<title>(.*?)</title>',dom,re.S)
    print(s,'::',t.group(1)[:250] if t else 'NO TITLE')
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--window-size=420,1900','--hide-scrollbars','--virtual-time-budget=4000','--screenshot=/downloads/m390-%s.png'%s,url],capture_output=True)
srv.terminate(); shutil.rmtree(m,ignore_errors=True)
