"""시험 직전 서술형·단답형 모음(JBL과 별개 한 파일) — PHARM4 · RAD (사용자 12-23)
 .venv/bin/python tools/quiz/build_essay.py [SID…] [--pdf]
 배치·외우기 줄 = tools/quiz/essay/<SID>.txt (마지막 5분 = <SID>_quick.txt · 문법: '# 키 | 제목 | 설명' · '## 묶음' · '@표이름' ·
   'ID [h][p] | 칠할 낱말; … | 외우기 한 줄' (h = JB 해설도 펼쳐 보임 · p = 사진 카드) · '! ID | 뺀 까닭')
 문제·답·출제연도·사진 = docs/packs/<SID>.js 카드에서 그대로(손으로 옮기지 않음) — 검사 ✗ 0이어야 저장
 출력 docs/quiz/<이름>.html · --pdf → docs/quiz/<이름>.pdf"""
import sys,re,json,html,base64,io,os
from pathlib import Path
R=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R/'tools'))
import jblpaths as J
from PIL import Image
NOTE={'RAD':'2024년 시험의 9·12·15·23·26·28·29·30번은 JB에도 "미복원"이라고만 적혀 있어 실을 내용이 없어요.','PHARM4':''}
OUT={'PHARM4':('pharm_essay','임상치과약물치료학 서술·단답','약물치료학'),'RAD':('rad_essay','영상치의학 서술·단답','영상치의학')}
E=html.escape
def txt(h):
    h=re.sub(r'<img[^>]*>','[그림]',h); h=re.sub(r'<button.*?</button>','',h,flags=re.S)
    h=re.sub(r'<br\s*/?>|</(div|li|h5|section|summary|tr|p)>','\n',h); h=re.sub(r'<(td|th)[^>]*>',' | ',h)
    return re.sub(r'\n\s*\n+','\n',html.unescape(re.sub(r'<[^>]+>','',h))).strip()
def cut(h,s):
    t=re.match(r'<(\w+)',h[s:]).group(1); d=0
    for x in re.finditer(rf'<(/?){t}\b[^>]*>',h[s:]):
        d+=-1 if x.group(1) else 1
        if d==0: return h[s:s+x.end()]
    return h[s:]
def sec(h,cls):
    i=h.find(f'class="ab {cls}'); return cut(h,max(h.rfind('<section',0,i),h.rfind('<details',0,i))) if i>0 else ''
def load(S):
    p=J._load_js(str(R/f'docs/packs/{S}.js')); T={l['k']:l.get('t') or l.get('title') for l in p['lect']}; D={}
    for c in p['order']:
        h=p['cards'][c]; a=dict(re.findall(r'data-([a-z0-9]+)="([^"]*)"',re.search(r'<article[^>]*>',h).group(0)))
        yb=re.search(r'<span class="ybadge[^"]*"(?: title="([^"]*)")?[^>]*><b>([^<]*)</b>',h)
        ys=re.findall(r'20\d\d',(yb.group(1) or yb.group(2)) if yb else '')
        full=re.sub(r'^JB 답안.*\n','',txt(sec(h,'jbans')))
        m=re.search(r'(?m)^\s*(해설|참고|참조)\s*[:：]',full); ab=full[:m.start()] if m else full; rest=full[m.start():] if m else ''
        ab=re.sub(r'^답\s*[:：]?\s*','',ab.strip()).replace('[그림]','').strip()
        rest='\n'.join(l for l in rest.split('\n') if not re.match(r'\s*(참고|참조)\s*[:：]|\s*해설\s*[:：]\s*\d{6}[_ ]*[가-힣_ ]+p?\.?\s*[\d, ~-]+$',l) and l.strip()!='[그림]')
        key=txt(sec(h,'key1')); k=key.find('핵심 정리:'); key=key[k:] if k>0 else ''
        key=re.split(r'\n(?:같이 외울 것|구별|⚠)',key)[0]; key='\n'.join(re.sub(r'(?<=[.\)\w])[가-힣·A-Za-z ,()]{2,40}\(2[56]\)$','',l) for l in key.split('\n') if not re.match(r'^[가-힣A-Za-z0-9 ·,/()—-]{2,60}\(2[56]\)$',l.strip()))
        im=[base64.b64decode(x) for x in re.findall(r'<img[^>]*src="data:image/\w+;base64,([^"]+)"',re.sub(r'<details class="ab pans.*?</details>','',h,flags=re.S))]
        D[c]=dict(id=c,tier=a.get('tier'),lec=a.get('lec'),lt=T.get(a.get('lec')) or '',yp=html.unescape(a.get('yp','')),fmt=a.get('fmt'),y=sorted(set(ys),reverse=True),q=txt(cut(h,h.index('<div class="qtext"'))),a=ab,ex=re.sub(r'^\s*해설\s*[:：]\s*','',rest).strip(),key=key.strip(),im=im)
    return D
