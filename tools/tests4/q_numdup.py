"""12-10 넘버링 — 불러오기 창 거르기 기억 + 겹침(충돌) 검토 회귀(실제 화면 · docs 허브 · 4Q 과목 CONS4의 진짜 JB 카드)
 ① 기존 문제 불러오기 거르기 기억: 닫고 열기 · 새로고침 · 창 안에서 과목 오가기 · 강의를 지정해 열면 그 강의가 이김(새 기억) · 펼친 답안 · '거르기 초기화'
    (넘버링 자료 창의 기억 = tools/tests4/q_numlib.py ④)
 ② 같은 출처 = 이미 넣음(고를 수 없음)
 ③ 문제 글 같고 답이 다른 쌍 = 자동 합침 안 됨 — 따로 넣고 겹침 검토함(사이드바 '겹침 검토 n')
 ④ 넣기 전 나란히 보기 '따로 넣기(둘 다)' → 두 문제 · 다시 묻지 않음
 ⑤ 검토함 '같은 문제 — 합치기' → 출처·연도 합쳐짐 · 다른 쪽은 뺀 문제 · 되돌리기
 ⑥ '다른 문제임' 기억 — 새로고침 · 겹침 찾기 · 백업 복원(합치기) · 기기 동기화 합치기(mergeData) 뒤에도
 ⑦ 일괄 추가 요약 = 실제 수(새로 + 이음 + 확인 필요 = 고른 수)
 ⑧ 콘솔 오류 0 ⑨ 폰 393 가로 넘침 0 — 스크린샷 work/_tmp/num1210/"""
