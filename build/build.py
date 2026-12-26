#!/usr/bin/env python3
"""라이프리스트 정적 페이지 만들기. 실행: python3 build/build.py"""
import re,json,html,hashlib,sys
from pathlib import Path
from pages import ABOUT,CONTACT,PRIVACY,TERMS
B=Path(__file__).parent;ROOT=B.parent;C=B/'content'
URL='https://lifelist-bucketlist.vercel.app/';NAME='라이프리스트';MAIL='yjw2172@naver.com'
NAVER='b4bd838347d3848ed64c719cb22f2e0364b05d13';PUB='ca-pub-2557338953436433'
DATE='2026-12-26';DATEK='2026년 12월 26일'
esc=lambda s:html.escape(str(s),quote=True)
rd=lambda f:(C/f).read_text()
BASE=json.loads(rd('base.json'))
SRC={l.split('|')[0]:l.split('|')[1:] for l in rd('src.txt').splitlines() if l}
COST=['무료','저비용','중비용','고비용'];DIFF=['쉬움','보통','어려움']
WITH=[('혼자','혼자'),('친구','친구'),('부부','연인·부부'),('부모님','부모님'),('아이','아이')]
THEME=['여행','관계','배움','돈','건강','일상']
costof=lambda w:COST[0 if w==0 else 1 if w<=10 else 2 if w<=100 else 3]
wonk=lambda w:'0원' if not w else f'약 {w}만 원'
# ---------- 읽기 ----------
def sections(t):
    o={};k=None
    for l in t.splitlines():
        if l.startswith('@'):k=l[1:];o[k]=[]
        elif k is not None:o[k].append(l)
    return o
STAGES=[]
for l in rd('stages.txt').splitlines():
    k,short,when,age,e,top,why=l.split('|');b=BASE['stage'][k]
    STAGES.append(dict(k=k,short=short,when=when,age=age,e=e,top=top.split(','),why=why,**{x:b[x] for x in('title','h1','sub','intro','name')}))
SB={s['k']:s for s in STAGES}
ITEMS=[]
for t in('items1.txt','items2.txt','items3.txt'):
    for st,ls in sections(rd(t)).items():
        n={'f':0,'p':0};cur=None
        for l in ls:
            m=re.match(r'([fp])(\d+|\+)\|',l)
            if m:
                k=m[1];idx=n[k];n[k]+=1;assert m[2] in('+',str(idx)),l
                p=l.split('|')[1:];i=f"{st}-{'fading' if k=='f' else 'prep'}-{idx}";old=BASE['items'].get(i)
                assert (m[2]=='+')==(old is None),i
                cur=dict(i=i,s=st,k=k,w=int(p[0]),th=p[1],wi=p[2],du=p[3],t=old[0] if p[4]=='=' else p[4],d=DIFF[int(p[5])] if len(p)>5 else old[3],y=old[1] if old else '',src=[])
                cur['c']=costof(cur['w']);ITEMS.append(cur)
            elif l[:2]=='w ':cur['y']=l[2:]
            elif l[:2]=='h ':cur['h']=l[2:].split(';')
            elif l[:2]=='c ':cur['ca']=l[2:]
            elif l[:2]=='a ':cur['al']=l[2:]
            elif l[:2]=='n ':cur['nx']=l[2:].split(' ',1)
            elif l[:2]=='s ':cur['src']=l[2:].split(',')
IB={x['i']:x for x in ITEMS};DET=sections(rd('details.txt'))
for x in ITEMS:x['u']=x['i'] in DET
assert len(ITEMS)==120 and all(sum(x['s']==s['k'] for x in ITEMS)==15 for s in STAGES)
assert all(x['y'] and x['h'] and x['ca'] and (x.get('al') if x['k']=='f' else x['nx'][0] in IB) for x in ITEMS)
assert all(t in DET for s in STAGES for t in s['top']) and len(DET)==24
PACKS=[l.split('|') for l in rd('packs.txt').splitlines()]
GUIDES=[]
for t in('guides1.txt','guides2.txt'):
    for h,ls in sections(rd(t)).items():
        g,title,desc,cat,rel=h.split('|');GUIDES.append(dict(id=g,t=title,d=desc,c=cat,rel=rel.split(','),b=ls))
assert len(GUIDES)==15 and all(r in IB for g in GUIDES for r in g['rel'])
PATHS=[]
for h,ls in sections(rd('paths.txt')).items():
    p=h.split('|');PATHS.append(dict(id=p[0],t=p[1],d=p[2],it=p[3].split(','),n=p[4]))
assert all(i in IB for p in PATHS for i in p['it']) and all(i in IB for p in PACKS for i in p[3].split(','))
def inline(t,P=''):
    t=html.escape(t,quote=False);t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    return re.sub(r'\[(.+?)\]\((.+?)\)',lambda m:f'<a href="{P}{m[2]}">{m[1]}</a>',t)
