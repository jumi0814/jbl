#!/usr/bin/env python3
"""작업 폴더(in/·out/)의 결과를 tools/master/data/*.json으로 모은다.

    python3 tools/master/make/compose.py <작업 폴더>

- 개념 과목: out/concept_<KEY>.json(검수판)이 있으면 그것, 없으면 in/concept_<KEY>.json
- 문제풀이 과목(한동헌): 단원마다 out/<UNIT>_{jb,ox,mc,predfix}.json + in/unit_<UNIT>.json의 기계 변환 예상
"""
import json, os, re, sys

B = sys.argv[1].rstrip('/') + '/'
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data')
L = lambda p, d=None: json.load(open(B + p, encoding='utf-8')) if os.path.exists(B + p) else d

CONCEPT = {'OPATH': ['BX', 'REQ', 'IMM', 'OPMD', 'INFX', 'SOFT', 'BNT', 'ODT', 'PIG'], 'HINS': ['HSYS', 'INS', 'MED', 'BLAW', 'PRAC']}
UNITS = [
    dict(k='BLD', name='혈액관리법', short='혈액', lec='혈액·응급·마약 강의 p.1~10'),
    dict(k='EMG', name='응급의료에 관한 법률', short='응급', lec='혈액·응급·마약 강의 p.11~28'),
    dict(k='NAR', name='마약류 관리에 관한 법률', short='마약류', lec='혈액·응급·마약 강의 p.29~62'),
    dict(k='NHI', name='국민건강보험', short='건강보험', lec='국민건강보험 강의'),
    dict(k='INF', name='감염병예방법', short='감염병', lec='감염병의 예방 및 관리에 관한 법률 강의'),
    dict(k='QUA', name='검역법', short='검역', lec='검역법 강의'),
    dict(k='AIDS', name='후천성면역결핍증 예방법', short='AIDS', lec='후천성면역결핍증 예방법 강의'),
    dict(k='HOS', name='호스피스·연명의료결정법', short='연명의료', lec='호스피스·완화의료 및 연명의료결정법 강의'),
]
WHO = r'장관|청장|시·도지사|시장·군수·구청장|보건소장|검역소장|공단|심사평가원|위원회|대통령령|보건복지부령'
NUM = r'\d+\s*(?:년|개월|주|일|시간|분|명|인|회|만\s?원|원|%|퍼센트|킬로그램|kg|세|도|급|개|차례|배)'


def tags_for(p, extras):
    head = p['t'] + ' ' + p['why']
    body = p['stem'] + ' ' + ' '.join(p['opts'])
    t = []
    if re.search(r'숫자|수치|기한|기간|연도|주기|몇 ', head) or sum(1 for o in p['opts'] if re.search(NUM, o)) >= 2 or re.search(r'몇 (?:년|일|시간|명|개월)|언제까지|이내', p['stem']):
        t.append('수치')
    if re.search(r'주체|누가|누구|기관|지정권자|받는 사람|주어', head) or sum(1 for o in p['opts'] if re.search(WHO, o)) >= 3:
        t.append('주체')
    if re.search(r'맞바꿈|바꾸|바꿈|뒤집|함정|구별|혼동|vs|짝', head) or any('⚠' in x for x in extras):
        t.append('혼동')
    if re.search(r'정의|용어|목록|해당하지 않는|해당하는|아닌 것|범위|종류', head + ' ' + p['stem']):
        t.append('정의')
    if re.search(r'벌금|과태료|징역|벌칙|처벌', body):
        t.append('벌칙')
    if re.search(r'연혁|제정|개정', p['stem']):
        t.append('연혁')
    if re.search(r'판례|판결|헌재|헌법재판소|대법원', body):
        t.append('판례')
    return t or ['정의']


def ptxt(s):
    return re.sub(r'\s*\[p\.([\d\-,~ ]+)\]', r' (p.\1)', s or '').strip()


def pred_item(p, fix, JB):
    stem = fix.get('stem', p['stem'])
    opts = fix.get('opts', p['opts'])
    expl = fix.get('expl', p['expl'])
    a = fix.get('a', p['a'])
    ok = fix.get('ok', p['ok'])
    extras = p.get('extra', [])
    trap = ' / '.join(re.sub(r'^⚠\s*(?:함정\s*[:：]?)?\s*', '', x) for x in extras if x.startswith('⚠'))
    tip = ' / '.join(x for x in extras if not x.startswith('⚠'))
    m = re.search(r'\[p\.(\d+)', p['A'])
    yrs = sorted({y for b in p['b'] if b in JB for y in JB[b]['years']}, reverse=True)
    n = max([JB[b]['n'] for b in p['b'] if b in JB] or [0])
    it = dict(id=p['id'], u=p['unit'] if 'unit' in p else p['k'], kind='MC', src='예상', q=stem,
              opts=[dict(t=o, ok=(ok[i] if i < len(ok) else None), e=ptxt(expl[i] if i < len(expl) else '')) for i, o in enumerate(opts)],
              a=a, why=fix.get('why', ''), tip=ptxt(fix.get('tip', tip)), trap=ptxt(fix.get('trap', trap)),
              p=m.group(1) if m else '', pr=p['pr'], tags=fix.get('tags') or tags_for(p, extras),
              hot=bool(p['pr'] == '상' and p['b']) or n >= 2, jb=p['b'], yrs='·'.join(yrs),
              basis=(p['t'] + ' — ' + p['why']).strip(' —'))
    if it['why']:   # 2차 해설이 붙은 문항: 내부용 출제 근거 줄은 내지 않고, 쪽은 해설에 나온 쪽 모두
        del it['basis']
        pg = sorted({int(x) for o in it['opts'] for x in re.findall(r'\(p\.(\d+)', o['e'])} | ({int(it['p'])} if it['p'] else set()))
        it['p'] = ', '.join(map(str, pg[:4]))
    return it


