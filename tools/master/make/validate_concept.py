#!/usr/bin/env python3
# 개념 강의 출력 검사: python3 validate_concept.py <KEY>
import json, sys, os, re
B = '/tmp/claude-0/s/812313908734/scratchpad/ml/'
K = sys.argv[1]
err = []; warn = []
E = err.append; W = warn.append
old = json.load(open(B + f'in/concept_{K}.json', encoding='utf-8'))
p = B + f'out/concept_{K}.json'
if not os.path.exists(p): print('✗ 파일 없음', p); sys.exit(1)
try: new = json.load(open(p, encoding='utf-8'))
except Exception as ex: print('✗ JSON 오류', ex); sys.exit(1)
for f in ('sid', 'key', 'title', 'year', 'mins', 'lead', 'cards'):
    if f not in new: E(f'강의 필드 {f} 없음')
if new.get('sid') != old['sid'] or new.get('key') != old['key']: E('sid/key 바뀜')
sid = old['sid']
jb = json.load(open(B + f'in/jb_{sid}_{K}.json', encoding='utf-8')) if os.path.exists(B + f'in/jb_{sid}_{K}.json') else []
jbm = {j['id']: j for j in jb}
ids = set(); used = set()
oc = {c['id']: c for c in old['cards']}
for c in new.get('cards', []):
    i = c.get('id', '?')
    if i in ids: E(f'{i}: 카드 id 중복')
    ids.add(i)
    for f in ('title', 'p', 'core', 'detail', 'table', 'exam', 'fig', 'level', 'caution'):
        if f not in c: E(f'{i}: 필드 {f} 없음')
    if c.get('level') not in ('핵심', '반복 기출', '26 강조', '과거 기출'): E(f"{i}: level 값 '{c.get('level')}'")
    t = c.get('table') or []
    if t and len({len(r) for r in t}) != 1: E(f'{i}: 표 행의 열 수가 다름')
    if t and len(t) < 2: E(f'{i}: 표에 머리만 있음')
    for q in c.get('exam') or []:
        if not isinstance(q, list) or len(q) != 5: E(f'{i}: exam 항목은 [연도 표지, id, 질문, 정답, 해설] 5칸 — {str(q)[:50]}'); continue
        if any(not isinstance(x, str) or not x.strip() for x in q): E(f'{i}: exam 빈 칸 — {str(q)[:60]}')
        if len(q[4]) < 15: E(f'{i}: exam 해설이 너무 짧음 — {q[1]}')
        for x in re.findall(r'[A-Z]+\d+', q[1]):
            used.add(x)
            if x not in jbm and ':' not in q[1]: W(f'{i}: exam id {x}가 이 강의 JB 목록에 없음(다른 강의 기출 연계면 무시)')
    blob = json.dumps(c, ensure_ascii=False)
    if re.search(r'<[a-z/]|\*\*', blob): E(f'{i}: HTML·마크다운 금지')
    for b in ('제시한 진술', '위 올바른 개념', '해설 참조'):
        if b in blob: E(f'{i}: 금지 문구 {b}')
    if i in oc:
        of = [(f['id'], f['hash'], f.get('ratio'), f.get('style')) for f in oc[i]['fig']]
        nf = [(f['id'], f['hash'], f.get('ratio'), f.get('style')) for f in c.get('fig') or []]
        if of != nf: E(f'{i}: fig가 바뀜(그림은 그대로 둘 것)')
    elif not oc:   # 새로 짓는 강의: id = <KEY>-1 … · 그림은 in/fig_<KEY>.json에 있는 쪽만
        if not re.match(r'^' + K + r'-\d+$', i): E(f'{i}: 카드 id는 {K}-1 꼴')
        FG = {(f['id'], f['hash']) for f in json.load(open(B + f'in/fig_{K}.json'))}
        for f in c.get('fig') or []:
            if (f.get('id'), f.get('hash')) not in FG: E(f"{i}: 그림 {f.get('id')}.{f.get('hash')}가 목록에 없음")
            if not f.get('cap'): E(f"{i}: 그림 cap 없음")
            if f.get('ratio') or f.get('style'): E(f"{i}: 그림 ratio·style은 쓰지 않음(쪽 전체)")
        for f in ('why', 'mem'):
            if not c.get(f) and c.get('level') != '과거 기출': W(f'{i}: {f} 없음')
    else:
        if not re.match(r'^' + K + r'-N\d+$', i): E(f'{i}: 새 카드 id는 {K}-N1 꼴')
        if c.get('fig'): E(f'{i}: 새 카드 fig는 []')
for i in oc:
    if i not in ids: E(f'기존 카드 {i} 없어짐')
for k in jbm:
    if k not in used: E(f'JB {k} ({jbm[k]["prof"]} · {"·".join(jbm[k]["years"])}) 빠짐')
if not os.path.exists(B + f'out/concept_{K}_report.md'): E('report.md 없음')
nq = sum(len(c.get('exam') or []) for c in new.get('cards', []))
oq = sum(len(c['exam']) for c in old['cards'])
print(f"{K}: 카드 {len(old['cards'])} → {len(new.get('cards', []))} · 기출 항목 {oq} → {nq} · JB {len(used & set(jbm))}/{len(jbm)}")
for w in warn: print('  △', w)
for e in err: print('  ✗', e)
print('✗', len(err), '· △', len(warn))
sys.exit(1 if err else 0)
