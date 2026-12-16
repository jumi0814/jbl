"""12-15 해설 디벨롭(사용자 "해설 펼치기 했을때 주변부 확장까지 함께 … 해설 더를 안 클릭해도 요점 파트와 마찬가지로 항상")
① JB 카드 답 보기(1단계) = 🎯 요점 + 🧭 주변부 확장이 보이고 펼쳐져 있음 · 🔎 대조는 숨김 ② 해설 더(12-16부터 해설 더더) = 대조 보임 · 주변부 그대로
③ 주변부를 접으면 그 카드에선 접힌 채(답을 닫았다 열어도) ④ 변형 대비 소절이 맨 위 · 묻는 꼴(.vq)이 있으면 굵게 · 줄 머리 '변형 대비:'(.vdup)는 숨김
⑤ 예상 카드 답 보기 = 핵심 정리·변형 대비(.pkx)가 보임(붙은 과목이 있을 때) ⑥ 가로 넘침·콘솔 오류 0 (1280 · 393)"""
import json
from qsite import *
from playwright.sync_api import sync_playwright
rel = build(); base = serve()
q = QS.current(); U = url(base, rel[q])
READY = "window.__h&&__h.plStat&&__h.plStat().pend===0&&document.querySelector('.hkick,#stage')"
FINDJB = """()=>{for(const S of Object.keys(__h.PACKS)){const P=__h.PACKS[S];for(const L of (P.lect||[])){for(const id of (L.jb||[])){const h=P.cards[id]||'';if(h.includes('class="ab more"')&&h.includes('class="ab chk'))return [S,L.k,id,h.includes('class="vq"')];}}}return null}"""
FINDVQ = """()=>{for(const S of Object.keys(__h.PACKS)){const P=__h.PACKS[S];for(const L of (P.lect||[])){for(const id of (L.jb||[])){const h=P.cards[id]||'';if(h.includes('class="vq"')&&h.includes('class="ab chk'))return [S,L.k,id,true];}}}return null}"""
FINDPR = """()=>{for(const S of Object.keys(__h.PACKS)){const P=__h.PACKS[S];for(const x of (P.preds||[])){if(!x.x&&!x.fn&&x.html.includes('pkx'))return [S,x.k,x.aid];}}return null}"""
ST = """(id)=>{const c=document.querySelector('article.qc[data-id="'+id+'"]');const g=(s)=>[...c.querySelectorAll(s)].map(e=>[getComputedStyle(e).display!=='none'&&e.offsetHeight>0,e.open===true]);
 return {open:c.classList.contains('open'),deep:c.classList.contains('deep'),key:g('.ab.key1'),more:g('details.ab.more'),chk:g('details.ab.chk'),first:(c.querySelector('details.ab.more .amg')||{}).className||'',
  vdup:[...c.querySelectorAll('.amg-v .vdup')].every(e=>getComputedStyle(e).display==='none'),vqw:[...c.querySelectorAll('.amg-v .vq')].map(e=>+getComputedStyle(e).fontWeight)[0]||0,ov:document.documentElement.scrollWidth-innerWidth}}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    for vw in (1280, 393):
        ctx = br.new_context(viewport={'width': vw, 'height': 900}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)[:200]))
        pg.goto(U); pg.wait_for_function(READY, timeout=120000)
        pg.evaluate("()=>{for(const k of Object.keys(localStorage))if(/jbdeep$/.test(k))localStorage.removeItem(k)}")
        t = pg.evaluate(FINDVQ) or pg.evaluate(FINDJB)
        ok(bool(t), f'{vw}: 주변부·대조가 있는 JB 카드 찾음 {t}')
        if t:
            S, k, cid, hasvq = t
            pg.goto(U + f'#/{S}/{k}/jb'); pg.wait_for_timeout(2500)
            c = pg.locator(f'article.qc[data-id="{cid}"]').first; c.scroll_into_view_if_needed()
            c.locator('.acts:not(.acts2) [data-tog]').first.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
            ok(r['open'] and not r['deep'] and r['more'] and all(a and b for a, b in r['more']), f"{vw} ① 답 보기(1단계)에 주변부 확장이 보이고 펼쳐짐 {r['more']}")
            ok(all(not a for a, b in r['chk']), f"{vw} ① 1단계에서 대조는 숨김 {r['chk']}")
            ok((not r['key']) or all(a for a, b in r['key']), f"{vw} ① 요점 보임 {r['key']}")
            ok(r['ov'] <= 1, f"{vw} ⑥ 가로 넘침 {r['ov']}")
            if hasvq: ok('amg-v' in r['first'] and r['vdup'] and r['vqw'] >= 600, f"{vw} ④ 변형 대비 맨 위·묻는 꼴 굵게·줄 머리 숨김 {r['first']} {r['vdup']} {r['vqw']}")
            for _ in range(2):   # 12-16 세 단계 — 대조는 3단계(해설 더더)
                c.locator('[data-deep]').first.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
                if all(a for a, b in r['chk']): break
            ok(r['deep'] and all(a for a, b in r['chk']) and all(a and b for a, b in r['more']), f"{vw} ② 해설 더(더) = 대조 보임 · 주변부 그대로 {r['chk']} {r['more']}")
            c.locator('[data-deep]').first.click(); pg.wait_for_timeout(300)
            c.locator('details.ab.more > summary').first.click(); pg.wait_for_timeout(300)
            c.locator('.acts:not(.acts2) [data-tog]').first.click(); pg.wait_for_timeout(300); c.locator('.acts:not(.acts2) [data-tog]').first.click(); pg.wait_for_timeout(400); r = pg.evaluate(ST, cid)
            ok(r['open'] and r['more'] and not r['more'][0][1], f"{vw} ③ 접은 주변부는 다시 열어도 접힌 채 {r['more']}")
        t = pg.evaluate(FINDPR)
        if t:
            S, k, a = t
            pg.goto(U + f'#/{S}/{k}/pred'); pg.wait_for_timeout(2500)
            c = pg.locator(f'article.pc[data-aid="{a}"]').first; c.scroll_into_view_if_needed(); c.locator('.acts [data-tog]').first.click(); pg.wait_for_timeout(500)
            r = c.evaluate("c=>({pkx:[...c.querySelectorAll('.pkx')].map(e=>getComputedStyle(e).display!=='none'&&e.offsetHeight>0),ov:document.documentElement.scrollWidth-innerWidth})")
            ok(r['pkx'] and all(r['pkx']) and r['ov'] <= 1, f"{vw} ⑤ 예상 카드 핵심 정리·변형 대비 보임 {r}")
        else: print(f'  (예상 카드 해설이 붙은 과목 없음 — ⑤ 건너뜀 {vw})')
        ok(not errs, f'{vw} ⑥ 콘솔 오류 0 {errs[:3]}')
        ctx.close()
    br.close()
done()
