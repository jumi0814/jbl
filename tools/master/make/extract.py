# JB 카드·예상문제를 팩에서 뽑아 강의별 JSON으로(에이전트 입력·기계 변환 초안)
import os,json,re,sys,collections
from bs4 import BeautifulSoup
OUT=(__import__('sys').argv[1].rstrip('/')+'/in/') if len(__import__('sys').argv)>1 else 'in/'
CIRC='①②③④⑤⑥⑦⑧⑨⑩'
def pack(sid):
    raw=open(f'docs/packs/{sid}.js',encoding='utf-8').read()
    s=raw.index('JBLHUB.register(')+16
    return json.loads(raw[s:raw.rindex(')')])
def txt(n):
    if n is None: return ''
    for b in n.find_all('br'): b.replace_with('\n')
    for b in n.find_all('button'):
        if 'cite' in (b.get('class') or []): b.replace_with(' [p.'+(b.get('data-p') or '')+']')
    t=n.get_text()
    return re.sub(r'[ \t]+',' ',t.replace('\u00a0',' ')).strip()
def lines(n):
    return [txt(x) for x in n.select('.ln')] if n else []
def jb(sid,j):
    by=collections.defaultdict(list)
    for id,h in j['cards'].items():
        a=BeautifulSoup(h,'html.parser').find('article')
        k=a.get('data-lec')
        q=a.select_one('.qtext')
        hasimg=bool(a.select_one('.qtext img, .qtext figure')) or bool(a.select_one('img'))
        d=dict(id=id,k=k,years=a.get('data-yrs','').split(),n=int(a.get('data-n') or 0),fmt=a.get('data-fmt'),v=a.get('data-v'),
               prof=a.get('data-prof'),yp=a.get('data-yp'),tier=a.get('data-tier'),st=a.get('data-st'),
               q=lines(q),img=hasimg)
        prev=a.select_one('.qprev')
        if prev: d['prev_form']=lines(prev)
        ja=a.select_one('.jbans')
        d['jb_answer']=lines(ja) if ja else []
        pa=a.select_one('.pans')
        if pa: d['older_answers']=[txt(x) for x in pa.select('.pv')]
        k1=a.select_one('.key1')
        d['key_points']=[txt(x) for x in k1.select('li')] if k1 else []
        chk=a.select_one('.chk')
        d['lecture_check']=[txt(x) for x in chk.select('li')][:14] if chk else []
        by[k].append(d)
    return by
def parse_pred_txt(sid):
    # tools/<sid>/pred.txt → 항목 목록
    P=[];cur=None
    for ln in open(f'tools/{sid.lower()}/pred.txt',encoding='utf-8'):
        ln=ln.rstrip('\n')
        if ln.startswith('@'):
            parts=[x.strip() for x in ln[1:].split(' | ')]
            cur=dict(k=parts[0].split()[-1],meta={})
            for p in parts[1:]:
                if '=' in p:
                    a,b=p.split('=',1);cur['meta'][a.strip()]=b.strip()
            P.append(cur)
        elif ln.startswith('Q:') and cur is not None: cur['Q']=ln[2:].strip()
        elif ln.startswith('A:') and cur is not None: cur['A']=ln[2:].strip()
        elif cur is not None and ln.strip() and not ln.startswith('#'):
            key='A' if 'A' in cur else 'Q'
            if key in cur: cur[key]+='\n'+ln
    return P
def clean(s):
    s=re.sub(r'\{e:\{n:(.*?)\}\}',r'💬 \1',s)
    for _ in range(3): s=re.sub(r'\{[a-z]+:([^{}]*)\}',r'\1',s)
    s=re.sub(r'\[\[(\w+):([\d\-,~]+)\]\]',r'[p.\2]',s)
    s=s.replace('==','')
    return re.sub(r'[ \t]+',' ',s).strip()
def split_opts(Q):
    # ①②③ 꼴 또는 '1) 2) 3)' 꼴
    for style in ('c','n'):
        if style=='c': idx=[(m.start(),CIRC.index(m.group()),1) for m in re.finditer('['+CIRC+']',Q)]
        else: idx=[(m.start(1),int(m.group(1))-1,2) for m in re.finditer(r'(?:^|\s)([1-9])\)',Q)]
        seq=[];want=0
        for pos,i,w in idx:
            if i==want: seq.append((pos,w));want+=1
        if want>=3:
            stem=Q[:seq[0][0]].strip();opts=[]
            for i,(pos,w) in enumerate(seq):
                end=seq[i+1][0] if i+1<len(seq) else len(Q)
                opts.append(Q[pos+w:end].strip())
            return stem,opts,style
    return Q.strip(),[],None
