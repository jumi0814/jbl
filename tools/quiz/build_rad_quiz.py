"""영상치의학 땡시 사진 퀴즈(12-19) — 문항 JSON(tools/quiz/rad/*.json) + 틀(rad_template.html) → 한 파일 HTML.
  .venv/bin/python tools/quiz/build_rad_quiz.py [--units HN1a,HN1b] [--out docs/quiz/rad26.html] [--check]
그림은 쪽 그림(work/RAD/lec/…)·JB 그림(work/jb/…)에서 잘라 파일 안에 넣음(data URI) · 가림막·번호는 자른 그림 기준 %로 바꿈.
기출 줄(연도·문제·답)은 docs/packs/RAD.js의 JB 카드에서 읽음 — 문항 JSON의 yrs는 쓰지 않음(연도는 팩에서만).
문항 꼴·규칙 = guide/handoff/RAD_QUIZ_BRIEF.md."""
import os, sys, re, io, json, base64, html, argparse, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import qz_lib as Z
import jblpaths as J
SID = 'RAD'
SECM = {
    'A': {'t': 'CT 정상구조물', 's': '정상구조물', 'd': '공지 1번 "CT 정상해부 구조는 반드시" — 축상·관상·시상 CT에서 화살표·번호가 가리키는 구조물 이름'},
    'B': {'t': '병소·증례 판독', 's': '병소·증례', 'd': '공지 2번 "교수님들이 보여준 케이스" — 26 강의 증례 사진에서 impression·소견·감별'},
    'C': {'t': 'JB 기출 사진', 's': '기출 사진', 'd': '과거 땡시에 실제로 나온 사진·그 답 — 같은 사진이 다시 나오는 꼴 대비'},
}
SHORT = {'HNA': 'CT 정상구조물', 'HN1': '영상해부 1', 'HN2': '영상해부 2', 'PTL': '치아주위 투과', 'PTO': '치아주위 불투과',
         'PER': '치주', 'TRL': '무관 투과', 'MIX': '혼합·불투과', 'CTMR': 'CT·MRI', 'IMP': '임플란트', 'JB': 'JB 기출'}
SHORT.update({'HC1': '증례 25-1', 'HC2': '증례 25-2', 'HC3': '증례 25-3', 'HD1': '증례 25-4', 'HD2': '증례 25-5', 'HD3': '증례 25-6',
              'TRL5': '무관 투과(25)', 'MIX5': '혼합·불투과(25)', 'PTL5': '치아주위(25)', 'CTMR5': 'CT·MRI(25)', 'FRAC': '프랙탈', 'DL': '딥러닝', 'JUS': '정당화'})
ORDER = ['HNA', 'HN1', 'HN2', 'HC1', 'HC2', 'HC3', 'HD1', 'HD2', 'HD3', 'CTMR', 'CTMR5', 'PTL', 'PTL5', 'PTO', 'PER', 'TRL', 'TRL5', 'MIX', 'MIX5', 'IMP', 'FRAC']
# 묶음마다 다르게 쓴 grp 이름을 하나로(같은 구조물·병소의 사진을 이어서 풀게) — 왼쪽 = 고른 뒤(소문자·붙임표 → 빈칸) 이름
GALIAS = {'fd': 'fibrous dysplasia', 'mn canal': 'mandibular canal', 'mn foramen': 'mandibular foramen', 'cof': 'central odontogenic fibroma',
          'scm': 'sternocleidomastoid', 'npc': 'nasopalatine canal', 'fcod': 'cod', 'fod': 'cod', 'temporal': 'temporalis'}
def gnorm(g):
    g = re.sub(r'\s+', ' ', g.lower().replace('-', ' ').replace('_', ' ')).strip()
    g = re.sub(r'\s+(m|m\.|muscle)$', '', g)
    return GALIAS.get(g, g)
