"""12-23 노인치과학 치주 파트 교과서 탈 대비 — 따로 만드는 한 파일 HTML(허브와 무관)
문항 tools/quiz/perio26/G*.json + 분석 글 analysis.html → 검사 ✗0 → docs/quiz/perio26.html"""
import json, os, re, sys, glob
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H)); SRC = os.path.join(H, 'perio26')
OUT = os.path.join(ROOT, 'docs', 'quiz', 'perio26.html')
LECREQ = '--nolec' not in sys.argv
SECO = ['26 강의 목록 암기', '26 강의 목록', '5장 치주조직의 노화', '26장 노인환자의 치주치료', '1·3·11·19장 나이 문장', '26 강의 빈칸·단답', '26 강의(NCD·후성유전)', '15장 비전염성질환(NCD)', '15장 당뇨와 치주', '16장 치주내과학']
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
    if q['type'] in ('빈칸', '목록'):
        body = q.get('items') if q['type'] == '목록' else q.get('ans')
        if not body or not q.get('why'): bad.append(f'{i} 카드 답·풀이 없음')
        if q['type'] == '빈칸' and '(' not in q['stem'] and '?' not in q['stem']: bad.append(f'{i} 빈칸 자리 없음')
        r = dict(card=1, opts=[], ans=[], why=[], whyt=q.get('why'), ansv=q.get('ans') if q['type'] == '빈칸' else '', items=q.get('items') or [])
    elif q['type'] == 'TF':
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
    r.update({k: q[k] for k in ('id', 'prof', 'sec', 'type', 'stem', 'key', 'src')}, hot=int(q.get('hot') or 1), kind=q.get('kind') or '탈', jb=str(q.get('jb') or ''), lec=q.get('lec') if isinstance(q.get('lec'), dict) and q['lec'].get('m') in ('같음', '다름', '없음') else None)
    if not q.get('card') and q['type'] not in ('빈칸', '목록') and r['lec'] is None and LECREQ: bad.append(f'{i} lec 없음')
    out.append(r)
print(f'문항 {len(L)} · ✗ {len(bad)}'); [print('  ✗', x) for x in bad]
out.sort(key=lambda r: (['이용무', '조영단'].index(r['prof']), SECO.index(r['sec']) if r['sec'] in SECO else (99 if r['sec'].startswith('58') else 50)))   # 교수 → 강의 먼저 → 교과서 장 차례(24장 → 58장 끝) · 같은 절 안은 쪽 차례 그대로
tf = [q for q in L if q['type'] == 'TF']
print('종류', dict(Counter(q['type'] if q['type'] in ('TF', '빈칸', '목록') else '객관식' for q in L)), '강의 매치', dict(Counter((q.get('lec') or {}).get('m', '-') for q in L)))
print(dict(Counter(q['prof'] for q in L)), 'T/F', dict(Counter((q['prof'], q['ans']) for q in tf)), '★★★', sum(int(q.get('hot') or 1) >= 3 for q in L)); print(dict(Counter(q['twist'] for q in tf)))
if bad: sys.exit(1)
t = open(H + '/perio26_template.html', encoding='utf-8').read()
an = open(SRC + '/analysis.html', encoding='utf-8').read()
js = json.dumps(out, ensure_ascii=False).replace('</', '<\\/')
t = t.replace('/*DATA*/[]', js).replace('/*META*/{}', '{"lec":{}}').replace('/*ANALYSIS*/', an).replace('/*MEMO*/', open(SRC + '/memo.html', encoding='utf-8').read())
open(OUT, 'w', encoding='utf-8').write(t); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
