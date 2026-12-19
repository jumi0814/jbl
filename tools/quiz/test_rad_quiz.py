"""땡시 사진 퀴즈 화면 시험(12-19): .venv/bin/python tools/quiz/test_rad_quiz.py <주소 — http://localhost:PORT/quiz/rad26.html 또는 실사이트> <스크린샷 폴더> → RESULT PASS(탭·단축키(한글 입력 상태 포함)·별표·복습·모의·기록·새로 고침 뒤 유지 · 1280·393)."""
import sys, asyncio, json
from playwright.async_api import async_playwright
U = sys.argv[1]; OUT = sys.argv[2]
R = []
def ck(name, ok, info=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info)
async def key(pg, code, key):   # 한글 입력 상태 흉내: key는 한글 자모, code는 글쇠 자리
    await pg.evaluate("([c,k])=>document.dispatchEvent(new KeyboardEvent('keydown',{code:c,key:k,bubbles:true,cancelable:true}))", [code, key])
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for vw in (1280, 393):
            ctx = await b.new_context(viewport={'width': vw, 'height': 860}); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            dl = []; pg.on('dialog', lambda d: dl.append(d.message))
            await pg.goto(U); await pg.wait_for_function('window.__rq'); await pg.wait_for_timeout(300)
            ck(f'{vw} 저장 켜짐', await pg.evaluate('__rq.storeOk()'))
            # 메뉴 탭 모두
            for t in ('solve', 'review', 'list', 'jb', 'log', 'home'):
                await pg.click(f'#nav [data-tab={t}]'); await pg.wait_for_timeout(150)
                v = await pg.evaluate('document.body.dataset.v'); ov = await pg.evaluate('document.documentElement.scrollWidth-innerWidth')
                ck(f'{vw} 탭 {t}', v == t and ov <= 0, f'ov={ov}')
                await pg.screenshot(path=f'{OUT}/t_{t}_{vw}.png')
            # 구역 카드 → 풀기
            await pg.click('#h-secs .sec'); await pg.wait_for_timeout(300)
            ck(f'{vw} 구역 풀기 시작', await pg.evaluate('document.body.dataset.v') == 'q' and await pg.evaluate('location.hash') == '#q')
            id0 = await pg.evaluate('__rq.cur().id')
            # 한글 입력 상태 단축키: Space → 정답, ㄴ(S) 별표, ㅋ(Z) 크게, Esc 닫기, 1 → 채점·다음
            await key(pg, 'Digit1', '1'); await pg.wait_for_timeout(100)
            ck(f'{vw} 정답 전 1 = 정답만 펼침', await pg.evaluate("document.body.classList.contains('rev')") and not await pg.evaluate(f"__rq.st().marks['{id0}']"))
            await key(pg, 'KeyS', 'ㄴ'); ck(f'{vw} 별표(한글 ㄴ)', await pg.evaluate(f"!!__rq.st().stars['{id0}']"))
            await key(pg, 'KeyZ', 'ㅋ'); await pg.wait_for_timeout(200); ck(f'{vw} 크게(한글 ㅋ)', await pg.evaluate("document.querySelector('#lb').classList.contains('on')"))
            await pg.screenshot(path=f'{OUT}/zoom_{vw}.png')
            await key(pg, 'Escape', 'Escape'); ck(f'{vw} 크게 닫힘·문제 그대로', not await pg.evaluate("document.querySelector('#lb').classList.contains('on')") and await pg.evaluate('document.body.dataset.v') == 'q')
            await key(pg, 'Digit3', '3'); await pg.wait_for_timeout(150)
            ck(f'{vw} 3 = ✕ 저장 + 다음', await pg.evaluate(f"__rq.st().marks['{id0}']") == 'x' and await pg.evaluate('__rq.run().pos') == 1)
            await pg.screenshot(path=f'{OUT}/q_{vw}.png')
            # 진짜 글쇠: Space 두 번(정답 → 다음), 2(애매)
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(100); rev = await pg.evaluate("document.body.classList.contains('rev')")
            await pg.screenshot(path=f'{OUT}/rev_{vw}.png')
            await pg.keyboard.press('Space'); await pg.wait_for_timeout(100)
            ck(f'{vw} Space 정답 → 다음', rev and await pg.evaluate('__rq.run().pos') == 2)
            # 단추를 누른 뒤 Space가 두 번 먹지 않는지
            await pg.click('#bshow'); await pg.wait_for_timeout(100); await pg.keyboard.press('Space'); await pg.wait_for_timeout(150)
            ck(f'{vw} 단추 뒤 Space 한 번만', await pg.evaluate('__rq.run().pos') == 3, str(await pg.evaluate('__rq.run().pos')))
            await pg.keyboard.press('Space'); await pg.keyboard.press('2'); await pg.wait_for_timeout(150)
            ck(f'{vw} 2 = △', await pg.evaluate("Object.values(__rq.st().marks).filter(x=>x==='m').length") == 1)
            # 새로 고침 → 이어 풀기(같은 자리) · 기록 유지
            pos = await pg.evaluate('__rq.run().pos'); await pg.reload(); await pg.wait_for_function('window.__rq'); await pg.wait_for_timeout(300)
            ck(f'{vw} 새로 고침 뒤 같은 문제', await pg.evaluate('document.body.dataset.v') == 'q' and await pg.evaluate('__rq.run().pos') == pos)
            ck(f'{vw} 새로 고침 뒤 기록 유지', await pg.evaluate("Object.keys(__rq.st().marks).length") == 2 and await pg.evaluate("Object.keys(__rq.st().stars).length") == 1)
            # 나가기 → 홈에 '하던 곳' + 현황
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
            ck(f'{vw} Esc 나가기 → 홈', await pg.evaluate('document.body.dataset.v') == 'home' and await pg.locator('#h-resume .resume').count() == 1)
            ck(f'{vw} 홈 현황 숫자', '2' in (await pg.inner_text('#h-big')) and '★1' in (await pg.inner_text('#tot')).replace(' ', ''), await pg.inner_text('#tot'))
            await pg.screenshot(path=f'{OUT}/home_{vw}.png', full_page=True)
            await pg.click('[data-go=resume]'); await pg.wait_for_timeout(200); ck(f'{vw} 이어서 풀기', await pg.evaluate('__rq.run().pos') == pos)
            await pg.go_back(); await pg.wait_for_timeout(200); ck(f'{vw} 브라우저 뒤로 = 홈', await pg.evaluate('document.body.dataset.v') == 'home')
            # 복습 탭: 별표 1 · ✕ 1 · 답 보이기 · 썸네일 → 그 문제
            await pg.click('#nav [data-tab=review]'); await pg.wait_for_timeout(200)
            ck(f'{vw} 복습 별표 1장', await pg.locator('#r-grid .th').count() == 1)
            await pg.screenshot(path=f'{OUT}/review_{vw}.png')
            await pg.click('#r-tabs [data-rv=x]'); await pg.wait_for_timeout(150); ck(f'{vw} 복습 ✕ 1장', await pg.locator('#r-grid .th').count() == 1)
            await pg.check('#r-show'); await pg.wait_for_timeout(100); ck(f'{vw} 답 보이기', await pg.locator('#r-grid .th .tx b').count() == 1)
            await pg.click('#r-grid .th .im'); await pg.wait_for_timeout(200); ck(f'{vw} 썸네일 → 문제', await pg.evaluate('__rq.cur().id') == id0)
            await pg.click('#q-exit'); await pg.wait_for_timeout(200); ck(f'{vw} 나가기 → 복습 탭', await pg.evaluate('document.body.dataset.v') == 'review')
            # 썸네일 별표 단추
            await pg.click('#r-grid .th .sb'); await pg.wait_for_timeout(100)
            # 목록 탭: 찾기
            await pg.click('#nav [data-tab=list]'); await pg.fill('#l-find', 'masseter'); await pg.wait_for_timeout(250)
            n = await pg.locator('#l-grid .th').count(); ck(f'{vw} 목록 찾기 masseter', 0 < n < 60, str(n))
            # 기출 탭 → 풀기
            await pg.click('#nav [data-tab=jb]'); await pg.wait_for_timeout(150); await pg.click('#jbtab button[data-grp]'); await pg.wait_for_timeout(200)
            ck(f'{vw} 기출 표 → 풀기', await pg.evaluate('document.body.dataset.v') == 'q'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
            ck(f'{vw} 나가기 → 기출 탭', await pg.evaluate('document.body.dataset.v') == 'jb')
            # 모의: 5문제 10초 → 답 적고 Enter → 채점 표 → ○✕ → 기록
            await pg.click('#nav [data-tab=solve]'); await pg.evaluate("__rq.st().mock.n=5"); await pg.click('#m-sec [data-ms="0"]'); await pg.evaluate("__rq.st().mock.n=5"); await pg.click('#m-start'); await pg.wait_for_timeout(300)
            ck(f'{vw} 모의 시작(물음 창 없음)', await pg.evaluate('!!(__rq.run()&&__rq.run().mock)') and not dl, str(dl))
            nm = await pg.evaluate('__rq.run().ids.length')
            for i in range(nm):
                await pg.fill('#mine', f'답{i}'); await pg.press('#mine', 'Enter'); await pg.wait_for_timeout(120)
            ck(f'{vw} 모의 끝 채점 표', await pg.locator('#mockend tr[data-k]').count() == nm)
            await pg.click('#mockend [data-mg=x] >> nth=0'); await pg.click('#mockend [data-mg=o] >> nth=1'); await pg.wait_for_timeout(100)
            await pg.screenshot(path=f'{OUT}/mockend_{vw}.png', full_page=True)
            await pg.click('#mhome'); await pg.wait_for_timeout(200); await pg.click('#nav [data-tab=log]'); await pg.wait_for_timeout(150)
            ck(f'{vw} 모의 기록 1줄(○1 ✕1)', await pg.locator('#g-hist tr').count() == 2 and '오답 1' in await pg.inner_text('#g-hist'), (await pg.inner_text('#g-hist'))[-60:])
            await pg.screenshot(path=f'{OUT}/log_{vw}.png', full_page=True)
            # 모의 중 나가기 = 화면 안 창(브라우저 창 아님)
            await pg.click('#nav [data-tab=home]'); await pg.click('[data-go=mock]'); await pg.wait_for_timeout(200); await pg.click('#q-exit'); await pg.wait_for_timeout(150)
            ck(f'{vw} 모의 나가기 창', await pg.evaluate("document.querySelector('#dlg').classList.contains('on')") and not dl)
            await pg.click('#dlg [data-dlg="1"]'); await pg.wait_for_timeout(200); ck(f'{vw} 그만두기 → 홈', await pg.evaluate('document.body.dataset.v') == 'home')
            ck(f'{vw} 콘솔 오류 0', not errs, str(errs[:3]))
            await ctx.close()
        await b.close()
    print('RESULT', 'PASS' if all(R) else 'FAIL', sum(R), '/', len(R))
asyncio.run(main())
