"""표 줄바꿈 손질 대조(12-09 사용자 '줄바꿈만 최적으로 … 내용 자체를 바꿀 필요는 전혀 없고 … 용어 등을 바꾸거나 paraphrase 하면 안되구')
  .venv/bin/python tools/tbl_fmtcheck.py <SID> [KEY…] [--save]
  --save : 지금 조각 work/<SID>/parts/tables_<KEY>.txt 를 기준본 work/<SID>/tblfmt/before/ 로 복사(이미 있으면 그대로 — 다시 덮지 않음)
  (없이) : 기준본 ↔ 지금 조각을 표·행·칸마다 견줌 → work/<SID>/tblfmt/DIFF_<KEY>.md + 한 줄 요약
판정(칸): 같음 / 줄바꿈만(' / '·' · '와 빈칸을 뺀 글자가 같음) / 덧붙임(옛 글자가 차례대로 다 남고 새 글자가 더해짐) / ✗ 바뀜(옛 글자가 빠지거나 달라짐 — 보고에 까닭·근거 쪽이 있어야 함)
      (표·행): 새 표 · 새 행 · ✗ 사라진 표 · ✗ 사라진 행 · 칸 수 바뀜(H: 포함). 끝 줄 '✗ n' = 바뀜 + 사라짐(0이 기본 — 0이 아니면 검수 담당이 하나씩 확인)."""
import os, sys, re, shutil, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
a = [x for x in sys.argv[1:] if not x.startswith('--')]; sid = a[0].upper(); save = '--save' in sys.argv
PD = os.path.join(J.WORK, sid, 'parts'); BD = os.path.join(J.WORK, sid, 'tblfmt', 'before'); OD = os.path.join(J.WORK, sid, 'tblfmt'); os.makedirs(BD, exist_ok=True)
keys = [k.upper() for k in a[1:]] or sorted(f[7:-4] for f in os.listdir(PD) if f.startswith('tables_') and f.endswith('.txt'))
def parse(p):
    T = []; cur = None
    for l in open(p, encoding='utf-8').read().split('\n'):
        if l.startswith('#TBL'): cur = {'title': l[4:].split(' | ')[0].strip(), 'head': l, 'H': None, 'R': [], 'N': []}; T.append(cur)
        elif cur is None: continue
        elif l.startswith('H:'): cur['H'] = [c.strip() for c in l[2:].split(' | ')]
        elif l.startswith('R:'): cur['R'].append([c.strip() for c in l[2:].split(' | ')])
        elif l.startswith('N:'): cur['N'].append(l[2:].strip())
    return T
MK = re.compile(r'\{[rnuek]:|\}(?!\})|\*\*|==')   # 12-09 표시를 닫고 다시 연 것({n:A · B} → {n:A} / {n:B})은 낱말이 그대로 — 표시 기호는 빼고 견줌({jb:}·{f:}·[[…]]는 그대로 견줌)
KEEP = re.compile(r'\{(?:jb|f):[^{}]*\}')
def nz(c):
    hold = []; c = KEEP.sub(lambda m: hold.append(m.group(0)) or f'\x00{len(hold) - 1}\x00', c)
    c = MK.sub('', c); c = re.sub(r'\x00(\d+)\x00', lambda m: hold[int(m.group(1))], c)
    return re.sub(r'\s+', '', re.sub(r'\s+[/·]\s+', '', c))
def kind(o, n):
    if o == n: return 'same'
    if nz(o) == nz(n): return 'fmt'
    x, y = nz(o), nz(n); i = 0
    for ch in y:
        if i < len(x) and ch == x[i]: i += 1
    return 'add' if i == len(x) else 'chg'
