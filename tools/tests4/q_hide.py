"""12-11 강의 숨김(사용자 '강의목록에서 내가 각과목마다 특정 강의자료를 숨김처리' — 작년 강의 정리본을 목록에서 완전히 숨김) — 4Q 뿌리 허브 · 컴퓨터 1280 + 폰 393
① RAD에서 두 강의를 숨김(컴퓨터 = 과목 메뉴 '숨김 관리' · 폰 = 과목 홈 강의 절 '숨김 관리') → 메뉴 '강의 N'이 2 줄고 메뉴 목록·과목 홈 카드·강의 바로가기·
   JB 강의 거르기 칸·다음 강의 넘김·Ctrl K에서 빠짐
② 과목 예상문제 수·목록에서 그 강의 몫이 빠지고 JB 문제 수는 그대로
③ 새로고침 뒤 유지
④ '숨긴 강의 2 ▸'에서 다시 보이기 → 원래대로(수·목록)
⑤ 숨긴 강의 주소 직접 열기 → 화면 열림 + 안내 줄
⑥ 다른 과목에는 영향 없음
⑦ 숨긴 강의의 형광펜·채점·북마크 기록 키가 지워지지 않음 · 저장 키 lhide.<S>가 동기화·공부 기록 목록에
⑧ 콘솔 오류 0
폰 393은 ①④(+⑧). 과목은 RAD(없으면 강의·예상이 가장 많은 과목) · 숨길 강의는 HNA(25 'CT 정상 구조물' — 26 새 덱으로 바뀐 강의) + 예상이 있는 뒤쪽 강의 하나(예상 수가 줄어드는지 보려고 · HNA가 없으면 그런 강의 두 개)."""
import json, os
from qsite import *
from playwright.sync_api import sync_playwright
rel = build(); base = serve()
q = QS.current(); U = url(base, rel[q]); NS = QS.QS[q]['ident']['ns']
SHOT = os.path.join(ROOT, 'work', '_tmp', 'hide1211'); os.makedirs(SHOT, exist_ok=True)
READY = "window.__h&&__h.plStat&&__h.plStat().pend===0&&document.querySelector('.hkick,#stage')"
PICK = """()=>{const P=__h.PACKS;let S=P.RAD&&!__h.isStub(P.RAD)?'RAD':Object.keys(P).filter(s=>!__h.isStub(P[s])).sort((a,b)=>P[b].lect.length-P[a].lect.length)[0];
 const p=P[S],L=p.lect.filter(x=>x.k!=='WAIT');const wp=L.filter(x=>(x.pred||[]).length);let H=['HNA'].filter(k=>L.some(x=>x.k===k));const z=wp.filter(x=>!H.includes(x.k)).slice(-2+H.length).map(x=>x.k);H=H.concat(z).slice(0,2);
 const O=Object.keys(P).find(s=>s!==S&&!__h.isStub(P[s]));return {S,H,O,lect:L.map(x=>x.k),titles:Object.fromEntries(L.map(x=>[x.k,x.title]))};}"""
