"""넘버링 자료 회귀(12-08 — tools/num/build_lib.py + num.js libDlg·libPreview·libRun)
시험용 넘버링 Word 3개(노인치과학 폴더 = 교수 두 명 묶음 · 영상 폴더 '1순위' 이름 · 과목 이름 없는 파일) + PDF 하나로:
  ① build_lib = 과목 정하기(폴더 이름) · 묶음 교수 · 파일 이름 우선순위 · 문제 id 'lb:' · PDF는 '읽지 않음' · 사이트 강의 추천(같은 교수)
  ② 화면: 사이드바 '넘버링 자료'(배지) → 목록(이 과목 · 과목 못 정함 · 다른 과목 접힘) → 보기 · 고르기(묶음 머리 · 넣을 강의 추천 · 교수 거르기)
  ③ '보이는 것만 고르기' → 넣기 = 그 교수 묶음만 · 강의 = 추천 강의 · 스토리·연도 그대로 · 알림 '되돌리기'
  ④ 다시 열면 넣은 문제는 '아직 안 넣은 문제'에서 빠짐 · '이미 넣은 문제'에선 고를 수 없음 · 목록 '넣음 n/m'
  ⑤ 같은 문제가 이미 있으면 출처만 잇고 빈 스토리만 채움 · 뺀 문제는 '다시 넣기' ⑥ 되돌리기 = 넣기 전 그대로 ⑦ 새로고침 뒤 그대로 · 콘솔 오류 0"""
import os, sys, json, re, zipfile, tempfile, subprocess, shutil, asyncio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools')); os.environ.setdefault('JBL_HTTP', '1')
import jblpaths as J
from playwright.async_api import async_playwright
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
PY = os.path.join(ROOT, '.venv', 'bin', 'python')

def docx(path, title, secs):
    """secs = [(머리 줄, [(문제, [정답 줄…], 스토리)])] — 3칸 표('문제|정답|암기법') · 한 칸 머리 줄 = 묶음"""
    W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    def P(t, col=''):
        rp = '<w:rPr><w:color w:val="' + col + '"/></w:rPr>' if col else ''
        return '<w:p><w:r>' + rp + '<w:t xml:space="preserve">' + t + '</w:t></w:r></w:p>'
    def C(*ps, span=1):
        gs = '<w:gridSpan w:val="' + str(span) + '"/>' if span > 1 else ''
        return '<w:tc><w:tcPr>' + gs + '</w:tcPr>' + (''.join(ps) or P('')) + '</w:tc>'
    R = lambda *cs: '<w:tr>' + ''.join(cs) + '</w:tr>'
    rows = R(C(P('문제')), C(P('정답')), C(P('암기법')))
    for head, items in secs:
        rows += R(C(P(head), span=3))
        for q, a, st in items: rows += R(C(P(q)), C(*[P(x) for x in a]), C(P(st, 'C00000')) if st else C())
    body = P(title) + '<w:tbl><w:tblGrid><w:gridCol/><w:gridCol/><w:gridCol/></w:tblGrid>' + rows + '</w:tbl>'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml', '<?xml version="1.0" encoding="UTF-8"?><w:document ' + W + '><w:body>' + body + '</w:body></w:document>')

