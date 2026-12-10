import os, re, json

SITE='/tmp/ghroot/site'
BASE='https://paycheckbrief.github.io'
HEAD=open('/tmp/build/head.tpl',encoding='utf-8').read()
FOOT=open('/tmp/build/foot.tpl',encoding='utf-8').read()
ENGINE=open('/tmp/build/engine_core.js',encoding='utf-8').read()
STATEOPTS=open('/tmp/build/state_options.html',encoding='utf-8').read()

OLD_TITLE='Overtime Calculator: 1.5x and 2026 Tax'
OLD_URL=BASE+'/calculators/overtime-calculator/'
OLD_DESC='Overtime pay at 1.5 times your regular rate, the take-home after tax, and the 2026 deduction for qualified overtime explained with the IRS rules.'

CLOSE='</body>\n</html>\n'
FOOTER_MARKUP=FOOT
if FOOTER_MARKUP.rstrip().endswith('</body>\n</html>'):
    FOOTER_MARKUP=FOOTER_MARKUP.rstrip()[:-len('</body>\n</html>')].rstrip()+'\n'

HELPERS = """(function(){
  function v(id){return document.getElementById(id);}
  function num(id,d){var e=v(id); if(!e) return d; var x=parseFloat(e.value); return isNaN(x)?d:x;}
  function money(n){return (n<0?'-$':'$')+Math.round(Math.abs(n)).toLocaleString('en-US');}
  function pct(n,d){return (n*100).toFixed(d===undefined?1:d)+'%';}
  function hide(){var o=v('c-out'); if(o) o.hidden=true; var n=v('c-note'); if(n) n.hidden=true;}
  var netCalc=(window.PB&&window.PB.netCalc)?window.PB.netCalc:null;
  function opts(){return {status:(v('t-status')?v('t-status').value:'single'),kids:(v('t-kids')?parseInt(v('t-kids').value,10)||0:0),state:(v('t-state')?v('t-state').value:''),year:(v('t-year')?v('t-year').value:'2026')};}
  function stateNote(r){var n=v('c-note'); if(!n) return; if(r && r.stateTax===null){n.hidden=false; n.textContent='State income tax for this state is not in the estimate yet, so the after-tax numbers here are federal-only.';} else {n.hidden=true;}}
  function set(id,val){var e=v(id); if(e) e.textContent=val;}
"""

def render_inputs(inputs):
    out=[]
    for f in inputs:
        if f.get('type')=='select':
            opts=''.join('<option value="%s"%s>%s</option>'%(val,' selected' if sel else '',txt) for val,sel,txt in f['options'])
            out.append('    <div>\n      <label for="%s">%s</label>\n      <select id="%s">%s</select>%s\n    </div>'%(f['id'],f['label'],f['id'],opts,('\n      <span class="calc-hint">%s</span>'%f['hint'] if f.get('hint') else '')))
        else:
            out.append('    <div>\n      <label for="%s">%s</label>\n      <input id="%s" type="number" inputmode="decimal" min="0" step="%s" value="%s">%s\n    </div>'%(f['id'],f['label'],f['id'],f.get('step','any'),f['value'],('\n      <span class="calc-hint">%s</span>'%f['hint'] if f.get('hint') else '')))
    return '\n'.join(out)

def render_rows(rows):
    out=[]
    for i,(rid,label,cls) in enumerate(rows):
        out.append('        <div class="calc-row%s"><span>%s</span><b id="%s">&mdash;</b></div>'%(' '+cls if cls else '',label,rid))
    return '\n'.join(out)

def tax_fields(status_default='single'):
    return [
      {'id':'t-year','label':'Tax year','type':'select','options':[('2026',True,'2026'),('2027',False,'2027')]},
      {'id':'t-state','label':'State','type':'select','options':None},
      {'id':'t-status','label':'Filing status','type':'select','options':[('single',status_default=='single','Single'),('mfj',status_default=='mfj','Married, filing jointly'),('mfs',status_default=='mfs','Married, filing separately'),('hoh',status_default=='hoh','Head of household')]},
      {'id':'t-kids','label':'Qualifying children','type':'select','options':[('0',True,'0'),('1',False,'1'),('2',False,'2'),('3',False,'3'),('4',False,'4'),('5',False,'5')]},
    ]

