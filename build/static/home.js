(function(){
var L=LL,$=L.$,f=$('#finder'),me=L.get('lifelist_stage','');
function mark(k){L.$$('.line li').forEach(function(x){x.classList.toggle('me',x.dataset.s===k)})}
function show(k){
  var s=L.st[k],box=$('#found');if(!s)return;box.hidden=false;box.dataset.s=k;
  box.innerHTML='<p>지금은 <strong>'+L.esc(s.n)+'</strong> 목록이 잘 맞아요. '+L.esc(s.why)+'</p><div class="row"><a class="btn sm" href="categories/'+k+'.html">15가지 보기</a><button type="button" class="btn sub sm" id="t3">추천 3개 담기</button><a class="btn sub sm" href="paths.html">다른 삶의 길</a></div>';
  $('#t3').onclick=function(){var n=L.add(s.top);L.toast(n>0?n+'개를 담았어요':'이미 모두 담겨 있어요','보러 가기','mypage.html')};mark(k);steps();
}
f.onsubmit=function(e){e.preventDefault();var a=+$('#age').value||0,v=$('#sit').value,k;
  if(v==='work')k=a&&a>=30?'pre-marriage':'early-career';else if(v)k=v;
  else if(!a){$('#age').focus();L.toast('나이나 상황 중 하나를 알려주세요');return}
  else k=a<20?'teen':a<25?'university':a<30?'early-career':a<38?'pre-marriage':a<50?'parenting':a<60?'empty-nest':'retirement';
  me=k;L.set('lifelist_stage',k);show(k)};
var cur=null;
function pick(){var ids=L.load().map(function(x){return x.id}),a=L.D.items.filter(function(x){return(!me||x.s===me)&&ids.indexOf(x.i)<0&&x!==cur});if(!a.length)a=L.D.items;
  cur=a[Math.floor(Math.random()*a.length)];var p=$('#pick');p.dataset.s=cur.s;p.innerHTML='<span class="top3">'+L.esc(L.st[cur.s].n)+'</span><h3>'+L.esc(cur.t)+'</h3><p>'+L.esc(cur.y)+'</p><div class="row"><button type="button" class="add" data-id="'+cur.i+'"></button><a class="btn sub sm" href="'+L.url(cur)+'">방법 보기</a><button type="button" class="btn sub sm" id="again">다시 뽑기</button></div>';$('#again').onclick=pick;L.sync()}
function steps(){var a=L.load(),b=$('#steps3');if(!b||L.get('lifelist_guide','')==='off'){if(b)b.hidden=true;return}var ok=[!!me,a.length>=3,a.some(function(x){return x.due})];
  L.$$('li',b).forEach(function(li,i){li.classList.toggle('ok',ok[i]);$('b',li).textContent=ok[i]?'✓':i+1});b.hidden=ok.every(Boolean)}
$('#hideg').onclick=function(){L.set('lifelist_guide','off');steps()};
document.addEventListener('ll:change',steps);
if(L.st[me])show(me);steps();pick();
})();
