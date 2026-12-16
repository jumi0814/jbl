"""12-13 넘버링 인쇄·복사(사용자 "jb 내용에서 불러와진 이미지들이 복사할 땐 공백으로 … 답안이랑 스토리란이 공백이면 아예 해당칸이 안 보이게 … 최소 박스크기 … 내용에 맞춰서 … 메뉴탭에 토글 버튼 … a4 … 어디서 페이지가 끊기는지")
① 인쇄 HTML: 답안·스토리가 빈 칸은 빠짐(하나만 남으면 한 칸) · 둘 다 비면 상자 없음 · 칸 앞뒤 빈 줄 없음(상자 높이 = 글 높이)
② 사이드바 '인쇄 쪽 나눔 보기' 토글: 켜면 A4 쪽들 · 설정(글씨·여백·강의마다 새 쪽)을 바꾸면 쪽 수가 바뀜 · 다시 누르면 꺼짐
③ JB 그림 자리표가 든 곳을 복사하면 클립보드 HTML의 그림 src가 비지 않음(data:) ④ 콘솔 오류 0 · 폰 393 쪽 나눔 보기 가로 넘침 0
⑤ 12-16 사용자 "인쇄 형식으로 넘버링 추출할 때 내 기존 넘버링의 줄바꿈이 깨지면서 다 이어지게끔 프린트되는 치명적 오류" — 줄 꼴마다(div·br·맨글 \\n·p·목록·JB div.ln·굵게 사이 br·빈 줄·p 안 \\n·div 안 br)
   화면 편집기 줄 수 = 쪽 나눔 보기 줄 수 = 인쇄(print 매체 렌더) 줄 수(글 조각 줄 상자의 top이 다른 수) · 문제 글의 \\n 줄도 · Word 저장(document.xml)도 칸마다 4줄"""
