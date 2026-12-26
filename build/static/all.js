(function(){
var L=LL,$=L.$,f=$('#af'),q=$('#q'),u=new URLSearchParams(location.search),MORE={여행:'여행 떠나 휴가',돈:'저축 연금 보험 통장 신용 청약 세금',운동:'근력 걷기 체력 완주',부모님:'부모 가족 조부모 양가'};
if(u.get('q'))q.value=u.get('q').slice(0,40);L.$$('select',f).forEach(function(s){var v=u.get(s.name);if(v&&[].some.call(s.options,function(o){return o.value===v}))s.value=v});
function run(){
  var w=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0,s=L.$$('select',f);
  L.$$('#res li').forEach(function(li){var x=L.by[li.dataset.id],t=(x.t+' '+x.y+' '+x.h.join(' ')+' '+x.th+' '+L.st[x.s].n).toLowerCase();
    var ok=w.every(function(k){return t.indexOf(k)>=0||(MORE[k]||'').split(' ').some(function(m){return m&&x.t.indexOf(m)>=0})})&&s.every(function(e){return!e.value||(e.name==='with'?x.wi.split(',').indexOf(e.value)>=0:x[{stage:'s',kind:'k',cost:'c',diff:'d',theme:'th'}[e.name]]===e.value)});li.hidden=!ok;if(ok)n++});
  $('#n').textContent=n+'개';$('#none').hidden=!!n;
  var p=new URLSearchParams();if(q.value.trim())p.set('q',q.value.trim());s.forEach(function(e){if(e.value)p.set(e.name,e.value)});try{history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:''))}catch(e){}
}
f.oninput=run;f.onsubmit=function(e){e.preventDefault();run()};$('#clr').onclick=function(){f.reset();q.value='';L.$$('select',f).forEach(function(s){s.value=''});run()};
run();
})();
