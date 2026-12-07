"""12-07 사용자 '빈칸빵의 테이프 열릴 때마다 카드의 상단부분이 밀리고 위치 조금씩 바뀌는 오류'
정리본 카드에 빈칸(테이프) 여러 개 → 하나씩 열 때 카드 머리(번호·제목·칩)의 자리·크기가 그대로인지(칩 '▣ n/m 열림' 숫자가 바뀌어도 제목이 좌우로 밀리지 않음) · 칩이 처음 생겨도 제목 자리 그대로.
  .venv/bin/python tools/tests4/q_tapeshift.py   (JBL_TAPE_URL = 다른 주소)"""
import sys, os, time, subprocess
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = []
def ok(c, m): print(('  OK  ' if c else '  FAIL') + ' ' + m); (None if c else F.append(m))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8832', '--bind', '127.0.0.1'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.2)
C = "document.querySelectorAll('#stage article.tc')[%d]"
FREE = "[...%s.querySelectorAll('.k')].filter(x=>!x.closest('[data-rk]')&&!x.querySelector('[data-rk]')&&!x.closest('.noann,button,summary')&&x.offsetParent)"
HEAD = "(i)=>{const c=document.querySelectorAll('#stage article.tc')[i],h=c.querySelector(':scope>.thead'),t=c.querySelector('.tt'),r=t.getBoundingClientRect();return [Math.round(r.left*2)/2,Math.round(r.width*2)/2,Math.round(r.height*2)/2,Math.round(h.getBoundingClientRect().height*2)/2]}"
try:
    with sync_playwright() as p:
        br = p.chromium.launch(); errs = []
        for vw in (1280, 1024):
            ctx = br.new_context(viewport={'width': vw, 'height': 900}); ctx.route('https://api.github.com/**', lambda r: r.fulfill(status=401, body='{}'))
            pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            pg.goto((os.environ.get('JBL_TAPE_URL') or 'http://127.0.0.1:8832/') + '#/HINS/BLAW/learn'); pg.wait_for_timeout(3500)
            idx = pg.evaluate("(()=>{const A=[...document.querySelectorAll('#stage article.tc')];return A.findIndex(a=>[...a.querySelectorAll('.k')].filter(x=>!x.closest('.noann,button,summary')).length>=10)})()")
            ok(idx >= 0, f'{vw}: 빨간 핵심어 10개↑ 카드 찾음 ({idx})')
            if idx < 0: continue
            pg.evaluate(f"{C % idx}.scrollIntoView({{block:'start'}})"); pg.wait_for_timeout(600)
            h0 = pg.evaluate(HEAD, idx)
            pg.click('#k-b'); pg.wait_for_timeout(300)
            for j in range(10):
                pg.evaluate(f"(()=>{{const k={FREE % (C % idx)}[0];k&&k.scrollIntoView({{block:'center'}})}})()"); pg.wait_for_timeout(250)
                xy = pg.evaluate(f"(()=>{{const k={FREE % (C % idx)}[0];if(!k)return null;const r=k.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}})()")
                if not xy: break
                pg.mouse.click(*xy); pg.wait_for_timeout(300)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
            n = pg.evaluate(f"{C % idx}.querySelectorAll('[data-rk=\"b\"]').length"); ok(n >= 6, f'{vw}: 빈칸 {n}개 만듦')
            pg.evaluate(f"{C % idx}.scrollIntoView({{block:'start'}})"); pg.wait_for_timeout(800)
            h1 = pg.evaluate(HEAD, idx); ok(h1[:3] == h0[:3], f'{vw}: 칩이 생겨도 제목 자리·폭·높이 그대로 {h0[:3]} → {h1[:3]}')
            moved = []
            for j in range(n):
                xy = pg.evaluate(f"(()=>{{const b=[...{C % idx}.querySelectorAll('[data-rk=\"b\"]:not(.show)')][0];if(!b)return null;const r=b.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight){{b.scrollIntoView({{block:'center'}});return 'scroll'}}return [r.left+Math.min(6,r.width/2),r.top+r.height/2]}})()")
                if xy == 'scroll': pg.wait_for_timeout(400); xy = pg.evaluate(f"(()=>{{const b=[...{C % idx}.querySelectorAll('[data-rk=\"b\"]:not(.show)')][0];const r=b.getBoundingClientRect();return [r.left+Math.min(6,r.width/2),r.top+r.height/2]}})()")
                if not xy: break
                a = pg.evaluate(HEAD, idx); pg.mouse.click(*xy); pg.wait_for_timeout(350); b = pg.evaluate(HEAD, idx)
                if a != b: moved.append((j, a, b))
            ok(not moved, f'{vw}: 테이프를 열 때마다 카드 머리(제목 자리·폭·높이·머리 높이) 그대로 — 바뀐 횟수 {len(moved)} {moved[:2]}')
            ctx.close()
        ok(not errs, f'화면 오류 {len(errs)} {errs[:2]}'); br.close()
finally:
    srv.terminate()
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