import json, io, re, zipfile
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
    # ⑤ 12-16 줄바꿈 꼴마다 — 화면 = 쪽 나눔 보기 = 인쇄 = Word
    LC = [('div', '<div>가가</div><div>나나</div><div>다다</div><div>라라</div>'), ('br', '가가<br>나나<br>다다<br>라라'), ('nl', '가가\n나나\n다다\n라라'),
          ('p', '<p>가가</p><p>나나</p><p>다다</p><p>라라</p>'), ('ul', '<ul><li>가가</li><li>나나</li><li>다다</li><li>라라</li></ul>'),
          ('ln', '<div class="ln">가가</div><div class="ln">나나</div><div class="ln">다다</div><div class="ln">라라</div>'),
          ('bbr', '<b>가가</b><br>나나<br><span style="color:#B3261E">다다</span><br>라라'), ('blank', '가가<br><br>나나<br>다다<br>라라'),
          ('pnl', '<p>가가\n나나</p><p>다다\n라라</p>'), ('divbr', '<div>가가<br>나나</div><div>다다<br>라라</div>'), ('br5', '가가<br>나나<br>다다<br>라라<br><br><br><br>')]
    pg.evaluate("([NS,R])=>{R.forEach(([id])=>localStorage.removeItem(NS+'num.i.IMPL4.'+id))}", [NS, R])
    pg.evaluate("""([NS,C])=>{const t=Date.now();C.forEach(([id,h],i)=>localStorage.setItem(NS+'num.i.IMPL4.u:z'+id,JSON.stringify({id:'u:z'+id,k:'user',lec:'',q:'줄'+id+'\\n둘째줄',a:h,st:h,note:'',tags:[],yrs:[],src:[{t:'user',s:'IMPL4',lab:'직접'}],o:i+1,c:t,u:t})));}""", [NS, LC])
    pg.reload(); pg.wait_for_timeout(3500)
    LN = "el=>{const T=new Set();const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.data.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const x of r.getClientRects())if(x.width>0)T.add(Math.round(x.top));}return T.size}"
    PL = "(LN)=>{const f=eval(LN);const o={};for(const a of document.querySelectorAll(SEL)){const t=a.querySelector('.np-t').textContent.trim().split('\\n')[0];o[t]=[f(a.querySelector('.np-t'))].concat([...a.querySelectorAll('.np-c')].map(f));}return o}"
    scr = pg.evaluate("(LN)=>{const f=eval(LN);const o={};for(const a of document.querySelectorAll('#numv [data-id^=\"u:z\"]'))o['줄'+a.getAttribute('data-id').slice(3)]=[...a.querySelectorAll('.nm-c')].map(f);return o}", LN)
    ok(len(scr) == len(LC) and all(v == [2, 4, 4] for v in scr.values()), f"⑤ 화면 편집기 줄 수(문제 2·답안 4·스토리 4) {scr}")
    pg.click('#numv .nm-si[data-act=pview]'); pg.wait_for_selector('#nm-pv .nm-pvp', timeout=15000); pg.wait_for_timeout(500)
    pv = pg.evaluate(PL.replace('SEL', "'#nm-pv .np-i'"), LN)
    bad = {k: v for k, v in pv.items() if k.startswith('줄') and v != [2, 4, 4]}
    ok(len([k for k in pv if k.startswith('줄')]) == len(LC) and not bad, f"⑤ 쪽 나눔 보기 줄 수 = 화면 · 어긋남 {bad}")
    pg.click('#numv .nm-si[data-act=pview]'); pg.wait_for_timeout(300)
    pg.evaluate("()=>{window.__pr=0;window.print=()=>{window.__pr++}}")
    pg.click('#numv .nm-si[data-act=print]'); pg.wait_for_selector('[data-po=go]'); pg.click('[data-po=go]'); pg.wait_for_function("()=>window.__pr>0", timeout=15000)
    pg.emulate_media(media='print')
    pr = pg.evaluate(PL.replace('SEL', "'#nm-print .np-i'"), LN)
    bad = {k: v for k, v in pr.items() if k.startswith('줄') and v != [2, 4, 4]}
    ok(len([k for k in pr if k.startswith('줄')]) == len(LC) and not bad, f"⑤ 인쇄(print 매체) 줄 수 = 화면 · 어긋남 {bad}")
    ok(pg.evaluate("()=>{const h=[...document.querySelectorAll('#nm-print .np-i')].find(a=>a.textContent.includes('줄br5'));const c=h&&h.querySelector('.np-c');return !!c&&c.getBoundingClientRect().height<=parseFloat(getComputedStyle(c).lineHeight)*4.6}"), "⑤ 끝 빈 줄은 여전히 뗌(상자 높이 = 글 4줄)")
    pg.emulate_media(media='screen'); pg.evaluate("()=>{document.body.classList.remove('nm-printing');const a=document.getElementById('nm-print'),b=document.getElementById('nm-pcss');a&&a.remove();b&&b.remove()}")
    pg.click('#numv .nm-si[data-act=print]'); pg.wait_for_selector('[data-po=docx]')
    with pg.expect_download(timeout=30000) as dl: pg.click('[data-po=docx]')
    xml = zipfile.ZipFile(io.BytesIO(open(dl.value.path(), 'rb').read())).read('word/document.xml').decode('utf-8')
    def wlines(x): return [l for l in (''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', seg)).strip() for seg in re.split(r'</w:p>|<w:br/>', x)) if l]
    cells = [wlines(c) for c in re.findall(r'<w:tc>.*?</w:tc>', xml) if '가가' in c]
    ok(len(cells) == 2 * len(LC) and all(c == ['가가', '나나', '다다', '라라'] or c == ['• 가가', '• 나나', '• 다다', '• 라라'] for c in cells), f"⑤ Word 저장 칸마다 4줄 {[c for c in cells if len(c) != 4][:3]} ({len(cells)})")
    qs = [l for l in wlines(xml) if '줄' in l]
    ok(all(any(l.endswith('줄' + k) or ('줄' + k + ' ') in l for l in qs) for k, _ in LC) and sum(1 for l in qs if l == '둘째줄' or l.startswith('둘째줄')) >= len(LC), f"⑤ Word 문제 글 \\n 줄 나뉨 {qs[:6]}")
    pg.evaluate("([NS,C])=>{C.forEach(([id])=>localStorage.removeItem(NS+'num.i.IMPL4.u:z'+id))}", [NS, LC])
    # ④ 폰
    pg.set_viewport_size({'width': 393, 'height': 852}); pg.evaluate("()=>{const b=document.querySelector('#numv [data-act=pview]');b&&b.click()}"); pg.wait_for_timeout(2500)
    ov = pg.evaluate("()=>{const d=document.getElementById('nm-pv');if(!d)return 'none';const W=innerWidth;return [...d.querySelectorAll('.nm-pvt *')].filter(e=>e.getBoundingClientRect().right>W+1).length}")
    ok(ov == 0, f"④ 폰 393 쪽 나눔 보기 막대 가로 넘침 0 ({ov})")
    pg.evaluate("([NS,R])=>{R.forEach(([id])=>localStorage.removeItem(NS+'num.i.IMPL4.'+id))}", [NS, R])
    ok(not errs, f'④ 콘솔 오류 0 {errs[:3]}')
    br.close()
done()
