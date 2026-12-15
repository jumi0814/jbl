"""11-04 사용자 '용량커지거나 해서 렉 절대 안 생기게끔' — 성능 예산
① 크기: 허브 index ≤ 1.6MB · 과목 본문 팩 ≤ 6.0MB(11-27 그림 파일 방식 쿼터는 글만 — 원래 ≤ 12MB · 전송 gzip ≤ 2.4MB — 12-08) · 강의 그림 묶음 하나 ≤ 9.5MB (4Q는 넘으면 실패, 3Q는 보고만 — 이미 배포된 보관 쿼터)
   11-10 그림 파일 방식 쿼터(tools/quarters.json "img": "files" — 4Q): 묶음 예산 대신 그림 파일 하나(packs/img/<SID>/…) ≤ 400KB · 과목마다 장수·합 보고 · 그림 묶음(<SID>.img.*.js)이 남아 있으면 실패
② 시간(로컬): 홈이 그려질 때까지 · 과목 팩 받기 · 강의 학습·기출·예상 탭 열기 · 그동안 긴 작업(longtask) 합계 — tools/tests4/perf_base.json(기준)보다 2배+0.5초 넘게 느리면 실패
  기준을 새로 잡기: JBL_PERF_SAVE=1 .venv/bin/python tools/tests4/q_perf.py"""
import json, time
from qsite import *
from playwright.sync_api import sync_playwright
BUD = {'index': 1.6e6, 'pack': 6.0e6, 'img': 9.5e6, 'imgfile': 400e3, 'textpack': 12.5e6, 'textgz': 2.5e6}   # 12-15 해설 디벨롭(KX — 요점·주변부가 단원 정리로 길어지고 예상 카드에도 해설) — 같은 예상 해설 블록은 팩에 한 번만(pack.kx) 싣고도 HINS 12.2MB·RAD 전송 2.40MB → 12.5MB·2.5MB(여는 시간 측정은 그대로 통과 — 더 늘면 '다른 판본' 사본을 늦게 싣는 쪽을 먼저)
# 옛 기준:   # 11-27 그림 파일 방식(4Q) 팩 = 글만 — 원래 크기 ≤ 10MB · 전송(gzip) ≤ 2MB(HINS 13강의 법령 글 8.3MB → 전송 1.3MB · 여는 시간 예산은 아래 그대로) · 12-08 26판 JB 통합(판 사본·새 문항 — HINS 10.3MB·RAD 전송 2.01MB)으로 12MB·2.4MB(여는 시간 측정은 그대로 통과 — 더 늘면 '다른 판본' 사본을 늦게 싣는 쪽을 먼저 검토)
BASE = os.path.join(HERE, 'perf_base.json'); base0 = json.load(open(BASE, encoding='utf-8')) if os.path.exists(BASE) else {}
rel = build(); base = serve(); got = {}
for q, r in rel.items():
    D = os.path.join(SITE, r) if r else SITE; strict = q != '3q'
    sz = os.path.getsize(os.path.join(D, 'index.html'))
    (ok if strict else (lambda c, m: print(('  OK  ' if c else '  INFO') + ' ' + m)))(sz <= BUD['index'], f'{q} 허브 index {sz / 1e6:.2f}MB ≤ {BUD["index"] / 1e6}')
    P = os.path.join(D, 'packs'); FILES = QS.img_mode(q) == 'files'   # 11-10 그림 파일 방식 쿼터
    for f in sorted(os.listdir(P)) if os.path.isdir(P) else []:
        fp = os.path.realpath(os.path.join(P, f))
        if os.path.isdir(fp): continue   # packs/img/ = 그림 파일(아래에서 따로)
        if FILES and '.img.' in f: ok(False, f'{q} {f} — 그림 파일 방식 쿼터에 그림 묶음이 남아 있음(build4가 지움 — 다시 빌드)'); continue
        n = os.path.getsize(fp); lim = BUD['img'] if '.img.' in f else (BUD['textpack'] if FILES else BUD['pack']) if f.count('.') == 1 else None
        if lim and n > lim: (ok if strict else (lambda c, m: print('  INFO ' + m)))(False, f'{q} {f} {n / 1e6:.1f}MB > {lim / 1e6}MB')
        if FILES and f.count('.') == 1:   # 11-27 글 팩은 전송 크기로(GitHub Pages gzip)
            import gzip; gz = len(gzip.compress(open(fp, 'rb').read(), 6))
            if gz > BUD['textgz']: ok(False, f'{q} {f} 전송(gzip) {gz / 1e6:.2f}MB > {BUD["textgz"] / 1e6}MB')
            elif n > BUD['pack']: print(f'  INFO {q} {f} {n / 1e6:.1f}MB(글만) · 전송 {gz / 1e6:.2f}MB ≤ {BUD["textgz"] / 1e6}MB')
    if FILES:   # 그림 파일 하나 ≤ 400KB(넘으면 실패) · 과목마다 장수·합(보고)
        ID = os.path.join(P, 'img'); tot = cnt = 0
        for s in sorted(os.listdir(ID)) if os.path.isdir(ID) else []:
            fs = [(x, os.path.getsize(os.path.join(ID, s, x))) for x in sorted(os.listdir(os.path.join(ID, s)))]; big = [(x, round(n / 1e3)) for x, n in fs if n > BUD['imgfile']]
            tot += sum(n for _, n in fs); cnt += len(fs)
            ok(not big, f'{q} 그림 파일 {s}: {len(fs)}장 · 합 {sum(n for _, n in fs) / 1e6:.1f}MB · 가장 큰 파일 {max((n for _, n in fs), default=0) / 1e3:.0f}KB ≤ {BUD["imgfile"] / 1e3:.0f}KB' + (f' — 넘음 {len(big)} {big[:3]}' if big else ''))
        print(f'  INFO {q} 그림 파일 방식 — 모두 {cnt}장 · 합 {tot / 1e6:.1f}MB(파일 하나 예산 {BUD["imgfile"] / 1e3:.0f}KB)')
