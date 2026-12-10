"""표 틀 손질·그림 넣기 대조(12-10 사용자 '정리표나 비교표에 그림 … 행과 열을 사용해서 가독성 좋게 … 검토 수정 개선' — 앞선 지시 '내용을 빼거나 삭제하지 말되')
  .venv/bin/python tools/tbl_keepcheck.py <SID> [KEY…] [--save]
  --save : 지금 조각 work/<SID>/parts/tables_<KEY>.txt 를 기준본 work/<SID>/tblfig/before/ 로 복사(이미 있으면 그대로)
  (없이) : 기준본 ↔ 지금 조각 → work/<SID>/tblfig/KEEP_<KEY>.md + 한 줄 요약
tbl_fmtcheck(칸 ↔ 칸)과 달리 **행·열을 다시 짠 표**도 견줌: 기준본 표의 모든 낱말 조각(칸을 ' / '·' · '·'|'로 나눈 것 — 표시 기호 {r:}·{n:}·**·== 와 빈칸은 빼고 견줌)이
  ① 같은 제목 표 안에 그대로 있으면 통과(어느 행·열로 옮겨도 됨) ② 조각을 ': '·' — '·' → '·괄호로 더 나눈 낱말이 모두 있으면 '쪼개짐'(라벨이 열 머리로 간 경우 — 통과)
  ③ 같은 강의의 다른 표에만 있으면 '옮김'(그 표에 해 둔 형광펜은 끊김 — 보고에) ④ 어디에도 없으면 ✗ 사라짐.
  표 제목(#TBL 첫 마디)·기출 칩 {jb:}·쪽 칩 [[…]]·있던 그림 {f:}가 사라져도 ✗. 끝 줄 '✗ n'은 0이어야 함(틀린 글을 바로잡은 것만 예외 — 보고에 '옛 → 새 · 근거 쪽')."""
import os, sys, re, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
a = [x for x in sys.argv[1:] if not x.startswith('--')]; sid = a[0].upper(); save = '--save' in sys.argv
PD = os.path.join(J.WORK, sid, 'parts'); OD = os.path.join(J.WORK, sid, 'tblfig'); BD = os.path.join(OD, 'before'); os.makedirs(BD, exist_ok=True)
keys = [k.upper() for k in a[1:]] or sorted(f[7:-4] for f in os.listdir(PD) if f.startswith('tables_') and f.endswith('.txt'))
def parse(p):
    T = []; cur = None
    for l in open(p, encoding='utf-8').read().split('\n'):
        if l.startswith('#TBL'): cur = {'title': l[4:].split(' | ')[0].strip(), 'head': l, 'H': [], 'R': [], 'N': [], 'raw': [l]}; T.append(cur)
        elif cur is None: continue
        else:
            cur['raw'].append(l)
            if l.startswith('H:'): cur['H'] = [c.strip() for c in l[2:].split(' | ')]
            elif l.startswith('R:'): cur['R'].append([c.strip() for c in l[2:].split(' | ')])
            elif l.startswith('N:'): cur['N'].append(l[2:].strip())
    return T
ATOM = re.compile(r'\{(?:jb|f):[^{}]*\}|\[\[[^\]]*\]\]')
MK = re.compile(r'\{[rnuek]:|\}|\*\*|==')
LEAD = re.compile(r'^[\s/①-⑳㉑-㉟⑴-⒇·•\-–—▶▸◦○●■□※]+')   # 12-10 '/' — 칩 뒤 ' / ' 조각 앞에 남는 빗금(거짓 ✗)
def strip(c): return MK.sub('', c)
def nz(c): return re.sub(r'\s+', '', c)
def cells(t): return t['H'] + [c for r in t['R'] for c in r] + t['N']
def pieces(c):
    """칸 하나 → (원자 토큰들, 낱말 조각들)"""
    at = ATOM.findall(c); c = strip(ATOM.sub(' / ', c))
    ps = [LEAD.sub('', x).strip(' /·') for x in re.split(r'\s+[/·]\s+|\s+[/·]$|\s*\|\s*|(?=[①-⑳])', c)]
    return at, [x for x in ps if len(re.sub(r'[\W_]+', '', x)) >= 2]
