// 공유 이미지와 앱 아이콘 만들기
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const R=path.resolve(__dirname,'..'),{cards,sprite}=JSON.parse(fs.readFileSync(__dirname+'/og.json')),tmp=fs.mkdtempSync('/tmp/og-');
const COL={'':['#2B2620','#F5F1E8'],teen:['#0B6B75','#E1F1F2'],university:['#2B6E53','#E3F1E9'],'early-career':['#8F4E0E','#FAEBD9'],'pre-marriage':['#97386C','#F9E6EF'],newlywed:['#B03A2E','#FBE6E2'],parenting:['#7D5A00','#FAF0CF'],'empty-nest':['#4A6B22','#ECF3DE'],retirement:['#44518F','#E7EAF6']};
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const mark=(r,p)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="${r}" fill="#2B2620"/><g fill="none" stroke-linecap="round" stroke-linejoin="round" transform="translate(32 32) scale(${p}) translate(-32 -32)"><path d="M14 46h36" stroke="#6B6257" stroke-width="4"/><circle cx="16" cy="46" r="4.500" fill="#C9A227"/><circle cx="48" cy="46" r="4.500" fill="#C9A227"/><path d="M20 27l9 9 17-21" stroke="#FF8A5C" stroke-width="7"/></g></svg>`;
(async()=>{
 const b=await chromium.launch(),font='file://'+R+'/assets/fonts/fonts.css';
 const html=`<link rel=stylesheet href="${font}"><style>*{box-sizing:border-box}body{margin:0;font-family:'Pretendard Variable';word-break:keep-all;letter-spacing:-.03em}.c{width:1200px;height:630px;padding:72px 80px;display:flex;flex-direction:column;position:relative}.c svg.i{width:150px;height:150px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}.h{font-size:76px;font-weight:800;line-height:1.25;margin:auto 0 18px;color:#2B2620;text-wrap:balance}.s{font-size:34px;font-weight:600}.b{position:absolute;right:80px;top:84px;font-size:34px;font-weight:800;color:#2B2620}</style>${sprite}`+cards.map(c=>`<div class=c style="background:${COL[c[3]][1]};color:${COL[c[3]][0]}"><svg class=i><use href="#i-${c[3]||'my'}"/></svg><div class=b>라이프리스트</div><div class=h>${esc(c[1])}</div><div class=s>${esc(c[2])}</div></div>`).join('');
 fs.writeFileSync(tmp+'/og.html','<!doctype html><meta charset=utf-8>'+html);
 const p=await b.newPage({viewport:{width:1200,height:630}});await p.goto('file://'+tmp+'/og.html');await p.evaluate(()=>document.fonts.ready);
 fs.mkdirSync(R+'/assets/og',{recursive:true});const el=await p.$$('.c');
 for(let i=0;i<el.length;i++)await el[i].screenshot({path:`${R}/assets/og/${cards[i][0]}.jpg`,type:'jpeg',quality:82});
 fs.mkdirSync(R+'/assets/img',{recursive:true});fs.writeFileSync(R+'/assets/img/favicon.svg',mark(14,1));
 for(const [n,z,r,s] of [['icon-192',192,14,1],['icon-512',512,14,1],['icon-maskable-512',512,0,.75],['apple-touch-icon',180,0,.9]]){await p.setViewportSize({width:z,height:z});await p.setContent(`<style>body{margin:0}svg{display:block;width:${z}px}</style>`+mark(r,s));await p.screenshot({path:`${R}/assets/img/${n}.png`,omitBackground:true})}
 await b.close();fs.rmSync(tmp,{recursive:true});console.log(cards.length+'장');
})();