YR=re.compile(r"\s*\((?=[^)]*(?:\d\d|탈|짤|과거))(?:\d\d(?:변형)?|탈|짤|과거|이전|[’',·\s])+\)(?=\s*(?:\n|$|\(예상))")
SET10=re.compile(r'\n?<1-10번 문제를 위한 복원된 보기>.*',re.S); SETDI=re.compile(r'\n?<약물상호작용 보기>.*',re.S)
def qclean(q):
    q=re.sub(r'^\s*\d+(?:-\d+)?\.\s*','',q.replace('[그림]','')); q=SETDI.sub('',SET10.sub('',q)); q=YR.sub('',q)
    q=re.sub(r'\n?\[5-8\] 아래 보기가 주어짐\.[^\n]*(?:\n[^\n•]*)?\(2개 이상 가능\)','\n보기:',q)
    q=re.sub(r'\s*\n\s*(?=•)',' ',q)
    return re.sub(r'\n\s*\n+','\n',q).strip()
def aclean(a): return re.sub(r'(?m)^\s*•?\s*\n','',a.replace(' ® ',' → ').replace('®','→')).strip()
def mark(t,hl):
    s=E(t)
    for w in hl:
        # 줄바꿈이 끼어도 같은 낱말로 칠함
        pat=r'\s+'.join(re.escape(E(x)) for x in w.split()); s,n=re.subn(pat,lambda m:'<mark>'+m.group(0)+'</mark>',s,count=1)
        if not n: ERR.append(f'칠할 낱말 없음 {CUR}: {w}')
    return s
def lines(t,hl=()):
    s=mark(t,hl); L=[x.strip() for x in s.split('\n') if x.strip(' .·')]
    ref=False; o=''
    for x in L:
        ref=ref or bool(re.match(r'\*\d\d학습부',x))   # 학습부가 덧붙인 교과서 글 = 작은 글씨
        o+=f'<p class="ref">{x}</p>' if ref else f'<p>{x}</p>'
    return o
def md(t): return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',E(t))
# 강의 화면 조각(화상 강의 창)을 가림 — 사진 순번: (x0,y0,x1,y1) 비율
MASK={'K10':[(.855,.04,.976,.13)],'K13':[(.895,.04,.976,.105)],'K15':[(.90,.015,.976,.056),(.88,.48,.976,.548)],'K03':[(.955,.46,.976,.555)],'K09':[(.955,.46,.976,.555)]}
def imgs(L,i0):
    o=''; own=R/f'tools/quiz/essay/img/{i0}.jpg'
    if own.exists(): L=[own.read_bytes()]   # JB 사진이 답과 다른 병이면 강의자료 사진으로
    for b in L[:2]:
        i=Image.open(io.BytesIO(b)).convert('RGB')
        for x0,y0,x1,y1 in MASK.get(i0,[]): i.paste((20,20,20),(int(x0*i.width),int(y0*i.height),int(x1*i.width),int(y1*i.height)))
        f=io.BytesIO(); i.save(f,'JPEG',quality=84); o+=f'<img loading="lazy" width="{i.width}" height="{i.height}" alt="JB 사진" src="data:image/jpeg;base64,{base64.b64encode(f.getvalue()).decode()}">'
    return o
