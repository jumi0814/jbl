"""12-21 CONS4 객관식 탈 대비 — 따로 만드는 한 파일 HTML(허브와 무관)
문항 tools/quiz/cons4/U*.json → 검사 ✗0 → 그림(강의 쪽만 · 가림 칸은 그려서 지움) → docs/quiz/cons4obj.html
쓰기: .venv/bin/python tools/quiz/build_cons4_obj.py [--check]"""
import json, os, re, sys, glob, base64, io
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tools', 'quiz', 'cons4')
TPL = os.path.join(ROOT, 'tools', 'quiz', 'cons4_obj_template.html')
OUT = os.path.join(ROOT, 'docs', 'quiz', 'cons4obj.html')
LEC = {'261110': '성공과 실패 요인 Part1(충전 재료)', '261117': '치근 형태·치유 요인(Part2)', '261124': 'TEMS', '261201': '재식·이식',
       '261103': 'Root Canal Irrigation', '261208': '생활치수치료(VPT)'}
ORDER = ['이우철', '금기연', '손원준']

def lec_key(s):
    m = re.search(r'26(1[01]\d\d)', s or '')
    return '26' + m.group(1) if m else (s or '')

def load():
    L = []
    for f in sorted(glob.glob(os.path.join(SRC, 'U*.json'))):
        L += json.load(open(f, encoding='utf-8'))
    return L

def check(L):
    bad = []; ids = set()
    for q in L:
        i = q.get('id')
        if i in ids: bad.append(f'{i} id 겹침')
        ids.add(i)
        o = q.get('opts') or []; a = q.get('ans') or []; w = q.get('why') or []
        if len(o) != 5: bad.append(f'{i} 선지 {len(o)}개')
        if not a or any(not isinstance(x, int) or x < 1 or x > len(o) for x in a): bad.append(f'{i} 답 {a}')
        if len(w) != len(o): bad.append(f'{i} 해설 {len(w)}개')
        if q.get('type') in ('옳은 것', '옳지 않은 것') and len(a) != 1: bad.append(f'{i} {q.get("type")} 인데 답 {a}')
        for k in ('stem', 'key', 'prof', 'lec'):
            if not (q.get(k) or '').strip(): bad.append(f'{i} {k} 없음')
        if not q.get('src'): bad.append(f'{i} 근거 쪽 없음')
        if len(set(x.strip() for x in o)) != len(o): bad.append(f'{i} 같은 선지')
    return bad

def fig(q):
    f = q.get('fig')
    if not f or not f.get('img'): return None
    p = os.path.join(ROOT, f['img'])
    if 'upload_' in f['img']:   # 교과서 쪽 그림은 공개 사이트에 싣지 않음(강의 쪽만)
        print('  · 교과서 그림 건너뜀', q['id']); return None
    if not os.path.exists(p): print('  ✗ 그림 없음', q['id'], p); return None
    im = Image.open(p).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im)
    for m in f.get('mask') or []:
        x0, y0, x1, y1 = m; d.rectangle([W * x0 / 100, H * y0 / 100, W * x1 / 100, H * y1 / 100], fill=(236, 233, 228))
    c = f.get('crop') or [0, 0, 100, 100]
    im = im.crop((int(W * c[0] / 100), int(H * c[1] / 100), int(W * c[2] / 100), int(H * c[3] / 100)))
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def main():
    L = load(); bad = check(L)
    print(f'문항 {len(L)} · 검사 ✗ {len(bad)}'); [print('  ✗', x) for x in bad]
    if bad or '--check' in sys.argv: sys.exit(1 if bad else 0)
    L.sort(key=lambda q: (ORDER.index(q['prof']) if q['prof'] in ORDER else 9, lec_key(q['lec']), q['id']))
    out = []
    for q in L:
        r = {k: q[k] for k in ('id', 'prof', 'type', 'stem', 'opts', 'ans', 'why', 'key', 'src') }
        r.update(lec=lec_key(q['lec']), hot=int(q.get('hot') or 1), kind=q.get('kind') or '탈', jb=str(q.get('jb') or ''), fig=fig(q))
        out.append(r)
    t = open(TPL, encoding='utf-8').read()
    t = t.replace('/*DATA*/[]', json.dumps(out, ensure_ascii=False)).replace('/*META*/{}', json.dumps({'lec': LEC}, ensure_ascii=False))
    os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'w', encoding='utf-8').write(t)
    from collections import Counter
    print('교수별', dict(Counter(q['prof'] for q in out)), '· ★★★', sum(q['hot'] >= 3 for q in out), '· 그림', sum(1 for q in out if q['fig']), '·', OUT, f'{os.path.getsize(OUT)/1e6:.1f}MB')

if __name__ == '__main__':
    main()
