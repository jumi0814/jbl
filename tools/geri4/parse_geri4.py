import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); import jblpaths as J
"""GERI4 JB 분해(11-16 Q4 JB 단계) — parse(ed, n) → 블록 [{'ed','sec','prof','num','pg','pg2','lines','lp'}]
판(ed): '26'·'25'·'24'·'23' = 4Q JB(work/jb/GERI4_20YY — 판 해 = 파일 해 · 최신 시험 해 = 판 해 - 1)
구조(보고 work/GERI4/jb/R_JB_GERI4.md 1절):
  25판 = 연도 칸 '2024-4Q'·'2023-4Q'·'2022-4Q' + 교수 머리 '[이재일 pf]'·'[김성민pf]'(번호는 칸 안에서 교수가 바뀌어도 이어짐)
  24판·23판 = 연도 칸 '<23년도 기출>'… + 교수 머리 '<조영단 pf>' + 맨 뒤 '<과거 외과 모음>'(교수 '<김성민pf>'·'<명훈pf>'마다 번호 새로 — sec '외과모음·김성민'·'외과모음·명훈')
문항 = 칸 안 'N. …'·'★2. …'·'★ 1. …'(직전 번호 + 1 · 앞 문항의 답·참고·해설 줄 뒤이거나 앞 블록이 '미복원'·'n번 중복복원'·'21년도 n번과 동일' 같은 자리 줄) · 'N-1.'(24판 2023 칸 21-1 · 22·21 칸 14-1 · 23판 22 칸 14-1·17-1 · 21 칸 14-1 = 따로 블록 'N-1')
해설·답 안의 번호 줄(RULES 0-1) = NOTQ · JB 번호 건너뜀 = GAP(23판 2020 칸 7 → 9 — 8번 없음)"""
import re, json
BASE = J.JBX
def jbdir(ed): return f'{BASE}GERI4_20{ed}'
def rd(p): return open(p, 'rb').read().decode('utf-8', 'replace').replace('\r', '').replace('\x02', '-')   # 11-16 JBV: pdfium '\x02' = 줄 끝 하이픈 — 이 판들의 3곳(25판 p.3 'age-dependent' · p.13·24판 p.3 'non-infectous')은 쪽 그림에 '-'가 보이는 진짜 하이픈 → 지우지 않고 '-'(JB 글자 불변)
def load(ed, n):
    lines = []
    for i in range(1, n + 1):
        t = rd(f'{jbdir(ed)}/{i}.txt'); first = True
        for l in t.split('\n'):
            if '무단인쇄' in l: continue
            if ed == '26' and first and l.strip() == '노인치과학': continue   # 12-08 26판: 쪽마다 머리 '노인치과학' 다음 쪽 번호
            if first and re.fullmatch(r'\s*\d{1,3}\s*', l): first = False; continue   # 쪽 번호(25판 1~18 · 24판 77~96 · 23판 115~133)
            if l.strip(): first = False
            lines.append((i, l.rstrip()))
    return lines
SEC25 = re.compile(r'^\s*(20\d\d)\s*-\s*4Q\s*$')                     # 25판 '2024-4Q'
SEC24 = re.compile(r'^\s*<\s*(\d\d)\s*년도\s*기출\s*>\s*$')          # 24·23판 '<23년도 기출>'
OLD = re.compile(r'^\s*<\s*과거\s*외과\s*모음\s*>\s*$')               # 24·23판 '<과거 외과 모음>'
PROF = re.compile(r'^\s*[\[<]\s*([가-힣]{2,3})\s*pf\s*[\]>]\s*$')    # '[이재일 pf]'·'[김성민pf]'·'<조영단 pf>'·'<명훈pf>'
PROF26 = re.compile(r'^\s*\[\s*([가-힣]{2,3})\s*(?:pf|교수님)\s*\]\s*(:.*)?$')   # 26판 '[이재일 pf]: 은퇴하셔서 문제 기재 및 답안만'(머리 뒤 덧말 — 다음 줄들은 문항 전이라 버림) · 12-11 고친 26판(261210 수정) 2024 칸 '[유연지 교수님]'
QL = re.compile(r'^★?\s*(\d{1,2})\s*[.．]\s*(\S.*)?$')
SUBL = re.compile(r'^★?\s*(\d{1,2})\s*-\s*(\d)\s*[.．]\s*\S')
ANSZ = re.compile(r'^\s*\[?답\]?\s*[:：)]|^\s*답\s*$|^\s*해설\s*[:：)]?|^\s*(참고|참조)\s*[:：]')
SLOT = re.compile(r'미복원|중복\s*복원|복원\s*오류|번과\s*동일')   # 자리 줄(답 없이 다음 번호가 바로 옴)
# 해설·답 안의 번호 줄(직전 번호 + 1이라 문항처럼 보이는 것 — RULES 0-1) — (판, 칸, 쪽, 줄 앞글)
NOTQ = {('24', '2021', 12, '4. 동맥 경화'), ('23', '2021', 9, '4. 동맥 경화'),   # 21 칸 류인철 3번 '치주인대 노화시 특징 10개' 답 '1. 인대의 주섬유 … 10. 치근면 근처 상피잔사 감소'의 4번
        ('24', '외과모음·김성민', 17, '2. 비언어적인'), ('23', '외과모음·김성민', 16, '2. 비언어적인'),   # 외과 모음 김성민 1번 답 '<노화에 따른 인지기능의 변화> 1. … 2. 비언어적인 … 3. 경험으로'의 2번
        ('26', '2025', 7, '2. Chemomechanical')}   # 12-11 고친 26판 2025 칸 [유연지 pf] 1번 답 '1. Prevention 2. Chemomechanical 3. … 4. …'의 2번
