import json, os, sys
B = os.path.dirname(os.path.abspath(__file__))
BAN = ['제시한 진술', '위 올바른 개념', '강의 기준과 일치', '틀린 진술입니다', '맞는 진술입니다', '해설 참조', '올바른 개념을 확인', '위 문제', '같은 목록', '위와 같음']
TAGS = {'수치', '주체', '혼동', '정의', '절차', '벌칙', '연혁', '판례'}
def L(p, d=None):
    p = os.path.join(B, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d
def main(u):
    unit = L(f'in/unit_{u}.json'); pf = L(f'out/{u}_predfix.json', {}); px = L(f'out/{u}_predx.json')
    err = []
    if px is None:
        print(f'✗ out/{u}_predx.json 없음'); return 1
    n = 0
    for p in unit['pred']:
        fx = pf.get(p['id'], {})
        if p['kind'] != 'MC' or fx.get('drop'): continue
        n += 1
        x = px.get(p['id'])
        if not x: err.append(f"{p['id']}: 없음"); continue
        opts = x.get('opts') or fx.get('opts') or p['opts']
        ex = x.get('expl') or []
        if len(ex) != len(opts): err.append(f"{p['id']}: expl {len(ex)}개 ≠ 보기 {len(opts)}개"); continue
        for i, e in enumerate(ex):
            if not isinstance(e, str) or len(e.strip()) < 20: err.append(f"{p['id']}: 보기 {i+1} 해설 짧음")
        if len(set(ex)) != len(ex): err.append(f"{p['id']}: 같은 해설이 두 보기에")
        if len((x.get('why') or '').strip()) < 40: err.append(f"{p['id']}: why 짧음")
        if not (x.get('tip') or '').strip(): err.append(f"{p['id']}: tip 없음")
        t = x.get('tags') or []
        if not t or not set(t) <= TAGS or len(t) > 3: err.append(f"{p['id']}: tags {t}")
        blob = json.dumps(x, ensure_ascii=False)
        for b in BAN:
            if b in blob: err.append(f"{p['id']}: 금지 문구 \"{b}\"")
        if '[p.' in blob: err.append(f"{p['id']}: [p.N] → (p.N)")
        if '<' in blob and '>' in blob and ('<b' in blob or '<br' in blob): err.append(f"{p['id']}: HTML")
        ok = x.get('ok') or fx.get('ok') or p['ok']; a = x.get('a', fx.get('a', p['a']))
        if not isinstance(a, int) or not 0 <= a < len(opts): err.append(f"{p['id']}: a={a}")
    extra = set(px) - {p['id'] for p in unit['pred']}
    if extra: err.append(f'모르는 id {sorted(extra)}')
    print(f'{u}: 예상 객관식 {n} · predx {len(px)}')
    for e in err: print(' ✗', e)
    print(f'✗ {len(err)}')
    return 1 if err else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