def docx_real(path):
    """12-08 실제 넘버링 Word 꼴: 맨 앞 한 칸 표(제목 · made by · 형광펜 범례) · '1104_유연지pf_강의' 머리 · 머리 밑 요약 한 줄 · 'X' 줄 · 표 안 짧은 한 칸 줄(소묶음) · 형광펜 칠한 문제"""
    W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    def R_(t, hl='', col=''):
        rp = ('<w:highlight w:val="' + hl + '"/>' if hl else '') + ('<w:color w:val="' + col + '"/>' if col else '')
        return '<w:r>' + ('<w:rPr>' + rp + '</w:rPr>' if rp else '') + '<w:t xml:space="preserve">' + t + '</w:t></w:r>'
    P = lambda *rs: '<w:p>' + ''.join(rs) + '</w:p>'
    C = lambda *ps, span=1: '<w:tc><w:tcPr>' + ('<w:gridSpan w:val="' + str(span) + '"/>' if span > 1 else '') + '</w:tcPr>' + (''.join(ps) or P(R_(''))) + '</w:tc>'
    TR = lambda *cs: '<w:tr>' + ''.join(cs) + '</w:tr>'
    TB = lambda n, *rows: '<w:tbl><w:tblGrid>' + '<w:gridCol/>' * n + '</w:tblGrid>' + ''.join(rows) + '</w:tbl>'
    H = TR(C(P(R_('문제'))), C(P(R_('정답'))), C(P(R_('암기법'))))
    body = TB(1, TR(C(P(R_('3-4Q 보존 넘버링 made by 채연')), P(R_('최신기출', 'yellow'), R_(' '), R_('옛날기출', 'green'), R_(' '), R_('탈대비', 'cyan')))))
    body += P(R_(''))
    body += TB(3, TR(C(P(R_('1104_유연지pf_Endodontic microsurgery')), span=3)), TR(C(P(R_('- 요약: 수술 전 CBCT로 근단 병소 위치와 크기를 먼저 확인한다는 것이 이 강의의 핵심이다')), span=3)), H,
               TR(C(P(R_('근단절제술의 적응증을 쓰시오', 'yellow'))), C(P(R_('1. 재근관치료 실패')), P(R_('2. 근관 막힘'))), C(P(R_('재막', col='EE0000')))),
               TR(C(P(R_('역충전 재료 종류를 쓰시오', 'green'))), C(P(R_('1. MTA')), P(R_('2. Biodentine'))), C(P(R_('엠비', col='EE0000')))),
               TR(C(P(R_('기구')), span=3)), TR(C(P(R_('미세수술 기구 이름 두 가지'))), C(P(R_('1. microscope')), P(R_('2. ultrasonic tip'))), C()))
    body += TB(3, TR(C(P(R_('1201_금기연_치아재식술 및 치아이식술')), span=3)), TR(C(P(R_('X')), span=3)))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml', '<?xml version="1.0" encoding="UTF-8"?><w:document ' + W + '><w:body>' + body + '</w:body></w:document>')

T = tempfile.mkdtemp(prefix='qnlib_'); SRC = os.path.join(T, 'src'); OUT = os.path.join(T, 'out')
G1 = [('임영준_노인 무치악 환자의 보철 치료', [('노인 무치악 환자 총의치 고려사항을 쓰시오 (24,22)', ['1. 지지조직 검사', '2. 구의치 복제', '3. 교합 단순화'], '지구교 — 지지·구의치·교합'),
                                            ('무교두 치아 적응증 3가지를 쓰시오 (24)', ['1. 노인 무치악', '2. 중심위 채득 어려움', '3. 악관계 비정상'], '')]),
      ('곽재영_노인 환자의 보철 치료 계획', [('노인 보철 치료 계획 시 고려할 전신 요소를 쓰시오', ['1. 전신질환', '2. 약물'], '전약'),
                                            ('노인 환자 의치 유지관리 원칙을 쓰시오 (23)', ['1. 정기 검진', '2. 의치 세정'], '')])]
docx(os.path.join(SRC, '넘버링', '노인치과학', '노인 넘버링(교수별).docx'), '노인치과학 넘버링', G1)
docx(os.path.join(SRC, '넘버링', '임상영상치의학', '1순위 영상 넘버링.docx'), '영상 넘버링', [('최용석_파노라마', [('파노라마 상의 고스트 이미지 특징을 쓰시오 (25)', ['1. 반대편', '2. 더 높이', '3. 흐림'], '반높흐')])])
docx(os.path.join(SRC, '넘버링', '공통 정리.docx'), '공통 정리', [('홍길동_공통', [('공통 문제 하나를 쓰시오', ['답 하나'], '')])])
open(os.path.join(SRC, '넘버링', '전체 우선순위.pdf'), 'wb').write(b'%PDF-1.4')
docx_real(os.path.join(SRC, '넘버링', '3-4Q 보존 넘버링.docx'))
files = []
for dp, _, fs in os.walk(SRC):
    for f in fs:
        if f == 'manifest.json': continue
        rel = os.path.relpath(os.path.join(dp, f), SRC).replace(os.sep, '/'); files.append({'p': rel, 'src': rel, 'size': 1, 'sha1': 'x' * 40, 'conv': ''})
