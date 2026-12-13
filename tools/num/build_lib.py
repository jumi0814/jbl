"""넘버링 자료(12-08 사용자 "4Q materials 폴더에 넘버링 폴더를 추가해서 거기에 과목별 넘버링 자료를 추가했어 … 워드 불러오기로 안해도 너가 이걸 인식해서
과목별 넘버링으로 가장 최적으로 쉽게 추가 … 교수님별로, 우선순위 등등 나뉘어져있는 경우 … 보거나 부분/전체적으로 추가할 수 있고 수정")
맥 materials/4Q/넘버링/ → (push_materials.sh 2b · tools/num_push.py) → cloud-materials work/num/src4q/ → 이 도구 → 사이트 파일:
  docs/num/lib.js             과목마다 자료 목록(작음 — 넘버링 화면에서 '넘버링 자료'를 열 때만 읽음)
  docs/num/lib.<FID>.js       자료 하나(묶음·문제 — 그 자료를 열 때만)
  docs/num/img/lb-<해시>.<ext> 그림(화면에 보일 때만 받음 · seed 그림과 같은 폴더 — 이름 'lb-'로 가림)
  work/num/review_lib.md      검토 목록(사람이 볼 것 — 과목 못 정함·읽지 못한 파일·묶음·검토 표시)
읽는 방법 = 허브 'Word 파일 가져오기'와 같은 tools/num/docx.js를 크롬(playwright)에서 그대로(파서 하나).
사이트에 '넣는' 것은 아님 — 사용자가 내 넘버링 → '넘버링 자료'에서 보고 전체·묶음·문제 하나씩 골라 넣음(넣은 뒤에는 보통 문제처럼 고침).
  .venv/bin/python -I tools/num/build_lib.py [--src work/num/src4q] [--out docs/num]
과목 정하기: 경로의 폴더·파일 이름에 과목 이름(등록표 ko·mat·jb·short — 띄어쓰기 빼고 비교)이 들어 있으면 그 과목 · 둘 이상·없음 = 검토 목록에 '과목 못 정함'(넣을 과목은 화면에서 고를 수 있음 — sid '')
묶음: docx.js 강의 머리 줄('교수_강의'·'BANK') + 이 도구가 묶음 이름에서 우선순위 꼬리표(1순위·★★·필수·중요·상/중/하)를 따로 뽑음(pri)."""
import os, sys, json, base64, re, asyncio, hashlib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import jblpaths as J
import quarters as QS

NUM = os.path.join(J.TOOLS, 'num')
args = sys.argv[1:]
SRC = os.path.join(J.ROOT, args[args.index('--src') + 1]) if '--src' in args else os.path.join(J.WORK, 'num', 'src4q')
OUT = os.path.join(J.ROOT, args[args.index('--out') + 1]) if '--out' in args else os.path.join(J.DOCS, 'num')
IMG = os.path.join(OUT, 'img'); WK = os.path.join(J.WORK, 'num')
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
TXT = lambda h: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h or '')).strip()
nfc = lambda s: unicodedata.normalize('NFC', s or '')
sq = lambda s: re.sub(r'[\s_\-·.()\[\]]+', '', nfc(s)).lower()
PRI = [(re.compile(r'([1-9])\s*순위'), lambda m: f'{m.group(1)}순위'), (re.compile(r'우선\s*순위\s*[:：]?\s*(상|중|하|높음|보통|낮음|[1-9])'), lambda m: f'우선 {m.group(1)}'),
       (re.compile(r'(★{1,5}|☆{1,5})'), lambda m: m.group(1)), (re.compile(r'(최우선|필수|중요|꼭|핵심|기본|심화|부록|참고)'), lambda m: m.group(1)),
       (re.compile(r'(?:^|[\s(\[<])(상|중|하)(?:[\s)\]>]|$)'), lambda m: f'우선 {m.group(1)}')]

ALIAS = {'OMS2': ['구외', '구강외과', '구강악안면외과'], 'IMPL4': ['임플'], 'ANAT4': ['해부'], 'CONS4': ['보존'], 'GERI4': ['노인'], 'ESTH4': ['심미'],
         'PHARM4': ['약물', '약리'], 'RAD': ['영상'], 'OPATH': ['병리'], 'HINS': ['건강보험', '보험']}   # 12-08 실제 파일 이름('3-4Q 구외 넘버링'·'임플'·'해부학 넘버링') — 학생들이 부르는 줄임말
