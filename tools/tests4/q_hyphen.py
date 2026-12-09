"""JB 글 하이픈 회귀(12-09 — 둘째 감사 '✗ 글자': 추출본의 \\x02 = 원본 쪽의 하이픈인데 파서 rd()가 지워 'beta-lactam' → 'betalactam'으로 보이던 것)
  .venv/bin/python tools/tests4/q_hyphen.py
  ① 4Q 과목 파서(tools/<sid>/parse_<sid>.py)와 새 과목 틀(new_subject.py)의 rd()가 \\x02를 '-'로 바꿈(지우지 않음)
  ② 팩(docs/packs/<SID>.js)의 JB 글에 \\x02가 남지 않음
  ③ 추출본(work/jb — 있을 때만)에서 \\x02로 이어진 낱말 짝이 팩에 하이픈 꼴로 있음(붙은 꼴만 있고 하이픈 꼴이 없으면 FAIL)"""
import os, re, sys, glob, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
Q = json.load(open(os.path.join(ROOT, 'tools', 'quarters.json'), encoding='utf-8'))
sids = [s for s, v in Q['subjects'].items() if v.get('q') == '4q'] if isinstance(Q.get('subjects'), dict) else []
ok(len(sids) >= 9, f'4Q 과목 {len(sids)}개 읽음')
bad = []
for s in sids:
    d = s.lower(); fs = glob.glob(os.path.join(ROOT, 'tools', d, 'parse_*.py'))
    for f in fs:
        t = open(f, encoding='utf-8').read()
        if "\\x02" in t and ".replace('\\x02', '-')" not in t: bad.append(os.path.relpath(f, ROOT))
ok(not bad, f'① 4Q 파서 rd(): \\x02 → "-" (지우는 파서 {bad})')
t = open(os.path.join(ROOT, 'tools', 'new_subject.py'), encoding='utf-8').read()
ok(".replace('\\\\x02', '-')" in t, '① 새 과목 틀 rd(): \\x02 → "-"')
left, lost, seen = [], [], 0
for s in sids:
    p = os.path.join(ROOT, 'docs', 'packs', s + '.js')
    if not os.path.exists(p): continue
    pk = open(p, encoding='utf-8').read()
    if '\\u0002' in pk or '\x02' in pk: left.append(s)
    for f in glob.glob(os.path.join(ROOT, 'work', 'jb', s + '_20*', '*.txt')):
        for m in re.finditer(r'([A-Za-z]{2,})\x02([A-Za-z]{3,})', open(f, 'rb').read().decode('utf-8', 'replace')):
            a, b = m.group(1), m.group(2); seen += 1
            if a + b in pk and a + '-' + b not in pk: lost.append(f'{s} {a}-{b}')
ok(not left, f'② 팩에 \\x02 남음 0 ({left})')
ok(not lost, f'③ 추출본 하이픈 낱말 {seen}곳 — 팩에 붙은 꼴만 있는 것 {sorted(set(lost))}' if seen else '③ 추출본 없음(work/jb) — 건너뜀')
print('RESULT', 'FAIL' if F else 'PASS', *F[:3]); sys.exit(1 if F else 0)