import os, sys, json, asyncio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); os.environ.setdefault('JBL_HTTP', '1')
import jblpaths as J
from playwright.async_api import async_playwright
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
SJ = 'CONS4'; SHOT = os.path.join(ROOT, 'work', '_tmp', 'num1210'); os.makedirs(SHOT, exist_ok=True)
OV = '#numv .nm-ov'

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1280, 'height': 900}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        async def boot():
            await pg.wait_for_selector('#numv .nm-side', timeout=60000); await pg.wait_for_function("window.JBLNUM&&window.__h&&__h.PACKS&&__h.PACKS['%s']" % SJ, timeout=60000); await pg.wait_for_timeout(1200)
        await pg.goto(J.HUB_URL + '#/_num/' + SJ); await boot()
        NS = await pg.evaluate("Object.keys(localStorage).map(k=>k.replace(/num\\.cfg$|time$|[^.]*$/,'')).find(k=>/\\.$/.test(k))||''")
        NS = await pg.evaluate("(()=>{for(const k of Object.keys(localStorage)){const i=k.indexOf('num.');if(i>0)return k.slice(0,i);}return ''})()") or NS
        # 시험 후보: 서술형 JB 문제 중 문제 글 30자↑ · 답 40자↑ · 그림 없음 — 강의 둘
        C = await pg.evaluate("""sj=>{const L=window.JBLNUM._jbList(sj).filter(x=>x.t==='jb'&&!x.ph&&x.key.length>=30&&!/<img/i.test(x.q)&&(x.ty==='num'||x.ty==='essay')&&x.a.replace(/<[^>]+>/g,' ').replace(/(?:2026\\s*)?참고:[\\s\\S]*/,'').replace(/\\s/g,'').length>=40);
          const by={};L.forEach(x=>{(by[x.lec]=by[x.lec]||[]).push(x);});const ks=Object.keys(by).filter(k=>by[k].length>=1).sort((a,b)=>by[b].length-by[a].length);
          const m=x=>({id:x.id,cid:x.cid,lec:x.lec,q:x.q,a:x.a,yrs:x.yrs,t:x.q.replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ').trim()});const A=by[ks[0]].concat(...ks.slice(2).map(k=>by[k])).slice(0,6);return {A:A.map(m),B:by[ks[1]].slice(0,2).map(m),lecA:ks[0],lecB:ks[1]};}""", SJ)
        A, B = C['A'], C['B']; ok(len(A) >= 6 and len(B) >= 1, f"시험 후보 JB {len(A)}+{len(B)} (강의 {C['lecA']}·{C['lecB']})")
        x1, x2, x3, x4, x5, x6 = A[:6]
        srch = lambda x: x['t'][3:30]   # 그 문제만 걸리는 검색어
        async def imp_open():
            if await pg.evaluate("innerWidth<=860"): await pg.evaluate("window.JBLNUM._imp()")   # 폰 = 사이드바가 서랍
            else: await pg.click('#numv .nm-si[data-act=imp]')
            await pg.wait_for_selector(OV + ' [data-ilist]', timeout=15000); await pg.wait_for_timeout(400)
        async def clr():
            await pg.evaluate(f"(()=>{{const b=document.querySelector('{OV} [data-if=clr]');if(b&&!b.disabled)b.click()}})()"); await pg.wait_for_timeout(300)
        async def close():   # 창 닫기 단추(✕ 닫기) — 위에 열린 창부터
            await pg.evaluate("(()=>{const o=[...document.querySelectorAll('#numv .nm-ov')].pop();if(o){const x=o.querySelector('[data-x]');if(x)x.click();else o.remove();}})()"); await pg.wait_for_timeout(300)
        val = lambda k: pg.evaluate(f"(document.querySelector('{OV} [data-if={k}]')||{{}}).value")
        # ---- ① 거르기 기억
        await imp_open()
        await pg.select_option(OV + ' [data-if=lec]', C['lecA']); await pg.select_option(OV + ' [data-if=src]', 'jb'); await pg.select_option(OV + ' [data-if=ty]', ''); await pg.wait_for_timeout(300)
        await pg.click(OV + ' [data-ix] .nm-ivb[data-iview]'); await pg.wait_for_timeout(200)
        await close(); await imp_open()
        v = [await val('lec'), await val('src'), await val('ty')]
        op = await pg.evaluate(f"document.querySelectorAll('{OV} [data-ians]').length")
        ok(v == [C['lecA'], 'jb', ''] and op == 1, f"① 닫고 다시 열면 강의·출처·유형 그대로 + 펼친 답안 {v} {op}")
        await pg.screenshot(path=os.path.join(SHOT, 'imp_memory_1280.png'))
        await close(); await pg.reload(); await boot(); await imp_open()
        v = [await val('lec'), await val('src'), await val('ty')]; ok(v == [C['lecA'], 'jb', ''], f"① 새로고침 뒤에도 그대로 {v}")
        other = await pg.evaluate(f"[...document.querySelectorAll('{OV} [data-if=sj] option')].map(o=>o.value).find(v=>v!=='{SJ}'&&__h.PACKS[v])")
        await pg.select_option(OV + ' [data-if=sj]', other); await pg.wait_for_timeout(600)
        lo = await pg.evaluate(f"[...document.querySelectorAll('{OV} [data-if=lec] option')].map(o=>o.value).filter(Boolean)[0]")
        v0 = await val('lec'); await pg.select_option(OV + ' [data-if=lec]', lo); await pg.wait_for_timeout(300)
        await pg.select_option(OV + ' [data-if=sj]', SJ); await pg.wait_for_timeout(600); v1 = await val('lec')
        await pg.select_option(OV + ' [data-if=sj]', other); await pg.wait_for_timeout(600); v2 = await val('lec')
        ok(v0 == '' and v1 == C['lecA'] and v2 == lo, f"① 과목마다 따로 기억 — {other} 처음 '' → {SJ} 돌아오면 {v1} → {other} 다시 {v2}")
        await pg.select_option(OV + ' [data-if=sj]', SJ); await pg.wait_for_timeout(500); await close()
        await pg.evaluate(f"window.JBLNUM._imp({{lec:'{C['lecB']}'}})"); await pg.wait_for_selector(OV + ' [data-ilist]'); await pg.wait_for_timeout(400)
        v3 = await val('lec'); await close(); await imp_open(); v4 = await val('lec')
        ok(v3 == C['lecB'] and v4 == C['lecB'], f"① 강의를 지정해 열면 그 강의가 이김 → 새 기억 {v3} {v4}")
        dis0 = await pg.evaluate(f"document.querySelector('{OV} [data-if=clr]').disabled")
        await pg.click(OV + ' [data-if=clr]'); await pg.wait_for_timeout(300)
        v = [await val('lec'), await val('src'), await val('ty'), await pg.evaluate(f"document.querySelector('{OV} [data-if=clr]').disabled")]
        ok(not dis0 and v == ['', '', 'ess', True], f"① '거르기 초기화' = 처음대로(단추 꺼짐) {v}")
        await close()
        # ---- 시험 문제 심기: u:t2 = x2와 문제 글 같고 답 다름 · u:t3 = x3과 글·답 같음 · u:t5 = x5와 글 같고 답 다름 · u:t4 = x4와 글·답 같음
        await pg.evaluate("""([NS,SJ,R])=>{const t=Date.now()-60000;R.forEach(([id,q,a],i)=>localStorage.setItem(NS+'num.i.'+SJ+'.'+id,JSON.stringify({id,k:'user',lec:'',q,a,st:'<p>내 스토리 '+i+'</p>',note:'',tags:[],yrs:[],src:[{t:'user',s:SJ,lab:'직접'}],o:900+i,c:t+i,u:t+i})));}""",
            [NS, SJ, [['u:t2', x2['q'], '<p>전혀 다른 답이에요: 가나다라마바사 아자차카타파하 일이삼사오육칠팔구십 abcdefghijklmnopqrstuvwxyz</p>'], ['u:t3', x3['q'], x3['a']], ['u:t4', x4['q'], x4['a']], ['u:t5', x5['q'], '<p>엉뚱한 답: 하나둘셋넷다섯여섯일곱여덟아홉열 zyxwvutsrqponmlkjihgfedcba 0123456789</p>']]])
        await pg.reload(); await boot()
        async def imp_find(x):
            await imp_open(); await clr(); await pg.select_option(OV + ' [data-if=ty]', ''); await pg.fill(OV + ' [data-if=q]', srch(x)); await pg.wait_for_timeout(600)
            return f'{OV} [data-ix="{x["id"]}"]'
        # ---- ② 같은 출처 = 이미 넣음
        r1 = await imp_find(x1); await pg.click(r1 + ' [data-iadd]'); await pg.wait_for_selector(OV + ' [data-cf2=ok]'); await pg.click(OV + ' [data-cf2=ok]'); await pg.wait_for_timeout(800)
        await close(); r1 = await imp_find(x1)
        t = await pg.evaluate(f"(()=>{{const r=document.querySelector('{r1}');return r?[r.innerText.replace(/\\s+/g,' '),r.querySelector('[data-ick]').disabled]:null}})()")
        ok(t and '이미 넣음' in t[0] and t[1], f"② 같은 출처 = 이미 넣음 · 고를 수 없음 {t and t[0][-60:]}")
        await close()
        # ---- ③ 글 같고 답 다른 쌍 — 자동 합침 안 됨
        r2 = await imp_find(x2)
        t = await pg.evaluate(f"(document.querySelector('{r2} [data-iov]')||{{innerText:''}}).innerText")
        ok('글 같음 · 답 다름' in t, f"③ 겹침 칩 = '글 같음 · 답 다름' {t!r}")
        await pg.click(r2 + ' [data-iov]'); await pg.wait_for_timeout(300)
        pv = await pg.evaluate(f"(()=>{{const p=document.querySelector('{OV} [data-iovp]');return p?[p.querySelectorAll('.nm-col').length,[...p.querySelectorAll('[data-ova]')].map(b=>b.innerText)]:null}})()")
        ok(pv and pv[0] == 2 and {'그대로 두기', '따로 넣기(둘 다)', '출처만 잇기', '내 문제로 가기'} <= set(pv[1]), f"③ 나란히 보기 = 두 칸 + 동작 {pv}")
        await pg.screenshot(path=os.path.join(SHOT, 'imp_overlap_1280.png'))
        await pg.click(r2 + ' [data-iadd]'); await pg.wait_for_selector(OV + ' [data-cf2=ok]'); cb = await pg.evaluate(f"document.querySelector('{OV} .nm-ov .bd').innerText")
        await pg.click(OV + ' [data-cf2=ok]'); await pg.wait_for_timeout(900)
        S2 = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return {{u:g('u:t2'),j:g('jb:{x2['id']}'),x:JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}')}}}})()""")
        dpk = '|'.join(sorted(['u:t2', 'jb:' + x2['id']]))
        ok('겹침(따로 넣고 확인) 1' in cb and S2['j'] and not any(s['t'] == 'jb' for s in S2['u']['src']) and (S2['x'].get('dp') or {}).get(dpk, {}).get('k') == 'ask', f"③ 따로 넣음(내 문제 그대로) · 검토함 기록 ask {(S2['x'].get('dp') or {}).get(dpk)}")
        await close()
        sb = await pg.evaluate("(document.querySelector('#numv .nm-si[data-act=ovl]')||{innerText:''}).innerText.replace(/\\s+/g,' ')")
        ok('겹침 검토' in sb and '1' in sb, f"③ 사이드바 '겹침 검토 n' {sb!r}")
        # ---- ⑤ 합치기 + 되돌리기
        await pg.click('#numv .nm-si[data-act=ovl]'); await pg.wait_for_selector(OV + ' [data-ovk]'); await pg.click(f'{OV} [data-ovk="{dpk}"] [data-ovv]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(SHOT, 'review_1280.png'))
        await pg.click(f'{OV} [data-ovk="{dpk}"] [data-ova=merge]'); await pg.wait_for_timeout(200)
        await pg.screenshot(path=os.path.join(SHOT, 'review_merge_1280.png'))
        await pg.click(f'{OV} [data-ovk="{dpk}"] [data-ova=mergego]'); await pg.wait_for_timeout(800)
        M = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return [g('u:t2'),g('jb:{x2['id']}')]}})()""")
        ok(any(s['t'] == 'jb' and s['id'] == x2['id'] for s in M[0]['src']) and set(x2['yrs']) <= set(M[0]['yrs']) and M[1].get('del') and '내 스토리' in M[0]['st'], f"⑤ 합치기 = 먼저 있던 문제에 출처·연도 합침 · 스토리 그대로 · 다른 쪽은 뺀 문제 {M[0]['yrs']}")
        await pg.wait_for_function("(document.querySelector('#toast')||{innerText:''}).innerText.indexOf('합쳤어요')>=0", timeout=15000)
        tb = await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#toast .tact')].find(b=>b.innerText.trim()==='되돌리기');const t=document.querySelector('#toast').innerText;if(b)b.click();return t})()"); await pg.wait_for_timeout(1500)
        M2 = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return [g('u:t2'),g('jb:{x2['id']}')]}})()""")
        ok('되돌리기' in tb and not any(s['t'] == 'jb' for s in M2[0]['src']) and not M2[1].get('del'), f"⑤ 되돌리기 = 합치기 전 그대로 {tb[:50]!r}")
        # ---- ⑥ '다른 문제임' 기억
        if await pg.evaluate("!!document.querySelector('#numv .nm-ov')"): await close()
        await pg.wait_for_selector('#numv .nm-si[data-act=ovl]', timeout=10000); await pg.click('#numv .nm-si[data-act=ovl]'); await pg.wait_for_selector(OV + ' [data-ovk]'); await pg.click(f'{OV} [data-ovk="{dpk}"] [data-ovv]'); await pg.wait_for_timeout(200)
        await pg.click(f'{OV} [data-ovk="{dpk}"] [data-ova=diff]'); await pg.wait_for_timeout(400); await close()
        await pg.reload(); await boot()
        sb = await pg.evaluate("!!document.querySelector('#numv .nm-si[data-act=ovl]')")
        await pg.evaluate("window.JBLNUM._ovBox()"); await pg.wait_for_selector(OV + ' [data-ovb=scan]'); await pg.click(OV + ' [data-ovb=scan]'); await pg.wait_for_timeout(800)
        dp = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}').dp||{{}})")
        ok(not sb and dp.get(dpk, {}).get('k') == 'diff', f"⑥ 새로고침 뒤 '다른 문제임' 그대로 · 사이드바 겹침 0 · 겹침 찾기로도 다시 안 뜸 {dp.get(dpk)}")
        await close()
        await pg.evaluate(f"""(()=>{{const k='{NS}num.x.{SJ}';__h.mergeData({{[k]:JSON.stringify({{v:1,ul:[],lt:{{}},u:1,dp:{{'{dpk}':{{k:'ask',t:1}},'a:1|b:2':{{k:'diff',t:5}}}}}})}});}})()""")
        d3 = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}').dp||{{}})")
        ok(d3.get(dpk, {}).get('k') == 'diff' and d3.get('a:1|b:2', {}).get('k') == 'diff', f"⑥ 기기 동기화 합치기(mergeData) = 쌍마다 더 최근(다른 기기의 옛 'ask'가 덮지 않음) + 다른 기기 결정 더함 {d3.get(dpk)}")
        bk = await pg.evaluate("JSON.stringify(__h.bakFile().data)")
        await pg.evaluate(f"""(()=>{{const k='{NS}num.x.{SJ}',x=JSON.parse(localStorage.getItem(k));x.dp={{}};x.u=Date.now();localStorage.setItem(k,JSON.stringify(x));}})()""")
        await pg.evaluate("b=>__h.mergeData(JSON.parse(b))", bk); await pg.wait_for_timeout(300)
        d2 = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}').dp||{{}})")
        ok(d2.get(dpk, {}).get('k') == 'diff', f"⑥ 백업 파일 합치기(이 기기에서 결정이 지워진 뒤 · 더 최근 u) 뒤에도 '다른 문제임' {d2.get(dpk)}")
        # ---- ④ 넣기 전 '따로 넣기(둘 다)'
        await pg.reload(); await boot()
        r3 = await imp_find(x3); t = await pg.evaluate(f"(document.querySelector('{r3} [data-iov]')||{{innerText:''}}).innerText")
        ok('같은 문제' in t, f"④ 글·답 같은 내 문제 = 겹침: 같은 문제 {t!r}")
        await pg.click(r3 + ' [data-iov]'); await pg.wait_for_timeout(300); await pg.click(f'{OV} [data-iovp] [data-ova=both]'); await pg.wait_for_timeout(1200)
        M = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return [g('u:t3'),g('jb:{x3['id']}')]}})()""")
        t = await pg.evaluate(f"(document.querySelector('{r3}')||{{innerText:''}}).innerText.replace(/\\s+/g,' ')")
        ok(M[1] and not any(s['t'] == 'jb' for s in M[0]['src']) and '이미 넣음' in t, f"④ 따로 넣기 = 두 문제 · 목록은 '이미 넣음' {t[-40:]!r}")
        await close(); await pg.evaluate("window.JBLNUM._ovBox()"); await pg.wait_for_selector(OV + ' [data-ovb=scan]'); await pg.click(OV + ' [data-ovb=scan]'); await pg.wait_for_timeout(800)
        k3 = '|'.join(sorted(['u:t3', 'jb:' + x3['id']])); d4 = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}').dp||{{}})")
        ok(d4.get(k3, {}).get('k') == 'both', f"④ 둘 다 둔 쌍은 겹침 찾기로도 다시 안 뜸 {d4.get(k3)}")
        await close()
        # ---- ⑦ 일괄 추가 요약 = 실제 수 (x4 = 같은 문제 → 이음 · x5 = 글 같고 답 다름 → 확인 필요 · x6 = 새로)
        await imp_open(); await clr(); await pg.select_option(OV + ' [data-if=ty]', ''); await pg.select_option(OV + ' [data-if=src]', 'jb'); await pg.wait_for_timeout(500)
        for x in (x4, x5, x6): await pg.check(f'{OV} [data-ix="{x["id"]}"] [data-ick]')
        await pg.click(OV + ' [data-ib=sel]'); await pg.wait_for_selector(OV + ' [data-cf2=ok]'); await pg.click(OV + ' [data-cf2=ok]')
        await pg.wait_for_function("(document.querySelector('#toast')||{innerText:''}).innerText.indexOf('확인 필요')>=0", timeout=20000)
        tt = await pg.evaluate("document.querySelector('#toast').innerText")
        Z = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return [g('u:t4'),g('jb:{x4['id']}'),g('u:t5'),g('jb:{x5['id']}'),g('jb:{x6['id']}')]}})()""")
        import re
        nums = {k: int(v) for k, v in re.findall(r'(새 문제|출처 연결|확인 필요) (\d+)', tt)}
        real = {'새 문제': int(bool(Z[4])), '출처 연결': int(any(s['t'] == 'jb' for s in Z[0]['src']) and not Z[1]), '확인 필요': int(bool(Z[3]) and not any(s['t'] == 'jb' for s in Z[2]['src']))}
        ok(nums == real == {'새 문제': 1, '출처 연결': 1, '확인 필요': 1} and sum(nums.values()) == 3, f"⑦ 요약 새로 + 이음 + 확인 필요 = 고른 3 · 실제와 같음 {nums} {tt[:90]!r}")
        await pg.screenshot(path=os.path.join(SHOT, 'imp_summary_1280.png'))
        await close()
        # ---- ⑩ 12-10 넘버링 자료 ↔ 예상문제 표(lib_pr.json → lib.js prl) — 같은 예상문제를 넣어 둔 뒤 자료 문제를 넣으면 자동 합침이 아니라 겹침(확인)
        LID, PQ = 'lb:L9fb5b999:5cd044a7', '근관치료후방사선상실패로판정되는경우3가지를쓰시_911882'
        pa = await pg.evaluate(f"(()=>{{const x=window.JBLNUM._jbList('{SJ}').find(z=>z.t==='pred'&&z.id.endsWith('{PQ}'));return x?x.id:null}})()")
        has_lib = await pg.evaluate(f"(async()=>{{await new Promise(r=>setTimeout(r,50));return !!(window.JBLNUM_LIB||[]).some(x=>x.prl&&x.prl['{LID}'])}})()")
        ok(pa and has_lib, f"⑩ 시험 쌍 — 예상문제 {pa} · 자료 목록 prl {has_lib}")
        if pa and has_lib:
            await imp_open(); await clr(); await pg.select_option(OV + ' [data-if=ty]', ''); await pg.fill(OV + ' [data-if=q]', '방사선 상 실패로 판정되는 경우 3가지'); await pg.wait_for_timeout(700)
            await pg.click(f'{OV} [data-ix="{pa}"] [data-iadd]'); await pg.wait_for_selector(OV + ' [data-cf2=ok]'); await pg.click(OV + ' [data-cf2=ok]'); await pg.wait_for_timeout(900); await close()
            await pg.click('#numv .nm-si[data-act=lib]'); await pg.wait_for_timeout(1200)
            if await pg.evaluate("!!document.querySelector('#numv .nm-ov [data-lf]')"): await pg.click('#numv .nm-ov [data-lf="L9fb5b999"] [data-lopen].nm-btn'); await pg.wait_for_timeout(800)
            await pg.select_option('#numv .nm-ov [data-lp=stt]', ''); await pg.fill('#numv .nm-ov [data-lp=q]', '방사선 상 실패'); await pg.wait_for_timeout(700)
            row = f'#numv .nm-ov [data-li="{LID}"]'
            t = await pg.evaluate(f"(document.querySelector('{row} [data-lov]')||{{innerText:''}}).innerText")
            ok('같은 예상문제' in t, f"⑩ 자료 행 겹침 알약 = '같은 예상문제(확인)' {t!r}")
            await pg.click('#numv .nm-ov [data-lpb=none]'); await pg.check(row + ' [data-lck]'); await pg.click('#numv .nm-ov [data-lpb=go]'); await pg.wait_for_timeout(2500)
            kp = '|'.join(sorted([LID, 'pr:' + pa])); dpp = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.{SJ}')||'{{}}').dp||{{}})")
            M = await pg.evaluate(f"""(()=>{{const g=k=>JSON.parse(localStorage.getItem('{NS}num.i.{SJ}.'+k)||'null');return [g('{LID}'),g('pr:{pa}')]}})()""")
            ok(M[0] and M[1] and not any(z['t'] == 'word' for z in M[1]['src']) and dpp.get(kp, {}).get('k') == 'ask' and dpp.get(kp, {}).get('w') == 'pr', f"⑩ 따로 넣고 검토함 ask(w pr) — 자동 합침 안 됨 {dpp.get(kp)}")
            await close()
        # ---- ⑨ 폰 393
        await pg.set_viewport_size({'width': 393, 'height': 820}); await pg.wait_for_timeout(500)
        await pg.evaluate("window.JBLNUM._ovBox()"); await pg.wait_for_selector(OV + ' [data-ovk]'); await pg.click(f'{OV} [data-ovk] [data-ovv]'); await pg.wait_for_timeout(300)
        w1 = await pg.evaluate(f"(()=>{{const d=document.querySelector('{OV} .nm-dlg'),R=d.getBoundingClientRect().right,o=[];d.querySelectorAll('.nm-ovp *, .nm-irow *').forEach(e=>{{const r=e.getBoundingClientRect();if(r.width&&(r.right>R+1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX!=='visible'&&getComputedStyle(e).textOverflow!=='ellipsis'))o.push(e.tagName+'.'+e.className+' '+Math.round(r.right)+'/'+e.scrollWidth+'>'+e.clientWidth);}});return [d.scrollWidth,d.clientWidth,document.documentElement.scrollWidth,o.slice(0,4)]}})()")
        await pg.screenshot(path=os.path.join(SHOT, 'review_393.png'))
        await close(); r5 = await imp_find(x5); await pg.click(r5 + ' [data-iov]') if await pg.evaluate(f"!!document.querySelector('{r5} [data-iov]')") else None; await pg.wait_for_timeout(300)
        w2 = await pg.evaluate(f"(()=>{{const d=document.querySelector('{OV} .nm-dlg'),R=d.getBoundingClientRect().right,o=[];d.querySelectorAll('.nm-ovp *, .nm-irow *').forEach(e=>{{const r=e.getBoundingClientRect();if(r.width&&(r.right>R+1||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX!=='visible'&&getComputedStyle(e).textOverflow!=='ellipsis'))o.push(e.tagName+'.'+e.className+' '+Math.round(r.right)+'/'+e.scrollWidth+'>'+e.clientWidth);}});return [d.scrollWidth,d.clientWidth,document.documentElement.scrollWidth,o.slice(0,4)]}})()")
        await pg.screenshot(path=os.path.join(SHOT, 'imp_393.png'))
        ok(w1[0] <= w1[1] + 1 and w1[2] <= 394 and w2[0] <= w2[1] + 1 and w2[2] <= 394 and not w1[3] and not w2[3], f"⑨ 폰 393 가로 넘침 0 — 검토함 {w1} · 불러오기 {w2}")
        await close()
        ok(not errs, f"⑧ 콘솔 오류 0 {errs[:3]}")
        await b.close()
asyncio.run(main())
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
sys.exit(1 if F else 0)