STATE = """(S)=>{const p=__h.PACKS[S],nav=document.querySelector('#nav'),sec=nav&&nav.querySelector('.nvsec.lhsec span'),q=s=>[...document.querySelectorAll(s)].map(e=>e.dataset.d);
 return {navN:sec?sec.textContent:'',navL:q('#nav .nvl[data-d]'),cards:q('#hlec .lcard[data-d]'),jump:q('.ljump .ljc[data-d]'),hlead:((document.querySelector('#hero [data-hgo=lec]')||{}).textContent||''),
  predN:__h.predN(p),navPred:((document.querySelector('#nav .nvd[data-d=_pred] .r')||{}).textContent||''),jbN:((document.querySelector('#nav .nvd[data-d=_jb] .r')||{}).textContent||''),
  fold:((document.querySelector('#nav details.lhfold summary')||{}).textContent||''),hfold:((document.querySelector('#hlec details.lhfold summary')||{}).textContent||''),ovf:document.documentElement.scrollWidth<=innerWidth+1};}"""
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for vw, mob in (({'width': 1280, 'height': 900}, False), ({'width': 393, 'height': 852}, True)):
        W = vw['width']; T = f'{W}px'
        ctx = br.new_context(viewport=vw, is_mobile=mob, has_touch=mob); ctx.route('https://api.github.com/**', lambda r: r.fulfill(status=401, body='{}'))
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None); pg.on('dialog', lambda d: d.dismiss())
        pg.goto(U); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(500)
        I = pg.evaluate(PICK); S, H, O = I['S'], I['H'], I['O']
        ok(len(H) == 2, f'{T} 과목 {S} · 숨길 강의 {H} · 다른 과목 {O}')
        # ⑦ 미리 기록을 심어 둠(숨긴 강의 몫)
        jb0 = pg.evaluate("([S,k])=>(__h.PACKS[S].lect.find(x=>x.k===k).jb||[])[0]||''", [S, H[0]])
        seed = {f'{NS}mk.{S}': json.dumps({'ok': {jb0: 1} if jb0 else {}, 'ng': {}, 'bm': {}}), f'{NS}lbm.{S}': json.dumps({H[0]: 1700000000000}), f'{NS}ann.{S}:{H[0]}:learn': json.dumps({f'{S}:{H[0]}:x': [{'t': 'h', 'x': 'seed', 'c': 'y'}]})}
        pg.evaluate("(o)=>{for(const k in o)localStorage.setItem(k,o[k]);}", seed)
        pg.goto(U + f'#/{S}/_home'); pg.reload(); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(900)
        if mob: pg.click('#navbtn'); pg.wait_for_timeout(400)
        A = pg.evaluate(STATE, S); oN = pg.evaluate("(O)=>__h.vlect(__h.PACKS[O]).length", O)
        if mob: pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        # ① 숨기기
        if not mob:
            pg.click(f'#nav [data-lhman="{S}"]'); pg.wait_for_timeout(300)
            ok(pg.evaluate("document.querySelectorAll('#nav .lhnvl .lhr').length") == len(I['lect']) and pg.evaluate("document.querySelectorAll('#hlec .lhman1 .lhr').length") == len(I['lect']), f'{T} ① 관리 상태 — 메뉴·과목 홈 모두 강의마다 토글 {len(I["lect"])}줄')
            for k in H: pg.click(f'#nav .lhnvl [data-lhide="{S}|{k}"]'); pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(SHOT, f'nav_manage_{W}.png'))
            pg.click(f'#nav [data-lhman="{S}"]'); pg.wait_for_timeout(300)
        else:
            pg.evaluate("document.querySelector('#hlec').scrollIntoView()"); pg.wait_for_timeout(200)
            pg.click(f'#hlec [data-lhman="{S}"]'); pg.wait_for_timeout(300)
            for k in H: pg.click(f'#hlec .lhman1 [data-lhide="{S}|{k}"]'); pg.wait_for_timeout(250)
            pg.click('#navbtn'); pg.wait_for_timeout(400)
            ok(pg.evaluate("document.querySelectorAll('#nav .lhnvl .lhr').length") == len(I['lect']), f'{T} ① 폰 메뉴도 관리 상태(같이)')
            pg.screenshot(path=os.path.join(SHOT, f'nav_manage_{W}.png'))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            pg.evaluate("document.querySelector('#hlec').scrollIntoView()"); pg.wait_for_timeout(200)
            pg.click(f'#hlec [data-lhman="{S}"]'); pg.wait_for_timeout(300)
        ok(pg.evaluate("(S)=>Object.keys(__h.lhGet(S)).sort().join(',')", S) == ','.join(sorted(H)), f'{T} ① 저장 lhide.{S} = {H}')
        if mob: pg.click('#navbtn'); pg.wait_for_timeout(400)
        B = pg.evaluate(STATE, S)
        if mob: pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        n0, n1 = int(''.join(c for c in A['navN'] if c.isdigit()) or 0), int(''.join(c for c in B['navN'] if c.isdigit()) or 0)
        ok(n1 == n0 - 2, f'{T} ① 메뉴 강의 수 {A["navN"]!r} → {B["navN"]!r}')
        ok(not set(H) & set(B['navL']) and len(B['navL']) == len(A['navL']) - 2, f'{T} ① 메뉴 강의 목록에서 빠짐 {len(A["navL"])}→{len(B["navL"])}')
        ok(not set(H) & set(B['cards']) and len(B['cards']) == len(A['cards']) - 2, f'{T} ① 과목 홈 강의 카드에서 빠짐 {len(A["cards"])}→{len(B["cards"])}')
        ok(not set(H) & set(B['jump']), f'{T} ① 강의 바로가기(공부 순서 아래)에서 빠짐')
        ok(B['hlead'] == f'강의 {pg.evaluate("(S)=>__h.PACKS[S].lect.length", S) - 2}', f'{T} ① 과목 머리 강의 수 {A["hlead"]!r} → {B["hlead"]!r}')
        ok('숨긴 강의 2' in B['fold'] and '숨긴 강의 2' in B['hfold'], f'{T} ① 목록 끝 접힌 줄 {B["fold"]!r} · {B["hfold"]!r}')
        ok(B['ovf'], f'{T} ① 가로 넘침 없음')
        if not mob:
            pg.evaluate("document.querySelector('#hlec details.lhfold').open=true;document.querySelector('#nav details.lhfold').open=true;document.querySelector('#hlec details.lhfold').scrollIntoView({block:'center'});const n=document.querySelector('#nav details.lhfold');n.scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
        else:
            pg.evaluate("document.querySelector('#hlec details.lhfold').open=true;document.querySelector('#hlec details.lhfold').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(SHOT, f'home_fold_{W}.png'))
        if not mob:
            # ② 예상·JB 수
            pexp = pg.evaluate("([S,H])=>__h.PACKS[S].preds.filter(x=>!x.x&&!x.fn&&!H.includes(x.k)).length", [S, H])
            ok(B['predN'] == pexp and int(B['navPred'] or 0) == pexp and A['predN'] > B['predN'], f'{T} ② 과목 예상 수 {A["predN"]} → {B["predN"]}(메뉴 {B["navPred"]})')
            ok(B['jbN'] == A['jbN'], f'{T} ② JB 문제 수 그대로 {A["jbN"]} = {B["jbN"]}')
            pg.goto(U + f'#/{S}/_pred'); pg.wait_for_timeout(1500)
            pc = pg.evaluate("document.querySelectorAll('#stage .pc').length"); hp = pg.evaluate("([S,H])=>{const P=__h.PACKS[S].preds;return [...document.querySelectorAll('#stage .pc[data-id]')].filter(e=>{const x=P.find(y=>(y.html||'').indexOf('data-id=\"'+e.dataset.id+'\"')>=0);return x&&H.includes(x.k);}).length;}", [S, H])
            ok(pc == pexp and hp == 0, f'{T} ② 과목 예상문제 목록 {pc}장(기대 {pexp}) · 숨긴 강의 몫 {hp}')
            opts = pg.evaluate("[...document.querySelectorAll('#plec option')].map(o=>o.value)")
            ok(not set(H) & set(opts), f'{T} ② 예상문제 강의 거르기 칸에서 빠짐')
            pg.goto(U + f'#/{S}/_jb'); pg.wait_for_timeout(1500)
            opts = pg.evaluate("[...document.querySelectorAll('#flec option')].map(o=>o.value)")
            ok(len(opts) > 1 and not set(H) & set(opts), f'{T} ① JB 강의 거르기 칸에서 빠짐 ({len(opts) - 1}개)')
            # 다음 강의 넘김: 숨긴 강의 바로 앞 강의 → 다음 = 숨기지 않은 강의
            L = pg.evaluate("(S)=>__h.PACKS[S].lect.map(x=>x.k)", S); i = L.index(H[0]); prev = next((L[j] for j in range(i - 1, -1, -1) if L[j] not in H and L[j] != 'WAIT'), None)
            if prev:
                pg.goto(U + f'#/{S}/{prev}/learn'); pg.wait_for_timeout(1500)
                nx = pg.evaluate("(()=>{const b=document.querySelector('#nextp [data-nx=next],.nextl [data-nx=next]');return b?b.dataset.d:''})()")
                ok(nx not in H, f'{T} ① 다음 강의 넘김이 숨긴 강의를 건너뜀 ({prev} → {nx or "과목 홈"})')
            ix = pg.evaluate("()=>__h.qjIndexL().filter(x=>x.k==='학습 정리본 강의').map(x=>x.t)")
            ok(not any(t.endswith(I['titles'][k]) for k in H for t in ix), f'{T} ① Ctrl K에서 빠짐')
            # ③ 새로고침
            pg.goto(U + f'#/{S}/_home'); pg.reload(); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(900)
            C = pg.evaluate(STATE, S)
            ok(C['navN'] == B['navN'] and C['cards'] == B['cards'] and C['predN'] == B['predN'], f'{T} ③ 새로고침 뒤 유지 {C["navN"]!r}')
            # ⑤ 숨긴 강의 주소 직접
            pg.goto(U + f'#/{S}/{H[0]}/learn'); pg.wait_for_timeout(1800)
            r = pg.evaluate("(()=>({h:location.hash,note:!!document.querySelector('#hero .lhnote'),n:document.querySelectorAll('#stage article.tc').length}))()")
            ok(r['note'] and r['n'] > 0 and H[0] in r['h'], f'{T} ⑤ 숨긴 강의 주소 → 화면 열림({r["n"]}장) + 안내 줄 {r["h"]}')
            # ⑥ 다른 과목
            ok(pg.evaluate("(O)=>__h.vlect(__h.PACKS[O]).length", O) == oN and pg.evaluate(f"localStorage.getItem('{NS}lhide.{O}')") is None, f'{T} ⑥ 다른 과목 {O} 그대로 ({oN})')
            # ⑦ 기록·저장 키
            kept = pg.evaluate("(ks)=>ks.every(k=>localStorage.getItem(k)!=null)", list(seed))
            ok(kept, f'{T} ⑦ 숨긴 강의 형광펜·채점·북마크 기록 그대로')
            ok(pg.evaluate(f"__h.synck('lhide.{S}')&&__h.studyk('lhide.{S}')"), f'{T} ⑦ lhide.{S} = 동기화·공부 기록 키')
            pg.goto(U + f'#/{S}/_home'); pg.wait_for_timeout(1200)
        # ④ 다시 보이기(컴퓨터 = 메뉴 접힌 줄 · 폰 = 과목 홈 접힌 줄)
        if not mob:
            pg.click('#nav details.lhfold summary'); pg.wait_for_timeout(250)
            for k in H: pg.click(f'#nav details.lhfold [data-lhide="{S}|{k}"]'); pg.wait_for_timeout(300)
        else:
            for k in H:
                pg.evaluate("(()=>{const d=document.querySelector('#hlec details.lhfold');if(d){d.open=true;d.scrollIntoView({block:'center'});}})()"); pg.wait_for_timeout(250)
                pg.click(f'#hlec details.lhfold [data-lhide="{S}|{k}"]'); pg.wait_for_timeout(350)
        if mob: pg.click('#navbtn'); pg.wait_for_timeout(400)
        D = pg.evaluate(STATE, S)
        if mob: pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        ok(D['navN'] == A['navN'] and D['navL'] == A['navL'] and D['cards'] == A['cards'] and D['predN'] == A['predN'] and D['hlead'] == A['hlead'], f'{T} ④ 다시 보이기 → 원래대로 {D["navN"]!r} 카드 {len(D["cards"])} 예상 {D["predN"]}')
        ok(not D['fold'] and not D['hfold'], f'{T} ④ 0개면 접힌 줄 없음')
        if not mob:
            kept = pg.evaluate("(ks)=>ks.every(k=>localStorage.getItem(k)!=null)", list(seed))
            ok(kept, f'{T} ⑦ 다시 보인 뒤에도 기록 그대로')
            # 모두 숨김 → '모두 숨김' + 되돌리기 줄
            pg.evaluate("(S)=>{const o={};__h.PACKS[S].lect.forEach(L=>{if(L.k!=='WAIT')o[L.k]=1;});localStorage.setItem(__h.NS+'lhide.'+S,JSON.stringify(o));}", S)
            pg.reload(); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(900)
            E = pg.evaluate(STATE, S)
            ok('모두 숨김' in E['navN'] and not E['navL'] and not E['cards'] and E['fold'] and E['hfold'], f'{T} ⑧ 모두 숨김 → {E["navN"]!r} + 되돌리기 줄 {E["fold"]!r}')
            pg.evaluate("(S)=>localStorage.removeItem(__h.NS+'lhide.'+S)", S)
        ok(not errs, f'{T} ⑧ 콘솔 오류 0 {errs[:3]}')
        ctx.close()
    br.close()
done()
