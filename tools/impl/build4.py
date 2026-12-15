import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); import jblpaths as J  # tools/localize.py
import os
import re, json, html, sys, os, datetime, zipfile, io, base64
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
import assemble as A
import reflow, lecparse, subject as S
from PIL import Image
SID, TITLE, EN, COLOR, PROFS = S.SID, S.TITLE, S.EN, S.COLOR, S.PROFS
esc = lambda s: html.escape(str(s), quote=True)
# 12-05 사용자 '띄어쓰기 오류가 많고': PDF 단 폭에서 낱말 가운데가 끊긴 JB 줄을 띄우지 않고 잇기(reflow.GLUE — 공백만, 글자 불변) · 증거 = 이 과목 JB 원문(모든 판)·정리본 원고·annot의 줄 안 낱말 · 보관 분기(3Q)는 그대로
def _glue_corpus():
    import glob
    d = os.path.dirname(os.path.abspath(__file__)); out = []
    for f in sorted(glob.glob(os.path.join(J.ROOT, 'work', 'jb', SID + '_20*', '*.txt'))) + sorted(glob.glob(os.path.join(d, 'lec_*.txt'))) + [os.path.join(d, 'annot.txt')]:
        try: out += open(f, encoding='utf-8').read().replace('\r', '').split('\n')
        except OSError: pass
    return out
import quarters as _QS0
if not _QS0.frozen(_QS0.quarter_of(SID)): reflow.GLUE = reflow.build_glue(_glue_corpus())
if not _QS0.frozen(_QS0.quarter_of(SID)): lecparse.FROZEN_KL[0] = False
SKIPL = set(os.environ.get('JBL_SKIP_LECS', '').split(',')) - {''}   # 10-17 중간 배포 — 작성 중인 강의는 강의·예상문제·표 모두 빼고 빌드(lecparse ORDER와 같은 값)
Q = A.Q; QMAP = {q['id']: q for q in Q}; PRED = [p_ for p_ in A.PRED if p_['k'] not in SKIPL]; IMG = A.IMG
# ---- 10-25 JB 전수 검토 결정(사용자 10-24 결정표 — guide/handoff/jb_audit_1024) · annot 머리 지시(@ID | 키=값)를 과목 공통으로:
#  front=26[#n]  앞면 = 그 판(26판)의 n번째 사본(가장 최근 해 출제 꼴) · 옛 앞면은 '이전 출제 꼴'로 문제 바로 아래(펼친 채) + 다른 판본(공통-3)
#  prev=n        다른 판본 앞쪽 n개를 '이전 출제 꼴'로 펼쳐 보임(합친 카드의 다른 꼴 — OMS1 Q37 서술·객관식)
#  subq=2-2.,10-1.  그 글로 시작하는 줄부터 다시 문제(답 칸 속에 묻힌 하위 문항 — 공통-4) · ans=글  그 글로 시작하는 줄부터 답 칸
#  subject.py YEAR_PROF·YEAR_PROF_Q 값 '-' = 그 해 출제 교수 근거 없음(칩에서 뺌)
#  st=짤변형|짤|탈변형|탈  짤/탈 칩을 JB 표기대로 · kind=예고|예상  출제 아님(배지·집계에서 뺌) · hide=1|0  카드 숨김 강제/해제
#  rel=Q01,Q02   관련 문항 여러 개(반대쪽 카드에도 자동으로 보임 — 공통-2)
#  subject.py JBFIX = {카드 id 또는 '판|칸|번호': [(옛, 새), …]} — 줄바꿈이 띄어쓰기로 남은 것·뭉친 나열·답 끝에 붙은 다음 문항 머리글(공통-8·9 — 공백 말고 JB 글자는 그대로)
ANNX = getattr(A, 'ANN', {}) or {}
EDLBL = getattr(S, 'ED_LABEL', {}) or {}   # 12-10 판 코드 → 화면 판 이름(GERI4 '26q3' → '3Q JB 26판' — 다른 쿼터 JB 판) · 없으면 'JB <판>판'(옛 꼴 그대로)
def edl(ed): return EDLBL.get(str(ed)) or f'JB {ed}판'
def _ax(i, k): return str((ANNX.get(i) or {}).get(k, '') or '').strip()
_JBFIX_MISS = []
for _k, _subs in (getattr(S, 'JBFIX', {}) or {}).items():
    if '|' in _k:
        _ed, _sec, _num = _k.split('|', 2)
        _tg = [q_ for q_ in Q if q_['ed'] == _ed and str(q_['sec']) == _sec and str(q_['num']) == _num] + [v_ for q_ in Q for v_ in q_.get('other', []) if v_['ed'] == _ed and str(v_['sec']) == _sec and str(v_['num']) == _num]
    else: _tg = [QMAP[_k]] + QMAP[_k].get('other', []) if _k in QMAP else []   # 10-25c 카드 id 고침은 그 카드의 모든 사본에(앞면이 최신 판으로 바뀌어도 고친 글이 남게)
    if not _tg: _JBFIX_MISS.append(f'{_k}: 대상 없음'); continue
    for _o, _n in _subs:
        _hit = 0
        for _t in _tg:
            if _o in _t['text']: _t['text'] = _t['text'].replace(_o, _n); _hit += 1
            elif _n and _n in _t['text']: _hit += 1   # 10-25c 카드 id 고침이 그 사본에 이미 같은 고침을 함
        if not _hit: _JBFIX_MISS.append(f'{_k}: {_o[:30]!r} 없음')
if _JBFIX_MISS: print('⚠ JBFIX 못 찾음:', _JBFIX_MISS)
def _qpart(q_):
    out = []
    for l in q_['text'].split('\n'):
        if out and re.match(r'^\s*(\[답\]|답)\s*[:：)]?', l.replace('\u2063', '')): break
        out.append(l)
    return '\n'.join(out).strip()
_YRTAG = re.compile(r'\(([^()]*?(?:\d{2}|20\d\d)[^()]*?)\)')
# 10-25c 사용자 '모든 jb문제에 대해서 해당 문제가 기재된 가장 최신 jb판의 해설과 페이지를 인용 … 해설은 최신 jb판의 답이어야 하고, jb원본도 해당 문제가 수록된 가장 최신판이어야하고,
#   다만 이전 답이나 참고할 만한 내용을 아래 추가로' — annot front= 가 없어도 앞면 = 가장 최신 판(같은 판이면 가장 최근 해 칸)의 사본(자동)
#   · 건너뜀: 'n년 m번 중복' 같은 가리킴 사본(_isptr) · 문제가 많이 다른 사본(문제 글 유사도 < 0.6 — 합쳐진 묶음·변형, 출력에 목록) · 다른 카드가 이미 앞면으로 쓴 사본
#   · front=0 = 자동 끔(그 카드는 지금 앞면 그대로) · 옛 답은 답 칸 바로 아래 '이전 판 답'(qcard) · 문제 글이 같으면 '이전 출제 꼴' 상자는 안 보임
import difflib as _dl
_PTR = re.compile(r'\d+\s*번\s*(?:문제\s*)?(?:와\s*|과\s*)?(?:중복|동일|같음)|(?:미복원|복원\s*불충분)')
def _nz(t): return re.sub(r'[\s\u2063]+', '', t or '')
def _isptr(v): t = _nz(v['text']); return len(t) < 30 or (len(t) < 80 and bool(_PTR.search(v['text'])))
def _secy(v): m = re.search(r'(20\d\d)', str(v.get('sec', ''))); return int(m.group(1)) if m else 0
def _qcore_raw(t):   # 문제 부분(앞 번호·연도 괄호 뺌 · 줄 유지)
    t = _qpart({'text': t}); t = re.sub(r'^\s*\(?\d{1,3}(?:-\d{1,2})?[.)]\s*', '', t)
    return _YRTAG.sub(lambda m_: '' if len(m_.group(1)) <= 30 else m_.group(0), t)
def _qcore(t): return _nz(_qcore_raw(t))   # 문제 글 비교용 — 앞 번호·연도 괄호·공백을 뺌
def _qsame(a, b):   # 문제 글이 같은가 — 구두점·머리줄('2025년 교수님 강조')을 빼고 같거나, 다른 곳이 한글 조사 몇 자 더해짐·빠짐뿐(숫자·영문이 바뀌면 다름 — 'Type 2'→'Type 3')
    f = lambda t: re.sub(r'[\W_]+', '', re.sub(r'^\s*\(?\d{1,3}(?:-\d{1,2})?[.)]\s*', '', '\n'.join(l_ for l_ in (t or '').split('\n') if not re.match(r'^\s*(?:20\d\d\s*년\s*교수님\s*강조|\(?\s*(?:짤|탈)\s*\)?)\s*$', l_)).strip()))
    a, b = f(a), f(b)
    if a == b: return True
    n = 0
    for op, i1, i2, j1, j2 in _dl.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': continue
        seg = a[i1:i2] + b[j1:j2]
        if op == 'replace' or re.search(r'[0-9A-Za-z]', seg): return False
        n += len(seg)
    return n <= 3
def _sim(a, b, n=400): return 1.0 if a == b else _dl.SequenceMatcher(None, a[:n], b[:n], autojunk=False).ratio() if a and b else 0.0
_vkey = lambda v_: (v_['ed'], str(v_['sec']), str(v_['num']), v_.get('pg'), _nz(v_['text'])[:60])   # 칸 이름이 강의마다 같은 과목(PHARM '2024년 칸')이 있어 쪽·글 앞부분까지
_FRONT = {}; _CLAIM = {}; AUTOFRONT = []; AUTOSKIP = []; _FOLD = []
for q in Q:   # 명시한 front= 먼저(그 사본은 그 카드 것)
    f_ = _ax(q['id'], 'front')
    if not f_ or f_ == '0': continue
    ed_, _, n_ = f_.partition('#'); cands = [v_ for v_ in q.get('other', []) if v_['ed'] == ed_]
    if len(cands) < int(n_ or 1): print(f'⚠ front={f_}: {q["id"]}에 그 판 사본 없음'); continue
    _top = max([q['ed']] + [v_['ed'] for v_ in q.get('other', []) if not _isptr(v_)])
    if ed_ < _top: _FOLD.append(f'{q["id"]}(front={f_} → {_top}판 자동)'); continue   # 10-25c 스킬 점검 — 명시 front=26도 27판이 오면 자동(가장 최신 판)으로
    _FRONT[q['id']] = cands[int(n_ or 1) - 1]; _CLAIM[_vkey(_FRONT[q['id']])] = q['id']
_want = []
for q in Q:   # 자동 — 가장 최신 판(같은 판이면 가장 최근 해 칸) · 가리킴 사본 빼고 · 문제가 비슷한 것
    if q['id'] in _FRONT or _ax(q['id'], 'front') == '0': continue
    oth = [v_ for v_ in q.get('other', []) if not _isptr(v_)]
    if not oth: continue
    top = max([q['ed']] + [v_['ed'] for v_ in oth]); cur = (q['ed'], _secy(q))
    cands = [v_ for v_ in oth if v_['ed'] == top and (v_['ed'], _secy(v_)) > cur]
    if not cands: continue
    c0 = _qcore(q['text']); sc = sorted(((_secy(v_), _sim(c0, _qcore(v_['text'])), -i_, v_) for i_, v_ in enumerate(cands)), key=lambda x_: x_[:3], reverse=True)
    ok_ = [x_ for x_ in sc if x_[1] >= 0.6]
    if not ok_: AUTOSKIP.append((q['id'], f'{sc[0][3]["ed"]}판 {sc[0][3]["sec"]} {sc[0][3]["num"]}번 문제 유사도 {sc[0][1]:.2f}')); continue
    _want.append((ok_[0][1], q, ok_[0][3]))
for s_, q, v_ in sorted(_want, key=lambda x_: -x_[0]):   # 같은 사본을 두 카드가 원하면 더 비슷한 카드만
    k_ = _vkey(v_)
    if k_ in _CLAIM: AUTOSKIP.append((q['id'], f'{v_["ed"]}판 {v_["sec"]} {v_["num"]}번은 {_CLAIM[k_]} 앞면')); continue
    _CLAIM[k_] = q['id']; _FRONT[q['id']] = v_; AUTOFRONT.append(q['id'])
for q in Q:   # front= · 자동 앞면 · prev=
    v_ = _FRONT.get(q['id'])
    if v_:
        old = {'ed': q['ed'], 'sec': q['sec'], 'num': q['num'], 'pg': q['pg'], 'pg2': q.get('pg2', q['pg']), 'text': q['text'], 'src': q.get('src', '')}
        q['other'] = [old] + [x for x in q['other'] if x is not v_]
        head_ = ' '.join(_qpart(v_).split('\n'))   # 새 앞면의 문제 부분 전체(괄호가 마지막 보기 끝에 붙은 판 — CONS Q14 '(25,24,23)')
        newtag = [m_.group(0) for m_ in _YRTAG.finditer(head_) if len(m_.group(1)) <= 30 and re.search(r'(?<!\d)(?:20)?\d{2}(?!\d)', m_.group(1))]   # 표시용 'JB 괄호 …'(연도는 assemble이 이미 셈)
        q['jbtag'] = ' '.join(dict.fromkeys([t_ for t_ in newtag if t_ not in (q.get('jbtag') or '')] + ([q['jbtag']] if q.get('jbtag') else [])))
        _secl = f'{v_["sec"]}년 칸' if re.fullmatch(r'20\d\d', str(v_['sec'])) else v_['sec']   # ANAT·GERI·PHARM 칸 이름 = 연도 숫자 → '2025년 칸'(옛 출처 꼴)
        q.update(ed=v_['ed'], sec=v_['sec'], num=v_['num'], pg=v_['pg'], pg2=v_.get('pg2', v_['pg']), text=v_['text'], src=f'{edl(v_["ed"])} · {_secl} {v_["num"]}번', fronted='auto' if q['id'] in AUTOFRONT else True)
        q['qsame'] = _qsame(_qcore_raw(old['text']), _qcore_raw(v_['text']))   # 문제 글이 (연도 괄호·번호·구두점·머리줄 말고) 같음 → '이전 출제 꼴' 상자 없음
        def _lrow(ed__, sec__, num__): return [r_ for r_ in getattr(A, 'LEDGER', []) if r_['ed'] == ed__ and str(r_['num']) == str(num__) and str(r_['sec']) in (str(sec__), str(sec__) + '년')]
        for r_ in _lrow(v_['ed'], v_['sec'], v_['num']): r_['st'] = 'card'; r_['to'] = [q['id']]   # 기출 대장: 새 앞면 블록 = 카드 · 옛 앞면 블록 = 중복(CONS 담당 10-25)
        for r_ in _lrow(old['ed'], old['sec'], old['num']):
            if r_['st'] == 'card': r_['st'] = 'dup'; r_['to'] = [q['id']]
        q['short'] = re.sub(r'^\s*(?:\(\d{1,3}(?:-\d)?\)\s*|\d{1,3}(-\d)?(?:[.)]\s*|\s+))(?:\[[^\]]{1,20}\]\s*)?', '', ' '.join(v_['text'].split('\n')[:2]) if re.fullmatch(r'\s*(?:\(\d{1,3}(?:-\d)?\)|\d{1,3}(?:-\d)?[.)])?\s*(?:\[[^\]]{1,20}\])?\s*', v_['text'].split('\n')[0]) else v_['text'].split('\n')[0]).strip()[:52] or q['short']   # 번호 뒤 . ) 빈칸이 있을 때만 뗌('18,19년도에는' 보존) · 10-25c '(3-2) [과거 복원]' 머리도
        q['tal'] = bool(re.search(r'\(탈\)', ' '.join(v_['text'].split('\n')[:3])))   # JB 표기 (탈)은 새 앞면 기준
    np_ = int(_ax(q['id'], 'prev') or (1 if q.get('fronted') and not q.get('qsame') else 0))
    for v_ in q.get('other', [])[:np_]: v_['prev'] = True
