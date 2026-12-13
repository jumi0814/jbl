"""12-13 넘버링 인쇄·복사(사용자 "jb 내용에서 불러와진 이미지들이 복사할 땐 공백으로 … 답안이랑 스토리란이 공백이면 아예 해당칸이 안 보이게 … 최소 박스크기 … 내용에 맞춰서 … 메뉴탭에 토글 버튼 … a4 … 어디서 페이지가 끊기는지")
① 인쇄 HTML: 답안·스토리가 빈 칸은 빠짐(하나만 남으면 한 칸) · 둘 다 비면 상자 없음 · 칸 앞뒤 빈 줄 없음(상자 높이 = 글 높이)
② 사이드바 '인쇄 쪽 나눔 보기' 토글: 켜면 A4 쪽들 · 설정(글씨·여백·강의마다 새 쪽)을 바꾸면 쪽 수가 바뀜 · 다시 누르면 꺼짐
③ JB 그림 자리표가 든 곳을 복사하면 클립보드 HTML의 그림 src가 비지 않음(data:) ④ 콘솔 오류 0 · 폰 393 쪽 나눔 보기 가로 넘침 0"""
import json
from qsite import *
from playwright.sync_api import sync_playwright
rel = build(); base = serve()
q = QS.current(); U = url(base, rel[q])
with sync_playwright() as p:
    br = p.chromium.launch(); ctx = br.new_context(viewport={'width': 1280, 'height': 900}, permissions=['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x)[:200]))
    pg.goto(U + '#/_num/IMPL4'); pg.wait_for_timeout(3000)
    NS = pg.evaluate("()=>__h.NS")
    fig = pg.evaluate("()=>{const P=__h.PACKS.IMPL4;if(!P)return '';for(const k in P.cards){const t=document.createElement('template');t.innerHTML=P.cards[k];const a=t.content.querySelector('article');if(a&&a.querySelector('section.ab.jbans img'))return 'IMPL4|'+k+'|a|0';}return ''}")
    R = [('u:p1', '<p>둘 다 있음</p>', '<p>답 한 줄</p><p><br></p><p><br></p>', '<p>스토리 한 줄</p>\n\n'),
         ('u:p2', '<p>답만</p>', '<p>답</p>', ''), ('u:p3', '<p>스토리만</p>', '<p><br></p>', '<p>스토리</p>'), ('u:p4', '<p>둘 다 빔</p>', '', '<p> </p>'),
         ('u:p5', f'<p>그림</p><p><img data-jbfig="{fig}" width="300" height="200" alt=""></p>', '<p>x</p>', '')]
    pg.evaluate("""([NS,R])=>{const t=Date.now();R.forEach(([id,q,a,st],i)=>localStorage.setItem(NS+'num.i.IMPL4.'+id,JSON.stringify({id,k:'user',lec:'',q,a,st,note:'',tags:[],yrs:[],src:[{t:'user',s:'IMPL4',lab:'직접'}],o:i+1,c:t,u:t})));}""", [NS, R])
    pg.reload(); pg.wait_for_timeout(3500)
    # ① 인쇄 HTML — 쪽 나눔 보기 안의 문서로 확인
    pg.click('#numv .nm-si[data-act=pview]'); pg.wait_for_selector('#nm-pv .nm-pvp', timeout=15000)
    r = pg.evaluate("""()=>{const A=[...document.querySelectorAll('#nm-pv .np-i')];const f=t=>A.find(a=>a.querySelector('.np-t').innerText.trim()===t);const o={};
      for(const t of ['둘 다 있음','답만','스토리만','둘 다 빔']){const a=f(t);const b=a&&a.querySelector('.np-b');o[t]=b?[b.className,b.querySelectorAll('section').length]:null;}
      const c=f('둘 다 있음').querySelectorAll('.np-c');o.h=[...c].map(x=>[Math.round(x.getBoundingClientRect().height),Math.round(parseFloat(getComputedStyle(x).lineHeight))]);o.htm=[...c].map(x=>x.innerHTML);return o}""")
    ok(r['둘 다 있음'][1] == 2 and r['답만'] == ['np-b np-1', 1] and r['스토리만'] == ['np-b np-1', 1] and r['둘 다 빔'] is None, f"① 빈 칸 빼기 {r}")
    ok(all(h <= lh * 1.6 for h, lh in r['h']), f"① 한 줄 글 칸 높이 = 한 줄 {r['h']} {r['htm']}")
    # ②
    n1 = pg.evaluate("()=>document.querySelectorAll('#nm-pv .nm-pvp').length")
    pg.select_option('#nm-pv [data-pv=fs]', 'xl'); pg.wait_for_timeout(300); pg.check('#nm-pv [data-pv=brk]'); pg.wait_for_timeout(1800)
    info = pg.evaluate("()=>document.querySelector('#nm-pv [data-pvi]').innerText")
    ok(n1 >= 1 and 'A4' in info and pg.evaluate("()=>document.querySelectorAll('#nm-pv .nm-pvp .nm-pvn').length") >= 1, f"② 쪽 나눔 보기 켜짐 · 쪽 {n1} · {info}")
    pc = pg.evaluate("(NS)=>JSON.parse(localStorage.getItem(NS+'num.pcfg')||'{}')", NS)
    ok(pc.get('fs') == 'xl' and pc.get('brk') is True, f"② 설정 저장(인쇄 창과 같음) {pc}")
    pg.click('#numv .nm-si[data-act=pview]'); pg.wait_for_timeout(300)
    ok(not pg.evaluate("()=>!!document.getElementById('nm-pv')"), '② 다시 누르면 꺼짐')
    pg.evaluate("(NS)=>localStorage.removeItem(NS+'num.pcfg')", NS)
    # ③ 복사
    pg.wait_for_timeout(800)
    pg.evaluate("()=>{const im=document.querySelector('#numv img[data-jbfig]');const c=im.closest('.nm-c');const r=document.createRange();r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r);}")
    pg.keyboard.press('Control+c'); pg.wait_for_timeout(600)
    cb = pg.evaluate(r"""async()=>{const it=await navigator.clipboard.read();const o={};for(const x of it)for(const t of x.types){o[t]=t.startsWith('text')?(await (await x.getType(t)).text()):'blob';}return o}""")
    import re
    srcs = re.findall(r'<img[^>]*src="([^"]*)"', cb.get('text/html', ''))
    ok(bool(fig) and srcs and all(x.startswith('data:image/') for x in srcs), f"③ 복사 HTML 그림 src 채움 {[x[:30] for x in srcs]} fig={fig}")
    # ④ 폰
    pg.set_viewport_size({'width': 393, 'height': 852}); pg.evaluate("()=>{const b=document.querySelector('#numv [data-act=pview]');b&&b.click()}"); pg.wait_for_timeout(2500)
    ov = pg.evaluate("()=>{const d=document.getElementById('nm-pv');if(!d)return 'none';const W=innerWidth;return [...d.querySelectorAll('.nm-pvt *')].filter(e=>e.getBoundingClientRect().right>W+1).length}")
    ok(ov == 0, f"④ 폰 393 쪽 나눔 보기 막대 가로 넘침 0 ({ov})")
    pg.evaluate("([NS,R])=>{R.forEach(([id])=>localStorage.removeItem(NS+'num.i.IMPL4.'+id))}", [NS, R])
    ok(not errs, f'④ 콘솔 오류 0 {errs[:3]}')
    br.close()
done()
