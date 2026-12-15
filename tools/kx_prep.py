"""해설 디벨롭(KX — guide/handoff/KX_BRIEF.md) 준비: 강의마다 담당이 볼 목록 + 기준본.
  .venv/bin/python tools/kx_prep.py <SID> [--force]
  → work/<SID>/kx/annot_before.txt(기준본 — 있으면 그대로, --force면 다시) · work/<SID>/kx/<KEY>_jobs.md(JB 문항 · 예상문제 목록) · 강의별 무게 표 출력
먼저: build4(팩) · dump_review · split_parts --force."""
import os, sys, re, html, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
SID = sys.argv[1].upper(); sid = SID.lower(); FORCE = '--force' in sys.argv
ROOT = J.ROOT; KX = os.path.join(ROOT, 'work', SID, 'kx'); os.makedirs(KX, exist_ok=True)
src = os.path.join(ROOT, 'tools', sid, 'annot.txt'); bak = os.path.join(KX, 'annot_before.txt')
if FORCE or not os.path.exists(bak): open(bak, 'w', encoding='utf-8').write(open(src, encoding='utf-8').read())
P = J._load_js(os.path.join(ROOT, 'docs', 'packs', SID + '.js'))
def txt(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()
def blocks(t):
    out = []; cur = None
    for ln in t.split('\n'):
        if ln.startswith('@'): cur = {'head': ln, 'id': ln[1:].split('|')[0].strip(), 'lines': []}; out.append(cur)
        elif cur is not None and ln.strip(): cur['lines'].append(ln)
    return out
B = blocks(open(src, encoding='utf-8').read())
def attr(b, k):
    m = re.search(r'\|\s*' + k + r'=([^|]*)', b['head']); return m.group(1).strip() if m else ''
bykey = {}
for b in B:
    k = attr(b, 'lec').split(':')[0]; bykey.setdefault(k, []).append(b)
jbof = {L['k']: list(L.get('jb') or []) for L in P['lect']}; name = {L['k']: L.get('t') or L.get('name') or L['k'] for L in P['lect']}
annot_ids = {b['id'] for b in B}
rows = []
for L in P['lect']:
    k = L['k']; bl = bykey.get(k, []); pr = [x for x in P['preds'] if x.get('k') == k and not x.get('x') and not x.get('fn')]
    if not bl and not pr: continue
    out = [f'# {SID} {k} — 해설 디벨롭 목록(KX)', f'고칠 파일: work/{SID}/parts/annot_{k}.txt(K·M 줄만) · tools/{sid}/pexp_{k}.txt', '', f'## JB 문항 {len(bl)}(원문·답 = work/{SID}/review/questions.md의 "=== <id>" 절)']
    for b in bl:
        q = P['cards'].get(b['id']); sh = ''
        if q:
            m = re.search(r'<div class="qtext[^"]*">(.*?)</div>\s*(?:<details class="srcd"|<div class="acts")', q, flags=re.S); sh = txt(m.group(1))[:110] if m else ''
        nk = sum(1 for l in b['lines'] if l.startswith('K:')); nm = sum(1 for l in b['lines'] if l.startswith('M:'))
        out.append(f"- {b['id']} | v={attr(b, 'v')} | lec={attr(b, 'lec')} | 지금 K {nk}줄 · M {nm}줄 | {sh}")
    out += ['', f'## 예상문제 {len(pr)}(활성 — 문제·답은 tools/{sid}/pred.txt · 고치지 않음)', '물려받는 기출 = b= 중 이 강의 문항의 첫 번째(빌드는 그중 K에 "핵심 정리:" 줄이 있는 첫 문항의 핵심 정리·변형 대비를 예상 카드에 붙임 — 맨 앞 기출에 핵심 정리를 못 쓰면 그다음 기출로 넘어감) · "없음"이면 pexp 블록을 써야 붙음', '']
    nob = 0
    for x in pr:
        inh = next((b_ for b_ in (x.get('b') or []) if b_ in jbof.get(k, []) and b_ in annot_ids), '')
        if not inh: nob += 1
        m = re.search(r'<div class="pq">(.*?)</div><div class="(?:acts|gbsc|figs)', x['html'], flags=re.S); qv = txt(m.group(1)) if m else ''
        m = re.search(r'<div class="pre2">(.*?)</div></section>', x['html'], flags=re.S); av = txt(m.group(1)) if m else ''
        out += [f"### {x['aid']}", f"- 우선 {x.get('pr', '')} · b={','.join(x.get('b') or []) or '없음'} · 물려받는 기출: {inh or '없음'} · {x.get('t', '')}", f"- 문제: {qv[:400]}", f"- 답: {av[:500]}", '']
    open(os.path.join(KX, k + '_jobs.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    rows.append((k, len(bl), len(pr), nob, round(len(bl) + 0.5 * nob + 0.12 * (len(pr) - nob), 1)))
print(f'{SID}: 기준본 {os.path.relpath(bak, ROOT)} · 강의 {len(rows)}')
for r in rows: print(f'  {r[0]:6s} JB {r[1]:3d} · 예상 {r[2]:3d}(물려받을 기출 없음 {r[3]:3d}) · 무게 {r[4]}')
json.dump([{'k': r[0], 'jb': r[1], 'pred': r[2], 'nob': r[3], 'w': r[4]} for r in rows], open(os.path.join(KX, 'units.json'), 'w'), ensure_ascii=False)
