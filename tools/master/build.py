#!/usr/bin/env python3
"""Master Lecture 단일 HTML 조립 — tools/master/README.md 참고.

    python3 tools/master/build.py            # → work/master/<파일 이름>.html
    python3 tools/master/build.py --check    # 자료 검사만

읽는 것: subjects.json(과목 등록표) · data/<과목>.json(내용) · template.html(화면) ·
        docs/packs/img/<SID>/(강의 그림 — 파일 안에 내장) · tools/<sid>/tables.txt(문제풀이 과목 암기 노트 표)
"""
import base64, datetime, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
J = lambda p: json.load(open(os.path.join(HERE, p), encoding='utf-8'))


# ── 표(tables.txt) → 화면용 ──────────────────────────────────────────────
JBY = {}  # 기출 id → 출제 연도(표의 ⭐ 칩)


def jbchip(m):
    ys = (JBY.get(m.group(1)) or '').split('·')
    ys = [y for y in ys if y]
    return '<span class="jbm">⭐ ' + ('·'.join(ys[:4]) + ('…' if len(ys) > 4 else '') if ys else '기출') + '</span>'


def mark(s, br=True):
    """원고 마크업 → HTML({r:빨강}·{e:강조}·{jb:기출}·[[K:쪽]]). 표 칸의 ' / '는 줄바꿈."""
    s = html.escape(s, quote=False)
    s = re.sub(r'\{f:[^{}]*\}', '', s)
    for _ in range(4):
        s = re.sub(r'\{r:([^{}]*)\}', r'<b class="r">\1</b>', s)
        s = re.sub(r'\{e:([^{}]*)\}', r'<span class="em">\1</span>', s)
        s = re.sub(r'\{[un]:([^{}]*)\}', r'\1', s)
        s = re.sub(r'\{jb:([^{}]*)\}', jbchip, s)
    s = re.sub(r'\s*\[\[\w+:([\d\-,~ ]+)\]\]', r' <span class="small">p.\1</span>', s)
    s = s.replace('==', '')
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'[ \t]+', ' ', s).strip()
    if br:
        s = re.sub(r'\s+/\s+', '<br>', s)
    return s


