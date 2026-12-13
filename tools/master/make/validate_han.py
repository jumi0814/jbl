#!/usr/bin/env python3
# 한동헌 단원 출력 검사: python3 validate_han.py <UNIT>
import json, sys, os, re
B = '/tmp/claude-0/s/812313908734/scratchpad/ml/'
U = sys.argv[1]
TAGS = {'수치', '주체', '혼동', '정의', '절차', '벌칙', '연혁', '판례'}
BAN = ['제시한 진술', '위 올바른 개념', '강의 기준과 일치', '틀린 진술입니다', '맞는 진술입니다', '해설 참조', '올바른 개념을 확인', '위 문제']
RANGE = {'BLD': (35, 50), 'EMG': (40, 55), 'NAR': (60, 80), 'NHI': (60, 80), 'INF': (60, 80), 'QUA': (40, 55), 'AIDS': (45, 60), 'HOS': (45, 60)}
err = []; warn = []
def E(m): err.append(m)
def W(m): warn.append(m)
def load(name, typ):
    p = B + 'out/' + U + '_' + name + '.json'
    if not os.path.exists(p): E('파일 없음: ' + p); return typ()
    try: d = json.load(open(p, encoding='utf-8'))
    except Exception as ex: E(f'{name}.json JSON 오류: {ex}'); return typ()
    if not isinstance(d, typ): E(f'{name}.json 최상위 형식이 {typ.__name__}가 아님'); return typ()
    return d
unit = json.load(open(B + 'in/unit_' + U + '.json', encoding='utf-8'))
jb = load('jb', list); ox = load('ox', list); mc = load('mc', list); pf = load('predfix', dict)
ids = set()
def common(q, where):
    i = q.get('id', '?')
    if i in ids: E(f'{where} {i}: id 중복')
    ids.add(i)
    if not isinstance(q.get('p', ''), str): E(f'{i}: p는 문자열')
    if q.get('pr') not in ('상', '중', '하'): E(f'{i}: pr 상/중/하')
    t = q.get('tags')
    if not isinstance(t, list) or not t: E(f'{i}: tags 배열 필요')
    elif set(t) - TAGS: E(f'{i}: 허용 밖 태그 {set(t)-TAGS}')
    if not isinstance(q.get('why'), str) or len(q.get('why', '')) < 40: E(f'{i}: why가 없거나 너무 짧음(40자 미만)')
    blob = json.dumps(q, ensure_ascii=False)
    for b in BAN:
        if b in blob: E(f'{i}: 금지 문구 "{b}"')
    if 'jb' in q and not isinstance(q['jb'], list): E(f'{i}: jb는 배열')
    if 'yrs' in q and not isinstance(q['yrs'], str): E(f'{i}: yrs는 문자열')
def chk_ox(q):
    i = q.get('id', '?')
    if not isinstance(q.get('a'), bool): E(f'{i}: OX의 a는 true/false')
    if q.get('a') is False and not q.get('fix'): E(f'{i}: X 문항은 fix 필수')
    if q.get('a') is False and '→' not in q.get('fix', '→'): W(f'{i}: fix에 "틀린 부분 → 바른 내용" 꼴 권장')
    if not q.get('q') or len(q['q']) < 12: E(f'{i}: q 없음/너무 짧음')
    w = re.sub(r'\s', '', q.get('why', '')); s = re.sub(r'\s', '', q.get('q', ''))
    if s and s in w: W(f'{i}: why가 문제 문장을 그대로 되풀이')
def chk_mc(q):
    i = q.get('id', '?')
    o = q.get('opts')
    if not isinstance(o, list) or len(o) < 3: E(f'{i}: opts 3개 이상'); return
    if not isinstance(q.get('a'), int) or isinstance(q.get('a'), bool) or not (0 <= q['a'] < len(o)): E(f'{i}: a는 보기 번호(0부터)')
    for k, x in enumerate(o):
        if not isinstance(x, dict) or not x.get('t'): E(f'{i}: 보기 {k+1} t 없음'); continue
        if not x.get('e') or len(x['e']) < 8: E(f'{i}: 보기 {k+1} 해설(e) 없음/너무 짧음')
        if 'ok' not in x: E(f'{i}: 보기 {k+1} ok 없음(true/false/null)')
    if not q.get('q'): E(f'{i}: q 없음')
    if q.get('src') not in ('기출', '예상', '강의'): E(f'{i}: src 기출/예상/강의')
