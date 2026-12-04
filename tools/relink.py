#!/usr/bin/env python3
"""새 컨테이너(추출본만 받은 상태)에서 강의 쪽 그림 폴더 연결을 다시 만든다 — matx.py 끝의 '정리본 키 폴더 연결'과 같은 일(원본 PDF·pymupdf 없이).
  .venv/bin/python tools/relink.py [SID…]      # 인자 없으면 지금 쿼터 과목 전부
work/<SID>/mat/index.json + tools/matx.py SRC(폴더 → 파일 이름 앞머리) → work/<SID>/lec/<폴더> → ../mat/<파일id>/i
"""
import os, sys, json, re, ast
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def src_table():
    s = open(os.path.join(ROOT, 'tools', 'matx.py'), encoding='utf-8').read()
    m = re.search(r'^SRC\s*=\s*\{', s, re.M); i = m.end() - 1; d = 0
    for j in range(i, len(s)):
        d += (s[j] == '{') - (s[j] == '}')
        if d == 0: return ast.literal_eval(s[i:j + 1])
def run(sid, SRC):
    mat = os.path.join(ROOT, 'work', sid, 'mat'); ip = os.path.join(mat, 'index.json')
    if not os.path.exists(ip): print(f'  ✗ {sid}: index.json 없음'); return 1
    idx = json.load(open(ip, encoding='utf-8')); lec = os.path.join(ROOT, 'work', sid, 'lec'); os.makedirs(lec, exist_ok=True); bad = 0; ok = 0
    for folder, pre in SRC.get(sid, {}).items():
        hit = [k for k, v in idx.items() if v['file'].startswith(pre)]
        if len(hit) != 1: print(f'  ✗ {sid} {folder}: {pre} → {hit}'); bad += 1; continue
        link = os.path.join(lec, folder)
        if os.path.islink(link): os.remove(link)
        elif os.path.exists(link): continue
        os.symlink(os.path.join('..', 'mat', hit[0], 'i'), link); ok += 1
    print(f'  {sid}: 연결 {ok} · 실패 {bad}'); return bad
if __name__ == '__main__':
    SRC = src_table()
    want = [a.upper() for a in sys.argv[1:]]
    if not want:
        sys.path.insert(0, os.path.join(ROOT, 'tools')); import quarters as QS
        want = [s for s in QS.sids(QS.current()) if s in SRC] if hasattr(QS, 'sids') else list(SRC)
    sys.exit(1 if sum(run(s, SRC) for s in want) else 0)