def subj_names():
    out = {}
    for k, v in QS.SUBJ.items():
        if v['q'] != QS.current(): continue
        out[k] = {sq(x) for x in (v.get('ko'), v.get('mat'), v.get('jb'), v.get('short'), *ALIAS.get(k, [])) if x and len(sq(x)) >= 2}
    return out

def pick_sid(path, names):
    """경로 조각(폴더 → 파일) 가운데 가장 안쪽에서 과목 이름이 하나만 맞는 곳"""
    parts = [nfc(x) for x in path.split('/')]
    for seg in reversed(parts):
        s = sq(os.path.splitext(seg)[0])
        hit = [k for k, ns in names.items() if any(n in s for n in ns)]
        # 이름이 다른 이름을 품는 경우(예 '임상치과보존학' ⊃ '보존') — 가장 긴 이름이 맞은 과목만
        if len(hit) > 1:
            best = max(max(len(n) for n in names[k] if n in s) for k in hit)
            hit = [k for k in hit if any(len(n) == best and n in s for n in names[k])]
        if len(hit) == 1: return hit[0]
    return ''

def pri_of(*texts):
    out = []
    for t in texts:
        t = nfc(t or '')
        for rx, f in PRI:
            for m in rx.finditer(t):
                v = f(m)
                if v not in out: out.append(v)
    return out

def prof_lec(sid):
    """tools/<sid>/subject.py PROF_LEC(옛 교수 포함 — 예 이재일 → BIO) — 글로만 읽음(ast)"""
    import ast
    p = os.path.join(J.TOOLS, sid.lower(), 'subject.py')
    try:
        t = open(p, encoding='utf-8').read(); i = t.index('PROF_LEC = {'); d = 0
        for j in range(i + 11, len(t)):
            d += {'{': 1, '}': -1}.get(t[j], 0)
            if d == 0: return ast.literal_eval(t[i + 11:j + 1])
    except Exception: pass
    return {}

def lect_guess(sid, secs):
    """묶음 → 이 과목 사이트 강의 추천(화면에서 바꿀 수 있음) — 제목·옛 제목·강의 파일 이름(25·26 파일 · 수업 표 이름)과 견줌 + 같은 교수(지금 · PROF_LEC 옛 교수) + 영문 약어(MMA·POPA·TEMS)"""
    p = os.path.join(J.DOCS, 'packs', f'{sid}.js')
    if not sid or not os.path.exists(p): return
    try: L = J._load_js(p)['lect']
    except Exception: return
    PL = prof_lec(sid)
    prof = lambda s: re.split(r'[(\s·,]', nfc(s or '').strip())[0]
    def dice(a, b):
        if not a or not b: return 0
        A = {a[i:i + 2] for i in range(len(a) - 1)}; B = {b[i:i + 2] for i in range(len(b) - 1)}
        return 2 * len(A & B) / (len(A) + len(B)) if A and B else 0
    def texts(l):
        out = [l.get('title', '')] + list((l.get('oldTitles') or {}).values())
        for seg in re.split(r'\s\+\s', l.get('file') or ''):
            seg = re.sub(r'\s*\(.*$', '', seg); seg = re.sub(r'^\d{6}_[^_]{1,12}_\s*', '', seg); out.append(seg)
        out += re.findall(r"'([^']{4,60})'", l.get('file') or '')
        return [sq(x) for x in out if x and len(sq(x)) >= 3]
    for s in secs:
        st = sq(re.sub(r'\(.*?\)', '', s['t'])) or sq(s['t'])
        toks = set(re.findall(r'\b[A-Z]{3,6}\b', s['t']))
        sc = []
        for l in L:
            tx = texts(l); best = 0
            for t in tx:
                if len(st) >= 4 and st in t: best = max(best, 1.3)   # 묶음 제목이 강의 파일 이름 안에 그대로(예 '…요인2' ⊂ 251118 파일)
                elif len(t) >= 6 and t in st: best = max(best, 1.0 + 0.2 * len(t) / len(st))   # 강의 이름이 묶음 제목 안에(짧을수록 약하게)
                best = max(best, dice(st, t))
            pm = s.get('prof') and (prof(s['prof']) == prof(l.get('prof')) or l['k'] in PL.get(prof(s['prof']), []))
            tk = any(t == l['k'] or re.search(r'\b' + t + r'\b', l.get('title', '')) for t in toks)
            sc.append((best + (0.6 if pm else 0) + (1.0 if tk else 0), l['k'], pm))
        sc.sort(key=lambda x: -x[0])
        mine = [x for x in sc if x[2]]
        if sc and sc[0][0] >= 0.9 and (len(sc) == 1 or sc[0][0] - sc[1][0] >= 0.05): s['lk'] = sc[0][1]
        elif len(mine) == 1: s['lk'] = mine[0][1]

