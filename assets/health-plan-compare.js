/* The two-plan health comparison engine, shared by the calculator page and
   the article that explains deductibles and out-of-pocket maximums. One
   engine, so the two pages cannot drift apart. */
(function(){
  var SPEC={"fields": [{"id": "a-prem", "k": "aprem", "label": "Plan A premium, your share, per month", "min": 0}, {"id": "a-ded", "k": "aded", "label": "Plan A deductible", "min": 0}, {"id": "a-coins", "k": "acoins", "label": "Plan A coinsurance after the deductible (%)", "min": 0, "max": 100}, {"id": "a-oop", "k": "aoop", "label": "Plan A out-of-pocket maximum", "min": 1}, {"id": "a-hsa", "k": "ahsa", "label": "Plan A employer HSA or HRA money per year", "min": 0}, {"id": "b-prem", "k": "bprem", "label": "Plan B premium, your share, per month", "min": 0}, {"id": "b-ded", "k": "bded", "label": "Plan B deductible", "min": 0}, {"id": "b-coins", "k": "bcoins", "label": "Plan B coinsurance after the deductible (%)", "min": 0, "max": 100}, {"id": "b-oop", "k": "boop", "label": "Plan B out-of-pocket maximum", "min": 1}, {"id": "b-hsa", "k": "bhsa", "label": "Plan B employer HSA or HRA money per year", "min": 0}, {"id": "spend", "k": "spend", "label": "What you expect to spend on care this year", "min": 0}], "selects": [{"id": "cov", "k": "cov", "label": "Coverage", "options": [["self", "Self-only"], ["family", "Family"]]}]};
  function g(id){return document.getElementById(id);}
  function money(x){var n=Math.round(x*100)/100;return (n<0?'-':'')+'$'+Math.abs(n).toLocaleString('en-US',{minimumFractionDigits:(Math.abs(n)%1?2:0),maximumFractionDigits:2});}
  function pct(x,d){var n=Math.round(x*Math.pow(10,d||2))/Math.pow(10,d||2);return n.toLocaleString('en-US',{maximumFractionDigits:d||2})+'%';}
  function hide(){g('c-out').hidden=true;}

  function oop(s,ded,coins,omax){
    var p=Math.min(s, ded+coins*Math.max(0,s-ded));
    return Math.min(p, omax);
  }
  function planCost(v,p,s){ return v[p+'prem']*12 - v[p+'hsa'] + oop(s, v[p+'ded'], v[p+'coins']/100, v[p+'oop']); }
  function compute(v,s){
    var a=planCost(v,'a',v.spend), b=planCost(v,'b',v.spend);
    var diff=Math.abs(a-b), win=a<b?'Plan A':(b<a?'Plan B':'Neither plan');
    /* The line answers the question in the words the state comparison uses:
       "Plan B is ahead by $820 a year". The level of care stays on the rows
       underneath, because that is the part this page says and the other cannot. */
    var hero=[a===b?'The two plans cost the same at this spending':'Which plan is ahead',
      a===b?money(a)+' each':win+' is ahead by '+money(diff)+' a year'];
    var rows=[];
    rows.push(['Plan A: premiums for the year',money(v.aprem*12)]);
    rows.push(['Plan A: what you pay for care',money(oop(v.spend,v.aded,v.acoins/100,v.aoop))]);
    rows.push(['Plan A: employer HSA or HRA money',(v.ahsa?'-'+money(v.ahsa):'none')]);
    rows.push(['Plan A: total cost',money(a)]);
    rows.push(['Plan B: premiums for the year',money(v.bprem*12)]);
    rows.push(['Plan B: what you pay for care',money(oop(v.spend,v.bded,v.bcoins/100,v.boop))]);
    rows.push(['Plan B: employer HSA or HRA money',(v.bhsa?'-'+money(v.bhsa):'none')]);
    rows.push(['Plan B: total cost',money(b)]);
    var fixedA=v.aprem*12-v.ahsa, fixedB=v.bprem*12-v.bhsa;
    rows.push(['Head start before any care is used',money(Math.abs(fixedA-fixedB))+' in favour of '+(fixedA<fixedB?'Plan A':(fixedB<fixedA?'Plan B':'neither'))]);
    rows.push(['Gap between the two out-of-pocket maxima',money(Math.abs(v.aoop-v.boop))]);
    var fam=String(s.cov)==='family';
    var hsaLimit=fam?8750:4400, oopCap=fam?21200:10600;
    rows.push(['HSA limit for '+(fam?'family':'self-only')+' coverage in 2026',money(hsaLimit)]);
    rows.push(['Out-of-pocket cap for '+(fam?'family':'self-only')+' coverage in 2026',money(oopCap)]);
    var levels=[0,1000,2500,5000,10000,20000], tr=[];
    levels.forEach(function(L){
      var ca=planCost(v,'a',L), cb=planCost(v,'b',L);
      tr.push([money(L), money(ca), money(cb), ca<cb?'Plan A':(cb<ca?'Plan B':'the same')]);
    });
    var oa=planCost(v,'a',v.aoop), ob=planCost(v,'b',v.aoop);
    tr.push(['At Plan A\u2019s out-of-pocket maximum ('+money(v.aoop)+' of care)', money(oa), money(ob), oa<ob?'Plan A':(ob<oa?'Plan B':'the same')]);
    var table={title:'The two plans at different levels of care',head:['Care used','Plan A','Plan B','Cheaper'],rows:tr};
    var note=[], prev=null, cross=null, hi=Math.max(v.aoop,v.boop);
    for(var x=0;x<=hi;x+=10){
      var d=planCost(v,'a',x)-planCost(v,'b',x);
      if(prev!==null && ((d>0)!==(prev>0))){cross=x;break;}
      prev=d;
    }
    if(cross!==null){
      note.push('The plans swap at about '+money(cross)+' of care. Below that '+(planCost(v,'a',0)<planCost(v,'b',0)?'Plan A':'Plan B')+' costs less; above it the other one does, because the plan with the lower out-of-pocket maximum stops charging sooner.');
    } else {
      note.push('One plan is cheaper at every level of spending: its head start (the premium difference plus any employer HSA money) is bigger than the gap between the two out-of-pocket maxima.');
    }
    if(Math.abs(v.aoop-v.boop) > Math.abs(fixedA-fixedB)){
      note.push('The out-of-pocket maxima are further apart ('+money(Math.abs(v.aoop-v.boop))+') than the head start ('+money(Math.abs(fixedA-fixedB))+'), so one bad year can overturn the cheaper premium.');
    }
    note.push('Employer HSA money is not cash: it pays only for qualified medical costs, and it rolls over if you do not spend it. It is counted here as a reduction in what the year costs you.');
    note.push(fam?'The limits shown are the 2026 ones for family coverage: an HSA contribution limit of '+money(hsaLimit)+' and an out-of-pocket maximum no higher than '+money(oopCap)+' on a compliant plan.':'The limits shown are the 2026 ones for self-only coverage: an HSA contribution limit of '+money(hsaLimit)+' and an out-of-pocket maximum no higher than '+money(oopCap)+' on a compliant plan.');
    return {hero:hero,rows:rows,table:table,note:note};
  }

  g('c-go').addEventListener('click',function(){
    var v={},s={},missing=[],bad=[],range=[];
    SPEC.fields.forEach(function(f){
      var raw=g(f.id).value.trim(), x=parseFloat(raw);
      if(raw===''){missing.push(f.label);bad.push(f.id);return;}
      if(!isFinite(x)||(f.min!==undefined&&x<f.min)||(f.max!==undefined&&x>f.max)){bad.push(f.id);range.push(f.label);}
      v[f.k]=x;
    });
    SPEC.selects.forEach(function(f){s[f.k]=g(f.id).value;});
    var warn=g('c-note');
    if(bad.length){
      bad.forEach(function(i){g(i).classList.add('pb-invalid');});
      warn.textContent=(missing.length?'Fill in: '+missing.join(', ')+'. ':'')+(range.length?'Check the range for: '+range.join(', ')+'.':'');
      warn.hidden=false; hide(); return;
    }
    var r=compute(v,s);
    if(r.error){warn.textContent=r.error;warn.hidden=false;hide();return;}
    warn.hidden=true;
    g('o-hero-l').textContent=r.hero[0]; g('o-main').textContent=r.hero[1];
    var rows=r.rows.map(function(x){return '<div class="calc-row"><span>'+x[0]+'</span><b>'+x[1]+'</b></div>';});
    if(r.note&&r.note.length){rows=rows.concat(r.note.map(function(t){return '<p class="calc-hint">'+t+'</p>';}));}
    g('o-rows').innerHTML=rows.join('');
    var t=g('o-table');
    if(r.table){t.innerHTML='<h3 style="margin-top:20px">'+r.table.title+'</h3><div class="calc-out single-col"><table class="calc-table statetable"><thead><tr>'+r.table.head.map(function(h){return '<th>'+h+'</th>';}).join('')+'</tr></thead><tbody>'+r.table.rows.map(function(row){return '<tr>'+row.map(function(c,i){return '<td data-label="'+r.table.head[i]+'">'+c+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';}else{t.innerHTML='';}
    g('c-out').hidden=false;
  });
  SPEC.fields.concat(SPEC.selects).forEach(function(f){var e=g(f.id);e.addEventListener('input',hide);e.addEventListener('change',hide);});
})();
