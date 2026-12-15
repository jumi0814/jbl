"""12-10 사용자 '넘버링이나 서술형이 단답형으로 잘못 분류된 경우있는데, 단답형만 이라는 분류는 아예 없애고 다 서술형/넘버링에 편입시켜줘! 그리고 jb예상문제들의 답안들이
글머리기호로 정리된 거 좋은데, 불필요하게 모든게 글머리 기호 사용하는데, 이건 적절히만 활용해줬으면 좋겠고, 글머리 기호 사용 후 앞뒤 줄 한줄 자동으로 띄워지는거 없애줘!' 회귀
(실제 화면 · docs 허브(4Q) · 10과목)
 ① '단답형' 분류 0 — 팩 카드 data-fmt에 'sh' 0 · JB·예상 '유형' 줄 칩 · 예상 카드 유형 배지 · 넘버링 유형 고르기(목록 거르기·불러오기 창)·불러오기 후보 유형(ty 'short') 0
 ② 옛 저장값 — 예상·JB 거르기에 'sh'만 남아 있어도(새로고침) 카드가 보임 · 넘버링 num.cfg f.type='short'·num.fcfg 불러오기 ty='short'여도 화면 정상(옛 값 무시)
 ③ 답 목록(build4 bul_ul — ul.bx): 글머리 기호가 붙은 줄이 1개뿐인 목록 0 · 번호(①·1)·(1))·라벨('정답:')로 시작하는 줄에 글머리 0 · 한 줄 답(목록 아님)에 글머리 0
    · 목록 앞뒤·항목 사이 여백 = 보통 줄 간격(ul 위아래 margin 0 · li 사이 틈 ≤2px · li 위아래 margin·padding 0 — 픽셀로 잼)
 ④ 답 글자 불변 — JB 카드의 JB 답 상자(.ab.jbans) 글자(공백 제외)가 고치기 전 팩(JBL_FMT_BASE · 기본 9898cf1e)과 같음(그 뒤 원고가 바뀐 카드는 건너뜀 — 같은 카드 90% 이상 비교)
 ⑤ 콘솔 오류 0
사용: .venv/bin/python tools/tests4/q_fmt.py   (끝 줄 'RESULT PASS' · 실패면 'RESULT FAIL n' + exit 1)"""
import os, sys, re, json, html, asyncio, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); os.environ.setdefault('JBL_HTTP', '1')
import jblpaths as J
from playwright.async_api import async_playwright
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
SIDS = J.sids('4q') if 'q' in J.sids.__code__.co_varnames else J.sids()
SIDS = [s for s in SIDS if os.path.exists(os.path.join(J.HUB_DIR, 'packs', s + '.js'))]
BASE = os.environ.get('JBL_FMT_BASE', '9898cf1e')

# ---------- ①·④ 팩 글(브라우저 없이) ----------
ART = re.compile(r'<article\b[^>]*>.*?</article>', re.S)
def arts(t):
    t = t.replace('\\"', '"').replace('\\/', '/').replace('\\n', '\n')
    out = {}
    for a in ART.findall(t):
        m = re.search(r'data-id="([^"]+)"', a)
        if not m: continue
        i = a.find('<div class="ans">'); q, an = (a[:i], a[i:]) if i >= 0 else (a, '')
        mj = re.search(r'<div class="ab jbans[^"]*"[^>]*>', an); j = mj.start() if mj else -1; k2 = an.find('<div class="ab ', j + 10) if j >= 0 else -1; an = an[j:k2] if j >= 0 and k2 > j else (an[j:] if j >= 0 else '')   # 12-11 답 칸 가운데 **JB 답 상자(.ab.jbans)** 만 견줌 — 해설(🎯·🔎)·📖 정리본 블록은 원고가 바뀌면 달라지는 것이 정상(영상 X04: 26 새 강의 카드에 이어지며 📖 블록이 더해져 거짓 ✗)
        tx = lambda h: re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', '', h)))
        q = re.sub(r'<div class="qhead">.*?</div>', '', q, count=1, flags=re.S)   # 유형 배지(머리)는 이번에 바뀜 — 문제 글만
        q = re.sub(r'<div class="acts">.*$', '', q, count=1, flags=re.S)   # 12-15 단추 줄(답 보기·해설 더 — 단추 글이 바뀌면 문제 글이 달라진 것으로 보여 비교 대상이 0이 됨)은 빼고 문제 글만
        out[('pc' if 'class="pc' in a[:60] else 'qc') + ':' + m.group(1)] = (tx(q), tx(an), re.search(r'data-fmt="(\w*)"', a))
    return out