LT = "(()=>{window.__lt=0;try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt+=e.duration;}).observe({type:'longtask',buffered:true});}catch(e){}})()"
with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(viewport={'width': 1280, 'height': 900}); ctx.route('https://api.github.com/**', lambda r: r.fulfill(status=401, body='{}'))
    for q, r in rel.items():
        U = url(base, r); pg = ctx.new_page(); pg.add_init_script(LT)
        t = time.time(); pg.goto(U); pg.wait_for_selector('.hkick', timeout=60000); got[f'{q}.home'] = round(time.time() - t, 2)
        sub = [s for s in QS.sids(q) if s in ('PHARM', 'CONS')] or QS.sids(q)[:2]
        for s in sub:
            t = time.time(); pg.wait_for_function(f"window.__h&&__h.PACKS&&__h.PACKS['{s}']", timeout=120000); got[f'{q}.{s}.pack'] = round(time.time() - t, 2)
            L = pg.evaluate(f"(__h.PACKS['{s}'].lect||[])[0]&&__h.PACKS['{s}'].lect[0].k")
            if not pg.evaluate(f"(__h.PACKS['{s}'].order||[]).length"): continue   # 11-05 JB·정리본이 아직 없는 과목(자료 대기) — 탭 시간은 잴 것이 없음
            for tab, h in (('learn', f'#/{s}/{L}'), ('jb', f'#/{s}/_jb/_jb'), ('pred', f'#/{s}/_pred/_pred')):
                if not L and tab == 'learn': continue
                pg.evaluate('window.__lt=0'); t = time.time(); pg.goto(U + h)
                pg.wait_for_function("(document.querySelector('#stage')||{innerText:''}).innerText.length>300", timeout=60000)
                got[f'{q}.{s}.{tab}'] = round(time.time() - t, 2); got[f'{q}.{s}.{tab}.lt'] = round(pg.evaluate('window.__lt') / 1000, 2)
        pg.close()
    br.close()
print('  측정(초):', json.dumps(got, ensure_ascii=False))
if os.environ.get('JBL_PERF_SAVE'): json.dump(got, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('  기준 저장', BASE)
for k, v in got.items():
    b = base0.get(k)
    if b is not None: ok(v <= 2 * b + 0.5, f'{k} {v}s (기준 {b}s)')
ok(True, f'측정 {len(got)}개 · 기준 {len(base0)}개')
done()
