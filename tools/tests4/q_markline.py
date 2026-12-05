"""12-05 사용자 '줄의 첫번째 어절 및 이전줄의 가장 마지막 어절이 둘다 하이라이트/빈칸빵 되어있을 때 다시 클릭하면 … 함께 해제되는 오류'
형광펜·빈칸: 앞 줄 마지막 어절과 다음 줄 첫 어절을 따로 표시 → 묶음(data-g) 2개 · 하나를 눌러 지우면 다른 하나는 남음 · 새로고침 뒤에도 그대로.
같은 줄에서 이어 칠한 것(겹침)은 예전처럼 한 묶음(10-07).
  .venv/bin/python tools/tests4/q_markline.py"""
import sys, os, time, subprocess
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = []
def ok(c, m): print(('  OK  ' if c else '  FAIL') + ' ' + m); (None if c else F.append(m))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8831', '--bind', '127.0.0.1'], cwd=os.path.join(ROOT, 'docs'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.2)
WORDS = r"""(()=>{   /* 한 표시 단위 안에서 '앞 줄 마지막 어절'과 '다음 줄 첫 어절' — 둘 다 한글 2자↑(사이에 글자 없이 맞닿는 자리) */
 for(const U of document.querySelectorAll('#stage article.qc .qtext')){const B=U.closest('[data-aid]');if(!B)continue;const L=[...U.querySelectorAll('.ln')];
  for(let i=0;i+1<L.length;i++){const m1=/([가-힣]{2,})\s*$/.exec(L[i].textContent),m2=/^\s*([가-힣]+)/.exec(L[i+1].textContent);if(!m1||!m2)continue;
   return {aid:B.dataset.aid,qi:[...document.querySelectorAll('#stage article.qc .qtext')].indexOf(U),i,w1:m1[1],w2:m2[1],o1:[m1.index,m1.index+m1[1].length],o2:[m2[0].length-m2[1].length,m2[0].length]};}}
 return null;})()"""
POS = r"""(a)=>{const U=document.querySelectorAll('#stage article.qc .qtext')[a[0]],el=U.querySelectorAll('.ln')[a[1]];const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n,acc=0;const r=document.createRange();let st=false;
 while(n=w.nextNode()){const L=n.nodeValue.length;if(!st&&a[2]<acc+L){r.setStart(n,a[2]-acc);st=true;}if(st&&a[3]<=acc+L){r.setEnd(n,a[3]-acc);break;}acc+=L;}
 el.scrollIntoView({block:'center'});const q=r.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2];}"""
GROUPS = "(k)=>{const B=document.querySelector('[data-aid=\"'+k[0]+'\"]');const g={};B.querySelectorAll('[data-rk=\"'+k[1]+'\"]:not([data-auto])').forEach(e=>{(g[e.getAttribute('data-g')]=g[e.getAttribute('data-g')]||[]).push(e.textContent)});return Object.values(g).map(x=>x.join(''))}"
try:
    with sync_playwright() as p:
        br = p.chromium.launch(); ctx = br.new_context(viewport={'width': 1200, 'height': 900}); errs = []
        ctx.route('https://api.github.com/**', lambda r: r.fulfill(status=401, body='{}'))
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        sid = os.environ.get('JBL_MARK_SID', 'HINS'); key = os.environ.get('JBL_MARK_KEY', 'BLAW')
        pg.goto((os.environ.get('JBL_MARK_URL') or 'http://127.0.0.1:8831/') + f'#/{sid}/{key}/jb'); pg.wait_for_timeout(3500)
        for kind, btn in (('h', '#k-h'), ('b', '#k-b')):
            w = pg.evaluate(WORDS); ok(bool(w), f'[{kind}] 맞닿는 두 줄 찾음: {w and (w["w1"], w["w2"])}')
            if not w: continue
            P1 = lambda: pg.evaluate(POS, [w['qi'], w['i']] + w['o1']); P2 = lambda: pg.evaluate(POS, [w['qi'], w['i'] + 1] + w['o2'])
            def tap(f): x = f(); pg.wait_for_timeout(250); x = f(); pg.mouse.click(*x); pg.wait_for_timeout(450)
            pg.click(btn); pg.wait_for_timeout(300); tap(P1); tap(P2)
            g0 = pg.evaluate(GROUPS, [w['aid'], kind]); ok(g0 == [w['w1'], w['w2']], f'[{kind}] 앞 줄 끝 어절·다음 줄 첫 어절 = 묶음 2개(따로): {g0}')
            tap(P2)   # 둘째 것만 눌러 지움
            g = pg.evaluate(GROUPS, [w['aid'], kind]); ok(g == [w['w1']], f'[{kind}] 하나를 눌러 지워도 다른 하나는 남음: {g}')
            tap(P2)   # 다시 표시 → 새로고침 뒤에도 따로
            pg.keyboard.press('Escape'); pg.wait_for_timeout(900); pg.reload(); pg.wait_for_timeout(3500)
            g = pg.evaluate(GROUPS, [w['aid'], kind]); ok(g == [w['w1'], w['w2']], f'[{kind}] 새로고침 뒤에도 묶음 2개: {g}')
            pg.click(btn); pg.wait_for_timeout(300); tap(P1)   # 첫째 것만 지움 → 둘째가 남음
            g = pg.evaluate(GROUPS, [w['aid'], kind]); ok(g == [w['w2']], f'[{kind}] 첫째만 지워도 둘째는 남음: {g}')
            tap(P2); g = pg.evaluate(GROUPS, [w['aid'], kind]); ok(g == [], f'[{kind}] 정리(둘 다 지움): {g}')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        ok(not errs, f'화면 오류 {len(errs)} {errs[:2]}'); br.close()
finally:
    srv.terminate()
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