def srcs(ks):return ' '.join(f'<a href="{esc(SRC[k][1])}" target="_blank" rel="noopener">{esc(SRC[k][0])}</a>' for k in ks)
def md(ls,P):
    o=[];i=0;src=[]
    while i<len(ls):
        l=ls[i];hit=0
        for pat,tag in((r'- ','ul'),(r'\d+\. ','ol'),(r'\|','t')):
            if re.match(pat,l):
                a=[];st=re.match(r'(\d+)',l)
                while i<len(ls) and re.match(pat,ls[i]):a.append(re.sub('^'+pat,'',ls[i]));i+=1
                if tag=='t':
                    r=[x.split('|') for x in a];o.append('<div class="tw"><table><thead><tr>'+''.join(f'<th scope="col">{inline(x,P)}</th>' for x in r[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{inline(x,P)}</td>' for x in y)+'</tr>' for y in r[1:])+'</tbody></table></div>')
                else:o.append(f'<{tag}'+(f' start="{st[1]}"' if tag=='ol' and st[1]!='1' else '')+'>'+''.join(f'<li>{inline(x,P)}</li>' for x in a)+f'</{tag}>')
                hit=1;break
        if hit:continue
        if l.startswith('## '):o.append(f'<h2>{inline(l[3:],P)}</h2>')
        elif l.startswith('SRC '):src=l[4:].split(',')
        elif l.strip():o.append(f'<p>{inline(l,P)}</p>')
        i+=1
    return '\n'.join(o),src
# ---------- 그림 ----------
ICON=dict(teen='<path d="M6 10a6 6 0 0 1 12 0v9a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/><path d="M10 4V3h4v1M9 14h6v7M9 10h6"/>',university='<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11.5V16c2 2 10 2 12 0v-4.500M22 9v6"/>',
 **{'early-career':'<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18M12 12v2.500"/>','pre-marriage':'<circle cx="12" cy="12" r="9"/><path d="M15.500 8.500l-2 5-5 2 2-5z"/>','empty-nest':'<path d="M3 11l9-7 9 7M5 10v10h14V10"/><path d="M12 17v-4M12 14c-2 0-3-1-3-2.500 2 0 3 .8 3 2.500zM12 14c2 0 3-1 3-2.500-2 0-3 .8-3 2.500z"/>'},
 newlywed='<circle cx="8.500" cy="14" r="5.500"/><circle cx="15.500" cy="14" r="5.500"/><path d="M6.500 5l2-2 2 2-2 2.500z"/>',parenting='<circle cx="8" cy="5.500" r="2.500"/><circle cx="17" cy="11" r="2"/><path d="M8 8v7M5 21l3-6 3 6M4 13l4-3 4 3 3 1M17 13v4M15 21l2-4 2 4"/>',retirement='<path d="M2 18h20M5 21h14M6 18a6 6 0 0 1 12 0M12 5V3M4.500 9L3 7.500M19.500 9L21 7.500"/>',
 fire='<path d="M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-2 1-3.500 2.500-5 .2 2 1 3 2 3.500C10 9 10.500 6 12 3z"/>',leaf='<path d="M12 21v-9M12 13C7 13 4 10 4 5c5 0 8 3 8 8zM12 15c0-4 3-6.500 8-6.500 0 4-3 6.500-8 6.500z"/>',home='<path d="M3 11l9-8 9 8M5 9.500V21h5v-6h4v6h5V9.500"/>',line='<circle cx="5" cy="12" r="2.500"/><circle cx="19" cy="12" r="2.500"/><path d="M7.500 12h9M12 9v6"/>',find='<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/>',book='<path d="M12 6c-2-2-5-2-9-2v14c4 0 7 0 9 2 2-2 5-2 9-2V4c-4 0-7 0-9 2zM12 6v14"/>',my='<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 9l1.500 1.500L12 8M8 15l1.500 1.500L12 14M15 9h2M15 15h2"/>',moon='<path d="M20 14.500A8.500 8.500 0 1 1 9.500 4a7 7 0 0 0 10.500 10.500z"/>')
ic=lambda n:f'<svg class="i" aria-hidden="true"><use href="#i-{n}"/></svg>'
SPR='<svg width="0" height="0" style="position:absolute" aria-hidden="true">'+''.join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k,v in ICON.items())+'</svg>'
# ---------- 자바스크립트 자료 ----------
DATA=dict(items=[{k:x[k] for k in('i','s','k','t','c','d','w','th','wi','y','h')}|({'u':1} if x['u'] else {}) for x in ITEMS],stages=[dict(k=s['k'],n=s['name'],e=s['e'],why=s['why'],top=s['top']) for s in STAGES],packs={p[0]:p[3].split(',') for p in PACKS}|{'top-'+s['k']:s['top'] for s in STAGES}|{'path-'+p['id']:p['it'] for p in PATHS})
A=ROOT/'assets';A.mkdir(exist_ok=True)
FILES={'data.js':'window.LLD='+json.dumps(DATA,ensure_ascii=False,separators=(',',':'))+';'}|{f:(B/'static'/f).read_text() for f in('style.css','app.js','home.js','all.js','my.js')}
V=hashlib.sha256((''.join(FILES.values())+SPR+(B/'static/sw.js').read_text()).encode()).hexdigest()[:8]
for f,t in FILES.items():(A/f).write_text(t)
(ROOT/'sw.js').write_text((B/'static/sw.js').read_text().replace('__V__',V))
OUT=[];NAV=[('index.html','홈','home'),('index.html#categories','시기별','line'),('all.html','전체 찾기','find'),('guide/index.html','읽을거리','book'),('mypage.html','마이페이지','my')]
ORG={'@type':'Organization','@id':URL+'#org','name':NAME,'url':URL,'email':MAIL,'logo':URL+'assets/img/icon-512.png'}
SITE={'@type':'WebSite','@id':URL+'#website','url':URL,'name':NAME,'inLanguage':'ko','publisher':{'@id':URL+'#org'}}
def link(p):return URL if p=='index.html' else URL+p.replace('index.html','')
def page(path,title,desc,body,cur='',js=(),ads=False,noindex=False,ld=(),og='home',crumbs=None,stage='',typ='website'):
    P='../'*path.count('/');u=link(path);g=list(ld)
    if not noindex:g=[ORG,SITE]+g
    ch=''
    if crumbs:
        full=[('홈','index.html')]+crumbs
        ch='<nav class="crumb wrap'+(' nar' if path.startswith(('guide/','items/')) and path!='guide/index.html' else '')+'" aria-label="현재 위치">'+' <span aria-hidden="true">›</span> '.join(f'<a href="{P}{h}">{esc(n)}</a>' if h else f'<span aria-current="page">{esc(n)}</span>' for n,h in full)+'</nav>'
        g.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':k+1,'name':n,'item':(URL+h if h and h!='index.html' else URL if h else u)} for k,(n,h) in enumerate(full)]})
    img=f'{URL}assets/og/{og}.jpg'
    nav=lambda items:''.join(f'<a href="{P}{h}"{" aria-current=page" if h==cur else ""}>{i}{esc(n)}{c}</a>' for h,n,i,c in items)
    top=nav([(h,n,'','<span class="cnt" data-count hidden></span>' if h=='mypage.html' else '') for h,n,_ in NAV[1:]])
    bot=nav([(h,n.replace('전체 ',''),ic(i),'<span class="cnt" data-count hidden></span>' if h=='mypage.html' else '') for h,n,i in NAV])
    ldj=f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False).replace("</","<"+chr(92)+"/")}</script>' if g else ''
    h=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-snippet:-1, max-image-preview:large'}">
{'' if noindex else f'<link rel="canonical" href="{u}">'}
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="{typ}">
<meta property="og:url" content="{u}">
<meta property="og:locale" content="ko_KR">
<meta property="og:site_name" content="{NAME}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FDFBF7">
<meta name="naver-site-verification" content="{NAVER}">
<meta name="google-adsense-account" content="{PUB}">
<link rel="icon" href="{P}assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{P}manifest.webmanifest">
<script>(function(h){{try{{var t=localStorage.getItem('lifelist_theme');if(t?t==='dark':matchMedia('(prefers-color-scheme:dark)').matches)h.dataset.theme='dark';if(localStorage.getItem('lifelist_big'))h.dataset.big=1}}catch(e){{}}}})(document.documentElement)</script>
<link rel="stylesheet" href="{P}assets/fonts/fonts.css?v={V}">
<link rel="stylesheet" href="{P}assets/style.css?v={V}">
{ldj}
</head>
<body data-root="{P}"{' data-ads' if ads else ''}{f' data-s="{stage}"' if stage else ''}>
{SPR}<a class="skip" href="#main">본문으로 바로가기</a>
<header class="site"><div class="wrap bar"><a class="logo" href="{P}index.html">{NAME}<b>.</b></a><nav class="top" aria-label="주요 메뉴">{top}</nav><button type="button" class="ib" id="bigBtn" aria-label="큰 글씨">가</button><button type="button" class="ib" id="themeBtn" aria-label="어두운 화면">{ic('moon')}</button></div></header>
<main id="main">{ch}
{body}
</main>
<footer class="site np"><div class="wrap"><nav aria-label="아래 메뉴"><a href="{P}about.html">사이트 소개</a><a href="{P}paths.html">여러 삶의 길</a><a href="{P}guide/index.html">읽을거리</a><a href="{P}privacy.html">개인정보처리방침</a><a href="{P}terms.html">이용약관</a><a href="{P}contact.html">문의하기</a></nav><p>일반적인 정보이며 재무, 건강, 법률 판단을 대신하지 않아요. &copy; 2026 {NAME}</p></div></footer>
<nav class="bn np" aria-label="하단 메뉴">{bot}</nav>
{''.join(f'<script src="{P}assets/{j}?v={V}"></script>' for j in ('data.js','app.js')+tuple(js))}
</body>
</html>
'''
    f=ROOT/path;f.parent.mkdir(exist_ok=True);f.write_text(re.sub(r'\n{2,}','\n',h));OUT.append((path,noindex))
faqld=lambda q:{'@type':'FAQPage','mainEntity':[{'@type':'Question','name':a,'acceptedAnswer':{'@type':'Answer','text':re.sub(r'\[(.+?)\]\(.+?\)',r'\1',b)}} for a,b in q]}
faqh=lambda q,P='':'<div class="faq">'+''.join(f'<details><summary>{esc(a)}</summary><p>{inline(b,P)}</p></details>' for a,b in q)+'</div>'
qa=lambda ls:[l[2:].split('|',1) for l in ls if l.startswith('? ')]
iurl=lambda x:f"items/{x['i']}.html" if x['u'] else f"categories/{x['s']}.html#{x['i']}"
addb=lambda x:f'<button type="button" class="add" data-id="{x["i"]}" aria-pressed="false" aria-label="{esc(x["t"])} 내 리스트에 담기">담기</button>'
def rel(ids,P):return '<ul class="rel">'+''.join(f'<li data-s="{IB[i]["s"]}"><a href="{P}{iurl(IB[i])}">{ic(IB[i]["s"])}{esc(IB[i]["t"])}</a></li>' for i in ids)+'</ul>'
wl=dict(WITH);withk=lambda x:', '.join(wl[w] for w in x['wi'].split(','))
def art(path,t,d,og):return {'@type':'Article','headline':t,'description':d,'datePublished':DATE,'dateModified':DATE,'inLanguage':'ko','image':f'{URL}assets/og/{og}.jpg','mainEntityOfPage':link(path),'author':{'@id':URL+'#org'},'publisher':{'@id':URL+'#org'}}
opts=lambda l:''.join(f'<option value="{a}">{b}</option>' for a,b in l)
same=lambda l:[(a,a) for a in l]
# ---------- 시기별 ----------
SFAQ=sections(rd('stagefaq.txt'))
def item(x):
    P='../';al=''
    if x['k']=='f':al=f'<p><b>이미 지났다면</b> {esc(x["al"])}</p>'
    else:n=IB[x['nx'][0]];al=f'<p><b>이어지는 일</b> <a href="{P}{iurl(n)}">{esc(n["t"])}</a>. {esc(x["nx"][1])}</p>'
    top=x['i'] in SB[x['s']]['top']
    return f'''<li class="item" id="{x['i']}" data-cost="{x['c']}" data-diff="{x['d']}" data-with="{x['wi']}"><h3>{esc(x['t'])}</h3>{addb(x)}{'<p class="top3">딱 3개만 고른다면</p>' if top else ''}<p class="why">{esc(x['y'])}</p><div class="tags"><span>언제까지 <b>{esc(x['du'])}</b></span><span>비용 <b>{x['c']}</b></span><span>난이도 <b>{x['d']}</b></span></div><details><summary>방법과 주의할 점</summary><ol>{''.join(f'<li>{esc(h)}</li>' for h in x['h'])}</ol><p><b>주의</b> {esc(x['ca'])}</p>{al}{f'<p class="src">확인할 곳 {srcs(x["src"])}</p>' if x['src'] else ''}{f'<p><a href="{P}{iurl(x)}"><b>비용별 방법까지 자세히 보기</b></a></p>' if x['u'] else ''}</details></li>'''
for n,s in enumerate(STAGES):
    k=s['k'];xs=[x for x in ITEMS if x['s']==k];f=[x for x in xs if x['k']=='f'];p=[x for x in xs if x['k']=='p'];q=qa(SFAQ[k]);assert len(q)==3
    title=re.sub(r'\d+가지','15가지',s['title']);path=f'categories/{k}.html'
    free=sum(x['c'] in COST[:2] for x in xs)
    g=[y for y in GUIDES if any(IB[r]['s']==k for r in y['rel'])][:3]
    pv,nx=(STAGES[n-1] if n else None),(STAGES[n+1] if n<7 else None)
    body=f'''<div class="shead"><nav class="crumb wrap" aria-label="현재 위치"><a href="../index.html">홈</a> <span aria-hidden="true">›</span> <a href="../index.html#categories">시기별</a> <span aria-hidden="true">›</span> <span aria-current="page">{esc(s['name'])}</span></nav><div class="wrap in"><div class="ic">{ic(k)}</div><div><h1>{esc(s['h1'])}</h1><p class="s">{esc(s['sub'])}</p><p>{esc(s['intro'])}</p></div></div></div>
