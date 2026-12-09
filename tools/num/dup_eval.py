"""12-10 B-7 겹침 판정(dupOf) 실제 자료 시험 — 감사 담당 자료(work/num/audit/raw_<SID>.json · cfg_<SID>.json · lib_jb.json)로
넘버링 자료 문제 하나하나를 후보로, 그 과목 JB·예상문제 전부 + 앞선 자료 문제를 '내 넘버링'으로 두고 화면 num.js의 dupOf를 그대로 돌림(크롬 — docs 허브).
판정 맞음/틀림 = 감사 담당 결정(JB = lib_jb 같은 연결 · 예상 = cfg pred_same · 자료끼리 = cfg lib_same).
출력: 과목마다 same(맞음/틀림) · sim(같은 문제/다른 문제) · 놓침(같은 문제인데 판정 없음) + 틀린 쌍 목록 → work/_tmp/num1210/EVAL_dupOf.md
쓰는 법: JBL_HTTP=1 .venv/bin/python tools/num/dup_eval.py   (자료는 메인 폴더 /home/user/jbl/work·tools/num/lib_jb.json — 고치지 않고 읽기만)"""
import os, sys, json, asyncio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); os.environ.setdefault('JBL_HTTP', '1')
import jblpaths as J
from playwright.async_api import async_playwright
MAIN = os.environ.get('JBL_MAIN', '/home/user/jbl')
A = os.path.join(MAIN, 'work', 'num', 'audit'); LP = json.load(open(os.path.join(HERE, 'lib_pr.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'lib_pr.json')) else {}; LJ = json.load(open(os.path.join(MAIN, 'tools', 'num', 'lib_jb.json'), encoding='utf-8'))
SIDS = ['CONS4', 'IMPL4', 'OMS2', 'ESTH4', 'ANAT4', 'GERI4']
JS = """([jb, pr, items, PR]) => { const N = window.JBLNUM, h = s => '<p>' + String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\\n/g, '</p><p>') + '</p>';
  const pool = jb.map(x => ({ id: 'jb:' + x.id, q: h(x.q), a: h(x.a), src: [{ t: 'jb', id: x.id }], del: false })).concat(pr.map(x => ({ id: 'pr:' + x.id, q: h(x.q), a: h(x.a), src: [{ t: 'pred', id: x.id }], del: false }))), out = [];
  for (const y of items) { const q = h(y.q), a = h(y.a), z = N._dupOf({ t: 'word', id: y.id, cid: y.id, key: N._qKey(q), q, a, lk: (PR[y.id] || []).map(v => 'pr:' + v) }, pool, {}); if (z) out.push([y.id, z.it.id, z.k, z.w || '', z.d || 0]); pool.push({ id: y.id, q, a, src: [{ t: 'word', id: y.id }], del: false }); }
  return out; }"""
async def main():
    rep = ['# dupOf 실제 자료 시험(12-10 — tools/num/dup_eval.py)', '', '| 과목 | 자료 문제 | same 맞음 | same 틀림(ⓐ) | sim 같은 문제 | sim 다른 문제(ⓑ) | 놓침 JB(lib_jb 구제) | 놓침 예상·자료 |', '|---|---|---|---|---|---|---|---|']
    bad = []; tot = [0] * 7
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto(J.HUB_URL + '#/_num/CONS4'); await pg.wait_for_selector('#numv .nm-side', timeout=60000)
        for sid in SIDS:
            d = json.load(open(os.path.join(A, f'raw_{sid}.json'), encoding='utf-8')); cfg = json.load(open(os.path.join(A, f'cfg_{sid}.json'), encoding='utf-8'))
            H = {y['id'].split(':')[-1]: y['id'] for y in d['items']}; PS = {x['mk'][-6:]: x['id'] for x in d['pr']}; JM = {x['id']: x['mk'] for x in d['jb']}
            ps = {(H[h], PS[q]) for h, L in cfg['pred_same'].items() for q in L if h in H and q in PS}; ls = {tuple(sorted((H[a], H[c]))) for a, c in cfg['lib_same'] if a in H and c in H}
            truth = lambda a, c: (JM.get(c[3:]) in [x for x in (LJ.get(a) or []) if not x.startswith('~')]) if c.startswith('jb:') else ((a, c[3:]) in ps) if c.startswith('pr:') else (tuple(sorted((a, c))) in ls)
            R = await pg.evaluate(JS, [d['jb'], d['pr'], d['items'], LP])
            got = {r[0]: r for r in R}; I = {y['id']: y for y in d['items']}; Q = {**{'jb:' + x['id']: x for x in d['jb']}, **{'pr:' + x['id']: x for x in d['pr']}, **I}
            c = [0] * 6
            for a, cb, k, w, dd in R:
                t = truth(a, cb)
                if k == 'same': c[0 if t else 1] += 1
                else: c[2 if t else 3] += 1
                if (k == 'same' and not t) or (k == 'sim' and not t): bad.append(f"- {sid} {k}{'(' + w + ')' if w else ''} {dd:.2f} · 「{I[a]['q'][:50]}」 ↔ 「{Q[cb]['q'][:60]}」")
            for y in d['items']:   # 놓침 = 같은 문제(JB·예상·자료)가 있는데 판정 없음
                js = {'jb:' + x['id'] for x in d['jb'] if x['mk'] in [v for v in (LJ.get(y['id']) or []) if not v.startswith('~')]}
                pp = {'pr:' + q for (a, q) in ps if a == y['id']}
                if y['id'] in got and got[y['id']][1] in js | pp: continue
                if js: c[4] += 1
                elif pp: c[5] += 1
            rep.append(f"| {sid} | {len(d['items'])} | {c[0]} | {c[1]} | {c[2]} | {c[3]} | {c[4]} | {c[5]} |"); tot = [tot[0] + len(d['items'])] + [tot[i + 1] + c[i] for i in range(6)]
        await b.close()
    rep.append(f"| 계 | {' | '.join(map(str, tot))} |")
    rep += ['', '## 틀린 판정(same·sim인데 감사 결정은 다른 문제)', ''] + (bad or ['- 없음'])
    rep += ['', '- 놓침 JB는 화면이 lib_jb(자료 ↔ JB 연결)로 같은 문제로 봄(libDup w jb) — 글 판정 밖 · 놓침 예상·자료는 겹침 찾기(답 dice·교차)로도 못 잡은 것', '- 한 후보에 가장 가까운 내 문제 하나만 판정(화면과 같음)']
    os.makedirs(os.path.join(MAIN, 'work', '_tmp', 'num1210'), exist_ok=True); out = os.path.join(MAIN, 'work', '_tmp', 'num1210', 'EVAL_dupOf.md'); open(out, 'w', encoding='utf-8').write('\n'.join(rep) + '\n'); print('\n'.join(rep[:12])); print('→', out, f'틀린 판정 {len(bad)}')
asyncio.run(main())