GAP = {('23', '2020', 9)}   # 23판 20 칸: 7(류인철 오연성 폐렴) 다음이 9(곽재영 교합고경) — 8번 없음(쪽 그림 p.14·15 확인)
def notq(ed, sec, pg, s): return any(k[:3] == (ed, sec, pg) and s.startswith(k[3]) for k in NOTQ)
def parse(ed, n):
    L = load(ed, n); blocks = []; cur = None; sec = None; prof = ''; last = 0; inans = False; old = False
    for idx, (pg, l) in enumerate(L):
        s = l.strip()
        m = SEC25.match(s) if ed in ('25', '26') else SEC24.match(s)
        if m:
            sec = m.group(1) if ed in ('25', '26') else '20' + m.group(1); old = False; prof = ''; cur = None; last = 0; inans = False; continue
        if ed not in ('25', '26') and OLD.match(s): sec = '외과모음'; old = True; prof = ''; cur = None; last = 0; inans = False; continue
        mp = (PROF26 if ed == '26' else PROF).match(s)
        if mp and sec:
            prof = mp.group(1); cur = None; inans = False
            if old: sec = f'외과모음·{prof}'; last = 0   # 외과 모음은 교수마다 번호 새로
            if ed == '26' and (sec == '2025' or prof == '유연지'): last = 0   # 12-08 26판 2025 칸: 교수마다 번호 새로(1~5) — 번호 = '<교수> <n>'(칸 안 번호가 겹침) · 12-11 고친 26판: 2024 칸 끝 '[유연지 교수님]'도 1번부터(3Q JB에서 가져온 문항 — 칸 번호 30 뒤에 1)
            continue
        if not sec: continue
        slot = cur is not None and len([x for x in cur['lines'] if x.strip()]) <= 3 and bool(SLOT.search(' '.join(cur['lines'])))
        ms = SUBL.match(s)
        if ms and cur is not None and (inans or slot):
            a, b = int(ms.group(1)), ms.group(2)
            if a == last:   # 'N-1.' = 따로 블록(앞 번호의 딸린 문항 · 해설에 붙인 옛 판 문항)
                cur = {'ed': ed, 'sec': sec, 'prof': prof, 'num': f'{a}-{b}', 'pg': pg, 'pg2': pg, 'lines': [l], 'lp': [pg], 'sub': True}
                blocks.append(cur); inans = False; continue
        mq = QL.match(s)
        if mq and not SUBL.match(s):
            nn = int(mq.group(1))
            okn = nn == last + 1 or (ed, sec, nn) in GAP
            if okn and (cur is None or inans or slot) and not notq(ed, sec, pg, s):
                cur = {'ed': ed, 'sec': sec, 'prof': prof, 'num': (f'{prof} {nn}' if (ed, sec) == ('26', '2025') or (ed == '26' and prof == '유연지') else str(nn)), 'pg': pg, 'pg2': pg, 'lines': [l], 'lp': [pg]}
                blocks.append(cur); inans = False; last = nn; continue
        if cur is not None:
            cur['lines'].append(l); cur['lp'].append(pg); cur['pg2'] = pg
            if ANSZ.match(s): inans = True
    for x in blocks:   # 블록 끝의 빈 줄 정리(글자는 그대로)
        while len(x['lines']) > 1 and not x['lines'][-1].strip(): x['lines'].pop(); x['lp'].pop()
        x['pg2'] = x['lp'][-1]
    return blocks
NP = {'26': 20, '25': 18, '24': 20, '23': 19}   # 12-08 26판(2026 4Q JB — 2025·2024·2023·2022 칸 · 2025 칸은 교수마다 번호 새로)