json.dump({'v': 1, 'files': sorted(files, key=lambda x: x['p'])}, open(os.path.join(SRC, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False)
# 12-08 자료 ↔ JB 연결: 첫 빌드로 자료 문제 id를 얻고 → '총의치 고려사항' 문제를 진짜 GERI4 JB 카드 하나에 맞춘 시험용 lib_jb.json → 다시 빌드
ENV = dict(os.environ, JBL_LIB_JB=os.path.join(T, 'lib_jb.json')); open(ENV['JBL_LIB_JB'], 'w').write('{}')
subprocess.run([PY, '-I', os.path.join(ROOT, 'tools', 'num', 'build_lib.py'), '--src', SRC, '--out', OUT], capture_output=True, text=True, env=ENV)
_PK = J._load_js(os.path.join(J.DOCS, 'packs', 'GERI4.js')); JBC = next(c for c, h in _PK['cards'].items() if re.search(r'data-yrs="[^"]*\d', h[:1600])); JBH = _PK['cards'][JBC]
JBY = sorted({2000 + int(y) if int(y) < 100 else int(y) for y in re.search(r'data-yrs="([^"]*)"', JBH[:1600]).group(1).split()}, reverse=True); JBA = re.search(r'data-aid="([^"]*)"', JBH[:1600]).group(1)
for fn in os.listdir(OUT):
    if fn.startswith('lib.L'):
        for m in re.finditer(r'"id":"(lb:[^"]+)"[^{}]*?"q":"([^"]*)', open(os.path.join(OUT, fn), encoding='utf-8').read()):
            if '총의치' in m.group(2): json.dump({m.group(1): [JBC]}, open(ENV['JBL_LIB_JB'], 'w'))
r = subprocess.run([PY, '-I', os.path.join(ROOT, 'tools', 'num', 'build_lib.py'), '--src', SRC, '--out', OUT], capture_output=True, text=True, env=ENV)
ok(r.returncode == 0, '① build_lib 종료 0' + ('' if r.returncode == 0 else ' — ' + (r.stdout + r.stderr)[-400:]))
LIBJS = open(os.path.join(OUT, 'lib.js'), encoding='utf-8').read(); IDX = json.loads(LIBJS[LIBJS.index('=') + 1:].rstrip().rstrip(';'))
by = {x['path']: x for x in IDX}
g = by.get('넘버링/노인치과학/노인 넘버링(교수별).docx'); rr = by.get('넘버링/임상영상치의학/1순위 영상 넘버링.docx'); cc = by.get('넘버링/공통 정리.docx')
ok(len(IDX) == 4 and g and rr and cc, f'① 자료 4개(PDF는 빼고) {[x["path"] for x in IDX]}')
cs = by.get('넘버링/3-4Q 보존 넘버링.docx')
ok(cs and cs['sid'] == 'CONS4' and cs['t'] == '3-4Q 보존 넘버링' and cs['by'] == '채연', f"① 실제 꼴: 맨 앞 한 칸 표 = 제목·만든 사람 · 줄임말 '보존' → CONS4 {cs and (cs['sid'], cs['t'], cs['by'])}")
ok(cs and [(s['t'], s['prof']) for s in cs['secs']] == [('Endodontic microsurgery', '유연지'), ('기구', '유연지')], f"① 실제 꼴: '1104_유연지pf_' = 교수 · 'X'만 있는 묶음은 빠짐 · 짧은 한 칸 줄 = 같은 교수 소묶음 {cs and [(s['t'], s['prof']) for s in cs['secs']]}")
csd = json.loads(open(os.path.join(OUT, f'lib.{cs["id"]}.js'), encoding='utf-8').read().split(']=', 1)[1].rstrip().rstrip(';')) if cs else {'items': []}
tg = {re.sub(r'<[^>]+>', '', i['q'])[:12]: i['tags'] for i in csd['items']}
tq = lambda w: next((t for k, t in tg.items() if k.startswith(w)), None)
ok(tq('근단절제술') == ['최신기출'] and tq('역충전') == ['옛날기출'] and tq('미세수술') == [], f'① 실제 꼴: 범례(형광펜) → 꼬리표(칠하지 않은 문제는 없음) {tg}')
ok(any(t == ['요약'] and k.startswith('[요약]') for k, t in tg.items()) and len(csd['items']) == 4, f"① 실제 꼴: 머리 밑 긴 한 칸 줄 = '[요약] 묶음' 문제(꼬리표 요약) · 문제 4 {len(csd['items'])}")
ok(g and g['sid'] == 'GERI4' and rr and rr['sid'] == 'RAD' and cc and cc['sid'] == '', '① 과목 = 폴더 이름(노인치과학 → GERI4 · 영상 → RAD · 이름 없음 → 못 정함)')
ok(g and [s['prof'] for s in g['secs']] == ['임영준', '곽재영'] and g['n'] == 4 and g['ns'] == 2, f'① 묶음 교수 · 문제 4 · 스토리 2 {g and [(s["prof"], s["n"]) for s in g["secs"]]}')
ok(rr and '1순위' in rr['pri'], f'① 파일 이름 우선순위 꼬리표 {rr and rr["pri"]}')
D = {}
for x in IDX:
    t = open(os.path.join(OUT, f'lib.{x["id"]}.js'), encoding='utf-8').read(); D[x['id']] = t
gd = json.loads(D[g['id']][D[g['id']].index(']=') + 2:].rstrip().rstrip(';')) if g else {'items': [], 'secs': []}
ok(all(i['id'].startswith('lb:' + g['id'] + ':') for i in gd['items']), '① 문제 id = lb:<자료>:<해시>')
jbi = next((i for i in gd['items'] if i.get('jb')), None)
ok(jbi and jbi['jb'] == [JBC] and set(JBY) <= set(jbi['yrs']) and g.get('njb') == 1, f"① JB 연결: 자료 문제에 jb={jbi and jbi.get('jb')} · 출제 연도 {jbi and jbi['yrs']} ⊇ JB {JBY} · 목록 njb {g.get('njb')}")
P = J._load_js(os.path.join(J.DOCS, 'packs', 'GERI4.js'))
den = next((l['k'] for l in P['lect'] if l.get('prof', '').startswith('임영준')), None); pro = next((l['k'] for l in P['lect'] if l.get('prof', '').startswith('곽재영')), None)
ok([s.get('lk') for s in gd['secs']] == [den, pro], f'① 넣을 강의 추천 = 같은 교수 사이트 강의 {[s.get("lk") for s in gd["secs"]]} ↔ {[den, pro]}')
ok('전체 우선순위.pdf' in r.stdout, '① PDF = 읽지 않음 목록')
INIT = LIBJS + ''.join(D.values())

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 1366, 'height': 900}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        await ctx.add_init_script(INIT)
        await pg.goto(J.HUB_URL + '#/_num/GERI4'); await pg.wait_for_selector('#numv .nm-side', timeout=60000); await pg.wait_for_timeout(1500)
        sb = await pg.evaluate("(()=>{const b=document.querySelector('#numv .nm-si[data-act=lib]');return b?b.innerText.replace(/\\s+/g,' ').trim():null})()")
        ok(sb and '넘버링 자료' in sb and '1' in sb, f'② 사이드바 넘버링 자료 + 배지 {sb!r}')
        n0 = await pg.evaluate("document.querySelectorAll('#numv .nm-it').length")
        await pg.click('#numv .nm-si[data-act=lib]'); await pg.wait_for_selector('#numv .nm-ov [data-lf]', timeout=10000)
        L = await pg.evaluate("""(()=>{const ov=document.querySelector('#numv .nm-ov');return {h:[...ov.querySelectorAll('.nm-lsech')].map(x=>x.innerText.split('\\n')[0].trim()),rows:[...ov.querySelectorAll('[data-lf]')].map(r=>r.dataset.lf),det:!!ov.querySelector('details.nm-lother:not([open])')}})()""")
        ok(L['rows'][:2] == [g['id'], cc['id']] and L['det'], f'② 목록 = 이 과목 → 과목 못 정함 → 다른 과목(접힘) {L}')
        await pg.click(f'#numv .nm-ov [data-lf="{g["id"]}"] [data-lopen].nm-btn'); await pg.wait_for_selector('#numv .nm-ov [data-ls]', timeout=10000); await pg.wait_for_timeout(300)
        S1 = await pg.evaluate("""(()=>{const ov=document.querySelector('#numv .nm-ov');return {secs:[...ov.querySelectorAll('[data-ls]')].map(s=>[s.querySelector('b').innerText,s.querySelector('select').value]),rows:ov.querySelectorAll('[data-li]').length,chk:ov.querySelectorAll('[data-lck]:checked').length,sum:ov.querySelector('[data-lpsum]').innerText}})()""")
        ok([s[1] for s in S1['secs']] == [den, pro] and S1['rows'] == 4 and S1['chk'] == 4, f'② 미리 보기 = 묶음 2(넣을 강의 추천) · 문제 4 모두 고름 {S1}')
        await pg.select_option('#numv .nm-ov [data-lp=prof]', '곽재영'); await pg.wait_for_timeout(200)
        v = await pg.evaluate("document.querySelectorAll('#numv .nm-ov [data-li]').length"); ok(v == 2, f'② 교수 거르기 = 곽재영 묶음 2문제 {v}')
        await pg.click('#numv .nm-ov [data-lpb=vis]'); await pg.wait_for_timeout(100)
        s2 = await pg.evaluate("document.querySelector('#numv .nm-ov [data-lpsum]').innerText"); ok(s2.startswith('고른 문제 2'), f"③ '보이는 것만 고르기' = 2 {s2!r}")
        await pg.click('#numv .nm-ov [data-lpb=go]'); await pg.wait_for_timeout(2500)
        A = await pg.evaluate("""(()=>{const ks=Object.keys(localStorage).filter(k=>k.indexOf('num.i.GERI4.lb:')>=0);return ks.map(k=>JSON.parse(localStorage.getItem(k)))})()""")
        ok(len(A) == 2 and all(a['lec'] == pro and a['k'] == 'word' for a in A), f"③ 넣음 2 · 강의 = 곽재영 강의 · kind word {[(a['lec'], a['k']) for a in A]}")
        st = [a for a in A if '전신' in a['q']]
        ok(st and '전약' in st[0]['st'] and st[0]['src'][0]['lib'] == g['id'], '③ 스토리 그대로 · 출처 = 자료')
        yr = [a for a in A if '유지관리' in a['q']]; ok(yr and yr[0]['yrs'] == [2023], f'③ 연도 그대로 {yr and yr[0]["yrs"]}')
        n1 = await pg.evaluate("document.querySelectorAll('#numv .nm-it').length"); ok(n1 == n0 + 2, f'③ 내 넘버링 문제 {n0} → {n1}')
        tb = await pg.evaluate("(document.querySelector('#toast')||{innerText:''}).innerText")
        ok('되돌리기' in tb and '새 문제 2' in tb, f"③ 알림 = 새 문제 2 · 되돌리기 {tb[:120]!r}")
        # ④ 다시 열기
        await pg.click('#numv .nm-si[data-act=lib]'); await pg.wait_for_selector('#numv .nm-ov [data-lf]', timeout=10000)
        try: await pg.wait_for_function(f"""(()=>{{const r=document.querySelector('#numv .nm-ov [data-lf="{g["id"]}"]');return r&&/넣음/.test(r.innerText)}})()""", timeout=8000)   # 12-08 목록은 자료 파일을 읽은 뒤 한 번 더 그려짐 — 부하 때 그 사이에 읽으면 빈 글(전 과목 검사에서 가끔 FAIL)
        except Exception: pass
        badge = await pg.evaluate(f"""(()=>{{const r=document.querySelector('#numv .nm-ov [data-lf="{g["id"]}"]');return r?r.innerText:''}})()""")
        ok('넣음 2/4' in badge and '나머지 넣기' in badge, f"④ 목록 '넣음 2/4' · 나머지 넣기 {badge[:160]!r}")
        await pg.click(f'#numv .nm-ov [data-lf="{g["id"]}"] [data-lopen].nm-btn'); await pg.wait_for_selector('#numv .nm-ov [data-lp=clr]', timeout=10000); await pg.wait_for_timeout(300)
        pm = await pg.evaluate("document.querySelector('#numv .nm-ov [data-lp=prof]').value"); ok(pm == '곽재영', f'④ 12-10 다시 열면 고른 교수 그대로(거르기 기억) {pm!r}')
        await pg.click('#numv .nm-ov [data-lp=clr]'); await pg.wait_for_selector('#numv .nm-ov [data-ls]', timeout=10000); await pg.wait_for_timeout(200)
        v2 = await pg.evaluate("[document.querySelectorAll('#numv .nm-ov [data-li]').length, document.querySelectorAll('#numv .nm-ov [data-lck]:checked').length]")
        ok(v2 == [2, 2], f"④ '아직 안 넣은 문제' = 남은 2 {v2}")
        jc = await pg.evaluate("(()=>{const r=[...document.querySelectorAll('#numv .nm-ov [data-li]')].find(x=>x.innerText.indexOf('총의치')>=0);return r?r.innerText.replace(/\\s+/g,' '):''})()")
        ok('JB 기출' in jc and str(JBY[0]) in jc, f"④ JB와 같은 문제 = 'JB 기출' 칩 + 출제 연도 {JBY[0]} {jc[:120]!r}")
        await pg.select_option('#numv .nm-ov [data-lp=stt]', 'have'); await pg.wait_for_timeout(200)
        v3 = await pg.evaluate("[document.querySelectorAll('#numv .nm-ov [data-li]').length, document.querySelectorAll('#numv .nm-ov [data-lck]:disabled').length, (document.querySelector('#numv .nm-ov [data-li]')||{innerText:''}).innerText]")
        ok(v3[0] == 2 and v3[1] == 2 and '이미 넣음' in v3[2], f"④ '이미 넣은 문제' = 고를 수 없음 {v3[:2]}")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        # ⑤ 같은 문제(직접 만든 문제 · 스토리 없음) + 뺀 문제
        NS = await pg.evaluate("(()=>{const k=Object.keys(localStorage).find(k=>k.indexOf('num.i.GERI4.lb:')>=0);return k.slice(0,k.indexOf('num.i.'))})()")
        sid_ = await pg.evaluate(f"""(()=>{{const t=Date.now(),id='u:test1';localStorage.setItem('{NS}num.i.GERI4.'+id,JSON.stringify({{id,k:'user',lec:'',q:'<p>노인 무치악 환자 총의치 고려사항을 쓰시오</p>',a:'<p>x</p>',st:'',note:'',tags:[],yrs:[],src:[{{t:'user',s:'GERI4',lab:'직접'}}],o:999,c:t,u:t}}));
            const k=Object.keys(localStorage).find(k=>k.indexOf('num.i.GERI4.lb:')>=0&&localStorage.getItem(k).indexOf('전신')>=0);const r=JSON.parse(localStorage.getItem(k));r.del=1;r.u=t;localStorage.setItem(k,JSON.stringify(r));return r.id}})()""")
        await pg.reload(); await pg.wait_for_selector('#numv .nm-side', timeout=60000); await pg.wait_for_timeout(1500)
        await pg.click('#numv .nm-si[data-act=lib]'); await pg.wait_for_selector('#numv .nm-ov [data-lp=clr]', timeout=10000); await pg.wait_for_timeout(300)   # 12-10 닫을 때 보던 자료 창(거르기 '이미 넣은 문제') 그대로 다시 열림
        sm = await pg.evaluate("document.querySelector('#numv .nm-ov [data-lp=stt]').value"); ok(sm == 'have', f'④ 12-10 새로고침 뒤에도 그 자료 창·거르기 그대로 {sm!r}')
        await pg.click('#numv .nm-ov [data-lp=clr]'); await pg.wait_for_selector('#numv .nm-ov [data-ls]', timeout=10000); await pg.wait_for_timeout(300)
        ch = await pg.evaluate("[...document.querySelectorAll('#numv .nm-ov [data-li]')].map(r=>r.innerText.replace(/\\s+/g,' '))")
        ok(any('겹침: 같은 문제 → 출처 연결·스토리 채움' in c for c in ch) and any('겹침: 뺀 문제 → 다시 넣기' in c for c in ch), f'⑤ 같은 문제 = 출처 연결·스토리 채움 · 뺀 문제 = 다시 넣기 {[c[-40:] for c in ch]}')
        await pg.click('#numv .nm-ov [data-lpb=go]'); await pg.wait_for_timeout(2500)
        u1 = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.u:test1'))")
        ok(u1 and '지구교' in u1['st'] and any(z.get('lib') == g['id'] for z in u1['src']), '⑤ 같은 문제 = 빈 스토리 채움 + 자료 출처 연결(따로 넣지 않음)')
        ok(u1 and any(z['t'] == 'jb' and z['id'] == JBA for z in u1['src']) and set(JBY) <= set(u1['yrs']), f"⑤ JB와 같은 자료 문제 = JB 출처(aid)·출제 연도도 붙음 {u1 and u1['yrs']}")
        mf = await pg.evaluate("(()=>{const ks=Object.keys(localStorage).filter(k=>k.indexOf('num.i.GERI4.lb:')>=0);return ks.map(k=>JSON.parse(localStorage.getItem(k))).filter(r=>r.q.indexOf('무교두')>=0)})()")
        ok(len(mf) == 1 and not any(z['t'] == 'jb' for z in mf[0]['src']), '⑤ JB 연결이 없는 자료 문제 = JB 출처 없음')
        bk = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.{sid_}'))"); ok(bk and not bk.get('del'), '⑤ 뺀 문제 = 다시 넣음')
        n2 = await pg.evaluate("Object.keys(localStorage).filter(k=>k.indexOf('num.i.GERI4.lb:')>=0).length"); ok(n2 == 3, f'⑤ 자료 문제 = 3(같은 문제 1은 따로 넣지 않음) {n2}')
        # ⑥ 되돌리기
        ut = await pg.evaluate("(()=>{const b=document.querySelector('#toast .tact');const t=document.querySelector('#toast').innerText;if(b&&b.innerText.trim()==='되돌리기')b.click();return t})()"); await pg.wait_for_timeout(2000)
        ok('되돌리기' in ut and '출처 연결 1' in ut and '다시 넣음 1' in ut, f'⑤ 알림 = 새 문제 · 다시 넣음 · 출처 연결(빈 스토리 채움) {ut[:140]!r}')
        u2 = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.u:test1'))"); bk2 = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.{sid_}'))")
        n3 = await pg.evaluate("Object.keys(localStorage).filter(k=>k.indexOf('num.i.GERI4.lb:')>=0).length")
        ok(u2 and u2['st'] == '' and bk2 and bk2.get('del') and n3 == 2, f'⑥ 되돌리기 = 넣기 전 그대로(스토리 빈칸 · 뺀 문제 · 자료 문제 2) {n3}')
        # 이미 넣어 둔 자료 문제(JB 출처 없이 넣은 옛 기록)도 과목을 열면 JB 출처·연도가 붙음(libJbSync)
        lid = jbi['id'] if jbi else ''
        await pg.evaluate(f"""(()=>{{const t=Date.now()-5000;localStorage.setItem('{NS}num.i.GERI4.{lid}',JSON.stringify({{id:'{lid}',k:'word',lec:'',q:'<p>노인 무치악 환자 총의치 고려사항을 쓰시오 (24,22)</p>',a:'<p>x</p>',st:'',note:'',tags:[],yrs:[2024,2022],src:[{{t:'word',s:'GERI4',id:'{lid}',lib:'{g['id']}',lab:'넘버링 자료',yrs:[2024,2022]}}],o:500,c:t,u:t}}))}})()""")
        # ⑦ 새로고침 뒤 · 넣은 문제 고치기
        await pg.reload(); await pg.wait_for_selector('#numv .nm-side', timeout=60000); await pg.wait_for_timeout(1500)
        await pg.wait_for_timeout(3500)
        sy = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.{lid}'))")
        ok(sy and any(z['t'] == 'jb' and z['id'] == JBA for z in sy['src']) and set(JBY) <= set(sy['yrs']), f"⑦ 옛 기록(자료 문제)도 열면 JB 출처·연도 맞춤 {sy and sy['yrs']}")
        n4 = await pg.evaluate("document.querySelectorAll('#numv .nm-it').length"); ok(n4 == n0 + 3, f'⑦ 새로고침 뒤 문제 {n4} = 처음 {n0} + 자료 2 + 직접 만든 시험 문제 1')
        # ⑧ 12-10 B-6 자료가 이어 둔 JB 연결이 틀렸을 때 — 미리 보기 'JB 기출' 알약 → 나란히 보기 → '이 기출과 다른 문제임' = 연결 끊김(내 기기 결정) · 연도도 자료 연도로 · 이미 넣은 문제의 JB 출처·연도도 빠짐
        await pg.click('#numv .nm-si[data-act=lib]'); await pg.wait_for_timeout(1200)
        if await pg.evaluate("!!document.querySelector('#numv .nm-ov [data-lf]')"): await pg.click(f'#numv .nm-ov [data-lf="{g["id"]}"] [data-lopen].nm-btn'); await pg.wait_for_timeout(600)
        await pg.select_option('#numv .nm-ov [data-lp=stt]', ''); await pg.wait_for_timeout(300)
        row = f'#numv .nm-ov [data-li="{lid}"]'
        await pg.click(row + ' [data-ljb]'); await pg.wait_for_selector('#numv .nm-ov [data-ljbp] [data-ova=jbcut]', timeout=8000)
        SH = os.path.join(ROOT, 'work', '_tmp', 'num1210'); os.makedirs(SH, exist_ok=True); await pg.screenshot(path=os.path.join(SH, 'lib_jbpair_1366.png'))
        await pg.click('#numv .nm-ov [data-ljbp] [data-ova=jbcut]'); await pg.wait_for_timeout(1200)
        cj = await pg.evaluate(f"(()=>{{const r=document.querySelector('{row}');return r?[!!r.querySelector('[data-ljb]'),r.innerText.replace(/\\s+/g,' ')]:null}})()")
        sy2 = await pg.evaluate(f"JSON.parse(localStorage.getItem('{NS}num.i.GERI4.{lid}'))")
        dpx = await pg.evaluate(f"(JSON.parse(localStorage.getItem('{NS}num.x.GERI4')||'{{}}').dp||{{}})")
        ok(cj and not cj[0] and str(JBY[0]) not in cj[1].split('JB')[0] and not any(z['t'] == 'jb' for z in sy2['src']) and sy2['yrs'] == [2024, 2022] and any(v.get('k') == 'diff' for k, v in dpx.items() if lid in k), f"⑧ '이 기출과 다른 문제임' = JB 칩·연도 빠짐 · 넣은 문제 JB 출처 빠짐 · 결정 기억 {cj and cj[1][:80]!r} {sy2['yrs']}")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        await pg.set_viewport_size({'width': 393, 'height': 800}); await pg.click('#numv [data-act=lib]') if await pg.evaluate("!!document.querySelector('#numv .nm-empty [data-act=lib]')") else None
        await pg.evaluate("(()=>{const b=document.querySelector('#numv .nm-si[data-act=lib]');if(b)b.click()})()"); await pg.wait_for_timeout(800)
        if await pg.evaluate("!!document.querySelector('#numv .nm-ov [data-lf]')"):
            await pg.click(f'#numv .nm-ov [data-lf="{g["id"]}"] [data-lopen].nm-btn'); await pg.wait_for_timeout(600)
        if await pg.evaluate("!!document.querySelector('#numv .nm-ov [data-lp=stt]')"):
            await pg.select_option('#numv .nm-ov [data-lp=stt]', ''); await pg.wait_for_timeout(200)
        wx = await pg.evaluate("(()=>{const ov=document.querySelector('#numv .nm-ov .nm-dlg');return ov?[ov.scrollWidth,ov.clientWidth,document.documentElement.scrollWidth]:null})()")
        ok(wx and wx[0] <= wx[1] + 1 and wx[2] <= 393 + 1, f'⑦ 폰 393px 미리 보기 가로 넘침 0 {wx}')
        ok(not errs, f'⑦ 콘솔 오류 0 {errs[:3]}')
        await b.close()
asyncio.run(main())
shutil.rmtree(T, ignore_errors=True)
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
sys.exit(1 if F else 0)
