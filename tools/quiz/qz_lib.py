"""땡시 사진 퀴즈(12-19 — RAD) 공통: 문항 JSON 읽기·검사 · 쪽 그림에서 문제 그림 자르기.
문항 꼴·규칙 = guide/handoff/RAD_QUIZ_BRIEF.md. 쪽 그림 = work/<SID>/lec/<LECMAP 폴더>/<쪽>.jpg(폭 1100) · JB 그림 = work/jb/<SID>_<판>/<쪽>.jpeg."""
import os, sys, json, glob, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def subject(sid):
    p = os.path.join(ROOT, 'tools', sid.lower(), 'subject.py')
    sp = importlib.util.spec_from_file_location('subj_' + sid, p); m = importlib.util.module_from_spec(sp)
    sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.dirname(p)); sp.loader.exec_module(m); return m
def src_path(sid, it, S=None):
    if it.get('jb'):
        return os.path.join(ROOT, 'work', 'jb', f"{sid}_{it['jb']['ed']}", f"{it['jb']['page']}.jpeg")
    if it.get('src'):   # 12-19 퀴즈 전용 쪽 그림(등록표 = tools/quiz/<sid>/_src.json — 사이트 강의로 등록되지 않은 파일: 예 'CT 정상구조물 게시용')
        m = json.load(open(os.path.join(ROOT, 'tools', 'quiz', sid.lower(), '_src.json'), encoding='utf-8'))[it['src']]
        return os.path.join(ROOT, m['dir'], f"{it['page']}.jpg")
    S = S or subject(sid); d = S.LECMAP[it['lec']][0]
    return os.path.join(ROOT, 'work', sid, 'lec', d, f"{it['page']}.jpg")
def load_items(sid, units=None):
    d = os.path.join(ROOT, 'tools', 'quiz', sid.lower()); out = []
    for f in sorted(glob.glob(os.path.join(d, '*.json'))):
        u = os.path.basename(f)[:-5]
        if u.startswith('_'): continue
        if units and u not in units: continue
        for it in json.load(open(f, encoding='utf-8')): it['_unit'] = u; out.append(it)
    return out
SEC = {'A': 'CT 정상구조물', 'B': '병소·증례 판독', 'C': 'JB 기출 사진'}
def check(sid, items, S=None):
    """✗ 목록(글) — 꼴·좌표·그림 파일."""
    S = S or subject(sid); bad = []; seen = set()
    for it in items:
        i = it.get('id', '?')
        def X(m): bad.append(f"{it.get('_unit', '')} {i}: {m}")
        if i in seen: X('id 겹침')
        seen.add(i)
        for k in ('id', 'sec', 'crop', 'q', 'a', 'pr', 'grp'):
            if k not in it or it[k] in (None, '', []): X(f'{k} 없음')
        if it.get('sec') not in SEC: X(f"sec {it.get('sec')}")
        if it.get('pr') not in ('상', '중', '하'): X(f"pr {it.get('pr')}")
        if not it.get('jb') and (it.get('lec') not in S.LECMAP or not isinstance(it.get('page'), int)): X('lec·page')
        try:
            if not os.path.exists(src_path(sid, it, S)): X('쪽 그림 파일 없음 ' + src_path(sid, it, S))
        except Exception as e: X(f'그림 경로 {e}')
        c = it.get('crop') or []
        if len(c) != 4 or not (0 <= c[0] < c[2] <= 100 and 0 <= c[1] < c[3] <= 100): X(f'crop {c}')
        else:
            if (c[2] - c[0]) < 12 or (c[3] - c[1]) < 12: X(f'crop 너무 작음 {c}')
            for m in it.get('masks') or []:
                if len(m) != 4 or not (m[0] < m[2] and m[1] < m[3]): X(f'mask {m}')
                elif m[2] <= c[0] or m[0] >= c[2] or m[3] <= c[1] or m[1] >= c[3]: X(f'mask가 crop 밖 {m}')
            for k in it.get('marks') or []:
                if not (c[0] <= k.get('x', -1) <= c[2] and c[1] <= k.get('y', -1) <= c[3]): X(f'mark가 crop 밖 {k}')
        a = it.get('a'); mk = it.get('marks') or []
        if not isinstance(a, list) or not all(isinstance(x, str) and x.strip() for x in a or [None]): X('a = 글 목록')
        elif mk and len(mk) != len(a): X(f'marks {len(mk)}개 ≠ a {len(a)}개')
        for k in ('see', 'key'):
            if k in it and not isinstance(it[k], list): X(f'{k} = 목록')
    return bad
def crop_img(sid, it, S=None, maxw=None):
    from PIL import Image
    im = Image.open(src_path(sid, it, S)).convert('RGB'); W, H = im.size; c = it['crop']
    box = (round(c[0] * W / 100), round(c[1] * H / 100), round(c[2] * W / 100), round(c[3] * H / 100))
    out = im.crop(box)
    if maxw and out.size[0] > maxw: out = out.resize((maxw, round(out.size[1] * maxw / out.size[0])))
    return out
def rel(it, x, y):
    """쪽 % 좌표 → crop 안 % 좌표."""
    c = it['crop']; return ((x - c[0]) / (c[2] - c[0]) * 100, (y - c[1]) / (c[3] - c[1]) * 100)
