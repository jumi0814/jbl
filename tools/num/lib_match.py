"""넘버링 자료 ↔ JB 문항 맞추기(12-08 사용자 "jb 작업하면서 기존의 내가 넘버링 자료 올려놓은거에 문제가 겹치면 이걸 26년도 표시까지 태그 추가해주면서 … 함께 반영")
  .venv/bin/python -I tools/num/lib_match.py [SID…]      # 후보 표 work/num/match_<SID>.md + 자동 확정(글이 거의 같음)을 tools/num/lib_jb.json에
  .venv/bin/python -I tools/num/lib_match.py --apply work/num/match_<SID>.json   # 담당이 확인한 결정({자료 문제 id: [JB id…]})을 lib_jb.json에 합침
읽기: docs/num/lib.js·lib.<FID>.js(자료 — build_lib가 만든 것) · docs/packs/<SID>.js cards(JB 문제 글·답·연도).
쓰기: tools/num/lib_jb.json = {자료 문제 id('lb:<FID>:<해시>'): [JB 문항 id…]} — build_lib가 읽어 자료 문제에 jb(문항 id·aid)·출제 연도(팩 data-yrs — 26판의 25년 포함)·'JB 기출' 표시를 넣음.
규칙: 문제 글(번호·연도 괄호·띄어쓰기·기호 뺌)이 같거나 한쪽이 다른 쪽을 품음(≥ 12자) = 자동 확정 · 비슷함(0.45~) = 후보 표(담당이 답까지 보고 확정 — 같은 주제라도 묻는 범위·조건이 다르면 연결하지 않음: CLAUDE.md '비슷하지만 다른 문항은 별개').
'~id' = 같은 축이지만 다른 문제(관련 기출 칩만 — 연도 배지에는 안 넣음: 묻는 것이 다름) · 자료 문제가 JB 문제의 한 부분(예 JB '이유와 장점' ↔ 자료 '이유')이고 답 글이 그 부분과 같으면 같은 문제로 봄(그 해 시험에 실린 내용).
이미 lib_jb.json에 있는 결정(빈 목록 [] = '맞는 JB 없음'으로 확인함)은 건드리지 않음(--redo면 자동 확정만 다시)."""
import os, sys, re, json, html
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import jblpaths as J

OUT = os.path.join(J.TOOLS, 'num', 'lib_jb.json'); WK = os.path.join(J.WORK, 'num')
TXT = lambda h: html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))
def key(t):
    t = TXT(t)
    t = re.sub(r'\(([^()]{0,60})\)', lambda m: '' if re.fullmatch(r'[\d\s,~·’\'탈짤과거옛날기출객관식서술빈칸예고]+', m.group(1)) else m.group(0), t)   # 연도·짤탈 괄호
    t = re.sub(r'^\s*\d{1,2}(?:-\d)?\s*[.)]\s*', '', t.strip())
    return re.sub(r'[\s\W_]+', '', t).lower()
def dice(a, b):
    if not a or not b: return 0.0
    if a == b: return 1.0
    A = {a[i:i + 2] for i in range(len(a) - 1)}; B = {b[i:i + 2] for i in range(len(b) - 1)}
    return 2 * len(A & B) / (len(A) + len(B)) if A and B else 0.0

def cards(sid):
    p = J._load_js(os.path.join(J.DOCS, 'packs', f'{sid}.js')); out = []
    for cid, h in (p.get('cards') or {}).items():
        m = re.search(r'<[^>]*class="[^"]*\bqtext\b[^"]*"[^>]*>(.*?)</(?:div|p|h\d)>', h, re.S)
        q = TXT(m.group(1)) if m else ''
        a = re.search(r'<section class="ab jbans"[^>]*>(.*?)</section>', h, re.S)
        yrs = re.search(r'data-yrs="([^"]*)"', h); aid = re.search(r'data-aid="([^"]*)"', h)
        out.append({'id': cid, 'q': re.sub(r'\s+', ' ', q).strip(), 'k': key(m.group(1) if m else ''), 'a': re.sub(r'\s+', ' ', TXT(a.group(1)) if a else '').strip()[:400],
                    'yrs': (yrs.group(1).split() if yrs else []), 'aid': aid.group(1) if aid else ''})
    return out