tot = {'fmt': 0, 'add': 0, 'chg': 0, 'newrow': 0, 'newtbl': 0, 'gone': 0}
for k in keys:
    p = os.path.join(PD, f'tables_{k}.txt'); b = os.path.join(BD, f'tables_{k}.txt')
    if save:
        if os.path.exists(p) and not os.path.exists(b): shutil.copy(p, b)
        continue
    if not os.path.exists(b) or not os.path.exists(p): print(f'{sid} {k}: 기준본 또는 조각 없음'); continue
    O, N = parse(b), parse(p); ob = {t['title']: t for t in O}; c = dict.fromkeys(tot, 0); out = [f'# 표 대조 {sid} {k} — 기준본 ↔ 지금', '']
    for t in N:
        o = ob.pop(t['title'], None)
        if o is None:
            m = difflib.get_close_matches(t['title'], list(ob), 1, 0.75)
            if m: o = ob.pop(m[0]); out.append(f'- 제목 바뀜: 「{m[0]}」 → 「{t["title"]}」')
        if o is None: c['newtbl'] += 1; out.append(f'## 새 표 「{t["title"]}」 — 행 {len(t["R"])} (모든 칸 근거 쪽 확인)'); continue
        hd = []
        if (o['H'] or []) != (t['H'] or []): hd.append(f'- H: {" | ".join(o["H"] or [])} → {" | ".join(t["H"] or [])}')
        OR = o['R']; used = set()   # 첫 칸이 같은 행이 여럿일 수 있음 → 아직 안 쓴 옛 행 가운데 첫 칸이 같은 것(없으면 가장 비슷한 것)
        for r in t['R']:
            key = nz(r[0]); cand = [i for i, x in enumerate(OR) if i not in used and nz(x[0]) == key]
            if len(cand) > 1: cand.sort(key=lambda i: -difflib.SequenceMatcher(None, nz(' | '.join(OR[i])), nz(' | '.join(r)), autojunk=False).quick_ratio())
            if not cand:
                m = difflib.get_close_matches(key, [nz(x[0]) for i, x in enumerate(OR) if i not in used], 1, 0.7)
                cand = [i for i, x in enumerate(OR) if i not in used and m and nz(x[0]) == m[0]]
            if not cand: c['newrow'] += 1; hd.append(f'- 새 행: {" | ".join(r)[:400]}'); continue
            used.add(cand[0]); orr = OR[cand[0]]
            if len(orr) != len(r): hd.append(f'- 칸 수 {len(orr)} → {len(r)}: 「{r[0][:40]}」')
            for j, (x, y) in enumerate(zip(orr, r)):
                kd = kind(x, y)
                if kd == 'same': continue
                c[kd] += 1
                if kd == 'add':
                    sm = difflib.SequenceMatcher(None, x, y, autojunk=False); ad = ' ‖ '.join(y[j1:j2] for tg, i1, i2, j1, j2 in sm.get_opcodes() if tg in ('insert', 'replace') and y[j1:j2].strip(' /·'))
                    hd.append(f'- 덧붙임 「{r[0][:30]}」 {j + 1}칸: + {ad[:300]}')
                elif kd == 'chg': hd.append(f'- ✗ 바뀜 「{r[0][:30]}」 {j + 1}칸:\n    옛: {x[:500]}\n    새: {y[:500]}')
            for x in orr[len(r):]:
                if nz(x): c['chg'] += 1; hd.append(f'- ✗ 칸 사라짐 「{r[0][:30]}」: {x[:300]}')
        for i, orr in enumerate(OR):
            if i not in used: c['gone'] += 1; hd.append(f'- ✗ 사라진 행: {" | ".join(orr)[:400]}')
        on = [nz(x) for x in o['N']]; nn = [nz(x) for x in t['N']]
        for x in o['N']:
            if nz(x) not in nn and not any(kind(x, y) in ('fmt', 'add') for y in t['N']): c['chg'] += 1; hd.append(f'- ✗ N: 줄 빠짐/바뀜: {x[:300]}')
        for y in t['N']:
            if nz(y) not in on and not any(kind(x, y) == 'fmt' for x in o['N']): hd.append(f'- N: 새/덧붙임: {y[:300]}')
        if hd: out += [f'## 「{t["title"]}」'] + hd
    for tl in ob: c['gone'] += 1; out.append(f'## ✗ 사라진 표 「{tl}」')
    bad = c['chg'] + c['gone']; s = f'{sid} {k}: 표 {len(O)} → {len(N)} · 줄바꿈만 {c["fmt"]}칸 · 덧붙임 {c["add"]}칸 · 새 행 {c["newrow"]} · 새 표 {c["newtbl"]} · ✗ {bad}(바뀜 {c["chg"]} · 사라짐 {c["gone"]})'
    out += ['', s]; open(os.path.join(OD, f'DIFF_{k}.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print(s)
    for x in tot: tot[x] += c[x]
if not save and len(keys) > 1: print(f'{sid} 합계: 줄바꿈만 {tot["fmt"]} · 덧붙임 {tot["add"]} · 새 행 {tot["newrow"]} · 새 표 {tot["newtbl"]} · ✗ {tot["chg"] + tot["gone"]}')