# ---------- 12-10 3Q JB 판(유연지 '노인환자의 치아경조직 질환의 진단과 치료' — 26 4Q로 옮겨 옴 · guide/handoff/GERI4_HARD_BRIEF.md) ----------
# 26판 4Q JB 멘트 "4 쿼터의 명훈 교수님과 3 쿼터의 유연지 교수님 강의가 서로 교환되었습니다. 그렇기에 … 유연지 교수님 파트 문제를 3 쿼터 JB 에서 가져왔습니다."
#   (12-10) 받은 4Q 26판(20쪽)엔 그 문제가 없어 3Q JB에서 직접 → (12-11 고친 26판엔 Y07·Y01이 실림 — 그 둘은 4Q 블록이 앞면 · 3Q 판은 다른 판본 · 백승호 22~19는 3Q 판만): 판 코드 'NNq3'(화면 '3Q JB NN판' — subject.ED_LABEL) · 3Q 사이트(docs/3q · tools/geri)의 Y01~Y07과 같은 블록만
#   23q3·24q3·25q3 = work/jb/GERI_20YY(3Q 추출본 — cloud-materials work/jb/GERI_*) 를 3Q 분해기 tools/geri/parse_geri.py 그대로(읽기만 · 3Q 규칙: 23·24판은 학번 칸 · 괄호 학번)
#   26q3 = 3Q 26판(2026 3Q JB) — 추출본이 없어 tools/geri4/jbq3_26.json(3Q 보관 팩 카드 글 — 원본 쪽 그림과 대조)
Q3 = {'26q3': 21, '25q3': 16, '24q3': 24, '23q3': 26}   # 3Q 판 → 쪽 수(3Q assemble NPAGES)
Q3KEEP = {('25q3', '2024', '1', '유연지'),   # Y01 3Q 판(12-11부터 정식 = 4Q 26판) · 아래는 백승호(전임) 칸 — 24판 2022·2021 칸 · 23판 2022·2021·2020 칸
          ('24q3', '2022', '1'), ('24q3', '2022', '2'), ('24q3', '2022', '3'), ('24q3', '2022', '4'), ('24q3', '2022', '5'), ('24q3', '2022', '6'), ('24q3', '2021', '1'), ('24q3', '2021', '2'),
          ('23q3', '2022', '23'), ('23q3', '2022', '24'), ('23q3', '2022', '25'), ('23q3', '2022', '26'), ('23q3', '2022', '27'), ('23q3', '2022', '28'),
          ('23q3', '2021', '25'), ('23q3', '2021', '26'), ('23q3', '2020', '22'), ('23q3', '2020', '23'), ('23q3', '2020', '24')}
Q3PROF = {'24q3': '백승호', '23q3': '백승호'}   # 24·23판 칸 머리 '[백승호 교수님]'(3Q parse 블록 prof — 들일 때 확인)
_P3 = None
def _p3():
    global _P3
    if _P3 is None:
        import importlib.util as _iu
        f_ = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'geri', 'parse_geri.py')
        sp_ = _iu.spec_from_file_location('_parse_geri_q3', f_); _P3 = _iu.module_from_spec(sp_); sp_.loader.exec_module(_P3)
    return _P3
def q3dir(ed): return f'{BASE}GERI_20{ed[:2]}'
def parse_q3(ed):
    """3Q 판 블록 중 Q3KEEP만 — 블록 꼴은 4Q parse와 같게('ed'를 'NNq3'로 · 'lp' = 줄마다 쪽)"""
    if ed == '26q3':
        src = json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'jbq3_26.json'), encoding='utf-8'))
        return [{'ed': ed, 'sec': b['sec'], 'prof': b['prof'], 'num': str(b['num']), 'pg': b['pg'], 'pg2': b['pg2'], 'lines': list(b['lines']), 'lp': [b['pg']] * len(b['lines']), 'q3': True} for b in src['blocks']]
    if not _os.path.exists(f'{q3dir(ed)}/1.txt'): raise SystemExit(f'GERI4 3Q 판 {ed}: {q3dir(ed)} 없음 — 클라우드면 sh tools/cloud_materials.sh GERI (3Q 추출본 work/jb/GERI_20YY)')
    out = []
    for x in _p3().parse(ed[:2], Q3[ed]):
        k3 = (ed, x['sec'], str(x['num']))
        if not ((k3 + (x['prof'],)) in Q3KEEP or (k3 in Q3KEEP and x['prof'] == Q3PROF.get(ed))): continue
        ls = list(x['lines'])
        while len(ls) > 1 and not ls[-1].strip(): ls.pop()
        out.append({'ed': ed, 'sec': x['sec'], 'prof': x['prof'], 'num': str(x['num']), 'pg': x['pg'], 'pg2': x['pg2'], 'lines': ls, 'lp': [x['pg']] * len(ls), 'q3': True})
    got = {(b['ed'], b['sec'], b['num']) for b in out}; want = {k[:3] for k in Q3KEEP if k[0] == ed}
    assert got == want, ('3Q 판 블록이 다름', ed, sorted(want - got), sorted(got - want))
    return out
if __name__ == '__main__':
    allb = {}
    for ed, n in NP.items():
        b = parse(ed, n); allb[ed] = b
        cnt = {}
        for x in b: cnt.setdefault(x['sec'], []).append(x['num'])
        print(f'=== {ed}판: {len(b)} blocks')
        for s_, nums in cnt.items(): print(f'  {s_}: {len(nums)} {nums}')
        if '-v' in _sys.argv:
            for x in b: print(f"   {x['sec']}|{x['prof'][:3]:3}|{x['num']:>4}|p{x['pg']:<2}-{x['pg2']:<2}| {x['lines'][0][:60]}")
    for ed in Q3:   # 12-10 3Q 판(유연지·백승호 치아경조직 블록만)
        b = parse_q3(ed); print(f'=== {ed}(3Q 판): {len(b)} blocks', [(x['sec'], x['num'], x['prof'], x['pg']) for x in b])