<div class="wrap">
<section class="three"><h2>딱 3개만 한다면</h2><p>{esc(s['why'])}</p><ol>{''.join(f'<li><a href="../{iurl(IB[t])}">{esc(IB[t]["t"])}</a></li>' for t in s['top'])}</ol><button type="button" class="btn sm" data-pack="top-{k}">3개 한 번에 담기</button></section>
<form class="fil" id="fil" aria-label="항목 거르기"><label>비용<select name="cost">{opts([('','전체')]+same(COST))}</select></label><label>난이도<select name="diff">{opts([('','전체')]+same(DIFF))}</select></label><label>함께할 사람<select name="with">{opts([('','전체')]+WITH)}</select></label><button type="button" class="btn sub sm" id="rs" data-clear hidden>전체 보기</button><output aria-live="polite">15개 보는 중</output></form>
<div class="empty" id="none" hidden><p>조건에 맞는 항목이 없어요.</p><button type="button" class="btn sub sm" data-clear>조건 지우기</button></div>
<section class="sec f"><h2>{ic('fire')}지금 아니면 못 하는 것</h2><p>시기가 지나면 어렵거나 의미가 달라지는 {len(f)}가지예요.</p><ul class="items">{''.join(map(item,f))}</ul></section>
<section class="sec p"><h2>{ic('leaf')}지금 해두면 다음 시기에 도움이 되는 것</h2><p>다음 시기의 나를 편하게 해주는 {len(p)}가지예요.</p><ul class="items">{''.join(map(item,p))}</ul></section>
{'<section><h2>함께 읽을 글</h2><ul class="gl">'+''.join(f'<li><a href="../guide/{y["id"]}.html"><strong>{esc(y["t"])}</strong><span>{esc(y["d"])}</span></a></li>' for y in g)+'</ul></section>' if g else ''}
<section><h2>자주 묻는 질문</h2>{faqh(q,'../')}</section>
<nav class="pn" aria-label="다른 시기">{f'<a href="{pv["k"]}.html">← {esc(pv["name"])}</a>' if pv else '<span></span>'}<a href="../paths.html">다른 삶의 길</a>{f'<a href="{nx["k"]}.html">{esc(nx["name"])} →</a>' if nx else '<span></span>'}</nav>
</div>'''
    bc={'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':a+1,'name':b,'item':c} for a,(b,c) in enumerate([('홈',URL),(s['name'],URL+path)])]}
    page(path,title,f"{s['name']} 버킷리스트 15가지. 지금 아니면 못 하는 것 {len(f)}개와 미리 해두면 좋은 것 {len(p)}개를 방법, 비용, 난이도와 함께 정리했어요. 무료·저비용 {free}개.",body,'index.html#categories',ads=True,stage=k,og=k,
     ld=[bc,{'@type':'ItemList','name':s['h1'],'numberOfItems':15,'itemListElement':[{'@type':'ListItem','position':a+1,'name':x['t'],'url':URL+iurl(x)} for a,x in enumerate(f+p)]},faqld(q)])
# ---------- 상세 ----------
for i,ls in DET.items():
    x=IB[i];s=SB[x['s']];lv=[l[2:] for l in ls if re.match(r'[012] ',l)];ps=[l[2:] for l in ls if l[:2]=='p '];q=qa(ls);assert len(lv)==3 and len(ps)==3 and len(q)==2,i
    path=f'items/{i}.html';t=f"{x['t']} | {s['name']} | {NAME}";d=f"{x['y'].split('. ')[0].rstrip('.')}. 비용별 방법 세 가지와 단계, 주의할 점을 정리했어요."
    n='' if x['k']=='f' else IB[x['nx'][0]]
    body=f'''<article class="wrap nar art"><h1>{esc(x['t'])}</h1><p class="by">{esc(s['name'])} · {DATEK} 확인</p>