for q in jb:
    common(q, 'jb')
    if q.get('kind') != 'MC': E(f"{q.get('id')}: 기출은 MC로"); continue
    chk_mc(q)
    if q.get('src') != '기출': E(f"{q.get('id')}: src=기출")
    for f in ('key', 'yrs', 'n', 'v'):
        if f not in q: E(f"{q.get('id')}: 기출 필드 {f} 없음")
want = {j['id']: j for j in unit['jb']}
got = {}
for q in jb:
    m = re.match(r'^' + U + r'-J(.+)$', q.get('id', ''))
    if not m: E(f"{q.get('id')}: 기출 id는 {U}-J<JB id>"); continue
    got[m.group(1)] = q
for k in want:
    if k not in got: E(f'기출 {k} 빠짐')
    else:
        ys = '·'.join(want[k]['years'])
        if got[k].get('yrs') != ys: E(f"{U}-J{k}: yrs는 입력 그대로 \"{ys}\" (지금 \"{got[k].get('yrs')}\")")
        if got[k].get('n') != want[k]['n']: E(f"{U}-J{k}: n은 입력 그대로 {want[k]['n']}")
        if want[k]['v'] != 'ok' and not got[k].get('trap'): E(f"{U}-J{k}: v={want[k]['v']} → trap에 사정을 적을 것")
for k in got:
    if k not in want: E(f'{U}-J{k}: 이 단원 기출이 아님')
for q in ox:
    common(q, 'ox')
    if q.get('kind') != 'OX': E(f"{q.get('id')}: ox.json은 OX만"); continue
    if not re.match(r'^' + U + r'-X\d{3}$', q.get('id', '')): E(f"{q.get('id')}: OX id는 {U}-X001 꼴")
    chk_ox(q)
conv = set()
for q in mc:
    common(q, 'mc')
    if q.get('kind') == 'OX': chk_ox(q)
    elif q.get('kind') == 'MC': chk_mc(q)
    else: E(f"{q.get('id')}: kind")
    if q.get('from'): conv.add(q['from'])
    m = re.match(r'^(' + U + r'-P\d{3})[a-z]?$', q.get('id', ''))
    if m: conv.add(m.group(1))
for p in unit['pred']:
    if p['kind'] != 'MC' and p['id'] not in conv and not pf.get(p['id'], {}).get('drop'): E(f"NONMC 예상 {p['id']} 변환 안 됨")
pids = {p['id'] for p in unit['pred']}
for k, v in pf.items():
    if k not in pids: E(f'predfix {k}: 없는 예상 id')
    if not isinstance(v, dict): E(f'predfix {k}: 객체')
for p in unit['pred']:
    if p['kind'] == 'MC':
        ex = list(p['expl']); fx = pf.get(p['id'], {})
        if fx.get('drop'): continue
        if 'expl' in fx: ex = fx['expl']
        if any(not x for x in ex): W(f"예상 {p['id']}: 선지 해설이 빈 보기 있음 → predfix로 채우면 좋음")
n = len(ox); lo, hi = RANGE[U]
if ox:
    t = sum(1 for q in ox if q.get('a') is True)
    if not (0.35 <= t / n <= 0.6): W(f'OX의 O 비율 {t}/{n} — 대략 45% 권장')
if n < lo: E(f'OX {n}개 — 목표 {lo}~{hi}')
if n > hi + 15: W(f'OX {n}개 — 목표 {lo}~{hi}보다 많음(중복 확인)')
if not os.path.exists(B + 'out/' + U + '_report.md'): E('report.md 없음')
print(f'{U}: 기출 {len(jb)}/{len(want)} · OX {len(ox)} · 객관식(변환·보강) {len(mc)} · predfix {len(pf)}')
for w in warn: print('  △', w)
for e in err: print('  ✗', e)
print('✗', len(err), '· △', len(warn))
sys.exit(1 if err else 0)