def lib():
    t = open(os.path.join(J.DOCS, 'num', 'lib.js'), encoding='utf-8').read(); L = json.loads(t[t.index('=') + 1:].rstrip().rstrip(';'))
    for x in L:
        d = open(os.path.join(J.DOCS, 'num', f'lib.{x["id"]}.js'), encoding='utf-8').read(); x['d'] = json.loads(d[d.index(']=') + 2:].rstrip().rstrip(';'))
    return L

def main():
    a = sys.argv[1:]
    cur = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    if '--apply' in a:
        f = a[a.index('--apply') + 1]; dec = json.load(open(f, encoding='utf-8')); n = 0
        for k, v in dec.items():
            if not k.startswith('lb:') or not isinstance(v, list): sys.exit(f'꼴이 다름: {k}')
            cur[k] = sorted(set(v)); n += 1
        json.dump(dict(sorted(cur.items())), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(f'lib_jb.json: 결정 {n}개 합침 · 전체 {len(cur)}(연결 {sum(1 for v in cur.values() if v)})'); return
    redo = '--redo' in a; want = {x.upper() for x in a if not x.startswith('--')}
    os.makedirs(WK, exist_ok=True); wrote = set()   # 12-13 같은 과목 자료가 둘 이상(옛 Word + 'by mini')이면 후보 표를 이어 씀(앞 자료 표를 덮지 않게)
    for x in lib():
        sid = x['sid']
        if not sid or (want and sid not in want): continue
        C = cards(sid); rep = [f'# 넘버링 자료 ↔ JB 후보 — {sid} · {x["t"]}({x["id"]})', '',
                               '담당: 후보마다 문제 글과 답을 보고 **같은 문제**(같은 것을 묻고 답 범위가 같음 — 글이 조금 달라도 됨)만 고름. 주제만 같고 묻는 범위·조건이 다르면 연결하지 않음.',
                               f'결정은 work/num/match_{sid}.json에 {{"자료 문제 id": ["JB id", …]}} — 맞는 것이 없으면 빈 목록 [] · 자동 확정(✓)은 틀렸을 때만 다시 적음.', '']
        auto = pend = 0
        for it in x['d']['items']:
            k = key(it['q'])
            if len(k) < 6: continue
            sc = []
            for c in C:
                if len(c['k']) < 6: continue
                s = dice(k, c['k'])
                if min(len(k), len(c['k'])) >= 12 and (k in c['k'] or c['k'] in k): s = max(s, 0.9)
                if s >= 0.45: sc.append((s, c))
            sc.sort(key=lambda z: -z[0]); sc = sc[:4]
            if it['id'] in cur and not redo: continue
            sure = [c for s, c in sc if s >= 0.88]
            if sure and (len(sc) == len(sure) or sc[len(sure)][0] < 0.7):
                cur[it['id']] = sorted({c['id'] for c in sure}); auto += 1
                rep.append(f'- ✓ `{it["id"]}` 「{TXT(it["q"]).strip()[:70]}」 = ' + ' · '.join(f'{c["id"]}({",".join(c["yrs"])})' for c in sure))
                continue
            if not sc: continue
            pend += 1
            rep += ['', f'## `{it["id"]}`', f'- 자료 문제: {re.sub(chr(10), " / ", TXT(it["q"]).strip())[:300]}', f'- 자료 답: {re.sub(r"\\s+", " ", TXT(it["a"]))[:300]}']
            for s, c in sc: rep.append(f'  - 후보 **{c["id"]}** ({s:.2f} · 출제 {",".join(c["yrs"]) or "-"}) 문제: {c["q"][:200]} ‖ 답: {c["a"][:200]}')
        open(os.path.join(WK, f'match_{sid}.md'), 'a' if sid in wrote else 'w', encoding='utf-8').write('\n'.join(rep) + '\n\n'); wrote.add(sid)
        print(f'{sid} {x["t"]}: 문제 {len(x["d"]["items"])} · JB 카드 {len(C)} · 자동 확정 {auto} · 담당 확인 {pend} → work/num/match_{sid}.md')
    json.dump(dict(sorted(cur.items())), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'lib_jb.json: 전체 {len(cur)}(연결 {sum(1 for v in cur.values() if v)})')

if __name__ == '__main__':
    main()
