"""12-16 JB 답 세 단계(사용자 "요약 상태(해설 더 아닐 때)에도 기출 해설 함께 — jb답안·해설·요점·주변부 확장 / 해설 더 = + 정리본의 핵심과 암기 / 더더 = + 강의자료 대조" · 내용 불변·보이는 형식만)
① 답 보기(1단계) = JB 답 + JB 해설(.exw) + 🎯 요점 + 🧭 주변부 보임 · 📖 정리본·🔎 대조·다른 판본 숨김
② 해설 더 = + 📖 정리본(펼쳐져 🔑 핵심·⚡ 암기 보임) · 대조는 아직 숨김 · 단추 글 '해설 더더'
③ 해설 더더 = + 🔎 대조(펼침) · 단추 글 '해설 접기' ④ 한 번 더 = 1단계로 ⑤ 고른 단계를 기억(닫았다 열면 그 단계) · Space = 1 → 2 → 3 → 닫기
⑦ 가로 넘침·콘솔 오류 0 (1280 · 393)"""
from qsite import *
from playwright.sync_api import sync_playwright
rel = build(); base = serve()
q = QS.current(); U = url(base, rel[q])
READY = "window.__h&&__h.plStat&&__h.plStat().pend===0&&document.querySelector('.hkick,#stage')"
FIND = """()=>{for(const S of Object.keys(__h.PACKS)){const P=__h.PACKS[S];for(const L of (P.lect||[])){for(const id of (L.jb||[])){const h=P.cards[id]||'';if(h.includes('class="exw')&&!h.includes('jbans excore')&&h.includes('class="ab lk')&&h.includes('class="ab chk')&&h.includes('class="ab more"')&&h.includes('lmem'))return [S,L.k,id];}}}return null}"""
ST = """(id)=>{const c=document.querySelector('article.qc[data-id="'+id+'"]');const v=e=>!!e&&getComputedStyle(e).display!=='none'&&e.offsetHeight>0;const g=s=>[...c.querySelectorAll(s)].map(v);
 const lk=c.querySelector('.ans>details.ab.lk');return {lv:c.classList.contains('deep2')?3:c.classList.contains('deep')?2:c.classList.contains('open')?1:0,ans:g('.jbans .lines'),exw:g('.jbans .exw'),key:g('.ab.key1'),more:g('details.ab.more'),
  lk:v(lk),lkopen:!!(lk&&lk.open),lkey:g('.ans>details.ab.lk .lkey:not(.lmem)'),lmem:g('.ans>details.ab.lk .lmem'),chk:g('details.ab.chk'),chko:[...c.querySelectorAll('details.ab.chk')].map(d=>d.open),oth:g('.ans>details.oth'),
  btn:(c.querySelector('.acts:not(.acts2) [data-deep]')||{}).textContent||'',ov:document.documentElement.scrollWidth-innerWidth}}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    for vw in (1280, 393):
        ctx = br.new_context(viewport={'width': vw, 'height': 900}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)[:200]))
        pg.goto(U); pg.wait_for_function(READY, timeout=120000)
        pg.evaluate("()=>{for(const k of Object.keys(localStorage))if(/jbdeep$/.test(k))localStorage.removeItem(k)}")
        t = pg.evaluate(FIND)
        ok(bool(t), f'{vw}: 해설·정리본·대조가 모두 있는 JB 카드 찾음 {t}')
        if not t: continue
        S, k, cid = t
        pg.goto(U + f'#/{S}/{k}/jb'); pg.wait_for_timeout(2500)
        c = pg.locator(f'article.qc[data-id="{cid}"]').first; c.scroll_into_view_if_needed()
        tog = c.locator('.acts:not(.acts2) [data-tog]').first; deep = c.locator('.acts:not(.acts2) [data-deep]').first
        tog.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
        ok(r['lv'] == 1 and all(r['ans']) and r['exw'] and all(r['exw']) and all(r['key']) and r['more'] and all(r['more']), f"{vw} ① 1단계 = JB 답·해설·요점·주변부 보임 {r}")
        ok(not r['lk'] and not any(r['chk']) and not any(r['oth']), f"{vw} ① 1단계에서 정리본·대조·다른 판본 숨김 lk={r['lk']} chk={r['chk']} oth={r['oth']}")
        ok('해설 더' in r['btn'] and '정리본' in r['btn'], f"{vw} ① 단추 글 = 해설 더 · 정리본 핵심·암기 '{r['btn']}'")
        deep.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
        ok(r['lv'] == 2 and r['lk'] and r['lkopen'] and r['lkey'] and any(r['lkey']) and r['lmem'] and any(r['lmem']) and all(r['exw']) and all(r['more']), f"{vw} ② 2단계 = + 정리본 핵심·암기(펼침) {r}")
        ok(not any(r['chk']) and '더더' in r['btn'] and '대조' in r['btn'], f"{vw} ② 대조는 아직 숨김 · 단추 '해설 더더' {r['chk']} '{r['btn']}'")
        deep.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
        ok(r['lv'] == 3 and all(r['chk']) and all(r['chko']) and r['lk'] and all(r['more']) and '접기' in r['btn'], f"{vw} ③ 3단계 = + 강의자료 대조(펼침) · 단추 '해설 접기' {r['chk']} {r['chko']} '{r['btn']}'")
        tog.click(); pg.wait_for_timeout(300); tog.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
        ok(r['lv'] == 3, f"{vw} ⑤ 고른 단계 기억 — 닫았다 열면 3단계 {r['lv']}")
        deep.click(); pg.wait_for_timeout(500); r = pg.evaluate(ST, cid)
        ok(r['lv'] == 1 and not r['lk'] and not any(r['chk']), f"{vw} ④ 해설 접기 = 1단계로 {r['lv']}")
        tog.click(); pg.wait_for_timeout(300)
        lv = []
        for _ in range(4):
            pg.evaluate("(id)=>{document.activeElement&&document.activeElement.blur&&document.activeElement.blur()}", cid)
            pg.evaluate("(id)=>{const c=document.querySelector('article.qc[data-id=\"'+id+'\"]');__h.qStep(c)}", cid); pg.wait_for_timeout(300)
            lv.append(pg.evaluate(ST, cid)['lv'])
        ok(lv == [1, 2, 3, 0], f"{vw} ⑤ Space(qStep) = 1 → 2 → 3 → 닫기 {lv}")
        ok(r['ov'] <= 1, f"{vw} ⑦ 가로 넘침 {r['ov']}")
        pg.evaluate("()=>{for(const k of Object.keys(localStorage))if(/jbdeep$/.test(k))localStorage.removeItem(k)}")
        ok(not errs, f'{vw} ⑦ 콘솔 오류 0 {errs[:3]}')
        ctx.close()
    br.close()
done()