def parse_tables(path, keys):
    out = []
    cur = None
    for ln in open(path, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln.startswith('#TBL '):
            parts = [x.strip() for x in ln[5:].split(' | ')]
            meta = dict(p.split('=', 1) for p in parts[1:] if '=' in p)
            cur = dict(title=parts[0], k=meta.get('k', ''), sum=meta.get('sum') == '1',
                       src=re.findall(r'\[\[\w+:([\d\-]+)\]\]', meta.get('src', '')), head=[], rows=[], note=[])
            decks = set(re.findall(r'\[\[(\w+):', meta.get('src', '')))
            old25 = '📜' in parts[0] or (decks and cur['k'] not in decks)   # 12-17 25 덱만 근거인 표 = 26 범위 밖
            if cur['k'] in keys and not old25:
                out.append(cur)
        elif cur is None:
            continue
        elif ln.startswith('H:'):
            cur['head'] = [x.strip() for x in ln[2:].split(' | ')]
        elif ln.startswith('R:'):
            cur['rows'].append([unold(x.strip(), cur['k']) for x in ln[2:].split(' | ')])
        elif ln.startswith('N:'):
            if '📜' not in ln:   # 25 기출 근거 안내 줄은 26 범위 밖
                cur['note'].append(ln[2:].strip())
    return out


TRIM = os.path.join(HERE, 'make', 'review', 'trim26.json')
OLDJB = {j for v in (json.load(open(TRIM, encoding='utf-8')).values() if os.path.exists(TRIM) else []) for j in v['oldjb']}


def unold(s, k):
    """표 칸의 '📜 {jb:…}' 묶음 중 26 범위 밖 기출(trim26 OLDJB)만인 것을 뺀다."""
    def sub(m):
        ids = re.findall(r'\{jb:([^{}]+)\}', m.group(0))
        left = [i for i in ids if (i if ':' in i else k + ':' + i) not in OLDJB]
        if len(left) == len(ids):
            return m.group(0)
        return (' · 📜 ' + ' '.join('{jb:' + i + '}' for i in left)) if left else ''
    t = re.sub(r'\s*·?\s*📜\s*(?:\{jb:[^{}]+\}[\s,·]*)+(?:\([^()]*\))?', sub, s)
    return s if t == s else (t.strip(' ·/') or '—')


CAT_RULES = [
    ('sum', r'전체정리'),
    ('num', r'숫자|수치|기한|기간|몇 명|몇 년|연도|벌금|과태료|벌칙|본인부담|등급 — 점수|주기'),
    ('who', r'주체|누가|기관별|기관과|기관 —|지정 —|위원회|신고 —|신고·보고|역할|누구에게'),
    ('cmp', r' vs |↔|구별|견주기|가르기|비교|세 가지와|유형|종류와 분류|상황별'),
    ('def', r'정의|용어|목록|종류|분류|열거|취급자 9|7가지|급여의 종류'),
]


def table_cats(t, over):
    for o in over:
        if t['title'].startswith(o['t']):
            return o.get('cats'), o.get('units')
    cats = [c for c, rx in CAT_RULES if re.search(rx, t['title'])]
    return cats or ['etc'], None


def build_tables(q):
    spec = q.get('tables')
    if not spec:
        return []
    ts = parse_tables(os.path.join(ROOT, spec['file']), set(spec['keys']))
    over = spec.get('over', [])
    out = []
    for t in ts:
        cats, units = table_cats(t, over)
        units = units or spec['keys'][t['k']]
        if spec.get('cat'):
            cats = [spec['cat']]
        n = len(t['head'])
        rows = [(r + [''] * n)[:n] if len(r) != n else r for r in t['rows']]
        title, _, sub = t['title'].partition(' — ')
        out.append(dict(title=title, sub=sub, cats=cats, units=units, sum=t['sum'],
                        head=[mark(x) for x in t['head']],
                        rows=[[mark(x) for x in r] for r in rows],
                        note='<br>'.join(mark(x, br=False) for x in t['note'])))
    for t in q.get('xtables', []):   # 자료에 바로 든 표(통합 감별표 · 병소 한눈표)
        out.append(dict(title=t['title'], sub=t.get('sub', ''), cats=t['cats'], units=t['units'], sum=bool(t.get('sum')), pics=t.get('pics'),
                        head=[mark(x) for x in t['head']], rows=[[mark(x) for x in r] for r in t['rows']],
                        note='<br>'.join(mark(x, br=False) for x in t.get('note', []))))
    order = [u['k'] for u in q.get('units', [])]   # 단원 순서대로(그 안에서는 전체정리표 먼저 · 원고 순서)
    out.sort(key=lambda t: (0, 0, 0) if t['cats'][0] == 'ddx' else   # 통합 감별표는 쓴 순서 그대로
             (1, min([order.index(u) for u in t['units'] if u in order] or [99]), not t['sum']))
    return out


# ── 그림: 쪽 그림 · 잘라 낸 사진 조각 · JB 그림 ───────────────────────────
PACKS = {}
TRIMSKIP = {}
IMGSRC = {}   # 사진 조각 → 그 조각이 나온 쪽 그림(누르면 슬라이드 전체)


def pack(sid):
    if sid not in PACKS:
        raw = open(os.path.join(ROOT, 'docs/packs', sid + '.js'), encoding='utf-8').read()
        a = raw.index('JBLHUB.register(') + 16
        PACKS[sid] = json.loads(raw[a:raw.rindex(')')])
    return PACKS[sid]


def page_img(sid, pid, img):
    """쪽 그림 id(예 IMM-27) → (IMG 열쇠, [폭, 높이])"""
    h = pack(sid)['imgf']['lec'].get(pid)
    if not h:
        return None, None
    key = f'{sid}/{pid}.{h}'
    raw = open(os.path.join(ROOT, 'docs/packs/img', sid, f'{pid}.{h}.webp'), 'rb').read()
    if key not in img:
        img[key] = 'data:image/webp;base64,' + base64.b64encode(raw).decode()
    return key, webp_size(raw)


def crop_img(sid, cid, crops, img):
    """사진 조각 id → (IMG 열쇠, [폭, 높이]) — 쪽 그림에서 box(%)를 잘라 넣는다."""
    import io
    from PIL import Image
    c = crops.get(cid)
    if not c:
        return None, None
    key = f'{sid}/c/{cid}'
    full, _ = page_img(sid, c['page'], img)
    if not full:
        return None, None
    if key not in img:
        h = pack(sid)['imgf']['lec'][c['page']]
        im = Image.open(os.path.join(ROOT, 'docs/packs/img', sid, f"{c['page']}.{h}.webp")).convert('RGB')
        w, hh = im.size
        x0, y0, x1, y1 = c['box']
        im = im.crop((int(w * x0 / 100), int(hh * y0 / 100), int(w * x1 / 100), int(hh * y1 / 100)))
        b = io.BytesIO()
        im.save(b, 'WEBP', quality=78, method=6)
        img[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
        img[key + '#wh'] = list(im.size)
        IMGSRC[key] = full
    return key, img[key + '#wh']


def jb_imgs(sid, jbid, img):
    """JB 문항의 그림(팩 카드에 든 것) → {'q': [문제 쪽 그림…], 'a': [답 쪽 그림…]}"""
    import io
    from PIL import Image
    h = pack(sid)['cards'].get(jbid, '')
    out = {'q': [], 'a': []}
    for n, m in enumerate(re.finditer(r'<img alt="(JB 그림[^"]*)"[^>]*src="(data:image/[^"]+)"', h)):
        key = f'{sid}/jb/{jbid}-{n}'
        if key not in img:
            img[key] = m.group(2)
            img[key + '#wh'] = list(Image.open(io.BytesIO(base64.b64decode(m.group(2).split(',', 1)[1]))).size)
        out['a' if '답' in m.group(1) else 'q'].append(dict(k=key, wh=img[key + '#wh']))
    return out


def trim_img(sid, pid, img):
    """쪽 그림의 흰 여백을 잘라 낸 판(답 옆에 작게 붙는 슬라이드가 조금이라도 크게 보이게) — 누르면 쪽 전체."""
    import io
    from PIL import Image, ImageChops
    h = pack(sid)['imgf']['lec'].get(pid)
    if not h:
        return None, None
    key = f'{sid}/t/{pid}'
    if key == TRIMSKIP.get(key):
        return page_img(sid, pid, img)
    if key not in img:
        im = Image.open(os.path.join(ROOT, 'docs/packs/img', sid, f'{pid}.{h}.webp')).convert('RGB')
        box = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
        w, hh = im.size
        if not box or (box[2] - box[0]) * (box[3] - box[1]) > 0.9 * w * hh:
            TRIMSKIP[key] = key
            return page_img(sid, pid, img)   # 여백이 거의 없으면 쪽 그림 그대로
        pad = int(w * 0.012)
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(hh, box[3] + pad)))
        b = io.BytesIO()
        im.save(b, 'WEBP', quality=80, method=6)
        img[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
        img[key + '#wh'] = list(im.size)
    return key, img[key + '#wh']


def resolve(sid, ref, crops, img, errs, who):
    """그림 가리킴 → {k, wh}. 'c:<조각 id>' · 't:<쪽 그림 id>'(여백을 자른 쪽) · '<쪽 그림 id>'"""
    if ref.startswith('c:'):
        k, wh = crop_img(sid, ref[2:], crops, img)
    elif ref.startswith('t:'):
        k, wh = trim_img(sid, ref[2:], img)
    else:
        k, wh = page_img(sid, ref, img)
    if not k:
        errs.append(f'{sid}: {who} 그림 {ref} 없음')
        return None
    return dict(k=k, wh=wh)


def item_imgs(sid, q, crops, img, errs):
    """문항의 그림 가리킴(pic·fig·gb·jbimg)을 IMG 열쇠로 바꾼다."""
    def many(refs):
        out = []
        for r in refs or []:
            cap = ''
            if isinstance(r, dict):
                cap = r.get('cap', ''); r = r['k']
            d = resolve(sid, r, crops, img, errs, q['id'])
            if d:
                if cap:
                    d['cap'] = cap
                out.append(d)
        return out
    pic, fig = many(q.get('pic')), many(q.get('fig'))
    if q.get('jbimg'):
        j = jb_imgs(sid, q['jbimg'], img)
        pic = j['q'] + pic
        fig = [dict(x, cap='복원 답안의 그림') for x in j['a']] + fig
        del q['jbimg']
    for f, v in (('pic', pic), ('fig', fig)):
        if v:
            q[f] = v
        else:
            q.pop(f, None)
    if q.get('gb'):
        d = resolve(sid, q['gb']['k'], crops, img, errs, q['id'])
        if d:
            q['gb'] = dict(d, m=q['gb']['m'])
        else:
            del q['gb']


# ── 문제풀이 과목 ────────────────────────────────────────────────────────
def pnum(p):
    m = re.search(r'\d+', str(p or ''))
    return int(m.group()) if m else 999


def build_quiz(sid, s, img):
    q = J(s['data'])
    items = q['items']
    crops = q.get('crops', {})
    errs = []
    seen = set()
    for i, it in enumerate(items):
        if it['id'] in seen:
            errs.append(f"{sid}: id 중복 {it['id']}")
        seen.add(it['id'])
        it['pn'] = pnum(it.get('p'))
        it['o'] = i
        it.setdefault('tags', [])
        item_imgs(q.get('sid', sid), it, crops, img, errs)
        if it['kind'] in ('FC', 'SA', 'GB'):
            if not (it.get('ans') or '').strip():
                errs.append(f"{sid}: {it['id']} 답 없음")
        elif it['kind'] == 'CZ':
            if not re.search(r'\{\{.+?\}\}', it.get('text', '')):
                errs.append(f"{sid}: {it['id']} 빈칸 없음")
        elif it['kind'] == 'MS':
            if not (isinstance(it.get('a'), list) and it['a']):
                errs.append(f"{sid}: {it['id']} 정답(배열)")
        elif it['kind'] == 'MC':
            if it.get('a') is None and it.get('src') == '기출':
                pass   # JB에 답이 복원되지 않은 기출 — 보여 주되 채점하지 않음
            elif not (isinstance(it.get('a'), int) and 0 <= it['a'] < len(it['opts'])):
                errs.append(f"{sid}: {it['id']} 정답 번호")
        elif not isinstance(it.get('a'), bool):
            errs.append(f"{sid}: {it['id']} OX 정답")
    years = sorted({y for it in items if it.get('src') == '기출' for y in (it['yl'] if 'yl' in it else (it.get('yrs') or '').split('·')) if y}, reverse=True)
    JBY.clear()
    JBY.update({it['id'].split('-J', 1)[1]: it.get('yrs', '') for it in items if it.get('src') == '기출' and '-J' in it['id']})
    tables = build_tables(q)
    for t in tables:   # 표 행 옆 작은 사진
        if t.get('pics'):
            t['pics'] = [[d for d in (resolve(q.get('sid', sid), r, crops, img, errs, t['title']) for r in row) if d] for row in t['pics']]
    return dict(units=q['units'], items=items, tables=tables, years=years), errs


# ── 개념 과목 ────────────────────────────────────────────────────────────
def webp_size(b):
    """WebP 머리에서 [폭, 높이]."""
    k = b[12:16]
    if k == b'VP8X':
        return [1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')]
    if k == b'VP8 ':
        return [int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff]
    if k == b'VP8L':
        n = int.from_bytes(b[21:25], 'little')
        return [(n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1]
    return None


def build_concept(sid, s, img):
    lect = J(s['data'])
    errs = []
    ids = set()
    for l in lect:
        for c in l['cards']:
            if c['id'] in ids:
                errs.append(f"{sid}: 카드 id 중복 {c['id']}")
            ids.add(c['id'])
            for e in c.get('exam', []):   # 그림 문항이면 JB 그림을 붙인다(문제 쪽·답 쪽)
                if ':' not in e[1] and len(e) == 5:
                    j = jb_imgs(l['sid'], e[1], img)
                    if j['q'] or j['a']:
                        e.append(j)
            for f in c.get('fig', []):
                key = f"{l['sid']}/{f['id']}.{f['hash']}"
                p = os.path.join(ROOT, 'docs/packs/img', l['sid'], f"{f['id']}.{f['hash']}.webp")
                if not os.path.exists(p):
                    errs.append(f"{sid}: 그림 파일 없음 {key}")
                    continue
                raw = open(p, 'rb').read()
                f['wh'] = webp_size(raw)   # 화면이 자리를 미리 잡게(그림이 늦게 떠도 글이 밀리지 않음)
                if key not in img:
                    img[key] = 'data:image/webp;base64,' + base64.b64encode(raw).decode()
    return lect, errs


def main():
    reg = J('subjects.json')
    data = dict(subjects=[], concept={}, quiz={})
    img = {}
    errs = []
    for s in reg['subjects']:
        pub = {k: v for k, v in s.items() if k != 'data'}
        data['subjects'].append(pub)
        if s['type'] == 'concept':
            data['concept'][s['id']], e = build_concept(s['id'], s, img)
            if s.get('drill'):
                data['quiz'][s['id']], e2 = build_quiz(s['id'], s['drill'], img)
                e += e2
                pub['drill'] = {k: v for k, v in s['drill'].items() if k != 'data'}
        else:
            data['quiz'][s['id']], e = build_quiz(s['id'], s, img)
        errs += e
    for s in data['subjects']:
        if s['type'] == 'concept':
            ls = data['concept'][s['id']]
            print(f"  {s['name']}: {len(ls)}강 · 카드 {sum(len(l['cards']) for l in ls)} · 기출 회독 {sum(len(c['exam']) for l in ls for c in l['cards'])}")
        else:
            z = data['quiz'][s['id']]
            it = z['items']
            print(f"  {s['name']}: 기출 {sum(1 for x in it if x.get('src') == '기출')} · OX {sum(1 for x in it if x['kind'] == 'OX')} · 예상 객관식 {sum(1 for x in it if x['kind'] == 'MC' and x.get('src') != '기출')} · 표 {len(z['tables'])}")
    for e in errs:
        print('  ✗', e)
    if errs or '--check' in sys.argv:
        sys.exit(1 if errs else 0)
    data['imgsrc'] = IMGSRC
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    enc = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    out = tpl
    for k, v in (('__TITLE__', html.escape(reg['title'])), ('__SUBTITLE__', html.escape(reg['subtitle'])),
                 ('__FOOTNOTE__', html.escape(reg['footnote'])), ('__BUILD__', datetime.date.today().isoformat()),
                 ('__DATA__', enc(data))):
        out = out.replace(k, v, 1)
    # 독립 공유본 — 저장소·사이트 이름·링크가 화면 글에 남지 않게(그림 base64는 빼고 검사 · 대소문자 구분)
    for bad in reg.get('forbid', []):
        if bad in out:
            print(f'  ✗ 금지 문자열 "{bad}" 이 결과물에 있음')
            errs.append(bad)
    if re.search(r'https?://', out):
        print('  ✗ 바깥 링크(http)가 결과물에 있음')
        errs.append('http')
    data_img = {k: v for k, v in img.items() if not k.endswith('#wh')}
    out = out.replace('__IMG__', enc(data_img), 1)
    dst = os.path.join(ROOT, 'work/master')
    os.makedirs(dst, exist_ok=True)
    fn = os.path.join(dst, reg['file'])
    open(fn, 'w', encoding='utf-8').write(out)
    print(f"→ {os.path.relpath(fn, ROOT)} · {len(out.encode()) / 1e6:.1f} MB · 그림 {len(data_img)}장 내장")
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