def subs(x): return [y for y in (LEAD.sub('', z).strip(' .,;:)(') for z in re.split(r'\s*[:=→←↔—–()（）\[\]「」,;]\s*|\s+-\s+|\s+vs\s+', x)) if len(re.sub(r'[\W_]+', '', y)) >= 2]
def text(t): return nz(strip(ATOM.sub('', ' '.join([t['title']] + cells(t)))))
tot = dict(same=0, edit=0, struct=0, new=0, moved=0, split=0, fig=0, bad=0)
for k in keys:
    p = os.path.join(PD, f'tables_{k}.txt'); b = os.path.join(BD, f'tables_{k}.txt')
    if save:
        if os.path.exists(p) and not os.path.exists(b): shutil.copy(p, b)
        continue
    if not os.path.exists(b) or not os.path.exists(p): print(f'{sid} {k}: 기준본 또는 조각 없음'); continue
    O, N = parse(b), parse(p); nb = {}; c = dict.fromkeys(tot, 0); out = [f'# 표 보존 대조 {sid} {k} — 기준본 ↔ 지금', '']
    for t in N: nb.setdefault(t['title'], t)
    alltx = nz(strip(ATOM.sub('', ' '.join(' '.join([t['title']] + cells(t)) for t in N)))); allraw = '\n'.join(l for t in N for l in t['raw'])
    oldf = sum(len(re.findall(r'\{f:', l)) for t in O for l in t['raw']); c['fig'] = sum(len(re.findall(r'\{f:', l)) for t in N for l in t['raw']) - oldf
    ot = {t['title'] for t in O}; c['new'] = sum(1 for t in N if t['title'] not in ot)
    for o in O:
        n = nb.get(o['title']); hd = []
        if n is None:
            c['bad'] += 1; out.append(f'## ✗ 사라진 표(제목이 바뀌었거나 없어짐) 「{o["title"]}」'); n = {'title': '', 'H': [], 'R': [], 'N': [], 'raw': []}
        if n['raw'] == o['raw']: c['same'] += 1; continue
        tx = text(n) if n['raw'] else ''; st = (o['H'] != n['H']) or (len(o['R']) != len(n['R'])) or any(len(x) != len(y) for x, y in zip(o['R'], n['R']))
        for cell in cells(o):
            at, ps = pieces(cell)
            for x in at:
                if x in '\n'.join(n['raw']): continue
                if x in allraw: c['moved'] += 1; hd.append(f'- 옮김(다른 표로) 칩·그림 {x[:80]}')
                elif x.startswith('{f:') and re.sub(r'[@=].*', '', x) in re.sub(r'[@=][^}]*', '', allraw): hd.append(f'- 그림 좌표·설명 고침 {x[:80]}')
                else: c['bad'] += 1; hd.append(f'- ✗ 사라진 칩·그림 {x[:100]}')
            for x in ps:
                z = nz(x)
                if z in tx: continue
                if z in alltx: c['moved'] += 1; hd.append(f'- 옮김(다른 표로) 「{x[:90]}」'); continue
                ss = subs(x); miss = [y for y in ss if nz(y) not in alltx]
                if ss and not miss: c['split'] += 1; continue
                c['bad'] += 1; hd.append(f'- ✗ 사라짐 「{x[:160]}」' + (f' — 없는 낱말: {" ‖ ".join(miss)[:160]}' if ss and len(miss) < len(ss) else ''))
        if n['raw']:
            c['struct' if st else 'edit'] += 1
            if st: hd.insert(0, f'- 틀 바뀜: H {" | ".join(o["H"])[:150]} → {" | ".join(n["H"])[:150]} · 행 {len(o["R"])} → {len(n["R"])}')
        if hd: out += [f'## 「{o["title"]}」'] + hd
    for t in N:
        if t['title'] not in ot: out.append(f'## 새 표 「{t["title"]}」 — 행 {len(t["R"])}')
        w = [i for i, r in enumerate(t['R'], 1) if t['H'] and len(r) != len(t['H'])]
        if w: c['bad'] += len(w); out.append(f'## ✗ 칸 수가 머리와 다른 행 「{t["title"]}」: {w[:12]}')
    s = f'{sid} {k}: 표 {len(O)} → {len(N)} · 그대로 {c["same"]} · 손질(틀 그대로) {c["edit"]} · 틀 바뀜 {c["struct"]} · 새 표 {c["new"]} · 새 그림 {c["fig"]} · 쪼개짐 {c["split"]} · 옮김 {c["moved"]} · ✗ {c["bad"]}'
    out += ['', s]; open(os.path.join(OD, f'KEEP_{k}.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print(s)
    for x in tot: tot[x] += c[x]
if not save and len(keys) > 1: print(f'{sid} 합계: 그대로 {tot["same"]} · 손질 {tot["edit"]} · 틀 바뀜 {tot["struct"]} · 새 표 {tot["new"]} · 새 그림 {tot["fig"]} · 옮김 {tot["moved"]} · ✗ {tot["bad"]}')
