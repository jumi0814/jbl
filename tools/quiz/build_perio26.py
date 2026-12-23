"""12-23 노인치과학 치주 파트 교과서 탈 대비 — 따로 만드는 한 파일 HTML(허브와 무관)
문항 tools/quiz/perio26/G*.json + 분석 글 analysis.html → 검사 ✗0 → docs/quiz/perio26.html"""
import json, os, re, sys, glob
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H)); SRC = os.path.join(H, 'perio26')
OUT = os.path.join(ROOT, 'docs', 'quiz', 'perio26.html')
TW = {'증가↔감소', '낱말 바꾸기', '뒤 마디 뒤집기', '원문 그대로', '적응증↔금기', '장점 바꿔 붙이기', '원인 바꾸기', '비교·과장'}
L = [q for f in sorted(glob.glob(SRC + '/G*.json')) for q in json.load(open(f, encoding='utf-8'))]
bad = []; seen = set(); st = {}; out = []
for q in L:
    i = q['id']
    if i in seen: bad.append(f'{i} id 겹침')
    seen.add(i); k = re.sub(r'\W', '', q['stem'])
    if q['type'] == 'TF' and k in st: bad.append(f'{i} = {st[k]} 같은 문장')
    st[k] = i
    for f in ('prof', 'sec', 'stem', 'key', 'src'):
        if not q.get(f): bad.append(f'{i} {f} 없음')
    if q['type'] == 'TF':
        if q.get('ans') not in ('T', 'F'): bad.append(f'{i} 답 {q.get("ans")}')
        if q.get('twist') not in TW: bad.append(f'{i} twist {q.get("twist")}')
        if (q['ans'] == 'T') != (q.get('twist') == '원문 그대로'): bad.append(f'{i} 답 {q["ans"]} ↔ {q.get("twist")}')
        if not q.get('orig') or not q.get('why'): bad.append(f'{i} 원문·풀이 없음')
        r = dict(opts=['맞다 (T)', '틀리다 (F)'], ans=[1 if q['ans'] == 'T' else 2], why=['', ''], whyt=q.get('why'), orig=q.get('orig'), twist=q.get('twist'))
    else:
        o, a, w = q.get('opts') or [], q.get('ans') or [], q.get('why') or []
        if len(o) != 5 or len(w) != 5 or len(a) != 1 or not 1 <= a[0] <= 5: bad.append(f'{i} 선지 {len(o)} 해설 {len(w)} 답 {a}')
        elif q['type'] in ('옳은 것', '옳지 않은 것'):
            for n, x in enumerate(w, 1):
                want = ('○' if n in a else '✕') if q['type'] == '옳은 것' else ('✕' if n in a else '○')
                if x.strip()[0] != want: bad.append(f'{i} 해설 {n} 표시 {x[:12]}')
        else: bad.append(f'{i} type {q["type"]}')
        r = dict(opts=o, ans=a, why=w)
    r.update({k: q[k] for k in ('id', 'prof', 'sec', 'type', 'stem', 'key', 'src')}, hot=int(q.get('hot') or 1), kind=q.get('kind') or '탈', jb=str(q.get('jb') or ''))
    out.append(r)
print(f'문항 {len(L)} · ✗ {len(bad)}'); [print('  ✗', x) for x in bad]
tf = [q for q in L if q['type'] == 'TF']
print(dict(Counter(q['prof'] for q in L)), 'T/F', dict(Counter((q['prof'], q['ans']) for q in tf)), '★★★', sum(int(q.get('hot') or 1) >= 3 for q in L)); print(dict(Counter(q['twist'] for q in tf)))
if bad: sys.exit(1)
t = open(H + '/perio26_template.html', encoding='utf-8').read()
an = open(SRC + '/analysis.html', encoding='utf-8').read()
js = json.dumps(out, ensure_ascii=False).replace('</', '<\\/')
t = t.replace('/*DATA*/[]', js).replace('/*META*/{}', '{"lec":{}}').replace('/*ANALYSIS*/', an)
open(OUT, 'w', encoding='utf-8').write(t); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