from essay_tables import TABLES
def build(S):
    global ERR,CUR; ERR=[]; name,title,short=OUT[S]; D=load(S); used={}; skip={}; secs=[]; n=0; body=[]
    G=None
    for ln in (R/f'tools/quiz/essay/{S}.txt').read_text(encoding='utf-8').split('\n'):
        if not ln.strip(): continue
        if ln.startswith('# '):
            k,t,d=[x.strip() for x in ln[2:].split('|')]; secs.append(dict(k=k,t=t,d=d,g=[]))
        elif ln.startswith('## '): G=dict(t=ln[3:].strip(),x='',it=[]); secs[-1]['g'].append(G)
        elif ln[0]=='@': G['x']=ln[1:].strip()
        elif ln[0]=='!': i,w=[x.strip() for x in ln[1:].split('|',1)]; skip[i]=w
        else:
            p=[x.strip() for x in ln.split('|',2)]+['','']; f=p[0].split(); CUR=f[0]
            if f[0] not in D: ERR.append('없는 id '+f[0]); continue
            if f[0] in used: ERR.append('두 번 '+f[0])
            used[f[0]]=1; G['it'].append((D[f[0]],set(f[1:]),[x.strip() for x in p[1].split(';') if x.strip()],p[2]))
    # 빠짐 검사: 서술·단답·빈칸·나열 전부 + 객관식인데 답이 낱말인 것
    for i,r in D.items():
        w=not re.match(r'^[\(\[]?\s*(\d\s*[)번,.?]?|[①-⑩]|[ㄱ-ㅎ])\s*([,)\s\d)?.①-⑩ㄱ-ㅎ(]|$)',r['a']) and not re.match(r'^[TF]\b',r['a'])
        if (r['fmt'] in('es','bl','nu') or (r['fmt']=='mc' and w)) and i not in used and i not in skip: ERR.append(f'빠진 문항 {i} {r["q"][:40]}')
    for i in skip:
        if i in used: ERR.append('넣고도 뺌 '+i)
    allit=[]
    for s in secs:
        h=[f'<section class="sec s{s["k"]}" id="s{s["k"]}"><h2><i>{s["k"]}</i>{E(s["t"])}</h2><p class="sd">{E(s["d"])}</p>']
        for gi,g in enumerate(s['g']):
            ph=[x for x in g['it'] if 'p' in x[1]]; ot=[x for x in g['it'] if 'p' not in x[1]]
            h.append(f'<div class="grp"><h3>{E(g["t"])}</h3>'+(TABLES[g['x']] if g['x'] else '')+('<p class="set">보기(22년 1~10번 공통): Phenobarbital, amphetamine / Warfarin, carbamazepine / Warfarin, chloral hydrate / Lidocaine, propranolol / Heparin, warfarin / Tetracycline, antacids</p>' if g['t'].startswith('약물 상호작용 — 조합') else ''))
            for kind,L in((('rows',g['it']),) if s['k']=='A' else (('pics',ph),('rows',ot))):
                if not L: continue
                h.append(f'<div class="{kind if s["k"]!="A" else "long"}">')
                pk=kind=='pics' and s['k']!='A'
                for li,(r,f,hl,memo) in enumerate(L):
                    if pk and li%3==0: h.append(('</div>' if li else '')+'<div class="prow">')   # 인쇄에서 세 장씩 한 줄(제목과 떨어지지 않게)
                    n+=1; CUR=r['id']; q=qclean(r['q']); a=aclean(r['a']); lost=s['t'].startswith('답이 남아')
                    ys=''.join(f'<b class="y{" yn" if y in("2025","2024") else ""}">{y[2:]}</b>' for y in r['y'])
                    pr=' · '.join(dict.fromkeys(x.split(':')[1] for x in r['yp'].split() if ':' in x and x.split(':')[1]))
                    ex=r['ex']; exs=''
                    if 'h' in f: exs='<div class="calc">'+lines(aclean(ex),[]) +'</div>' if ex else ''
                    if re.fullmatch(r'\(JB에 답 표기가 따로 없음.*\)',a): a=''
                    see=bool(re.fullmatch(r'\(?해설\s*참[고조]\)?',a))
                    if see and 'h' in f: at=lines(aclean(ex),hl)
                    elif a or not memo: at=lines(a,[w for w in hl if w in ' '.join(a.split())]) if a else '<p class="na">JB에 답 없음</p>'
                    else: at='<p class="na">JB에 답 없음</p>'
                    if see and 'h' in f: exs=''
                    elif 'h' in f and ex:
                        rest=[w for w in hl if w not in ' '.join(a.split())]; exs='<div class="calc">'+lines(aclean(ex),rest)+'</div>'
                    elif not see:
                        for w in hl:
                            if ' '.join(w.split()) not in ' '.join(a.split()): ERR.append(f'칠할 낱말이 답에 없음 {CUR}: {w}')
                    more=''
                    if ex and 'h' not in f: more+=f'<h5>JB 해설</h5>{lines(aclean(ex))}'
                    if r['key']: more+=f'<h5>정리본 핵심</h5>{lines(re.sub(r"^핵심 정리:?","",r["key"]).strip())}'
                    pic=f'<div class="pic">{imgs(r["im"],r["id"])}</div>' if r['im'] and ('p' in f) else ''
                    if 'p' in f and not r['im']: ERR.append('사진 없음 '+r['id'])
                    h.append(f'<article class="it{" lost" if lost else ""}" id="{r["id"]}" data-y="{",".join(r["y"])}" data-n="{len(r["y"])}">{pic}<div class="q"><span class="no">{n}</span><div class="qt">{lines(q)}</div></div><div class="a">{at}{exs}</div>'
                      +(f'<p class="m">{md(memo)}</p>' if memo else '')
                      +f'<div class="ft"><span class="ys">{ys}</span>'+(f'<span class="cn">{len(r["y"])}회</span>' if len(r['y'])>1 else '')+(f'<span class="pr">{E(pr)}</span>' if pr else '')+('<span class="pr">보기형</span>' if r['fmt']=='mc' else '')+(f'<button type="button" class="mb">해설</button>' if more else '')+f'<button type="button" class="ck" aria-pressed="false" aria-label="외웠음 표시">외움</button></div>'
                      +(f'<div class="more" hidden>{more}</div>' if more else '')+'</article>')
                    allit.append((r,n,s['k'],a))
                h.append('</div></div>' if pk else '</div>')
            h.append('</div>')
        h.append('</section>'); body.append(''.join(h)); s['n']=sum(len(g['it']) for g in s['g'])
    # 마지막 5분(단서 → 답) — essay/<SID>_quick.txt: '답 | 단서 {ID,ID} · …' · 연도는 카드에서 자동
    offk={s['k'] for s in secs if '범위 밖' in s['t'] or s['t'].startswith('답이 남아')}; need={r['id'] for r,_,k,_ in allit if k not in offk}; seen=set(); qh=[]; op=False
    for ln in (R/f'tools/quiz/essay/{S}_quick.txt').read_text(encoding='utf-8').split('\n'):
        if not ln.strip(): continue
        if ln.startswith('## '): qh.append(('</div>' if op else '')+f'<div class="qg"><h3>{E(ln[3:])}</h3>'); op=True; continue
        k,c=[x.strip() for x in ln.split('|',1)]
        def yy(m):
            I=m.group(1).split(','); Y=set()
            for i in I:
                if i not in need: ERR.append('5분: 없는 id '+i); continue
                seen.add(i); Y|=set(D[i]['y'])
            Y=sorted(Y,reverse=True); return f'<a class="yy{" yn" if Y and Y[0] in("2025","2024") else ""}" href="#{I[0]}">'+'·'.join(y[2:] for y in Y[:3])+('+' if len(Y)>3 else '')+'</a>'
        qh.append(f'<div class="qr"><b class="k">{E(k)}</b><p>{re.sub(r"\s*{([A-Z0-9,]+)}",yy,md(c))}</p></div>')
    qh.append('</div>')
    if need-seen: ERR.append('5분 요약에 빠진 문항 '+' '.join(sorted(need-seen)))
    quick=''.join(qh)
    # 자주 나온 문제(4번 이상 · 범위 밖·미복원 제외)
    off={s['k'] for s in secs if '범위 밖' in s['t'] or s['t'].startswith('답이 남아')}
    top=sorted([x for x in allit if len(x[0]['y'])>=4 and x[2] not in off],key=lambda x:(-len(x[0]['y']),-int(x[0]['y'][0])))
    short1=lambda t,m:(' '.join(t.split())[:m]+('…' if len(' '.join(t.split()))>m else ''))
    tp=''.join(f'<a href="#{r["id"]}"><b>{len(r["y"])}회</b><span>{E(short1(qclean(r["q"]),46))}</span><em>{E(short1(a,40))}</em></a>' for r,_,_,a in top)
    skiph=''.join(f'<li>{E(short1(qclean(D[i]["q"]),70))} — {E(w)}</li>' for i,w in skip.items())
    nav='<a href="#s0">5분 요약</a>'+''.join(f'<a href="#s{s["k"]}">{s["k"]} <span>{E(re.split(" — | · ",s["t"].replace("사진 단답 — ",""))[0])}</span> <i>{s["n"]}</i></a>' for s in secs)
    T=(R/'tools/quiz/essay_template.html').read_text(encoding='utf-8')
    years=sorted({y for r,*_ in allit for y in r['y']})
    out=T
    for k,v in dict(NOTE=NOTE[S],QUICK=quick,TITLE=title,SHORT=short,NAME=name,NAV=nav,BODY=''.join(body),TOP=tp,NTOP=str(len(top)),N=str(n),SKIP=skiph,NSKIP=str(len(skip)),NOBJ=str(len(D)-n-len(skip)),NALL=str(len(D)),Y0=years[0],Y1=years[-1]).items(): out=out.replace('{{'+k+'}}',v)
    if '{{' in out: ERR.append('틀에 남은 칸 '+re.search(r'\{\{\w+',out).group(0))
    for e in ERR: print('✗',e)
    print(S,'문항',n,'| 뺌',len(skip),'| 객관식·T/F',len(D)-n-len(skip),'| 전체',len(D),'| 자주',len(top),'| ✗',len(ERR),'|',round(len(out)/1e6,2),'MB')
    if ERR: return 1
    f=R/f'docs/quiz/{name}.html'; f.write_text(out,encoding='utf-8')
    if '--pdf' in sys.argv: pdf(f,name)
    return 0
def pdf(f,name):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(); g.goto(f.as_uri()); g.emulate_media(media='print',color_scheme='light')
        g.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); g.wait_for_function("[...document.querySelectorAll('.pic img')].every(i=>i.complete&&i.naturalWidth)")
        g.pdf(path=str(f.with_suffix('.pdf')),format='A4',print_background=True,margin=dict(top='11mm',bottom='12mm',left='10mm',right='10mm'),display_header_footer=True,header_template='<span></span>',footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#777"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',outline=True,tagged=True)
        b.close()
    print('PDF',f.with_suffix('.pdf').stat().st_size//1024,'KB')
if __name__=='__main__':
    sys.path.insert(0,str(R/'tools/quiz'))
    sys.exit(max(build(S) for S in ([x for x in sys.argv[1:] if x in OUT] or list(OUT))))