try:   # 검토용(커밋 안 함) — 앞면이 바뀐 카드의 옛·새 앞면 글 · annot 손질 담당이 읽음
    _fa = []
    for q in Q:
        if not q.get('fronted'): continue
        o_ = q['other'][0]; _fa.append({'id': q['id'], 'auto': q['fronted'] == 'auto', 'qsame': bool(q.get('qsame')), 'asim': round(_sim(_nz(_qpart({'text': o_['text']}) and o_['text'][len(_qpart({'text': o_['text']})):]), _nz(q['text'][len(_qpart(q)):]), 4000), 2),
                    'new': {k_: q[k_] for k_ in ('ed', 'sec', 'num', 'pg', 'text')}, 'old': {k_: o_[k_] for k_ in ('ed', 'sec', 'num', 'pg', 'text')}})
    os.makedirs(J.work(SID), exist_ok=True); json.dump({'front': _fa, 'skip': AUTOSKIP}, open(os.path.join(J.work(SID), 'front_auto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
except Exception as e_: print('⚠ front_auto.json 못 씀:', e_)
if os.environ.get('JBL_FRONT_ONLY'): print('JB 앞면 목록만(JBL_FRONT_ONLY):', len(_fa) if '_fa' in dir() else 0, '·', J.work(SID, 'front_auto.json')); sys.exit(0)
if _FOLD: print('⚠ 명시 front=가 최신 판보다 옛 판 → 자동으로(annot front= 지우거나 새 판으로):', ' · '.join(_FOLD))
print(f'JB 앞면 = 가장 최신 판(자동) {len(AUTOFRONT)}장 · front= {len(_FRONT) - len(AUTOFRONT)}장' + (f' · 자동 건너뜀 {len(AUTOSKIP)}: ' + ' · '.join(f'{a_}({b_})' for a_, b_ in AUTOSKIP) if AUTOSKIP else ''))
for q in Q:   # kind= (예고·학습부 예상 — 출제 연도·집계에서 뺌)
    k_ = _ax(q['id'], 'kind')
    if k_: q['kind'] = k_; q['yrs_k'] = list(q['yrs']); q['yrs'] = []; q['xtra'] = []
_SUBQ = {q['id']: [p_.strip() for p_ in _ax(q['id'], 'subq').split(',') if p_.strip()] for q in Q if _ax(q['id'], 'subq')}
_ANSAT = {q['id']: [p_.strip() for p_ in _ax(q['id'], 'ans').split(',') if p_.strip()] for q in Q if _ax(q['id'], 'ans')}   # ans=글 — 그 글로 시작하는 줄부터 답 칸(JB에 '답' 표시 없이 문제 칸에 붙은 해설·편집자 답 — CONS Q46·Q60 · ANAT U06)
for q in Q:   # 11-16 형식 판정(trend.fmt_of → q_lines)도 ans= 답 칸 시작을 앎 — 답 줄을 보기로 세던 것(ANAT4 14장·CONS4 L05)
    if q['id'] in _ANSAT: q['ansat'] = _ANSAT[q['id']]
_HIDE = re.compile(r'^\s*\d+(\s*-\s*\d+)?\s*[.)]?\s*\(?\s*(미복원|복원\s*불충분)\s*\)?\s*\.?\s*$')
HIDDEN = []
for q in list(Q):   # 공통-5 미복원·복원 불충분 자리 카드 → 숨김(기출 대장에만 '미복원')
    h_ = _ax(q['id'], 'hide')
    if h_ == '1' or (h_ != '0' and _HIDE.match(_qpart(q))): HIDDEN.append(q['id']); Q.remove(q); QMAP.pop(q['id'], None)
if HIDDEN:
    for r_ in getattr(A, 'LEDGER', []):
        if any(t_ in HIDDEN for t_ in r_.get('to', [])):
            r_['to'] = [t_ for t_ in r_['to'] if t_ not in HIDDEN]
            if not r_['to']: r_['st'] = 'lost'
    print('미복원 자리 카드 숨김(기출 대장에만):', HIDDEN)
RELS = {q['id']: [r_ for r_ in re.split(r'[,\s·]+', q.get('rel') or '') if r_ in QMAP and r_ != q['id']] for q in Q}
REVREL = {}
for i_, rs_ in RELS.items():
    for r_ in rs_: REVREL.setdefault(r_, [])
    for r_ in rs_:
        if i_ not in REVREL[r_]: REVREL[r_].append(i_)
PAIRS = {q['id']: q['pair'] for q in Q if q.get('pair') in QMAP}
REVPAIR = {}
for i_, p_ in PAIRS.items(): REVPAIR.setdefault(p_, []).append(i_)
# ---- JB 그림 조각(SPEC 'JB 그림 조각' · tools/jbfig.py → tools/<sid>/jb_crops.json): 상자로 JB 쪽 이미지를 잘라 IMG['crop']·q['crops']에 덧붙임
# assemble의 기존 CROPS가 있는 종류(q/a)는 건너뜀(같은 그림 두 번 금지) · 쪽 이미지가 없으면(클라우드) 지금 팩의 같은 조각 · 파일이 없으면 출력 그대로
JBC_P = os.path.join(DIR, 'jb_crops.json'); JBC = json.load(open(JBC_P, encoding='utf-8')) if os.path.exists(JBC_P) else {}
def _jbc_img(d):
    p = f'{J.JBX}{SID}_20{d["ed"]}/{d["pg"]}.jpeg'
    if not os.path.exists(p): return None
    im = Image.open(p).convert('RGB').crop(tuple(int(v) for v in d['box']))
    if im.width > 760: im = im.resize((760, round(im.height * 760 / im.width)), Image.LANCZOS)
    tw_ = min(256, im.width); hs = im.resize((tw_, max(1, round(tw_ * im.height / im.width)))).convert('HSV').split()
    if sum(1 for s_, v_ in zip(hs[1].tobytes(), hs[2].tobytes()) if s_ > 40 and v_ > 50) <= 0.0005 * hs[1].width * hs[1].height: im = im.convert('L')   # 색이 사실상 없는 그림만 L(빨간 절개선·화살표·강조 같은 가는 색 표시는 색 그대로)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=65, optimize=True); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
_jbc_need = {}; JBC_ED = {}
for _qid, _v in JBC.items():
    _q = QMAP.get(_qid)
    if not _q: continue
    _q['crops'] = {k_: list(x_) for k_, x_ in (_q.get('crops') or {}).items()}
    for _kind in ('q', 'a'):
        if _q['crops'].get(_kind) or not _v.get(_kind): continue
        _q['crops'][_kind] = [f'{_qid}_jb{_kind}{i_}' for i_ in range(1, len(_v[_kind]) + 1)]
        for k_, d_ in zip(_q['crops'][_kind], _v[_kind]):
            JBC_ED[k_] = str(d_.get('ed'))   # 12-08 조각이 어느 판 쪽인지(앞면 판의 문제 그림은 '이전 출제 꼴'로 내리지 않음)
            u_ = _jbc_img(d_)
            if u_: IMG['crop'][k_] = u_
            else: _jbc_need.setdefault(_qid, {}).setdefault(_kind, _q['crops'][_kind])
    _q['jbc'] = _v.get('nofig') or 'crop'
if _jbc_need:
    for k_, u_ in J.prev_crops(SID, _jbc_need).items(): IMG['crop'].setdefault(k_, u_)
    for _qid in _jbc_need:
        for _kind in ('q', 'a'): QMAP[_qid]['crops'][_kind] = [k_ for k_ in QMAP[_qid]['crops'].get(_kind, []) if k_ in IMG['crop']]
YR = lambda y: '20%02d' % y
LECNAME = {k: v[1] for k, v in A.LECMAP.items()}
VNAME = {'ok': '강의자료와 일치', 'part': '부분 일치·부분 근거', 'diff': '⚠ 강의자료와 불일치', 'none': '강의자료에 근거 없음', 'na': '대응 강의자료 없음'}
aid = lambda x: f'{SID}:{x}'
import hashlib as _hl
UNREC = re.compile(r'^\d+(\s*-\s*\d+)?\s*[.)]\s*미복원\s*$')   # ux2 fixB VIS14 문제 전체가 '미복원'인 문항(풀 수 없음) · ESTH '3-5. 미복원'처럼 번호 범위도
PICKLAB = {'틀린 보기': '정답 · 틀린 설명'}   # ux2 fixB VIS07 부정 발문('틀린 것을 고르시오')의 답 = 정답(틀린 설명) — 초록 강조와 같은 말로
def cut_hint(h, n=130):
    """ux2 fixB VIS12 강의 카드 💬 한 줄 — n자 안에서 ' · '·문장 끝·닫는 따옴표 뒤(따옴표 짝이 맞는 자리)에서 자르고 ' …'(따옴표 한가운데서 끊지 않음)"""
    if len(h) <= n: return h
    best = -1
    for m in re.finditer(r' · |[.!]\s|["”]\s', h[:n + 1]):
        e = m.start() if m.group(0) == ' · ' else m.start() + 1
        if e >= 40 and h[:e].count('"') % 2 == 0 and h[:e].count('“') == h[:e].count('”'): best = e
    if best < 0:
        best = h.rfind(' ', 0, n)
        if best < 40: best = n
        while h[:best].count('"') % 2: best = h.rfind('"', 0, best)
    return h[:best].rstrip(' ·,') + ' …'
def slug(*xs):
    t = '|'.join(xs); base = re.sub(r'[^a-z0-9가-힣]+', '', t.lower())[:24]
    return base + '_' + _hl.md5(t.encode('utf-8')).hexdigest()[:6]
def card_aid(k, c): return aid(k + ':' + slug(c['en'], c['ko']))
heat = lambda n: 'h2' if n >= 2 else ('h1' if n == 1 else 'h0')
ctx = {'QMAP': QMAP, 'YR': YR, 'LECNAME': LECNAME, 'cited': set(), 'figs': set()}   # figs = 그림(F:)·예상 그림으로 실제로 보이는 쪽(10-17 FIG_ONLY_LECS)
LEC = lecparse.load_all()
# 11-10 빈 과목(자료 대기 — tools/new_subject.py 빈 틀 그대로: 강의가 WAIT 하나뿐이고 JB 문항 0) → pack['stub'] = True · 기출이 있어야 뜻이 있는 글은 내지 않음
#   (강의 틀의 출제 경향·'📌 공부 전략 기출은 전부 풀되 …'·빈 '⭐ 많이 나온 순' · 과목 홈 교수별 경향 절 · 기출 대장 '카드 0개 = .'·빈 표) — 이 조건 밖 과목의 출력은 그대로
STUB = (not Q) and [L_['k'] for L_ in LEC] == ['WAIT']
# ux4e 사용자 '과목명·강의자료 이름은 줄이지 말고 원래 그대로' — 화면에 보이는 강의 이름 = 정리본 원고의 강의 제목(L['title']) 그대로. LECNAME(LECMAP 짧은 이름)은 두고 화면에는 쓰지 않음
LECT = {L_['k']: L_['title'] for L_ in LEC}
lname = lambda k: LECT.get(k) or LECT.get(getattr(S, 'IMG_ALIAS', {}).get(k, '')) or re.sub(r'\s*\([^)]*\)\s*$', '', LECNAME.get(k, k)) or k
# ---- 머리말(! 줄) 문장 나누기(U24): 괄호·따옴표 밖의 '. '에서 — 교수님 예고·강조 문장만 📣로
HINT_RE = re.compile(r'시험|강조|예고|공개|QUIZ|퀴즈|별표|중요(?!성)|keyword|키워드')
def split_note(n):
    out, last = [], 0
    for i, ch, d in lecparse._depth_iter(n):
        if d == 0 and ch == '.' and n[i + 1:i + 2] == ' ' and not re.search(r'(?:\bp|\bvs|\be\.g|\bcf|\bFig|\bNo|\bex|\bi\.e)$', n[max(0, i - 4):i]):
            out.append(n[last:i + 1].strip()); last = i + 2
    out.append(n[last:].strip())
    return [x for x in out if x]
# ---- 카드 aid 고정(tools/aidlock.py · aid_lock.json): 원고를 다시 써도 옛 카드의 표시·✓가 새 카드로 이어지게
import aidlock
LOCK_P = os.path.join(DIR, 'aid_lock.json'); LOCK = aidlock.load(LOCK_P); AIDS, ALTS, _lk_log = {}, {}, []
for L_ in LEC:
    _a, _al, LOCK[L_['k']], _st = aidlock.assign(L_['k'], L_['cards'], LOCK.get(L_['k'], []), lambda j, c, k=L_['k']: card_aid(k, c))
    for j_ in range(len(L_['cards'])): AIDS[(L_['k'], j_)] = _a[j_]; ALTS[(L_['k'], j_)] = _al[j_]
    _lk_log.append(f"{L_['k']} 유지 {_st['keep']}·이관 {_st['moved']}·신규 {_st['new']}")
aidlock.save(LOCK_P, LOCK)
print('카드 aid 잠금:', ' / '.join(_lk_log))
# 10-23 사용자 '별 통일 A안' — ⭐ = 기출 · ★ = 내 북마크만: 원고 제목의 ★(중요 카드 표시)는 화면에서 기출 카드 ⭐ / 기출 없는 강조 카드 💬.
# aid·잠금(위)과 플래시카드 기록 키(en_raw)는 원고 글자 그대로 — 표시·형광펜·✓·알아요 기록이 이어지게
for L_ in LEC:
    for c_ in L_['cards']:
        if '★' in c_['en'] + c_['ko']:
            _st_ = '⭐' if (c_['jb'] or any(t_ == 'E' for t_, _ in c_['body'])) else '💬'
            c_['en_raw'] = c_['en']; c_['en'], c_['ko'] = c_['en'].replace('★', _st_), c_['ko'].replace('★', _st_)
def card_alt(k, j): return ' '.join([aid(k + ':c%d' % j)] + [a for a in ALTS[(k, j)] if a != aid(k + ':c%d' % j)])

for q in Q:
    L0 = reflow.reflow(q['text'])
    if L0:
        q['stem'] = re.sub(r'^\s*\d{1,3}(-\d)?(?:\s?[.)]\s*|\s+)', '', L0[0]).strip()
        if not q['stem'] and len(L0) > 1: q['stem'] = re.sub(r'^\s*(?:\(?\d{1,2}\)|[①-⑳])\s*', '', L0[1]).strip()   # 12-09 첫 줄이 번호뿐인 묶음 문항('9.' · '22.' — ESTH4 P03·G19)은 다음 줄에서(관련 문항 줄 제목이 빈칸이던 것)
        q['short'] = q['stem'][:78]   # 10-25 번호 뒤 . ) 빈칸이 있을 때만 뗌(ANAT V01 '18,19년도에는' 보존)
# ---- 문항 → 강의 카드 위치
PROF_LEC = S.PROF_LEC
cand = {}
for L in LEC:
    for j, c in enumerate(L['cards']):
        for i in c['jb']: cand.setdefault(i, []).append((0, L['k'], j))
        for b_ in c['body']:
            if b_[0] == 'E':
                for i in b_[1][0]: cand.setdefault(i, []).append((1, L['k'], j))
Q2CARD = {}
def _cpages(k_, j_):
    """카드 쪽 범위('17-22' · '5·7' · '5, 7-9') → 쪽 집합"""
    out = set()
    for a_, b_ in re.findall(r'(\d+)(?:\s*[-~–]\s*(\d+))?', [L_ for L_ in LEC if L_['k'] == k_][0]['cards'][j_].get('rng', '') or ''):
        out |= set(range(int(a_), int(b_ or a_) + 1))
    return out
for i, lst in cand.items():
    q = QMAP.get(i); pl = PROF_LEC.get((q['prof'] or '').split('(')[0], []) if q else []
    own = getattr(S, 'IMG_ALIAS', {}).get(q['lk'], q['lk']) if q and q.get('lk') else ''   # annot lec=의 주 강의(보조 키는 본 강의로) — 같은 교수의 앞 강의에 짧은 ⭐만 있어도 주 강의 카드로(ESTH R19·S12 → SPE · T12 → VEN, 10-03)
    pg_ = q.get('lkp') if q else None   # annot lec=<키>:<쪽>의 쪽(assemble이 넘겨줄 때만 — ESTH) → 주 강의 안에서 그 쪽을 담은 카드가 주 카드(보조 카드 머리 jb=를 지우지 않아도 됨)
    lst.sort(key=lambda x: (x[1] != own, x[1] not in pl, bool(pg_) and x[1] == own and pg_ not in _cpages(x[1], x[2]), x[0]))
    Q2CARD[i] = (lst[0][1], lst[0][2])
for q in Q:
    if q['id'] in Q2CARD: q['lk'] = Q2CARD[q['id']][0]
    # 주석이 없는 문항: 연결된 정리본 카드의 ⭐ 시험포인트 줄을 대조 근거로 자동 채움(슬라이드 인용 포함)
    if q['id'] in Q2CARD and not q['A'] and not q['N'] and not q['M']:
        k_, j_ = Q2CARD[q['id']]; c_ = [L_ for L_ in LEC if L_['k'] == k_][0]['cards'][j_]
        etxt = next((t_ for kind_, v_ in c_['body'] if kind_ == 'E' for ids_, t_ in [v_] if q['id'] in ids_), '')
        pg_ = c_['figs'][0][0] if c_['figs'] else re.findall(r'\d+', c_.get('rng', '') or '0')[0]
        cites_ = ' '.join(f'[[{fk_ or k_}:{p_}]]' for p_, fk_ in c_['figs'][:3]) or f'[[{k_}:{pg_}]]'
        q['A'] = [(c_['ko'], etxt, A.cite_html(cites_))]
        q['auto'] = 1; q['v'] = 'ok' if q['v'] in ('', 'na') else q['v']

import trend
FMTC = {'서술형': 'es', '넘버링': 'nu', '빈칸': 'bl', '객관식': 'mc', 'T/F': 'tf'}   # 12-10 사용자 '단답형만 이라는 분류는 아예 없애고 다 서술형/넘버링에 편입' — trend.fmt_of가 단답형을 돌려주지 않음(옛 'sh' 없음) · 10-26 카드 data-fmt(화면 '유형' 여러 개 고르기)
# 12-10 사용자 'jb예상문제들의 답안들이 글머리기호로 정리된 거 좋은데, 불필요하게 모든게 글머리 기호 사용하는데, 이건 적절히만 활용' — 답 목록 줄마다 글머리 여부(화면 CSS만 · li 글자·차례 그대로)
#   글머리 = 나란한 보통 항목이 2개 이상일 때 그 항목에만 · 기호 없음(li.nb) = 번호가 이미 붙은 줄(①·1)·(1)·1.·A.·ㄱ.) · 라벨 줄('정답:'·'외울 것:'·'⚠ 함정:') · 메모 줄(✍·필기·함정·⚠·cf·참고·'26 강조 —')
#   · 머리 줄 + 번호 목록(klead + ol.circ — 머리 '장점'은 기호 없이, 아래 ①②가 번호) · 보통 항목이 1개뿐인 목록은 전부 기호 없음(ul.nob)
BUL_NUM = re.compile(r'^\s*(?:[①-⑳❶-❿]|\(\s*\d{1,2}\s*\)|\d{1,2}\s*[.)](?!\d)|[A-Ea-e]\s*[.)]\s|[ㄱ-ㅎ]\s*[.)]|[가-하]\s*[.)]\s|[ivx]{1,4}\)\s)')
BUL_LAB = re.compile(r'^\s*(?:[^\w\s(]{1,2}\s*)?[^\s:：—–()]{1,10}(?:\s[^\s:：—–()]{1,8}){0,2}\s*[:：](?!\d)')
BUL_NOTE = re.compile(r'^\s*(?:✍|💬|📌|※|⚠|▲|△|cf\.?\s|참고\s|필기|\d{2}\s*필기|기출\s*함정|함정|\d{2}\s*(?:함정|새\s|강조|필기))')
def bul_kind(h):
    """답 목록 li 하나(안쪽 HTML) → 'b'(글머리 후보) | 'n'(기호 없음)"""
    if re.match(r'\s*<(?:div class="klead"|ul\b|ol\b)', h): return 'n'
    t = html.unescape(re.sub(r'<[^>]+>', '', h)).strip()
    return 'n' if (not t or BUL_NUM.match(t) or BUL_LAB.match(t) or BUL_NOTE.match(t)) else 'b'
def bul_ul(items, cls=''):
    """답 목록 <ul> — items = 안쪽 HTML 또는 (li class, 안쪽 HTML) · 글머리 후보가 2개 미만이면 전부 기호 없음(ul.nob)"""
    it = [x if isinstance(x, tuple) else ('', x) for x in items]
    ks = [bul_kind(h) for _, h in it]
    if ks.count('b') < 2: ks = ['n'] * len(ks)
    ucl = ' '.join(x for x in (cls, 'bx', '' if 'b' in ks else 'nob') if x)
    li = lambda c, h, k: f'<li class="{" ".join(x for x in (c, "nb" if k == "n" else "") if x)}">{h}</li>' if (c or k == 'n') else f'<li>{h}</li>'
    return f'<ul class="{ucl}">' + ''.join(li(c, h, k) for (c, h), k in zip(it, ks)) + '</ul>'
COVER = S.COVER
def _yp_x(q, y):   # 그 해 교수를 연도별 표가 적었으면 그 이름(강의 연결 교수로 채우지 않음)
    Qd = getattr(S, 'YEAR_PROF_Q', {}).get(q['id'], {}) or {}; Ld = getattr(S, 'YEAR_PROF', {}).get(q.get('lk') or '', {}) or {}
    for d in (Qd, Ld):
        for k in (y, 2000 + y if y < 100 else y, y % 100):
            if d.get(k): return d[k]
    return ''
for q in Q:
    if getattr(S, 'FMT_Q', {}).get(q['id']): q['fmtf'] = S.FMT_Q[q['id']]   # 12-09 형식 손 지정
trend.analyze(Q, Q2CARD, LEC, COVER, _yp_x)
for q in Q:   # 10-25 '짤 · 교수 바뀜'은 두 해의 출제 교수가 연도별 표에 같게 적혀 있으면 떼기(ANAT U14·V01)
    for a_ in ((q.get('st') or {}).get('app') or []):
        if a_.get('pc') and a_.get('from'):
            p1, p0 = _yp_x(q, a_['y']), _yp_x(q, a_['from'])
            if p1 and p0 and p1 == p0 and p1 != '-': a_['pc'] = False
for q in Q:   # annot st= — JB가 적은 짤/탈 표기로(OMS1 Q28 '반짤반탈' → 탈 · 변형 · IMPL Q18 '(짤 변형)' → 짤 · 변형 등)
    o_ = _ax(q['id'], 'st')
    if not o_ or not q.get('st'): continue
    a_ = q['st']['latest']
    if o_.startswith('짤'): a_.update(kind='짤', var='변형' in o_, jbmark=True); a_.setdefault('from', None); a_.pop('tal', None)
    elif o_.startswith('탈'): a_.update(kind='탈', tal='변형' if '변형' in o_ else '새영역'); a_.pop('var', None)
MENT_PROF = S.MENT_PROF
MENT_ALL = S.MENT_ALL
def st_chip(q):
    st = q.get('st')
    if not st or (q.get('v') == 'na' and not q.get('lk')): return ''
    a = st['latest']
    if a['kind'] == '짤':   # 연도는 배지에 이미 있음(V06) · 10-25 '짤 · 변형'(JB 표기) · '짤 · 교수 바뀜'(사용자 10-24 '괄호에 더 이른 해가 있으면 짤로, 다만 교수님 바뀌었음 표기')
        ttl = (f'{YR(a["from"])}년에도 출제된 문제' if a.get('from') else 'JB에 짤(이전 기출의 변형)로 표기') + (' — 그때는 다른 교수님 출제' if a.get('pc') else '')
        return f'<span class="chip jj" title="짤 — {ttl}">짤{" · 변형" if a.get("var") else ""}{" · 교수 바뀜" if a.get("pc") else ""}</span>'
    if a['kind'] == '탈': return f'<span class="chip tt" title="탈 — 이 해에 처음 출제 · {"같은 카드에서 이전 기출이 있음(변형)" if a["tal"] == "변형" else "이전 기출이 없던 카드(새 영역)"}{", 교수 강조 쪽" if a.get("emph") else ""}">탈 · {"변형" if a["tal"] == "변형" else "새 영역"}{" · 💬" if a.get("emph") else ""}</span>'
    return f'<span class="chip base">{YR(a["y"])}년 — 기준선(이전 자료 없음)</span>'
def st_kind(q):
    """짤/탈 필터용: 최근 출제 해의 판정 — jj 짤 · tt 탈 · base 기준선 · '' 판정 없음"""
    st = q.get('st')
    if not st or (q.get('v') == 'na' and not q.get('lk')): return ''
    return {'짤': 'jj', '탈': 'tt'}.get(st['latest']['kind'], 'base')
def vchip(v):
    """카드 머리 대조 칩: 일치는 작은 '✓ 대조' 점 칩, 부분 일치·불일치만 글자 그대로, 근거 없음·자료 없음은 짧게(전체 뜻은 title)"""
    short = {'ok': '✓ 대조', 'none': '근거 없음', 'na': '자료 없음'}.get(v)
    return f'<span class="chip v-{v}{" vsm" if short else ""}" title="{VNAME[v]}">{short or VNAME[v]}</span>'
def split_qa(q):
    qs, as_, mode = [], [], 'q'; sq_ = _SUBQ.get(q['id'], []); an_ = _ANSAT.get(q['id'], [])
    _noans = not _QS0.frozen(_QS0.quarter_of(SID)) and not re.search(r'(?m)^\s*(\[답\]|답\s*[:：)]|답\s*$)', q['text'])
    for l0_ in q['text'].split('\n'):
        l = l0_.replace('\u2063', '')   # 강제 줄바꿈 표시(reflow용)는 판정에서 빼고 줄에는 남김
        if an_ and mode == 'q' and any(l.strip().startswith(p_) for p_ in an_): mode = 'a'; as_.append(l0_); continue
        if re.match(r'^\s*(유사복원\)|추가복원\)|\*?비슷한 복원|복원 원문)', l) or (q['id'] == 'Q23' and re.match(r'^\s*\(\d\)\s', l)) or (sq_ and any(l.strip().startswith(p_) for p_ in sq_)): mode = 'q'
        if reflow.LABEL.match(l) and '참고' not in l.split(':')[0] and mode == 'q' and re.match(r'^\s*(\[답\]|답)', l): mode = 'a'
        if mode == 'q' and _noans and qs and re.match(r'^\s*해설\s*[:：)]', l): mode = 'a'   # 12-05 허브 점검: '답' 라벨이 없는 문항은 '해설)' 줄부터 답 칸(답 보기 전에 해설이 문제 칸에 보이던 것 — HINS 13문항)
        (qs if mode == 'q' else as_).append(l0_)
    return '\n'.join(qs), '\n'.join(as_)
def yp_of(q):
    """10-16 출제 연도별 출제 교수 [(연도, 교수)] — subject.py YEAR_PROF(강의 키 → {연도: 교수})·YEAR_PROF_Q(문항 id → {연도: 교수}) · 없는 해는 q['prof'](강의 연결 교수)
    사용자 10-16 '출제연도 기준의 교수님 이름 … 강의자료는 같더라도 출제 교수님이 다르면 그걸 알 수 있게'"""
    base = (q.get('prof') or '').split('(')[0].strip()
    Ld = getattr(S, 'YEAR_PROF', {}).get(q.get('lk') or '', {}) or {}; Qd = getattr(S, 'YEAR_PROF_Q', {}).get(q['id'], {}) or {}
    g = lambda d, y: d.get(y) or d.get(2000 + y if y < 100 else y) or d.get(y % 100)
    return [(y, '' if (g(Qd, y) or g(Ld, y)) == '-' else (g(Qd, y) or g(Ld, y) or base)) for y in q['yrs']]   # 10-25 '-' = 그 해 출제 교수 근거 없음(비움 — ESTH 18~22년 색 문항)
def _prof_unknown(q): return bool(q['yrs']) and not any(p for _, p in yp_of(q))   # 10-25 출제한 해가 모두 '-'(교수 근거 없음 — ESTH S14·T20)
def prof_main(q):
    """카드 data-prof = 가장 최근 출제 해의 출제 교수(연도별 표가 있으면) · 없으면 강의 연결 교수 · 출제 해가 모두 근거 없음이면 ''"""
    if _prof_unknown(q): return ''
    yp = [p for _, p in yp_of(q) if p]
    return yp[0] if yp else (q.get('prof') or '').split('(')[0].strip()
def prof_inline(q):
    """교수 글(굵게) — 해마다 교수가 다르면 '<b>교수</b> 25·24 · <b>교수</b> 22'(최근 해 먼저) · 칩·과목 홈 2회 이상 출제·기출 대장이 같이 씀
    칩·목록이 flex라 글 앞뒤 빈칸이 사라짐 → 연도·구분은 따로 상자(i.ypy·i.yps)"""
    yp = [(y, p) for y, p in yp_of(q) if p]; base = (q.get('prof') or '').split('(')[0].strip()
    if _prof_unknown(q): return ''
    if not yp: return f'<b>{esc(base)}</b>' if base else ''
    runs = []   # 최근 해부터 이어진 해끼리(교수가 오갔다 돌아와도 연도 순서 그대로 — CONS Q07 서덕규 25…17 · 손원준 16 · 서덕규 14·13)
    for y, p in yp:
        if runs and runs[-1][0] == p: runs[-1][1].append(y)
        else: runs.append((p, [y]))
    if len(runs) == 1: return f'<b>{esc(runs[0][0])}</b>'
    return '<i class="yps">·</i>'.join(f'<b>{esc(p_)}</b><i class="ypy">{"·".join(str(y % 100).zfill(2) for y in ys_)}</i>' for p_, ys_ in runs)
def prof_sum(q):
    """12-09 기출 한눈표 '출제' 칸 글 — 출제한 해의 교수(연도별 표 YEAR_PROF가 강의 연결 교수와 다를 때만 바뀜 · 그 밖엔 전과 같은 글자)
    PHARM4 DI: 26 담당 = 김우진이지만 25까지 출제 = 이윤실 — 한눈표 21행이 모두 '김우진'으로 뜨던 것(둘째 감사)"""
    base = (q.get('prof') or '').split('(')[0].strip(); yp = [(y, p) for y, p in yp_of(q) if p]
    if _prof_unknown(q): return ''
    if not yp or all(p == base for _, p in yp): return esc(q['prof'])
    runs = []
    for y, p in yp:
        if runs and runs[-1][0] == p: runs[-1][1].append(y)
        else: runs.append((p, [y]))
    if len(runs) == 1: return esc(runs[0][0])
    return ' · '.join(f'{esc(p_)} {"·".join(str(y % 100).zfill(2) for y in ys_)}' for p_, ys_ in runs)
def prof_chip(q):
    """교수 칩(굵게) — 해마다 교수가 다르면 '교수 25·24 · 교수 22'(최근 해 먼저)"""
    h = prof_inline(q)
    if not h and _prof_unknown(q): return '<span class="chip pf pfn" title="그 해 출제 교수 — JB 근거 없음">교수 미상</span>'
    if not h: return ''
    if 'class="ypy"' in h: return f'<span class="chip pf pfy" title="출제 연도별 출제 교수(최근 해 먼저)">{h}</span>'
    return f'<span class="chip pf" title="출제 교수 {esc(prof_main(q))}">{h}</span>'
def yr_badge(q, big=True):
    ys = q['yrs']; n = len(ys)
    if q.get('kind'):   # 10-25 kind=예고·예상 — 출제 연도로 세지 않음(실린 칸 연도는 title)
        lab_ = {'예고': '수업 예고 문항', '예상': '학습부 예상문제'}.get(q['kind'], q['kind'])
        return f'<span class="ybadge n0 kd" title="출제 아님 — JB {"·".join(YR(y) for y in q.get("yrs_k", []))}년 칸에 실림"><b>{esc(lab_)}</b><i>출제 아님</i></span>'
    if not n: return '<span class="ybadge n0">연도 표기 없음</span>'
    lab_ = " · ".join(YR(y) for y in ys) if (big and n <= 6) else (" · ".join(YR(y) for y in ys[:4]) + (f" … {YR(ys[-1])}" if n > 4 else ""))
    return f'<span class="ybadge n{min(n,3)}" title="{" · ".join(YR(y) for y in ys)}"><b>{lab_}</b><i>{n}회 출제</i></span>'
def top_li(r_, fk=None):   # ux2 fixB flow V08(B안): ' / '로 나뉜 한 줄 = 한 판정(키 하나) — 여러 li를 한 묶음(.mg)으로 · 10-08 맨 바깥 li만(안쪽 ①② 목록·하위 목록 li에는 붙이지 않음 — 줄간격 층이 섞이던 것)
    tops, d = [], 0
    for m in re.finditer(r'<(/?)(ul|ol|li)\b([^>]*)>', r_):
        if m.group(2) != 'li': d += -1 if m.group(1) else 1
        elif not m.group(1) and d == 0: tops.append(m)
    n, out, last = len(tops), '', 0
    for j, m in enumerate(tops):
        cm = re.search(r'class="([^"]*)"', m.group(3)); cl = ((' mg' + (' mg0' if j == 0 else (' mgz' if j == n - 1 else ''))) if n > 1 else '') + ((' ' + cm.group(1)) if cm else '')
        out += r_[last:m.start()] + '<li' + (f' data-fk="{fk}"' if fk else '') + (f' class="{cl.strip()}"' if cl.strip() else '') + '>'; last = m.end()
    return out + r_[last:]
def _top_pieces(h):
    """⚡ 줄 HTML의 맨 바깥 li마다 안쪽 HTML(' / ' 조각) — 10-08 플래시카드 기록 잇기"""
    out, d, st = [], 0, None
    for m in re.finditer(r'<(/?)(ul|ol|li)\b[^>]*>', h):
        if m.group(2) != 'li': d += -1 if m.group(1) else 1; continue
        if d == 0 and not m.group(1): st = m.end()
        elif d == 0 and m.group(1) and st is not None: out.append(h[st:m.start()]); st = None
    return out
def go(i, txt, cls='link', src=''): return f'<button class="{cls}" data-go="{i}"{f" data-src=\"{src}\"" if src else ""}>{txt}</button>'

CITE_BTN = re.compile(r'<button class="cite[^"]*" data-k="[^"]*" data-p="[^"]*">.*?</button>')
# ---- 대조·주변부 자동 구조화(U18): 긴 줄을 문장 → ' — ' → 나열(' / '·' · '·'; ') → 괄호·따옴표 안 나열 → ', ' 순으로 나눔. 글자는 그대로(나눈 자리의 구분자만 빠짐)
def _d0(s, sep):
    """깊이 0(괄호·따옴표 밖)에서 sep이 시작하는 자리"""
    return [i for i, ch, d in lecparse._depth_iter(s) if d == 0 and s.startswith(sep, i)]
def _cut(s, pos, keep):
    """pos 자리에서 자름 — keep='L'이면 구분자 첫 글자를 왼쪽에, 'R'이면 오른쪽 조각 첫머리에, ''이면 버림(길이 n)"""
    out, last = [], 0
    for i, n in pos:
        if keep == 'L': out.append(s[last:i + 1]); last = i + 1
        elif keep == 'R': out.append(s[last:i]); last = i + 1
        else: out.append(s[last:i]); last = i + n
    out.append(s[last:]); return [x.strip() for x in out if x.strip()]
def _groups(s):
    out, prev, a = [], 0, None
    for i, ch, d in lecparse._depth_iter(s):
        if prev == 0 and d > 0: a = i
        if prev > 0 and d == 0 and a is not None: out.append((a, i)); a = None
        prev = d
    return [g for g in out if s[g[0]] != '{']   # 12-15 표시 묶음({n:…}·{r:…})은 괄호 묶음으로 펼치지 않음 — '{' 와 'n:…'이 갈려 ✍가 사라지고 끝 '}'가 글자로 남던 것(KX 긴 K·M 줄)
def _lbl(x):
    m = re.match(r'^([^:：()"“”/]{2,40}[:：])\s+(.+)$', x)
    return f'<b class="lbl">{lecparse.inline(m.group(1), ctx)}</b> {lecparse.inline(m.group(2), ctx)}' if m else None
def _ul(items, cls='klist'): return f'<ul class="{cls}">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'
def _pmerge(ps):
    """10-05 문장부호만 남은 조각('.'·')'·'/')은 앞 조각 끝에 붙임 — 화면에 '.' 한 줄이 따로 생기던 것"""
    out = []
    for x in ps:
        if out and re.fullmatch(r'\s*[.,;:)\]/·]+\s*', x): out[-1] = out[-1].rstrip() + x.strip()
        else: out.append(x)
    return out
def astruct(s, lvl=0):
    s = s.strip()
    if lvl > 5 or lecparse._nl(s) <= 190:
        if (lecparse._nl(s) > 150 or lecparse._facts(lecparse.split_top(s, ' / '))) and lvl == 0: return lecparse.render_block(s, ctx)   # 10-04 짧아도 ' / ' 사실 조각이면 줄마다
        return _lbl(s) or lecparse.inline(s, ctx)
    sub = lambda ps: _ul([astruct(x, lvl + 1) for x in _pmerge(lecparse._rebalance(ps))])
    blk = lambda ps: ''.join(f'<div class="kp">{astruct(x, lvl + 1)}</div>' for x in _pmerge(lecparse._rebalance(ps)))   # 문장·대시·쉼표로 나눈 조각은 점 없이 줄로
    # 1) 문장('. ' — p. 같은 약어 제외)
    pos = [(i, 1) for i in _d0(s, '. ') if not lecparse.ABBR.search(s[max(0, i - 8):i + 1]) and not re.search(r'(?:^|[\s(·,])[A-Z]$', s[max(0, i - 2):i])]   # 10-08 'C. Wax up · D. Putty'의 대문자 한 글자 + '.'는 문장 끝 아님   # 10-04 해부 약어(n. a. lig. proc. …)·번호(1.)·Perio. 뒤에서 문장을 자르지 않음
    ps = _cut(s, pos, 'L')
    if len(ps) >= 2 and min(len(x) for x in ps) >= 8: return blk(ps)
    # 1-2) 10-04 사용자 줄바꿈 전수(2차): 최상위 ' / '가 있으면 대시보다 먼저 — 'A — 설명 / B — 설명'이 대시에서 찢겨 'A' · '설명 / B' · '설명'으로 보이던 것
    ps = lecparse.split_top(s, ' / ')
    if len(ps) >= 2 and min(len(x) for x in ps) >= 12:
        m = re.match(r'^(.{4,80}?[:：])\s+(.+)$', ps[0])
        if m and not re.search(r'[()"“”]', m.group(1)): return f'<div class="klead">{lecparse.inline(m.group(1), ctx)}</div>' + blk([m.group(2)] + ps[1:])
        return blk(ps)
    # 2) ' — ' (대시는 뒤 조각 첫머리에) — 10-08 ①②③ 나열 안의 대시에서는 자르지 않음(번호 목록이 가운데에서 찢기던 것 → 3) 나열로)
    e0_ = lecparse.split_enum(s); c0_ = re.search(r'[①-⑳]', s); dp_ = _d0(s, ' — ')
    if not (e0_ and e0_[2] and c0_ and dp_ and dp_[0] > c0_.start()):
        ps = _cut(s, [(i + 1, 1) for i in dp_], 'R')
        if len(ps) >= 2 and min(len(x) for x in ps) >= 10: return blk(ps)
    # 3) 나열
    e_ = lecparse.split_enum(s)
    if e_:
        ld, its, _c = e_
        return (f'<div class="klead">{lecparse.inline(ld, ctx)}</div>' if ld else '') + _ul([astruct(x, lvl + 1) for x in its], 'circ' if _c else 'klist')
    for sep, mn in ((' / ', 2), (' · ', 3), ('; ', 2), (' → ', 3)):
        ps = lecparse.split_top(s, sep)
        if len(ps) >= mn:
            m = re.match(r'^(.{4,80}?[:：])\s+(.+)$', ps[0])
            if m and not re.search(r'[()"“”]', m.group(1)): return f'<div class="klead">{lecparse.inline(m.group(1), ctx)}</div>' + sub([m.group(2)] + ps[1:])
            return sub(ps)
    # 4) 괄호·따옴표 안 나열 펼치기 — 가장 긴 묶음
    best = None
    for a_, b_ in _groups(s):
        if a_ == 0 and s[0] in '"“' and not s[b_ + 1:].strip(' .,;'): continue   # 줄 전체가 인용 하나면 따옴표 묶음으로 다시 자르지 않음
        inner = s[a_ + 1:b_]
        cand = []
        e_ = lecparse.split_enum(inner)
        if e_ and not e_[0]: cand.append(e_[1])
        for sep, mn in ((' / ', 3), (' · ', 4), ('; ', 3), (', ', 5)):
            its = lecparse.split_top(inner, sep)
            if len(its) >= mn: cand.append(its); break
        if cand and (best is None or b_ - a_ > best[1] - best[0]): best = (a_, b_, cand[0])
    if best:
        a_, b_, its = best; head = s[:a_ + 1].strip(); tail = s[b_ + 1:].strip()
        if s[a_] in '"“' and head[:-1].strip(): head = head[:-1].strip(); its = [s[a_] + its[0]] + its[1:]   # 10-05 여는 따옴표가 머리 줄 끝에 홀로 남던 것 → 첫 항목 앞에
        if re.fullmatch(r'[.,;:)\]·/]+', tail): its[-1] += tail; tail = ''
        m = re.match(r'^(.{3,80}? — )(.+)$', its[0])
        if m: head += m.group(1).rstrip(); its = [m.group(2)] + its[1:]
        its[-1] = its[-1] + s[b_]
        pp = lecparse._rebalance([head] + its + ([tail] if tail else []))
        h_ = f'<div class="klead">{astruct(pp[0], lvl + 1) if len(pp[0]) > 190 else lecparse.inline(pp[0], ctx)}</div>' + _ul([astruct(x, lvl + 1) for x in pp[1:1 + len(its)]])
        return h_ + (f'<div class="ktail">{astruct(pp[-1], lvl + 1)}</div>' if tail else '')
    # 4b) 가장 긴 괄호·따옴표 묶음 안으로 들어가 다시 나눔(앞머리·꼬리는 따로 줄)
    gs = [g for g in _groups(s) if g[1] - g[0] > 80 and not (g[0] == 0 and s[0] in '"“' and not s[g[1] + 1:].strip(' .,;')) and not re.match(r'^\s*(?:은|는|이|가|을|를|과|와|의|로|으로|에|에서|라고|이라고|란|도|만)(?:\s|$)', s[g[1] + 1:])]   # 10-05 인용·괄호 뒤가 조사로 이어지면 그 묶음에서 자르지 않음(" 한 글자 줄·조사로 시작하는 줄)
    if gs:
        a_, b_ = max(gs, key=lambda g: g[1] - g[0]); head = s[:a_ + 1].strip(); inner = s[a_ + 1:b_ + 1]; tail = s[b_ + 1:].strip()
        if s[a_] in '"“([（' and head[:-1].strip(): head = head[:-1].strip(); inner = s[a_] + inner   # 여는 따옴표·괄호는 안쪽 첫머리에(10-10 '…않음(' + 다음 줄 '…)'로 괄호가 갈리던 것 — 우리말(영어) 긴 괄호)
        if head[-1:] in '(（' and head[:-1].strip(): head = head[:-1].strip(); inner = '(' + inner   # 10-10 '…(' + 다음 줄 '"인용")' — 여는 괄호도 인용과 같은 줄에
        if head in ('(', '（'): inner = '(' + inner; head = ''
        if re.fullmatch(r'[.,;:)\]·/]+', tail): inner += tail; tail = ''   # 10-05 꼬리가 문장부호뿐이면 안쪽 끝에(홀로 남은 '.' 줄)
        if re.fullmatch(r'[.,;:)\]·/—]+', head): inner = head + ' ' + inner; head = ''
        return (f'<div class="klead">{astruct(head, lvl + 1)}</div>' if head else '') + f'<div class="kin">{astruct(inner, lvl + 1)}</div>' + (f'<div class="ktail">{astruct(tail, lvl + 1)}</div>' if tail else '')
    # 5) ', ' 로 140자 안팎씩
    ps = _cut(s, [(i, 1) for i in _d0(s, ', ')], 'L')
    if len(ps) >= 2:
        out, cur = [], ''
        for x in ps:
            if cur and len(cur) + len(x) > 140: out.append(cur); cur = x
            else: cur = (cur + ' ' + x).strip()
        out.append(cur)
        if len(out) >= 2: return blk(out)
    return lecparse.inline(s, ctx)
def auto_item(ko, etxt, cites):
    """annot가 없는 문항: '✓ 정리본 «카드» 일치' 한 줄 + ⭐ 시험포인트 원문(구조화) + 인용 칩 3개까지"""
    return f'<div class="agree">✓ 정리본 «{esc(ko)}» 일치</div>' + (f'<div class="aex"><span class="ui">⭐</span><div class="kb">{astruct(etxt) if len(etxt) > 190 else lecparse.render_block(etxt, ctx)}</div></div>' if etxt else '') + cite_row(CITE_BTN.findall(cites))
def _inl_html(x):
    """글자 + 인용 버튼·⚠💡 HTML에서 글자 조각에만 원고 표기({r:}·==·**) 렌더 — 10-05 해설 강조 표시"""
    ps = re.split(r'(<button class="cite[^"]*"[^>]*>.*?</button>|<b class="(?:warn|bulb)">[^<]*</b>)', x)
    return ''.join(t if (i % 2) else lecparse.inline(html.unescape(t), ctx) for i, t in enumerate(ps))
def struct_item(x):
    """대조(A)·주변부(M)·메모(N) 항목(HTML): 150자를 넘거나 ' / '가 3개 이상이면 astruct로 점 목록화하고 인용 칩은 끝의 .cites 줄로 모음"""
    plain = html.unescape(re.sub(r'<[^>]+>', '', CITE_BTN.sub('', x)))
    if lecparse._nl(plain) <= 150 and plain.count(' / ') < 3: return _inl_html(x) if re.search(r'\{r:|\{n:|\{u:|\{e:|\{jb:|==|\*\*|필기\)|26에서 빠|에도 강조', plain) else x   # 10-09 {n:}·(필기)도 렌더(✍ 앞) · 11-22 {jb:}도(짧은 K·M 줄의 기출 칩이 글자 그대로 보이던 것 — PHARM4 QA)
    cites = list(dict.fromkeys(CITE_BTN.findall(x))); body = CITE_BTN.sub(' ', x); keep = []   # 문장마다 같은 쪽을 인용한 원고 — .cites 줄에는 한 번만
    def ph(m): keep.append(m.group(0)); return f'\ue000{len(keep) - 1}\ue001'
    body = re.sub(r'<b class="(?:warn|bulb)">[^<]*</b>', ph, body)
    if '<' in body: return x
    raw = re.sub(r'\s+', ' ', html.unescape(body)).strip()
    r = astruct(raw) if lecparse._nl(raw) > 190 else lecparse.render_block(raw, ctx)
    r = re.sub('\ue000(\\d+)\ue001', lambda m: keep[int(m.group(1))], r)
    return r + (f'<div class="cites">{" ".join(cites)}</div>' if cites else '')
def _top_lis(h):
    """ux2 F09: h가 목록 하나(<ul class="klist">…</ul>)뿐이면 맨 위 li들의 안쪽 HTML, 아니면 None"""
    m = re.match(r'^<ul class="klist(?: lab)?">(.*)</ul>$', h, flags=re.S)
    if not m: return None
    body = m.group(1); out = []; depth = 0; start = last = 0
    for t in re.finditer(r'<(/?)(ul|ol|li)\b[^>]*>', body):
        if not t.group(1):
            if t.group(2) == 'li' and depth == 0:
                if body[last:t.start()].strip(): return None
                start = t.end()
            depth += 1
        else:
            depth -= 1
            if depth < 0: return None
            if t.group(2) == 'li' and depth == 0: out.append(body[start:t.start()]); last = t.end()
    return out if out and not depth and not body[last:].strip() else None
def item_lis(x):
    """대조·주변부 한 항목 → li 안쪽 HTML 목록: 구조화 결과가 '점 목록 하나 + 인용 줄'뿐이면 바깥 li를 풀어 항목을 형제 li로(빈 글머리 없음 — ux2 F09), 인용 줄은 마지막 li 끝에"""
    r = struct_item(x)
    m = re.match(r'^(<ul class="klist(?: lab)?">.*</ul>)(<div class="cites">(?:(?!</ul>).)*</div>)?$', r, flags=re.S)
    its = _top_lis(m.group(1)) if m else None
    if its: its[-1] += m.group(2) or ''; return its
    return [r]
# ---- 10-05 사용자 'jb문제 란에서 가독성을 전면적으로 … 인용이나 근거, 필기파트가 중구난방 … 슬라이드 원문 보는 버튼도 … 너무 크게' — 대조·주변부 항목 모양(글자 그대로, 배치만):
#  A 줄 = [판정 꼬리표] 위치 → 슬라이드 인용 상자(" … " 안 ' / ' = 한 줄씩) → 설명 줄 → 작은 근거 줄(📄 강의명 쪽 쪽 — 강의명은 한 번) · M 줄 = 라벨로 📄 같은·인접 슬라이드 / ✍ 필기 / 🔁 변형 대비·함정 / 그 밖 소절에 모음
VWORD = re.compile(r'일치|불일치|부분|근거 없음|보강|보충|정답|오답|다른 점|대응|정정|틀림|옳음|불가|보류|×|○')
def _vcls(v):
    if re.search(r'불일치|×|오답|다른 점|근거 없음|정정|틀림', v): return 'vd'
    if '부분' in v: return 'vp'
    if re.search(r'일치|○|정답|대응|옳음', v): return 'vk'
    return 'vi'
def _pdepth(t):
    d = 0
    for ch in t:
        if ch == '(': d += 1
        elif ch == ')': d = max(0, d - 1)
    return d
def _qspan(s):
    """처음 나오는 큰따옴표 묶음 (여는 자리, 닫는 자리)"""
    for i, ch in enumerate(s):
        if ch in '"“' and _pdepth(s[:i]) > 0: return None   # 10-05 괄호 안 인용은 상자로 떼지 않음(문장 속 덧말) — '1)'처럼 짝 없는 닫는 괄호는 세지 않음
        if ch in '"“':
            j = s.find('"' if ch == '"' else '”', i + 1)
            return (i, j) if j > i else None
    return None
CITE_ONE = re.compile(r'<button class="(cite[^"]*)" data-k="([^"]*)" data-p="([^"]*)">(.*?)</button>')
def cite_row(cites):
    """인용 칩 → 작은 근거 줄: 같은 강의는 이름 한 번 + 쪽 링크들(버튼 = 쪽 글자, data-k·data-p 그대로)"""
    if not cites: return ''
    gs = []
    for c in cites:
        m = CITE_ONE.match(c)
        if not m: gs.append(('', [c])); continue
        cls, k, p_, t = m.groups(); mm = re.match(r'^(.*?)\s*((?:슬라이드|p\.)\s?[\d–\-·,~ ]+)$', t)
        nm, pg = (mm.group(1).strip(), mm.group(2)) if mm else ('', t)
        m3 = None if mm else re.match(r'^(.*?)\s*‘(.+)’$', t)
        if m3: nm, pg = m3.group(1).strip(), (('p.' + m3.group(2)) if re.fullmatch(r'[\d–\-·,~ ]+', m3.group(2)) else m3.group(2))   # 쪽 이미지가 없는 강의 인용 ‘4’ → p.4
        b_ = f'<button class="{cls} cz" data-k="{k}" data-p="{p_}" title="{esc(t)}">{pg}</button>'
        if gs and gs[-1][0] == nm and nm: gs[-1][1].append(b_)
        else: gs.append((nm, [b_]))
    return '<div class="cites cz">' + ''.join(f'<span class="cg">{f"<span class=czk>{nm}</span>" if nm else ""}{"".join(bs)}</span>' for nm, bs in gs) + '</div>'
def _qhtml(qt):
    if '\u2029' in qt: return ''.join(_qhtml(x) for x in qt.split('\u2029'))
    tl = re.search(r'["”][.,;:)\]]*$', qt); tl = tl.group(0) if tl else qt[-1]
    o, c_ = qt[0], tl; inner = qt[1:len(qt) - len(tl)].strip()
    ps = lecparse._rebalance(lecparse.split_top(inner, ' / ')) if ' / ' in inner else [inner]
    ps = [x for x in ps if x.strip()] or ['']
    ps[0] = o + ps[0]; ps[-1] = ps[-1] + c_
    return ''.join(f'<div class="ql">{_lbl(x) if (len(ps) > 1 and _lbl(x)) else lecparse.inline(x, ctx)}</div>' for x in ps)
_PGT = r'(?:pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*|슬라이드\s?\d+(?:\s?[-~–,·]\s?\d+)*)'
PGTOK = re.compile(r'\s*(?:—\s*)?(?:\(' + _PGT + r'\)|' + _PGT + r'(?=$|[\s:：,)\]—]))')   # 10-09 괄호는 짝째로만 뺌('결론(p.36)과' → '결론과' · '(p.10 필기)' → '(필기)') — 반쪽 괄호 남던 것
def _nopg(s):
    """10-05 사용자 '선지마다 설명 앞에 어디 몇쪽 내용인지 나와있는건 없애고, 근거란에만 표시' — 항목 머리(위치·라벨)의 쪽 표기를 뺌(근거 줄이 있을 때만 부름)"""
    t = PGTOK.sub(lambda m: (' ' if m.group(0)[:1].isspace() and not m.group(0).strip().startswith('(') else '') if '(' in m.group(0) else ' ', s)   # 붙은 '(p.36)'은 빈자리 없이
    t = re.sub(r'\(\s*\)', '', t); t = re.sub(r'\(\s+', '(', t); t = re.sub(r'\s{2,}', ' ', t); t = re.sub(r'\s+([:：,)])', r'\1', t)
    return re.sub(r'^[\s—·,:：]+|[\s—·,]+$', '', t)
def _nopg_head(raw):
    """머리 라벨('5-1) ×(24): p.13 …', 'p.6: …', '26 필기(p.6) …')의 쪽 표기만 뺌 — 본문 글은 그대로"""
    m = re.match(r'^([^"“:：{\[]{0,60}?[:：])(\s*)(.*)$', raw)   # {r:…}·[[키:쪽]]의 콜론은 라벨 아님
    if m:
        lab = _nopg(m.group(1)[:-1]); rest = re.sub(r'^\(?(?:pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*)\)?\s+(?![첫둘셋넷]째 장)', '', m.group(3))   # 12-05 한 쪽에 슬라이드 4장(HINS 송영하): 'p.3 둘째 장 …'의 쪽을 떼면 '둘째 장'만 남던 것
        return (lab + m.group(1)[-1] + ' ' + _nopg_pre(rest)) if lab else _nopg_pre(rest)
    return _nopg_pre(re.sub(r'^\(?(?:pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*)\)?[\s:：]+', '', raw))
def _nopg_mid(t):
    """줄 안에서 출처 표시만 하는 쪽 표기('26 필기(p.9) "…', ', p.7 "…', '— p.7 "…', '/ p.12 "…')도 뺌 — 근거 줄에 같은 쪽이 있음"""
    t = re.sub(r'(필기|슬라이드|표|그림)\s*\(\s*pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*\s*\)', r'\1', t)
    t = re.sub(r'(^|[\s,/(])(?:—\s*)?pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*\s+(?=["“])', r'\1', t)
    t = re.sub(r'(^|[\s,/(])pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*\s+(?=(?:\d{2}\s)?필기)', r'\1', t)   # 'p.4 필기' · '25 p.6 필기'
    t = re.sub(r'(필기)\s+pp?\.\s?\d+[a-z]?(?:\s?[-~–,·]\s?\d+)*(?=\s*[:：("“])', r'\1', t)   # '26 필기 p.36: "…'
    return re.sub(r'\s{2,}', ' ', t)
def _nopg_pre(t):
    """첫 인용 앞 40자 안의 머리('25 p.6 필기 "…', '26 필기 — p.7 "…')에서 쪽 표기만 뺌"""
    i = min([k for k in (t.find('"'), t.find('“')) if k >= 0] or [-1])
    if 0 < i <= 40 and PGTOK.search(t[:i]): return _nopg(t[:i]) + ' ' + t[i:]
    return t
QPART = re.compile(r'(?:은|는|이|가|을|를|에|의|로|도|와|과|면|고|며|서|게|인|한|된|던|할|될|므로)$')   # 10-08 '이므로' 뒤가 인용 상자와 떨어지던 것
def _aitem_lis0(x, kind='A'):
    """대조(A)·주변부(M) 한 줄(HTML: 글자 + 인용 버튼 + ⚠💡) → li 안쪽 HTML 목록"""
    cites = list(dict.fromkeys(CITE_BTN.findall(x))); body = CITE_BTN.sub(' ', x)
    keep = []
    def ph(m): keep.append(m.group(0)); return f'{len(keep) - 1}'
    body = re.sub(r'<b class="(?:warn|bulb)">[^<]*</b>', ph, body)
    if '<' in body: return item_lis(x)
    raw = re.sub(r'\s+([.,;)])', r'\1', re.sub(r'\s+', ' ', html.unescape(body))).strip()   # 인용 칩을 뺀 자리의 ' .' 꼬리
    back = lambda h_: re.sub('(\\d+)', lambda m: keep[int(m.group(1))], h_)
    tag = ''
    m = re.match(r'^(.{1,24}?)\s+—\s+(.+)$', raw)
    if kind == 'A' and m and VWORD.search(m.group(1)) and not re.search(r'["“\[]', m.group(1)) and m.group(1).count('(') == m.group(1).count(')'):
        tag = f'<span class="vtag {_vcls(m.group(1))}">{back(esc(m.group(1)))}</span>'; raw = m.group(2)   # 10-05 ⚠ 자리표시(\ue000n\ue001)가 꼬리표에 그대로 보이던 것(사용자 사진 '⊠0⊠ 치료법은 부분')
    if cites: raw = _nopg_mid(_nopg_head(raw))
    qs = _qspan(raw); cr = cite_row(cites)
    if qs and re.match(r'^(?:은|는|이|가|을|를|과|와|의|로|으로|에|에서|라고|이라고|이란|란|도|만|처럼|보다|이며|이고|이다|라는|이라는)(?:\s|[,.)]|$)', raw[qs[1] + 1:].lstrip()): qs = None   # 10-05 인용 뒤가 조사로 이어지면 문장 속 인용 — 상자로 떼지 않음
    pre_ = raw[:qs[0]].strip() if qs else ''
    _bal = lambda t_: t_.count('{') == t_.count('}')   # 10-09 {n:…}·{u:…} 짝이 인용 상자 앞뒤로 갈라지면(떨어진 '}' — CONS Q25) 상자로 떼지 않음
    if qs and qs[0] <= 80 and qs[1] - qs[0] >= 40 and re.fullmatch(r'[^"“]{0,80}?[:：]?', pre_) and not QPART.search(pre_.rstrip(':：')) and _bal(raw[:qs[0]]) and _bal(raw[qs[0]:qs[1] + 1]):   # 10-05 사용자 '"기억해줬으면 좋겠다" 이건 왜 굳이 줄바꿈하고 상자에' — 40자 이상 인용이 머리·라벨 바로 뒤에 올 때만 상자(짧은 인용·문장 속 인용은 같은 줄)
        loc = raw[:qs[0]].strip(); qt = raw[qs[0]:qs[1] + 1]; aft = raw[qs[1] + 1:].strip()
        mp = re.match(r'^[.,;:)\]]+', aft)
        if mp: qt += mp.group(0); aft = aft[mp.end():].strip()   # 인용 뒤 마침표만 남으면 인용 끝에(따로 '.' 한 줄이 생기던 것)
        mpar = re.match(r'^\([^()"“”]{1,16}\)[.,;]?(?=\s|$)', aft)
        if mpar and not re.match(r'^\((?:pp?\.|\d)', aft): qt += mpar.group(0); aft = aft[mpar.end():].strip()   # 11-27 인용 뒤 짧은 꼬리 '(빨간 글씨).'도 상자 안 끝에(QA PHARM4 R-4 — 상자 밖 홀로 한 줄이던 것)
        aft = re.sub(r'^[/—,·]\s+', '', aft)
        while True:   # 10-05 통일: 바로 이어지는 인용(" / "…")은 같은 상자에 한 줄 더
            m4 = re.match(r'^(?:/\s*)?(["“])', aft)
            if not m4: break
            q2 = _qspan(aft[m4.start(1):])
            if not q2: break
            j_ = m4.start(1) + q2[1] + 1; mp2 = re.match(r'^[.,;:)\]]+', aft[j_:]); j2 = j_ + (mp2.end() if mp2 else 0)
            if re.match(r'^\s*(?:은|는|이|가|을|를|과|와|의|로|으로|에|라고|란|도)(?:\s|$)', aft[j2:]): break
            qt += '\u2029' + aft[m4.start(1):j2]; aft = re.sub(r'^[/—,·]\s+', '', aft[j2:].strip())   # 다음 사실 앞 구분자 ' / '는 줄 머리에 남기지 않음
        loc = loc.rstrip(':：').strip()
        hd = tag + (f'<span class="aloc">{lecparse.inline(loc, ctx)}</span>' if loc else '')
        ah = ''
        if aft: ah = f'<div class="acm">{astruct(aft) if len(aft) > 190 else (lecparse.render_block(aft, ctx) if (len(aft) > 150 or lecparse._facts(lecparse.split_top(aft, " / "))) else lecparse.inline(aft, ctx))}</div>'
        qh_ = _qhtml(qt)
        if hd: qh_ = qh_.replace('<div class="ql">', f'<div class="ql"><span class="ahd in">{hd}</span> ', 1)   # 10-05 사용자 '하나의 선지에 대한 설명인데 너무 많은 칸' — 머리 라벨은 인용 상자 첫 줄 안에(따로 한 줄 쓰지 않음)
        return [back(f'<blockquote class="aq">{qh_}</blockquote>' + ah) + cr]
    rest = html.escape(raw, quote=False)
    rest = re.sub('(\\d+)', lambda m: keep[int(m.group(1))], rest)
    lis = item_lis(rest) if raw else ['']
    if tag:
        if lis[0].startswith('<'): lis[0] = f'<div class="ahd">{tag}</div>' + lis[0]
        else: lis[0] = f'<span class="ahd in">{tag}</span> ' + lis[0]
    m2 = re.match(r'^([^:<"“”]{1,40}?:)(\s)', lis[0])
    if m2: lis[0] = f'<b class="lbl">{m2.group(1)}</b>' + lis[0][len(m2.group(1)):]
    lis[-1] += cr
    return lis
BLKST = r'(<(?:div class="(?:klead|kp|ktail|kin|acm|ql)"|li)>(?:<b class="lbl">)?)'
def aitem_lis(x, kind='A'):
    """10-05 사용자 'JB 해설 … 난잡' — 합친 줄 안의 조각 머리 정리(화면만): 조각 첫머리 구분자 '/ ' 숨김 · 조각 첫머리 판정말('일치 — ')은 작은 꼬리표로"""
    out = []
    for h in _aitem_lis0(x, kind):
        h = re.sub(BLKST + r'\s*/\s+', r'\1', h)
        h = re.sub(BLKST + r'(일치|부분 일치|불일치|보강|보충|정정|오답|정답|다른 점) — ', lambda m: f'{m.group(1)}<span class="vtag {_vcls(m.group(2))}">{m.group(2)}</span> ', h)
        out.append(h)
    return out
def note_html(x):
    """N(연도·판본 메모) — 인용 칩은 끝의 작은 근거 줄로"""
    cites = list(dict.fromkeys(CITE_BTN.findall(x)))
    if not cites: return struct_item(x)
    body = re.sub(r'\s+([.,·)])', r'\1', re.sub(r'\s{2,}', ' ', CITE_BTN.sub(' ', x))).strip()
    return struct_item(body) + cite_row(cites)
MKIND = (('v', '🔁 변형 대비·함정'), ('s', '📄 같은·인접 슬라이드'), ('n', '✍ 필기'), ('e', '📌 그 밖'))   # 12-15 변형 대비를 맨 위로(사용자 '주변부 탈대비 문제도 실질적으로')
def _mkind(lab):
    if '필기' in lab: return 'n'
    if re.search(r'변형|함정|주의|혼동|헷갈|비교|구별', lab): return 'v'
    if re.search(r'슬라이드|p\.\s?\d|쪽|앞|뒤|같은|표|그림|Table|Fig', lab): return 's'
    return 'e'
def mgroups(M):
    """주변부 줄 → 종류별 소절(라벨 없는 줄은 앞 줄 종류를 이음 — 이어지는 말)"""
    G = {k: [] for k, _ in MKIND}; prev = 'e'
    for x in M:
        pl = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', CITE_BTN.sub('', x)))).strip()
        m = re.match(r'^([^:]{1,60}?)[:：]\s', pl)
        if m and (m.group(1).lstrip()[:1] in '"“' or (m.group(1).count('"') % 2) or m.group(1).count('“') != m.group(1).count('”')): m = None   # 따옴표로 시작하거나 따옴표 짝이 안 맞는 앞부분은 라벨 아님(인용 뒤 콜론)
        k = _mkind(m.group(1)) if m else prev
        G[k].append(x); prev = k
    used = [(k, t) for k, t in MKIND if G[k]]
    if len(used) == 1 and used[0][0] == 'e': return bul_ul([y for x in G['e'] for y in aitem_lis(x, 'M')])
    return ''.join(f'<div class="amg amg-{k}"><div class="amgh noann">{t}</div>' + (vq_html if k == 'v' else (lambda z: z))(bul_ul([y for x in G[k] for y in aitem_lis(x, 'M')])) + '</div>' for k, t in used)
def vq_html(h):
    """12-15 변형 대비 줄(화면만 · 글자 그대로): 소절 머리가 이미 '🔁 변형 대비·함정'이라 줄 머리 '변형 대비:'는 숨김(.vdup) · '묻는 꼴 → 답' 조각은 묻는 꼴을 굵게(.vq)"""
    h = h.replace('<div class="klead">변형 대비:</div>', '<div class="klead vdup">변형 대비:</div>').replace('<div class="klead">변형 대비</div>', '<div class="klead vdup">변형 대비</div>').replace('<b class="lbl">변형 대비:</b>', '<b class="lbl vdup">변형 대비:</b>')   # 짧은 줄은 머리 '변형 대비'(콜론 없음) + 점 목록으로 나옴 — 그 꼴도
    def one(m):
        body = m.group(2); i = body.find(' → ')
        if i <= 0: return m.group(0)
        pre = body[:i]
        if pre.count('<span') != pre.count('</span>') or '<div' in pre or '<button' in pre or len(re.sub(r'<[^>]+>', '', pre)) > 70: return m.group(0)
        return m.group(1) + '<span class="vq">' + pre + '</span>' + body[i:]
    h = re.sub(r'(<div class="kp">)(.*?)(?=</div>)', one, h, flags=re.S)
    h = re.sub(r'(<li>)((?:(?!<li|<ul|</li>).)*?)(?=</li>)', one, h, flags=re.S)   # 점 목록(ul.klist > li) 꼴의 조각도 묻는 꼴 굵게
    h = re.sub(r'(<b class="lbl vdup">변형 대비:</b> )(.*?)(?=<div class="cites|</li>)', one, h, flags=re.S)
    return h
ANS_REFONLY = re.compile(r'\(?\s*(?:해설|해답|아래|위)?\s*(?:참조|참고)\s*\)?\s*\.?')
def ans_head(q):
    """JB 답 핵심 줄(참고·해설 앞) — (줄 목록, 라벨 뗀 핵심 글)"""
    _, at = split_qa(q); out = []
    for s_ in reflow.reflow(at):
        if re.match(r'^\s*(참고|해설)\s*[:：)]?', s_): break
        out.append(s_)
    return out, re.sub(r'^\s*(?:\[답\]|답)\s*[:：)]?\s*', '', ' '.join(out)).strip()
def first_sent(t):
    """괄호·따옴표 밖 첫 '. '까지(없으면 전체)"""
    for i, ch, d in lecparse._depth_iter(t):
        if d == 0 and ch == '.' and t[i + 1:i + 2] == ' ' and i > 8 and not re.search(r'(?:\bp|\bvs|\be\.g|\bcf|\bFig|\bNo|\bex|\bi\.e)$', t[max(0, i - 4):i]): return t[:i + 1]
    return t
def src_short(q):
    """ux2 F04 출처 한 줄: 'JB 25판 · 2024년 칸 · 처방전과 금연요법 1번' → '2024년 칸 1번'(판 연도는 표시하지 않음 — 전체는 title)"""
    lb_ = next((l_ for l_ in EDLBL.values() if (q['src'] or '').startswith(l_)), '')   # 12-10 다른 쿼터 판(ED_LABEL — '3Q JB 26판')은 판 이름을 남김(4Q 판과 헷갈리지 않게)
    if lb_: return lb_ + ' · ' + src_short({'src': (q['src'] or '')[len(lb_):].lstrip(' ·')})
    s_ = re.sub(r'^\s*JB\s*\d{2}(?:q4)?\s*판\s*·?\s*', '', q['src'] or '').strip()   # 10-25 '23q4판'(PHARM 4Q JB)도
    m = re.match(r'^(\d{4}년 칸)\s*·\s*.*?(\d+번)\s*$', s_)
    return f'{m.group(1)} {m.group(2)}' if m else s_
def _albl(t):   # 비교용 줄 — '참고:'(출처 파일) 줄과 그 이어짐(다음 라벨 전까지)은 판마다 달라 뺌
    out = []; skip = False
    for l_ in (t or '').split('\n'):
        if re.match(r'^\s*참고\s*[:：)]', l_): skip = True; continue
        if skip and re.match(r'^\s*(?:\[답\]|답|해설|정답)\s*[:：)]?', l_): skip = False
        if not skip: out.append(l_)
    return out
def _acore(t): return _nz(re.sub(r'^\s*(?:\[답\]|답)\s*[:：)]?', '', '\n'.join(_albl(t))))
def _ahead(t):   # 답 줄(해설 앞)만 — 답은 다르고 해설은 같은 판(IMPL Q13 2) → 5))도 '이전 답'에 보이게
    L = []
    for l_ in _albl(t):
        if re.match(r'^\s*해설\s*[:：)]?', l_): break
        L.append(l_)
    return _nz(re.sub(r'^\s*(?:\[답\]|답)\s*[:：)]?', '', '\n'.join(L)))
_LKW = re.compile(r'[a-z]{3,}|[가-힣]{2,}|\d+(?:\.\d+)?')
def lk_recall(q, c_):
    """11-27 📖 상자 머리 ⚡ 한 줄 = 이 문항과 낱말이 가장 많이 겹치는 카드 ⚡(QA IMPL4 H4 · OMS2 6 — 한 카드짜리 강의에서 모든 JB 카드가 같은 첫 ⚡) · 문항이 여럿 걸린 카드에서 겹침이 0이면 생략 · 하나뿐이면 첫 줄"""
    R = c_.get('recall') or []
    if not R: return ''
    qw = set(_LKW.findall(lecparse._plain(q.get('text') or '').lower()))
    sc = [(len(qw & set(_LKW.findall(lecparse._plain(x).lower()))), -i, x) for i, x in enumerate(R)]
    b = max(sc)
    if b[0] == 0: return R[0] if len([x for x in c_.get('jb', []) if x in QMAP]) <= 1 else ''
    return b[2]
def prev_answers(q, at):
    """10-25c '다만 이전 답이나 참고할 만한 내용을 아래 추가로' — 앞면(가장 최신 판) 답과 다른 옛 사본의 답 칸(원문 그대로 · 원본 쪽 단추) · 같은 답은 한 번 · 최근 판·최근 해 칸 먼저
    앞면보다 새 사본(문제가 많이 달라 자동 앞면에서 건너뛴 것)은 넣지 않음 — '다른 판본'에만"""
    seen = [(_acore(at), _ahead(at))]; out = []
    for v_ in sorted([v_ for v_ in q.get('other', []) if not _isptr(v_)], key=lambda v_: (v_['ed'], _secy(v_)), reverse=True):
        if (v_['ed'], _secy(v_)) > (q['ed'], _secy(q)): continue
        _, va = split_qa({'id': q['id'], 'text': v_['text']}); c_, h_ = _acore(va), _ahead(va)
        if not c_ or any((_sim(c_, x_, 4000) >= 0.97 and (h_ == y_ or _sim(h_, y_, 4000) >= 0.97)) or (len(c_) >= 20 and c_ in x_) for x_, y_ in seen): continue   # 11-27 옛 답이 새 답 안에 통째로 있으면(새 판 = 옛 답 + 해설 한 줄 — QA GERI4 83 SYS L01) 이전 답 아님
        seen.append((c_, h_)); out.append((v_, va))
    if not out: return '', set()
    sl = lambda v_: f'{v_["sec"]}년 칸' if re.fullmatch(r'20[0-9][0-9]', str(v_['sec'])) else str(v_['sec'])
    pb = lambda v_: ''.join(f'<button class="btn sm" data-jb="{v_["ed"]}-{p_}">JB 원본 {p_}쪽</button>' for p_ in range(v_['pg'], max(v_['pg'], v_.get('pg2') or v_['pg']) + 1))   # 11-10 라벨 통일 — 같은 동작(JB 원본 쪽 창) = 같은 이름 'JB 원본 n쪽'(앞면 단추·📜 이전 답·다른 판본)
    body = ''.join(f'<div class="pv"><div class="pvh noann">{esc(edl(v_["ed"]))} · {esc(sl(v_))} {esc(v_["num"])}번 {pb(v_)}</div><div class="lines">{reflow.render(va)}</div></div>' for v_, va in out)
    return f'<details class="ab pans"><summary class="noann">📜 이전 답 <small>{len(out)}건 · 위 답이 가장 최신 판 — 이전 판·이전 해 답은 참고</small></summary>{body}</details>', {id(v_) for v_, _ in out}
def _lblfix(h):   # 12-05 검수 보고: annot 'M: 앞 p.N:'·'M: 뒤 p.N:' 라벨이 쪽 번호가 칩으로 빠져 '앞:'·'뒤:'만 남던 것 → '앞 쪽:'·'뒤 쪽:'(4Q)
    if _QS0.frozen(_QS0.quarter_of(SID)): return h
    return h.replace('<b class="lbl">앞:</b>', '<b class="lbl">앞 쪽:</b>').replace('<b class="lbl">뒤:</b>', '<b class="lbl">뒤 쪽:</b>')
def qcard(q, idx):
    qt, at = split_qa(q); n = len(q['yrs']); pans_h, pans_k = prev_answers(q, at)
    figq = ''.join(f'<img class="fig" loading="lazy" src="{IMG["crop"][k]}" alt="JB 그림">' for k in q['crops'].get('q', []))
    figa = ''.join(f'<img class="fig" loading="lazy" src="{IMG["crop"][k]}" alt="JB 그림(답)">' for k in q['crops'].get('a', []))
    lecchip = ''
    if q['id'] in Q2CARD:
        k, j = Q2CARD[q['id']]; lecchip = f'<button class="chip lec" data-golec="{k}:{j}">{esc(lname(k))} 정리본 →</button>'   # ux4 B3-6 문항 머리 12px 메타의 과목색 글자 링크(크롬 이모지 없음)
    # 출처·연도 근거(ux2 F04) — 카드 앞면은 [연도 배지][짤/탈][교수][📖] + 문제만. 출처 줄·연도 표기 근거·관련 문항은 답 절 끝 details '출처·연도 근거'로 보임
    # (DOM 자리는 문제 바로 뒤 그대로 — 글자 순서가 같아 형광펜 위치 불변. 화면 순서만 CSS order로 답 뒤). 판 연도는 표시하지 않음(CLAUDE.md) — 전체 출처는 title
    _jt = q['jbtag'] or ''
    if _jt and not _QS0.frozen(_QS0.quarter_of(SID)):   # 12-05 GERI4 R01 '(24-21, 이 전)' — 괄호가 줄 끝에서 끊긴 것: 문제 글에 붙여 쓴 꼴('이전)')이 따로 있으면 붙임
        _nz = re.sub(r'\s+', '', q['text'])
        _jt = re.sub(r'([가-힣]) ([가-힣]+\))', lambda m_: (m_.group(1) + m_.group(2)) if (m_.group(1) + m_.group(2)) in _nz else m_.group(0), _jt)
    prov = [f'출처: {esc(src_short(q))}' if q['src'] else '', f'JB 괄호 {esc(_jt)}' if q['jbtag'] else 'JB 괄호 없음']
    if q['tal']: prov.append('JB 표기 (탈)')
    if q.get('lab24'): prov.append(f'JB 표기(2023년 시험): {esc(q["lab24"])}')
    sub = []
    if q.get('xtra'): sub.append(f'<span class="chip cmp">괄호에 없던 {"·".join(YR(y) for y in q["xtra"])}년 추가</span>')
    if q.get('pick'): sub.append(f'<span class="chip pk">⭐ {esc(q["pick"])}</span>')
    # 정답 보기(ux2 F01): 답이 보기 번호뿐이면 문제의 그 보기 줄에 data-ans(ok | 부정 발문이면 wrong) — 답을 펼쳤을 때만 강조(CSS) · 답 칸 .ans0 아래 '정답 보기 …' 한 줄(원문 부분 문자열·noann)
    head_, core_ = ans_head(q); pk = pick_choices(q, head_); at_h = reflow.render(at, ans=True) if at.strip() else ''
    qh = reflow.render(qt, True, choices=True)
    pick_ln = ''
    if pk and pk[1]:
        lab, lines = pk; dv = 'wrong' if lab == '틀린 보기' else 'ok'
        for x in lines: qh = re.sub(r'(<div class="ln li[^"]*")(>' + re.escape(esc(x)) + '</div>)', r'\1 data-ans="' + dv + r'"\2', qh, count=1)
        pick_ln = ''   # 10-05 사용자 'jb 미리보기 및 jb 답안에 정답 보기 3) … 정답보기는 없애도 될 것 같아' — 답 칸의 '정답 보기 …' 줄은 없앰(문제 보기 줄 강조 data-ans는 그대로)
    h = [f'<article data-aid="{aid(q["id"])}" class="qc {heat(n)} t{q["tier"]}" id="c-{q["id"]}" data-id="{q["id"]}" data-tier="{q["tier"]}" data-prof="{esc(prof_main(q))}" data-lprof="{esc((q.get("prof") or "").split("(")[0].strip())}" data-profs="{esc('|'.join(dict.fromkeys(p_ for _, p_ in yp_of(q) if p_)))}" data-yp="{esc(' '.join(f'{y % 100:02d}:{p_}' for y, p_ in yp_of(q) if p_))}" data-lec="{q["lk"]}" data-n="{n}" data-y0="{q["yrs"][0] if n else 0}" data-yrs="{" ".join("%02d" % y for y in q["yrs"])}" data-st="{st_kind(q)}" data-v="{q["v"]}" data-fmt="{FMTC.get(trend.fmt_of(q), '')}" data-idx="{idx}"{' data-unrec="1"' if UNREC.match(qt.strip()) else ''}>',
         f'<div class="qhead">{yr_badge(q)}{st_chip(q)}{prof_chip(q)}{'<span class="chip unrec noann" title="JB에 문제가 복원되지 않음 — 안 푼 것·한 장씩 회차에서 뺌">미복원</span>' if UNREC.match(qt.strip()) else ''}{f'<span class="chip tier" title="{esc(TIERS.get(q["tier"], ""))}">참고 · {esc(cut_bal(TIERS.get(q["tier"], ""), 22))}</span>' if q["tier"] != "A" else ""}{lecchip}{vchip(q["v"])}</div>',
         f'<div class="qtext">{qh}</div>{figq}']
    _figprev = bool(figq) and bool(q.get('fronted')) and not q.get('qsame') and any(v_.get('prev') for v_ in q.get('other', []))   # 10-25c 앞면 = 최신 판인데 문제 꼴이 바뀜 → 옛 꼴(그림을 주던 문제)의 그림은 '이전 출제 꼴' 상자 안(OMS1 Q35)
    if _figprev:   # 12-08 ESTH4 P05: 앞면(26판) 문제의 사진(조각이 앞면과 같은 판)은 앞면에 그대로 — 옛 판 쪽 조각만 '이전 출제 꼴'로
        _fk = q['crops'].get('q', []); _cur = [k for k in _fk if JBC_ED.get(k) == str(q.get('ed'))]; _img = lambda ks: ''.join(f'<img class="fig" loading="lazy" src="{IMG["crop"][k]}" alt="JB 그림">' for k in ks)
        h[-1] = h[-1][:len(h[-1]) - len(figq)] + _img(_cur); figq = _img([k for k in _fk if k not in _cur]); _figprev = bool(figq)
        if not _figprev: figq = _img(_cur)
    for v_ in [v_ for v_ in q.get('other', []) if v_.get('prev')]:   # 10-25 공통-3 '이전 출제 꼴' — 앞면이 가장 최근 판이면 옛 앞면의 문제·보기를 바로 아래(펼친 채) · 답은 '다른 판본'에
        pq_, _ = split_qa({'id': q['id'], 'text': v_['text']}); _pl = v_.get('src') or f'{edl(v_["ed"])} · {v_["sec"]}{"년 칸" if re.fullmatch(r"20[0-9][0-9]", str(v_["sec"])) else ""} {v_["num"]}번'
        _pa = '답은 아래 ‘📜 이전 답’에' if id(v_) in pans_k else '답은 위 JB 답안과 같음' if _sim(_acore(split_qa({'id': q['id'], 'text': v_['text']})[1]), _acore(at), 4000) >= 0.97 and _ahead(split_qa({'id': q['id'], 'text': v_['text']})[1]) == _ahead(at) else '답은 ‘다른 판본’에'
        h.append(f'<div class="qprev"><div class="qph noann">이전 출제 꼴 · {esc(_pl)} <small>{_pa}</small></div><div class="lines">{reflow.render(pq_, True, choices=True)}</div>{figq if _figprev else ""}</div>'); _figprev = False
    if q.get('jbc') == 'absent' and not figq: h.append('<div class="small">🖼 그림 문항 — 문제의 사진·그림은 JB에 실려 있지 않습니다(문제 글만 복원됨).</div>')   # jb_crops.json nofig (tools/jbfig.py 검수)
    elif q.get('jbc') == 'crop' and q['fig'] and not figq and figa: h.append('<div class="small">🖼 그림 문항 — JB의 그림은 답 쪽에 실려 있어(답이 함께 보임) ‘답·해설’ 안에 붙였습니다.</div>')
    elif q['fig'] and not figq and q.get('jbc') != 'text': h.append('<div class="small">🖼 그림 문항 — 그림은 ‘JB 원본’ 버튼에서 쪽 전체로 확인(원본 쪽에는 답도 함께 보임).</div>')
    sd = [f'<div class="qsub"><span class="prov noann" title="{esc(q["src"] or "")}">{" · ".join(x for x in prov if x)}</span>{"".join(sub)}</div>']
    if q['yrsnote']: sd.append(f'<div class="note">연도 표기 근거: {esc(q["yrsnote"])}</div>')
    _rl = RELS.get(q['id'], []) + [x_ for x_ in REVREL.get(q['id'], []) if x_ not in RELS.get(q['id'], [])]   # 10-25 공통-2 관련 문항 양방향(적은 쪽 + 가리킨 쪽)
    for r in (QMAP[x_] for x_ in _rl): sd.append(f'<div class="note">{"같은 해의 관련 문항(별개 카드)" if set(r["yrs"]) & set(q["yrs"]) and r["yrs"][:1] == q["yrs"][:1] else "다른 해의 관련 문항(별개 출제)"}: {go(r["id"], ("·".join(YR(y) for y in r["yrs"]) + "년 · " if r["yrs"] else "") + esc(cut_bal(r["short"], 78)))}</div>')   # 10-25 같은 해끼리(CONS Q57·Q63·Q64)는 '같은 해'
    for p_ in ([PAIRS[q['id']]] if q['id'] in PAIRS else []) + [x_ for x_ in REVPAIR.get(q['id'], []) if x_ != PAIRS.get(q['id'])]: sd.append(f'<div class="note">같은 내용이 JB의 다른 연도 칸에도 실려 있음: {go(p_, esc(QMAP[p_]["src"]))}</div>')
    h.append(f'<details class="srcd"><summary class="noann">출처·연도 근거</summary>{"".join(sd)}</details>')
    jbb = ''.join(f'<button class="btn sm" data-jb="{q["ed"]}-{p}">JB 원본 {p}쪽</button>' for p in range(q['pg'], q['pg2'] + 1))
    deep = bool(q['A'] or q['M'] or q['N'] or q['other'] or 'class="exw' in at_h or q['tier'] == 'C')
    h.append(f'<div class="acts"><button class="btn pri" data-tog="1">답 보기</button>{"<button class=\"btn deepb noann\" data-deep=\"1\"><span class=\"d1\">해설 더 ▾ <small>대조·해설 전체</small></span><span class=\"d2\">해설 접기 ▴</span></button>" if deep else ""}<button class="btn mk ok" data-mk="ok">✓ 맞음</button><button class="btn mk ng" data-mk="ng">✗ 틀림</button><button class="btn mk bm" data-mk="bm">★</button>{jbb}</div>')
    ansh = reflow.render(at, ans=True) if at.strip() else "<div class=ln>(JB에 답 표기가 따로 없음 — 위 원문 참조)</div>"
    if pick_ln:
        ansh, n_ = re.subn(r'(<div class="ln lab lab-a ans0">.*?</div>)', lambda m_: m_.group(1) + pick_ln, ansh, count=1)
        if not n_: ansh = pick_ln + ansh
    exbtn = '<button class="btn sm exmore noann" data-exmore="1">해설 전체 보기 ▾</button>' if 'class="exw clamp"' in ansh else ''
    # 답 두 단계(ux2 F02): 1단계(.open) = JB 답 핵심(.ans0·정답 보기) + 대조 첫 항목의 '정답 …' 한 줄 + 📖 ⚡ 첫 줄 · 2단계(.open.deep) = 해설 전체·대조·주변부·다른 판본
    # 답 핵심이 비었거나 '해설 참조'뿐이면(excore) 1단계에도 해설(접힌 채)을 보임. 대조·주변부는 details(머리 = noann summary, 원래 h5는 글자 보존용으로 숨김)
    excore = not core_ or bool(ANS_REFONLY.fullmatch(core_))
    a = ['<div class="ans">', f'<section class="ab jbans{" excore" if excore else ""}"><h5>JB 답안 <small>글자는 원문 그대로 · 줄바꿈만 정리</small></h5><div class="lines">{ansh}</div>{exbtn}{figa}</section>', pans_h]
    if q.get('K'):   # 10-05 사용자 'jb 문제들만 봐도 진짜 이해하고 암기할 수 있게' — annot 'K:' = 🎯 요점(왜 이 답인지·외울 축 — 강의자료 근거) · 1단계(답·해설)부터 보임
        a.append('<section class="ab key1"><h5 class="noann">🎯 요점 <small>왜 이 답인지 · 핵심 정리</small></h5>' + bul_ul([y for x in q['K'] for y in aitem_lis(x, 'M')]) + '</section>')
    a1 = ''
    if q['A'] and not q.get('auto'):
        pl = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', CITE_BTN.sub('', q['A'][0])))).strip()
        if pl.startswith('정답'):
            _t = lecparse._plain(pl[2:].strip()); _m = re.match(r'^요지\s*[—–\-:：]\s*', _t)   # 11-27 '정답 요지 — "3)" / 선지 3) "…"'(QA PHARM4 R-3) → '요지 —' 떼고 첫 조각만 · 첫 조각이 보기 번호뿐이면 '선지' 조각
            if _m:
                _ch = [x_.strip() for x_ in re.split(r'\s/\s', _t[_m.end():]) if x_.strip()]
                _t = _ch[0] if _ch else ''
                if len(_ch) > 1 and re.fullmatch(r'["“]?\(?\d{1,2}[).]?["”]?', _t) and _ch[1].startswith('선지'): _t = _ch[1][2:].strip()
            if _t: a1 = f'<div class="a1k noann"><b>정답</b> {esc(first_sent(_t))}</div>'   # 10-05 annot {r:} 표기가 정답 요지 줄에 그대로 보이던 것
    if a1: a.append(f'<div class="a1 noann">{a1}</div>')
    if q['A']:
        hd_ = f'🔎 강의자료 대조 <small>{VNAME[q["v"]]}</small>'
        lis_ = bul_ul([z for x in q['A'] for z in ([('auto', auto_item(*x))] if q.get('auto') else aitem_lis(x, 'A'))])   # 12-10 글머리는 나란한 항목에만(bul_ul)
        a.append(f'<details class="ab chk v-{q["v"]}"><summary class="noann">{hd_}</summary><h5>{hd_}</h5>{lis_}{"".join(f"<div class='note{" yr" if re.match(r'^\s*연도', html.unescape(re.sub(r'<[^>]+>', '', x))) else ""}'>{note_html(x)}</div>" for x in q["N"])}</details>')
    elif q['tier'] == 'C':
        same = f' 같은 문제의 다른 수록본은 {go(q["same"], esc(QMAP[q["same"]]["short"]))}에서 강의자료와 대조했습니다.' if q.get('same') else ''
        a.append(f'<section class="ab chk v-na"><h5>🔎 강의자료 대조</h5><div class="small">받은 25·26년도 강의자료에는 이 교수님 파트에 대응하는 강의가 없어 대조하지 않았습니다(JB 원문만 수록).{same}</div></section>')
    if q['M']:
        hd_ = '🧭 주변부 확장 <small>변형 출제 대비 — 이렇게 바꿔 낼 수 있다</small>'
        a.append(f'<details class="ab more" open><summary class="noann">{hd_}</summary><h5>{hd_}</h5>{mgroups(q["M"])}</details>')   # 12-15 사용자 '해설 펼치기 했을때 주변부 확장까지 함께' — 1단계부터 보이고 펼친 채(shell: .qc.open:not(.deep)에서 숨기지 않음)
    if q['id'] in Q2CARD:
        k, j = Q2CARD[q['id']]; c_ = [L_ for L_ in LEC if L_['k'] == k][0]['cards'][j]
        keys_ = [v for t, v in c_['body'] if t == 'K']; key_ = keys_[0] if keys_ else ''   # 10-23 QA — 카드의 🔑 줄이 둘 이상(26 줄 '= 26:' 등)이면 📖 상자에도 다
        _r1 = lk_recall(q, c_)
        m1_ = (' <span class="lkm">⚡ ' + lecparse.inline(_r1, ctx) + '</span>') if _r1 else ''
        rec_ = ''.join(top_li(lecparse.render_recall(x, ctx)) for x in c_['recall'])   # 10-08 📖 카드 ⚡도 같은 줄 조각 = .mg 묶음(줄간격 층)
        a.append(f'<details class="ab lk"><summary><span class="lkt">📖 «{esc(c_["ko"])}»</span>{m1_}<button class="chip lec" data-golec="{k}:{j}">{esc(lname(k))} 정리본 →</button></summary><div class="lkey"><div class="ct">🔑 핵심 <small>{esc(lname(k))}</small></div>{''.join(lecparse.render_keybox(x_, ctx) for x_ in keys_) if keys_ else lecparse.inline(c_["gist"], ctx)}</div>{("<div class=\"lkey lmem\"><div class=\"ct\">⚡ 암기</div><ul class=\"lrec\">" + rec_ + "</ul></div>") if rec_ else ""}</details>')
    a.append('<div class="acts acts2 noann"><button class="btn sm mk ok" data-mk="ok">✓ 맞음</button><button class="btn sm mk ng" data-mk="ng">✗ 틀림</button><button class="btn sm mk bm" data-mk="bm">★</button><button class="btn sm" data-fold="1">답 접기 ▲</button></div>')
    if q['other']:
        o = ''.join(f'<div class="oh">{esc(edl(v["ed"]))} · {esc(v["sec"])}{"년 칸" if re.fullmatch(r"20[0-9][0-9]", str(v["sec"])) else ""} {esc(v["num"])}번 <button class="btn sm" data-jb="{v["ed"]}-{v["pg"]}">JB 원본 {v["pg"]}쪽</button></div><div class="lines box0">{reflow.render(v["text"], True)}</div>' for v in q['other'])
        a.append(f'<details class="oth"><summary>다른 연도 칸·다른 판본에 실린 같은 문제 {len(q["other"])}건 (원문 그대로)</summary>{o}</details>')
    a.append('</div>'); h.append(''.join(a)); h.append('</article>')
    return ''.join(h)

# ---- 주석(A/M/N) 안의 인용 쪽도 이미지 대상에 포함
for q in Q:
    for x in [y if isinstance(y, str) else y[2] for y in q['A']] + q['M'] + q['N'] + list(q.get('K') or []):   # 12-15 K(요점)만 인용한 쪽도 그림 대상(KX 핵심 정리 줄 — verify '그림 파일 목록에 없음')
        for m in re.finditer(r'data-k="([A-Z0-9]+)" data-p="(\d+)"', x): ctx['cited'].add((m.group(1), int(m.group(2))))

def bullet(kind, text):
    tested = '{jb:' in text
    cls = 'li' + (' tested' if tested else '') + (' near' if kind == 'n' else '')
    tag = '<span class="ntag">주변</span>' if (kind == 'n' and not tested) else ''
    if ' :: ' in text:
        lead, rest = text.split(' :: ', 1)
        tags = ''.join(re.findall(r'\{jb:[^}]+\}', rest)); rest = re.sub(r'\s*\{jb:[^}]+\}', '', rest)
        items = ''.join(f'<li>{lecparse.inline(x.strip(), ctx)}</li>' for x in lecparse._rebalance(lecparse.split_top(rest, ' / ')) if x.strip())
        return f'<div class="{cls}">{tag}<div class="lead">{lecparse.inline(lead + " " + tags, ctx)}</div><ol class="sub">{items}</ol></div>'
    return f'<div class="{cls}">{tag}{lecparse.inline(text, ctx)}</div>'
# ---- 11-10 그림 파일 방식(W3 — SPEC '그림 파일') · tools/quarters.json 그 분기 "img": "files"(4Q)일 때만 — 키가 없는 분기(3Q)는 IMGFILES = False라 아래 'if IMGFILES' 가지가 하나도 돌지 않음(출력 그대로)
#   강의 쪽 = <docs>/packs/img/<SID>/<키>-<쪽>.<h8>.webp(화질·폭·method는 묶음 방식 webp64와 같은 값) · JB 원본 쪽 = jb<판>-<쪽>.<h8>.jpg(assemble이 준 JPEG 바이트 그대로) · h8 = 파일 바이트 md5 앞 8자
#   팩 imgf = {'lec': {키: h8}, 'jb': {키: h8}} · tools/<sid>/img_lock.json = {'enc', 'lec': {키: [원본 md5, h8, 원본 폭, 높이]}, 'jb': {키: [원본 md5|꼴, h8]}} — 원본이 같으면 지난 파일을 그대로(다시 인코딩하지 않음)
#   원본(work/<SID>/lec·work/jb)이 없는 곳에서 다시 빌드 = 지난 목록(imgf)·파일 그대로(J.prev_imgf·img_bytes · assemble은 J.prev_jb_pages) · 목록에서 빠진 파일은 한 세대 남겼다가 다음 빌드 때 지움(옛 팩을 든 기기 404 방지)
IMGFILES = J.img_mode(SID) == 'files'
_QQ4 = IMGFILES   # 11-22 4Q 과목(그림 파일 방식 = 4Q) — 범례에 '(26에서 빠짐)' 없음(RULES 14 — 25 전용은 📜 ⭐ 줄만)
_md5 = lambda b_: _hl.md5(b_).hexdigest()
ILOCK_P = os.path.join(DIR, 'img_lock.json'); ILOCK = {'enc': '', 'lec': {}, 'jb': {}}; PIMGF = PIMGF_OUT = {'lec': {}, 'jb': {}}
if IMGFILES:
    if os.path.exists(ILOCK_P):
        _il = json.load(open(ILOCK_P, encoding='utf-8')); ILOCK = {'enc': _il.get('enc') or '', 'lec': _il.get('lec') or {}, 'jb': _il.get('jb') or {}}
    PIMGF_OUT = J.prev_imgf(SID, J.docs_of(SID))   # 이 출력 자리의 지난 목록 — 새 팩을 쓰기 전에 읽어 둠(한 세대 남길 파일)
    PIMGF = J.prev_imgf(SID)                       # 지난 목록(출력 자리 팩 → 없으면 배포 자리 팩) — 원본·잠금이 없을 때 쓸 파일
_DIMS = {}; _PREVI = []
def img_dims(key):
    """ux2 D10 강의 쪽 이미지의 표시 크기(폭 740 기준 높이) — 원본 쪽 이미지 머리만 읽음, 없으면 지금 docs/의 이미지"""
    if key in _DIMS: return _DIMS[key]
    k_, p_ = key.rsplit('-', 1); f = S.lec_img_path(k_, int(p_)); wh = None
    try:
        if f and os.path.exists(f): wh = Image.open(f).size
        elif IMGFILES:   # 11-10 그림 파일 방식 — 원본이 없으면 잠금에 적어 둔 원본 크기(원본이 있는 곳과 같은 HTML) → 없으면 지난 파일 머리
            e_ = ILOCK['lec'].get(key) or []
            if len(e_) >= 4 and e_[2] and e_[3]: wh = (e_[2], e_[3])
            else:
                fp_ = J.prev_img_path(SID, 'lec', key, e_[1] if len(e_) > 1 else None) or J.prev_img_path(SID, 'lec', key)
                if fp_: wh = Image.open(fp_).size
        else:
            if not _PREVI: _PREVI.append(J.prev_images(SID))
            v = _PREVI[0].get(key)
            if v: wh = Image.open(io.BytesIO(base64.b64decode(v.split(',', 1)[1]))).size
    except Exception: wh = None
    _DIMS[key] = (740, round(wh[1] * 740 / wh[0])) if wh and wh[0] else None
    return _DIMS[key]
GBPG = {}   # S3 (KEY, 쪽) → 'KEY:예상 번호' — 그 쪽 그림으로 낸 그림빵 예상(활성)이 있으면 학습 카드 그림 설명 줄에 '🖼 그림빵' 단추(그림빵 탭 그 문제로)
for _i, _p in enumerate(PRED):
    if '그림빵' in (_p.get('t') or '') and (_p.get('m') or '그림 보고' in (_p.get('t') or '')) and _p.get('f') and (_p.get('x') or '').strip() != '1' and not _p.get('fn'):   # 10-20 '그림 보고 답하기'(그림을 주고 술식·구조·질환을 묻는 그림빵 — 가릴 라벨이 없어도 됨)
        _m = re.match(r'\s*([A-Z0-9]+):(\d+)', _p.get('f') or '')
        if _m: GBPG.setdefault((_m.group(1), int(_m.group(2))), f"{_p['k']}:{_i}")
def figgrid(kk, fl, gb=True):
    """카드 그림 — ux2 D10: 1장 .one(넓게)·2장 .two(반씩)·3장↑ 격자 · img에 width·height(자리 미리 잡기)·lazy · data-n(그림 숨김 칩 '🖼 n')"""
    out = []
    for p, cap, fk in fl:
        k2 = fk or kk; ctx['cited'].add((k2, p)); ctx['figs'].add((k2, p)); lab_ = getattr(S, 'PAGE_LABEL', {}).get(k2, 'p.')
        nm = (' <i>' + esc(LECNAME.get(k2, k2).split('(')[-1].rstrip(')')) + '</i>') if fk else ''
        wh = img_dims(f'{k2}-{p}'); wa = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
        out.append(f'<figure data-fig="{k2}-{p}"><img data-img="{k2}-{p}" alt=""{wa} loading="lazy" decoding="async"><figcaption><b>{lab_}{p}</b>{nm}{(" · " + esc(cap)) if cap else ""}{f'<button type="button" class="gbgo noann" data-gbgo="{GBPG[(k2, p)]}" title="이 그림의 그림빵(번호 가림막)으로 — ↩ 알약으로 돌아옴">🖼 그림빵</button>' if gb and (k2, p) in GBPG else ""}</figcaption></figure>')
    n = len(out); cl = ' one' if n == 1 else (' two' if n == 2 else '')
    return f'<button class="figchip noann" data-figopen="1" data-n="{n}" aria-label="그림 {n}장 보기"></button><div class="figs noann{cl}" data-n="{n}">' + ''.join(out) + '</div>'
_FIGONLY0 = set(getattr(S, 'FIG_ONLY_LECS', ())); _NOIMG0 = {(k_, int(p_)) for k_, ps_ in getattr(S, 'NOIMG_PAGES', {}).items() for p_ in ps_}
def rest_figs(k, c, L):
    """12-05 사용자 '정리본에서 모든 강의본 사진이 각각 해당하는 카드마다 표시되어 있어야 하는데 누락된 경우 많고': 카드 쪽 범위 가운데 F:로 들지 않은 쪽을
    카드 끝에 작은 그림 줄(.figs.rest — 누르면 크게)로 자동으로 넣음. 보관 분기(3Q)·교과서 강의(FIG_ONLY_LECS)·별도 파일 강의(ALT_KEY)·개인 연락처 쪽(NOIMG_PAGES)·쪽 그림이 없는 쪽은 뺌"""
    if _QS0.frozen(_QS0.quarter_of(SID)) or k in _FIGONLY0 or k in getattr(S, 'ALT_KEY', {}): return ''
    np_ = int(L.get('pages') or 0); shown = {p_ for p_, fk_ in c['figs'] if not fk_ or fk_ == k}; fl = []   # 그 카드가 F:로 든 쪽만 뺌(12-05 검수 HINS: 같은 쪽을 나눠 쓰는 카드에 그림이 한 장도 안 나오던 것 — 카드마다 제 쪽 그림이 있어야 함)   # 이 강의의 어느 카드든 F:로 든 쪽은 뺌(겹치는 쪽 범위에서 같은 그림이 두 카드에 보이지 않게)
    for sg in re.split(r'[,·]', c.get('rng') or ''):
        m = re.fullmatch(r'\s*(\d+)(?:\s*[-–~]\s*(\d+))?\s*', sg)
        if not m: continue
        a_, b_ = int(m.group(1)), int(m.group(2) or m.group(1))
        if a_ < 1 or b_ > np_ or b_ - a_ > 40: continue
        for p_ in range(a_, b_ + 1):
            if p_ in shown or (k, p_) in _NOIMG0 or not img_dims(f'{k}-{p_}'): continue
            shown.add(p_); fl.append((p_, '', None))
    if not fl or len(fl) > 16 or re.search(r'범위|자리 표시|기출 참고', c.get('tag') or ''): return ''   # 안내 카드(교과서 범위 40쪽 등)·너무 많은 쪽은 넣지 않음(쪽 칩으로 봄)
    g = figgrid(k, fl, gb=False).replace('<div class="figs noann', '<div class="figs rest noann', 1)
    return f'<div class="figrest noann"><div class="frh">이 카드의 다른 {"쪽" if "교과서" in str(L.get("yr") or "") else "슬라이드"} <b>{len(fl)}</b>장 <small>누르면 크게</small></div>{g}</div>'
def yl(yrs, full=False):
    """연도 라벨: 5개 초과면 앞 4개 + 나머지 수"""
    ys = ['%02d' % y for y in yrs]
    if full or len(ys) <= 5: return '·'.join(ys)
    return '·'.join(ys[:4]) + f' +{len(ys) - 4}'
KLAB = {'예고': '수업 예고', '예상': '학습부 예상'}   # 11-27 kind= 문항(출제 아님 — 연도 없음) 칩 글자: '연도 미상'·내부 id 대신(QA IMPL4 H2·H3 · CONS4 QA21)
def nolab(kind=None): return KLAB.get(kind or '', '연도 미상')
def ylab(yrs, kind=None):
    """연도 표기 통일(U24): '24·23·21 (3회)' — 4개 초과는 앞 4개 + '+n'"""
    if not yrs: return nolab(kind)   # 10-03 허브 점검: 연도 없는 문항 칩이 빈 버튼이던 것
    ys = ['%02d' % y for y in yrs]
    return ('·'.join(ys[:4]) + (f' +{len(ys) - 4}' if len(ys) > 4 else '')) + (f' ({len(ys)}회)' if len(ys) >= 2 else '')
def hlab(ids, yrs):
    """카드 머리·정리표 행 기출 칩 글자 — 문항이 둘 이상이면 문항 수를 앞에(10-04 사용자 '다수 문제 있는 경우엔 관련 출제문제 갯수를 써놓든 해서 … 클릭하지 않더라도 알 수 있게끔')"""
    _kd = [i for i in ids if i in QMAP and QMAP[i].get('kind')]   # 11-27 kind= 문항(수업 예고 등)은 '기출 n문항'에 세지 않음(QA IMPL4 H3)
    if _kd and len(_kd) == len(ids): return nolab(QMAP[_kd[0]]['kind'])
    if _kd: ids = [i for i in ids if i not in _kd]
    if len(ids) < 2: return '기출 ' + ylab(yrs)
    ys = ['%02d' % y for y in yrs]
    return f'기출 <b class="hqn">{len(ids)}문항</b> · ' + (('·'.join(ys[:4]) + (f' +{len(ys) - 4}' if len(ys) > 4 else '')) if ys else '연도 미상')
def ychips(ids):
    return ''.join(f'<button class="jbchip{" rep" if len(QMAP[i]["yrs"]) >= 2 else ""}" data-go="{i}" title="{("·".join(YR(y) for y in QMAP[i]["yrs"]) + "년") if QMAP[i]["yrs"] else nolab(QMAP[i].get("kind"))}">{ylab(QMAP[i]["yrs"], QMAP[i].get("kind"))}</button>' for i in ids if i in QMAP)
GENERIC_Q = re.compile(r'^(?:다음|중|옳은|옳지|않은|틀린|바른|것|것을|것은|고르시오|고르세요|적기|적으시오|쓰시오|설명하시오|서술하시오|설명|T/?F|문제|[\s.,?!·()~0-9])*$')
def q_gist(t):
    """ux2 D11 문제 요지 — (탈)·(짤)·(복원 원문)·(24,23,22)·'지문을 읽고 물음에 답하시오.'를 위치와 상관없이 떼고 60자 어절 경계로 · 일반 발문만 남으면 ''"""
    t = lecparse._plain(t or '')
    t = re.sub(r'\((?:탈|짤|복원 원문)[^)]*\)', ' ', t)
    t = re.sub(r'\(\s*\d{2}(?:\s*[,·~]\s*\d{0,2})*(?:\s*,\s*[탈짤])?\s*\)?', ' ', t)
    t = t.replace('지문을 읽고 물음에 답하시오.', ' ')
    t = re.sub(r'\s+', ' ', t).strip(' ,·')
    if GENERIC_Q.match(t): return ''
    if len(t) > 60: t = (t[:60].rsplit(' ', 1)[0] if ' ' in t[:60] else t[:60]).rstrip(' ,·(') + '…'
    return t
YRPAR = re.compile(r'\s*\(\s*\d{2}\s*[’′\']?(?:\s*[,·~]\s*\d{2}\s*[’′\']?)*(?:\s*[,·]\s*[탈짤])?\s*[,·]?\s*\)')
def short_clean(t):
    """문항 요약의 JB 괄호 연도 '(21,22,24)'·'(20’, 19’)'·'(24, 탈)' 떼기(어디에 있든) — 연도는 칩에 있음 · 끝의 옛 형식 괄호도"""
    t2 = YRPAR.sub('', t)
    t2 = re.sub(r'\s*\([^()]*\b\d{2}\b[^()]*\)\s*\.?\s*$', '', t2).strip()
    t2 = YRCUT.sub('', t2).strip()   # 4차 최종: 78자 자르기에 걸려 닫히지 않은 끝 괄호 연도 '(24,23' · '(2' · '(' 떼기
    return t2 or t
YRCUT = re.compile(r'\s*\(\s*(?:\d{1,2}\s*[’′\']?(?:\s*[,·~]\s*(?:\d{1,2}\s*[’′\']?|[탈짤])?)*)?\s*$')
def short_top(q):
    """4차 최종: 과목 홈 '2회 이상 출제' 줄 — 첫 줄 전체에서 괄호 연도를 먼저 떼고 78자(넘치면 …)"""
    t = short_clean(q.get('stem') or q['short']); cut = len(t) > 78
    if cut: t = t[:77].rstrip()
    i = t.rfind('(')
    if i > t.rfind(')') and len(t[:i].rstrip()) >= 12: t, cut = t[:i].rstrip(), False   # 닫히지 않은 괄호(잘림·다음 줄로 이어짐) 앞에서 끊기
    return t + ('…' if cut else '')
SUMQ_STEM = re.compile(r'다음\s*(?:설명|글|그림|표|증례)')
def sum_q(q):
    """ux2 E10 한눈표 문제 칸: 발문(번호·JB 괄호 연도 뗌) + 발문이 '다음 설명·글·그림·표·증례'이거나 목록 줄이 1개뿐이면 본문 줄을 160자까지(넘치면 '…▸'로 그 자리 펼침)"""
    qt, _ = split_qa(q); L = reflow.reflow(qt, True)
    if not L: return esc(q['short']), ''
    stem = short_clean(re.sub(r'^\s*\d{1,3}(-\d)?\s?[.)]?\s*', '', L[0]).strip()) or q['short']
    body = [x for x in L[1:] if x.strip()]
    nl = sum(1 for x in body if reflow.LISTM.match(x))
    if not body or not (SUMQ_STEM.search(stem) or nl == 1): return esc(stem[:120] + ('…' if len(stem) > 120 else '')), ''
    bt = YRPAR.sub('', ' '.join(body)).strip()
    if len(bt) <= 160: return esc(stem), f'<div class="qbody">{esc(bt)}</div>'
    cut = bt[:160].rsplit(' ', 1)[0] if ' ' in bt[:160] else bt[:160]
    return esc(stem), f'<div class="qbody">{esc(cut)}<span class="qrest">{esc(bt[len(cut):])}</span><button class="qmore noann" data-qmore="1" aria-label="본문 더 보기"></button></div>'
def hcell(c):
    """10-09 표 열 머리가 필기 열('필기 풀이'·'(p.3 필기)'·'요점(필기)')이면 머리 앞 ✍ — 그 열 칸은 머리 하나로(칸마다 붙이지 않음)"""
    if '{n:' not in c and not lecparse.SRCN.search(c) and re.search(r'(?:^|[\s(])(?:\d{2}\s)?필기', c): return '{n:' + c + '}'
    return c
def ncols(hd):   # 10-09 필기 열(머리 ✍) 번호 — 그 열 칸 안의 '(26 필기 p.N)' 꼬리·{n:}엔 ✍를 또 붙이지 않음(td.ncol)
    return {j for j, c in enumerate(hd) if j and (hcell(c) != c or '{n:' in c or lecparse.SRCN.search(c))}
def mini_table(rows, cls='mini'):
    head = ''.join(f'<th>{lecparse.inline(re.sub(r"^(\s*)★(?=\s*시험)", r"\1⭐", hcell(c)), ctx)}</th>' for c in rows[0]); nc = ncols(rows[0])   # 10-23 ⭐ = 기출 — 원고 표 머리 '★ 시험'은 화면에서 ⭐(열 가리기 키는 셸 covName이 ★로 맞춤)
    def _mc(c):   # 12-05 검수 OMS2 MMA: 카드 안 작은 표 칸의 ' / ' = 칸 안 줄바꿈(정리표 칸과 같은 꼴 · 4Q만 — ' / ' 글자는 숨긴 채 DOM에 남겨 표시 위치 불변)
        ps = lecparse._rebalance(lecparse.split_top(c, ' / ')) if (' / ' in c and not lecparse.FROZEN_KL[0]) else [c]
        if len(ps) <= 1 or any(not x.strip() for x in ps): return lecparse.inline(c, ctx)
        return ''.join(f'<div class="ci">{lecparse.inline(x, ctx)}' + ('<span class="csx"> / </span>' if i < len(ps) - 1 else '') + '</div>' for i, x in enumerate(ps))
    body = ''.join('<tr>' + ''.join((f'<th>{lecparse.inline(c, ctx)}</th>' if j == 0 else f'<td{" class=ncol" if j in nc else ""}>{_mc(c)}</td>') for j, c in enumerate(r)) + '</tr>' for r in rows[1:])
    return f'<div class="tscroll"><table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
SYM_RE = re.compile(r'[○×✓✗△◎OX✔\-—\s]+')
DASH = ('', '—', '-', '–')
LB0, LB1, HX0, HX1 = '\ue010', '\ue011', '\ue012', '\ue013'   # lecparse.inline: 열 이름 표(.clab.noann — 표시 글자에 안 듦) · 숨김(.csx — 글자는 DOM에)
def t_items(v):
    """ux2 E03 카드 안 작은 표 → 정리표 세부 칸 항목. 값 열이 3개↑면 표 그대로(('TBL', v)) · ○/× 기호표는 ○ 열 이름만 보임('— Intrinsic ○ · Extrinsic ○' — ×·— 칸은 숨김)
    · 값 열이 2개면 칸마다 열 이름 · 1개면 그대로. 칸 글자와 ' / ' 이음은 옛 빌드와 같게 두고 열 이름은 .noann(표시 위치 불변 — E01 이관)"""
    hd = [re.sub(r'\*\*|\{r:|\{n:|\{u:|\{e:|\}|==', '', x).strip() for x in v[0]]; nv = len(v[0]) - 1
    vals = [c.strip() for r in v[1:] for c in r[1:] if c.strip() not in DASH]
    sym = bool(vals) and all(SYM_RE.fullmatch(c) for c in vals)
    if nv >= 3: return [('TBL', v)]
    out = []
    for r in v[1:]:
        r0 = r[0].replace('**', '').strip()
        toks = ' '.join(re.findall(r'\{jb:[^}]+\}|\[\[[^\]]+\]\]', r0))   # 기출·인용 버튼은 굵게 밖으로(굵게 짝이 끊기지 않게)
        r0 = re.sub(r'\s*(\{jb:[^}]+\}|\[\[[^\]]+\]\])', '', r0).strip()
        cs = []
        for i_, x in enumerate(r):
            if not i_ or not x: continue
            h_ = hd[i_] if (i_ < len(hd) and (sym or nv >= 2)) else ''
            c = (LB0 + h_ + LB1 if h_ else '') + x
            if x.strip() in DASH or (sym and x.strip() in ('×', '✗', 'X')): c = HX0 + c + HX1
            cs.append(c)
        rest_ = ' / '.join(cs)
        out.append(('**' + r0 + '**' + (' ' + toks if toks else '') + ' — ' + rest_) if r0 else ((toks + ' ' if toks else '') + rest_))
    return out
def red_terms(x, kc):
    """ux2 E02 요약 줄 — 항목(또는 작은 표)의 {r:} 중 카드 시험 핵심(.k, .k2 아님)만"""
    txt = ' '.join(c for r in x[1] for c in r) if isinstance(x, tuple) else x
    return [m.strip() for m in re.findall(r'\{r:([^{}]+)\}', txt) if m.strip() and kc(m) == 'k']
def mkey_html(key):
    """정리표 🔑: 라벨을 첫 줄(앞머리·첫 항목) 안에 인라인으로 — '🔑' 혼자 한 줄에 서지 않게"""
    r = lecparse.key_lines(key, ctx); lb = '<b class="mkl">🔑</b> '   # ux3 N3 — 🔑 상자와 같은 줄 나누기(key_lines)
    m = re.match(r'^(<div class="klead">|<div class="kl(?: klh)?">|<(?:ul|ol) class="[^"]*"><li(?: class="[^"]*")?>)', r)
    return (r[:m.end()] + lb + r[m.end():]) if m else lb + r
def cut_bal(t, n):
    """10-23 칩·짧은 글 자르기 — n자에서 자르되 괄호가 열린 채 끝나지 않게(열린 '(' 앞에서 자름) · 잘랐으면 '…'"""
    t = t or ''
    if len(t) <= n:   # 11-27 짧은 글이 이미 잘려 '(' 홀로 끝나면(RAD F02 '… high () (' · F03 '… 구하기 (12,') 그 '(' 앞에서
        if t.count('(') > t.count(')') and t.rfind('(') > t.rfind(')'): return t[:t.rfind('(')].rstrip(' ·,—-/') + '…'
        return t
    c = t[:n]
    for o_, z_ in (('(', ')'), ('[', ']'), ('「', '」'), ('"', None)):
        if z_ and c.count(o_) > c.count(z_): c = c[:c.rfind(o_)]
        elif not z_ and c.count(o_) % 2: c = c[:c.rfind(o_)]
    return c.rstrip(' ·,—-') + '…'
def pg_label(k, rng, npages):
    """ux2 D08 카드 쪽 범위 — '1-3·12'·'17-18,23' 여러 조각도 'p.1–3·12'로. 100 넘는 조각은 별도 파일(ALT_KEY 강의거나 강의 쪽수보다 클 때), 0은 필기본
    → (표시, 첫 조각 시작 쪽 | None)"""
    pl_ = getattr(S, 'PAGE_LABEL', {}).get(k, 'p.'); nums, spec, first = [], [], None
    for sg in [x.strip() for x in re.split(r'[,·]', rng or '') if x.strip()]:
        m25 = re.fullmatch(r'(2\d)\s*p\.\s*(\d+)(?:\s*[-–~]\s*(\d+))?', sg)   # 10-23 26에서 빠진 옛 판 쪽만 있는 카드(PHARM HM 증례 Mr. J) — '25 p.58-59' → '25 자료 p.58–59'
        if m25:
            a_, b_ = m25.group(2), m25.group(3) or m25.group(2); spec.append(f'{m25.group(1)} 자료 p.{a_}' + ('' if a_ == b_ else f'–{b_}')); continue
        m = re.fullmatch(r'(\d+)(?:\s*[-–~]\s*(\d+))?', sg)
        if not m: continue
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if first is None: first = a
        if a > 100 and k in getattr(S, 'ALT_KEY', {}):
            if '별도 파일' not in spec: spec.append('별도 파일')
        elif a > 100 and a > (npages or 0):   # 10-27 사용자 '26에서 빠짐 표시가 뭐 보이지도 않고' — 100+n = 옛 판(25) 자료 n쪽(F: <KEY>5:n과 같은 꼴) → '별도 파일' 대신 '25 자료 p.n'
            spec.append(f'25 자료 p.{a - 100}' + ('' if a == b else f'–{b - 100}'))
        elif a == 0:
            if '필기본' not in spec: spec.append('필기본')
        else: nums.append(str(a) if a == b else f'{a}–{b}')
    return ' · '.join(([pl_ + '·'.join(nums)] if nums else []) + spec), first
def gone_state(k, rng, npages):
    """10-27 사용자 '아예 전체 카드가 26년도에 빠지거나 그런거라면 확실히 표시 … 카드에도 태그 26년도 빠짐 태그' — 카드 쪽 범위 조각이 모두 옛 판(25) 쪽(100+n · '25 p.n')이면 'all', 일부면 'part'(ALT_KEY 별도 파일·필기본 0은 셈하지 않음)"""
    if k in getattr(S, 'ALT_KEY', {}): return ''
    old = new = 0
    for sg in [x.strip() for x in re.split(r'[,·]', rng or '') if x.strip()]:
        if re.fullmatch(r'2\d\s*p\.\s*\d+(?:\s*[-–~]\s*\d+)?', sg): old += 1; continue
        m = re.match(r'(\d+)', sg)
        if not m: continue
        a = int(m.group(1))
        if a == 0: continue
        if a > 100 and a > (npages or 0): old += 1
        else: new += 1
    return 'all' if old and not new else ('part' if old else '')
def fchash(t):
    """허브 fcHash와 같은 값(djb2 · UTF-16 단위 · 36진) — ⚡ 줄 → 플래시카드 기록 키 R:<강의>:<해시>"""
    h = 5381; b = t.encode('utf-16-le')
    for i in range(0, len(b), 2): h = (h * 33 + (b[i] | (b[i + 1] << 8))) & 0xFFFFFFFF
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        h, r = divmod(h, 36); o = d[r] + o
        if not h: return o
def txt_of(h_): return html.unescape(re.sub(r'<[^>]+>', '', h_))
def fcnorm(t): return re.sub(r'[\s/·•,;:|①-⑳=↔()]+', '', t)   # 10-05 번호(①)·= ·괄호만 바뀌어도 같은 줄
FCPREV = {}; FCBODY = {}; FCBODY3 = {}
def _fc_packs():
    """지금 docs 팩 + 배포된 main 팩(git) — 중간 빌드가 docs를 덮어써도 사용자가 쓰던 키를 놓치지 않게(10-05)"""
    out = [J._load_js(J.pack_path(SID))]
    try:
        import subprocess
        t = subprocess.run(['git', '-C', J.ROOT, 'show', 'origin/main:' + _os.path.relpath(J.pack_path(SID), J.ROOT).replace(_os.sep, '/')], capture_output=True, text=True, timeout=60).stdout
        if t: out.append(json.loads(t[t.index('{'):t.rindex('}') + 1]))
    except Exception as _e: print('main 팩 못 읽음', _e)
    return out
try:
  for _pp in _fc_packs():
    for _L in _pp.get('lect', []):
        for _r in _L.get('recall') or []:
            _tc = txt_of(_r['h']); _k = 'R:' + _L['k'] + ':' + fchash(_r['t'] + '|' + _tc)
            FCPREV.setdefault((_L['k'], fcnorm(_r['t'] + '|' + _tc)), []).extend([_k] + list(_r.get('ok') or []))
            FCBODY.setdefault((_L['k'], fcnorm(_r['t'])), []).append((fcnorm(_tc), [_k] + list(_r.get('ok') or [])))
            FCBODY3.setdefault((_L['k'], fcnorm(_r['t'])), []).append((fcnorm(_tc), [_k] + list(_r.get('ok') or []), _r['h']))
except Exception as _e: print('FCPREV 없음', _e)
EXN = [0, 0]
def lec_card(L, j, c):
    k = L['k']; ids = [x for x in c['jb'] if x in QMAP]; mx = max([len(QMAP[x]['yrs']) for x in ids] or [0])
    ctx['RED'] = lecparse.red_set([v for t_, v in c['body'] if t_ == 'K'] + [v[1] for t_, v in c['body'] if t_ == 'E'] + list(c['recall']))   # ux2 D06 카드의 시험 핵심 빨강
    lab, first = pg_label(k, c['rng'], L.get('pages'))
    if lab == '필기본' and re.search(r'기출 참고|자리 표시|범위', c.get('tag') or '') and not _QS0.frozen(_QS0.quarter_of(SID)): lab = '올해 자료 없음'   # 12-05 검수 보고: 올해 강의 없는 안내 카드(쪽 0) 머리에 '· 필기본'이 붙던 것(빈 글은 verify가 막음)
    kk = getattr(S, 'ALT_KEY', {}).get(k, k) if (first is not None and first > 100 and k in getattr(S, 'ALT_KEY', {})) else k
    ys = sorted({y for x in ids for y in QMAP[x]['yrs']}, reverse=True)
    eids = [x for t_, v in c['body'] if t_ == 'E' for x in v[0] if x in QMAP]; allq = list(dict.fromkeys(ids + eids))
    dn = min(3, max([len(QMAP[x]['yrs']) for x in allq] or [0]))   # ux2 D02 data-n = 최대 출제 횟수(3 = 3회 이상)
    hq = allq; hys = sorted({y for x in hq for y in QMAP[x]['yrs']}, reverse=True); hmx = max([len(QMAP[x]['yrs']) for x in hq] or [0])   # 10-03 허브 점검: 머리 칩 = 연결 문항 ∪ 이 카드 ⭐의 문항(⭐ 개수·미리보기와 같은 묶음)
    ych = f'<button class="chip yr n{min(hmx,3)}" data-go="{hq[0]}"{(" data-gos=" + chr(34) + " ".join(hq) + chr(34)) if len(hq) > 1 else ""} title="{(str(len(hq)) + "문항 · ") if len(hq) > 1 else ""}{"·".join(YR(y) for y in hys) or nolab(QMAP[hq[0]].get("kind"))} — 누르면 JB 미리보기{"(한꺼번에)" if len(hq) > 1 else ""}">{hlab(hq, hys)}</button>' if hq else ''
    nex = sum(1 for t_, _ in c['body'] if t_ == 'E')
    exj = f'<button class="chip exj noann" data-exjump="1" aria-label="이 카드의 ⭐ 시험포인트로">⭐ {len(allq) or nex} ↓</button>' if nex else ''   # ux2 D05
    prof = any(b[0] == 'P' for b in c['body'])
    tg = ' · '.join(x for x in c['tag'].split(' · ') if not x.strip().startswith('기출'))
    tagc = f'<span class="chip tagc">{esc(tg)}</span>' if tg else ''
    u26c = ' u26c' if c.get('u26') else ''; u26chip = '<span class="chip u26chip" title="이 카드에 26년도 자료에서 새로 생기거나 바뀐 내용이 있음(초록 NEW 26 표시)">🆕 26 바뀜</span>' if u26c else ''
    gst = gone_state(k, c['rng'], L.get('pages'))
    if not gst and k not in getattr(S, 'ALT_KEY', {}) and lecparse.GONE26.search(c['gist'] + str(c['body'])): gst = 'part'   # 10-27b 쪽 범위는 26 쪽이어도 본문 줄·소제목에 '(… 26에서 빠짐)'이 있으면 '일부'(ANAT LIP 구순열 · PHARM CHR 증례 Discussion 등)
    c['gone'] = gst
    if gst == 'all': u26c += ' cgone'; u26chip = '<span class="chip gonechip" title="이 카드 전체가 25년도 자료에만 있음 — 26년도 강의자료에서 빠짐(JB 기출 대비용으로 남김)">26에서 빠짐</span>' + u26chip
    elif gst == 'part': u26c += ' cgonep'; u26chip = '<span class="chip gonechip part" title="이 카드 일부가 25년도 자료에만 있음 — 그 부분은 본문의 26에서 빠짐 표시로">일부 26에서 빠짐</span>' + u26chip
    if c.get('e26'): u26c += ' e26c'; u26chip += '<span class="chip e26chip" title="이 카드에 26년도 수업에서 교수님이 강조·시험 예고한 내용이 있음(보라 26 강조 표시)">26 강조</span>'   # 10-10 사용자 '26년도 강조와 26년도 피피티에 새로 추가된 내용 표시는 확실히 구분'   # 10-09 사용자 '26년도 올해 추가된 … 꼭!! 강조'
    h = [f'<article class="tc {heat(mx)}{u26c} open" id="t-{k}-{j}" data-n="{dn}" data-grp="{esc(c["grp"])}" data-aid="{AIDS[(k, j)]}" data-alt="{card_alt(k, j)}"><div class="thead"><span class="badge" data-ttog>{j+1}</span><div class="tt" data-aid="{AIDS[(k, j)]}~h"><div class="en serif" data-ttog>{esc(c["en"])}</div><div class="ko">{esc(c["ko"])}{(" <span class=" + chr(34) + "pg" + chr(34) + ">· " + lab + "</span>") if lab else ""}</div><div class="one">{lecparse.gist_html(c["gist"], ctx)}</div><div class="tchips">{u26chip}{tagc}{ych}{exj}{"<span class=\'chip emc\'>💬 교수 강조</span>" if prof else ""}</div></div><button class="dn noann" data-done="1" title="이해함 표시">✓</button><button class="car noann" data-ttog title="접기/펼치기" aria-label="접기/펼치기">▶</button></div><div class="tbody">']
    blocks = []; curb = None; key = ''; exams = []; exbuf = []; prevb = None
    def exhtml(v):
        r_ = lecparse.render_exam(v, ctx)
        return r_
    def flush_ex():
        if not exbuf: return
        if len(exbuf) == 1:
            v = exbuf[0]; r_ = exhtml(v[1])
            h.append(f'<div class="co c-exam"><div class="ct">⭐ 시험포인트 <span class="ey">{ychips(v[0])}</span></div>{("<div class=" + chr(34) + "kb kbx" + chr(34) + ">" + r_ + "</div>") if r_ else lecparse.render_key(v[1], ctx)}</div>')
        else:
            def exli(v):
                r_ = exhtml(v[1])
                return f'<li class="exrow"><span class="ey">{ychips(v[0])}</span> {r_}</li>' if r_ else f'<li><span class="ey">{ychips(v[0])}</span> {lecparse.render_block(v[1], ctx) if len(v[1]) > 150 else lecparse.inline(v[1], ctx)}</li>'
            h.append('<div class="co c-exam"><div class="ct">⭐ 시험포인트 <small>이 카드에서 나온 문제 ' + str(len(exbuf)) + '개</small></div><ul class="exlist">' + ''.join(exli(v) for v in exbuf) + '</ul></div>')
        exbuf.clear()
    nsec = False; usec = False; lastk = False; lastf = None
    _cst = '⭐' if (c['jb'] or any(t_ == 'E' for t_, _ in c['body'])) else '💬'   # 10-23 소제목 ★ → 화면 ⭐(기출 카드)/💬 — 원고 글자는 그대로
    for t, v in c['body']:
        if t != 'E': flush_ex()
        if t not in ('b', 'b2'): prevb = None
        prevk, lastk = lastk, (t == 'K')
        if t == 'K':
            ks = lecparse.key_split(v)
            if len(v) > 180: KEYLONG[k] = KEYLONG.get(k, 0) + 1
            if ks:   # 🔑이 길면 첫 조각만 상자에 — 나머지는 상자 밖 본문·정리표 세부 칸으로
                key = ks[0]; h.append(f'<div class="co c-key"><div class="ct">🔑 핵심</div>{lecparse.render_keybox(ks[0], ctx)}{lecparse.render_key_rest(ks[1], ctx)}</div>')   # 12-05 사용자 '정리본의 핵심 파트가 자꾸 두개로 나뉘어' — 긴 🔑의 나머지 조각(.krest)도 같은 🔑 상자 안에(예전엔 상자 밖 본문 줄)
                curb = {'h': '', 'items': list(ks[1])}; blocks.append(curb)
            else: key = v; h.append(f'<div class="co c-key"><div class="ct">🔑 핵심</div>{lecparse.render_keybox(v, ctx)}</div>')
            if prevk and len(h) >= 2 and h[-2].startswith('<div class="co c-key">') and h[-1].startswith('<div class="co c-key"><div class="ct">🔑 핵심</div>'):   # 12-05 사용자 '핵심 파트가 자꾸 두개로 나뉘어' — 한 카드에 = 줄이 이어서 둘이면 🔑 상자 하나에(예전엔 줄마다 상자 — OPATH 36장 등)
                _k2 = h.pop()[len('<div class="co c-key"><div class="ct">🔑 핵심</div>'):-len('</div>')]; h[-1] = h[-1][:-len('</div>')] + _k2 + '</div>'
        elif t == 'h': h.append(f'<h4 class="sh">{lecparse.inline(v.replace("★", _cst), ctx)}</h4>'); curb = {'h': v.replace('★', _cst), 'items': []}; blocks.append(curb); nsec = bool(re.match(r'^\s*\{n:', v) or lecparse.SRCN.search(v) or re.match(r'^\s*필기', v)); usec = ('usec' if re.match(r'^\s*(?:\{n:)?\{u:', v) else 'usec esec' if re.match(r'^\s*(?:\{n:)?\{e:', v) else '')   # 10-09 소제목 전체가 26 새 내용 → 아래 항목 왼쪽 초록 줄(배지는 머리 앞에만)   # 10-09 소제목 전체가 필기 → 아래 항목은 ✍ 없이(머리 앞에만)
        elif t == 'b':
            st_ = None; C_ = lecparse.CIRC; v0 = v.lstrip()[:1]
            if prevb is not None and v0 and v0 in C_ and h and h[-1].startswith('<div class="li nolead'):   # ux2 D09 앞 줄이 ⑤로 끝나고 이 줄이 ⑥으로 시작 → 한 목록처럼(ol start=6) — fixB N1: 앞 줄이 실제로 번호 목록(ol)으로 그려졌을 때만(① ② 한 줄씩 쓴 나열은 끝까지 같은 모양)
                lc = [ch for ch in prevb if ch in C_]
                if lc and C_.index(v0) == C_.index(lc[-1]) + 1 and C_.index(lc[-1]) >= 1: st_ = C_.index(v0) + 1
            h.append(lecparse.render_item(v, ctx, cont=st_)); prevb = v
            if nsec: h[-1] = re.sub(r'^<div class="li', '<div class="li nsec', h[-1], count=1)
            if usec and not re.match(r'^\s*\{n:', v): h[-1] = re.sub(r'^<div class="li', '<div class="li ' + usec, h[-1], count=1)   # 10-10 필기 줄은 NEW 26 묶음 왼쪽 줄 밖(사용자 '필기 아님!!')
            if curb is None: curb = {'h': '', 'items': []}; blocks.append(curb)
            curb['items'].append(v)
        elif t == 'b2':   # 10-05 하위 항목(원고 '  - ') — 바로 위 항목 아래 들여 쓴 줄
            h.append(re.sub(r'^<div class="li', '<div class="li l2' + (' nsec' if nsec else '') + (' ' + usec if usec and not re.match(r'^\s*\{n:', v) else ''), lecparse.render_item(v, ctx), count=1))
            if curb is None: curb = {'h': '', 'items': []}; blocks.append(curb)
            curb['items'].append(v)
        elif t == 'T':
            h.append(mini_table(v))
            if curb is None: curb = {'h': '', 'items': []}; blocks.append(curb)
            curb['items'] += t_items(v)
        elif t == 'F':
            if lastf is not None and lastf[0] == len(h) - 1 and not _QS0.frozen(_QS0.quarter_of(SID)):   # 12-05 검수 보고: 잇달은 F: 줄은 한 그림 묶음으로(줄마다 한 장짜리 묶음이 세로로 쌓이던 것 — 2장 나란히 · 3장↑ 격자)
                lastf[1].extend(v); h[-1] = figgrid(kk, lastf[1])
            else: h.append(figgrid(kk, v)); lastf = [len(h) - 1, list(v)]
        elif t == 'E':
            exams.append(v); exbuf.append(v)
        elif t == 'P': h.append(f'<div class="co c-prof"><div class="ct">💬 교수님 강조</div>{lecparse.render_key(v, ctx)}</div>')
        elif t == 'U': h.append(f'<div class="und"><span class="ui">✍ 이해</span>{lecparse.render_block(v, ctx) if (lecparse._nl(v) > 150 or lecparse._facts(lecparse.split_top(v, " / "))) else lecparse.inline(v, ctx)}</div>')
    flush_ex()
    h.append(rest_figs(k, c, L))
    if c['recall']:   # 안내문은 강의의 첫 ⚡ 블록에만(U27 — 카드마다 반복하지 않음)
        tip = '' if MEMTIP.get(k) else ' <small>빨간 글씨를 자동 빈칸으로 가리고 떠올리기</small>'; MEMTIP[k] = 1
        def mli(x):   # ux2 D03 ⚡ 줄마다 플래시카드와 같은 키(data-fk — 복습 정렬·플래시카드 기록 호환) · ux4 B1-5 줄 끝 ○✕는 없앰(카드 단위 알아요/몰라요·플래시카드는 그대로)
            r_ = lecparse.render_recall(x, ctx); fk = 'R:' + k + ':' + fchash(c.get('en_raw', c['en']) + '|' + txt_of(r_))
            return top_li(r_, fk)
        h.append(f'<div class="co c-mem"><div class="ct">⚡ 암기{tip}<button class="memqz noann" data-memqz="1" aria-label="가리기"></button></div><ul>{"".join(mli(x) for x in c["recall"])}</ul></div>')
    _nfg = sum(x.count('<div class="figs noann') for x in h)   # 12-05 그림 묶음이 둘 이상인 카드는 한두 장짜리 묶음을 작게(.fm · 넷 이상 .fm4 — 빌드 때 정함: CSS :has는 자리 지킴(q_pos)을 3px 흔듦)
    if _nfg >= 2 and not _QS0.frozen(_QS0.quarter_of(SID)):
        _fm = ' fm fm4' if _nfg >= 4 else ' fm'
        h[:] = [x.replace('<div class="figs noann one"', f'<div class="figs noann one{_fm}"').replace('<div class="figs noann two"', f'<div class="figs noann two{_fm}"') for x in h]
    h.append('<div class="rvj noann"><button data-rv="o" aria-label="알아요"></button><button data-rv="x" aria-label="몰라요"></button></div></div></article>')
    thumb = ''
    if c['figs']:
        tp, tk = c['figs'][0]; tk = tk or kk
        thumb = f'<figure class="mth" data-fig="{tk}-{tp}"><img data-img="{tk}-{tp}" alt=""></figure>'
    # (옛 빌드 글자 '미출제'·머리 라벨은 .tho(숨김)로 같은 자리에 남김 — 옛 표시 위치 불변, 보이는 새 라벨은 .noann)
    # ---- 정리표 행(ux2 E01~E06): 주제(제목·연도 칩·미출제) · 🔑 요지·핵심 · 세부(요약 줄 .sline(noann) + 전체 .mfull) · ⭐ 시험(문항마다 연도 칩 + 문제 → 답) · ⚡ 암기
    kc = lecparse._kcls(ctx['RED'])
    def ci_html(x):
        if isinstance(x, tuple): return f'<div class="ci cit">{mini_table(x[1], "mini sm")}</div>'
        n_ = len(re.sub('\ue010[^\ue011]*\ue011|[\ue012\ue013]', '', x))   # 열 이름 표는 길이에서 뺌(옛 빌드와 같은 렌더 — 표시 위치 불변)
        return f'<div class="ci">{lecparse.render_block(x, ctx) if n_ > 110 else lecparse.inline(x, ctx)}</div>'
    more2 = lambda bk: f'<button class="link more2 noann" data-scroll2="{k}:{j}">+{len(bk["items"]) - 6} 더 보기(카드로)</button>' if len(bk['items']) > 6 else ''
    bks = [bk for bk in blocks if bk['items']]; nit = sum(len(bk['items']) for bk in bks)
    det = ''.join(f'<div class="mblk">{("<b>" + lecparse.inline(bk["h"], ctx) + "</b>") if bk["h"] else ""}{"".join(ci_html(x) for x in bk["items"][:6])}{more2(bk)}</div>' for bk in bks)
    sl, used, cut = [], 0, 0
    for bk in bks:   # 요약 줄 = 소제목마다 '소제목: 시험 핵심어·수치' (블록 4개·300자까지, 핵심어가 없으면 첫 항목 앞 50자)
        ts = list(dict.fromkeys(t_ for x in bk['items'] if not isinstance(x, tuple) for t_ in red_terms(x, kc))) or list(dict.fromkeys(t_ for x in bk['items'] if isinstance(x, tuple) for t_ in red_terms(x, kc)))   # 10-05 소제목 아래 표가 다른 소제목 행까지 담으면(Indications 행이 든 표가 Contraindications 아래) 요약 줄이 섞이던 것 — 줄 항목의 핵심어 먼저, 없을 때만 표
        if ts: body = '·'.join('{r:' + t_ + '}' for t_ in ts)
        else:
            f0 = next((x for x in bk['items'] if not isinstance(x, tuple)), '')
            f0 = re.sub(r'\s+', ' ', lecparse._plain(re.sub(r'\[\[[^\]]*\]\]|\ue010[^\ue011]*\ue011|[\ue012\ue013]', '', f0))).strip()
            f1 = f0[:50]
            if len(f0) > 50 and ' ' in f1.strip(): f1 = f1.rsplit(' ', 1)[0].rstrip(' ·,;:—-(')   # ux2 fixB VIS03 낱말 경계에서 자름(bra… → 낱말 끝 …)
            body = (f1 + ('…' if len(f0) > len(f1) else '')).replace('{', '(').replace('}', ')') if f0 else ''
        hh = lecparse._plain(bk['h'] or '')
        ln = len(hh) + len(lecparse._plain(body))
        if len(sl) >= 4 or (sl and used + ln > 300): cut += 1; continue
        used += ln; sl.append(f'<div class="sl">{("<b>" + lecparse.inline(bk["h"], ctx) + "</b>" + (": " if body else "")) if bk["h"] else ""}{lecparse.inline(body, ctx) if body else ""}</div>')
    dbtn = (f'<button class="mdmore noann" data-mdmore="1"><span class="l1">{("+" + str(cut) + "줄") if cut else "세부"} ▸</span><span class="l2">세부 {nit}줄 ▸</span><span class="l3">접기 ▴</span></button>') if det else ''
    sav = list(lecparse.EXAM_N)
    def mex(e):
        ch = ychips(e[0]); r_ = lecparse.render_exam(e[1], ctx)
        if not r_:
            m = re.match(r'^(\d{2}(?:\s*[·,~]\s*\d{2})*년(?:\s*이전)?(?:\s*\d+회)?\s*)', e[1])
            r_ = (f'<span class="ex-yr">{esc(m.group(1))}</span>' + lecparse.inline(e[1][m.end():], ctx)) if (m and ch) else lecparse.inline(e[1], ctx)
        return f'<div class="mex"><div class="mexb"><span class="mexi">{ch}{r_}</span></div></div>'
    ex = ''.join(mex(e) for e in exams); lecparse.EXAM_N[:] = sav
    if len(exams) > 3:   # 요약에서는 3문항까지 — 나머지는 '+n문항 ▸'(전체 모드·표시가 든 문항은 늘 보임)
        ex = ex.replace('<div class="mex">', '<div class="mex mexx">'); ex = ex.replace('<div class="mex mexx">', '<div class="mex">', 3) + f'<button class="mexmore noann" data-mexmore="1"><span class="l1">+{len(exams) - 3}문항 ▸</span><span class="l3">접기 ▴</span></button>'
    mem = ''.join(f'<div class="ci">{lecparse.inline(x, ctx)}</div>' for x in c['recall']) or '<span class="small">—</span>'
    ralt = ' '.join(x + '~s' for x in card_alt(k, j).split(' '))   # ux2 E01 정리표 행 = 표시 단위(카드 aid~s) · 옛 카드 aid도 ~s로 이어받음
    ych2 = f'<button class="chip yr n{min(dn,3)}" data-go="{allq[0]}"{(" data-gos=" + chr(34) + " ".join(allq) + chr(34)) if len(allq) > 1 else ""} title="{"·".join(YR(y) for y in sorted({y for x in allq for y in QMAP[x]["yrs"]}, reverse=True))} — 누르면 JB 문제로">{hlab(allq, sorted({y for x in allq for y in QMAP[x]["yrs"]}, reverse=True))}</button>' if allq else '<span class="m0">미출제</span>'
    exc = f'<td class="mt" data-col="ex" data-h="⭐ 시험">{ex}</td><td class="mnote" data-col="mem" data-h="⚡ 암기">{mem}</td>' if exams else f'<td class="mnote mw" colspan="2" data-col="mem" data-h="⚡ 암기"><span class="tho">미출제</span>{mem}</td>'
    row = (f'<tr class="{heat(dn)}" id="m-{k}-{j}" data-aid="{AIDS[(k, j)]}~s" data-alt="{ralt}" data-grp="{esc(c["grp"])}" data-n="{dn}"><th data-col="topic"><div class="mtw"><button class="link" data-scroll2="{k}:{j}"><span class="mn">{j+1}</span> <span class="serif men" lang="en">{esc(c["en"])}</span></button><div class="mko">{lecparse._wbr(esc(c["ko"]))}{(" <span class=" + chr(34) + "pg" + chr(34) + ">· " + lab + "</span>") if lab else ""}</div><div class="mych noann">{ych2}</div>{thumb}</div></th>'
           f'<td class="mk" data-col="key" data-h="🔑 요지·핵심"><div class="mg">{lecparse.gist_html(c["gist"], ctx)}</div>{("<div class=mkey>" + mkey_html(key) + "</div>") if key else ""}</td><td class="md" data-col="det" data-h="세부">{("<div class=" + chr(34) + "sline noann" + chr(34) + ">" + "".join(sl) + "</div>") if sl else ""}<div class="mfull">{det}</div>{dbtn}</td>{exc}</tr>')
    ctx['RED'] = None
    return ''.join(h), mx, ids, lab, row

profS = {}; YSEL = {}
for q in Q:   # 10-17 A안(사용자 "A안으로 해주고") — 교수별 출제 경향 = 출제 연도 기준 교수(YEAR_PROF · yp_of): 그 해 그 교수가 낸 문항으로 셈
    if q['tier'] == 'C' or not q.get('st') or not (q['prof'] or '').strip(): continue
    for y_, p_ in yp_of(q):
        p_ = (p_ or '').split('(')[0].strip()   # 10-25 yp_of가 ''를 주는 해 = 그 해 교수 근거 없음('-') — 강의 연결 교수로 다시 세지 않음
        if not p_: continue
        if q['id'] not in YSEL.setdefault(p_, {}): profS.setdefault(p_, []).append(q)
        YSEL[p_].setdefault(q['id'], set()).add(y_)
# 교수별 요약(U21): 한 줄 요약 · 📌 전략(여러 교수에 공통인 항목은 '공통:'으로 한 번만, 교수별로는 다른 부분만) · 연도별 칸은 접힘
PSM = {p_: trend.summarize(qs, ysel=YSEL[p_]) for p_, qs in profS.items()}
PPARTS = {p_: trend.tendency_parts(PSM[p_], p_, MENT_PROF.get(p_, '')) for p_ in profS}
# 최근 2개 시험 해에 한 문항도 없는 교수(예전 담당)는 요약·전략에서 빼고 세부(접힘)에만
_ymax = max((y for q in Q for y in q['yrs']), default=0)
CURP = {x.strip().split('(')[0] for L_ in LEC for x in re.split(r'[·,/]', L_.get('prof') or '') if x.strip()}   # 지금(26) 강의 담당 — 요약·📌 전략은 이 교수들(옛 출제 교수는 세부 '예전 담당')
PCUR = [p_ for p_ in profS if p_ in CURP] or [p_ for p_ in profS if max((y for ys_ in YSEL[p_].values() for y in ys_), default=0) >= _ymax - 1] or list(profS)
POLD = [p_ for p_ in profS if p_ not in PCUR]
_sl = [PPARTS[p_][1] for p_ in PCUR]
SCOMMON = [x for x in _sl[0] if all(x in l_ for l_ in _sl[1:])] if len(_sl) >= 2 else []
PSTRAT = {p_: ' · '.join(PPARTS[p_][1]) for p_ in profS}   # 강의 틀의 📌 한 줄(그 강의 교수 것 전체)
def strat_tag(x):
    """전략 항목 → 교수 줄의 짧은 꼬리표(형식·탈 성격) — 판정(완짤형 등)은 요약 줄에 이미 있음"""
    if x.startswith('기출이 걸린 카드'): return '탈=변형'
    if x.startswith('아직 안 나온 카드'): return '탈=새 영역'
    if x.startswith('💬'): return '💬 강조 카드'
    m = re.match(r'^(넘버링|서술형|객관식|빈칸|T/F|단답형):', x)
    return m.group(1) if m else ''
prow = ''; psum = ''; trow = ''; SUSE = {}
for p_, qs in profS.items():
    SM = PSM[p_]; t_ = ' / '.join(PPARTS[p_][0])
    lecs = sorted({lname(q['lk']) for q in qs if q['lk']})
    note = S.PROF_NOTE.get(p_, '')
    if p_ not in CURP: note = (note + ' · ' if note else '') + '옛 출제 교수(지금 담당 아님 — 그 해 출제분만 셈)'   # 10-17 A안
    prow += f'<tr><th>{esc(p_)}<div class="small">{esc(" · ".join(lecs))}{("<br>" + esc(note)) if note else ""}</div></th><td><div class="yrow">{trend.years_html(SM)}</div></td><td><div class="tlines">{"".join(f"<div>{x}</div>" for x in t_.split(" / "))}</div></td></tr>'
    if p_ not in PCUR: continue
    tags = [t for t in (strat_tag(x) for x in PPARTS[p_][1] if x not in SCOMMON) if t]
    for x in PPARTS[p_][1]:
        if x not in SCOMMON: SUSE.setdefault(x, []).append(p_)
    psum += f'<li title="{esc(t_)}"><span class="tsl">{esc(trend.prof_line(p_, SM))}</span>{(" <span class=tk>· " + esc(" · ".join(tags)) + "</span>") if tags else ""}</li>'
    # ux4 B3-3 경향 표 한 행(교수 | 최근 해 | 짤/탈 | 유형 | 짤 비율 | 탈의 성격·형식) — 탈 성격은 전략 항목 전체에서(공통 항목 포함), 형식은 최근 해 최다
    _nat = [t.replace('탈=', '') for t in dict.fromkeys(strat_tag(x) for x in PPARTS[p_][1]) if t and t not in ('넘버링', '서술형', '객관식', '빈칸', 'T/F', '단답형')]
    _pc = trend.prof_cells(SM); _fm = max(_pc[4].split(' · '), key=lambda z: int(z.rsplit(' ', 1)[-1]) if z.rsplit(' ', 1)[-1].isdigit() else 0).rsplit(' ', 1)[0] if _pc[4] and _pc[4] != '—' else ''
    trow += f'<tr class="tsl" title="{esc(trend.prof_line(p_, SM))}"><th>{esc(p_)}</th><td class="n">{_pc[0]}</td><td class="n">{_pc[1]}</td><td>{_pc[2]}</td><td class="n">{_pc[3]}</td><td>{esc(" · ".join(_nat + ([_fm] if _fm else [])))}</td></tr>'
    if getattr(S, 'TREND_NOTE', {}).get(p_): trow += f'<tr class="tnote"><td colspan="6"><small>※ {esc(S.TREND_NOTE[p_])}</small></td></tr>'   # ux4f 맥 인계 10-03 — 강의 연결만으로 그 교수에 들어간 문항 등 집계 주석(subject.py PROF_NOTE)
for p_ in sorted(CURP - set(profS)):   # 10-23 사용자 "과목 홈 교수별 경향에 기출이 없는 명훈 교수 줄 — 일단 넣어줘": 지금 담당이지만 JB 기출이 없는 교수도 한 줄
    _ls = [L_['title'] for L_ in LEC if p_ in {x.strip().split('(')[0] for x in re.split(r'[·,/]', L_.get('prof') or '')}]
    _nt = getattr(S, 'TREND_NOTE', {}).get(p_, '')
    _cq = [q_ for q_ in Q if q_['tier'] == 'C' and any((pp_ or '').split('(')[0].strip() == p_ for _, pp_ in yp_of(q_))]   # 11-27 참고(tier C) 기출만 있는 교수(OMS2 한정준 L01·L02 — QA OMS2 메인 3): '기출 없음' 대신 '참고 기출 n문항'
    _cys = sorted({y_ for q_ in _cq for y_ in q_['yrs']}, reverse=True)
    _cl = f'참고 기출 {len(_cq)}문항({"·".join(YR(y_) for y_ in _cys)}년 — 경향 집계에서 뺌)' if _cq else 'JB 기출 없음'
    trow += f'<tr class="tsl tnone"><th>{esc(p_)}</th><td colspan="5">{esc(_cl)} — 담당 강의: {esc(" · ".join(_ls))} · 정리본(수업자료)으로 대비</td></tr>'
    if _nt: trow += f'<tr class="tnote"><td colspan="6"><small>※ {esc(_nt)}</small></td></tr>'
    psum += f'<li><span class="tsl">{esc(p_)} · {esc(_cl)} — {esc(" · ".join(_ls))}</span></li>'
# 📌 전략: 모든 교수에 공통인 항목은 '공통:' 한 줄, 나머지 항목도 문장은 한 번만 쓰고 해당 교수를 뒤에
def strat_list(items, top=4):
    """📌 전략 목록(V05) — 한 줄에 전략 하나(본문 글자) + 교수 꼬리표(작은 회색). 위 top개만, 나머지는 '+N 더 보기'"""
    li = lambda x, ps: f'<li><span class="sx">{x}</span>{(" <i>" + esc("·".join(ps)) + "</i>") if ps else ""}</li>'
    h = '<ul class="tsl2">' + ''.join(li(x, ps) for x, ps in items[:top]) + '</ul>'
    if len(items) > top: h += f'<details class="smore"><summary>+{len(items) - top} 더 보기</summary><ul class="tsl2">' + ''.join(li(x, ps) for x, ps in items[top:]) + '</ul></details>'
    return h
_sitems = [(x, ['공통']) for x in SCOMMON] + [(esc(x), ps) for x, ps in sorted(SUSE.items(), key=lambda kv: -len(kv[1]))]
strat_html = strat_list(_sitems) if _sitems else ''
PRATIO = [r_ for r_ in (trend.latest_ratio(PSM[p_]) for p_ in PCUR) if r_ is not None]
trends_html = (f'<section class="ptrend sh4"><h2 class="hh">교수별 출제 경향 <small>짤 = 이전 해에 한 번이라도 나온 문제 · 탈 = 그 해 처음</small></h2><div class="tscroll"><table class="ttab"><thead><tr><th>교수</th><th>최근 해</th><th>짤 / 탈</th><th>유형</th><th>짤 / 문항</th><th>탈의 성격 · 형식</th></tr></thead><tbody>{trow}</tbody></table></div>'   # ux4 B3-3 문장 목록 → 표(행 = 최근 2개 시험 해에 문항이 있는 교수)
               + (f'<div class="tstrat"><div class="tsh">📌 공부 전략</div>{strat_html}</div>' if strat_html else '')
               + f'<details class="trd"><summary>연도별 문항 수·짤/탈 세부 보기{(" · 예전 담당 " + esc("·".join(POLD))) if POLD else ""}</summary><div class="tscroll"><table class="cmp trendtbl"><thead><tr><th style="width:15%">교수</th><th style="width:40%">연도별 문항 · 짤/탈</th><th>경향</th></tr></thead><tbody>{prow}</tbody></table></div><div class="small" style="margin-top:6px">{esc(MENT_ALL)}</div></details></section>')
if STUB: trends_html = ''   # 11-10 빈 과목 — 과목 홈 '교수별 출제 경향' 절 없음('- · JB 기출 없음 — 담당 강의: 강의자료 대기' 줄)
top = [{'id': q['id'], 'yrs': q['yrs'], 'short': short_top(q), 'prof': prof_main(q), 'pfh': prof_inline(q), 'lk': q['lk']} for q in sorted([q for q in Q if q['tier'] != 'C' and len(q['yrs']) >= 2], key=lambda q: (-len(q['yrs']), -q['yrs'][0]))]
lect = []; KEYLONG = {}; MEMTIP = {}
def fsrc_short(f):
    """강의 틀 첫 줄(V11) — '26년도 슬라이드 · 75쪽'처럼 짧게. 파일 이름·자료 안내는 눌러서 펼침"""
    m = re.search(r'\((\d{2})년도[^,)]*,\s*(\d+)\s*쪽', f or '')
    return f'{m.group(1)}년도 강의자료 · {m.group(2)}쪽 ▸' if m else '출처 ▸'
for L in LEC:
    k = L['k']; cards = []; rows = []; grps = []; curg = None; outline = []
    def gdisp(g): return g.replace('★', '⭐' if any(c2['jb'] or any(t_ == 'E' for t_, _ in c2['body']) for c2 in L['cards'] if c2['grp'] == g) else '💬') if g and '★' in g else g   # 10-23 분류 ★ → 화면 ⭐/💬(data-grp·기록 키는 원고 글자)
    for j, c in enumerate(L['cards']):
        ch, mx, ids, lab, row = lec_card(L, j, c)
        if c['grp'] != curg:
            curg = c['grp']; grps.append(curg)
            _gd = gdisp(curg)
            cards.append(f'<h3 class="gdiv" data-grp="{esc(curg)}"><span>{esc(_gd)}</span></h3>'); outline.append(f'<div class="og">{esc(_gd)}</div>')
            rows.append(f'<tr class="grow" data-grp="{esc(curg)}"><td colspan="5">{esc(_gd)}</td></tr>')
        cards.append(ch); rows.append(row)
        ys = sorted({y for x in ids for y in QMAP[x]['yrs']}, reverse=True)
        outline.append(f'<button class="ol {heat(mx)}" data-scroll="t-{k}-{j}" title="{esc(lecparse._plain(c["gist"]))}"><b>{j+1}</b><span class="ot">{esc(re.sub(r"\s*\((?:\d{2}[·,~\s]*)+\)\s*$", "", c["ko"]) or c["ko"])}{"<i class=o26></i>" if c.get("u26") else ""}{"<i class=o26e></i>" if c.get("e26") else ""}</span><span class="og2">{lecparse.inline(c["gist"], ctx)}</span>{("<span class=oy><i>기출</i> " + ylab(ys) + "</span>") if ys else ""}</button>')
    jb_ids = sorted([q['id'] for q in Q if q['tier'] != 'C' and q['lk'] == k], key=lambda i: (-len(QMAP[i]['yrs']), -(QMAP[i]['yrs'][0] if QMAP[i]['yrs'] else 0)))
    if k in getattr(S, 'XREF_LECS', ()):   # 10-17 교과서처럼 기출을 직접 갖지 않는 참고 강의 — 기출 탭 = 카드 ⭐·jb=가 가리키는 기출(그 문항의 원래 강의는 그대로)
        _xr = [i for c_ in L['cards'] for i in list(c_['jb']) + [x for b_ in c_['body'] if b_[0] == 'E' for x in b_[1][0]] if i in QMAP and QMAP[i]['tier'] != 'C']
        jb_ids += sorted(dict.fromkeys(i for i in _xr if i not in jb_ids), key=lambda i: (-len(QMAP[i]['yrs']), -(QMAP[i]['yrs'][0] if QMAP[i]['yrs'] else 0)))
    flow = ''.join(f'<span class="fl">{lecparse.inline(x.strip(), ctx).replace("⭐", "<span class=fst>⭐</span>")}</span>' for x in L['map'].replace('★', '⭐').split('→')) if L['map'] else ''   # 10-23 별 통일 — 흐름의 ★(시험 핵심 표시) = ⭐(글자 폭이 넓어 .fst로 조금 작게 — 틀 높이 그대로)
    LQ = [q for q in Q if q['tier'] != 'C' and q['lk'] == k and q.get('st')]
    if k in getattr(S, 'XREF_LECS', ()):   # 10-17 참고 강의(교과서)는 ⭐로 건 기출 중 이 강의 교수가 낸 것으로 경향(다른 교수 문항은 기출 탭에만)
        _lp = {x.strip().split('(')[0] for x in re.split(r'[·,/]', L['prof'] or '') if x.strip()}
        LQ = [QMAP[i] for i in jb_ids if QMAP[i].get('st') and (not _lp or _lp & {p_ for _, p_ in yp_of(QMAP[i])})]
    SM = trend.summarize(LQ); ttxt, tstrat = trend.tendency_text(SM, L['title'])
    tal_list = ''
    for q in sorted(LQ, key=lambda q: -q['st']['latest']['y']):
        a = q['st']['latest']
        if a['kind'] == '탈': tal_list += f'<li><button class="jbchip" data-go="{q["id"]}">{YR(a["y"])}</button> {esc(q["short"][:44])} <span class="small">— {a["tal"]}{" · 교수 강조" if a.get("emph") else ""} · {esc(q["st"]["fmt"])}</span></li>'
    pk_ = re.split(r'[(·,/]', L['prof'])[0].strip()
    strat_ = PSTRAT.get(pk_) or tstrat
    trend_html = (f'<details class="trend"><summary><b>출제 경향</b> <span class="tsl">{esc(trend.short_line(SM) if SM or not sum(1 for q_ in Q if q_['tier'] == 'C' and q_['lk'] == k) else '현 교수 기출 없음 · 참고 기출 ' + str(sum(1 for q_ in Q if q_['tier'] == 'C' and q_['lk'] == k)) + '문항(옛 교수·다른 쿼터 — 기출 탭)')}</span></summary><div class="small tnote">JB 자료에서 산출 — 짤 = 이전 해에 한 번이라도 나온 문제, 탈 = 그 해 처음</div><div class="yrow">{trend.years_html(SM)}</div><div class="ttxt tlines">{"".join(f"<div>{x}</div>" for x in ttxt.split(" / "))}</div>{("<details class=tald><summary>탈 문항 목록 — 어디서 새로 냈나</summary><ul>" + tal_list + "</ul></details>") if tal_list else ""}'
                  + (f'<div class="small">이 강의 기출만으로 본 전략: {tstrat}</div>' if strat_ != tstrat else '') + f'</details><div class="tstr"><div class="tsh">📌 공부 전략{(" (" + esc(pk_) + ")") if strat_ != tstrat else ""}</div>{strat_list([(x.strip(), []) for x in strat_.split(" · ") if x.strip()], 3)}</div>')
    if STUB: trend_html = ''   # 11-10 빈 과목 — 기출이 없는데 '기출은 전부 풀되 … 다음 해의 짤 후보'·'첫 해의 기출만 있어' 글이 나가던 것
    top_ids = sorted(jb_ids + [q['id'] for q in Q if q['tier'] == 'C' and q['lk'] == k], key=lambda i: (QMAP[i]['tier'] != 'A', -len(QMAP[i]['yrs']), -(QMAP[i]['yrs'][0] if QMAP[i]['yrs'] else 0)))[:8]
    def ltop_li(n_, i):   # ux2 D11 '연결 카드 국문 제목 — 문제 요지' · 줄 = 그 카드로(data-cj) · 연도 칩 = JB
        cj = next((j_ for j_, c_ in enumerate(L['cards']) if Q2CARD.get(i) == (k, j_)), None)
        if cj is None: cj = next((j_ for j_, c_ in enumerate(L['cards']) if i in c_['jb'] or any(b_[0] == 'E' and i in b_[1][0] for b_ in c_['body'])), None)
        et = None
        if cj is not None:
            et = next((lecparse.exam_q(b_[1][1]) for b_ in L['cards'][cj]['body'] if b_[0] == 'E' and i in b_[1][0]), None)
        g = q_gist(et or QMAP[i]['short'])
        if not g and not et: g = q_gist(short_clean(QMAP[i]['short']))
        ti = (re.sub(r'\s*\((?:\d{2}[·,~\s]*)+\)\s*$', '', L['cards'][cj]['ko']) or L['cards'][cj]['ko']) if cj is not None else ''
        body = (f'<b>{esc(ti)}</b>' + (f' — {esc(g)}' if g else '')) if ti else esc(g or short_clean(QMAP[i]['short']))
        return f'<li{" class=tmore" if n_ >= 5 else ""}{(" data-cj=" + chr(34) + str(cj) + chr(34)) if cj is not None else ""}>{ychips([i])} <span class="tq">{body}</span></li>'
    ltop = ''.join(ltop_li(n_, i) for n_, i in enumerate(top_ids))
    NH = [x for n in L['notes'] for x in split_note(n) if HINT_RE.search(x)]; NO = [x for n in L['notes'] for x in split_note(n) if not HINT_RE.search(x)]
    ucards = [(j_, c_) for j_, c_ in enumerate(L['cards']) if c_.get('u26')]
    ecards = [(j_, c_) for j_, c_ in enumerate(L['cards']) if c_.get('e26')]   # 10-10 26 수업 강조 카드
    new26 = any(re.match(r'\s*26 새 강의', lecparse._plain(x)) for x in L.get('upd') or [])   # 10-10 사용자 C안 — 26에 새로 생긴 강의: @UPD '26 새 강의 …' 줄 + 과목 홈 강의 카드 'NEW 26 강의' 칩   # 10-09 사용자 '25년도 자료에 비해 26년도 자료에서 변동사항 … 사라진 페이지 또는 특히 26년도 올해 추가된 페이지나 추가된 내용은 꼭!! 강조'
    ulabs = [re.split(r'\s*[:：]', lecparse._plain(x), 1)[0].strip() for x in L.get('upd') or []]; ulabs = [x for x in ulabs if 0 < len(x) <= 16][:4]
    usum = ' · '.join(ulabs + ([f'26 새 내용 카드 {len(ucards)}장'] if ucards else []) + ([f'26 강조 카드 {len(ecards)}장'] if ecards else []))
    tmp25 = any(re.match(r'\s*25 자료 임시', lecparse._plain(x)) for x in L.get('upd') or [])   # 12-12 25 임시본(26 자료가 아직 없는 강의 — RULES 14 b): 알약 글 '25 → 26 바뀐 점' 대신 '25 자료 임시본'(26이 없는데 바뀐 점이라 읽히지 않게)
    upd_html = (f'<details class="co c-upd"><summary class="ct">{"25 자료 임시본" if tmp25 else "25 → 26 바뀐 점"} <span class="usum">{esc(usum)}</span><span class="umore">펼치기 ▸</span></summary>' + ''.join(f'<div class="fu">{lecparse.inline(x, ctx)}</div>' for x in L.get('upd') or [])
                + (f'<div class="fu fuc"><b>26 새 내용이 있는 카드</b> ' + ''.join(f'<button class="ucj noann" data-scroll="t-{k}-{j_}" title="{esc(c_["en"])}">{j_ + 1} {esc(re.sub(r"\s*\((?:\d{2}[·,~\s]*)+\)\s*$", "", c_["ko"]) or c_["en"])}</button>' for j_, c_ in ucards) + '</div>' if ucards else '')
                + (f'<div class="fu fuc fue"><b>26 수업 강조가 있는 카드</b> ' + ''.join(f'<button class="ucj ecj noann" data-scroll="t-{k}-{j_}" title="{esc(c_["en"])}">{j_ + 1} {esc(re.sub(r"\s*\((?:\d{2}[·,~\s]*)+\)\s*$", "", c_["ko"]) or c_["en"])}</button>' for j_, c_ in ecards) + '</div>' if ecards else '')
                + '<div class="small fun">초록 <span class="u26 demo">NEW 26</span> = 26년도 자료(PPT)에 새로 생기거나 바뀐 내용 · 보라 <span class="u26 e26 demo">26 강조</span> = 26년도 수업에서 교수님이 강조·시험 예고(25에도 강조했으면 <span class="also25">(25년도에도 강조함)</span>)' + ('' if _QQ4 else ' · 회색 <span class="gone26">(26에서 빠짐)</span> = 25 자료에만 있던 내용(시험 대비로 남김)') + '</div></details>') if (L.get('upd') or ucards or ecards) else ''   # 10-09 접힌 한 줄(강의 틀 한 화면 — ux_u24) · 누르면 펼침
    hint_html = f'<div class="co c-prof fhint"><div class="ct">📣 교수님 예고·강조</div>{"".join(f"<div class=fh>{lecparse.inline(x, ctx)}</div>" for x in NH)}</div>' if NH else ''
    gp = '<div class="pills noann" id="grppills"><button class="tg on" data-grp="">전체</button>' + ''.join(f'<button class="tg" data-grp="{esc(g)}">{esc(gdisp(g))}</button>' for g in grps) + '<span class="sp"></span><span class="rvsort" title="복습 보기 정렬"><button class="tg on" data-rvs="">강의 순</button><button class="tg" data-rvs="n">기출 많은 순</button><button class="tg" data-rvs="x">몰라요·✓ 안 한 것 먼저</button></span><span class="rvleg">카드 [알아요○][몰라요✕] → ‘몰라요·✓ 안 한 것 먼저’ 정렬 · ✓ = 다 봄 · 🔁 오늘 복습은 JB 채점 기준</span><button class="tg" data-filt="unread" title="✓ 다 봄 표시한 카드 숨기기">안 본 카드만</button><button class="tg" data-filt="jb" title="⭐ 기출이 걸린 카드만">⭐ 기출 카드만</button><button class="tg" data-filt="rep2" title="2회 이상 나온 기출이 걸린 카드만">2회↑만</button><button class="tg" data-filt="mine" title="내 형광펜·빈칸이 있는 카드만">내 표시만</button>' + ('<button class="tg u26f" data-filt="u26" title="26년도 자료에서 새로 생기거나 바뀐 내용이 있는 카드만">🆕 26 바뀐 카드만</button>' if ucards else '') + ('<button class="tg e26f" data-filt="e26" title="26년도 수업에서 교수님이 강조·시험 예고한 내용이 있는 카드만">26 강조 카드만</button>' if ecards else '') + '<details class="pmore"><summary class="tg" title="보기 설정 — ✓하면 접기 · 압축 보기 · 모두 펼치기/접기">⋯</summary><div class="pmenu"><button class="tg" id="lautofold" title="✓(이해함)을 누르면 그 카드를 접고 다음 카드로">✓하면 접기</button><button class="tg" id="lcond" title="🔑 핵심·⭐ 시험포인트·⚡ 암기 줄만 남김">압축 보기</button><button class="tg" id="lexfirst" title="⭐ 시험포인트를 🔑 핵심 바로 뒤에 (모든 강의)">⭐ 먼저</button><div class="pseg" title="빨간 글씨 — 시험 핵심만(🔑·⭐·⚡에도 나오는 것) · 전부"><b>빨강</b><button class="tg" data-redm="core">시험 핵심만</button><button class="tg" data-redm="all">전부</button></div><div class="pseg" title="카드 그림 (I로 바꾸기)"><b>그림</b><button class="tg" data-figm="big">크게</button><button class="tg" data-figm="small">작게</button><button class="tg" data-figm="hide">숨김</button></div><button class="btn sm" id="lopen">모두 펼치기</button><button class="btn sm" id="lclose">모두 접기</button><span class="fsz" title="글자 크기(모든 과목·화면 공통)"><button class="btn sm" id="fsdn" title="글자 작게">A−</button><b id="fsv">100%</b><button class="btn sm" id="fsup" title="글자 크게">A+</button></span></div></details></div>'
    head = (f'<section class="frame" data-aid="{aid(k + ":frame")}" data-k="{k}"><div class="frt">이 강의의 틀{upd_html}<button class="frtog noann" data-frtog="1" title="이 강의의 틀 접기/펼치기 (강의마다 기억)"></button></div><div class="fsrc" data-fsrc="1" title="눌러서 출처 전체 보기"><span class="fs0">{fsrc_short(L["file"])}</span><span class="fs1"> — 출처 {esc(L["file"])}{"".join(f" · {lecparse.inline(x, ctx)}" for x in NO)}</span></div>{("<div class=flow>" + flow + "</div>") if flow else ""}{hint_html}{trend_html}<div class="fcols"><div class="outline noann">{"".join(outline)}</div>'
            + ('' if STUB else f'<div class="ftop"><div class="ct">⭐ 많이 나온 순{(" <button class=\'btn sm tmorebtn noann\' data-tmore=1>더 보기 (+" + str(len(top_ids) - 5) + ")</button>") if len(top_ids) > 5 else ""}</div><ol>{ltop}</ol></div>') + f'</div></section>{gp}')
    mgp = ''.join(f'<button class="tg" data-mgrp="{esc(g)}" title="{esc(gdisp(g))}">{esc(gdisp(g))}</button>' for g in grps)
    summ = (f'<div class="pills noann msbar" id="msbar"><span class="pseg"><span class="pglab">보기</span><button class="tg" data-mdense="s" title="세부를 소제목마다 한 줄(시험 핵심어)로">요약</button><button class="tg" data-mdense="f" title="세부 내용 전부">자세히</button></span>'
            f'<span class="pseg"><span class="pglab">주제</span><button class="tg" data-mfilt="">모든 주제</button><button class="tg" data-mfilt="hit" title="기출이 나온 주제만">기출 나온 주제</button><button class="tg" data-mfilt="rep2" title="2회 이상 나온 기출이 걸린 주제만">2회↑만</button></span>'
            f'<span class="pseg mgrp"><button class="tg on" data-mgrp="">모든 묶음</button>{mgp}</span><span class="small mshelp">주제를 누르면 학습 카드로 · 연도 칩은 기출 문제로 · <span class="mshw">열 머리 👁 = 그 열 가리고 떠올리기</span><span class="mshn">칸 이름(🔑 요지·⭐ 시험·⚡ 암기…)의 👁를 누르면 그 칸을 모든 주제에서 가리기</span> · J/K 다음/이전 행</span></div>'
            f'<div class="tblwrap wide msum" data-aid="{aid(k + ":sumt")}" data-alt="{aid(k + ":sum")}"><div class="tscroll"><table class="mtx"><colgroup><col class="c1"><col class="c2"><col class="c3"><col class="c4"><col class="c5"></colgroup><thead><tr><th data-col="topic">주제</th>{"".join(f'<th data-col="{c_}"><span class="thn noann">{n_}</span><span class="tho">{o_}</span></th>' for c_, n_, o_ in (("key", "🔑 요지·핵심", "한 줄 요지 · 🔑 핵심"), ("det", "세부", "세부 내용"), ("ex", "⭐ 시험", "⭐ 기출 — 이렇게 나왔다"), ("mem", "⚡ 암기", "⚡ 암기 줄")))}</tr></thead><tbody>{"".join(rows)}</tbody></table></div></div>')
    mxl = max([len(QMAP[i]['yrs']) for i in jb_ids] or [0])
    recall = [{'t': c.get('en_raw', c['en']), **({'td': c['en']} if c.get('en_raw') else {}), 'h': lecparse.render_recall(x, ctx)} for c in L['cards'] for x in c['recall']]   # t = 기록 키용 원고 제목 · td = 화면 제목(10-23 ★ → ⭐/💬)   # 플래시카드: ' / ' 줄은 <li>로(U28)
    for r_ in recall:   # 10-04 ⚡ 줄 구분 기호(/ ·)·띄어쓰기만 바뀌어도 플래시카드 기록(알아요·몰라요)이 이어지게 — 지난 팩의 같은 줄(기호·공백 뺀 글자가 같음) 키를 ok로 넘김(허브가 옮김)
        tc_ = txt_of(r_['h']); nk_ = 'R:' + L['k'] + ':' + fchash(r_['t'] + '|' + tc_); old_ = [o for o in FCPREV.get((L['k'], fcnorm(r_['t'] + '|' + tc_)), []) if o != nk_]   # 10-07 지금 docs 팩의 자기 줄만 걸리면 '옛 줄 없음'으로 보고 아래 규칙으로
        if not old_:   # 10-05 사용자 '암기 … 구조화' — ⚡ 줄을 합치거나 라벨(장점:·단점:)을 붙여도: 같은 카드의 옛 줄 글자가 새 줄 안에 통째로 들어 있으면(기호·번호·공백 무시) 그 기록을 넘김
            nb_ = fcnorm(tc_)
            for ob_, ks_ in FCBODY.get((L['k'], fcnorm(r_['t'])), []):
                if ks_[0] != nk_ and len(ob_) >= 10 and (ob_ in nb_ or (len(nb_) >= 10 and nb_ in ob_)): old_ = old_ + ks_
            if not old_ and len(nb_) >= 10:   # 줄을 쪼개거나 라벨을 가운데 넣은 줄: 글자 두 개씩 겹침(Dice) 0.6↑인 옛 줄 하나
                bg = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
                B = bg(nb_); best = max(((2 * len(B & bg(ob_)) / (len(B) + len(bg(ob_)) or 1), ks_) for ob_, ks_ in FCBODY.get((L['k'], fcnorm(r_['t'])), []) if len(ob_) >= 10 and ks_[0] != nk_), default=(0, []), key=lambda z: z[0])
                if best[0] >= 0.6: old_ = old_ + best[1]
            if not old_:   # 10-07 사용자 '번호 항목은 원문 풀 워딩' — 낱말이 길어져도 같은 카드·같은 라벨(콜론 앞)·같은 번호 개수의 옛 줄이면 기록을 넘김
                def lab_(h):   # 라벨 = 화면의 굵은 머리(b.mlab · span.klh — 콜론은 화면에서 빠지기도 함) 또는 글자 머리 '…:'
                    t = txt_of(h); m = re.match(r'^(?:<li>)?<(?:b class="mlab"|span class="klh")>(.*?)</(?:b|span)>', h)
                    l = fcnorm(txt_of(m.group(1))) if m else (lambda m2: fcnorm(m2.group(1)) if m2 else None)(re.match(r'^([^:：]{1,40})[:：]', t))
                    return (l, len(re.findall('[①-⑳]', t))) if l else None
                nl_ = lab_(r_['h'])
                if nl_ and nl_[1] >= 2:
                    cand = {ks_[0]: ks_ for ob_, ks_, oh_ in FCBODY3.get((L['k'], fcnorm(r_['t'])), []) if lab_(oh_) == nl_ and ks_[0] != nk_}   # 지금 docs 팩의 자기 줄은 빼고(배포 팩과 겹침)
                    if len(cand) == 1: old_ = old_ + list(cand.values())[0]
        if True:   # 10-08 구조 정돈(앞 규칙과 상관없이 늘 봄 — 지난 빌드가 넘긴 키가 있어도): 두 ⚡ 줄을 합치며 조각 사이에 다른 조각이 끼어도 — 옛 줄의 ' / ' 조각(맨 바깥 li)이 모두 새 줄 안에 있으면 기록을 넘김
            for ob_, ks_, oh_ in FCBODY3.get((L['k'], fcnorm(r_['t'])), []):
                tops_ = [fcnorm(txt_of(h_)) for h_ in _top_pieces(oh_)]
                if ks_[0] != nk_ and ks_[0] not in old_ and len(tops_) >= 2 and all(len(x) >= 4 and x in fcnorm(tc_) for x in tops_): old_ = old_ + ks_
        ok_ = [o for o in dict.fromkeys(old_) if o != nk_]
        if ok_: r_['ok'] = ok_[:12]
    lcards = [[AIDS[(k, j_)], j_ + 1, c_['ko'], len({x for x in c_['jb'] if x in QMAP} | {x for b_ in c_['body'] if b_[0] == 'E' for x in b_[1][0] if x in QMAP}), (1 if c_.get('u26') else 0) | (2 if c_.get('e26') else 0) | (4 if c_.get('gone') == 'all' else 8 if c_.get('gone') == 'part' else 0)] for j_, c_ in enumerate(L['cards'])]   # 미니바·사이드바 카드 목록 [aid, 번호, 국문 제목, 기출 수, 26 표시(1 = NEW 26 · 2 = 26 강조 — 10-10 사용자 '메뉴탭에서 … 별표 … 옆에 조그맣게 26 new랑 26 강조')]
    lect.append({'k': k, 'title': L['title'], 'cards': lcards, 'prof': L['prof'], 'yr': L['yr'], 'file': L['file'], 'nsec': len(L['cards']), 'wip': 1 if L.get('wip') else 0, 'aids': [[AIDS[(k, j_)]] + card_alt(k, j_).split(' ') for j_, c_ in enumerate(L['cards'])], 'heat': heat(mxl), 'hot': mxl >= 3, 'head': head, 'learn': ''.join(cards), 'sum': summ,
                 'oldTitles': {o['aid']: ' · '.join(x for x in (o.get('en', ''), o.get('ko', '')) if x) for o in LOCK.get(k, []) if o.get('aid') and o['aid'] not in {AIDS[(k, j_)] for j_ in range(len(L['cards']))}},
                 'jb': jb_ids + sorted([q['id'] for q in Q if q['tier'] == 'C' and q['lk'] == k], key=lambda i: (-len(QMAP[i]['yrs']), -(QMAP[i]['yrs'][0] if QMAP[i]['yrs'] else 0))), 'pred': [i for i, p in enumerate(PRED) if p['k'] == k and p.get('x') != '1' and not p.get('fn')], 'parch': [i for i, p in enumerate(PRED) if p['k'] == k and p.get('x') == '1' and not p.get('fn')], 'tbl': [], 'recall': recall, 'tline': '' if STUB else trend.short_line(SM), 'tstrat': '' if STUB else tstrat, 'tip': ' · '.join(L.get('tip') or []), 'upd': len(ucards), 'emp': len(ecards), 'new26': new26, 'hint': cut_hint(' '.join(x for n in L['notes'] for x in split_note(n) if HINT_RE.search(x)))})

print('⭐ 시험포인트 구조화(ux2 D04):', f'{lecparse.EXAM_N[0]}/{lecparse.EXAM_N[1]}줄')
print('🔑 줄 나누기(ux3 N1 key_lines):', f'상자·칸 {lecparse.KL[0]} · 새 구조 {lecparse.KL[1]} · 글자가 달라 옛 렌더로 되돌림 {lecparse.KL[2]}')
if lecparse.KL[2]: print('  ⚠ key_lines 되돌림이 있음 — tools/check_lec.py로 확인')
print('요지 → 흐름(ux3 fix flow V07 gist_html):', f'요지 {lecparse.GK[0]} · 단계 흐름 {lecparse.GK[1]}')
print('🔑 180자 초과 카드(상자 밖으로 나눔 대상):', ' · '.join(f'{L_["k"]} {KEYLONG.get(L_["k"], 0)}' for L_ in LEC))
# ---- 비교표(칸 안의 ' / ' 나열을 줄 단위로)
tables = []; cur = None
for line in open(DIR + '/tables.txt', encoding='utf-8'):
    line = line.rstrip('\n')
    if line.startswith('#TBL'):
        p = [x.strip() for x in line[4:].split('|')]; cur = {'title': p[0], 'k': '', 'src': '', 'head': [], 'rows': [], 'notes': []}
        for x in p[1:]:
            if x.startswith('k='): cur['k'] = x[2:]
            elif x.startswith('src='): cur['src'] = lecparse.inline(x[4:], ctx)
            elif x.replace(' ', '') == 'sum=1': cur['sum'] = 1   # ux2 E05 의미 축 전체정리표 → 정리표 탭 맨 위(비교표에는 싣지 않음)
        tables.append(cur)
    elif line.startswith('H:') and cur:
        hh = [lecparse.inline(hcell(c.strip()), ctx) for c in line[2:].split('|')]
        while hh and not hh[-1]: hh.pop()
        cur['head'] = hh; cur['ncol'] = ncols([c.strip() for c in line[2:].split('|')])
    elif line.startswith('R:') and cur:
        rr = [c.strip() for c in line[2:].split('|')]
        while len(rr) > len(cur['head']) and not rr[-1]: rr.pop()
        cur['rows'].append(rr)
    elif line.startswith('N:') and cur: cur['notes'].append(lecparse.inline(line[2:].strip(), ctx))
# 12-05 사용자 '병리 … 정리표와 비교표 … 조직이나 임상사진도 적절하게 … 그것만 보고도 공부' — 표 칸 그림: `{f:KEY:쪽}` · `{f:KEY:쪽@x0,y0,x1,y1}`(쪽 그림의 그 부분만 — % 좌표) · 끝에 `=설명`(칸 구분 글자 | 는 못 씀)
#   → 작은 그림(.tfig — 누르면 그 쪽 전체가 크게) · 글자는 표시 대상 아님(noann) · 그림 파일은 쪽 그림 그대로(자른 파일을 따로 만들지 않고 CSS로 그 부분만 보임)
TFIG = re.compile(r'\{f:([A-Z0-9]+):(\d+)(?:@([\d.]+),([\d.]+),([\d.]+),([\d.]+))?(?:=([^{}|]*))?\}')
def _tfig(m):
    k2, p = m.group(1), int(m.group(2)); ctx['cited'].add((k2, p)); ctx['figs'].add((k2, p))
    wh = img_dims(f'{k2}-{p}') or (740, 555); lab_ = getattr(S, 'PAGE_LABEL', {}).get(k2, 'p.'); cap = (m.group(7) or '').strip()
    fc = f'<figcaption><b>{lab_}{p}</b>{(" · " + esc(cap)) if cap else ""}</figcaption>'
    if m.group(3) is None:
        return f'<figure class="tfig noann" data-fig="{k2}-{p}"><img data-img="{k2}-{p}" alt="" width="{wh[0]}" height="{wh[1]}" loading="lazy" decoding="async">{fc}</figure>'
    x0, y0, x1, y1 = (max(0.0, min(100.0, float(v))) for v in m.group(3, 4, 5, 6)); w_, h_ = max(1.0, x1 - x0), max(1.0, y1 - y0)
    ar = (w_ * wh[0]) / (h_ * wh[1])   # 잘라 보이는 부분의 가로/세로
    return (f'<figure class="tfig tcrop{" ttall" if ar < 0.85 else (" twide" if ar > 2.2 else "")} noann" data-fig="{k2}-{p}"><span class="tcw" style="aspect-ratio:{ar:.4f}"><img data-img="{k2}-{p}" alt="" loading="lazy" decoding="async" '
            f'style="width:{10000 / w_:.2f}%;margin-left:{-100 * x0 / w_:.2f}%;margin-top:{-100 * y0 * wh[1] / (w_ * wh[0]):.2f}%"></span>{fc}</figure>')
def cell(c):
    if c.strip() == '해당 없음': return '<span class="na" title="해당 없음">해당 없음</span>'   # ux2 fixB VIS13 빈 칸 표기 통일 — 글자(textContent)는 그대로, 화면은 '—'(CSS)
    figs_ = []
    def _take(m): figs_.append(m); return ''
    c = TFIG.sub(_take, c).strip() if '{f:' in c else c
    if figs_: c = re.sub(r'^(?:[/·]\s*)+|(?:\s*[/·])+$', '', c).strip()   # 12-10 사진을 떼어 낸 뒤 칸 글 머리·끝에 홀로 남는 ' / '·' · '(화면에 '/ p.11-13'으로 보이던 것 — 새 총정리표 '사진 / 쪽' 칸)
    fh = ('<div class="tfigs noann">' + ''.join(_tfig(m) for m in figs_) + '</div>') if figs_ else ''
    if figs_ and not c: return fh
    parts = lecparse._rebalance(lecparse.split_top(c, ' / '))   # 괄호·{r:…} 안의 ' / '는 나누지 않고, 조각을 넘는 표시는 짝을 맞춤
    # 12-09 사용자 '정리표가 … 너무 줄바꿈 없어서 읽기 쉽지 않아' — 칸 안 ①②③ 나열(차례대로 · 괄호·{…} 밖)은 번호마다 한 줄(글자는 그대로 — 원고는 안 바꿈)
    lines = []
    for x in parts:
        e = _cell_enum(x)
        if e: lines += [(y, 'ci cin' if y[:1] in CIRC_ALL20 else ('ci cit' if len(parts) == 1 else 'ci')) for y in e]
        else: lines.append((x, 'ci'))
    if len(lines) <= 1: return lecparse.inline(c, ctx) + fh
    return ''.join(f'<div class="{k}">{lecparse.inline(x, ctx)}</div>' for x, k in lines) + fh
CIRC_ALL20 = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'
def _cell_enum(x):
    """칸 글 x에서 ①②③…이 차례대로(①부터 · 앞이 빈칸이거나 맨 앞 · 괄호·{…}·[[…]] 밖) 2개 이상이면 [머리말?, ① …, ② …] — 아니면 None. 짧은 나열(① A ② B ③ C)은 한 줄 그대로."""
    pos = []; want = 0; dp = 0; par = 0; sq = 0
    for i, ch in enumerate(x):
        if ch == '{': dp += 1
        elif ch == '}': dp = max(0, dp - 1)
        elif ch == '(': par += 1
        elif ch == ')': par = max(0, par - 1)
        elif ch == '[': sq += 1
        elif ch == ']': sq = max(0, sq - 1)
        elif want < 20 and ch == CIRC_ALL20[want] and not dp and not par and not sq and (i == 0 or x[i - 1] == ' ') and not (i + 1 < len(x) and x[i + 1] in CIRC_ALL20):
            pos.append(i); want += 1
    if len(pos) < 2: return None
    its = [x[a:b].strip() for a, b in zip(pos, pos[1:] + [len(x)])]; head = x[:pos[0]].strip()
    pl = [len(lecparse._plain(re.sub(r'\[\[[^\]]*\]\]', '', y))) for y in its]
    if max(pl) <= 12 and sum(pl) <= 52: return None   # 낱말 나열은 한 줄이 더 읽기 좋음
    if len(its) == 2 and sum(pl) < 40: return None
    out = lecparse._rebalance(([head] if head else []) + its)
    return out if len(out) == len(its) + (1 if head else 0) else None
def cell0(c):
    """12-08 표 첫 칸(행 머리 — 영상 표의 '병소' 칸)에도 표 칸 그림 — 글은 옛 그대로 inline, 그림은 뒤에(첫 칸은 ' / ' 줄 나눔을 하지 않던 그대로)"""
    if '{f:' not in c: return lecparse.inline(c, ctx)
    figs_ = []
    def _take(m): figs_.append(m); return ''
    c = TFIG.sub(_take, c).strip()
    return (lecparse.inline(c, ctx) if c else '') + '<div class="tfigs noann">' + ''.join(_tfig(m) for m in figs_) + '</div>'
CITE1 = re.compile(r'<button class="cite" data-k="([A-Z0-9]+)" data-p="(\d+)">([^<]*?) p\.\d+</button>')
def merge_cites(h):
    """같은 강의의 연속 인용 칩(사이에 공백·쉼표·가운뎃점만)을 하나로: '강의 p.17–21'(이어진 쪽) · 'p.17·19·21'"""
    def run(m):
        cs = CITE1.findall(m.group(0))
        if len({k for k, _, _ in cs}) != 1: return m.group(0)
        ps = [int(p_) for _, p_, _ in cs]
        lab = f'{ps[0]}–{ps[-1]}' if ps == list(range(ps[0], ps[0] + len(ps))) else '·'.join(map(str, ps))
        return f'<button class="cite" data-k="{cs[0][0]}" data-p="{ps[0]}" data-pp="{",".join(map(str, ps))}">{cs[0][2]} p.{lab}</button>'
    return re.sub(r'(?:<button class="cite" data-k="([A-Z0-9]+)" data-p="\d+">[^<]*?</button>)(?:[\s,·]*<button class="cite" data-k="\1" data-p="\d+">[^<]*?</button>)+', run, h)
tables = [t for t in tables if t['k'] not in SKIPL]   # 10-17 JBL_SKIP_LECS
TBL = []
for i, t in enumerate(tables):
    head = ''.join(f'<th>{re.sub(r"^(\s*)★(?=\s*시험)", r"\1⭐", c)}</th>' for c in t['head'])   # 10-23 ⭐ = 기출 — 원고 표 머리 '★ 시험' → 화면 ⭐(열 가리기 키는 셸 covName이 ★로 맞춤)
    sm_ = t.get('sum'); nc_ = max([len(r) for r in t['rows']] + [len(t['head'])])
    body = ''.join('<tr>' + ''.join((f'<th>{cell0(c)}</th>' if j == 0 else f'<td{(" class=" + chr(34) + " ".join(x_ for x_ in ("keycell" if sm_ and j == nc_ - 1 else "", "ncol" if j in t.get("ncol", ()) else "") if x_) + chr(34)) if (sm_ and j == nc_ - 1) or j in t.get("ncol", ()) else ""}>{cell(c)}</td>') for j, c in enumerate(r)) + '</tr>' for r in t['rows'])
    nj_ = len(set(re.findall(r'\{jb:([^}]+)\}', ' '.join(c for r in t['rows'] for c in r))) & set(QMAP))   # ux2 E09 표 안 기출 연결 수
    TBL.append({'k': t['k'], 'nj': nj_, **({'sum': 1} if sm_ else {}), 'html': merge_cites(f'<div class="tblwrap{" stbl" if sm_ else ""}" data-aid="{aid("T:" + slug(t["title"]))}" data-alt="{aid("T%d" % i)}" data-nj="{nj_}"><div class="tbt serif">{esc(t["title"])}</div><div class="tscroll"><table class="cmp{" stbl" if sm_ else ""}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>{"".join(f"<div class=note>{n}</div>" for n in t["notes"])}<div class="pgrow"><span class="small">출처</span>{t["src"]}</div></div>')})
for L in lect: L['tbl'] = [i for i, t in enumerate(TBL) if t['k'] == L['k'] and not t.get('sum')]; L['sumt'] = [i for i, t in enumerate(TBL) if t['k'] == L['k'] and t.get('sum')]

# ---- 예상문제
preds = []
CIRC_ALL = '①②③④⑤⑥⑦⑧⑨⑩'
PQ_PATS = [   # (보기 머리 꼴, 첫 값, 다음 값) — 차례대로 이어지는 것만 · 10-26 원문자 말고도 1) · (1) · A. · ㄱ. 보기(사용자 '문제의 줄바꿈 … 특히 예상문제란에서')
    (re.compile(r'[①-⑩]'), '①', lambda c: CIRC_ALL[CIRC_ALL.index(c) + 1] if CIRC_ALL.index(c) + 1 < len(CIRC_ALL) else None),
    (re.compile(r'(?<![\w.)])(\d{1,2})\)(?=\s)'), '1', lambda c: str(int(c) + 1)),
    (re.compile(r'\((\d{1,2})\)(?=\s)'), '1', lambda c: str(int(c) + 1)),
    (re.compile(r'(?<![\w.])(\d{1,2})\.(?=\s)'), '1', lambda c: str(int(c) + 1)),   # '1. ( ) 2. ( )' — 소수점(2.5)은 뒤가 공백이 아니라 빠짐
    (re.compile(r'(?<![\w.])([A-E])[.)](?=\s)'), 'A', lambda c: chr(ord(c) + 1)),
    (re.compile(r'(?<![\w.가-힣])([ㄱ-ㅎ])[.)](?=\s)'), 'ㄱ', lambda c: 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'[min(13, 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'.index(c) + 1)] if c in 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ' else None)]
def pq_lines(h):
    """ux2 F10 예상문제 보기(①~⑩ · 10-26 1)·(1)·A.·ㄱ.도 — 차례대로·앞이 공백인 것) 앞에서 줄바꿈 — 발문 .ln.q1 + 보기 .ln.li. 글자 그대로(나눈 자리의 공백은 앞 줄 끝에 남음) · 인용 버튼 안 글자는 건너뜀"""
    best = []
    for rx, first, nxt in PQ_PATS:   # 꼴마다 세어 가장 길게 이어지는 꼴로('1) ① Esthetics 2) ② …'는 1)·2)가 보기 — ESTH VEN)
        pos, want, inb, last = [], first, 0, 0
        for m in re.finditer(r'<[^>]+>|' + rx.pattern, h):
            t = m.group(0)
            if t.startswith('<'): inb += 1 if re.match(r'<button\b', t) else (-1 if t == '</button>' else 0); continue
            key = m.group(m.lastindex) if m.lastindex else t
            if inb or want is None or key != want or (m.start() and h[m.start() - 1] not in ' \n') or re.search(r'\(\s*$', h[max(0, m.start() - 3):m.start()]): continue   # '( ① )' 빈칸 자리표는 보기 아님
            pos.append(m.start()); want = nxt(key)
        if len(pos) > len(best): best = pos
    pos = best
    if len(pos) < 2: return h
    parts = [h[:pos[0]]] + [h[a:b] for a, b in zip(pos, pos[1:] + [len(h)])]
    return (f'<div class="ln q1">{parts[0]}</div>' if parts[0].strip() else '') + ''.join(f'<div class="ln li">{x}</div>' for x in parts[1:])
# 10-26 예상 답 줄 — 최상위 ' / ' = 줄 · 한 줄 안 ' · '로 이은 보기 풀이(①… · ③ = … · 2) ×…)·필기·기출 함정은 줄을 나눔 · 번호 목록(①②③… 차례대로·내용 있음)만 목록으로
#   (옛 render_block은 '①②③은 12조 ②, ① 단서, ③ 그대로'처럼 차례가 아닌 원문자에서도 줄을 나눠 엉뚱한 곳이 끊겼음 — PHARM RX)
PA_OPT = re.compile(r'^\s*(?:\*\*|==|\{[a-z]:)?\s*(?:[①-⑳]|\d{1,2}\)|\(\d{1,2}\))')
PA_NOTE = re.compile(r'^\s*(?:\{n:|✍|필기|26\s*필기|25\s*필기|기출\s*함정|함정|⚠|\d{2}\s*(?:함정|새\s|강조)|cf\.?\s|참고\s)')
def _pa_enum(x):
    t = lecparse._plain(x); ps = [m.start() for m in re.finditer(r'[①-⑳]', t) if (not m.start() or t[m.start() - 1] in ' (') and not (m.end() < len(t) and t[m.end()] in CIRC_ALL + '⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳')]
    if len(ps) < 3 or t[ps[0]] != '①': return False
    if any(CIRC_ALL.index(t[b]) != CIRC_ALL.index(t[a]) + 1 for a, b in zip(ps, ps[1:]) if t[a] in CIRC_ALL and t[b] in CIRC_ALL): return False
    return all(len(re.sub(r'[\s.,·/;:()]', '', t[a + 1:b])) >= 2 for a, b in zip(ps, ps[1:] + [len(t)]))
PA_HEAD = re.compile(r'^((?:[①-⑳]|\d{1,2}\)|[A-E]\)|[OX○×✗]|T|F)(?:\s*[,·]\s*(?:[①-⑳]|\d{1,2}\)|[A-E]\)))*)\s+—\s+(?=(?:\*\*|==|\{[a-z]:)?\s*(?:[①-⑳]|\d{1,2}\)))')   # '1), 2) — 1) ○ …' = 정답 머리와 첫 보기 풀이는 줄을 나눔
def pred_ans(v, ctx):
    lines = []
    m = PA_HEAD.match(v)
    if m: lines.append(m.group(1)); v = v[m.end():]
    for sg in lecparse.split_top(v, ' / '):
        parts = lecparse.split_top(sg, ' · ')
        if len(parts) < 2: lines.append(sg); continue
        nopt = sum(1 for x in parts if PA_OPT.match(x)); long_ = len(lecparse._plain(sg)) > 70
        cur = parts[0]
        for x in parts[1:]:
            if (PA_OPT.match(x) and (nopt >= 2 or long_)) or (PA_NOTE.match(x) and long_): lines.append(cur); cur = x
            else: cur += ' · ' + x
        lines.append(cur)
    one = lambda x: lecparse.render_block(x, ctx) if _pa_enum(x) else lecparse.inline(x, ctx)
    if len(lines) == 1: return one(lines[0])
    return bul_ul([one(x) for x in lines], 'klist pal')
# S3(10-16 · guide/handoff/S3_BRIEF 1 · PRED26_BRIEF 2-3·2-4) 머리줄 `@<KEY> | t= | pr=상|중|하 | b=ID,… | why= | f=<KEY>:<쪽>,… | oid=<옛 aid> | x=1 | m=x0,y0,x1,y1;…`
#   oid → data-aid·data-id(채점·표시·플래시카드·넘버링 기록이 고쳐 쓴 문제로 이어짐) · x=1 = 보관(강의 예상 탭 맨 아래 접힘 — L.pred·개수·플래시카드·모아보기에서 빠짐, 기록은 그대로)
#   우선순위 칩·유형(배지)·관련 기출(b 전부 — 하나면 '연도 · 요지', 여럿이면 연도만)·'근거'(why — 기본 접힘) · f = 강의 쪽 그림(figgrid — 지연 로드·그림 창) · t=그림빵 + m = 가릴 상자(%)
PRCL = {'상': 'p3', '중': 'p2', '하': 'p1'}
def pred_figs(p):
    out = []
    for x in re.split(r'[,\s]+', p.get('f', '') or ''):
        m_ = re.fullmatch(r'([A-Z0-9]+):(\d+)', x.strip())
        if m_ and (m_.group(1), int(m_.group(2))) not in out: out.append((m_.group(1), int(m_.group(2))))
    return out
def pred_boxes(p):
    out = []
    for x in (p.get('m') or '').split(';'):
        v_ = [round(float(y), 2) for y in re.findall(r'\d+(?:\.\d+)?', x)]
        if len(v_) == 4 and v_[2] > v_[0] and v_[3] > v_[1]: out.append(v_)
    return out
def pred_aid(p): return (p.get('oid') or '').strip() or aid(("F:" if p.get('fn') else "P:") + slug(p.get("q_raw") or p["q"]))   # 10-29 최종 N제(fn=1 — final.txt) = 따로 aid(F:) · 채점·★ 기록 키는 예상과 같은 'P:'+aid
FMT_WORD = {'넘버링': '넘버링형', '서술형': '서술형', '빈칸': '빈칸', '객관식': '객관식', 'T/F': 'T/F'}
def pred_fmt(p):
    """예상문제 형식(기출과 같은 분류기 trend.fmt_of) — 12-10 답(a_raw)도 넘김: 옛 단답형 → 답이 여러 항목 나열이면 넘버링, 아니면 서술형"""
    a_ = lecparse._plain(p.get('a_raw') or '') if p.get('a_raw') else html.unescape(re.sub(r'<[^>]+>', ' ', p.get('a') or ''))
    return trend.fmt_of({'text': lecparse._plain(p['q']), 'lab24': p.get('t') or '', 'ans': a_})
def pred_tfmt(t, f):
    """12-10 유형 배지·title의 '단답'·'단답형'(원고 t= 꼬리표) → 그 카드의 형식 이름(넘버링형·서술형 …) — 화면에 '단답형' 분류가 남지 않게(원고 글은 그대로)"""
    return re.sub(r'단답형?', FMT_WORD.get(f, '서술형'), t or '')
def pred_tshort(t):
    """화면 유형 배지(짧게 — 전체는 title): '교수 형식(객관식)' → '객관식' · '26 새 내용' → '26 새' · '26에서 빠짐 · JB 대비' → 'JB 대비' · '교수 강조' → '강조'"""
    s_ = re.sub(r'교수 형식\(([^)]*)\)', r'\1', t or '').replace('26 새 내용', '26 새').replace('교수 강조', '강조')
    s_ = re.sub(r'26에서 빠짐\s*·\s*JB 대비', 'JB 대비', s_)
    parts = [x.strip() for x in re.split(r'\s*·\s*', s_) if x.strip()]
    return ' · '.join(dict.fromkeys(parts))
for i, p in enumerate(PRED):
    pa = pred_aid(p); arch = p.get('x', '').strip() == '1'; pr = (p.get('pr') or '').strip(); why = lecparse._plain((p.get('why') or '').strip()).strip()   # 원고 표기(**·==·{r:}) 없이 맨글
    bids = [x for x in re.split(r'[,\s]+', p.get('b', '') or '') if x in QMAP]
    yy = lambda r: ('·'.join('%02d' % y for y in r['yrs'][:4]) + (f' +{len(r["yrs"]) - 4}' if len(r['yrs']) > 4 else '')) or nolab(r.get('kind'))   # 11-27 연도 없는 문항 = '수업 예고'·'연도 미상'(내부 id 글자 아님) · 연도 4개까지 + 나머지 수(태그가 문제보다 길지 않게 — 전체는 title)
    rel = ''
    if len(bids) == 1: r = QMAP[bids[0]]; sh_ = r['short'] if len(r['short']) <= 30 else r['short'][:28].rstrip() + '…'; rel = f'<button class="jbchip" data-go="{r["id"]}" title="{esc(("·".join(YR(y) for y in r["yrs"]) + "년" if r["yrs"] else nolab(r.get("kind"))) + " · " + r["short"])}">{"관련 문항" if r.get("kind") else "관련 기출"} {yy(r)} · {esc(sh_)}</button>'
    elif bids: rel = '<span class="pjbl noann">관련 기출</span>' + ''.join(f'<button class="jbchip" data-pjy="1" data-go="{r["id"]}" title="{esc(r["id"] + " · " + ("·".join(YR(y) for y in r["yrs"]) + "년" if r["yrs"] else nolab(r.get("kind"))) + " · " + r["short"])}">{yy(r)}</button>' for r in (QMAP[x] for x in bids))
    prc = f'<span class="chip ppr {PRCL[pr]} noann" title="출제 우선순위 {pr}{" — 근거를 누르면 이유" if why else ""}">우선 {pr}</span>' if pr in PRCL else ''
    whyb = f'<button type="button" class="chip pwhy noann" data-pwhy="1" aria-expanded="false" title="이 문제를 고른 근거">근거</button>' if why else ''
    whyt = f'<div class="pwhyt noann" hidden><b>{"보관 사유" if arch else "근거"}</b> {esc(why)}</div>' if why else ''
    figs = pred_figs(p); fb = '그림빵' in p['t'] and bool(figs)
    fg = figgrid(p['k'], [(pg, '', None if fk == p['k'] else fk) for fk, pg in figs], gb=False) if figs else ''
    if fb and pred_boxes(p):   # 10-16 그림빵 예상은 예상 탭에서도 라벨을 번호 가림막으로(그림을 그대로 보이면 답이 보이고 문제의 ①②가 그림에 없음) — 그림빵 탭과 같은 .gbfig·.gbm(누르면 하나씩 · '답 보기' = 답 목록)
        _k0, _p0 = figs[0]; ctx['cited'].add((_k0, _p0)); ctx['figs'].add((_k0, _p0)); _kk = f'{_k0}-{_p0}'; _cn = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮'
        _ms = ''.join(f'<button type="button" class="gbm" data-gbi="{j}" data-gbn="{_cn[j] if j < len(_cn) else j + 1}" style="left:{b[0]}%;top:{b[1]}%;width:{b[2] - b[0]:.2f}%;height:{b[3] - b[1]:.2f}%" aria-label="{j + 1}번 가림 — 누르면 보임">{_cn[j] if j < len(_cn) else j + 1}</button>' for j, b in enumerate(pred_boxes(p)))
        _wh = img_dims(_kk); fg = f'<div class="gbsc noann"><div class="gbfig" data-gbk="{_kk}"><img data-img="{_kk}" alt=""{f' width="{_wh[0]}" height="{_wh[1]}"' if _wh else ''}>{_ms}</div></div>' + (figgrid(p['k'], [(pg, '', None if fk == p['k'] else fk) for fk, pg in figs[1:]], gb=False) if len(figs) > 1 else '')
    attrs = f' data-pr="{pr}"' if pr in PRCL else ''
    _pf = pred_fmt(p); _tt = pred_tfmt(p['t'], _pf); attrs += f' data-fmt="{FMTC.get(_pf, "")}"'   # 10-26 문제 유형(기출과 같은 분류기 trend.fmt_of — 화면 '유형' 여러 개 고르기)
    attrs += ' data-x="1"' if arch else ''
    attrs += ' data-fb="1"' if fb else ''
    attrs += ' data-fn="1"' if p.get('fn') else ''   # 10-29 최종 N제 — 강의 예상 탭·과목 예상·플래시카드·그림빵에서 빠지고 과목 '🎯 최종 N제' 탭에만
    ent = {'k': p['k'], 'aid': pa, 'html': f'<article class="pc{" px" if arch else ""}" data-ptype="{"v" if "짤" in p["t"] else "n"}"{attrs} data-aid="{pa}" data-id="P:{pa}" data-alt="{aid("P%d" % i)}"><div class="qhead"><span class="ybadge pr"><b>{"N제" if p.get("fn") else "예상"}</b><i{f' title="{esc(_tt)}"' if pred_tshort(_tt) != _tt else ""}>{esc(pred_tshort(_tt))}</i></span>{prc}<span class="chip pf">{esc(LECNAME[p["k"]])}</span>{rel}{whyb}</div>{whyt}<div class="pq">{pq_lines(p["q"])}</div>{fg}<div class="acts"><button class="btn pri" data-tog="1">답 보기</button><button class="btn mk ok" data-mk="ok">✓ 맞음</button><button class="btn mk ng" data-mk="ng">✗ 틀림</button><button class="btn mk bm" data-mk="bm">★</button></div><div class="ans"><section class="ab jbans"><h5>답 <small>강의자료 문장으로만 구성</small></h5><div class="pre2">{pred_ans(p["a_raw"], ctx) if p.get("a_raw") else p["a"]}</div></section></div></article>'}
    if arch: ent['x'] = 1
    if p.get('fn'): ent['fn'] = 1
    if pr in PRCL: ent['pr'] = pr
    if p['t']: ent['t'] = _tt   # 12-10 '단답' 꼬리표 → 형식 이름(pred_tfmt)
    if why: ent['why'] = why
    if bids: ent['b'] = bids
    if figs: ent['f'] = [f'{fk}-{pg}' for fk, pg in figs]
    if fb and pred_boxes(p): ent['m'] = pred_boxes(p)
    if fb and '그림 보고' in p['t']: ent['gk'] = 'id'   # 10-20 사용자 '그림빵에는 단순히 빈칸빵 뿐만 아니라 … 그림을 주고 이게 어떤 술식인지 말하는 등 그런 문제들도 그림빵으로' — m 없이도 그림빵 탭(답이 보이는 제목·글자만 m으로 가림)
    preds.append(ent)
# S3 그림빵(S3_BRIEF 4) — 근거 있는 강의만: L.gbj = 그 강의 JB 기출 중 문제 쪽 그림 조각(crops q)이 있는 것(현 교수 먼저, 옛 교수(tier C)는 뒤 — '과거 JB 대비용') · L.gbp = t=그림빵 + m 상자가 있는 활성 예상문제
#   탭·모아 풀기는 현 교수 그림 기출이나 그림빵 예상이 있을 때만(옛 교수 그림만 있는 강의는 탭 없음 — JB 문제에서) · 예상 그림빵의 '📖 정리본' = 그 쪽 그림이 든 학습 카드(lc)
PG2CARD = {}
for L_ in LEC:
    for j_, c_ in enumerate(L_['cards']):
        for p_, fk_ in c_['figs']: PG2CARD.setdefault((fk_ or L_['k'], int(p_)), (L_['k'], j_))
for x_ in preds:
    for fk_ in x_.get('f', []):
        k_, p_ = fk_.rsplit('-', 1); hit = PG2CARD.get((k_, int(p_))) or next((v_ for (kk_, pp_), v_ in PG2CARD.items() if pp_ == int(p_) and getattr(S, 'IMG_ALIAS', {}).get(kk_, kk_) == k_), None)
        if hit: x_['lc'] = f'{hit[0]}:{hit[1]}'; break
# 10-22 사용자 '예상문제도 해당 예상문제를 출제한 강의자료 정리본 카드로 바로가는 버튼이 있고, 다시 돌아올 수 있었으면 … 각 강의자료정리본의 예상문제란에서도' —
#   모든 예상문제에 lc(그림 쪽 카드 → 답·근거가 인용한 그 강의 쪽이 든 카드(rng) → 관련 기출의 정리본 카드) · 예상 탭 카드 머리에 '📖 정리본'(data-golec — ↩ 알약으로 돌아옴) · 넘버링도 같은 lc
RNG2CARD = {}
for L_ in LEC:
    for j_, c_ in enumerate(L_['cards']):
        for a_, b_ in re.findall(r'(\d+)(?:\s*[-~–]\s*(\d+))?', c_.get('rng', '') or ''):
            for pp_ in range(int(a_), int(b_ or a_) + 1): RNG2CARD.setdefault((L_['k'], pp_), (L_['k'], j_))
for i_, x_ in enumerate(preds):
    if not x_.get('lc'):
        hit = None
        for ck_, cp_ in re.findall(r'class="cite[^"]*" data-k="([A-Z0-9]+)" data-p="(\d+)"', x_['html']):
            if ck_ == x_['k']: hit = RNG2CARD.get((ck_, int(cp_)))
            if hit: break
        if not hit:
            for b_ in (x_.get('b') or []):
                if b_ in Q2CARD and Q2CARD[b_][0] == x_['k']: hit = Q2CARD[b_]; break
        if hit: x_['lc'] = f'{hit[0]}:{hit[1]}'
    if x_.get('lc'):
        _h = x_['html']; _i = _h.find('<div class="qhead">'); _j = _h.find('</div>', _i)
        if _i >= 0 and _j > 0: x_['html'] = _h[:_j] + f'<button class="chip lec plc noann" data-golec="{x_["lc"]}" title="이 예상문제가 나온 정리본 카드로 — ↩ 돌아가기로 다시 여기">📖 정리본</button>' + _h[_j:]
# 12-15 사용자 'jb 및 예상문제 해설 … 이걸 보고서도 강의내용을 숙지 이해 변형 대비' — 예상문제 카드에도 🎯 핵심 정리 · 🧭 변형 대비
#   ① tools/<sid>/pexp_<KEY>.txt 블록 '@<aid> [| u=<기출 id>|u=0]' + 'K:'·'M:' 줄(annot K·M과 같은 문법) = 그 예상문제 것
#   ② 블록이 없거나 K·M이 비면 관련 기출(u= 또는 b= 중 같은 강의의 첫 문항)의 '핵심 정리' K 줄('정답:' 줄 빼고)과 M '변형 대비' 줄을 물려받음 — 그 기출 K에 '핵심 정리:' 줄(새 꼴)이 있을 때만 · u=0이면 붙이지 않음
PEX = {}
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(DIR, 'pexp_*.txt'))):
    _cur = None
    for _ln in open(_f, encoding='utf-8'):
        _ln = _ln.rstrip('\n')
        if _ln.startswith('@'):
            _pp = [x_.strip() for x_ in _ln[1:].split('|')]; _cur = {'u': '', 'K': [], 'M': []}; PEX[_pp[0]] = _cur
            for x_ in _pp[1:]:
                _k, _, _v = x_.partition('=')
                if _k == 'u': _cur['u'] = _v.strip()
        elif _cur is not None and len(_ln) > 2 and _ln[1] == ':' and _ln[0] in 'KM': _cur[_ln[0]].append(A.cite_html(_ln[2:].strip()))
def _klab(x):
    pl = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', CITE_BTN.sub('', x)))).strip()
    m = re.match(r'^([^:]{1,40}?)[:：]\s', pl)
    return m.group(1).strip() if m else ''
def _is_ans(x): return bool(re.match(r'^(정답|답의 뼈대|답|JB 답)', _klab(x)))
def _has_core(q): return any(_klab(x).startswith('핵심 정리') for x in (q.get('K') or []))
PEXN = [0, 0, 0]; KXMAP = {}   # 12-15 같은 해설 블록은 팩에 한 번만(pack.kx) — 예상 카드엔 자리 표시 <i class="pkxr" data-kx>(허브 register·jblpaths._load_js가 끼워 넣음 · HINS 팩 13.2MB → 12MB대)
for x_ in preds:
    e_ = PEX.get(x_['aid']) or {}; K_ = M_ = None; src_ = None
    if not (e_.get('K') or e_.get('M')) and (PEX.get(e_.get('u') or '') or {}).get('K'): e_ = PEX[e_['u']]   # u=<다른 예상문제 aid> — 같은 단원 예상이 여럿이면 한 블록에 쓰고 나머지는 가리킴
    if e_.get('K') or e_.get('M'): K_, M_ = e_.get('K') or [], e_.get('M') or []; PEXN[0] += 1
    elif e_.get('u') != '0':
        c_ = [e_['u']] if e_.get('u') in QMAP else [b_ for b_ in (x_.get('b') or []) if (QMAP[b_].get('lk') == x_['k'] and _has_core(QMAP[b_]))][:1]
        if c_ and _has_core(QMAP[c_[0]]):
            src_ = QMAP[c_[0]]; K_ = [k for k in src_['K'] if not _is_ans(k)]; M_ = [m for m in src_['M'] if _mkind(_klab(m)) == 'v']; PEXN[1] += 1
    if not (K_ or M_): PEXN[2] += (0 if x_.get('x') else 1); continue
    for y_ in (K_ or []) + (M_ or []):
        for m_ in re.finditer(r'data-k="([A-Z0-9]+)" data-p="(\d+)"', y_): ctx['cited'].add((m_.group(1), int(m_.group(2))))
    _sm = (f' <small>관련 기출 {"·".join("%02d" % y for y in src_["yrs"][:4])}{"년" if src_["yrs"] else ""}과 같은 단원</small>' if src_ else '')
    add_ = ''
    if K_: add_ += f'<section class="ab key1 pkx"><h5 class="noann">🎯 핵심 정리{_sm}</h5>' + bul_ul([y for k in K_ for y in aitem_lis(k, 'M')]) + '</section>'
    if M_: add_ += '<details class="ab more pkx" open><summary class="noann">🧭 변형 대비 <small>이렇게 바꿔 낼 수 있다</small></summary><h5>🧭 변형 대비</h5><div class="amg amg-v">' + vq_html(bul_ul([y for m in M_ for y in aitem_lis(m, 'M')])) + '</div></details>'
    _h = x_['html']; _i = _h.rfind('</div></article>')
    if _i > 0: x_['html'] = _h[:_i] + f'<i class="pkxr" data-kx="{KXMAP.setdefault(add_, "k%d" % len(KXMAP))}"></i>' + _h[_i:]
print(f'예상문제 해설(핵심 정리·변형 대비): 자기 블록 {PEXN[0]} · 관련 기출에서 {PEXN[1]} · 없음(활성) {PEXN[2]} · pexp 블록 {len(PEX)}' + (f' · ✗ 없는 aid {[a_ for a_ in PEX if a_ not in {y_["aid"] for y_ in preds}][:5]}' if any(a_ not in {y_["aid"] for y_ in preds} for a_ in PEX) else ''))
_gbn = [0, 0, 0]
for L_ in lect:
    cur_ = [i for i in L_['jb'] if (QMAP[i].get('crops') or {}).get('q')]
    gp_ = [i for i in L_['pred'] if preds[i].get('m') or preds[i].get('gk') == 'id']
    if cur_ or gp_:
        old_ = [q['id'] for q in Q if q['tier'] == 'C' and q['lk'] == L_['k'] and (q.get('crops') or {}).get('q')]
        if cur_ or old_: L_['gbj'] = cur_ + old_
        if gp_: L_['gbp'] = gp_
        _gbn[0] += 1; _gbn[1] += len(cur_ + old_); _gbn[2] += len(gp_)
print('그림빵(S3):', f'강의 {_gbn[0]} · 기출 {_gbn[1]} · 예상 {_gbn[2]}', '|', ' '.join(f"{L_['k']}({len(L_.get('gbj', []))}+{len(L_.get('gbp', []))})" for L_ in lect if L_.get('gbj') or L_.get('gbp')))
_pa = [x for x in preds if not x.get('x') and not x.get('fn')]
if any(x.get('fn') for x in preds): _fn_ = [x for x in preds if x.get('fn')]; print('최종 N제:', f'{len(_fn_)}문항 · 상/중 {sum(1 for x in _fn_ if x.get("pr") == "상")}/{sum(1 for x in _fn_ if x.get("pr") == "중")} · 짤 {sum(1 for x in _fn_ if "짤" in (x.get("t") or ""))} · 강의 ' + ' '.join(f'{L_["k"]}({sum(1 for x in _fn_ if x["k"] == L_["k"])})' for L_ in lect))
print('예상문제(S3):', f'활성 {len(_pa)} · 보관 {sum(1 for x in preds if x.get("x") and not x.get("fn"))} · 우선 상/중/하 {sum(1 for x in _pa if x.get("pr") == "상")}/{sum(1 for x in _pa if x.get("pr") == "중")}/{sum(1 for x in _pa if x.get("pr") == "하")} · oid {sum(1 for p in PRED if p.get("oid"))} · 그림 {sum(1 for x in preds if x.get("f"))} · 그림빵 {sum(1 for x in preds if x.get("m"))}',
      '| ⚠ 없는 b id: ' + ' '.join(sorted({x for p in PRED for x in re.split(r'[,\s]+', p.get('b', '') or '') if x and x not in QMAP})) if any(x and x not in QMAP for p in PRED for x in re.split(r'[,\s]+', p.get('b', '') or '')) else '')

# ---- 기출 한눈표
CIRC_N = '①②③④⑤⑥⑦⑧⑨'
WRONG_Q = re.compile(r'옳지\s*않은|틀린\s*것|잘못된|바르지\s*않은')
ANS_NUM = re.compile(r'^\s*(?:\[답\]|답)\s*[:：)]?\s*((?:[1-9①-⑨]\s*(?:\)|번)?\s*(?:[,，·/]|및|와|과)?\s*)+)\.?\s*$')
ANS_NUM_VAL = re.compile(r'^\s*(?:\[답\]|답)\s*[:：)]?\s*([1-9])\s*\)\s+[0-9]+(?:\.[0-9]+)?\s*\.?\s*$')
def pick_choices(q, core):
    """한눈표: 답이 보기 번호뿐이면 문제 원문에서 그 번호의 보기 줄(글자 그대로)을 찾음 → (라벨, [줄…]) / 못 찾으면 (라벨, None) / 번호 답이 아니면 None"""
    if not core: return None
    m = ANS_NUM.match(core[0])
    if not m:   # 12-05 검수 HINS B12: '답: 3) 치의학전문잡지에 …'처럼 번호 + 보기 글 그대로인 답 — 문제의 같은 번호 보기 줄과 글자(공백 빼고)가 같을 때만 그 줄을 정답 보기로
        m2 = re.match(r'^\s*(?:\[답\]|답)?\s*[:：)]?\s*([1-9])\s?[).]\s*(\S.{3,})$', core[0])
        if not m2 or len(core) != 1: return None
        qt, _ = split_qa(q); L = reflow.reflow(qt, True); nz = lambda t: re.sub(r'\s+', '', t)
        for l in L[1:]:
            mm = re.match(r'^\s*' + m2.group(1) + r'\s?[).]\s*(.+)$', l)
            if mm and nz(mm.group(1)) == nz(m2.group(2)): return ('틀린 보기' if WRONG_Q.search(' '.join(L[:2])) else '정답 보기', [l.strip()])
        return None
    m1 = ANS_NUM_VAL.match(core[0])   # "답: 5) 2" = 5번 보기(내용이 숫자 2) — 뒤 숫자는 보기 번호가 아님(10-03 최종 점검 GERI C01·C04)
    nums = []
    for x in ([m1.group(1)] if m1 else re.findall(r'[1-9①-⑨]', m.group(1))):
        n = CIRC_N.index(x) + 1 if x in CIRC_N else int(x)
        if n not in nums: nums.append(n)
    qt, _ = split_qa(q); L = reflow.reflow(qt, True)
    stem, rest = (L[0] if L else ''), L[1:]
    lab = '틀린 보기' if WRONG_Q.search(' '.join(L[:2])) else '정답 보기'
    def mk(n):
        c = CIRC_N[n - 1] if n <= len(CIRC_N) else '@'
        return rf'(?:{n}\s?\)|\(\s?{n}\s?\)|{c})'
    out = []
    for n in nums:
        hit = None
        for l in rest:                                   # 줄 첫머리 보기
            if re.match(r'^\s*' + mk(n), l): hit = l.strip(); break
        if hit is None:                                  # 한 줄에 보기 여러 개
            for l in [stem] + rest:
                mm = re.search(r'(?:^|\s)(' + mk(n) + r'.*?)(?=\s' + mk(n + 1) + r'|$)', l)
                if mm and (l is not stem or mm.start(1) > 0): hit = mm.group(1).strip(); break
        if hit is None:
            for l in rest:
                if re.match(rf'^\s*{n}\s?\.\s', l): hit = l.strip(); break
        if hit is None: return (lab, None)
        nx = re.search(r'\s' + mk(n + 1) + r'\s?\S', hit)
        if nx and nx.start() > 2: hit = hit[:nx.start()].strip()
        out.append(hit)
    return (lab, out)
def ans_core(q):
    _, at = split_qa(q); L = reflow.reflow(at); out = []
    for s in L:
        if re.match(r'^\s*(참고|해설)\s*[:：)]?', s): break
        out.append(s)
    def lab_(s):   # ux2 E10 '답 :'·'답:'·'[답]' 라벨은 글자 그대로 .alab(작은 회색)
        m = re.match(r'^(\s*(?:\[답\]|답)\s*[:：)]?\s*)(.*)$', s)
        return (f'<span class="alab">{esc(m.group(1))}</span>{esc(m.group(2))}') if m and m.group(2).strip() else esc(s)
    TOK = lambda s: [x for x in re.split(r'\s{2,}|\t|\s\|\s', s.strip()) if x]
    tab = [s for s in out if len(TOK(s)) >= 3 and all(len(x) <= 14 for x in TOK(s))]
    if len(tab) >= 3:   # 표 모양 답(짧은 토막 3칸↑ 줄이 3줄↑) — 첫 3줄만 글자 그대로 격자로
        h = ''.join(f'<div class="ln tabl">{esc(s)}</div>' for s in out[:3]) + (f'<div class="ln small">… (이하 {len(out) - 3}줄 카드에서)</div>' if len(out) > 3 else '')
    else:
        h = ''.join(f'<div class="ln{" li" if reflow.LISTM.match(s) else ""}">{lab_(s)}</div>' for s in out[:14]) + ('<div class="ln small">… (이하 카드에서)</div>' if len(out) > 14 else '')
    core_ = re.sub(r'^\s*(?:\[답\]|답)\s*[:：)]?\s*', '', ' '.join(out)).strip()
    if not core_ or re.fullmatch(r'\(?\s*(?:해설|해답|아래|위)?\s*(?:참조|참고)\s*\)?\s*\.?', core_):   # 답 핵심이 '해설 참조'뿐 → 해설 첫 줄부터 6줄(원문 그대로) · 해설도 없으면 연결 카드 ⚡ 첫 줄
        i0 = next((i for i, x in enumerate(L) if re.match(r'^\s*해설\s*[:：)]?', x)), None)
        ex_ = []
        if i0 is not None:
            first = re.sub(r'^\s*해설\s*[:：)]?\s*', '', L[i0]).strip(); ex_ = ([first] if first else []) + L[i0 + 1:]
        if ex_: h += '<div class="ln exl"><span class="alab">해설</span></div>' + ''.join(f'<div class="ln">{esc(x)}</div>' for x in ex_[:6]) + (f'<div class="ln small">… (이하 {len(ex_) - 6}줄 카드에서)</div>' if len(ex_) > 6 else '')
        elif q['id'] in Q2CARD:
            k_, j_ = Q2CARD[q['id']]; c_ = next(L_ for L_ in LEC if L_['k'] == k_)['cards'][j_]
            if c_['recall']: h += f'<div class="ln exl"><span class="alab">📖</span> {lecparse.inline(c_["recall"][0], ctx)}</div>'
        if not core_ and '<div class="ln exl">' not in h: h += '<div class="ln small">(JB에 답 표기 없음 — 문제를 눌러 원문으로)</div>'
    pk = pick_choices(q, out)
    if pk:
        lab, lines = pk
        if lines: h += ''.join(f'<div class="ln pick"><b>{PICKLAB.get(lab, lab)}</b> {esc(x)}</div>' for x in lines)
        else:
            qt, _ = split_qa(q); QL = reflow.reflow(qt, True)[1:]; ch = [x for x in QL if reflow.LISTM.match(x)] or QL
            if ch: h += f'<details class="pickd noann"><summary>▸ 보기 펼치기</summary>{"".join(f"<div class=ln>{esc(x)}</div>" for x in ch)}</details>'
    return h
def ybadge_sum(q):
    ys = ['%02d' % y for y in q['yrs']]
    lab_ = '·'.join(ys) if len(ys) <= 4 else '·'.join(ys[:3]) + f' +{len(ys) - 3}'
    return f'<span class="ybadge sm n{min(len(ys),3)}" title="{" · ".join(YR(y) for y in q["yrs"])}"><b>{lab_}</b></span>'
SUMCHIPS = []
sumall = ['']   # ux2 E11 공부 막대는 아래에서(강의 칩이 필요)
sname_ = lambda L: L['title']   # ux4e 원래 강의 제목 그대로
for n_, L in enumerate(LEC + [None]):
    k = L['k'] if L else ''
    rows = [q for q in Q if q['tier'] != 'C' and q['lk'] == k]
    if not rows: continue
    rows.sort(key=lambda q: (-len(q['yrs']), -(q['yrs'][0] if q['yrs'] else 0)))
    def srow(q):
        st_, bd_ = sum_q(q)
        lk_ = (f'<button class="chip lec sumlk noann" data-golec="{Q2CARD[q["id"]][0]}:{Q2CARD[q["id"]][1]}" aria-label="정리본 카드로"></button>') if q['id'] in Q2CARD else ''
        vc_ = f"<div><span class='chip v-{q['v']}'>{VNAME[q['v']]}</span></div>" if q['v'] in ('diff', 'part', 'none') else ''
        nt_ = "<div class='note'>⚠ 아래 JB 답은 강의자료와 어긋납니다 — 문제를 눌러 ‘강의자료 대조’를 확인하세요.</div>" if q['v'] == 'diff' else ''
        return (f'<tr class="{heat(len(q["yrs"]))}{" rep" if len(q["yrs"]) >= 2 else ""}" data-id="{q["id"]}"><th data-col="yr">{ybadge_sum(q)}<div class="small">{prof_sum(q)}</div><span class="smk noann"><i class="mdot"></i><button data-smk="ok" aria-label="맞음"></button><button data-smk="ng" aria-label="틀림"></button><button data-smk="bm" aria-label="북마크"></button></span></th>'
                f'<td class="qs" data-col="q">{go(q["id"], st_, cls="link sq", src="sum")}{bd_}{lk_}{vc_}</td><td data-col="ans">{nt_}<div class="lines">{ans_core(q)}</div></td></tr>')
    tr = ''.join(srow(q) for q in rows)
    sid_ = 'sm-' + (k if k else 'none'); SUMCHIPS.append((sid_, (sname_(L) if L else '대응 쪽 없음'), len(rows)))
    sumall.append(f'<div class="tblwrap" id="{sid_}" data-aid="{aid("SUM:" + (k if k else "none"))}" data-alt="{aid("SUM%d" % n_)}"><div class="tbt serif">{esc(L["title"] if L else "강의자료에 대응 쪽 없음")} <small>{len(rows)}문항</small></div><div class="tscroll"><table class="sum"><thead><tr><th style="width:96px" data-col="yr">출제</th><th style="width:32%" data-col="q">문제</th><th data-col="ans">답 핵심 (JB 원문)</th></tr></thead><tbody>{tr}</tbody></table></div></div>')
sumall[0] = ('<div class="sumbar noann" id="sumbar"><div class="sbr"><span class="sbl">' + ''.join(f'<button class="tg" data-sgo="{a_}">{esc(n_)} <b>{c_}</b></button>' for a_, n_, c_ in SUMCHIPS) + '</span></div>'
             '<div class="sbr"><button class="tg" data-filt="rep">2회↑만</button><button class="tg" data-sf="ng">✗ 틀린 것만</button><button class="tg" data-sf="todo">안 푼 것만</button><button class="tg" data-sumhide="1" title="답 칸을 가리고 떠올리기 — 칸을 누르면 그 칸만 열림(저장 안 함)">답 숨기기</button>'
             '<span class="small sleg"><i class="lg2"></i>2회↑ <i class="lg1"></i>1회 · <i class="mdot ok"></i>맞음 <i class="mdot ng"></i>틀림 <i class="mdot"></i>안 푼 것 · 문제를 누르면 JB · 📖 정리본 카드</span></div></div>')

# ---- JB 필터 막대 / 대장
import build2 as B
TIERS = S.TIERS
nt = {t: sum(1 for q in Q if q['tier'] == t) for t in 'ABC'}
profs = []
for q in Q:
    p_ = (q['prof'] or '').split('(')[0]
    if p_ and p_ not in profs: profs.append(p_)
for q in Q:   # 10-16 출제 연도별 교수(YEAR_PROF — 손원준·이재현·'이전 교수' 등)도 거르기에(강의 연결 교수 뒤)
    for _, p_ in yp_of(q):
        if p_ and p_ not in profs: profs.append(p_)
B.YPF = yp_of; B.PINL = prof_inline   # 기출 대장 교수 × 연도 표·반복 출제 교수 칸 = 출제 연도 기준
# JB 필터 막대는 허브(shell.html jbBar)가 pack.jbprofs·jbyears·tcount로 그림 — 과목 JB 문제와 강의 기출 탭이 같이 씀
ledger = B.view_led()
ledger = re.sub(r'(?<!<div class="tscroll">)(<table class="cmp">.*?</table>)', r'<div class="tscroll">\1</div>', ledger, flags=re.S)   # 기출 대장 표는 가로 스크롤 상자 안에(F6 — 페이지 전체가 옆으로 밀리지 않게)
ledger = re.sub(r'<th>20(\d{2})</th>', r'<th title="20\1">\1</th>', ledger).replace('<table class="cmp">', '<table class="cmp led">')   # ux2 E12 연도 머리 두 자리 · 첫 열(교수) 고정은 허브 tblFit(.ovx)
if STUB: ledger = '<div class="panel"><div class="bt">수록 현황</div><div>이 과목은 JB를 받는 대로 기출 대장(수록 대조표·연도 규칙·JB 원본 쪽)이 채워집니다.</div></div>'   # 11-10 빈 과목 — '카드 0개 = .'·빈 표(교수 × 연도 · 반복 출제 0개 · 멘트 · 원본 쪽)를 내지 않음
# 과목 홈 공부 순서(U21): subject.py의 GUIDE(선택) — [(굵은 제목, 설명, 실행 버튼 키)]. 없으면 자동 규칙(JB 통계만):
#   교수별 최근 해 짤 비율 평균 ≥ 60%면 1단계 = '⭐ 2회 이상 n문항 · 한눈표로 답부터'. 실행 키: resume(이어서 학습)·todo(안 푼 것)·rep(2회 이상만 풀기)·sumrep(한눈표 2회 이상)
GUIDE = getattr(S, 'GUIDE', None)
if GUIDE: guide = [{'b': g[0], 't': g[1], 'act': g[2] if len(g) > 2 else ''} for g in GUIDE]
else:
    guide = [{'b': '강의 정리본 → 학습', 't': '‘이 강의의 틀’로 흐름 → 카드마다 🔑 → 세부 → ⭐ 시험포인트', 'act': 'resume'},
             {'b': '강의 → 기출', 't': '그 강의 기출을 한 장씩 풀고 맞음/틀림 — 📖 칩으로 정리본과 오가기', 'act': 'todo'},
             {'b': '강의 → 플래시카드·⚡자동 빈칸', 't': '암기 줄을 가리고 떠올리기', 'act': ''},
             {'b': '과목 → JB 문제', 't': '출제 횟수 순으로 풀고 틀린 것만 다시 · 비교표 · 예상문제로 마무리', 'act': 'rep'}]
    avg_r = sum(PRATIO) / len(PRATIO) if PRATIO else None
    _JN = [(PSM[p_][ys_[0]]['jjal'], PSM[p_][ys_[0]]['jjal'] + PSM[p_][ys_[0]]['tal']) for p_ in PCUR for ys_ in [[y for y, d in PSM[p_].items() if not d['base']]] if ys_]   # 사용자 09-29 '퍼센트 필요 없어' — 교수별 최근 해 짤 수/문항 수 합
    if avg_r is not None and avg_r >= 0.6 and top:
        guide.insert(0, {'b': f'⭐ 2회 이상 {len(top)}문항', 't': f'한눈표로 답부터 — 교수별 최근 해 짤 {sum(j for j, _ in _JN)}/{sum(n for _, n in _JN)}문항(짤 = 이전 해에도 나온 문제)', 'act': 'sumrep'})
print('공부 순서 1단계:', guide[0]['b'], '| 교수별 최근 짤 비율', [round(r_ * 100) for r_ in PRATIO])

# ---- 이미지(인용·썸네일 쪽 추가)
def b64(im, q):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
# 10-04 사용자 '피피티 사진 … 화질이 너무 깨져서 내용이 안 보이는데 … 틀과 크기는 그대로 유지하면서 화질만 개선 … 렉이 먹는다던가 파일이 너무 무거워져서 … 없게끔'
#   강의 쪽 그림 = 원본 쪽 이미지 폭(1100) 그대로 WebP q72(예전 740px JPEG q38 — 글자 뭉개짐) · 한 장 평균 32KB → 47KB · 화면 크기는 CSS(폭 100%·max-height)라 그대로 · 지연 로딩(imgSet) 그대로 · JB 원본 그림은 그대로
LECW, LECQ = 1100, 72
def webp64(im):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=LECQ, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
lecimg = {}; PREV = {} if IMGFILES else J.prev_images(SID)   # 강의 원본 이미지가 없으면 지금 docs/에 올라가 있는 이미지를 그대로 씀
# 11-10 그림 파일 방식 — 쪽 한 장 = 파일 하나(바이트, h8) · 인코딩 값은 webp64와 같음
IMGENC = f'webp-q{LECQ}-w{LECW}-m6'; LECB = {}; JBB = {}; NLOCK = {'enc': IMGENC, 'lec': {}, 'jb': {}}; _IST = {'new': 0, 'keep': 0, 'prev': 0, 'jbkeep': 0}
def _lec_file(key, f):
    """강의 쪽 한 장 → (바이트, h8) 또는 None · 원본이 지난번과 같으면(잠금의 원본 md5·인코딩 값) 지난 파일 그대로 · 원본이 없으면 지난 파일(잠금 → 지난 목록)"""
    ent = ILOCK['lec'].get(key) or []; src = _md5(open(f, 'rb').read()) if os.path.exists(f) else None
    if src is None or (ent and ent[0] == src and ILOCK['enc'] == IMGENC):
        for h_ in dict.fromkeys([ent[1] if len(ent) > 1 else None] + ([PIMGF['lec'].get(key)] if src is None else [])):   # 원본이 있으면 잠금이 가리키는 파일만(지난 목록의 다른 파일은 옛 원본 것일 수 있음 → 없으면 다시 인코딩)
            b_ = J.img_bytes(SID, 'lec', key, h_) if h_ else None
            if b_ is None: continue
            NLOCK['lec'][key] = (ent if len(ent) > 1 and ent[1] == h_ else ['', h_]); _IST['keep' if src else 'prev'] += 1
            return b_, h_
        if src is None: return None
    im = Image.open(f).convert('RGB'); w, hh = im.size
    if w > LECW: im = im.resize((LECW, int(hh * LECW / w)), Image.LANCZOS)
    bb = io.BytesIO(); im.save(bb, 'WEBP', quality=LECQ, method=6); b_ = bb.getvalue(); h_ = _md5(b_)[:8]
    NLOCK['lec'][key] = [src, h_, w, hh]; _IST['new'] += 1
    return b_, h_
FIG_ONLY = set(getattr(S, 'FIG_ONLY_LECS', ()))
NOIMG = {(k_, int(p_)) for k_, ps_ in getattr(S, 'NOIMG_PAGES', {}).items() for p_ in ps_}   # 10-22 개인정보(교수 생년월일·연락처 등)가 보이는 쪽 — 공개 사이트에 쪽 그림을 싣지 않음(쪽 칩은 글자로)
for _k, _p in sorted(NOIMG & ctx['figs']): print(f'  ⚠ NOIMG_PAGES {_k} p.{_p}가 그림(F:·예상 f=)으로 쓰임 — 그림 줄을 빼야 함')   # 10-17 교과서처럼 공개 사이트에 그림만 싣는 강의 — 쪽 칩만 걸린 쪽은 이미지 없이 글자로(아래 nolink)
for (k, p) in sorted(ctx['cited'] | {(k_, p_) for k_, r_ in S.FORCE_PAGES.items() for p_ in r_}):
    if (k in FIG_ONLY and (k, p) not in ctx['figs']) or (k, p) in NOIMG: continue
    f = S.lec_img_path(k, p)
    if IMGFILES:   # 11-10 그림 파일 방식
        r_ = _lec_file(f'{k}-{p}', f) if f else None
        if r_: LECB[f'{k}-{p}'] = r_; lecimg[f'{k}-{p}'] = 'data:image/webp;base64,' + base64.b64encode(r_[0]).decode()   # lecimg(dataURI) = work/ 단일 파일판용
        continue
    if not f or not os.path.exists(f):
        if f and f'{k}-{p}' in PREV: lecimg[f'{k}-{p}'] = PREV[f'{k}-{p}']
        continue
    im = Image.open(f).convert('RGB'); w, hh = im.size
    if w > LECW: im = im.resize((LECW, int(hh * LECW / w)), Image.LANCZOS)
    lecimg[f'{k}-{p}'] = webp64(im)

HINTS = []
for L in LEC:
    hs = [x for n in L['notes'] for x in split_note(n) if HINT_RE.search(x)]
    if hs: HINTS.append({'k': L['k'], 't': L['title'], 'h': lecparse.inline(' '.join(hs), ctx)})
pack = {'kx': {v_: k_ for k_, v_ in KXMAP.items()}, 'id': SID, 'title': TITLE, 'hints': HINTS, 'en': EN, 'color': COLOR, 'profs': PROFS, 'built': S.BUILT, 'stats': {'cards': len(Q), 'main': sum(1 for q in Q if q['tier'] != 'C'), 'ref': sum(1 for q in Q if q['tier'] == 'C'), 'rep': sum(1 for q in Q if q['tier'] != 'C' and len(q['yrs']) >= 2)}, 'refids': [q['id'] for q in Q if q['tier'] == 'C'],
        'tiers': TIERS, 'top': top, 'trends': trends_html, 'guide': guide, 'pstrat': PSTRAT, 'finnote': getattr(S, 'FINAL_NOTE', {}), 'imgalias': getattr(S, 'IMG_ALIAS', {}), 'lecname': LECNAME, 'cards': {q['id']: _lblfix(qcard(q, i)) for i, q in enumerate(Q)}, 'order': [q['id'] for q in Q], 'preds': preds, 'tables': TBL, 'lect': lect, 'jbprofs': profs, 'jbyears': sorted({y for q in Q for y in q['yrs']}, reverse=True), 'tcount': nt, 'sumall': ''.join(sumall), 'ledger': ledger}
if STUB: pack['stub'] = True   # 11-10 빈 과목 표시 — 허브 isStub(p)가 읽음(시작하기·이어서·과목 바꾸기·바로 가기가 대기 강의·빈 화면으로 가지 않게) · 실제 강의·JB가 들어오면 키 자체가 없음
# 10-16 JB 카드 → 관련 예상문제 칩 '예상 n ▸'(그 기출을 b=로 건 활성 예상 · 누르면 그 강의 예상 탭의 첫 문제로 — 사용자 '과목별 기출 및 예상문제에는 반영이 안된 것 같거든')
_PB = {}
_FB = {}   # 10-29 JB 카드 → 그 기출을 b=로 건 최종 N제 칩 '🎯 N제 n ▸'(과목 최종 N제 탭의 그 문제로)
for _x in preds:
    if _x.get('x'): continue
    for _b in _x.get('b') or []: (_FB if _x.get('fn') else _PB).setdefault(_b, []).append(_x)
for _q, _xs in _PB.items():
    _h = pack['cards'].get(_q)
    if not _h or 'data-gopred=' in _h: continue
    _i = _h.find('<div class="qhead">'); _e = _h.find('</div>', _i) if _i >= 0 else -1
    if _e < 0: continue
    _ks = sorted({_x['k'] for _x in _xs}, key=lambda k_: [L_['k'] for L_ in lect].index(k_) if k_ in [L_['k'] for L_ in lect] else 99)
    _chip = f'<button type="button" class="chip pgo noann" data-gopred="{esc(_xs[0]["k"])}|{esc(_xs[0]["aid"])}" title="이 기출을 관련 기출로 건 예상문제 {len(_xs)}개({esc(" · ".join(LECNAME.get(k_, k_) for k_ in _ks))}) — 누르면 그 강의 예상 탭의 첫 문제로">예상 {len(_xs)} ▸</button>'
    pack['cards'][_q] = _h[:_e] + _chip + _h[_e:]
for _q, _xs in _FB.items():
    _h = pack['cards'].get(_q)
    if not _h or 'data-gofin=' in _h: continue
    _i = _h.find('<div class="qhead">'); _e = _h.find('</div>', _i) if _i >= 0 else -1
    if _e < 0: continue
    pack['cards'][_q] = _h[:_e] + f'<button type="button" class="chip pgo pgof noann" data-gofin="{esc(_xs[0]["aid"])}" title="이 기출을 관련 기출로 건 최종 N제 {len(_xs)}문항 — 누르면 과목 \'🎯 최종 N제\' 탭의 그 문제로(↩ 돌아가기)">🎯 N제 {len(_xs)} ▸</button>' + _h[_e:]
print('JB 카드 → 예상 칩:', len([q_ for q_ in _PB if q_ in pack['cards']]), '문항' + (f' · N제 칩 {len([q_ for q_ in _FB if q_ in pack["cards"]])}' if _FB else ''))
# JB 문항 id 잠금(C09, tools/jblock.py) — 새 id만 잠금에 추가 · 팩에 이번 해시(jbhash, verify가 비교)와 옮김 표(jbmove·jbmovev, 허브가 기록을 옮김)
import jblock as _JL
_QH = {q['id']: _JL.qhash(split_qa(q)[0]) for q in Q}
_jlock, _jmove, _jadd = _JL.update(SID, _QH)
_jm2 = {i_: i_ for i_ in _FRONT if i_ in _jlock and i_ in _QH and _jlock[i_] != _QH[i_] and i_ not in _jmove}   # 10-25c 앞면을 최신 판으로 바꿔 문제 글자가 바뀐 카드 = 같은 id(옮길 기록 없음 — 확인만) → 옮김 표에 {id: id}
if _jm2:
    _jmove.update(_jm2); json.dump(dict(sorted(_jmove.items())), open(_JL.paths(SID)[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('JB 옮김 표에 같은 id 확인 추가(최신 판 앞면):', len(_jm2))
pack['jbhash'] = _QH
pack['frontskip'] = sorted({a_ for a_, _ in AUTOSKIP} | {q['id'] for q in Q if _ax(q['id'], 'front') == '0'})   # 10-25c 앞면이 가장 최신 판이 아니어도 되는 카드(자동 건너뜀·front=0) — tests/jb_decide ⑦
if _jmove: pack['jbmove'] = _jmove; pack['jbmovev'] = _hl.md5(json.dumps(_jmove, sort_keys=True).encode('utf-8')).hexdigest()[:8]
_jerr = _JL.check(SID, _QH, _jlock, _jmove)
print('JB id 잠금:', len(_jlock), '| 새로 잠금', len(_jadd), '| 옮김 표', len(_jmove), ('| ⚠ ' + ' · '.join(_jerr[:5]) + ' → ' + _JL.need_msg(SID)) if _jerr else '')
SYMPUA = {'\uf0b0': '°', '\uf0b1': '±', '\uf0b4': '×', '\uf0ae': '→', '\uf0ac': '←', '\uf0b3': '≥', '\uf0a3': '≤', '\uf0ad': '↑', '\uf0d7': '·', '\uf0a7': '♣', '\uf0f3': '⇔'}   # 10-16 26판 PHARM: SymbolMT ↑·♣(글머리)·⋅ · Wingdings ⇔(PDF 쪽 그림으로 확인)   # 10-05 PDF Symbol 글꼴의 사용 영역 글자(JB OMS1 Q44 '7\uf0b0' = 7°) → 원래 기호(화면 □ 깨짐)
SYMPUA = {**SYMPUA, **(getattr(S, 'SYMPUA', {}) or {})}   # 11-16 과목 전용 깨진 글자(subject.py SYMPUA — 같은 사용 영역 글자가 과목·글꼴마다 다른 기호: HINS U+F02D = 손가락 글머리 · 공통 Symbol 글꼴이면 −)
js = lambda o: re.sub('[' + ''.join(SYMPUA) + ']', lambda m: SYMPUA[m.group(0)], json.dumps(o, ensure_ascii=False)).replace('</', '<\\/')
import hashlib as _hl
_h8 = lambda t: _hl.md5(t.encode('utf-8')).hexdigest()[:8]
shell = open(DIR + '/shell.html', encoding='utf-8').read()
BUILD = _h8(shell)   # 허브 코드 판 — index(HUB_BUILD)와 모든 팩(p.build)에 같이 박음(F5: 배포 중 옛 index·새 팩 섞임 감지)
pack['build'] = BUILD
JBIMG = IMG['jb']
if IMGFILES:   # 11-10 그림 파일 방식 — JB 원본 쪽 = assemble이 준 JPEG 바이트 그대로 파일로(재압축 없음) · 원본 쪽(work/jb/<SID>_20<판>/<쪽>.jpeg)과 꼴(색·크기)이 지난번과 같으면 지난 파일 그대로(기계마다 JPEG 바이트가 달라도 파일이 안 바뀜)
    JBIMG = {}
    for key_, v_ in IMG['jb'].items():
        hd_, _, d_ = v_.partition(',')
        if 'image/jpeg' not in hd_: sys.exit(f'{SID}: JB 원본 쪽 {key_}이 JPEG가 아님({hd_[:30]}) — 그림 파일 방식은 jb<판>-<쪽>.<h8>.jpg만')
        b_ = base64.b64decode(d_); ed_, _, pg_ = key_.partition('-'); sf_ = f'{J.JBX}{SID}_20{ed_}/{pg_}.jpeg'; ent = ILOCK['jb'].get(key_) or []; fp_ = ''
        if os.path.exists(sf_):
            try: im_ = Image.open(io.BytesIO(b_)); fp_ = _md5(open(sf_, 'rb').read()) + '|' + f'{im_.mode}{im_.size[0]}x{im_.size[1]}'
            except Exception: fp_ = ''
        if fp_ and len(ent) > 1 and ent[0] == fp_:
            b0_ = J.img_bytes(SID, 'jb', key_, ent[1])
            if b0_ is not None: b_ = b0_; _IST['jbkeep'] += 1
        h_ = _md5(b_)[:8]; JBB[key_] = (b_, h_); NLOCK['jb'][key_] = [fp_ or (ent[0] if len(ent) > 1 and ent[1] == h_ else ''), h_]
        JBIMG[key_] = 'data:image/jpeg;base64,' + base64.b64encode(b_).decode()   # work/ 단일 파일판용
CH = {}   # JB 원본 쪽 이미지는 판본별 청크(<SID>.img.jb23/jb24/jb25.js) — 누른 판본 것만 받음(U29, 재압축 없음)
for key_, v_ in JBIMG.items(): CH.setdefault('jb' + key_.split('-')[0], {'jb': {}})['jb'][key_] = v_
for key, v in lecimg.items():
    ck = key.split('-')[0]; ck = getattr(S, 'IMG_ALIAS', {}).get(ck, ck)
    CH.setdefault(ck, {'lec': {}})['lec'][key] = v
img_files = {c: "JBLHUB.images('%s',%s,'%s');" % (SID, js(o), c) for c, o in CH.items()}
pack['imgv'] = {c: _h8(t) for c, t in img_files.items()}   # 이미지 청크 캐시 무효화(?v=)
if IMGFILES:   # 11-10 그림 파일 방식 — 묶음이 없으니 imgv는 빈 값 · 그림 목록 imgf(주소 = packs/img/<SID>/<키>.<h8>.webp · packs/img/<SID>/jb<키>.<h8>.jpg — J.img_url) · 그림이 0장이어도 목록은 냄(허브가 방식을 앎)
    pack['imgv'] = {}; pack['imgf'] = {'lec': {k_: v_[1] for k_, v_ in LECB.items()}, 'jb': {k_: v_[1] for k_, v_ in JBB.items()}}
# 옛 허브(배포본) 표시 기준선 — 옛 표시가 남은 과목만 허브가 받아 표시에 문맥(p·s·v)을 붙임(F1, tools/legacy_base.py)
LXF = os.path.join(DIR, 'legacy_txt.json'); lx_js = None
if os.path.exists(LXF):
    _lx = json.load(open(LXF, encoding='utf-8'))
    lx_js = "JBLHUB.legacy('%s',%s,%s);" % (SID, js(_lx['txt']), js(_lx.get('rev', '')))
    pack['lx'] = _h8(lx_js)
# 11-10 A19 — [[키:쪽]]의 쪽이 숫자가 아니면(GERI 강의 머리말의 설명 글 '[[OHQ:쪽]]' → 없는 쪽 칩) 칩을 만들지 않고 원고 글자 그대로 · 쪽 그림 폴더가 없는 강의의 글 인용(cite t · data-p="")은 그대로
#   lecparse.inline·assemble.cite_html·annot·pred 어느 길로 만든 칩이든 팩 전체에서 한 번에(tools/check_links.py도 ✗로 봄)
_CNUM = re.compile(r'<button class="cite[^"]*" data-k="([^"]*)" data-p="([^"]*)"[^>]*>.*?</button>', re.S); _CBAD = []
def _cnum1(m):
    k_, p_ = m.group(1), m.group(2)
    if not p_ or (p_.isascii() and p_.isdigit()): return m.group(0)
    _CBAD.append(f'{k_}:{p_}'); return '[[' + k_ + ':' + html.escape(html.unescape(p_), quote=False) + ']]'
def _cnum(o):
    if isinstance(o, str): return _CNUM.sub(_cnum1, o) if 'class="cite' in o else o
    if isinstance(o, list): return [_cnum(x) for x in o]
    if isinstance(o, dict): return {k_: _cnum(v_) for k_, v_ in o.items()}
    return o
pack = _cnum(pack)
if _CBAD: print('⚠ 쪽이 숫자가 아닌 인용 — 칩을 만들지 않고 글자 그대로:', ' · '.join(sorted(set(_CBAD))))
# 옛 허브(JBLHUB.build 없음)가 이 팩을 받으면 새 index로 바꿔 엶(?v= 붙여 캐시 우회) — 같은 판을 이미 붙였으면 그냥 등록
if FIG_ONLY or NOIMG:   # 그림 없는 쪽 칩 → 누를 수 없는 글자 칩(이미지가 없어 열면 빈 창) — 모든 꼴(cite · cite cz(title) · data-pp 범위)
    _CB = re.compile(r'<button class="cite[^"]*"([^>]*)>(.*?)</button>', re.S)
    _AT = lambda a, n: (re.search(n + r'="([^"]*)"', a) or [None, None])[1]
    def _nol1(m):
        a = m.group(1); k_ = _AT(a, 'data-k')
        ps = [int(x) for x in re.findall(r'\d+', _AT(a, 'data-pp') or _AT(a, 'data-p') or '')]
        if k_ not in FIG_ONLY and not any((k_, x) in NOIMG for x in ps): return m.group(0)
        if k_ in FIG_ONLY and ps and all((k_, x) in ctx['figs'] and (k_, x) not in NOIMG for x in ps): return m.group(0)
        ti = _AT(a, 'title'); ti = (ti + ' · ' if ti else '') + '공개 사이트라 쪽 그림은 싣지 않음'
        return f'<span class="cite nolink" title="{ti}">{m.group(2)}</span>'
    def _nol(o):
        if isinstance(o, str): return _CB.sub(_nol1, o) if 'class="cite' in o else o
        if isinstance(o, list): return [_nol(x) for x in o]
        if isinstance(o, dict): return {k_: _nol(v_) for k_, v_ in o.items()}
        return o
    pack = _nol(pack)
# 10-25c 사용자 'jb 답안에 -> 등의 기호가 이상하게 깨지는 오류' — 브라우저가 '-' 뒤에서 줄을 바꿔 '-'는 줄 끝, '>'는 다음 줄 첫머리로 떨어짐(폭마다 다름·폰에서 잦음)
#   → 글(태그 밖)의 -> · --> · <- · <-> 를 줄바꿈 없는 묶음(span.nwa)으로 — 글자는 그대로(형광펜 위치 = 글 기준이라 영향 없음)
_ARW = re.compile(r'(?:&lt;)?-{1,2}&gt;|&lt;-{1,2}'); _TAGS = re.compile(r'(<[^>]*>)')
def _arw(o):
    if isinstance(o, str):
        if '-&gt;' not in o and '&lt;-' not in o: return o
        p_ = _TAGS.split(o)
        for i_ in range(0, len(p_), 2): p_[i_] = _ARW.sub(lambda m: '<span class="nwa">' + m.group(0) + '</span>', p_[i_])
        return ''.join(p_)
    if isinstance(o, list): return [_arw(x) for x in o]
    if isinstance(o, dict): return {k_: _arw(v_) for k_, v_ in o.items()}
    return o
pack = _arw(pack)
pack_js = ("window.JBLHUB&&!JBLHUB.build&&location.search.indexOf('v=%s')<0&&/^https?:/.test(location.protocol)&&location.replace(location.pathname+'?v=%s'+location.hash);"   # 중괄호 없는 한 줄(팩 파서는 첫 '{'부터 읽음)
           "JBLHUB.register(%s);") % (BUILD, BUILD, js(pack))
import quarters as _QS   # 11-04 분기 등록표 — 이 과목 분기의 docs 폴더에만 씀
_QQ = _QS.quarter_of(SID)
if _QS.frozen(_QQ) and not os.environ.get('JBL_UNFREEZE') and not os.environ.get('JBL_DOCS'): sys.exit(f'{SID}: 분기 {_QQ}는 보관(frozen) — 다시 빌드하려면 JBL_UNFREEZE=1(사용자 허락 뒤) · 시험 빌드는 JBL_DOCS=<스테이징>')
OUT = J.docs_of(SID); os.makedirs(OUT + '/packs', exist_ok=True)
open(OUT + f'/packs/{SID}.js', 'w', encoding='utf-8').write(pack_js)
# 허브가 불러올 팩 = docs/packs에 실제로 있는 <SID>.js (없는 과목은 '자료 대기' 카드 — 404 방지) · 팩마다 내용 지문(?v=)
READY = [x for x in _QS.sids(_QQ) if os.path.exists(OUT + f'/packs/{x}.js')]
PV = {x: _h8(open(OUT + f'/packs/{x}.js', encoding='utf-8').read()) for x in READY}
PSZ = {x: round(sum(os.path.getsize(os.path.join(OUT, 'packs', f)) for f in os.listdir(os.path.join(OUT, 'packs')) if f == x + '.js') / 1e6, 1) for x in READY}   # ux2 fixB flow V11 첫 방문 진행 표시(MB)
open(OUT + '/index.html', 'w', encoding='utf-8').write(_QS.fill_index(shell, _QQ, READY, PV, PSZ, BUILD, docs=OUT, jsf=js))
# 홈 화면 앱(C11) — docs/manifest.webmanifest·icon-192.png·icon-512.png (내용이 바뀐 때만 씀 · 모든 과목 빌드가 같은 것을 냄)
def _icon(n):
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGB', (n, n), '#111827'); d = ImageDraw.Draw(im)   # 10-24 디자인 v3 — 먹 바탕(앱바 로고와 같음)
    d.rounded_rectangle([int(n * .16), int(n * .60), int(n * .84), int(n * .74)], radius=max(2, n // 28), fill='#FFE58A')
    try: f = ImageFont.load_default(size=int(n * .30))
    except TypeError: f = ImageFont.load_default()
    d.text((n / 2, n * .42), 'JBL', fill='#FFFFFF', font=f, anchor='mm')
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()
_man = _QS.manifest(_QQ)
for _fn, _b in [('manifest.webmanifest', _man), ('icon-192.png', _icon(192)), ('icon-512.png', _icon(512))]:
    _p = os.path.join(OUT, _fn)
    if not os.path.exists(_p) or open(_p, 'rb').read() != _b: open(_p, 'wb').write(_b)
for f_ in os.listdir(OUT + '/packs'):
    if f_.startswith(SID + '.img') or f_ == SID + '.lx.js': os.remove(OUT + '/packs/' + f_)
if IMGFILES:   # 11-10 그림 파일 방식 — 묶음 파일은 쓰지 않음(img_files는 아래 단일 파일판에만) · 바뀐 파일만 씀 · 목록에서 빠진 파일 = 이 출력 자리의 지난 목록에 있던 것은 한 번 남기고(다음 빌드 때 지움) 나머지는 지움
    _idir = J.img_dir(SID, OUT); _cur = {J.img_name('lec', k_, v_[1]): v_[0] for k_, v_ in LECB.items()}; _cur.update({J.img_name('jb', k_, v_[1]): v_[0] for k_, v_ in JBB.items()})
    _prevn = {J.img_name(kd_, k_, h_) for kd_ in ('lec', 'jb') for k_, h_ in PIMGF_OUT[kd_].items()}; _wr = _kp = _rm = 0
    if _cur: os.makedirs(_idir, exist_ok=True)
    for n_, b_ in _cur.items():
        p_ = os.path.join(_idir, n_)
        if not os.path.exists(p_) or os.path.getsize(p_) != len(b_): open(p_, 'wb').write(b_); _wr += 1
    for n_ in (sorted(os.listdir(_idir)) if os.path.isdir(_idir) else []):
        if n_ in _cur: continue
        if n_ in _prevn: _kp += 1; continue
        os.remove(os.path.join(_idir, n_)); _rm += 1
    if os.path.isdir(_idir) and not os.listdir(_idir): os.rmdir(_idir)
    if NLOCK['lec'] or NLOCK['jb'] or os.path.exists(ILOCK_P):   # 잠금(키마다 한 줄 — 바뀐 그림만 diff에 보임) · 내용이 같으면 다시 쓰지 않음
        _lt = '{\n "enc": ' + json.dumps(NLOCK['enc']) + ',\n' + ',\n'.join(' "%s": {\n%s\n }' % (kd_, ',\n'.join('  %s: %s' % (json.dumps(k_), json.dumps(v_, ensure_ascii=False)) for k_, v_ in NLOCK[kd_].items())) for kd_ in ('lec', 'jb')) + '\n}\n'
        json.loads(_lt)
        if not os.path.exists(ILOCK_P) or open(ILOCK_P, encoding='utf-8').read() != _lt: open(ILOCK_P, 'w', encoding='utf-8').write(_lt)
    print(f'그림 파일({os.path.relpath(_idir, OUT)}): 강의 쪽 {len(LECB)}장(새로 인코딩 {_IST["new"]} · 원본 같음 {_IST["keep"]} · 원본 없이 지난 파일 {_IST["prev"]}) · JB 원본 쪽 {len(JBB)}장(지난 파일 유지 {_IST["jbkeep"]}) · 쓴 파일 {_wr} · 지난 세대 남김 {_kp} · 지움 {_rm} · 합 {sum(len(b_) for b_ in _cur.values()) / 1e6:.2f}MB · 가장 큰 파일 {max([len(b_) for b_ in _cur.values()] or [0]) / 1e3:.0f}KB')
for c, t in ({} if IMGFILES else img_files).items(): open(OUT + f'/packs/{SID}.img.{c}.js', 'w', encoding='utf-8').write(t)
if lx_js: open(OUT + f'/packs/{SID}.lx.js', 'w', encoding='utf-8').write(lx_js)
# 호환: 옛 index가 찾는 <SID>.img.jb.js — 판본별 청크(jb23·24·25)를 받아 옛 허브가 기다리는 'jb' 한 묶음으로 넘김
_jbc = sorted(c for c in img_files if c.startswith('jb'))
if _jbc and not IMGFILES:
    open(OUT + f'/packs/{SID}.img.jb.js', 'w', encoding='utf-8').write(
        "(function(){var H=window.JBLHUB,o=H.images,N=%s,acc={jb:{},lec:{}},n=0;H.images=function(i,x,c){if(i==='%s'&&N.indexOf(c)>=0){for(var k in (x.jb||{}))acc.jb[k]=x.jb[k];if(++n===N.length){H.images=o;o.call(H,i,acc,'jb');}return;}return o.apply(H,arguments);};"
        "N.forEach(function(c){var s=document.createElement('script');s.src='packs/%s.img.'+c+'.js';document.head.appendChild(s);});})();" % (js(_jbc), SID, SID))
SINGLE = _os.path.join(J.WORK, f'{S.TITLE.replace(" ", "")}_JBL.html')   # 단일 파일판 — work/에만, 커밋 안 함
open(SINGLE, 'w', encoding='utf-8').write(_QS.fill_index(shell, _QQ, [], None, None, BUILD, docs=OUT, inline='<script>' + pack_js + '</script>\n' + ''.join('<script>' + t + '</script>\n' for t in img_files.values()), jsf=js))
# ---- 검증
inlec = {i for L in LEC for c in L['cards'] for i in (list(c['jb']) + [i_ for b in c['body'] if b[0] == 'E' for i_ in b[1][0]])}
print('⭐ 시험포인트로 다뤄지지 않은 연결 기출:', sorted({i for L in LEC for c in L['cards'] for i in c['jb']} - {i_ for L in LEC for c in L['cards'] for b in c['body'] if b[0] == 'E' for i_ in b[1][0]}))
_WIPL = {L['k'] for L in LEC if L.get('wip')}   # 12-08 자리 표시 강의(정리본이 아직 안내 카드뿐) 문항은 ⭐를 붙일 카드가 없음 — 따로 셈(26판 새 문항 OMS2 B05·IMPL4 P08 · link_audit도 그 강의 ⭐ 검사를 건너뜀)
print('정리본에 연결 안 된 현 교수·겹침 기출(미복원 제외):', [q['id'] for q in Q if q['tier'] != 'C' and q['id'] not in inlec and q['v'] != 'na' and q.get('lk') not in _WIPL])
print('자리 표시 강의 몫(정리본을 쓸 때 ⭐):', [q['id'] for q in Q if q['tier'] != 'C' and q['id'] not in inlec and q['v'] != 'na' and q.get('lk') in _WIPL])
print('정리본이 가리키는 없는 문항:', sorted(i for i in inlec if i not in QMAP))
print('lecture images', len(lecimg), '| sizes MB:', {_os.path.relpath(f, J.ROOT): round(_os.path.getsize(f) / 1e6, 2) for f in [OUT + f'/packs/{SID}.js', SINGLE]}, '| img chunks MB', {c: round(len(t) / 1e6, 2) for c, t in ({} if IMGFILES else img_files).items()})