def parse_A(A,n):
    parts=[p.strip() for p in re.split(r'\s+/\s+',A)]
    ex=[None]*n;ok=[None]*n;extra=[];first=None
    for p in parts:
        m=re.match(r'^(['+CIRC+r']+)\s*(○|×|정답)?\s*(?:·\s*)?(.*)$',p,re.S)
        if m:
            ii=[CIRC.index(c) for c in m.group(1)];mark=m.group(2);rest=m.group(3).strip()
        else:
            m=re.match(r'^((?:[1-9]\)\s*(?:[○×]\s*)?)+)(?:·\s*)?(.*)$',p,re.S)
            if not m: extra.append(p);continue
            ii=[int(x)-1 for x in re.findall(r'([1-9])\)',m.group(1))]
            mm=re.findall(r'[○×]',m.group(1));mark=mm[-1] if mm else None;rest=m.group(2).strip()
        if first is None: first=(ii,mark)
        for i in ii:
            if i<n:
                ex[i]=(ex[i]+' / ' if ex[i] else '')+rest
                if mark in ('○','×'): ok[i]=(mark=='○')
    return ex,ok,extra,first
def preds(sid,keys):
    by=collections.defaultdict(list)
    P=parse_pred_txt(sid);cnt=collections.Counter()
    for p in P:
        k=p['k']
        if k not in keys: continue
        cnt[k]+=1
        Q=clean(p.get('Q',''));A=clean(p.get('A',''))
        stem,opts,style=split_opts(Q)
        d=dict(id=f'{k}-P{cnt[k]:03d}',k=k,t=p['meta'].get('t',''),pr=p['meta'].get('pr','중'),b=[x for x in p['meta'].get('b','').split(',') if x],why=p['meta'].get('why',''),Q=Q,A=A)
        if p['meta'].get('f'):   # 그림 문항: 쪽 그림 id + 가림막(쪽에 대한 %)
            d['f']=p['meta']['f'].split(',')[0].strip().replace(':','-')
            if p['meta'].get('m'): d['m']=[[float(v) for v in bx.split(',')] for bx in p['meta']['m'].split(';') if bx.strip()]
        if len(opts)>=3:
            ex,ok,extra,first=parse_A(A,len(opts))
            ans=first[0][0] if first and len(first[0])==1 and first[0][0]<len(opts) else None
            full=all(x for x in ex)
            d.update(kind='MC',stem=stem,opts=opts,expl=ex,ok=ok,extra=extra,a=ans,parsed=bool(ans is not None),full=full)
        else:
            d.update(kind='NONMC',parsed=False)
        by[k].append(d)
    return by,0
if __name__=='__main__':
    HAN=['BEM','NHI','INF','QUA','AIDS','HOS']
    jh=pack('HINS');J=jb('HINS',jh)
    for k,v in J.items(): json.dump(v,open(OUT+f'jb_HINS_{k}.json','w'),ensure_ascii=False,indent=1)
    jo=pack('OPATH');J2=jb('OPATH',jo)
    for k,v in J2.items(): json.dump(v,open(OUT+f'jb_OPATH_{k}.json','w'),ensure_ascii=False,indent=1)
    P,bad=preds('HINS',HAN+['HSYS','INS','MED','BLAW','PRAC'])   # 한동헌 단원 + 송영하 강의
    for k,v in P.items():
        json.dump(v,open(OUT+f'pred_{k}.json','w'),ensure_ascii=False,indent=1)
        print(k,len(v),'MC parsed',sum(1 for x in v if x.get('parsed')),'MC unparsed',sum(1 for x in v if x['kind']=='MC' and not x['parsed']),'nonMC',sum(1 for x in v if x['kind']=='NONMC'))
    for sid,pk in (('HINS',jh),('OPATH',jo)):   # 쪽 그림 목록(사진 자르기·슬라이드 붙이기 담당용) — {강의 키: [{id, page, hash}]}
        im=collections.defaultdict(list)
        for pid,h in pk['imgf']['lec'].items():
            k,n=pid.rsplit('-',1); im[k].append(dict(id=pid,page=int(n),hash=h))
        json.dump({k:sorted(v,key=lambda x:x['page']) for k,v in im.items()},open(OUT+f'img_{sid}.json','w'),ensure_ascii=False)
    os.makedirs(OUT+'gb',exist_ok=True)   # 그림 빈칸(가림막) 문항이 든 송영하 예상문제 — compose가 in/gb/에서 읽는다
    for k in ['HSYS','INS','MED','BLAW','PRAC']: json.dump(P[k],open(OUT+f'gb/pred_{k}.json','w'),ensure_ascii=False,indent=1)
    PO,_=preds('OPATH',['BX','REQ','IMM','OPMD','INFX','SOFT','BNT','ODT','PIG'])   # 병리 총정리 예상문제
    json.dump(PO,open(OUT+'pred_OPATH.json','w'),ensure_ascii=False,indent=1)
