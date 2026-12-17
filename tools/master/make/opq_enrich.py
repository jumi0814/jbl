#!/usr/bin/env python3
"""사용자가 준 오규영 사진 퀴즈(oral_pathology_quiz_별표.html)에 병소별 핵심을 채운다(12-16).

    python3 tools/master/make/opq_enrich.py <받은 html> <작업 폴더(in/·out/·review/)> <내보낼 html>

- 틀·사진·단축키·저장 키는 받은 그대로. 문항 번호(Q01…)도 그대로라 앎·애매·모름·별표 기록이 이어진다.
- 정답 칸: 병소 한눈표(out/les_<KEY>.json — 원고 검수판)의 정의·임상·영상·조직·치료 + 🔑 + 감별,
  그 사진 쪽의 '볼 것'(out/pic_<KEY>.json + 최종 검토 고침), JB 기출(문제 원문 · 답 원문 · 연도 · 그때 교수).
  받은 '강조 문구(자동 추출)'는 접는 칸에 그대로 남긴다.
- 사진이 없는 26 자료 병소는 단서 → 이름 문항으로 끝에 더한다(Q65~). 26 자료 밖 옛 기출 병소는 맨 끝 참고 목록.
"""
import base64, html, io, json, os, re, sys, unicodedata
from PIL import Image

SRC, B, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
L = lambda p, d=None: json.load(open(B + p, encoding='utf-8')) if os.path.exists(B + p) else d
KEYS = ['IMM', 'INFX', 'SOFT', 'BNT', 'ODT']
LES, CLUES = {}, {}
for k in KEYS:
    d = L(f'out/les_{k}.json')
    for x in d['lesions']:
        LES[x['id']] = dict(x, k=k)
    for c in d['clues']:
        CLUES.setdefault(c.get('les'), []).append(c)