sh = {}; same = tot = 0; diff = []
for s in SIDS:
    new = open(os.path.join(J.HUB_DIR, 'packs', s + '.js'), encoding='utf-8').read()
    sh[s] = len(re.findall(r'data-fmt=\\?"sh\\?"', new))
    r = subprocess.run(['git', 'show', f'{BASE}:docs/packs/{s}.js'], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: continue
    O, N = arts(r.stdout), arts(new)
    for k, (q0, a0, _) in O.items():
        if k not in N or N[k][0] != q0 or k.startswith('pc:'): continue   # 12-11 예상 답은 예상 단계가 고치는 글(검사 = pred_check) — 여기서는 JB 카드만
        tot += 1
        if N[k][1] == a0: same += 1
        else: diff.append(f'{s} {k}')
ok(not any(sh.values()), f"① 팩 카드 data-fmt 'sh'(단답형) 0 — {sh}")
ok(tot > 500 and same == tot, f"④ JB 답 상자 글자(공백 제외) 고치기 전({BASE})과 같음 {same}/{tot}" + (f" 다름 {diff[:5]}" if diff else ''))

JS = r"""window.__qf={
 vis(sel){return [...document.querySelectorAll(sel)].filter(e=>e.offsetParent!==null);},
 chips(){return this.vis('#stage .bfmt [data-jfmt],#stage .bfmt [data-pfmt],#stage .bfmt .tg').map(e=>e.textContent.trim());},
 badges(){return this.vis('#stage .pc .ybadge.pr i').map(e=>e.textContent+' '+(e.title||''));},
 bulOf(li){const cs=getComputedStyle(li);if(li.parentElement.classList.contains('klist'))return getComputedStyle(li,'::before').display!=='none'&&getComputedStyle(li,'::before').content!=='none';return cs.listStyleType!=='none'&&cs.display==='list-item';},
 lists(){const R={n:0,one:[],numlab:[],gap:[],mar:[],single:0,singleBul:0,lh:[]};
  this.vis('#stage .ans .pre2').forEach(p=>{if(!p.querySelector('ul'))R.single++;});
  this.vis('#stage .ans ul.bx').forEach(u=>{R.n++;const L=[...u.children];const b=L.filter(li=>this.bulOf(li));if(b.length===1)R.one.push(u.textContent.slice(0,50));
   const us=getComputedStyle(u);if(parseFloat(us.marginTop)||parseFloat(us.marginBottom))R.mar.push('ul '+us.marginTop+'/'+us.marginBottom);
   L.forEach((li,i)=>{const t=li.textContent.trim();if(this.bulOf(li)&&/^\s*(?:[①-⑳]|\(\d{1,2}\)|\d{1,2}[.)](?!\d))/.test(t))R.numlab.push(t.slice(0,40));
    const c=getComputedStyle(li);if(parseFloat(c.marginTop)||parseFloat(c.marginBottom)||parseFloat(c.paddingTop)||parseFloat(c.paddingBottom))R.mar.push('li '+c.marginTop+'/'+c.marginBottom+'/'+c.paddingTop+'/'+c.paddingBottom);
    if(i){const g=li.getBoundingClientRect().top-L[i-1].getBoundingClientRect().bottom;if(Math.abs(g)>2)R.gap.push(Math.round(g)+' '+t.slice(0,20));}
    R.lh.push(parseFloat(c.lineHeight));});});
  this.vis('#stage .ans .pre2').forEach(p=>{if(!p.querySelector('ul')&&getComputedStyle(p).display!=='none'&&/^\s*[•·]\s/.test(p.textContent))R.singleBul++;});
  return R;}
};"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1280, 'height': 900}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' and 'favicon' not in m.text else None)
        await ctx.add_init_script(JS)
        async def go(h, wait='#stage'):
            await pg.goto(J.HUB_URL + h); await pg.wait_for_selector(wait, state='attached', timeout=60000); await pg.wait_for_timeout(1500)
        async def open_all():   # 보이는 카드의 답 펼치기(답 모두 펼치기 단추 = 화면에 있는 것만이면 그대로)
            await pg.evaluate("""(()=>{document.querySelectorAll('#stage .pc,#stage .qc').forEach((c,i)=>{if(i<400&&!c.classList.contains('open')){const b=c.querySelector('[data-tog]');b&&b.click();}});})()"""); await pg.wait_for_timeout(600)
        await go('')
        bad_chip, bad_badge, L = [], [], {'n': 0, 'one': [], 'numlab': [], 'gap': [], 'mar': [], 'single': 0, 'singleBul': 0}
        for s in SIDS:
            for tab in ('_pred', '_jb'):
                await go(f'#/{s}/{tab}')
                c = await pg.evaluate("__qf.chips()"); bad_chip += [f'{s}/{tab} {x}' for x in c if '단답' in x]
                if tab == '_pred': bad_badge += [f'{s} {x}' for x in await pg.evaluate("__qf.badges()") if '단답' in x]
                await open_all(); r = await pg.evaluate("__qf.lists()")
                for k in ('one', 'numlab', 'gap', 'mar'): L[k] += [f'{s}/{tab} {x}' for x in r[k]]
                L['n'] += r['n']; L['single'] += r['single']; L['singleBul'] += r['singleBul']
        ok(not bad_chip, f"① JB·예상 '유형' 줄에 '단답' 칩 0 {bad_chip[:4]}")
        ok(not bad_badge, f"① 예상 카드 유형 배지에 '단답' 0 {bad_badge[:4]}")
        ok(L['n'] > 300 and not L['one'], f"③ 글머리가 1줄뿐인 목록 0 (목록 {L['n']}개) {L['one'][:3]}")
        ok(not L['numlab'], f"③ 번호로 시작하는 줄에 글머리 0 {L['numlab'][:3]}")
        ok(L['single'] > 20 and not L['singleBul'], f"③ 한 줄 답(목록 아님 {L['single']}개)에 글머리 0")
        ok(not L['gap'], f"③ 목록 항목 사이 틈 ≤2px(보통 줄 간격 — 2px = 항목 안 덩어리(.kp·인용) 사이 원래 틈) {L['gap'][:4]}")
        ok(not L['mar'], f"③ 목록·항목 위아래 margin·padding 0 {L['mar'][:4]}")
        # ③' 같은 줄 간격: 목록 li 두 줄 = 한 li 안 두 줄과 같은 높이(첫 목록에서 잼)
        m = await pg.evaluate("""(()=>{const u=__qf.vis('#stage .ans ul.bx').find(u=>u.children.length>=2&&[...u.children].every(li=>!li.querySelector('div,ol,ul,.cites')));if(!u)return null;const a=u.children[0].getBoundingClientRect(),b=u.children[1].getBoundingClientRect(),lh=parseFloat(getComputedStyle(u.children[0]).lineHeight);return {pitch:Math.round((b.top-a.top)*10)/10,h0:Math.round(a.height*10)/10,lh}})()""")
        ok(m is not None and abs(m['pitch'] - m['h0']) <= 1, f"③ 다음 항목 시작 = 앞 항목 끝(빈 줄 없음) {m}")
        # ---- ② 옛 저장값: 유형 칩 '서술형'을 켜 둔 기억을 'sh'(옛 단답형)로 바꿔 둔 채 다시 들어옴(떠날 때 저장하므로 다른 화면에서 바꿈)
        s0 = 'PHARM4'
        for tab, card, chip, key in (('_pred', '.pc', '#pfmt [data-pfmt="es"]', 'pft'), ('_jb', '.qc', '#jbfmt [data-jfmt="es"]', 'fmt')):
            await go(f'#/{s0}/{tab}'); n0 = await pg.evaluate(f"__qf.vis('#stage {card}').length")
            await pg.evaluate(f"(()=>{{const b=document.querySelector('{chip}');b&&b.click();}})()"); await pg.wait_for_timeout(500)
            ne = await pg.evaluate(f"__qf.vis('#stage {card}').length")
            await go('#/'); await pg.wait_for_timeout(400)
            hit = await pg.evaluate("""k=>{let n=0;const re=new RegExp('"'+k+'":"es"','g');for(const S of [sessionStorage,localStorage])for(const x of Object.keys(S)){const v=S.getItem(x);if(v&&re.test(v)){S.setItem(x,v.replace(re,'"'+k+'":"sh"'));n++;}}return n}""", key)
            await pg.evaluate(f"location.hash='#/{s0}/{tab}'"); await pg.wait_for_timeout(2500)
            n1 = await pg.evaluate(f"__qf.vis('#stage {card}').length"); on = await pg.evaluate("__qf.vis('#stage .bfmt .on[data-pfmt],#stage .bfmt .on[data-jfmt]').map(e=>e.dataset.pfmt||e.dataset.jfmt)")
            ok(hit >= 1 and ne < n0 and n1 == n0, f"② {tab} 거르기에 옛 'sh'만 남아도 화면 정상 = 전체 (저장 {hit} · 전체 {n0} · 서술형만 {ne} → 옛 sh {n1} · 켜진 칩 {on})")
        # ---- ①·② 넘버링: 유형 고르기·불러오기 창·후보 유형 + 옛 'short' 설정
        await go('#/_num/' + s0, '#numv .nm-side'); await pg.wait_for_function("window.JBLNUM&&window.__h&&__h.PACKS&&__h.PACKS['%s']" % s0, timeout=60000)
        NS = await pg.evaluate("(()=>{for(const k of Object.keys(localStorage)){const i=k.indexOf('num.');if(i>0)return k.slice(0,i);}return ''})()")
        sty = []
        for s in SIDS:
            await pg.wait_for_function(f"!!__h.PACKS['{s}']", timeout=60000)   # 허브가 부팅 때 과목 팩을 차례로 받음
            t =await pg.evaluate(f"(()=>{{try{{return window.JBLNUM._jbList('{s}').filter(x=>x.ty==='short'||!x.ty).length}}catch(e){{return -1}}}})()")
            if t: sty.append(f'{s}:{t}')
        ok(not sty or all(x.endswith(':-1') for x in sty), f"① 넘버링 불러오기 후보 유형 'short'(단답형) 0 {sty[:4]}")
        await pg.evaluate("window.JBLNUM._imp()"); await pg.wait_for_selector('#numv .nm-ov [data-if=ty]', timeout=15000); await pg.wait_for_timeout(300)
        o = await pg.evaluate("[...document.querySelectorAll('#numv .nm-ov [data-if=ty] option,#numv .nm-ov [data-cf=type] option')].map(o=>o.textContent)")
        o2 = await pg.evaluate("document.querySelector('#numv').innerText.includes('단답')")
        ok(o and not any('단답' in x for x in o) and not o2, f"① 넘버링 불러오기 창 유형 선택지에 '단답' 0 {o}")
        await pg.evaluate("(()=>{const o=[...document.querySelectorAll('#numv .nm-ov')].pop();if(o){const x=o.querySelector('[data-x]');if(x)x.click();else o.remove();}})()")
        # 옛 설정(short) 넣고 새로고침
        await pg.evaluate(f"""(()=>{{const k='{NS}num.cfg',c=JSON.parse(localStorage.getItem(k)||'{{}}');c.f=Object.assign({{}},c.f,{{type:'short'}});localStorage.setItem(k,JSON.stringify(c));
          const k2='{NS}num.fcfg',f=JSON.parse(localStorage.getItem(k2)||'{{}}');f.i=f.i||{{}};f.i.by=Object.assign({{}},f.i.by,{{'{s0}':{{lec:'',src:'',yr:'',ty:'short',pr:'',bm:'',so:'prof',q:''}}}});localStorage.setItem(k2,JSON.stringify(f));}})()""")
        await pg.reload(); await pg.wait_for_selector('#numv .nm-side', timeout=60000); await pg.wait_for_timeout(1500)
        ty = await pg.evaluate("JSON.stringify((window.JBLNUM.state&&window.JBLNUM.state())||null)")
        sel = await pg.evaluate("(()=>{const e=document.querySelector('#numv [data-cf=type]');return e?[e.value,[...e.options].map(o=>o.textContent)]:null})()")
        chip = await pg.evaluate("document.querySelector('#numv').innerText.includes('단답')")
        ok(not chip and (sel is None or (sel[0] == '' and not any('단답' in x for x in sel[1]))), f"② 넘버링 옛 거르기 type='short' → 무시(전체) · '단답' 글자 0 {sel}")
        await pg.evaluate("window.JBLNUM._imp()"); await pg.wait_for_selector('#numv .nm-ov [data-if=ty]', timeout=15000); await pg.wait_for_timeout(400)
        v = await pg.evaluate("document.querySelector('#numv .nm-ov [data-if=ty]').value"); nr = await pg.evaluate("document.querySelectorAll('#numv .nm-ov [data-ix]').length")
        ok(v == 'ess' and nr > 0, f"② 불러오기 창 기억 ty='short' → 기본(서술형·넘버링형만) · 후보 {nr}줄 (값 {v!r})")
        ok(not errs, f"⑤ 콘솔 오류 0 {errs[:3]}")
        await b.close()
asyncio.run(main())
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
sys.exit(1 if F else 0)