def state_select_inputs(inputs):
    # replace placeholder state select with full options markup
    out=[]
    for f in inputs:
        if f.get('type')=='select' and f.get('options') is None:
            out.append('    <div>\n      <label for="%s">%s</label>\n      <select id="%s">%s</select>\n    </div>'%(f['id'],f['label'],f['id'],STATEOPTS))
        else:
            out.append(None)
    return out

def build_page(spec):
    # inputs: expand state selects
    parts=[]
    for f in spec['inputs']:
        if f.get('type')=='select' and f.get('options') is None:
            parts.append('    <div>\n      <label for="%s">%s</label>\n      <select id="%s">%s</select>\n    </div>'%(f['id'],f['label'],f['id'],STATEOPTS))
        elif f.get('type')=='select':
            opts=''.join('<option value="%s"%s>%s</option>'%(val,' selected' if sel else '',txt) for val,sel,txt in f['options'])
            parts.append('    <div>\n      <label for="%s">%s</label>\n      <select id="%s">%s</select>%s\n    </div>'%(f['id'],f['label'],f['id'],opts,('\n      <span class="calc-hint">%s</span>'%f['hint'] if f.get('hint') else '')))
        else:
            parts.append('    <div>\n      <label for="%s">%s</label>\n      <input id="%s" type="number" inputmode="decimal" min="0" step="%s" value="%s">%s\n    </div>'%(f['id'],f['label'],f['id'],f.get('step','any'),f['value'],('\n      <span class="calc-hint">%s</span>'%f['hint'] if f.get('hint') else '')))
    grid='\n'.join(parts)
    rows=render_rows(spec['rows'])
    url=BASE+'/calculators/'+spec['slug']+'/'
    main = """<main id="main">
<section class="page">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{base}/">Home</a> <span>/</span> <a href="{base}/calculators/">Calculators</a> <span>/</span> <span aria-current="page">{h1}</span></nav>
    <h1>{h1}</h1>
    <div class="body">
{lede}
<div class="calc" id="{slug}-calc">
  <div class="calc-grid">
{grid}
  </div>
  <div class="calc-actions">
    <button type="button" id="c-go" class="calc-go">{btn}</button>
    <span class="calc-hint">Press Calculate to see the result.</span>
  </div>
  <div id="c-out" hidden>
    <div class="calc-hero"><small>{hero}</small><span class="calc-big" id="o-hero">&mdash;</span></div>
    <div class="calc-out" style="margin-top:12px">
{rows}
    </div>
  </div>
  <p class="calc-warn" id="c-note" hidden></p>
  <p class="calc-note">{note}</p>
</div>
{prose}
    </div>
{related}
  </div>
</section>
</main>
""".format(base=BASE,h1=spec['h1'],slug=spec['slug'],lede=spec['lede'],grid=grid,btn=spec['btn'],hero=spec['hero'],rows=rows,note=spec['note'],prose=spec['prose'],related=spec['related'])
    scripts='<script>\n'+ENGINE+'</script>\n' if spec.get('engine') else ''
    wiring = '''
  var _btn=document.getElementById('c-go');
  if(_btn) _btn.addEventListener('click',function(e){e.preventDefault(); run(); var o=document.getElementById('c-out'); if(o){o.hidden=false; if(o.scrollIntoView) o.scrollIntoView({block:'nearest'});} var _hh=document.querySelector('.calc-hint'); if(_hh) _hh.style.display='none'; });
  var _box=document.getElementById('SLUG-calc');
  if(_box){ _box.addEventListener('input',function(){ run(); }); _box.addEventListener('change',function(){ run(); }); }
  try{ run(); var _o=document.getElementById('c-out'); if(_o) _o.hidden=false; var _h0=document.querySelector('.calc-hint'); if(_h0) _h0.style.display='none'; }catch(e){}
'''.replace('SLUG',spec['slug'])
    scripts+='<script>\n'+HELPERS+spec['run']+wiring+'\n})();\n</script>\n'
    page=HEAD+main+FOOTER_MARKUP+scripts+CLOSE
    page=page.replace(OLD_TITLE,spec['title'])
    page=page.replace(OLD_URL,url)
    page=page.replace(OLD_DESC,spec['desc'])
    return page, url