<dl class="meta"><div><dt>언제까지</dt><dd>{esc(x['du'])}</dd></div><div><dt>비용 어림값</dt><dd>{wonk(x['w'])}</dd></div><div><dt>난이도</dt><dd>{x['d']}</dd></div><div><dt>함께</dt><dd>{withk(x)}</dd></div></dl>
<div class="row">{addb(x)}</div>
<h2>왜 지금인가</h2><p>{esc(x['y'])}</p>
<h2>형편에 맞게 고르는 세 가지 방법</h2><ul class="lv">{''.join(f'<li><b>{a}</b>{esc(b)}</li>' for a,b in zip(('돈 없이','가볍게','제대로'),lv))}</ul>
<h2>어떻게 하면 좋을까</h2>{''.join(f'<p>{esc(p)}</p>' for p in ps)}
<h2>순서</h2><ol>{''.join(f'<li>{esc(h)}</li>' for h in x['h'])}</ol><p class="note"><b>주의</b> {esc(x['ca'])}</p>
<h2>{'이미 지났다면' if x['k']=='f' else '다음으로 이어지는 일'}</h2><p>{esc(x['al']) if x['k']=='f' else esc(x['nx'][1])+f' 이어서 <a href="../{iurl(n)}">{esc(n["t"])}</a>도 살펴보세요.'}</p>
<h2>자주 묻는 질문</h2>{faqh(q,'../')}
{f'<p class="src">확인할 곳 {srcs(x["src"])}</p>' if x['src'] else ''}
<h2>같은 시기의 다른 항목</h2>{rel([z for z in s['top'] if z!=i]+[z['i'] for z in ITEMS if z['s']==x['s'] and z['th']==x['th'] and z['i'] not in s['top']][:2],'../')}
<p><a class="btn sub" href="../categories/{x['s']}.html">{esc(s['name'])} 전체 보기</a></p></article>'''
    page(path,t,d,body,ads=True,stage=x['s'],og=i,typ='article',crumbs=[(s['name'],f"categories/{x['s']}.html"),(x['t'],'')],ld=[art(path,x['t'],d,i),faqld(q)])
# ---------- 읽을거리 ----------
for n,g in enumerate(GUIDES):
    b,src=md(g['b'],'../');path=f"guide/{g['id']}.html";words=len(re.sub(r'<[^>]+>|\s','',b));others=[y for y in GUIDES if y is not g and y['c']==g['c']][:2];others+=[y for y in GUIDES[n+1:]+GUIDES[:n] if y not in others][:3-len(others)]
    body=f'''<article class="wrap nar art"><h1>{esc(g['t'])}</h1><p class="by">{DATEK} · 읽는 데 약 {max(2,round(words/500))}분</p>{b}
{f'<p class="src">확인한 자료 {srcs(src)}</p>' if src else ''}
<h2>리스트에 담을 만한 일</h2>{rel(g['rel'],'../')}<h2>이어서 읽기</h2><ul class="rel">{''.join(f'<li><a href="{y["id"]}.html">{ic("book")}{esc(y["t"])}</a></li>' for y in others)}</ul></article>'''
    page(path,f"{g['t']} | {NAME}",g['d'],body,'guide/index.html',ads=True,og='g-'+g['id'],typ='article',crumbs=[('읽을거리','guide/index.html'),(g['t'],'')],ld=[art(path,g['t'],g['d'],'g-'+g['id'])])
gl=lambda gs,P:'<ul class="gl">'+''.join(f'<li><a href="{P}guide/{g["id"]}.html"><strong>{esc(g["t"])}</strong><span>{esc(g["d"])}</span></a></li>' for g in gs)+'</ul>'
GC=[('시작하고 돌아보기',['시작하기']),('돈과 집',['돈','집']),('여행과 관계',['여행','관계','아이','대학생']),('다음 시기 준비',['중년','은퇴'])]
assert sum(g['c'] in c for _,c in GC for g in GUIDES)==15
page('guide/index.html',f'읽을거리 15편 | {NAME}','첫 월급, 여행 예산, 청약통장, 신혼 돈 정리, 은퇴 소득까지. 목록을 실제로 해내는 데 필요한 글 15편이에요.','<div class="wrap"><section class="art"><h1>읽을거리</h1><p class="lead">하고 싶은 일을 실제로 해내는 데 필요한 돈, 시간, 준비 이야기예요.</p></section>'+''.join(f'<section><h2>{t}</h2>{gl([g for g in GUIDES if g["c"] in c],"../")}</section>' for t,c in GC)+'</div>','guide/index.html',ads=True,crumbs=[('읽을거리','')])
# ---------- 전체 찾기 ----------
page('all.html',f'버킷리스트 120가지 전체 찾기 | {NAME}','8개 시기 버킷리스트 120가지를 검색하고 비용, 난이도, 주제, 함께할 사람으로 걸러보세요.',f'''<div class="wrap"><section class="art"><h1>전체 찾기</h1><p class="lead">120가지를 한 번에 찾아보세요. 시기에 상관없이 지금 마음 가는 것을 골라도 좋아요.</p>
<form id="af" role="search"><p><label for="q">찾는 말</label><input class="q" type="search" id="q" maxlength="40" placeholder="예: 여행, 부모님, 연금" autocomplete="off"></p><div class="fil"><label>시기<select name="stage">{opts([('','전체')]+[(s['k'],s['name']) for s in STAGES])}</select></label><label>종류<select name="kind">{opts([('','전체'),('f','지금 아니면 못 함'),('p','미리 해두기')])}</select></label><label>주제<select name="theme">{opts([('','전체')]+same(THEME))}</select></label><label>비용<select name="cost">{opts([('','전체')]+same(COST))}</select></label><label>난이도<select name="diff">{opts([('','전체')]+same(DIFF))}</select></label><label>함께할 사람<select name="with">{opts([('','전체')]+WITH)}</select></label><button type="button" class="btn sub sm" id="clr">조건 지우기</button><output id="n" aria-live="polite">120개</output></div></form>
<ul class="res" id="res">{''.join(f'<li data-id="{x["i"]}" data-s="{x["s"]}">{ic(x["s"])}<div><a href="{iurl(x)}">{esc(x["t"])}</a><small>{esc(SB[x["s"]]["name"])} · {"지금 아니면" if x["k"]=="f" else "미리 해두기"} · {x["c"]} · {x["d"]}</small></div>{addb(x)}</li>' for x in ITEMS)}</ul>
<div class="empty" id="none" hidden><p>맞는 항목이 없어요. 낱말을 줄이거나 조건을 지워보세요.</p></div></section></div>''','all.html',js=('all.js',),ads=True,crumbs=[('전체 찾기','')])
# ---------- 여러 삶의 길 ----------
page('paths.html',f'결혼·출산 순서와 다른 삶을 위한 버킷리스트 | {NAME}','비혼, 아이 없는 부부, 한부모, 늦은 시작, 가족 돌봄, 회복 중인 사람을 위해 따로 고른 버킷리스트예요.','<div class="wrap nar"><section class="art"><h1>여러 삶의 길</h1><p class="lead">시기별 목록은 흔한 순서를 따라 나눴지만, 삶이 그 순서대로 흐를 필요는 없어요. 지금의 나와 가까운 길에서 여섯 가지를 골라보세요.</p></section>'+''.join(f'<section id="{p["id"]}"><h2>{esc(p["t"])}</h2><p>{esc(p["d"])}</p>{rel(p["it"],"")}<p class="note">{esc(p["n"])}</p><button type="button" class="btn sub sm" data-pack="path-{p["id"]}">6개 한 번에 담기</button></section>' for p in PATHS)+'</div>',ads=True,crumbs=[('여러 삶의 길','')])
# ---------- 첫 화면 ----------
QS=[]
for s in STAGES:QS+=[x for x in ITEMS if x['s']==s['k'] and x['c']=='무료' and x['d']=='쉬움' and x['i'] not in s['top']+['early-career-prep-2']][:2]
ix=BASE['pages']['index']
HQ=[('라이프리스트는 어떤 사이트인가요?','인생의 시기별로 지금 아니면 하기 어려운 것과, 지금 해두면 다음 시기에 도움이 되는 것을 나누어 정리한 버킷리스트 사이트예요. 10대부터 은퇴 이후까지 8개 시기, 120가지를 다룹니다.'),('비용과 난이도는 어떻게 정했나요?','비용은 처음 시작하는 데 드는 돈을 어림잡아 0원은 무료, 10만 원까지는 저비용, 100만 원까지는 중비용, 그보다 크면 고비용으로 나눴어요. 난이도는 필요한 시간, 준비, 마음의 부담을 보고 정했습니다. 자세한 기준은 [사이트 소개](about.html)에 있어요.'),('내 나이와 시기가 맞지 않아요.','나이보다 상황이 가까운 시기를 보시면 돼요. 결혼이나 출산과 상관없는 목록은 [여러 삶의 길](paths.html)에 따로 모았습니다.'),('담은 목록은 어디에 저장되나요?','지금 쓰는 브라우저에만 저장되고 서버로 보내지 않아요. 브라우저 자료를 지우면 함께 사라지니, 마이페이지에서 백업 파일이나 코드를 만들어 두세요. 다른 기기로 옮길 때도 쓸 수 있어요.')]
page('index.html',ix['title'],ix['desc'].replace('73가지','120가지'),f'''<div class="wrap">
<section class="hero" style="padding-left:0;padding-right:0"><h1>지금 이 시기, 놓치면 아쉬운 것들</h1><p class="lead">인생의 각 시기마다 지금 아니면 하기 어려운 것과, 지금 해두면 다음 시기에 큰 도움이 되는 것을 함께 정리한 시기별 버킷리스트.</p>
<form class="finder" id="finder"><label>나이<input type="number" id="age" min="10" max="110" inputmode="numeric" placeholder="29"></label><label>지금 상황<select id="sit"><option value="">나이로만 찾기</option><option value="teen">중·고등학생이에요</option><option value="university">대학생이에요</option><option value="work">일하고 있고 미혼이에요</option><option value="newlywed">결혼했고 아이가 없어요</option><option value="parenting">아이를 키우고 있어요</option><option value="empty-nest">자녀가 독립했어요</option><option value="retirement">은퇴를 앞뒀거나 했어요</option></select></label><button class="btn">내 시기 찾기</button></form><div id="found" aria-live="polite" hidden></div></section>
<section class="steps3" id="steps3" hidden><div class="row" style="justify-content:space-between"><b>처음이라면 세 단계면 돼요</b><button type="button" class="btn sub sm" id="hideg">닫기</button></div><ol><li><b>1</b><a href="#finder">내 시기 찾기</a></li><li><b>2</b><a href="#picks">마음 가는 것 3개 담기</a></li><li><b>3</b><a href="mypage.html">하나에 날짜 정하기</a></li></ol></section>
<section id="categories"><h2>시기별로 살펴보기</h2><p class="lead">시기마다 15가지씩, 모두 120가지예요.</p><ol class="line">{''.join(f'<li data-s="{s["k"]}"><a href="categories/{s["k"]}.html"><span class="dot">{ic(s["k"])}</span><strong>{esc(s["name"])}</strong><small>{esc(s["age"])}</small><small class="d">{esc(s["sub"])}</small></a></li>' for s in STAGES)}</ol></section>
<section class="two" id="picks"><div><h2>하나만 뽑아볼까요</h2><p class="lead">고르기 어렵다면 맡겨보세요.</p><div class="pick" id="pick" aria-live="polite"></div></div><div><h2>묶음으로 담기</h2><p class="lead">비슷한 다섯 가지를 한 번에 담아요.</p><ul class="packs">{''.join(f'<li><div><b>{esc(p[1])}</b><small>{esc(p[2])}</small></div><button type="button" class="add" data-pack="{p[0]}" aria-label="{esc(p[1])} 다섯 가지 담기">담기</button></li>' for p in PACKS)}</ul></div></section>
<section><h2>돈 안 들이고 바로 시작하는 라이프리스트</h2><p class="lead">무료이고 쉬운 것만 시기별로 두 개씩 골랐어요.</p><ul class="qs">{''.join(f'<li data-s="{x["s"]}"><a href="{iurl(x)}">{ic(x["s"])}<span><strong>{esc(x["t"])}</strong><small>{esc(SB[x["s"]]["name"])}</small></span></a></li>' for x in QS)}</ul></section>
<section><h2>읽을거리</h2><p class="lead">목록을 실제로 해내는 데 필요한 이야기예요.</p>{gl([GUIDES[i] for i in(0,2,7,4,13,14)],'')}<p><a class="btn sub sm" href="guide/index.html">15편 모두 보기</a></p></section>
<section><h2>라이프리스트는 이런 사이트예요</h2><p>일반적인 버킷리스트가 '평생 한 번쯤 해보고 싶은 것'을 나열한다면, 라이프리스트는 조금 다른 질문에서 출발합니다. "지금 이 시기를 놓치면 다시 하기 어려운 것은 무엇일까?", 그리고 "지금 미리 해두면 다음 시기가 훨씬 수월해지는 것은 무엇일까?" 두 가지 질문에 대한 답을 인생의 각 시기별로 정리했습니다.</p></section>
<section><h2>자주 묻는 질문</h2>{faqh(HQ)}</section></div>''','index.html',js=('home.js',),ads=True,ld=[{'@type':'ItemList','name':'시기별 버킷리스트','itemListElement':[{'@type':'ListItem','position':a+1,'name':s['name'],'description':s['sub'],'url':f'{URL}categories/{s["k"]}.html'} for a,s in enumerate(STAGES)]},faqld(HQ)])
# ---------- 마이페이지 ----------
m=BASE['pages']['mypage']
page('mypage.html',m['title'],m['desc'],f'''<div class="wrap nar"><section class="art np" style="margin-bottom:16px"><h1>마이페이지</h1><p class="lead">목록은 이 브라우저에만 저장돼요. 가끔 아래에서 백업해두세요.</p></section>
<div class="tabs np" id="tabs" role="group" aria-label="연도 고르기"></div>
<section><h2 id="lt">내 라이프리스트</h2><div class="sum" id="sum" hidden></div><p class="lead np" id="hint" hidden>오른쪽으로 밀면 완료, 왼쪽으로 밀면 내년으로 넘어가요.</p><ul class="my" id="list"></ul>
<div class="empty" id="empty" hidden><p></p><div class="row" style="justify-content:center"><a class="btn sm" href="index.html#categories">시기별로 고르기</a><button type="button" class="btn sub sm" data-pack="free5">돈 안 드는 5개 담기</button></div></div>
<div class="row np" id="tools" hidden><button type="button" class="btn sub sm" id="revb" aria-expanded="false" aria-controls="rev">한 해 돌아보기</button><button type="button" class="btn sub sm" id="img">이미지로 저장</button><button type="button" class="btn sub sm" id="prt">인쇄</button></div></section>
<section class="box np" id="rev" hidden></section>
<section class="box np"><h2>직접 추가하기</h2><form id="cf"><p><label for="ct">하고 싶은 일</label><br><input type="text" id="ct" class="q" maxlength="60" required placeholder="예: 부모님과 제주도 여행하기"></p><div class="row"><label>연도 <select id="cy"></select></label><label>우선순위 <select id="cp"><option>상</option><option selected>중</option><option>하</option></select></label><button class="btn sm">추가하기</button></div></form></section>
<section class="np" id="stat" hidden><h2>시기별 진행</h2><div class="bars" id="bars"></div></section>
<section class="box np"><h2>백업과 옮기기</h2><p>파일로 저장하거나, 코드를 복사해 다른 기기에서 가져오세요. 가져오면 같은 항목은 백업 내용으로 바뀌고 나머지는 그대로 남아요.</p><div class="row"><button type="button" class="btn sub sm" id="bf">파일로 저장</button><button type="button" class="btn sub sm" id="bc">코드 복사</button><label class="btn sub sm" for="fi">파일 가져오기</label><input class="sr" type="file" id="fi" accept=".json,application/json"></div><p><label for="code">백업 코드</label><textarea id="code" class="q" rows="2" spellcheck="false" placeholder="다른 기기에서 복사한 코드를 붙여 넣으세요"></textarea></p><button type="button" class="btn sub sm" id="bi">코드로 가져오기</button></section></div>''','mypage.html',js=('my.js',),noindex=True)
# ---------- 안내 ----------
def simple(p,body,**k):
    b=BASE['pages'][p];page(p+'.html',b['title'],k.pop('desc',b['desc']),f'<div class="wrap nar"><section class="art"><h1>{b["h1"]}</h1>{body}</section></div>',**k)
used=[]
for x in ITEMS:used+=x['src']
for g in GUIDES:used+=md(g['b'],'')[1]
SL='<ul>'+''.join(f'<li><a href="{esc(SRC[k][1])}" target="_blank" rel="noopener">{esc(SRC[k][0])}</a></li>' for k in SRC if k in used)+'</ul>'
assert set(SRC)<=set(used),set(SRC)-set(used)
simple('about',ABOUT.replace('%SRC%',SL).replace('%DATE%',DATEK).replace('%MAIL%',MAIL),crumbs=[('사이트 소개','')])
simple('contact',CONTACT.replace('%MAIL%',MAIL),crumbs=[('문의하기','')])
simple('privacy',PRIVACY.replace('%DATE%',DATEK).replace('%MAIL%',MAIL),crumbs=[('개인정보처리방침','')])
simple('terms',TERMS.replace('%DATE%',DATEK),crumbs=[('이용약관','')])
simple('404','<p>주소가 바뀌었거나 없는 페이지예요.</p><p class="row"><a class="btn" href="/">홈으로</a><a class="btn sub" href="/all.html">전체에서 찾기</a></p>',noindex=True,desc='찾는 페이지가 없어요. 홈이나 전체 찾기에서 다시 찾아보세요.')
f=ROOT/'404.html';f.write_text(re.sub(r'(href|src)="(?!https?:|/|#|data:)',r'\1="/',f.read_text()).replace('data-root=""','data-root="/"'))
# ---------- 검색엔진용 ----------
pub=[p for p,n in OUT if not n];pub.sort(key=lambda p:(p!='index.html',not p.startswith('cat'),p))
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{link(p)}</loc><lastmod>{DATE}</lastmod></url>\n' for p in pub)+'</urlset>\n')
(ROOT/'llms.txt').write_text(f'''# {NAME}