# 병소 한눈표 고침(12-16 검토 — 병리 총정리 compose.py도 같은 파일을 읽음): {"les","field","set"|"add"} · {"les","clue"}
HERE = os.path.dirname(os.path.abspath(__file__))
LESFIX = json.load(open(os.path.join(HERE, 'review', 'fix_les.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, 'review', 'fix_les.json')) else []
for e in LESFIX:
    x = LES.get(e.get('les'))
    if not x or not e.get('field'):
        continue
    f = e['field']
    if f == 'key':
        if e.get('set') is not None:
            x['key'] = e['set'] if isinstance(e['set'], list) else [e['set']]
        if e.get('add'):
            x['key'] = (x.get('key') or []) + ([e['add']] if isinstance(e['add'], str) else e['add'])
    else:
        if e.get('set') is not None:
            x[f] = e['set']
        if e.get('add'):
            if isinstance(e['add'], list):
                x[f] = list(x.get(f) or []) + [b for b in e['add'] if b not in (x.get(f) or [])]
            else:
                x[f] = ((x.get(f) or '').rstrip() + ' · ' + e['add']).strip(' ·')
# 사진 p.35 = 칸디다증 조직 공통(형태 구분 없음) — 한 형태에 붙이지 않게 따로 묶음(검토 12-16)
_t = LES['INFX-L20']
LES['INFX-X01'] = dict(id='INFX-X01', k='INFX', name='Candidiasis', ko='칸디다증 — 조직(세 임상 형태 공통)',
                       key=['부전각화층에 균사 침입', 'PAS 자홍색', '기회감염'],
                       **{'def': 'Candida albicans — 공생체가 숙주 면역 저하 시 기회감염 · 진균의 기회감염 중 {r:가장 먼저 & 가장 흔하게} · Superficial infection · 원인: {r:항생제 장기 복용} · {r:전신 스테로이드 사용} · {r:HIV 감염} · 항암치료 · 만성 구강건조증 · 쇼그렌 증후군 · 당뇨병 · {r:야간 의치사용}',
                          'clin': '임상 형태 3: 급성 위막성(Thrush) · 위축성(홍반성) · 만성 증식성(칸디다 백반증)',
                          'histo': _t['histo'], 'ddx': '', 'jb': ['X02']})
JB = {}
for f in os.listdir(B + 'in'):
    m = re.fullmatch(r'jb_OPATH_(\w+)\.json', f)
    if m:
        for j in L('in/' + f):
            JB[(m.group(1), j['id'])] = j
# 사진 기록 + 최종 검토 고침(compose.py PICFIX·PICREV와 같은 것)
PICFIX = {'ODT-10a': dict(see=''), 'INFX-27a': dict(name='매독(Syphilis) — 슬라이드에서 이기 매독 · 점막반(mucous patch) 글 옆에 놓인 사진')}
PREV = {}
for n in ['OPATH_pic', 'OPATH_lead']:
    for e in L(f'review/fix_{n}.json', []) or []:
        if e.get('pic') and e.get('set'):
            PREV.setdefault(e['pic'], {}).update(e['set'])
PICS = {}
for k in KEYS:
    for p in L(f'out/pic_{k}.json')['pics']:
        p.update(PICFIX.get(p['id'], {}))
        p.update(PREV.get(p['id'], {}))
        p.update({e['field']: e['set'] for e in LESFIX if e.get('pic') == p['id'] and e.get('set') is not None})
        PICS.setdefault((k, p['page']), []).append(p)

PDF = {'면역매개점막질환': 'IMM', '감염성 구강점막질환': 'INFX', '구강점막의 종창성 병소': 'SOFT', '비치성 악골종양': 'BNT', 'odontogenic tumor': 'ODT'}
# 문항 → 병소(사진 쪽과 정답 제목으로 하나하나 맞춤)
QMAP = {
    'Q01': ['INFX-L13'], 'Q02': ['INFX-L15'], 'Q03': ['IMM-L09', 'IMM-L10'], 'Q04': ['INFX-L12'], 'Q05': ['SOFT-L14'], 'Q06': ['SOFT-L02'],
    'Q07': ['INFX-L06', 'INFX-L07'], 'Q08': ['ODT-L04'], 'Q09': ['BNT-L01'], 'Q10': ['IMM-L12'], 'Q11': ['SOFT-L09'], 'Q12': ['INFX-L05'],
    'Q13': ['SOFT-L11'], 'Q14': ['INFX-X01'], 'Q15': ['INFX-L04'], 'Q16': ['INFX-L09', 'INFX-L10'], 'Q17': ['SOFT-L05'], 'Q18': ['SOFT-L10'],
    'Q19': ['INFX-L21', 'INFX-L22', 'INFX-L23', 'INFX-L24'], 'Q20': ['INFX-L08'], 'Q21': ['IMM-L15'], 'Q22': ['BNT-L05'], 'Q23': ['SOFT-L08'],
    'Q24': ['BNT-L03'], 'Q25': ['IMM-L06'], 'Q26': ['INFX-L25'], 'Q27': ['INFX-L14'], 'Q28': ['ODT-L01'], 'Q29': ['IMM-L07'], 'Q30': ['ODT-L02'],
    'Q31': ['BNT-L09'], 'Q32': ['BNT-L04'], 'Q33': ['IMM-L14'], 'Q34': ['IMM-L02', 'IMM-L01'], 'Q35': ['ODT-L05'], 'Q36': ['INFX-L20'],
    'Q37': ['SOFT-L13'], 'Q38': ['INFX-L17', 'INFX-L16'], 'Q39': ['BNT-L07'], 'Q40': ['IMM-L16'], 'Q41': ['SOFT-L04'], 'Q42': ['BNT-L08'],
    'Q43': ['SOFT-L07'], 'Q44': ['SOFT-L01'], 'Q45': ['ODT-L03'], 'Q46': ['IMM-L17'], 'Q47': ['BNT-L06'], 'Q48': ['ODT-L07'], 'Q49': ['IMM-L04'],
    'Q50': ['INFX-L18', 'INFX-L19'], 'Q51': ['SOFT-L06'], 'Q52': ['IMM-L06', 'IMM-L07'], 'Q53': ['SOFT-L03'], 'Q54': ['ODT-L01'], 'Q55': ['SOFT-L12'],
    'Q56': ['IMM-L08'], 'Q57': ['ODT-L06'], 'Q58': ['IMM-L11'], 'Q59': ['ODT-L08'], 'Q60': ['INFX-L02', 'INFX-L03'], 'Q61': ['INFX-L01'],
    'Q62': ['BNT-L02'], 'Q63': ['IMM-L03'], 'Q64': ['INFX-L01'],
}
# 같은 병소의 다른 사진 문항(사진·조직만 보는 문항은 병소 칸을 줄여 보여 줌)
H3FIX = {
    'Q16': '콕사키 바이러스 감염 — 헤르판지나 Herpangina · 수족구병 Hand-foot-and-mouth disease',
    'Q19': '위축성(홍반성) 칸디다증 Atrophic candidiasis — 의치구내염 · 구각염 · 정중마름모꼴설염',
    'Q20': '전염성 단핵구증 Infectious mononucleosis (EBV)',
    'Q38': '매독 Syphilis — 이기 매독 점막반(mucous patch)',
    'Q41': '주변성골화섬유종 Peripheral ossifying fibroma',
    'Q50': '매독 Syphilis — 삼기 매독 고무종(gumma) · 선천 매독(허친슨 전치 · 상실형 대구치 mulberry molar)',
    'Q52': '편평태선 Lichen planus — 면역형광(섬유소원 shaggy pattern)',
    'Q55': '괴사성타액선화생 Necrotizing sialometaplasia',
    'Q60': '재발성 단순 헤르페스 감염 Recurrent herpes simplex infection — 구순 · 구내',
    'Q61': '단순 헤르페스바이러스 HSV — 조직 소견',
    'Q25': '편평태선 Lichen planus — 망상형(reticular) · 조직',
    'Q29': '편평태선 Lichen planus — 미란형(erosive) · 조직',
    'Q57': '치아종 Odontoma — 복잡(complex) · 복합(compound)',
}
ORIGFIX = {   # (받은 줄, 바꿀 줄) — 받은 강조 문구가 틀린 말로 읽히는 곳만(검토 12-16)
    'Q10': [('<li>유전성</li>', '<li>cf. 유전성 수포성 표피박리증 = 자가면역 아님 · 소아(EBA와 반대)</li>')],
    'Q34': [('<li>베체트 증후군</li>', '<li>(연관 전신질환) 베체트 증후군</li>')],
    'Q49': [('<li>베체트 증후군</li>', '<li>(연관 전신질환) 베체트 증후군</li>')],
    'Q63': [('<li>베체트 증후군</li>', '<li>(연관 전신질환) 베체트 증후군</li>')],
    'Q24': [('<li>직세포에 의해 형성된 비정상적인 유골(osteoid) 또는</li><li>골조직이 관찰되어야 함</li>',
             '<li>다른 육종과의 감별점: 악성 결합조직세포에 의해 형성된 비정상적인 유골(osteoid) 또는 골조직이 관찰되어야 함</li>')],
}
FOCUS = {'Q14': 'histo', 'Q61': 'histo', 'Q52': 'histo', 'Q54': 'histo'}
FIELDS = [('def', '정의·원인'), ('kw', '키워드(슬라이드)'), ('clin', '임상'), ('radio', '영상'), ('histo', '조직'), ('dx', '진단'), ('tx', '치료·예후')]


def esc(s):
    return html.escape(s or '', quote=False)


def mk(s):
    """원고 강조 {r:…} → 빨간 굵은 글씨."""
    s = esc(s)
    for _ in range(3):
        s = re.sub(r'\{r:([^{}]*)\}', r'<b>\1</b>', s)
        s = re.sub(r'\{[a-z]+:([^{}]*)\}', r'\1', s)
    return s


def jb_of(x):
    out = []
    for b in x.get('jb') or []:
        k, i = b.split(':') if ':' in b else (x['k'], b)
        j = JB.get((k, i))
        if j and j not in out:
            out.append(j)
    return out


def jb_ans(j):
    """JB 답 원문 줄(글자 그대로) — '정답 :'/'답 :'부터 '출처' 앞까지."""
    a, on = [], False
    for ln in j.get('jb_answer') or []:
        s = ln.strip()
        if re.match(r'^(정답|답)\s*[:：]', s):
            on = True
            s = re.sub(r'^(정답|답)\s*[:：]\s*', '', s)
            if s:
                a.append(s)
            continue
        if on and re.match(r'^(출처|해설|참고)\s*[:：]?', s):
            break
        if on and s:
            a.append(s)
    return a


def who(j):
    """출제 연도(문항이 실린 해 전부)와 그때 교수 — 교수는 yp('25:이재일 24:이재일')에서."""
    profs = []
    for t in (j.get('yp') or '').split():
        p = t.split(':', 1)[1] if ':' in t else ''
        if p and p not in profs:
            profs.append(p)
    return '·'.join(j.get('years') or []), ' · '.join(profs)


def years_all(xs):
    ys = set()
    for x in xs:
        for j in jb_of(x):
            ys |= set(j.get('years') or [])
    return sorted(ys, reverse=True)


def jb_block(x):
    js = jb_of(x)
    if not js:
        return ''
    rows = []
    for j in js:
        y, p = who(j)
        q = ' '.join(j.get('q') or [])
        q = re.sub(r'^\s*\d+\.\s*', '', q)
        a = jb_ans(j)
        rows.append(f'<li><span class="kx-y">⭐ {esc(y)}{" · " + esc(p) if p else ""}</span> {esc(q)}'
                    + ((f'<div class="kx-ja">JB 답: {"<br>".join(esc(t) for t in a)}</div>' if len(a) <= 4 else
                        f'<details class="kx-jad"><summary>JB 답 {len(a)}줄 펼치기</summary><div class="kx-ja">{"<br>".join(esc(t) for t in a)}</div></details>') if a else '') + '</li>')
    return '<div class="kx-jb"><div class="kx-h">📜 기출 (JB 원문)</div><ul>' + ''.join(rows) + '</ul></div>'


def les_block(x, focus=None, head=True, short=False):
    h = []
    if head:
        nm = x['name'] + (f" · {x['ko']}" if x.get('ko') else '')
        h.append(f'<div class="kx-name">{esc(nm)}</div>')
    if x.get('key'):
        h.append('<div class="kx-key">🔑 ' + ''.join(f'<span>{esc(k)}</span>' for k in x['key']) + '</div>')
    rows = [(t, x.get(f)) for f, t in FIELDS if (x.get(f) or '').strip()]
    if focus:
        rows = [r for r in rows if r[0] == '조직'] + [r for r in rows if r[0] != '조직']
    if short:
        rows = rows[:2]
    if rows:
        h.append('<table class="kx-t">' + ''.join(f'<tr><th>{t}</th><td>{mk(v)}</td></tr>' for t, v in rows) + '</table>')
    if x.get('emph'):
        h.append(f'<div class="kx-em">💬 26 강조 · {mk(x["emph"])}</div>')
    if x.get('ddx'):
        h.append(f'<div class="kx-dd">↔ 감별 · {mk(x["ddx"])}</div>')
    h.append(jb_block(x))
    if x.get('trap'):
        h.append(f'<div class="kx-dd kx-trap">⚠ {mk(x["trap"])}</div>')
    return ''.join(h)


def see_block(k, pages):
    seen, out = set(), []
    for pg in pages:
        for p in PICS.get((k, pg), []):
            s = (p.get('see') or '').strip()
            if not s or s in seen:
                continue
            seen.add(s)
            out.append(f'<li><span class="kx-ty">{esc(p["type"])}</span> {esc(s)} <small>p.{pg}</small></li>')
    return ('<div class="kx-see"><div class="kx-h">📷 사진에서 볼 것</div><ul>' + ''.join(out) + '</ul></div>') if out else ''


src = unicodedata.normalize('NFC', open(SRC, encoding='utf-8').read())   # 맥 파일 이름의 한글은 NFD
head, rest = src.split('<article>', 1)
body = '<article>' + rest
end = body.rfind('</article>') + len('</article>')
arts_html, tail = body[:end], body[end:]
arts = re.findall(r'<article>.*?</article>', arts_html, re.S)
assert len(arts) == 64, len(arts)

def junk(b64):
    """받은 파일에 섞인 '필기 펜 선' 조각(검은 바탕에 선 한 줄 · 작음) — 사진이 아님."""
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert('L')
    if max(im.size) > 300:
        return False
    g = im.resize((60, 60))
    px = g.tobytes()
    return sum(p < 25 for p in px) / len(px) > 0.85


njunk = 0
used = set()
new_arts = []
jbq = 0
for a in arts:
    qid = re.search(r'<h2>(.*?)</h2>', a).group(1)
    for im in re.findall(r'<img src="data:image/[a-z]+;base64,([A-Za-z0-9+/=]+)">', a):
        if junk(im):
            a = re.sub(r'<img src="data:image/[a-z]+;base64,' + re.escape(im) + r'">', '', a, count=1)
            njunk += 1
    sm = re.search(r'<small>(.*?)</small>', a).group(1)
    k = next(v for n, v in PDF.items() if n in sm)
    pages = [int(x) for x in re.findall(r'\d+', sm.split('|')[1].split('/')[0])]
    xs = [LES[i] for i in QMAP[qid]]
    assert all(x['k'] == k for x in xs), qid
    used |= set(QMAP[qid])
    ys = years_all(xs)
    blk = see_block(k, pages)
    for n, x in enumerate(xs):
        blk += les_block(x, FOCUS.get(qid), head=len(xs) > 1 or True, short=False)
    m = re.search(r'(<details><summary>정답 확인</summary><h3>.*?</h3>)(<ul>(.*?)</ul>)(<small>.*?</small></details>)', a, re.S)
    assert m, qid
    orig = m.group(3).strip()
    for o, n_ in ORIGFIX.get(qid, []):
        orig = orig.replace(o, n_)
    origb = (f'<details class="kx-orig"><summary>슬라이드 강조 문구 (받은 자동 추출 원본)</summary><ul>{orig}</ul></details>') if orig else ''
    h3 = m.group(1)
    if qid in H3FIX:
        h3 = re.sub(r'<h3>.*?</h3>', '<h3>' + esc(H3FIX[qid]) + '</h3>', h3)
    a2 = a[:m.start()] + h3 + f'<div class="kx">{blk}</div>' + origb + m.group(4) + a[m.end():]
    tag = (f'<div class="kx-tag">⭐ 기출 {"·".join(ys)}</div>') if ys else '<div class="kx-tag kx-new">26 자료 · 기출 없음</div>'
    a2 = a2.replace('</h2>', '</h2>' + tag, 1)
    a2 = a2.replace('<article>', '<article data-jb="1">' if ys else '<article>', 1)
    jbq += bool(ys)
    new_arts.append(a2)

# 사진 없는 26 자료 병소 → 단서 문항
extra = []
n = 64
NOPIC = [i for i in LES if i not in used and not LES[i].get('old')]
for i in NOPIC:
    x = LES[i]
    cs = sorted(CLUES.get(i, []), key=lambda c: ({'상': 0, '중': 1}.get(c.get('pr'), 2), c['f'] != '정의'))
    cs = [c for c in cs if x['name'].split(' (')[0].split(' —')[0].lower() not in c['q'].lower()][:2]
    cf = [e['clue'] for e in LESFIX if e.get('les') == i and e.get('clue')]
    if cf:
        cs = [dict(q=c) for c in cf[-1]]
    if not cs:
        continue
    n += 1
    ys = years_all([x])
    clue = ''.join(f'<li>{esc(c["q"])}</li>' for c in cs)
    pg = x.get('p') or ''
    k = x['k']
    pdfname = {v: n_ for n_, v in PDF.items()}[k]
    extra.append(
        f'<article{" data-jb=\"1\"" if ys else ""}><h2>Q{n:02d}</h2>'
        + (f'<div class="kx-tag">⭐ 기출 {"·".join(ys)}</div>' if ys else '<div class="kx-tag kx-new">사진 없음 · 26 자료</div>')
        + f'<div class="kx-clue"><div class="kx-h">단서 (사진 없는 병소)</div><ul>{clue}</ul></div>'
        + '<p>1. 질환명은?</p><textarea></textarea><p>2. 주요 특징은?</p><textarea></textarea>'
        + f'<details><summary>정답 확인</summary><h3>{esc(x["name"])}{" · " + esc(x["ko"]) if x.get("ko") else ""}</h3>'
        + f'<div class="kx">{les_block(x, head=False)}</div>'
        + f'<small>26 오규영 {esc(pdfname)} | 사진 없음 / 정답 [{esc(str(pg))}] 페이지</small></details></article>')

# 26 자료 밖 옛 기출 병소(참고 — 문제 흐름에는 넣지 않음)
old = [LES[i] for i in LES if LES[i].get('old')]
oldh = ''
if old:
    oldh = ('<section id="kx-old"><h2>참고 · 26 자료 밖 옛 기출 병소</h2><p class="kx-note">26 오규영 강의자료에는 없고, 이전 교수님 시절 JB 기출로만 남은 병소입니다. '
            '시간이 남을 때 기출 문장만 확인하세요(문제 흐름·채점에는 들어가지 않음).</p>'
            + ''.join(f'<details class="kx-oldi"><summary>{esc(x["name"])}{" · " + esc(x["ko"]) if x.get("ko") else ""} <span class="kx-y">⭐ {"·".join(years_all([x]))}</span></summary><div class="kx">{les_block(x, head=False)}</div></details>' for x in old)
            + '</section>')

CSS = '''<style id="kx-css">
.kx{margin:8px 0 4px;font-size:15px;line-height:1.6}
.kx-tag{display:inline-block;font-size:12.5px;font-weight:700;color:#92400e;background:#fef3c7;border:1px solid #fcd34d;border-radius:999px;padding:1px 10px;margin:-4px 0 8px}
.kx-tag.kx-new{color:#475569;background:#f1f5f9;border-color:#e2e8f0;font-weight:600}
.kx-name{font-weight:800;color:#0c4a6e;margin:14px 0 4px;padding-top:8px;border-top:1px solid #e2e8f0}
.kx-see+.kx-name,.kx>.kx-name:first-child{border-top:none;padding-top:0;margin-top:6px}
.kx-key{display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin:4px 0 6px;font-weight:700}
.kx-key span{background:#fee2e2;color:#991b1b;border-radius:6px;padding:1px 7px;font-size:13.5px;font-weight:700}
.kx-t{border-collapse:collapse;width:100%;margin:4px 0}
.kx-t th{white-space:nowrap;text-align:left;vertical-align:top;color:#0c4a6e;font-size:13px;padding:4px 8px 4px 0;width:1%}
.kx-t td{padding:4px 0;border-bottom:1px solid #f1f5f9}
.kx-t b,.kx-dd b{color:#b91c1c}
.kx-dd{background:#f8fafc;border-left:3px solid #94a3b8;padding:4px 10px;margin:6px 0;font-size:14px}
.kx-em{background:#f5f3ff;border-left:3px solid #7c3aed;padding:4px 10px;margin:6px 0;font-size:14px;color:#4c1d95}
.kx-trap{border-left-color:#d97706;background:#fffbeb}
.kx-h{font-weight:800;font-size:13.5px;color:#334155;margin:8px 0 2px}
.kx-see ul,.kx-jb ul,.kx-clue ul{margin:2px 0 4px;padding-left:20px}
.kx-see li,.kx-jb li{margin:3px 0}
.kx-ty{font-size:12px;font-weight:700;color:#fff;background:#0e7490;border-radius:4px;padding:0 5px;margin-right:2px}
.kx-jb{background:#fffbeb;border-radius:8px;padding:4px 10px 6px;margin:8px 0}
.kx-y{font-size:12.5px;font-weight:700;color:#92400e;white-space:nowrap}
.kx-jad summary{font-size:13px;color:#92400e;font-weight:600;margin-top:2px}
.kx-ja{color:#334155;font-size:14px;margin:2px 0 0;padding-left:8px;border-left:2px solid #fcd34d}
.kx-clue{background:#f0f9ff;border-radius:10px;padding:8px 14px;margin:4px 0 8px}
.kx-clue li{margin:4px 0;font-weight:600}
details.kx-orig{margin:8px 0 2px;border:none!important;background:none!important;padding:0!important}
details.kx-orig summary{font-size:13px;color:#64748b;font-weight:600}
#kx-old{background:#fff;padding:20px 24px;border-radius:12px;margin:30px 0 140px}
#kx-old .kx-note{color:#64748b;font-size:14px}
details.kx-oldi{border-top:1px solid #f1f5f9;padding:6px 0}
details.kx-oldi summary{font-weight:700;color:#334155}
body.qz-focus #kx-old{display:none}
@media (max-width:700px){body{padding:10px}article{padding:16px 14px}.kx{font-size:14.5px}.kx-t th{font-size:12px;padding-right:6px}
 body.qz-focus article{padding:14px 12px}}
</style>'''
out = head + ''.join(new_arts) + ''.join(extra) + oldh + tail
# 사진 크기·순서 화면은 받은 그대로. 손본 곳: 별표 모음 창이 새 정답 칸을 보이게 · ⭐ 기출만 돌기(J)
out = out.replace("['h3','ul','small'].forEach(t=>{const e=dt&&dt.querySelector(t);", "['h3','.kx','small'].forEach(t=>{const e=dt&&dt.querySelector(t);")
out = out.replace("let st={pos:0,marks:{},shuf:null,weak:false,mode:'focus',imgh:46,stars:{},only:false};",
                  "let st={pos:0,marks:{},shuf:null,weak:false,mode:'focus',imgh:46,stars:{},only:false,jb:false};")
out = out.replace("function order(){let o=baseOrder();if(st.only)",
                  "function order(){let o=baseOrder();if(st.jb){const w=o.filter(i=>arts[i].dataset.jb);if(w.length)o=w}if(st.only)")
out = out.replace("+(st.weak&&o.length<N?' (약점)':'');",
                  "+(st.weak&&o.length<N?' (약점)':'')+(st.jb&&o.length<N?' (기출)':'');$('#qz-jb').classList.toggle('on',!!st.jb);")
out = out.replace('<button data-a="weak" id="qz-weak"', '<button data-a="jb" id="qz-jb" title="기출 나온 병소만 (J)">⭐ 기출만<kbd>J</kbd></button>\n <button data-a="weak" id="qz-weak"')
out = out.replace("weak,shuf:shuffle,mode,", "weak,jb:jbOnly,shuf:shuffle,mode,")
out = out.replace("function shuffle(){", "function jbOnly(){const cur=curIdx();st.jb=!st.jb;const p=order().indexOf(cur);st.pos=p<0?0:p;toast(st.jb?'⭐ 기출 나온 병소만 '+order().length+'문제':'전체 '+N+'문제');go(st.pos)}\nfunction shuffle(){")
out = out.replace("  else if(k==='w'||k==='W'||k==='ㅈ')weak()", "  else if(k==='w'||k==='W'||k==='ㅈ')weak()\n  else if(k==='j'||k==='J'||k==='ㅓ')jbOnly()")
out = out.replace('<tr><td>W</td>', '<tr><td>J</td><td>⭐ 기출 나온 병소만 돌기 ⇄ 전체</td></tr>\n<tr><td>W</td>')
out = out.replace('<p>사진을 보고 질환명과 강조 특징을 적은 뒤 정답을 펼치세요. 원본 사진에 포함된 글자는 남아 있을 수 있습니다. 강조 문구는 PDF 서식 자동 추출 결과입니다.</p>',
                  '<p>사진을 보고 질환명과 강조 특징을 적은 뒤 정답을 펼치세요. 정답 칸 = 📷 사진에서 볼 것 → 병소 핵심(🔑 · 정의·임상·영상·조직·치료 · 감별) → 📜 기출(JB 원문, 그때 교수). '
                  '내용은 26 오규영 강의자료·필기와 JB에서만 옮겼습니다. 받은 강조 문구(자동 추출)는 정답 칸 아래 접는 칸에 그대로 있습니다. '
                  f'Q65~Q{n:02d}는 사진이 없는 26 자료 병소(단서 → 질환명), 맨 끝은 26 자료 밖 옛 기출 병소 참고 목록입니다.</p>')
out = out.replace('</style><h1>', '</style>' + CSS + '<h1>', 1)
if 'name="viewport"' not in out:   # 받은 파일엔 없어 휴대폰이 PC 폭(980px)으로 줄여 보였음
    out = out.replace('<meta charset=utf-8>', '<meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1">', 1)
# 아래 막대(12-17): 컴퓨터 한 줄 · 휴대폰 얇은 두 줄 + 기기 동기화(☁ — Netlify 사이트에서)
bar = open(os.path.join(HERE, 'opq_bar.html'), encoding='utf-8').read()
out, nb = re.subn(r'<div id="qz-bar">.*?</div></div>\n(?=<div id="qz-lb">)', lambda m: bar, out, count=1, flags=re.S)
assert nb == 1, 'bar'
SAVE = "const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};"
assert SAVE in out
out = out.replace(SAVE, "const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}if(window.__qzSaved)window.__qzSaved()};\n"
                  "window.__qz={st:()=>st,paint:()=>paint(),toast:t=>toast(t),renderSP:()=>renderSP()};", 1)
sync = open(os.path.join(HERE, 'opq_sync.js'), encoding='utf-8').read()
i = out.rindex('</script>') + len('</script>')
out = out[:i] + '\n<script>\n' + sync + '</script>' + out[i:]
out = out.replace('<tr><td>R</td>', '<tr><td>☁</td><td>기기 동기화 — 사이트 주소로 열었을 때, 컴퓨터·휴대폰에 같은 코드를 넣으면 앎·애매·모름·별표가 함께 저장</td></tr>\n<tr><td>R</td>')
checks = ["window.__qz=", "__qzSaved()", 'id="qz-sync"', "['h3','.kx','small']", 'function jbOnly', "jb:jbOnly", "k==='j'", 'id="kx-css"', 'data-a="jb"', "st.jb&&o.length", 'st.jb){const w']
miss = [c for c in checks if c not in out]
assert not miss, miss
open(OUT, 'w', encoding='utf-8').write(out)
print(f'펜 선 조각 뺌 {njunk} · 사진 문항 64 (기출 병소 {jbq}) · 사진 없는 병소 문항 {len(extra)} (Q65~Q{n:02d}) · 옛 기출 참고 {len(old)} → {OUT} {os.path.getsize(OUT) / 1e6:.1f} MB')
