import json, os, re, sys
B = os.path.dirname(os.path.abspath(__file__)); R = '/home/user/jbl/'   # 작업 폴더에 복사해 돌린다(R = 저장소)
KEYS = ['BX', 'REQ', 'IMM', 'OPMD', 'INFX', 'SOFT', 'BNT', 'ODT', 'PIG']
norm = lambda s: re.sub(r'[\s·,()\[\]{}:\-–—/]+', '', s).lower()
def main():
    p = os.path.join(B, 'out/ddx.json')
    if not os.path.exists(p): print('✗ 파일 없음'); return 1
    T = json.load(open(p, encoding='utf-8')); err = []; warn = []
    LES = {}; corp = {}
    for k in KEYS:
        fp = os.path.join(B, f'out/les_{k}.json')
        d = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else {'lesions': []}
        for l in d['lesions']: LES[l['id']] = l
        t = open(R + f'tools/opath/lec_{k}.txt', encoding='utf-8').read() + json.dumps(d, ensure_ascii=False)
        cp = os.path.join(B, f'out/concept_{k}.json')
        if os.path.exists(cp): t += open(cp, encoding='utf-8').read()
        corp[k] = norm(t)
    tb = open(R + 'tools/opath/tables.txt', encoding='utf-8').read()
    allc = ''.join(corp.values()) + norm(tb)
    if not (10 <= len(T) <= 18): err.append(f'표 수 {len(T)}(12~18)')
    multi = 0
    for ti, t in enumerate(T):
        n = f"표{ti + 1}"
        for f in ('title', 'sub', 'lecs', 'head', 'rows', 'note'):
            if f not in t: err.append(f'{n}: {f} 없음')
        if not set(t.get('lecs', [])) <= set(KEYS) or not t.get('lecs'): err.append(f'{n}: lecs')
        multi += len(t.get('lecs', [])) >= 2
        h = t.get('head', [])
        if not (3 <= len(h) <= 6): err.append(f'{n}: 열 {len(h)}')
        rows = t.get('rows', [])
        if not (3 <= len(rows) <= 12): err.append(f'{n}: 행 {len(rows)}')
        for ri, r in enumerate(rows):
            m = f'{n} 행{ri + 1}'
            c = r.get('c', [])
            if len(c) != len(h): err.append(f'{m}: 칸 수 {len(c)} ≠ {len(h)}')
            if not r.get('les'): err.append(f'{m}: les 없음')
            for i in r.get('les', []):
                if i not in LES: err.append(f'{m}: les {i} 없음')
                elif i.split('-')[0] not in t.get('lecs', []): err.append(f'{m}: {i} 강의가 lecs에 없음')
            txt = ' '.join(c)
            if '{r:' not in txt: warn.append(f'{m}: 빨간 핵심어 없음')
            if re.search(r'<[a-z/]|\*\*', txt): err.append(f'{m}: HTML·마크다운')
            for x in c:
                if len(re.sub(r'\{r:|\}', '', x)) > 150: err.append(f'{m}: 칸 너무 김({len(x)})')
                if x.count('{') != x.count('}'): err.append(f'{m}: 괄호 짝')
            own = ''.join(corp[k] for k in t.get('lecs', []) if k in corp) + norm(tb)
            for w in re.findall(r'\{r:([^{}]*)\}', txt):
                if norm(w) and norm(w) not in own: warn.append(f'{m}: 빨간 낱말 「{w}」 그 강의 자료에서 못 찾음')
            for w in set(re.findall(r'(?<![A-Za-z])[A-Z][A-Z0-9]{1,6}(?![a-z])', txt)):
                if w.lower() not in allc: err.append(f'{m}: 자료에 없는 약어 {w}')
            if 'old' in [k for i in r.get('les', []) if i in LES for k, v in LES[i].items() if k == 'old' and v] and all(LES[i].get('old') for i in r['les'] if i in LES) and '옛 기출' not in c[0]:
                err.append(f'{m}: 26 자료 밖 병소인데 (옛 기출) 표시 없음')
        for x in t.get('note', []):
            for y in re.findall(r'(?<!\d)(1[6-9]|2[0-5])(?=\s*[·→년]|\s*$)', x): pass
    if multi * 2 < len(T): err.append(f'강의 2개 이상에 걸친 표 {multi}/{len(T)} — 절반 미만')
    print(f'표 {len(T)} · 행 {sum(len(t.get("rows", [])) for t in T)} · 강의 2개 이상 {multi}')
    for e in err: print(' ✗', e)
    for w in warn: print(' △', w)
    print(f'✗ {len(err)} · △ {len(warn)}')
    return 1 if err else 0
sys.exit(main())
