"""12-13 메모장 붙여넣기·간격(사용자 "메모장의 간격이 이상해지고 복붙할 때 형식이 날라가는")
① 메모 안 복사 → 붙여넣기: 굵게·밑줄·글자 크기가 그대로 · 커서 자리 서식(굵게)이 붙인 글을 덮지 않음
② 다른 곳 HTML 붙여넣기: 굵게·형광 유지 · 색·px 크기·단추 글자 없음 · HTML 소스 줄바꿈이 빈 줄로 안 보임 · 빈 줄 이어서 한 줄까지 · 끝 줄바꿈 없음
③ 글자만 붙여넣기(\r\n · 빈 줄 여럿 · 끝 줄바꿈) 정리 ④ 새로고침 뒤 글·서식 그대로 ⑤ 콘솔 오류 0"""
import json
from qsite import *
from playwright.sync_api import sync_playwright
rel = build(); base = serve()
q = QS.current(); U = url(base, rel[q])
READY = "window.__h&&__h.plStat&&__h.plStat().pend===0&&document.querySelector('.hkick,#stage')"
PASTE = "([h,t])=>{const dt=new DataTransfer();if(t!=null)dt.setData('text/plain',t);if(h)dt.setData('text/html',h);document.querySelector('#memota').dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));}"
V = "()=>{const t=document.querySelector('#memota');return {v:t.value,h:t.innerHTML}}"
with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(viewport={'width': 1280, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)[:200]))
    pg.goto(U); pg.wait_for_function(READY, timeout=120000)
    S = pg.evaluate("()=>Object.keys(__h.PACKS).find(s=>(__h.PACKS[s].lect||[]).length)"); k = pg.evaluate("(S)=>__h.PACKS[S].lect[0].k", S)
    pg.goto(U + f'#/{S}/{k}/learn'); pg.wait_for_timeout(2500)
    pg.evaluate("()=>document.querySelector('#k-memo').click()"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{document.querySelector('#memota').innerHTML=''}"); ta = pg.locator('#memota'); ta.click()
    pg.keyboard.type('보통 '); pg.keyboard.press('Control+b'); pg.keyboard.type('굵게'); pg.keyboard.press('Control+b'); pg.keyboard.type(' ')
    pg.keyboard.press('Control+u'); pg.keyboard.type('밑줄'); pg.keyboard.press('Control+u'); pg.keyboard.press('Enter'); pg.keyboard.type('크게')
    pg.keyboard.press('Shift+Home'); pg.keyboard.press('Control+Equal'); pg.keyboard.press('End')
    pg.keyboard.press('Control+a'); pg.keyboard.press('Control+c'); pg.keyboard.press('Control+End'); pg.keyboard.press('Enter'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(300)
    r = pg.evaluate(V)
    ok(r['v'].count('보통 굵게 밑줄\n크게') == 2, f"① 메모 안 붙여넣기 글 {json.dumps(r['v'], ensure_ascii=False)}")
    ok(r['h'].count('굵게</') >= 2 and len([1 for x in ('<b>굵게', 'bold;">굵게') if x in r['h']]) >= 1 and r['h'].count('밑줄</') >= 2 and r['h'].count('medium') >= 2, '① 굵게·밑줄·크기 그대로(둘 다)')
    pg.evaluate("()=>{document.querySelector('#memota').innerHTML=''}"); ta.click(); pg.keyboard.press('Control+b')
    pg.evaluate(PASTE, ['<meta charset=utf-8>\n<div style="color:rgb(1,2,3);font-size:17px">\n  <p style="margin:20px">첫째\n  줄</p>\n<p></p><p><br></p><p></p>\n<p><strong>굵은</strong> <span style="background-color:rgb(255,200,80)">형광</span> <button>답 보기</button></p>\n<ul><li>항목</li></ul>\n</div>\n', None]); pg.wait_for_timeout(300)
    r = pg.evaluate(V)
    ok(r['v'] == '첫째 줄\n\n굵은 형광\n• 항목', f"② HTML 붙여넣기 글·간격 {json.dumps(r['v'], ensure_ascii=False)}")
    ok(('<b>굵은' in r['h'] or 'bold;">굵은' in r['h']) and 'FFEE8C' in r['h'].upper().replace('RGB(255, 238, 140)', 'FFEE8C') and 'rgb(1, 2, 3)' not in r['h'] and '17px' not in r['h'] and '답 보기' not in r['v'], '② 굵게·형광 유지 · 색·px·단추 글자 없음')
    ok('첫째' in r['h'] and 'bold' not in r['h'].split('첫째')[0][-80:], '② 커서 자리 굵게가 붙인 보통 글을 덮지 않음')
    pg.evaluate(PASTE, [None, '\r\nA\r\n\r\n\r\nB\n']); pg.wait_for_timeout(300); r = pg.evaluate(V)
    ok(r['v'].endswith('• 항목A\n\nB'), f"③ 글자만 붙여넣기 정리 {json.dumps(r['v'][-20:], ensure_ascii=False)}")
    pg.evaluate("()=>document.querySelector('#memota').blur()"); pg.wait_for_timeout(500); v0 = pg.evaluate(V)
    pg.reload(); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(1500); pg.evaluate("()=>document.querySelector('#k-memo').click()"); pg.wait_for_timeout(400)
    v1 = pg.evaluate(V)
    ok(v1['v'] == v0['v'] and ('FFEE8C' in v1['h'].upper() or 'rgb(255, 238, 140)' in v1['h']), '④ 새로고침 뒤 글·형광 그대로')
    pg.evaluate("()=>{document.querySelector('#memota').innerHTML='';document.querySelector('#memota').blur()}"); pg.wait_for_timeout(400)
    ok(not errs, f'⑤ 콘솔 오류 0 {errs[:3]}')
    br.close()
done()
