#!/usr/bin/env python3
"""주간 사용량 어림(12-04 사용자 '주간 한도 50% 언저리에서 자연스럽게 끊어 줘') — 사용량 수치는 직접 읽을 수 없어, 사용자가 알려 준 %(usage_base.json 'readings')와
그 뒤 담당·메인이 쓴 토큰(가중 단위)을 세어 어림한다. 사용: python3 guide/handoff/wf4q/usage_track.py [--add <pct>]   (--add = 사용자가 지금 %를 알려 줌 → 보정점 추가)
가중 단위 = (출력×5 + 캐시쓰기×1.25 + 새 입력 + 캐시읽기×0.1) × 모델 배수(opus 1 · sonnet 0.6 · haiku 0.2 · fable 3 — 어림) / 1e6
"""
import json, os, sys, glob, time
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(HERE, 'usage_base.json')
P = '/root/.claude/projects/-home-user-jbl/a0af02c5-0dbc-52ee-b82b-13be879fb1dd'
def mult(m):
    m = m or ''
    return 3 if 'fable' in m else 0.6 if 'sonnet' in m else 0.2 if 'haiku' in m else 1
def units_since(t0):
    tot = 0.0; seen = set()
    for f in glob.glob(P + '/subagents/workflows/*/agent-*.jsonl') + [P + '.jsonl']:
        if os.path.getmtime(f) < time.mktime(time.strptime(t0[:19], '%Y-%m-%dT%H:%M:%S')) - 86400: continue
        for line in open(f, encoding='utf-8', errors='ignore'):
            if '"usage"' not in line: continue
            try: m = json.loads(line)
            except Exception: continue
            ts = m.get('timestamp') or ''; msg = m.get('message') or {}; u = msg.get('usage'); i = msg.get('id')
            if not u or m.get('type') != 'assistant' or ts < t0 or i in seen: continue
            seen.add(i)
            tot += (u.get('output_tokens', 0) * 5 + u.get('cache_creation_input_tokens', 0) * 1.25 + u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) * 0.1) * mult(msg.get('model')) / 1e6
    return tot
B = json.load(open(BASE)) if os.path.exists(BASE) else {'readings': [], 'carry': 0.0}
now = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime())
if '--add' in sys.argv:
    pct = float(sys.argv[sys.argv.index('--add') + 1])
    u = B['carry'] + (units_since(B['readings'][0]['t']) if B['readings'] else 0.0)
    B['readings'].append({'t': now, 'pct': pct, 'units': round(u, 2)}); json.dump(B, open(BASE, 'w'), indent=1); print('보정점 추가', B['readings'][-1])
R = B['readings']
if not R: print('보정점 없음 — --add <pct>'); sys.exit()
u = B['carry'] + units_since(R[0]['t']); last = R[-1]
rate = None
if len(R) >= 2 and R[-1]['units'] > R[0]['units'] and R[-1]['pct'] > R[0]['pct']: rate = (R[-1]['pct'] - R[0]['pct']) / (R[-1]['units'] - R[0]['units'])
print(f"지금 {now}Z · 첫 보정 뒤 가중 단위 {u:.1f} · 마지막 보정 {last['pct']}%({last['t']}Z · 단위 {last['units']})")
print(f"어림 = {last['pct'] + (u - last['units']) * rate:.1f}% (1단위 ≈ {rate:.3f}%p)" if rate else "어림 불가 — 보정점이 하나뿐(사용자가 %를 한 번 더 알려 주면 환산)")
