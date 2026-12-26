(function(){
var L=LL,$=L.$,esc=L.esc,NOW=new Date().getFullYear(),view=NOW,open={},review=false;
function hydrate(x){if(!Array.isArray(x.steps))x.steps=L.by[x.id]?L.by[x.id].h.map(function(t){return{t:t,d:false}}):[];if(typeof x.won!=='number')x.won=L.by[x.id]?L.by[x.id].w:0;return x}
function all(){return L.load().map(hydrate)}
function upd(id,fn){var a=all();a.forEach(function(x){if(x.id===id)fn(x)});L.save(a)}
function restore(s){L.save(s);L.sync();draw()}
function dday(s){if(!/^\d{4}-\d\d-\d\d$/.test(s||''))return null;var p=s.split('-'),t=new Date();return Math.round((Date.UTC(+p[0],p[1]-1,+p[2])-Date.UTC(t.getFullYear(),t.getMonth(),t.getDate()))/864e5)}
function dtxt(n){return n===0?'오늘':n>0?'D-'+n:-n+'일 지남'}
function man(n){n=Math.round(n*10)/10;return n>=10000?Math.floor(n/10000)+'억'+(n%10000?' '+Math.round(n%10000).toLocaleString()+'만':'')+' 원':n?n.toLocaleString()+'만 원':'0원'}
function years(a){var y=[NOW,NOW+1];a.forEach(function(x){if(y.indexOf(x.year)<0)y.push(x.year)});return y.sort(function(p,q){return p-q})}
function yopts(sel){var o=[],i;for(i=NOW-1;i<=NOW+10;i++)o.push(i);if(o.indexOf(sel)<0)o.push(sel);o.sort(function(a,b){return a-b});return o.map(function(y){return'<option value="'+y+'"'+(y===sel?' selected':'')+'>'+y+'년</option>'}).join('')+'<option value="etc">다른 연도 쓰기</option>'}
var PR={상:0,중:1,하:2};
function sort(a){return a.sort(function(x,y){return(x.done-y.done)||((PR[x.priority]||0)-(PR[y.priority]||0))||((x.due||'9999')<(y.due||'9999')?-1:(x.due||'9999')>(y.due||'9999')?1:0)||(x.createdAt||0)-(y.createdAt||0)})}
function row(x){
  var s=L.st[x.category],d=x.done?null:dday(x.due),dn=x.steps.filter(function(t){return t.d}).length,i=esc(x.id),src=L.by[x.id];
  return'<li data-id="'+i+'" data-s="'+esc(x.category)+'" class="'+(x.done?'done':'')+'"><div class="sw" aria-hidden="true"></div><div class="face"><div class="head"><button type="button" class="ck" role="checkbox" aria-checked="'+!!x.done+'" aria-label="'+esc(x.title)+' 완료"><i>✓</i></button><div><div class="t">'+esc(x.title)+'</div><div class="m">'+(d!==null?'<span class="dd">'+dtxt(d)+'</span>':'')+'<span>'+esc(s?s.n:'직접 추가')+'</span>'+(x.priority==='상'?'<span>먼저 할 일</span>':'')+(x.steps.length?'<span>단계 '+dn+'/'+x.steps.length+'</span>':'')+(x.won?'<span>'+man(x.won)+'</span>':'')+(view==='all'?'<span>'+x.year+'년</span>':'')+(x.done&&x.doneAt?'<span>'+esc(x.doneAt)+' 완료</span>':'')+(x.note?'<span>“'+esc(x.note)+'”</span>':'')+'</div></div></div>'+
  '<details'+(open[x.id]?' open':'')+'><summary>'+(x.done?'소감 남기기':'날짜와 단계')+'</summary><div class="ed">'+
  '<label>목표 날짜<input type="date" data-f="due" value="'+esc(x.due||'')+'"></label><label>연도<select data-f="year">'+yopts(x.year)+'</select></label><label>우선순위<select data-f="priority">'+['상','중','하'].map(function(p){return'<option'+(x.priority===p?' selected':'')+'>'+p+'</option>'}).join('')+'</select></label><label>예산(만 원)<input type="number" min="0" max="100000" step="1" inputmode="numeric" data-f="won" value="'+(x.won||0)+'"></label>'+
  '<div class="w"><span class="lab">작은 단계</span><ul class="st">'+x.steps.map(function(t,n){return'<li><label><input type="checkbox" data-step="'+n+'"'+(t.d?' checked':'')+'>'+esc(t.t)+'</label></li>'}).join('')+'</ul><form class="row" data-newstep><label class="sr" for="ns-'+i+'">새 단계</label><input type="text" id="ns-'+i+'" maxlength="60" placeholder="단계 하나 더 쓰기"><button class="btn sub sm">추가</button></form></div>'+
  '<label class="w">한 줄 소감<input type="text" maxlength="100" data-f="note" value="'+esc(x.note||'')+'" placeholder="해보니 어땠나요?"></label>'+
  '<div class="w row"><button type="button" class="btn sub sm" data-a="ics">달력에 저장</button>'+(x.done?'':'<button type="button" class="btn sub sm" data-a="next">내년으로</button>')+(src?'<a class="btn sub sm" href="'+L.url(src)+'">방법 보기</a>':'')+'<button type="button" class="btn sub sm" data-a="del">삭제</button></div></div></details></div></li>'}
function draw(){
  var a=all(),l=sort(a.filter(function(x){return view==='all'||x.year===view})),dn=l.filter(function(x){return x.done}).length,left=l.filter(function(x){return!x.done}),sum=left.reduce(function(s,x){return s+(+x.won||0)},0);
  $('#tabs').innerHTML='<button type="button" data-y="all" aria-pressed="'+(view==='all')+'">전체</button>'+years(a).map(function(y){return'<button type="button" data-y="'+y+'" aria-pressed="'+(view===y)+'">'+y+'년</button>'}).join('');
  $('#lt').textContent=view==='all'?'전체 라이프리스트':view+'년 라이프리스트';
  var pc=l.length?Math.round(dn/l.length*100):0,mo=view===NOW?12-new Date().getMonth():view>NOW?12*(view-NOW)+12-new Date().getMonth():0;
  $('#sum').hidden=!l.length;$('#sum').innerHTML='<div><span>해낸 것</span><b>'+dn+' / '+l.length+'</b><div class="pb" role="img" aria-label="'+pc+'% 완료"><i style="width:'+pc+'%"></i></div></div><div><span>남은 것의 예산</span><b>'+man(sum)+'</b></div><div><span>'+(view===NOW||view>NOW?'연말까지 매달 모으면':'가장 가까운 날짜')+'</span><b>'+(view!=='all'&&view>=NOW?man(Math.ceil(sum/mo)):(function(){var n=left.map(function(x){return dday(x.due)}).filter(function(d){return d!==null&&d>=0}).sort(function(p,q){return p-q})[0];return n===undefined?'없음':dtxt(n)})())+'</b></div>';
  $('#list').innerHTML=l.map(row).join('');
  $('#empty').hidden=!!l.length;$('#empty p').textContent=a.length?(view==='all'?'':view+'년에는 아직 담은 것이 없어요.'):'아직 담은 것이 없어요. 마음 가는 것 세 개면 충분해요.';
  $('#tools').hidden=!a.length;$('#hint').hidden=!l.length||!matchMedia('(pointer:coarse)').matches;
  var g=L.D.stages.map(function(s){var m=a.filter(function(x){return x.category===s.k});return{s:s,n:m.length,d:m.filter(function(x){return x.done}).length}}).filter(function(x){return x.n});
  $('#stat').hidden=!g.length;$('#bars').innerHTML=g.map(function(x){return'<div data-s="'+x.s.k+'"><span>'+esc(x.s.n)+'</span><div class="pb" aria-hidden="true"><i style="width:'+x.d/x.n*100+'%"></i></div><span>'+x.d+' / '+x.n+'</span></div>'}).join('');
  drawReview(a);
}
function drawReview(a){
  var b=$('#rev');b.hidden=!review;if(!review)return;var y=view==='all'?NOW:view,m=a.filter(function(x){return x.year===y}),ok=m.filter(function(x){return x.done}),no=m.filter(function(x){return!x.done});
  b.innerHTML='<h2>'+y+'년 돌아보기</h2><p><b>해낸 것 '+ok.length+'개.</b> '+(ok.length?ok.map(function(x){return esc(x.title)}).join(', '):'아직 없어요. 목록에 없던 일 중에 해낸 것이 있다면 직접 추가해보세요.')+'</p>'+(no.length?'<p><b>남은 것 '+no.length+'개.</b> '+(y+1)+'년으로 넘길 것만 고르세요. 두 해 넘게 미뤘다면 놓아줘도 괜찮아요.</p><ul class="st">'+no.map(function(x){return'<li><label><input type="checkbox" value="'+esc(x.id)+'">'+esc(x.title)+'</label></li>'}).join('')+'</ul><div class="row"><button type="button" class="btn sm" data-r="go">고른 것 '+(y+1)+'년으로 넘기기</button><button type="button" class="btn sub sm" data-r="drop">고른 것 놓아주기</button></div>':m.length?'<p>모두 해냈어요. 내년에는 무엇을 해볼까요?</p>':'');
  b.onclick=function(e){var r=e.target.dataset.r;if(!r)return;var ids=L.$$('input:checked',b).map(function(i){return i.value});if(!ids.length){L.toast('먼저 항목을 골라주세요');return}var old=L.load(),n=all();
    if(r==='go')n.forEach(function(x){if(ids.indexOf(x.id)>=0){x.year=y+1;delete x.due}});else n=n.filter(function(x){return ids.indexOf(x.id)<0});L.save(n);L.sync();draw();L.toast(ids.length+'개를 '+(r==='go'?'넘겼어요':'놓아줬어요'),'되돌리기',function(){restore(old)})}
}
function done(id,li){var old=L.load(),on;upd(id,function(x){x.done=!x.done;on=x.done;if(on){var t=new Date();x.doneAt=t.getFullYear()+'.'+(t.getMonth()+1)+'.'+t.getDate()}else delete x.doneAt});
  if(on&&li){li.classList.add('done');var s=document.createElement('div');s.className='stamp';s.textContent='해냈어요';li.appendChild(s);setTimeout(function(){L.sync();draw()},matchMedia('(prefers-reduced-motion:reduce)').matches?0:1100);L.toast('축하해요! 한 줄 소감도 남겨보세요','되돌리기',function(){restore(old)})}else{L.sync();draw()}}
function next(id){var old=L.load(),y;upd(id,function(x){x.year=Math.max(NOW,x.year)+1;y=x.year;delete x.due});L.sync();draw();L.toast(y+'년으로 넘겼어요','되돌리기',function(){restore(old)})}
function del(id){var old=L.load();L.save(old.filter(function(x){return x.id!==id}));L.sync();draw();L.toast('삭제했어요','되돌리기',function(){restore(old)})}
function dl(name,blob){var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)}
function ics(x){
  if(dday(x.due)===null){open[x.id]=1;draw();var f=$('li[data-id="'+CSS.escape(x.id)+'"] [data-f=due]');if(f)f.focus();L.toast('먼저 목표 날짜를 정해주세요');return}
  var e=function(s){return String(s).replace(/([\\;,])/g,'\\$1').replace(/\r?\n/g,'\\n')},p=x.due.split('-'),n=new Date(Date.UTC(+p[0],p[1]-1,+p[2]+1)).toISOString().slice(0,10).replace(/-/g,''),fold=function(l){var o='',c=0;Array.from(l).forEach(function(ch){var b=new TextEncoder().encode(ch).length;if(c+b>72){o+='\r\n ';c=1}o+=ch;c+=b});return o};
  dl('lifelist.ics',new Blob([['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//lifelist//KO','BEGIN:VEVENT','UID:'+e(x.id)+'@lifelist-bucketlist','DTSTAMP:'+new Date().toISOString().replace(/[-:]|\.\d+/g,''),'DTSTART;VALUE=DATE:'+p.join(''),'DTEND;VALUE=DATE:'+n,'SUMMARY:'+e(x.title),'DESCRIPTION:'+e(x.steps.map(function(t){return'- '+t.t}).join('\n')),'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+e(x.title),'TRIGGER:-P1D','END:VALARM','END:VEVENT','END:VCALENDAR'].map(fold).join('\r\n')+'\r\n'],{type:'text/calendar;charset=utf-8'}));L.toast('달력 파일을 저장했어요. 열면 일정에 추가돼요')}
/* 누르기와 고치기 */
$('#tabs').onclick=function(e){var y=e.target.dataset.y;if(y){view=y==='all'?'all':+y;draw()}};
var ul=$('#list');
ul.addEventListener('click',function(e){var li=e.target.closest('li[data-id]');if(!li)return;var id=li.dataset.id,a=e.target.dataset.a;if(e.target.closest('.ck'))done(id,li);else if(a==='del')del(id);else if(a==='next')next(id);else if(a==='ics')ics(all().filter(function(x){return x.id===id})[0])});
ul.addEventListener('toggle',function(e){var li=e.target.closest('li[data-id]');if(li)open[li.dataset.id]=e.target.open},true);
ul.addEventListener('change',function(e){var li=e.target.closest('li[data-id]'),t=e.target;if(!li)return;var id=li.dataset.id,f=t.dataset.f;
  if(t.dataset.step){upd(id,function(x){x.steps[+t.dataset.step].d=t.checked});draw();return}
  if(f==='year'&&t.value==='etc'){var n=document.createElement('input');n.type='number';n.min=1950;n.max=2130;n.value=NOW+11;n.dataset.f='year';n.setAttribute('aria-label','연도');t.replaceWith(n);n.focus();return}
  if(!f)return;upd(id,function(x){if(f==='year'){var y=Math.round(+t.value);if(y>=1950&&y<=2130)x.year=y}else if(f==='won')x.won=Math.min(100000,Math.max(0,Math.round(+t.value||0)));else if(f==='due'){if(dday(t.value)===null)delete x.due;else{x.due=t.value;x.year=+t.value.slice(0,4)}}else x[f]=t.value.trim()});
  L.sync();draw();if(f==='year'||f==='due')L.toast('저장했어요')});
ul.addEventListener('submit',function(e){e.preventDefault();var li=e.target.closest('li[data-id]'),v=$('input',e.target).value.trim();if(!v)return;upd(li.dataset.id,function(x){if(x.steps.length<20)x.steps.push({t:v,d:false})});draw()});
/* 밀기: 오른쪽 완료, 왼쪽 내년으로 */
var g=null;
ul.addEventListener('pointerdown',function(e){var h=e.target.closest('.head');if(!h||e.pointerType==='mouse'||e.target.closest('.ck'))return;g={x:e.clientX,y:e.clientY,li:h.closest('li'),dx:0}});
ul.addEventListener('pointermove',function(e){if(!g)return;var dx=e.clientX-g.x;if(!g.on&&Math.abs(dx)<12)return;if(!g.on&&Math.abs(e.clientY-g.y)>Math.abs(dx)){g=null;return}g.on=1;g.dx=Math.max(-140,Math.min(140,dx));var dn=g.li.classList.contains('done'),s=$('.sw',g.li);if(dn&&g.dx<0)g.dx=0;$('.face',g.li).style.transform='translateX('+g.dx+'px)';s.className='sw '+(g.dx>0?'r':'l');s.textContent=g.dx>0?(dn?'다시 하기':'완료'):'내년으로'});
function end(e){if(!g)return;var h=g;g=null;$('.face',h.li).style.transform='';if(e.type==='pointerup'){if(h.dx>80)done(h.li.dataset.id,h.li);else if(h.dx<-80)next(h.li.dataset.id)}}
ul.addEventListener('pointerup',end);ul.addEventListener('pointercancel',end);
/* 직접 추가 */
$('#cy').innerHTML=yopts(NOW).replace(/<option value="etc".*$/,'');
$('#cf').onsubmit=function(e){e.preventDefault();var t=$('#ct').value.trim();if(!t)return;var a=all(),y=+$('#cy').value;a.push({id:'custom-'+Date.now(),title:t,category:'',categoryName:'',emoji:'📌',cost:'',difficulty:'',year:y,priority:$('#cp').value,done:false,custom:true,createdAt:Date.now(),won:0,steps:[]});if(!L.save(a))return;$('#ct').value='';view=y;L.sync();draw();L.toast('추가했어요')};
/* 도구 */
$('#revb').onclick=function(){review=!review;this.setAttribute('aria-expanded',review);draw();if(review)$('#rev').scrollIntoView({block:'nearest'})};
$('#prt').onclick=function(){print()};
$('#img').onclick=function(){var btn=this,l=sort(all().filter(function(x){return view==='all'||x.year===view}));if(!l.length){L.toast('보고 있는 연도에 담은 것이 없어요');return}
  var W=1080,n=Math.min(9,l.length),F='"Pretendard Variable",Pretendard,sans-serif',ttl=(view==='all'?'나의':view+'년 나의')+' 라이프리스트',txt=ttl+l.map(function(x){return x.title}).join('')+'해낸 것0123456789/외개더lifelist-bucketlist.vercel.app';btn.disabled=true;
  Promise.all([500,700,800].map(function(w){return document.fonts.load(w+' 44px '+F,txt)})).catch(function(){}).then(function(){
    var c=document.createElement('canvas'),x=c.getContext('2d');c.width=W;c.height=1350;x.fillStyle='#FDFBF7';x.fillRect(0,0,W,1350);x.fillStyle='#B9441A';x.fillRect(80,96,64,10);x.fillStyle='#2B2620';x.font='800 72px '+F;x.fillText(ttl,80,200);x.font='500 36px '+F;x.fillStyle='#645D53';x.fillText('해낸 것 '+l.filter(function(i){return i.done}).length+' / '+l.length,80,262);
    l.slice(0,n).forEach(function(i,k){var y=370+k*96;x.lineWidth=5;x.strokeStyle=i.done?'#2B6E53':'#2B2620';x.beginPath();x.arc(104,y-14,24,0,7);if(i.done){x.fillStyle='#2B6E53';x.fill()}x.stroke();if(i.done){x.strokeStyle='#fff';x.beginPath();x.moveTo(93,y-14);x.lineTo(101,y-5);x.lineTo(116,y-24);x.stroke()}x.font='700 44px '+F;x.fillStyle=i.done?'#645D53':'#2B2620';var t=i.title;while(x.measureText(t).width>830&&t.length>2)t=t.slice(0,-2)+'…';x.fillText(t,156,y)});
    x.font='500 32px '+F;x.fillStyle='#645D53';if(l.length>n)x.fillText('외 '+(l.length-n)+'개 더',156,370+n*96);x.fillText('lifelist-bucketlist.vercel.app',80,1286);
    c.toBlob(function(b){btn.disabled=false;var f=new File([b],'lifelist.png',{type:'image/png'});if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f]}).catch(function(e){if(e.name!=='AbortError')dl('lifelist.png',b)});else{dl('lifelist.png',b);L.toast('이미지를 저장했어요')}})})};
/* 백업 */
function pack(){return JSON.stringify({app:'lifelist',v:1,items:all()})}
$('#bf').onclick=function(){var t=new Date();dl('lifelist-'+t.getFullYear()+('0'+(t.getMonth()+1)).slice(-2)+('0'+t.getDate()).slice(-2)+'.json',new Blob([pack()],{type:'application/json'}));L.toast('백업 파일을 저장했어요')};
$('#bc').onclick=function(){var b=new TextEncoder().encode(pack()),s='';b.forEach(function(c){s+=String.fromCharCode(c)});var code='LL1.'+btoa(s),box=$('#code');box.value=code;(navigator.clipboard?navigator.clipboard.writeText(code):Promise.reject()).then(function(){L.toast('코드를 복사했어요. 다른 기기에서 붙여 넣으세요')},function(){box.focus();box.select();L.toast('칸 안의 코드를 길게 눌러 복사하세요')})};
function clean(x){
  if(!x||typeof x!=='object'||typeof x.title!=='string'||!x.title.trim()||x.id==null)return null;var S=function(v,n){return typeof v==='string'?v.slice(0,n):''},y=Math.round(+x.year);
  var o={id:S(String(x.id),60),title:x.title.trim().slice(0,100),category:L.st[x.category]?x.category:'',categoryName:S(x.categoryName,30),emoji:S(x.emoji,8),cost:S(x.cost,10),difficulty:S(x.difficulty,10),year:y>=1950&&y<=2130?y:NOW,priority:x.priority in PR?x.priority:'중',done:x.done===true,custom:!!x.custom,createdAt:+x.createdAt||Date.now(),won:Math.min(100000,Math.max(0,Math.round(+x.won||0)))};
  if(Array.isArray(x.steps))o.steps=x.steps.slice(0,20).filter(function(t){return t&&typeof t.t==='string'}).map(function(t){return{t:t.t.slice(0,60),d:t.d===true}});
  if(dday(x.due)!==null)o.due=x.due;if(x.note)o.note=S(x.note,100);if(x.doneAt)o.doneAt=S(x.doneAt,12);return o}
function imp(t){var j,a;try{t=t.trim();if(t.indexOf('LL1.')===0){var b=atob(t.slice(4).replace(/\s/g,''));t=new TextDecoder().decode(Uint8Array.from(b,function(c){return c.charCodeAt(0)}))}j=JSON.parse(t);a=(Array.isArray(j)?j:j.items).slice(0,1000).map(clean).filter(Boolean)}catch(e){a=[]}
  if(!a.length){L.toast('라이프리스트 백업이 아니거나 내용이 잘렸어요');return}var old=L.load(),ids=a.map(function(x){return x.id});if(!L.save(old.filter(function(x){return ids.indexOf(x.id)<0}).concat(a)))return;L.sync();view='all';draw();L.toast(a.length+'개를 가져왔어요','되돌리기',function(){restore(old)})}
$('#bi').onclick=function(){var v=$('#code').value;if(!v.trim()){$('#code').focus();L.toast('백업 코드를 붙여 넣어주세요');return}imp(v)};
$('#fi').onchange=function(){var f=this.files[0];if(f)f.text().then(imp);this.value=''};
document.addEventListener('ll:change',draw);
addEventListener('storage',function(e){if(e.key==='lifelist_my_items')draw()});
draw();
})();