def txt(h):
    h = re.sub(r'<img[^>]*>', '', h); h = re.sub(r'</div>\s*<div', '</div> / <div', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip(' /')
def jbcards():
    """JB 카드 id → {y: '25·23', yl: [..], q, a, lec, prof}"""
    p = J._load_js(os.path.join(ROOT, 'docs', 'packs', SID + '.js')); out = {}
    for cid, h in p['cards'].items():
        h = re.sub(r'src="data:[^"]+"', 'src=""', h)
        yl = (re.search(r'data-yrs="([^"]*)"', h) or [0, ''])[1].split()
        m = re.search(r'class="qtext">(.*?)</div>(?:<img|<div class="small"|<details|<div class="acts"|<figure)', h, re.S)
        q = txt(m.group(1)) if m else ''
        q = re.sub(r'^\d+\.\s*', '', q)
        m = re.search(r'class="ab jbans">.*?<div class="lines">(.*?)(?:<div class="exw">|</div></section>)', h, re.S)
        a = txt(m.group(1)) if m else ''
        a = re.sub(r'^답:\s*/?\s*', '', a); a = re.sub(r'\s*/?\s*참고:.*$', '', a)
        out[cid] = {'yl': yl, 'y': '·'.join(yl), 'q': q, 'a': a,
                    'lec': (re.search(r'data-lec="([^"]*)"', h) or [0, ''])[1], 'prof': (re.search(r'data-prof="([^"]*)"', h) or [0, ''])[1]}
    return out, p
def cut(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + '…'
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--units'); ap.add_argument('--out', default=os.path.join(ROOT, 'docs', 'quiz', 'rad26.html'))
    ap.add_argument('--check', action='store_true'); ap.add_argument('--maxw', type=int, default=1000); ap.add_argument('--q', type=int, default=80)
    a = ap.parse_args()
    S = Z.subject(SID); items = Z.load_items(SID, a.units.split(',') if a.units else None)
    bad = Z.check(SID, items, S); JB, pack = jbcards()
    for it in items:
        for j in it.get('jbq') or []:
            if j not in JB: bad.append(f"{it['_unit']} {it['id']}: 없는 JB 카드 {j}")
    for it in items: it['grp'] = gnorm(it.get('grp') or '')
    for b in bad: print('✗', b)
    print(f'문항 {len(items)} · ✗ {len(bad)}')
    if a.check or bad: sys.exit(1 if bad else 0)
    lecname = pack['lecname']; Q = []; tot = 0
    qs = os.path.join(HERE, SID.lower(), '_src.json'); QSRC = json.load(open(qs, encoding='utf-8')) if os.path.exists(qs) else {}
    key = lambda it: ('ABC'.index(it['sec']) if it['sec'] == 'C' else 0, 99 if it.get('jb') else ORDER.index(it.get('lec')) if it.get('lec') in ORDER else 98, it.get('page') or (it.get('jb') or {}).get('page', 0), it['id'])
    for it in sorted(items, key=key):
        im = Z.crop_img(SID, it, S, a.maxw); buf = io.BytesIO(); im.save(buf, 'JPEG', quality=a.q, optimize=True); tot += buf.tell()
        c = it['crop']; cw = c[2] - c[0]; ch = c[3] - c[1]; masks = []
        for m in it.get('masks') or []:
            x0 = max(m[0], c[0]); y0 = max(m[1], c[1]); x1 = min(m[2], c[2]); y1 = min(m[3], c[3])
            masks.append([round((x0 - c[0]) / cw * 100, 2), round((y0 - c[1]) / ch * 100, 2), round((x1 - x0) / cw * 100, 2), round((y1 - y0) / ch * 100, 2)])
        marks = [{'n': k['n'], 'x': round((k['x'] - c[0]) / cw * 100, 2), 'y': round((k['y'] - c[1]) / ch * 100, 2)} for k in it.get('marks') or []]
        jq = [j for j in it.get('jbq') or []]; ys = sorted({y for j in jq for y in JB[j]['yl']}, reverse=True)
        lec = 'JB' if it.get('jb') else (it.get('lec') or 'JB')
        if it.get('jb'): src = f"JB {str(it['jb']['ed'])[-2:]}판 {it['jb']['page']}쪽 그림" 
        elif it.get('src'): src = f"{QSRC[it['src']]['name']} p.{it['page']}"
        else: src = f"{lecname.get(lec, lec)} p.{it['page']}"
        Q.append({'id': it['id'], 'sec': it['sec'], 'lec': lec, 'pr': it['pr'], 'yrs': '·'.join(ys), 'grp': it['grp'], 'q': it['q'], 'cs': it.get('cs', ''),
                  'a': it['a'], 'img': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode(), 'masks': masks, 'marks': marks,
                  'see': it.get('see') or [], 'key': it.get('key') or [], 'dd': it.get('dd', ''), 'tip': it.get('tip', ''),
                  'jb': [{'y': JB[j]['y'], 'q': cut(JB[j]['q'], 110), 'a': cut(JB[j]['a'], 90)} for j in jq], 'src': src, 'why': it.get('why', '')})
    used = {}
    for it in items:
        if it['sec'] in ('A', 'C'):
            for j in it.get('jbq') or []: used.setdefault(j, []).append(it['grp'])
    tab = []
    for j, c in JB.items():
        if c['a'] and (j in used or (c['lec'] in ('HN1', 'HN2', 'HNA') and len(c['a']) <= 60)):
            g = used.get(j); grp = max(set(g), key=g.count) if g else ''
            tab.append({'a': cut(c['a'], 80), 'q': cut(c['q'], 70), 'yrs': c['yl'], 'grp': grp, '_k': (-len(c['yl']), -int(c['yl'][0]) if c['yl'] else 0, j)})
    tab.sort(key=lambda r: r['_k']); [r.pop('_k') for r in tab]
    lk = [k for k in ORDER if any(q['lec'] == k for q in Q)] + sorted({q['lec'] for q in Q} - set(ORDER))
    lecname = dict(lecname, JB='JB 기출 문제에 실린 사진')
    META = {'sec': {k: v for k, v in SECM.items() if any(q['sec'] == k for q in Q)},
            'lec': [{'k': k, 't': lecname.get(k, k), 's': SHORT.get(k, k)} for k in lk], 'jbtab': tab}
    T = open(os.path.join(HERE, 'rad_template.html'), encoding='utf-8').read()
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    built = (os.environ.get('JBL_QUIZ_DATE') or datetime.date.today().strftime('%m-%d')) + f' · {len(Q)}문제'
    for k, v in (('/*DATA*/', js(Q)), ('/*META*/', js(META)), ('/*BUILT*/', built)):
        assert T.count(k) == 1, k; T = T.replace(k, v)
    os.makedirs(os.path.dirname(a.out), exist_ok=True); open(a.out, 'w', encoding='utf-8').write(T)
    from collections import Counter
    print(f"→ {os.path.relpath(a.out, ROOT)} · {os.path.getsize(a.out) / 1e6:.1f}MB · 그림 {tot / 1e6:.1f}MB · 구역 {dict(Counter(q['sec'] for q in Q))} · 우선 {dict(Counter(q['pr'] for q in Q))} · 기출 표 {len(tab)}줄(사진 없는 줄 {sum(1 for r in tab if not r['grp'])})")
if __name__ == '__main__': main()
