import json, os, re, sys
B = os.getcwd()   # 작업 폴더에서 실행한다
TYPES = {'임상', '조직', '영상', '면역형광', '육안', '도식', '기구·절차'}
def main(sid, K):
    p = B + f'/out/pic_{K}.json'
    if not os.path.exists(p): print('✗ 파일 없음'); return 1
    P = json.load(open(p, encoding='utf-8'))['pics']; err = []; warn = []
    pages = {x['page'] for x in json.load(open(B + f'/in/img_{sid}.json'))[K]}
    lp = B + f'/out/les_{K}.json'
    LES = {l['id']: l for l in json.load(open(lp, encoding='utf-8'))['lesions']} if os.path.exists(lp) else {}
    ids = set(); used = set()
    for x in P:
        i = x.get('id', '?')
        if not re.match(rf'^{K}-\d+[a-z]$', i) or i in ids: err.append(f'{i}: id(꼴 {K}-<쪽><a~z>)')
        ids.add(i)
        for f in ('page', 'box', 'type', 'les', 'name', 'see', 'quiz'):
            if f not in x: err.append(f'{i}: {f} 없음')
        if x.get('page') not in pages: err.append(f"{i}: 쪽 {x.get('page')} 그림 없음")
        if i != '?' and not i.startswith(f"{K}-{x.get('page')}") : err.append(f'{i}: id의 쪽 ≠ page')
        b = x.get('box', [])
        if len(b) != 4 or not (0 <= b[0] < b[2] <= 100 and 0 <= b[1] < b[3] <= 100): err.append(f'{i}: box {b}')
        elif (b[2] - b[0]) < 12 or (b[3] - b[1]) < 12: err.append(f'{i}: box 너무 작음')
        if x.get('type') not in TYPES: err.append(f"{i}: type {x.get('type')}")
        for l in x.get('les', []):
            if l not in LES: err.append(f'{i}: les {l} 없음')
            used.add(l)
        if x.get('quiz') and not (x.get('name') or '').strip(): err.append(f'{i}: quiz인데 name 없음')
        if x.get('quiz') and x.get('spoil'): err.append(f'{i}: 답이 보이는 사진(spoil)은 quiz로 쓸 수 없음')
        if re.search(r'<[a-z/]|\*\*|\{[a-z]:', json.dumps(x, ensure_ascii=False)): err.append(f'{i}: 마크업')
    nol = [l['id'] for l in LES.values() if l['id'] not in used and l.get('look') != ['절차·검사']]
    print(f"{K}: 사진 {len(P)} · 문제용 {sum(1 for x in P if x.get('quiz'))} · 사진 붙은 병소 {len(used)}/{len(LES)}")
    if nol: print(' (참고) 사진 없는 병소:', ' '.join(nol))
    for e in err: print(' ✗', e)
    print(f'✗ {len(err)}'); return 1 if err else 0
sys.exit(main(sys.argv[1], sys.argv[2]))
