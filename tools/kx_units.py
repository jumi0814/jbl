"""해설 디벨롭(KX) 워크플로 묶음 짜기 — work/<SID>/kx/units.json(kx_prep) → guide/handoff/wf4q/kx_units.json
  .venv/bin/python tools/kx_units.py [--skip HINS:BLAW,…] [--cap 27] [--big 34]
  무게(JB 1 · 물려받을 기출 없는 예상 0.5 · 그 밖 예상 0.12) cap 안팎으로 같은 과목 강의를 묶음 · big 넘는 강의는 혼자 + 두 토막(같은 파일이라 차례로)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
a = sys.argv[1:]
def opt(n, d):
    return a[a.index(n) + 1] if n in a else d
SKIP = set(x for x in opt('--skip', '').split(',') if x); CAP = float(opt('--cap', '28')); BIG = float(opt('--big', '34'))
units = []
for SID in J.sids():
    f = os.path.join(J.ROOT, 'work', SID, 'kx', 'units.json')
    if not os.path.exists(f): print('없음', f); continue
    bins = []
    for r in sorted(json.load(open(f)), key=lambda r: -r['w']):   # 무거운 강의부터 첫 칸 맞춤(first-fit)
        if f"{SID}:{r['k']}" in SKIP: continue
        if r['w'] > BIG:
            ids = re.findall(r'^- (\S+) \|', open(os.path.join(J.ROOT, 'work', SID, 'kx', r['k'] + '_jobs.md'), encoding='utf-8').read(), flags=re.M)
            h = (len(ids) + 1) // 2
            units.append({'sid': SID, 'keys': [r['k']], 'w': r['w'], 'chunks': [f"앞 토막 — JB 문항 {ids[0]}~{ids[h - 1]}({h}문항 · jobs.md 차례) + 예상문제는 '물려받는 기출'이 내 토막 문항인 것만(뒤 토막 기출을 물려받는 예상은 보고에 'aid → 기출 id'로 넘김 · '물려받는 기출: 없음'은 뒤 토막 몫 — 같은 파일)", f"뒤 토막 — JB 문항 {ids[h]}~{ids[-1]}({len(ids) - h}문항) + 예상문제는 '물려받는 기출'이 내 토막 문항인 것과 '없음' 전부 + 앞 토막이 넘긴 예상이 내 핵심 정리와 맞는지(앞 토막이 쓴 글은 그대로 두고 꼴을 맞춤)"]})
            continue
        for b_ in bins:
            if b_['w'] + r['w'] <= CAP: b_['keys'].append(r['k']); b_['w'] = round(b_['w'] + r['w'], 1); break
        else: bins.append({'sid': SID, 'keys': [r['k']], 'w': r['w']})
    units += bins
out = os.path.join(J.ROOT, 'guide', 'handoff', 'wf4q', 'kx_units.json')
json.dump({'model': 'opus', 'units': [{k: v for k, v in u.items() if k != 'w'} for u in units]}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for u in units: print(f"{u['sid']:6s} {'+'.join(u['keys']):34s} 무게 {u['w']}{' · 두 토막' if u.get('chunks') else ''}")
print(f'묶음 {len(units)} · 담당 {sum(2 * len(u.get("chunks") or [1]) for u in units)} · 무게 합 {round(sum(u["w"] for u in units), 1)} → {os.path.relpath(out, J.ROOT)}')