def jb_links():
    """tools/num/lib_jb.json(자료 문제 id → JB 문항 id들 — '~id' = 같은 축이지만 다른 문제(관련 기출 표시만)) · tools/num/lib_match.py가 만듦"""
    p = os.environ.get('JBL_LIB_JB') or os.path.join(NUM, 'lib_jb.json')   # 시험은 JBL_LIB_JB로 다른 파일
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
def pr_links():
    """12-10 tools/num/lib_pr.json(자료 문제 id → 예상문제 id(aid — 넘버링 출처 id)들 · 사실상 같은 문제 — 화면은 자동 합침이 아니라 '겹침(확인)'으로) · 감사 담당 cfg pred_same을 화면 담당이 쌍마다 읽고 확정"""
    p = os.environ.get('JBL_LIB_PR') or os.path.join(NUM, 'lib_pr.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
_CY = {}
def card_yrs(sid):
    """그 과목 팩 JB 카드 id → 출제 연도(data-yrs — 26판 반영 뒤엔 25년 포함)"""
    if sid not in _CY:
        _CY[sid] = {}
        try:
            for cid, h in (J._load_js(os.path.join(J.DOCS, 'packs', f'{sid}.js')).get('cards') or {}).items():
                m = re.search(r'data-yrs="([^"]*)"', h[:1600])
                _CY[sid][cid] = sorted({(2000 + int(y)) if int(y) < 100 else int(y) for y in (m.group(1).split() if m else []) if y.isdigit()}, reverse=True)
        except Exception: pass
    return _CY[sid]

async def main():
    man_p = os.path.join(SRC, 'manifest.json')
    if not os.path.exists(man_p): sys.exit(f'넘버링 자료 목록 없음 {man_p} — 맥에서 git pull && sh tools/push_materials.sh 뒤 클라우드에서 sh tools/cloud_materials.sh --q 4q')
    man = json.load(open(man_p, encoding='utf-8'))
    names = subj_names()
    os.makedirs(IMG, exist_ok=True); os.makedirs(WK, exist_ok=True)
    from playwright.async_api import async_playwright
    LINKS = jb_links(); PRL = pr_links()
    keep_img = set(); index = []; review = ['# 넘버링 자료 검토 목록(tools/num/build_lib.py)', '']; skipped = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.set_content('<!doctype html><meta charset="utf-8"><body></body>')
        await pg.add_script_tag(path=os.path.join(NUM, 'docx.js'))
        for f in man['files']:
            rel = f['p']; fp = os.path.join(SRC, rel)
            if not rel.lower().endswith('.docx'): skipped.append((rel, '아직 Word(.docx)만 읽음 — 이 형식은 따로 봄')); continue
            if not os.path.exists(fp): skipped.append((rel, '파일 없음(cloud_materials로 받았는지)')); continue
            fid = 'L' + hashlib.md5(rel.encode()).hexdigest()[:8]
            b64 = base64.b64encode(open(fp, 'rb').read()).decode()
            try:
                r = await pg.evaluate("""async b64 => { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
                    return await JBLDOCX.parse(u.buffer, {img: 'id', maxW: 1100, q: 0.8}); }""", b64)
            except Exception as e:
                skipped.append((rel, f'Word를 읽지 못함: {str(e)[:120]}')); continue
            sid = pick_sid(rel, names)
            items = r['items']
            for h, im in r['images'].items():
                m = re.match(r'data:image/(\w+);base64,(.*)', im['d'])
                ext = {'jpeg': 'jpg'}.get(m.group(1), m.group(1)); fn = f'lb-{h}.{ext}'
                open(os.path.join(IMG, fn), 'wb').write(base64.b64decode(m.group(2))); keep_img.add(fn)
                for it in items:
                    for k in ('q', 'a', 'st'): it[k] = it[k].replace(f'data-nimg="{h}"', f'data-nimg="{fn}"')
            title = nfc(r.get('title') or os.path.splitext(os.path.basename(rel))[0]).strip()
            fname = os.path.splitext(os.path.basename(rel))[0]
            lk = {}; secs = []
            for s_ in r['sections']:
                k0 = 'S' + hashlib.md5(re.sub(r'\s+', '', s_['title']).encode()).hexdigest()[:6]; k1 = k0; n = 2
                while k1 in lk.values(): k1 = f'{k0}-{n}'; n += 1
                lk[s_['k']] = k1
                if s_['n']:
                    secs.append({'k': k1, 't': nfc(s_['title']), 'raw': nfc(s_['raw']), 'prof': nfc(s_.get('prof') or ''), 'lab': nfc(s_.get('lab') or ''),
                                 'pri': pri_of(s_['raw'], s_.get('lab')), 'n': s_['n']})
            lect_guess(sid, secs)
            # 파일 이름·폴더의 우선순위·교수(예 '1순위_임영준.docx') — 묶음 꼬리표에 없을 때만 파일 전체 꼬리표로
            fpri = pri_of(rel)
            out = []; used = {}
            for it in items:
                lt = next((s['title'] for s in r['sections'] if s['k'] == it['lec']), '')
                h = hashlib.md5((re.sub(r'\s+', '', lt) + '|' + re.sub(r'\s+', '', TXT(it['q']))).encode()).hexdigest()[:8]
                n = used.get(h, 0) + 1; used[h] = n; iid = h if n == 1 else f'{h}-{n}'
                o = {'id': f'lb:{fid}:{iid}', 'lec': lk.get(it['lec'], it['lec']), 'q': it['q'], 'a': it['a'], 'st': it['st'], 'yrs': it['yrs'], 'tags': it['tags'], 'lab': it['lab'], 'pos': it['pos']}
                if it.get('note'): o['note'] = it['note']
                if it.get('rv'): o['rv'] = it['rv']
                lnk = LINKS.get(o['id']) or []; CY = card_yrs(sid) if sid else {}
                same = [x for x in lnk if not x.startswith('~') and x in CY]; jrel = [x[1:] for x in lnk if x.startswith('~') and x[1:] in CY]
                if same:   # 12-08 JB와 같은 문제 = 출제 연도(팩 data-yrs — 26판의 25년 포함)를 자료 문제에도 · 화면은 넣을 때 팩에서 다시 읽음(늘 지금 연도)
                    o['jb'] = same; o['y0'] = list(o['yrs']); o['yrs'] = sorted(set(o['yrs']) | {y for c in same for y in CY[c]}, reverse=True)   # 12-10 y0 = 자료에 적힌 연도만 — 화면에서 '이 기출과 다른 문제임'으로 끊으면 연도도 y0으로
                if jrel: o['jr'] = [{'id': c, 'yrs': CY[c]} for c in jrel]
                if PRL.get(o['id']): o['pr'] = list(PRL[o['id']])   # 12-10 같은 예상문제(aid) — 없어도 되는 필드
                out.append(o)
            meta = {'id': fid, 'sid': sid, 't': title, 'by': nfc(r.get('author') or ''), 'file': fname, 'path': rel, 'legend': r['legend'], 'layout': r['layout'], 'n': len(out), 'pri': fpri,
                    'flags': [x['m'] for x in r['flags'] if x.get('k') not in ('hdrswap', 'nohdr')], 'img': len(r['images'])}   # 12-13 머리 줄 뒤바뀜·머리 줄 없음 = 읽는 법 알림(검토 목록에만 — 화면 경고 줄로는 안 띄움)
            tg = {}
            for o in out:
                for t in o.get('tags') or []: tg[t] = tg.get(t, 0) + 1
            if tg: meta['tg'] = dict(sorted(tg.items(), key=lambda kv: -kv[1]))   # 12-13 꼬리표별 문제 수(자료 목록 칩 — 최신기출 37 · 탈대비 55)
            body = {'meta': meta, 'secs': secs, 'items': out}
            open(os.path.join(OUT, f'lib.{fid}.js'), 'w', encoding='utf-8').write('window.JBLNUM_LIBD=window.JBLNUM_LIBD||{};JBLNUM_LIBD[' + js(fid) + ']=' + js(body) + ';\n')
            index.append(dict(meta, v=hashlib.md5(js(body).encode()).hexdigest()[:8],
                              secs=[{'k': s['k'], 't': s['t'], 'prof': s['prof'], 'lab': s['lab'], 'pri': s['pri'], 'n': s['n']} for s in secs],
                              ns=sum(1 for o in out if TXT(o['st'])), nrv=sum(1 for o in out if o.get('rv')), njb=sum(1 for o in out if o.get('jb')), **({'prl': {o['id']: o['pr'] for o in out if o.get('pr')}} if any(o.get('pr') for o in out) else {})))   # 12-10 prl = 이 자료의 '같은 예상문제' 표(목록에도 — 예상문제를 넣을 때 반대 방향 겹침)
            review += [f'## {rel}', f'- 과목 {sid or "⚠ 못 정함(화면에서 고름)"} · 제목 「{title}」 by {meta["by"] or "-"} · 범례 {r["legend"]} · 형식 {r["layout"]} · 묶음 {len(secs)} · 문제 {len(out)} · 스토리 있음 {index[-1]["ns"]} · 그림 {len(r["images"])} · 검토 표시 {index[-1]["nrv"]}'
                       + (f' · 파일 꼬리표 {fpri}' if fpri else '')]
            for s in secs: review.append(f'  - 묶음 「{s["t"]}」 교수 {s["prof"] or "-"} · {s["lab"] or ""} {s["pri"] or ""} · {s["n"]}문제 → 강의 {s.get("lk", "(새 강의)")}')
            for fl in r['flags']: review.append(f'  - 문서 알림: {fl["m"]}')
            review.append('')
            print(f'{rel}: {sid or "과목?"} · 묶음 {len(secs)} · 문제 {len(out)} · 그림 {len(r["images"])} · 검토 {index[-1]["nrv"]}')
        await b.close()
        if errs: sys.exit('pageerror ' + '; '.join(errs[:3]))
    for fn in os.listdir(IMG):   # 'lb-' 그림만 정리(seed 그림은 build_seed 몫)
        if fn.startswith('lb-') and fn not in keep_img: os.remove(os.path.join(IMG, fn))
    if not os.listdir(IMG): os.rmdir(IMG)
    for fn in os.listdir(OUT):   # 목록에서 빠진 자료 파일
        if fn.startswith('lib.L') and fn.count('.') == 2 and fn.split('.')[1] not in {x['id'] for x in index}: os.remove(os.path.join(OUT, fn))
    open(os.path.join(OUT, 'lib.js'), 'w', encoding='utf-8').write('window.JBLNUM_LIB=' + js(index) + ';\n')
    if skipped:
        review += ['## 읽지 않은 파일'] + [f'- {a}: {b_}' for a, b_ in skipped]
    open(os.path.join(WK, 'review_lib.md'), 'w', encoding='utf-8').write('\n'.join(review) + '\n')
    print('lib.js: 자료', len(index), '· 과목', sorted({x['sid'] or '?' for x in index}), '· 문제', sum(x['n'] for x in index), '· 그림', len(keep_img), '· 읽지 않음', len(skipped))
    for a, b_ in skipped: print('  ? ', a, '—', b_)
    if OUT == os.path.join(J.DOCS, 'num'): print('다음: .venv/bin/python tools/num/build_num.py (docs/num 판 번호 NUMV — 브라우저가 새 자료를 받게) → 허브 검사 → 배포')

asyncio.run(main())