# JB 답이 '??'·미복원이라 정답을 정할 수 없는 기출: id → 발문에서 지울 덧말(정규식)
NOANS = {'BLD-JB30': r'\s*\(혈액관리법으로 볼 때[^)]*\)'}


def han():
    JB = {}
    for u in UNITS:
        for j in (L(f"in/unit_{u['k']}.json") or {}).get('jb', []):
            JB[j['id']] = j
    items = []
    stat = {}
    for u in UNITS:
        k = u['k']
        unit = L(f'in/unit_{k}.json')
        jb = L(f'out/{k}_jb.json', [])
        ox = L(f'out/{k}_ox.json', [])
        mc = L(f'out/{k}_mc.json', [])
        pf = L(f'out/{k}_predfix.json', {})
        px = L(f'out/{k}_predx.json', {})   # 2차: 보기 해설·출제 포인트 다시 쓴 것(brief_predx.md)
        for q in jb:
            q['u'] = k; q['src'] = '기출'; q.setdefault('hot', True)
            if q['id'] in NOANS:   # JB에 답이 없는 기출은 답을 정하지 않는다(채점 없음) — 사용자 원칙 '불확실하면 확정하지 않음'
                q['a'] = None
                q['q'] = re.sub(NOANS[q['id']], '', q['q']).strip()
                q['trap'] = re.sub(r'이 문항이 [^.]*답으로 두었지만,[^.]*답이다\.', '어느 법의 문제로 보느냐에 따라 답이 갈려(JB 해설) 정답을 정하지 않고 채점도 하지 않는다.', q.get('trap', '')).replace('JB 답으로만 암기', 'JB 해설의 두 갈래로만 암기')
        for q in ox:
            q['u'] = k; q['src'] = 'OX'
        for q in mc:
            q['u'] = k
            if q['kind'] == 'OX':
                q['src'] = 'OX'
        preds = []
        for p in unit['pred']:
            fx = {**pf.get(p['id'], {}), **{a: b for a, b in px.get(p['id'], {}).items() if b not in (None, '', [])}}
            if p['kind'] != 'MC' or fx.get('drop'):
                continue
            p['unit'] = k
            preds.append(pred_item(p, fx, JB))
        for q in jb + ox + mc:
            for f in ('why', 'tip', 'trap', 'fix', 'orig', 'key'):
                if isinstance(q.get(f), str):
                    q[f] = re.sub(r'^v=\w+\s*[—:·-]\s*', '', q[f].strip())   # 담당이 남긴 내부 표지는 화면에 내지 않음
            if isinstance(q.get('jb'), list) and not q.get('yrs') and q.get('src') != '기출':
                ys = sorted({y for b in q['jb'] if b in JB for y in JB[b]['years']}, reverse=True)
                q['yrs'] = '·'.join(ys)
        # 다빈출 = 2회 이상 나온 기출 + 그 축에 걸린 중요도 상 문항(기출이 없는 단원은 담당이 꼽은 중요도 상)
        def jbn(q):
            return max([JB[b]['n'] for b in (q.get('jb') or []) if b in JB] or [0])
        for q in jb:
            q['hot'] = q.get('n', 1) >= 2
        for q in ox + preds + mc:
            q['hot'] = q.get('pr') == '상' and (jbn(q) >= 2 or (not jb and bool(q.get('hot'))))
        items += jb + ox + preds + mc
        stat[k] = (len(jb), len(ox), len(preds), len(mc))
    items = apply_review('HAN', items)
    json.dump(dict(units=UNITS, items=items, tables=TABLES), open(os.path.join(DATA, 'HAN.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in stat.items():
        print(f'  {k}: 기출 {v[0]} · OX {v[1]} · 예상(기계 변환) {v[2]} · 변환·보강 {v[3]}')
    print('  합계', len(items))


B3 = ['BLD', 'EMG', 'NAR']
TABLES = dict(
    file='tools/hins/tables.txt',
    keys=dict(BEM=B3, NHI=['NHI'], INF=['INF'], QUA=['QUA'], AIDS=['AIDS'], HOS=['HOS']),
    over=[
        dict(t='후천성면역결핍증 예방법 전체정리', cats=['sum']),
        dict(t='혈액관리법·응급의료법·마약류관리법 전체정리', cats=['sum']),
        dict(t='호스피스·연명의료결정법 전체정리', cats=['sum']),
        dict(t='감염병의 예방 및 관리에 관한 법률 전체정리', cats=['sum']),
        dict(t='검역법 전체정리', cats=['sum']),
        dict(t='전체정리표 국민건강보험', cats=['sum']),
        dict(t='총정리표 정의 — 들어가는 것', cats=['cmp', 'def']),
        dict(t='총정리표 주체 — 누가 허가', cats=['who']),
        dict(t='채혈금지 공통기준', cats=['num'], units=['BLD']),
        dict(t='헌혈 종류별 채혈금지 기준', cats=['num'], units=['BLD']),
        dict(t='질병별 채혈금지 기준 vs', cats=['cmp'], units=['BLD']),
        dict(t='혈액·응급·마약 숫자 모음', cats=['num']),
        dict(t='응급의료기관 지정', cats=['who'], units=['EMG']),
        dict(t='응급의료 상황별 처리', cats=['cmp'], units=['EMG']),
        dict(t='마약류 세 가지와 한외마약', cats=['cmp', 'def'], units=['NAR']),
        dict(t='마약 종류와 분류', cats=['def'], units=['NAR']),
        dict(t='마약류취급자 9', cats=['who', 'def'], units=['NAR']),
        dict(t='마약류 관리 방법', cats=['num', 'def'], units=['NAR']),
        dict(t='전 세계 진료비 지불제도 5', cats=['cmp']),
        dict(t='검진 대상과 결과 통보', cats=['who', 'def']),
        dict(t='혈액·장기·조직 등의 검사와 금지', cats=['def']),
        dict(t='제정·개정 연혁', cats=['num']),
        dict(t='총정리표 기출 보기 옳음', cats=['cmp']),
        dict(t='기관·위원회 — 누가 두나', cats=['who']),
        dict(t='총정리표 몇 명·몇 년·누가', cats=['num', 'who']),
        dict(t='총정리표 누가·어디에·언제 ①', cats=['who', 'num']),
        dict(t='총정리표 누가·어디에·언제 ②', cats=['who']),
        dict(t='총정리표 열거 목록', cats=['def']),
        dict(t='26 새 쪽', cats=['cmp']),
        dict(t='고위험병원체', cats=['who', 'def']),
    ])


def concept():
    for sid, keys in CONCEPT.items():
        out = []
        for k in keys:
            new = L(f'out/concept_{k}.json')
            out.append(new or L(f'in/concept_{k}.json'))
            print(f"  {sid}/{k}: {'검수판' if new else '이전 판(검수 전)'} · 카드 {len(out[-1]['cards'])}")
        open(os.path.join(DATA, sid + '.json'), 'w', encoding='utf-8').write(undeck(json.dumps(out, ensure_ascii=False, indent=1)))


# ── 병리 총정리: 감별·문제 풀이 자료(data/OPATH_drill.json) ─────────────────
OP = [('BX', '생검', '윤혜정'), ('REQ', '의뢰서', '오규영'), ('IMM', '면역매개', '오규영'), ('OPMD', 'OPMD', '윤혜정'),
      ('INFX', '감염', '오규영'), ('SOFT', '종창', '오규영'), ('BNT', '비치성 종양', '오규영'), ('ODT', '치성종양', '오규영'),
      ('PIG', '색소', '윤혜정')]
CIRC = '①②③④⑤⑥⑦⑧⑨⑩'


def undeck(txt):
    """작업 말 '덱'(슬라이드 묶음)을 '강의자료'로 풀어 쓴다(조사도 맞춤)."""
    txt = re.sub(r'(?<![가-힣])덱으로', '강의자료로', txt)
    txt = re.sub(r'(?<![가-힣])덱은', '강의자료는', txt)
    txt = re.sub(r'(?<![가-힣])덱이(?![가-힣])', '강의자료가', txt)
    txt = re.sub(r'(?<![가-힣])덱엔', '강의자료에는', txt)
    return re.sub(r'(?<![가-힣])덱(?=에|의|과|도|$|[^가-힣])', '강의자료', txt)


def bold(s):
    """원고 강조 표지 → 화면 굵은 글씨(**…**)."""
    s = s or ''
    for _ in range(3):
        s = re.sub(r'\{r:([^{}]*)\}', r'**\1**', s)
        s = re.sub(r'\{[a-z]+:([^{}]*)\}', r'\1', s)
    return s.strip()


def plain(s):
    return re.sub(r'\*\*(.+?)\*\*', r'\1', bold(s))


def plainword(s):
    """출제 근거 줄의 속어를 풀어 쓴다(짤 = 이전 해에 나온 문제 · 탈 = 새 문제)."""
    s = s.replace('그림빵', '그림 빈칸')
    s = re.sub(r'(?<![가-힣])짤(?=[ (]|$)', '기출', s)
    s = re.sub(r'(?<![가-힣])탈(?=[ (]|$)', '새 문항', s)
    return s


def yexp(label):
    """'2025·24·23 전임' → (['2025','2024','2023'], 덧말)"""
    m = re.match(r'^([\d·]+)\s*(.*)$', label.strip())
    if not m:
        return [], label
    ys = []
    for y in m.group(1).split('·'):
        if y:
            ys.append(y if len(y) == 4 else '20' + y)
    return ys, m.group(2).strip()


def ylab(ys):
    ys = sorted({(y if len(y) == 4 else '20' + y) for y in ys}, reverse=True)
    return '·'.join([ys[0]] + [y[2:] for y in ys[1:]]) if ys else ''


TYPEQ = {'임상': '이 임상 사진이 보여 주는 병소(소견)는?', '조직': '이 조직 사진이 보여 주는 병소(소견)는?', '영상': '이 방사선 사진이 보여 주는 병소(소견)는?',
         '면역형광': '이 면역형광 사진이 보여 주는 병소(소견)는?', '육안': '이 육안 표본 사진이 보여 주는 병소(소견)는?'}
TORD = ['임상', '영상', '육안', '조직', '면역형광', '도식', '기구·절차']
FTYPE = {'임상': ['임상', '육안'], '영상': ['영상'], '조직': ['조직', '면역형광'], '검사': ['면역형광', '조직', '기구·절차', '도식']}


# 검수에서 고친 조각(담당 보고의 '판단이 들어간 곳' 가운데 근거가 약한 것)
# ── 최종 검토(12-14) 반영: 독립 검토자의 고침 목록 review/fix_*.json ───────────
# {"id","drop":true} = 문항 빼기 · {"id","set":{…}} = 칸 고치기(값 null = 칸 지움) · {"pic":<사진 id>,"set":{…}} = 사진 기록 고치기 · {"id","note"} = 기록만
REVIEW = {'OPATH': ['OPATH_pic', 'OPATH_q', 'OPATH_lead'], 'HINS': ['HINS_a', 'HINS_b', 'HINS_lead'], 'HAN': ['HAN']}
REVLOG = []
PICREV = {}


def rev_entries(sid):
    out = []
    for n in REVIEW[sid]:
        for e in L(f'review/fix_{n}.json', []) or []:
            out.append(dict(e, _f=n))
    return out


def pic_rev():
    r = {}
    for e in rev_entries('OPATH'):
        if e.get('pic') and e.get('set'):
            r.setdefault(e['pic'], {}).update(e['set'])
    return r


def apply_review(sid, items):
    es = [e for e in rev_entries(sid) if e.get('id')]
    ids = {i['id'] for i in items}
    drop = {e['id'] for e in es if e.get('drop')}
    sets = {}
    for e in es:
        if e.get('set') and not e.get('drop'):
            sets.setdefault(e['id'], {}).update(e['set'])
    miss = sorted((drop | set(sets)) - ids)
    out = []
    for it in items:
        if it['id'] in drop:
            continue
        for k, v in sets.get(it['id'], {}).items():
            if v is None:
                it.pop(k, None)
            else:
                it[k] = v
        out.append(it)
    REVLOG.append((sid, len(drop & ids), len(set(sets) & ids), sum(1 for e in es if e.get('note')), miss))
    return out


LESFIX_F = os.path.join(HERE, 'review', 'fix_les.json')
LESFIX = json.load(open(LESFIX_F, encoding='utf-8')) if os.path.exists(LESFIX_F) else []


def lesfix(xs):
    """병소 한눈표 고침(12-16 사진 퀴즈 검토 — opq_enrich.py와 같은 파일): set = 칸 바꿈 · add = 칸 끝에 더함."""
    X = {x['id']: x for x in xs}
    for e in LESFIX:
        x, f = X.get(e.get('les')), e.get('field')
        if not x or not f:
            continue
        if f == 'key':
            if e.get('set') is not None:
                x['key'] = e['set'] if isinstance(e['set'], list) else [e['set']]
            if e.get('add'):
                x['key'] = (x.get('key') or []) + ([e['add']] if isinstance(e['add'], str) else e['add'])
        else:
            if e.get('set') is not None:
                x[f] = e['set']
            if e.get('add'):
                if isinstance(e['add'], list):
                    x[f] = list(x.get(f) or []) + [b for b in e['add'] if b not in (x.get(f) or [])]
                else:
                    x[f] = ((x.get(f) or '').rstrip() + ' · ' + e['add']).strip(' ·')



PICFIX = {
    'ODT-10a': dict(see=''),   # p.11 필기는 "방사선사진은 없지만 …"으로 시작 — 이 CT를 가리킨 말이 아님
    'INFX-27a': dict(name='매독(Syphilis) — 슬라이드에서 이기 매독 · 점막반(mucous patch) 글 옆에 놓인 사진'),   # 사진 캡션 없음 — 위치로만 이음
}


def load_pics(k):
    ps = (L(f'out/pic_{k}.json') or dict(pics=[]))['pics']
    for p in ps:
        p.update(PICFIX.get(p['id'], {}))
        p.update(PICREV.get(p['id'], {}))
        p.update({e['field']: e['set'] for e in LESFIX if e.get('pic') == p['id'] and e.get('set') is not None})
    return [p for p in ps if not p.get('drop')]   # drop = 사진이 아니거나 잘못 자른 조각(검토자)


def pick_pics(ps, n, prefer=()):
    """병소에 붙은 사진에서 n장 — prefer 종류 먼저, 그다음 종류가 겹치지 않게(임상 → 영상 → 조직 순)."""
    out = [p for t in prefer for p in ps if p['type'] == t][:n]
    for t in TORD:
        if len(out) >= n:
            break
        if any(p['type'] == t for p in out):
            continue
        x = next((p for p in ps if p['type'] == t and p not in out), None)
        if x:
            out.append(x)
    for p in ps:
        if len(out) >= n:
            break
        if p not in out:
            out.append(p)
    return out[:n]


def figs(ps):
    return [dict(k='c:' + p['id'], cap=f"{p['type']} · {plain(p['name'])} (p.{p['page']})") for p in ps]


def gb_item(base, p):
    """가림막 그림 문항(원고 pred.txt의 f·m) → 그림 빈칸. 가림막을 눌러 하나씩 연다."""
    q = re.sub(r'그림 \(p\.[\d\-,~ ]+\)', '그림', ptxt(p['Q']))
    q = re.sub(r'\(그림\)', '', q)
    ans = re.sub(r'\s+(?=[②-⑳])', '\n', ptxt(p['A']).replace(' / ', '\n'))
    ans = '\n'.join(x for x in ans.split('\n') if not re.fullmatch(r'[①-⑳ ·~∼,]+\s*\((?:필기 )?가림[^)]*\)(?:\s*\(p\.[^)]*\))?\s*', x.strip()))   # '① (가림)' = 답이 보이는 글을 가린 막 — 답 줄이 아님
    return dict(base, kind='GB', gb=dict(k=p['f'], m=p['m']), q=q, ans=ans, tags=[])


def opath_drill():
    units, items, xt = [], [], []
    lect = json.load(open(os.path.join(DATA, 'OPATH.json'), encoding='utf-8'))
    LT = {l['key']: l for l in lect}
    pred = L('in/pred_OPATH.json', {})
    sys.path.insert(0, HERE)
    import extract as X
    stat = {}
    crops, LP, npic = {}, {}, 0   # 사진 조각(쪽 + 상자) · 병소 → 사진
    for k, _, _ in OP:
        for p in load_pics(k):
            crops[p['id']] = dict(page=f"{k}-{p['page']}", box=p['box'])
            for x in p.get('les', []):
                LP.setdefault(x, []).append(p)
    for k, short, prof in OP:
        l = LT[k]
        units.append(dict(k=k, name=l['title'], short=short, prof=prof, lec=f"{prof} 교수님 · {l['year']} 강의자료"))
        JB = {j['id']: j for j in L(f'in/jb_OPATH_{k}.json', [])}

        def jbinfo(ids):
            ys = [y for b in ids or [] if b in JB for y in JB[b]['years']]
            return ylab(ys), max([JB[b]['n'] for b in ids or [] if b in JB] or [0])
        # ① 실전 기출(개념 카드의 기출 회독과 같은 문항 — 뒤집는 카드)
        seen = {}
        nj = 0
        for c in l['cards']:
            for e in c['exam']:
                ys, extra = yexp(e[0])
                seen[e[1]] = seen.get(e[1], 0) + 1
                iid = f"{k}-J{e[1]}" + ('' if seen[e[1]] == 1 else 'abcdefgh'[seen[e[1]] - 1])
                items.append(dict(id=iid, u=k, kind='FC', src='기출', q=e[2], ans=e[3].replace(' / ', '\n'), why=e[4],
                                  key=e[3], yrs=e[0], yl=ys, n=len(ys), pr='상' if ys and ys[0] >= '2024' else '중',
                                  tags=[x for x in [extra] if x] + [c['title']], hot=len(ys) >= 2, card=c['id'], jbid=k + ':' + e[1], jbimg=e[1]))
                nj += 1
        # ② 단서 → 답 · ③ 병소 → 특징
        les = L(f'out/les_{k}.json', dict(lesions=[], clues=[]))
        lesfix(les['lesions'])
        LN = {x['id']: x for x in les['lesions']}
        # 기출 답 옆: 그 문항이 묻는 병소의 강의 사진(병소 한눈표의 jb 연결로)
        for it in items:
            if it['u'] == k and it['src'] == '기출':
                ps = [p for x in les['lesions'] if it['jbimg'] in (x.get('jb') or []) for p in LP.get(x['id'], [])]
                ps = [p for i, p in enumerate(ps) if p not in ps[:i]]
                if ps:
                    it['fig'] = figs(pick_pics(ps, 2))
        for c in les['clues']:
            yrs, n = jbinfo(c.get('jb'))
            nm = LN.get(c.get('les'), {}).get('name', '')
            items.append(dict(id=c['id'], u=k, kind='FC', src='단서', f=c['f'], q=bold(c['q']), ans=bold(c['a']).replace(' / ', '\n'),
                              why=bold(c.get('why', '')), p=str(c.get('p', '')), pr=c.get('pr', '중'), jb=c.get('jb', []), yrs=yrs,
                              tags=[plain(nm)] if nm else [], hot=c.get('pr') == '상' and n >= 2))
            ps = LP.get(c.get('les'), [])
            if ps:
                items[-1]['fig'] = figs(pick_pics(ps, 2, FTYPE.get(c['f'], ())))
        F0 = [('def', '정의·원인'), ('kw', '키워드'), ('clin', '임상'), ('radio', '영상'), ('histo', '조직'), ('dx', '진단'), ('tx', '치료·예후')]
        FP = [('def', '무엇'), ('clin', '언제·적응'), ('radio', '영상'), ('histo', '방법·수치'), ('tx', '주의')]   # 절차·검사 항목
        isp = lambda x: x.get('look') == ['절차·검사']
        groups = {}
        for x in les['lesions']:
            groups.setdefault(x['group'], []).append(x)
            F = FP if isp(x) else F0
            body = [f"{t}: {bold(x[f])}" for f, t in F if (x.get(f) or '').strip()]
            if len(body) < 2 and not (x.get('kw') or x.get('dx') or (x.get('def') and x.get('ddx'))):
                continue
            nm = x['name'] + (f" ({x['ko']})" if x.get('ko') else '')
            items.append(dict(id=x['id'], u=k, kind='FC', src='병소', q=f"{nm}\n— " + ('무엇 · 언제 · 방법·수치 · 주의' if isp(x) else '정의 · 임상 · 영상 · 조직 · 치료') + '를 말해 보세요.',
                              ans='\n'.join(body) + (f"\n💬 26 강조: {bold(x['emph'])}" if x.get('emph') else '') + (f"\n⚠ {bold(x['trap'])}" if x.get('trap') else '') + ('\n🔑 ' + ' · '.join(plain(y) for y in x['key']) if x.get('key') else ''),
                              why=('감별 — ' + bold(x['ddx'])) if x.get('ddx') else '', p=str(x.get('p', '')),
                              pr='상' if x.get('jb') else '중', jb=x.get('jb', []), yrs=x.get('yrs', ''),
                              tags=[x['group']] + (['옛 기출(26 자료 밖)'] if x.get('old') else []), hot=jbinfo(x.get('jb'))[1] >= 2 and not x.get('old')))
            if LP.get(x['id']):
                items[-1]['fig'] = figs(pick_pics(LP[x['id']], 3))
        # 병소 한눈표: 묶음마다 표 하나
        for g, xs in groups.items():
            F = FP if all(isp(x) for x in xs) else F0
            cols = [(f, t) for f, t in F if any((x.get(f) or '').strip() for x in xs)]
            head = ['항목' if F is FP else '병소'] + [t for _, t in cols] + ['감별 · 기출']
            rows = []
            for x in xs:
                nm = x['name'] + (f" / {x['ko']}" if x.get('ko') else '')
                tail = ' / '.join(y for y in [x.get('ddx', ''), ('⭐ 기출 ' + x['yrs']) if x.get('yrs') else ''] if y)
                rows.append([nm] + [x.get(f, '') for f, _ in cols] + [tail])
            pics = [['c:' + p['id'] for p in pick_pics(LP.get(x['id'], []), 3)] for x in xs]
            xt.append(dict(title=g, sub=l['title'], cats=['les'], units=[k], head=head, rows=rows, **(dict(pics=pics) if any(pics) else {})))
        # ③-2 사진 → 병소(강의 슬라이드에서 사진만 자른 조각 — 답을 열면 슬라이드 전체)
        for p in load_pics(k):
            if not p.get('quiz'):
                continue
            lx = [LN[i] for i in p.get('les', []) if i in LN]
            jbs = [b for x in lx for b in x.get('jb') or []]
            jbs = [b for i, b in enumerate(jbs) if b not in jbs[:i]]
            yrs, n = jbinfo(jbs)
            ans = (bold(p['a']) if p.get('a') else '**' + plain(p['name']) + '**') + (('\n볼 것: ' + bold(p['see'])) if p.get('see') and not p.get('a') else '')
            why = ' / '.join(f"{plain(x['name'])} 감별 — {bold(x['ddx'])}" for x in lx[:1] if x.get('ddx'))
            key = [y for x in lx[:1] for y in x.get('key') or []]
            if key:
                ans += '\n🔑 ' + ' · '.join(plain(y) for y in key)
            items.append(dict(id='PIC-' + p['id'], u=k, kind='FC', src='사진', f=p['type'], q=bold(p.get('q') or TYPEQ.get(p['type'], '이 사진이 보여 주는 것은?')),
                              pic=['c:' + p['id']], ans=ans, why=why, fig=[dict(k=f"{k}-{p['page']}", cap=f"슬라이드 전체 (p.{p['page']})")],
                              p=str(p['page']), pr='상' if jbs else '중', jb=jbs, yrs=yrs, tags=[],
                              hot=n >= 2 and not any(x.get('old') for x in lx)))
            npic += 1
        # ④ 예상문제(원고 pred.txt)
        npf = npm = ngb = 0
        for p in pred.get(k, []):
            yrs, n = jbinfo(p['b'])
            if p.get('f') and p.get('m'):   # 가림막 그림 문항 → 그림 빈칸
                items.append(gb_item(dict(id=p['id'], u=k, src='예상', p=p['f'].split('-')[-1], pr=p['pr'], jb=p['b'], yrs=yrs, hot=p['pr'] == '상' and n >= 2,
                                          basis=plainword((p['t'] + ' — ' + p['why']).strip(' —'))), p))
                ngb += 1
                continue
            if '그림빵' in p['t'] or re.search(r'그림 \[p\.|글 가림', p['Q']):
                if not p.get('f'):
                    continue
                gpic = [p['f']]   # 가림막 없이 그림을 보고 답하는 문항 — 문제에 그 쪽 그림을 붙인다
            else:
                gpic = None
            style = X.split_opts(p['Q'])[2]
            pg = sorted({int(x) for x in re.findall(r'\[p\.(\d+)', p['A'])})
            base = dict(id=p['id'], u=k, src='예상', p=', '.join(map(str, pg[:4])), pr=p['pr'], jb=p['b'], yrs=yrs,
                        hot=p['pr'] == '상' and n >= 2, basis=plainword((p['t'] + ' — ' + p['why']).strip(' —')))
            if p['kind'] == 'MC' and style == 'c' and p['parsed'] and all(o is not None for o in p['ok']) and sum(p['ok']) in (1, len(p['ok']) - 1):
                extras = p.get('extra', [])
                trap = ' / '.join(re.sub(r'^⚠\s*(?:함정\s*[:：]?)?\s*', '', x) for x in extras if x.startswith('⚠'))
                tip = ' / '.join(x for x in extras if not x.startswith('⚠'))
                items.append(dict(base, kind='MC', q=p['stem'], a=p['a'], tags=[],
                                  opts=[dict(t=o, ok=p['ok'][i], e=ptxt(p['expl'][i] or '')) for i, o in enumerate(p['opts'])],
                                  tip=ptxt(tip), trap=ptxt(trap)))
                npm += 1
            else:
                q = re.sub(r'\s+(?=[2-9]\)\s)', '\n', p['Q']) if re.search(r'(?:^|\s)1\)\s', p['Q']) else p['Q']
                q = re.sub(r'\s+(?=[②-⑩])', '\n', q)
                items.append(dict(base, kind='FC', q=ptxt(q), ans=ptxt(p['A']).replace(' / ', '\n'), tags=[]))
                if gpic:
                    items[-1].update(pic=gpic, tags=['그림 보고 답하기'])
                npf += 1
        stat[k] = (nj, len(les['clues']), len(les['lesions']), npf, npm)
    ddx = L('out/ddx.json', [])
    for t in ddx:
        dp = [[('c:' + p['id']) for p in pick_pics([p for i in (r.get('les') or [] if isinstance(r, dict) else []) for p in LP.get(i, [])[:2]], 2)] for r in t['rows']]
        if any(dp):
            t['pics'] = dp
        xt.insert(ddx.index(t), dict(**(dict(pics=t['pics']) if t.get('pics') else {}), title=t['title'], sub=t.get('sub', ''), cats=['ddx'], units=t['lecs'], head=t['head'],
                                     rows=[r['c'] if isinstance(r, dict) else r for r in t['rows']], note=t.get('note', []) if isinstance(t.get('note', []), list) else [t['note']], sum=True))
    tables = dict(file='tools/opath/tables.txt', keys={k: [k] for k, _, _ in OP}, cat='lec')
    items = apply_review('OPATH', items)
    txt = json.dumps(dict(units=units, items=items, tables=tables, xtables=xt, crops=crops), ensure_ascii=False, indent=1)
    txt = undeck(txt)
    open(os.path.join(DATA, 'OPATH_drill.json'), 'w', encoding='utf-8').write(txt)
    for k, v in stat.items():
        print(f'  {k}: 기출 {v[0]} · 단서 {v[1]} · 병소 {v[2]} · 예상 서술 {v[3]} · 예상 객관식 {v[4]}')
    print('  사진 조각', len(crops), '· 사진 → 병소', sum(1 for i in items if i['src'] == '사진'), '· 그림 빈칸', sum(1 for i in items if i['kind'] == 'GB'), '· 사진 붙은 카드', sum(1 for i in items if i.get('fig') and i['src'] != '사진'))
    print('  병리 총정리 문항', len(items), '· 통합 감별표', len(ddx), '· 한눈표', len(xt) - len(ddx))


# ── 보험 송영하: 유형별 문제 풀이 자료(data/HINS_drill.json) ─────────────────
SONG = [('HSYS', '보건의료체계'), ('INS', '건강보험제도'), ('MED', '의료법'), ('BLAW', '보건 관련 법'), ('PRAC', '치과 건강보험 실제')]


def slide_cap(f):
    k, n = f.rsplit('-', 1)
    return f'강의 슬라이드 {n}' if k.endswith('S') else f'강의자료 p.{n}'


def hins_drill():
    units, items, stat = [], [], {}
    LT = {l['key']: l for l in json.load(open(os.path.join(DATA, 'HINS.json'), encoding='utf-8'))}
    for k, short in SONG:
        l = LT[k]
        units.append(dict(k=k, name=l['title'], short=short, prof='송영하', lec=f"송영하 교수님 · {l['year']} 강의자료"))
        JB = {j['id']: j for j in L(f'in/jb_HINS_{k}.json', [])}
        hq = L(f'out/hq_{k}.json', [])
        cnt = {}
        for it in hq:
            it = dict(it, u=k)
            it['tags'] = list(it.get('tags') or [])
            if it.get('fig'):
                it['fig'] = [dict(k='t:' + f, cap=slide_cap(f)) for f in it['fig']]
            if it.get('opts'):   # 낱말 보기(참·거짓을 말할 수 없음)는 ok를 비운다 — 화면이 '옳은/틀린 진술' 표지를 달지 않게
                it['opts'] = [{x: v for x, v in o.items() if not (x == 'ok' and v is None)} for o in it['opts']]
                if all(re.match(r'\s*(?:\d\)|[①-⑩])\s*', o['t']) for o in it['opts']):   # 보기 글 앞의 원문 번호(화면이 번호를 따로 붙임)
                    for o in it['opts']:
                        o['t'] = re.sub(r'^\s*(?:\d\)|[①-⑩])\s*', '', o['t'])
            jbs = [b for b in it.get('jb') or [] if b in JB]
            if it['src'] == '기출':
                jid = jbs[0] if jbs else re.sub(r'[a-h]$', '', it['id'].split('-J', 1)[1])
                it.update(jbid=k + ':' + jid, jbimg=jid, n=it.get('n') or len((it.get('yrs') or '').split('·')), hot=(it.get('n') or 0) >= 2)
                a = it.get('a')
                if it['kind'] == 'MC' and a is not None:
                    it['key'] = it['q'].split('\n')[0] + ' → **' + it['opts'][a]['t'] + '**'
                elif it['kind'] == 'MS':
                    it['key'] = it['q'].split('\n')[0] + ' → **' + ' · '.join(it['opts'][i]['t'] for i in a) + '**'
                elif it['kind'] == 'CZ':
                    it['key'] = re.sub(r'\{\{(.+?)\}\}', r'**\1**', it['text']).replace('\n', ' / ')
                elif it['kind'] == 'OX':
                    it['key'] = ('O — ' + it['q']) if a else ('X — ' + (it.get('fix') or it['q']))
                else:
                    it['key'] = it['q'].split('\n')[0] + ' → **' + (it.get('ans') or '').replace('\n', ' / ') + '**'
            else:
                n = max([JB[b]['n'] for b in jbs] or [0])
                ys = [y for b in jbs for y in JB[b]['years']]
                it['yrs'] = ylab(ys)
                it['hot'] = it.get('pr') == '상' and (n >= 2 or bool({'예시 문제', '26 강조'} & set(it['tags'])))
            cnt[(it['src'], it['kind'])] = cnt.get((it['src'], it['kind']), 0) + 1
            items.append(it)
        # 그림 빈칸(원고 예상문제의 가림막 그림)
        for p in L(f'in/gb/pred_{k}.json', []):
            if not (p.get('f') and p.get('m')):
                continue
            jbs = [b for b in p['b'] if b in JB]
            n = max([JB[b]['n'] for b in jbs] or [0])
            items.append(gb_item(dict(id=p['id'], u=k, src='예상', p='', pr=p['pr'], jb=p['b'], yrs=ylab([y for b in jbs for y in JB[b]['years']]),
                                      hot=p['pr'] == '상', basis=plainword((p['t'] + ' — ' + p['why']).strip(' —'))), p))
            cnt[('예상', 'GB')] = cnt.get(('예상', 'GB'), 0) + 1
        stat[k] = cnt
    tables = dict(file='tools/hins/tables.txt', keys={k: [k] for k, _ in SONG})
    items = apply_review('HINS', items)
    json.dump(dict(sid='HINS', units=units, items=items, tables=tables), open(os.path.join(DATA, 'HINS_drill.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, c in stat.items():
        print(f'  {k}: ' + ' · '.join(f'{a} {b} {n}' for (a, b), n in sorted(c.items())))
    print('  송영하 문제 풀이 문항', len(items))


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True)
    PICREV.update(pic_rev())
    concept()
    han()
    opath_drill()
    hins_drill()
    import trim26; trim26.run()   # 12-17 26 범위만
    for sid, nd, ns, nn, miss in REVLOG:
        print(f'  최종 검토 {sid}: 뺌 {nd} · 고침 {ns} · 기록 {nn}' + (f' · 없는 id {miss}' if miss else ''))
