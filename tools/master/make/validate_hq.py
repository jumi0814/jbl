import json, os, re, sys, collections
B = os.getcwd()   # 작업 폴더에서 실행한다
TAGS = {'수치', '주체', '혼동', '정의', '목록', '26 강조', '예시 문제'}
BAD = ('제시한 진술', '위 올바른', '강의 기준과 일치', '해설 참조', '틀린 진술입니다', '맞는 진술입니다', '위 내용')
def main(K):
    p = B + f'/out/hq_{K}.json'
    if not os.path.exists(p): print('✗ 파일 없음'); return 1
    D = json.load(open(p, encoding='utf-8')); err = []; warn = []
    JB = {j['id']: j for j in json.load(open(B + f'/in/jb_HINS_{K}.json', encoding='utf-8'))}
    PR = json.load(open(B + f'/in/pred_{K}.json', encoding='utf-8'))
    IM = json.load(open(B + '/in/img_HINS.json', encoding='utf-8'))
    imgs = {x['id'] for k, v in IM.items() if k in (K, K + 'S', K + '5') for x in v}
    ids = set(); seenjb = set(); frm = set(); qs = collections.Counter()
    for q in D:
        i = q.get('id', '?')
        if i in ids: err.append(f'{i}: id 중복')
        ids.add(i)
        k = q.get('kind')
        if k not in ('MC', 'MS', 'CZ', 'SA', 'OX'): err.append(f'{i}: kind {k}'); continue
        if q.get('src') not in ('기출', '예상'): err.append(f'{i}: src')
        for f in ('q', 'why', 'mix', 'p', 'pr', 'tags', 'jb'):
            if f not in q: err.append(f'{i}: {f} 없음')
        if len(q.get('why', '')) < 40: err.append(f"{i}: why 짧음({len(q.get('why', ''))})")
        if not isinstance(q.get('mix'), list): err.append(f'{i}: mix는 배열')
        if q.get('pr') not in ('상', '중', '하'): err.append(f'{i}: pr')
        if not set(q.get('tags') or []) <= TAGS: err.append(f"{i}: tags {q.get('tags')}")
        txt = json.dumps(q, ensure_ascii=False)
        for b in BAD:
            if b in txt: err.append(f'{i}: 상투 문구 「{b}」')
        mtxt = json.dumps({k: v for k, v in q.items() if k != 'cmp'}, ensure_ascii=False) + ' ' + ' '.join(str(c) for r in q.get('cmp') or [] for c in r)   # cmp는 2차원 배열이라 '[['가 생김 — 칸 글자만 본다
        if re.search(r'<[a-z/]|\{[a-z]:|\[\[', mtxt): err.append(f'{i}: 원고 마크업·HTML')
        for f in q.get('fig') or []:
            if f not in imgs: err.append(f'{i}: fig {f} 없음')
        if len(q.get('fig') or []) > 2: err.append(f'{i}: fig 2개까지')
        c = q.get('cmp')
        if c and (not (2 <= len(c) <= 7) or len({len(r) for r in c}) != 1 or not (2 <= len(c[0]) <= 4)): err.append(f'{i}: cmp 꼴')
        for b in q.get('jb') or []:
            if b not in JB and ':' not in b: err.append(f'{i}: jb {b} 없음')
        if k in ('MC', 'MS'):
            o = q.get('opts') or []
            if not (3 <= len(o) <= 6): err.append(f'{i}: 보기 수 {len(o)}')
            for n, x in enumerate(o):
                if not x.get('t'): err.append(f'{i}: 보기 {n + 1} 글 없음')
                if len(x.get('e') or '') < 12: err.append(f'{i}: 보기 {n + 1} 해설 짧음')
                if 'ok' not in x: err.append(f'{i}: 보기 {n + 1} ok 없음')
            a = q.get('a')
            if k == 'MC' and not (isinstance(a, int) and 0 <= a < len(o)): err.append(f'{i}: a')
            if k == 'MS' and not (isinstance(a, list) and a and all(isinstance(x, int) and 0 <= x < len(o) for x in a)): err.append(f'{i}: a(배열)')
            es = [x.get('e') for x in o]
            if len(set(es)) < len(es): warn.append(f'{i}: 보기 해설이 서로 같음')
        elif k == 'CZ':
            n = len(re.findall(r'\{\{[^{}]+\}\}', q.get('text', '')))
            if not (1 <= n <= 8): err.append(f'{i}: 빈칸 수 {n}')
        elif k == 'SA':
            if not (q.get('ans') or '').strip(): err.append(f'{i}: ans 없음')
        elif k == 'OX':
            if not isinstance(q.get('a'), bool): err.append(f'{i}: a(true/false)')
            if q.get('a') is False and len(q.get('fix') or '') < 10: err.append(f'{i}: fix 없음')
        if q.get('src') == '기출':
            m = re.match(rf'^{K}-J(\w+?)[a-h]?$', i)
            if not m or m.group(1) not in JB:
                m2 = re.match(rf'^{K}-J(\w+)$', i)
                if m2 and m2.group(1) in JB: m = m2
                else: err.append(f'{i}: 기출 id 꼴'); continue
            j = JB[m.group(1)]; seenjb.add(j['id'])
            ys = '·'.join(sorted(j['years'], reverse=True))
            if q.get('yrs') != ys: err.append(f"{i}: yrs {q.get('yrs')} ≠ {ys}")
            if q.get('n') != j['n']: err.append(f"{i}: n {q.get('n')} ≠ {j['n']}")
            if bool(q.get('prev')) != (j.get('prof') != '송영하'): warn.append(f"{i}: prev 표시 ≠ 출제 교수 {j.get('prof')}")
        if q.get('from'): frm.add(q['from'])
        qs[re.sub(r'\s+', '', q.get('q', '') + q.get('text', ''))] += 1
    for j in JB:
        if j not in seenjb: err.append(f'기출 {j} 빠짐')
    for p_ in PR:
        if '그림빵' in p_['t']: continue
        if p_['id'] not in frm: warn.append(f"예상 {p_['id']} 옮기지 않음")
    for t, n in qs.items():
        if n > 1: err.append(f'글자까지 같은 문항 {n}개: {t[:40]}')
    c = collections.Counter((q.get('src'), q.get('kind')) for q in D)
    print(K, dict(c), '· 그림', sum(1 for q in D if q.get('fig')), '· mix 있음', sum(1 for q in D if q.get('mix')), '/', len(D))
    ox = [q for q in D if q.get('kind') == 'OX']
    if ox and not (0.35 <= sum(q['a'] for q in ox) / len(ox) <= 0.65): warn.append('OX의 O 비율이 한쪽으로 쏠림')
    if len(D) and sum(1 for q in D if q.get('mix')) / len(D) < 0.7: err.append('mix(헷갈리는 짝 정돈)가 있는 문항이 70% 미만')
    for e in err: print(' ✗', e)
    for w in warn: print(' △', w)
    print(f'✗ {len(err)} · △ {len(warn)}'); return 1 if err else 0
sys.exit(main(sys.argv[1]))
