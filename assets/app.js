/* 모든 페이지 공통: 저장, 담기, 광고 동의, 화면 설정 */
(function(){
var D=window.LLD,B=document.body,R=B.dataset.root||'',H=document.documentElement,KEY='lifelist_my_items';
var $=function(q,e){return(e||document).querySelector(q)},$$=function(q,e){return[].slice.call((e||document).querySelectorAll(q))};
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function get(k,d){try{var v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}}
function set(k,v){try{v===null?localStorage.removeItem(k):localStorage.setItem(k,v);return true}catch(e){return false}}
function load(){try{var a=JSON.parse(localStorage.getItem(KEY));return Array.isArray(a)?a.filter(function(x){return x&&typeof x==='object'&&x.id&&x.title}):[]}catch(e){return[]}}
function save(a){var ok=set(KEY,JSON.stringify(a));if(!ok)toast('이 브라우저에서는 저장할 수 없어요');count();return ok}
var by={};D.items.forEach(function(x){by[x.i]=x});
var st={};D.stages.forEach(function(x){st[x.k]=x});
function icon(n){return'<svg class="i" aria-hidden="true"><use href="#i-'+n+'"/></svg>'}
function toast(t,act,fn){
  $$('.toast').forEach(function(x){x.remove()});
  var e=document.createElement('div');e.className='toast np';e.setAttribute('role','status');
  var s=document.createElement('span');s.textContent=t;e.appendChild(s);
  if(act){var b=document.createElement(typeof fn==='string'?'a':'button');b.textContent=act;if(typeof fn==='string')b.href=fn;else{b.type='button';b.onclick=function(){e.remove();fn()}}e.appendChild(b)}
  B.appendChild(e);setTimeout(function(){e.remove()},act?6500:2600);
}
function count(){var n=load().filter(function(x){return!x.done}).length;$$('[data-count]').forEach(function(e){e.textContent=n>99?'99+':n;e.hidden=!n})}
/* 저장 항목 만들기. 예전에 쓰던 칸 이름을 그대로 유지합니다 */
function make(x,y){return{id:x.i,title:x.t,category:x.s,categoryName:st[x.s].n,emoji:st[x.s].e,cost:x.c,difficulty:x.d,year:y||new Date().getFullYear(),priority:'중',done:false,custom:false,createdAt:Date.now(),won:x.w,steps:x.h.map(function(t){return{t:t,d:false}})}}
function has(id){return load().some(function(x){return x.id===id})}
function add(ids){var a=load(),n=0;ids.forEach(function(i){if(by[i]&&!a.some(function(x){return x.id===i})){a.push(make(by[i]));n++}});if(n&&!save(a))return -1;sync();return n}
function sync(){var ids=load().map(function(x){return x.id});$$('.add[data-id]').forEach(function(b){var on=ids.indexOf(b.dataset.id)>=0;b.setAttribute('aria-pressed',on);b.textContent=on?'담음':'담기';b.setAttribute('aria-label',(by[b.dataset.id]||{t:''}).t+(on?' 담음, 누르면 빼기':' 내 리스트에 담기'))});count();document.dispatchEvent(new Event('ll:change'))}
document.addEventListener('click',function(e){
  var b=e.target.closest('.add[data-id]'),p=e.target.closest('[data-pack]');
  if(b){var id=b.dataset.id,a=load(),i=a.findIndex(function(x){return x.id===id});
    if(i>=0){var old=a.splice(i,1)[0];if(!save(a))return;sync();toast('리스트에서 뺐어요','되돌리기',function(){var c=load();if(!has(id)){c.splice(i,0,old);save(c)}sync()})}
    else if(add([id])>0)toast('내 리스트에 담았어요','보러 가기',R+'mypage.html')}
  if(p){var n=add(D.packs[p.dataset.pack]);if(n>0)toast(n+'개를 담았어요','보러 가기',R+'mypage.html');else if(n===0)toast('이미 모두 담겨 있어요','보러 가기',R+'mypage.html')}
});
/* 화면 설정 */
var tb=$('#themeBtn'),bb=$('#bigBtn');
tb.onclick=function(){var t=H.dataset.theme==='dark'?'light':'dark';H.dataset.theme=t;set('lifelist_theme',t);tb.setAttribute('aria-pressed',t==='dark')};tb.setAttribute('aria-pressed',H.dataset.theme==='dark');
bb.onclick=function(){if(H.dataset.big){delete H.dataset.big;set('lifelist_big',null)}else{H.dataset.big=1;set('lifelist_big','1')}bb.setAttribute('aria-pressed',!!H.dataset.big)};bb.setAttribute('aria-pressed',!!H.dataset.big);
/* 광고와 쿠키: 고르기 전에는 비맞춤 광고만, 거부하면 광고 코드를 부르지 않습니다 */
var CK='lifelist_cookie_consent',con=get(CK,'');if(con!=='accepted'&&con!=='declined')con='';
function ads(){if(!('ads' in B.dataset)||con==='declined'||$('#adsjs'))return;window.adsbygoogle=window.adsbygoogle||[];if(con!=='accepted')window.adsbygoogle.requestNonPersonalizedAds=1;var s=document.createElement('script');s.id='adsjs';s.async=true;s.crossOrigin='anonymous';s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2557338953436433';document.head.appendChild(s)}
if(!con){var c=document.createElement('div');c.id='ck';c.className='np';c.setAttribute('role','region');c.setAttribute('aria-label','쿠키 안내');c.innerHTML='<span>광고에 쿠키를 사용해요. <a href="'+R+'privacy.html">자세히</a></span><button type="button" class="btn sub sm" data-v="declined">거부</button><button type="button" class="btn sub sm" data-v="accepted">동의</button>';B.appendChild(c);
  c.onclick=function(e){var v=e.target.dataset.v;if(!v)return;set(CK,v);var had=$('#adsjs');con=v;c.remove();if(had)location.reload();else ads()}}
ads();var cr=$('#cookieReset');if(cr)cr.onclick=function(){set(CK,null);location.reload()};
/* 시기별 페이지 거르기 */
var fil=$('#fil');if(fil){var fs=$$('select',fil),run=function(){var n=0;$$('.sec').forEach(function(s){var m=0;$$('.item',s).forEach(function(li){var ok=fs.every(function(f){return!f.value||li.dataset[f.name].split(',').indexOf(f.value)>=0});li.hidden=!ok;if(ok)m++});s.hidden=!m;n+=m});$('output',fil).textContent=n+'개 보는 중';$('#none').hidden=!!n;$('#rs').hidden=fs.every(function(f){return!f.value})},clr=function(){fs.forEach(function(f){f.value=''});run()};fil.onchange=run;$$('[data-clear]').forEach(function(b){b.onclick=clr});run();
  var open=function(){var t=location.hash&&document.getElementById(location.hash.slice(1));if(t&&t.classList.contains('item')){clr();$('details',t).open=true;t.scrollIntoView()}};open();addEventListener('hashchange',open)}
window.LL={D:D,R:R,$:$,$$:$$,esc:esc,get:get,set:set,load:load,save:save,by:by,st:st,icon:icon,toast:toast,add:add,has:has,sync:sync,make:make,url:function(x){return R+(x.u?'items/'+x.i+'.html':'categories/'+x.s+'.html#'+x.i)}};
sync();
if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();
