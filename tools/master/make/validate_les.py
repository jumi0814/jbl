import json, os, re, sys
B = os.path.dirname(os.path.abspath(__file__))
LOOK = {'백색', '적색', '궤양·미란', '수포', '색소', '연조직 종창', '악골 투과상', '악골 불투과·혼합상', '전신·증후군', '절차·검사'}
F = {'조직', '영상', '임상', '치료', '수치', '정의', '검사'}
def main(K):
    p = os.path.join(B, f'out/les_{K}.json')
    if not os.path.exists(p): print('✗ 파일 없음'); return 1
    d = json.load(open(p, encoding='utf-8')); err = []
    jb = {j['id'] for j in json.load(open(os.path.join(B, f'in/jb_OPATH_{K}.json'), encoding='utf-8'))}
    ids = set()
    for l in d.get('lesions', []):
        i = l.get('id', '?')
        if not re.match(rf'^{K}-L\d+$', i) or i in ids: err.append(f'{i}: id')
        ids.add(i)
        for f in ('name', 'ko', 'group', 'look', 'def', 'clin', 'radio', 'histo', 'tx', 'key', 'ddx', 'jb', 'yrs', 'p'):
            if f not in l: err.append(f'{i}: {f} 없음')
        if not l.get('name') or not l.get('group'): err.append(f'{i}: name·group 빈 칸')
        if not l.get('look') or not set(l.get('look', [])) <= LOOK: err.append(f"{i}: look {l.get('look')}")
        if not (1 <= len(l.get('key') or []) <= 6): err.append(f'{i}: key 1~6개')
        for f in ('def', 'clin', 'radio', 'histo', 'tx', 'ddx'):
            v = l.get(f, '')
            if len(re.sub(r'\{r:|\}', '', v)) > 130: err.append(f'{i}: {f} 너무 김({len(v)})')
            if v.count('{r:') != v.count('}') and v.count('{') != v.count('}'): err.append(f'{i}: {f} 괄호 짝')
        if sum(1 for f in ('def', 'clin', 'radio', 'histo', 'tx') if l.get(f)) < 2: err.append(f'{i}: 채운 칸이 2개 미만')
        for b in l.get('jb') or []:
            if b not in jb and ':' not in b: err.append(f'{i}: jb {b} 없음')
        if re.search(r'<[a-z/]|\*\*', json.dumps(l, ensure_ascii=False)): err.append(f'{i}: HTML·마크다운')
    cid = set()
    for c in d.get('clues', []):
        i = c.get('id', '?')
        if not re.match(rf'^{K}-C\d+$', i) or i in cid: err.append(f'{i}: id')
        cid.add(i)
        for f in ('q', 'a', 'why', 'f', 'les', 'p', 'pr', 'jb'):
            if f not in c: err.append(f'{i}: {f} 없음')
        if c.get('f') not in F: err.append(f"{i}: f {c.get('f')}")
        if c.get('pr') not in ('상', '중', '하'): err.append(f'{i}: pr')
        if c.get('les') and c['les'] not in ids: err.append(f"{i}: les {c['les']} 없음")
        if len(c.get('q', '')) < 8 or not c.get('a'): err.append(f'{i}: q·a')
        if len(c.get('why', '')) < 20: err.append(f'{i}: why 짧음')
        for b in ('위 내용', '해설 참조', '제시한', '위 올바른'):
            if b in c.get('why', ''): err.append(f'{i}: 금지 문구')
        if re.search(r'<[a-z/]|\*\*', json.dumps(c, ensure_ascii=False)): err.append(f'{i}: HTML·마크다운')
    qs = [re.sub(r'\s', '', c.get('q', '')) for c in d.get('clues', [])]
    if len(qs) != len(set(qs)): err.append('같은 단서가 두 번')
    n, m = len(d.get('lesions', [])), len(d.get('clues', []))
    if n < 4: err.append('lesions 4개 미만')
    if not 25 <= m <= 90: err.append(f'clues {m}개(25~90)')
    print(f'{K}: 병소·항목 {n} · 단서 {m}')
    for e in err: print(' ✗', e)
    print('✗', len(err)); return 1 if err else 0
if __name__ == '__main__': sys.exit(main(sys.argv[1]))