> 인생의 각 시기마다 지금 아니면 하기 어려운 것과, 지금 해두면 다음 시기에 도움이 되는 것을 함께 정리한 시기별 버킷리스트. 8개 시기, 120가지.

- 항목마다 이유, 순서, 주의할 점, 비용과 난이도가 있습니다. 비용은 어림값입니다.
- 제도와 금액은 {DATEK}에 확인했습니다. 재무, 건강, 법률 판단을 대신하지 않습니다.
- 인용할 때는 사이트 이름과 페이지 주소를 적어주세요.

## 시기별 버킷리스트
'''+''.join(f'- [{s["name"]}]({URL}categories/{s["k"]}.html): {s["sub"]}\n' for s in STAGES)+'\n## 읽을거리\n'+''.join(f'- [{g["t"]}]({URL}guide/{g["id"]}.html): {g["d"]}\n' for g in GUIDES)+'\n## 항목 자세히\n'+''.join(f'- [{IB[i]["t"]}]({URL}items/{i}.html)\n' for i in DET)+f'\n## 그 밖에\n- [전체 찾기]({URL}all.html)\n- [여러 삶의 길]({URL}paths.html)\n- [사이트 소개]({URL}about.html)\n')
(ROOT/'manifest.webmanifest').write_text(json.dumps(dict(id='/',name='라이프리스트 버킷리스트',short_name=NAME,start_url='/',scope='/',display='standalone',lang='ko',background_color='#FDFBF7',theme_color='#FDFBF7',icons=[dict(src=f'/assets/img/icon-{n}.png',sizes=f'{z}x{z}',type='image/png',purpose=u) for n,z,u in(('192',192,'any'),('512',512,'any'),('maskable-512',512,'maskable'))],shortcuts=[dict(name='내 리스트',url='/mypage.html'),dict(name='전체 찾기',url='/all.html')]),ensure_ascii=False,indent=1))
# ---------- 공유 이미지 자료 ----------
og=[('home','지금 이 시기, 놓치면 아쉬운 것들','시기별 버킷리스트 120가지','')]+[(s['k'],s['h1'],s['sub'],s['k']) for s in STAGES]+[(i,IB[i]['t'],SB[IB[i]['s']]['name'],IB[i]['s']) for i in DET]+[('g-'+g['id'],g['t'],'읽을거리',IB[g['rel'][0]]['s']) for g in GUIDES]
(B/'og.json').write_text(json.dumps(dict(cards=og,sprite=SPR),ensure_ascii=False))
print(len(OUT),'쪽, 사이트맵',len(pub),'버전',V)
