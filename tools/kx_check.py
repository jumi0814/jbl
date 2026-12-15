"""해설 디벨롭(KX — guide/handoff/KX_BRIEF.md) 검사: annot K·M 새 기준 · A·N·머리 줄 불변 · 예상 해설 블록(pexp).
  .venv/bin/python tools/kx_check.py <SID> [KEY…] [--tools] [--all] [--nobase]
  annot는 work/<SID>/parts/annot_<KEY>.txt가 있으면 그것(담당이 고치는 조각), --tools면 tools/<sid>/annot.txt.
  KEY를 안 주면 KX를 마친 강의만(K에 '핵심 정리:' 줄이 하나라도 있는 강의) · --all = 모든 강의.
✗ = 고쳐야 함 · △ = 까닭이 맞으면 둠."""
import os, sys, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
args = [a for a in sys.argv[1:] if not a.startswith('--')]; SID = args[0].upper(); sid = SID.lower(); KEYS = [a.upper() for a in args[1:]]
USE_TOOLS = '--tools' in sys.argv; ALL = '--all' in sys.argv; NOBASE = '--nobase' in sys.argv   # --nobase = 기준본(annot_before)과 견주지 않음 — KX 회차 밖(새 강의·새 JB 판·full_check)
ROOT = J.ROOT; KX = os.path.join(ROOT, 'work', SID, 'kx'); PARTS = os.path.join(ROOT, 'work', SID, 'parts')
def blocks(t):
    out = []; cur = None
    for ln in t.split('\n'):
        if ln.startswith('@'): cur = {'head': ln, 'id': ln[1:].split('|')[0].strip(), 'lines': []}; out.append(cur)
        elif cur is not None and ln.strip(): cur['lines'].append(ln)
    return out
def attr(h, k):
    m = re.search(r'\|\s*' + k + r'=([^|]*)', h); return m.group(1).strip() if m else ''
def plain(s): return re.sub(r'\[\[[A-Z0-9]+:[^\]]+\]\]', '', re.sub(r'\{[a-z]+:|\}|==|\*\*', '', s)).strip()
def label(l):
    m = re.match(r'^[KM]:\s*([^:：]{1,40}?)[:：]\s', l); return m.group(1).strip() if m else ''
def pieces(l): return [x.strip() for x in re.split(r'\s/\s', re.sub(r'^[KM]:\s*[^:：]{1,40}?[:：]\s*', '', l)) if x.strip()]
tools_blocks = blocks(open(os.path.join(ROOT, 'tools', sid, 'annot.txt'), encoding='utf-8').read())
bykey = {}
for b in tools_blocks: bykey.setdefault(attr(b['head'], 'lec').split(':')[0], []).append(b)
keys = KEYS or sorted(k for k in bykey if k)
before = {}
bp = os.path.join(KX, 'annot_before.txt')
if os.path.exists(bp) and not NOBASE: before = {b['id']: b for b in blocks(open(bp, encoding='utf-8').read())}
P = None
try: P = J._load_js(os.path.join(ROOT, 'docs', 'packs', SID + '.js'))
except Exception: pass
aids = {x['aid']: x for x in (P['preds'] if P else [])}; jbof = {L['k']: list(L.get('jb') or []) for L in (P['lect'] if P else [])}
bad = warn = 0; done_keys = []
def X(m):
    global bad; bad += 1; print('  ✗ ' + m)
def W(m):
    global warn; warn += 1; print('  △ ' + m)
allpex = {}
for k in keys:
    pf = os.path.join(PARTS, f'annot_{k}.txt')
    if not USE_TOOLS and os.path.exists(pf): bl = blocks(open(pf, encoding='utf-8').read()); src = os.path.relpath(pf, ROOT)
    else: bl = bykey.get(k, []); src = f'tools/{sid}/annot.txt'
    xp = os.path.join(ROOT, 'tools', sid, f'pexp_{k}.txt'); pex = {}
    if os.path.exists(xp):
        for b in blocks(open(xp, encoding='utf-8').read()): pex[b['id']] = b
    allpex.update(pex)
    started = any(label(l).startswith('핵심 정리') for b in bl for l in b['lines'] if l.startswith('K:')) or bool(pex)
    if not (KEYS or ALL) and not started: continue
    done_keys.append(k); print(f'== {SID} {k} — {src} · 문항 {len(bl)} · pexp 블록 {len(pex)}')
    core_ids = set()
    for b in bl:
        v = attr(b['head'], 'v'); K = [l for l in b['lines'] if l.startswith('K:')]; M = [l for l in b['lines'] if l.startswith('M:')]
        o = before.get(b['id'])
        if before and not o: X(f"{b['id']}: 기준본에 없는 새 블록")
        if o:
            if o['head'] != b['head']: X(f"{b['id']}: 머리 줄이 바뀜")
            for t in 'AN':
                if [l for l in o['lines'] if l.startswith(t + ':')] != [l for l in b['lines'] if l.startswith(t + ':')]: X(f"{b['id']}: {t}: 줄이 기준본과 다름(대조·연도 메모는 손대지 않음)")
        if any(not re.match(r'^[KAMN]:\s', l) for l in b['lines']): X(f"{b['id']}: K:/A:/M:/N:로 시작하지 않는 줄")
        strict = v in ('ok', 'part', 'diff')
        core = [l for l in K if label(l).startswith('핵심 정리')]
        if core: core_ids.add(b['id'])
        if not K and not M and not [l for l in b['lines'] if l.startswith('A:')]: continue   # 자료 없는 문항(tier C 등)
        if not core: (X if strict else W)(f"{b['id']}(v={v}): K '핵심 정리:' 줄 없음")
        if len(core) > 1: X(f"{b['id']}: '핵심 정리:' 줄이 {len(core)}개(한 줄로)")
        if len(K) > 5: X(f"{b['id']}: K {len(K)}줄(2~4줄 · 많아야 5)")
        if len(M) > 5: X(f"{b['id']}: M {len(M)}줄(1~4줄 · 많아야 5)")
        for l in K + M:
            n = len(plain(l))
            if n > 520: X(f"{b['id']}: {l[:22]}… {n}자(한 줄 450자 안 — 520 넘음)")
            elif n > 470: W(f"{b['id']}: {l[:22]}… {n}자(450자 안팎이 기준 — 줄이거나 '같은 단원' 줄로)")
            if re.search(r'[★☆]', l): X(f"{b['id']}: ★·☆")
        for l in core:
            pl = plain(l)
            if re.search(r'이 문제|보기\s?[가나다라마]\b|[㉮-㉻]', pl): W(f"{b['id']}: 핵심 정리에 문제에 묶인 말('이 문제'·보기 기호) — 예상 카드가 물려받음")
            if '[[' not in l: W(f"{b['id']}: 핵심 정리에 근거 쪽 [[KEY:쪽]] 없음")
            if len(pl) < 40 and strict: W(f"{b['id']}: 핵심 정리가 너무 짧음({len(pl)}자) — 단원 한 덩어리인지")
        vv = [l for l in M if label(l).startswith('변형 대비')]
        if not vv: (X if strict else W)(f"{b['id']}(v={v}): M '변형 대비:' 줄 없음")
        if len(vv) > 1: X(f"{b['id']}: '변형 대비:' 줄이 {len(vv)}개(한 줄에 ' / '로)")
        for l in vv:
            ps = pieces(l); noar = [p_ for p_ in ps if ' → ' not in p_]
            if noar: X(f"{b['id']}: 변형 대비 조각에 ' → 답'이 없음: {noar[0][:40]}…")
            if len(ps) < 2 and strict: W(f"{b['id']}: 변형 대비 {len(ps)}조각(보통 3~6)")
            if len(ps) > 8: W(f"{b['id']}: 변형 대비 {len(ps)}조각(많음 — 3~6)")
            for p_ in ps:
                if re.search(r'과 섞는 보기\s*$|주의\s*$', plain(p_)) and ' → ' not in p_: X(f"{b['id']}: 답 없는 가리킴: {p_[:40]}")
    # 예상 해설
    for a, b in pex.items():
        u = attr(b['head'], 'u'); K = [l for l in b['lines'] if l.startswith('K:')]; M = [l for l in b['lines'] if l.startswith('M:')]
        if P and a not in aids: X(f'pexp {a[:50]}: 팩에 없는 aid(예상문제 aid는 jobs.md의 ### 줄 그대로)')
        if any(not re.match(r'^[KM]:\s', l) for l in b['lines']): X(f'pexp {a[:40]}: K:/M: 아닌 줄')
        if u and u != '0' and u not in before and u not in {x['id'] for x in tools_blocks} and u not in pex and u not in allpex: X(f'pexp {a[:40]}: u={u[:40]} 가 기출 id도 다른 예상 블록도 아님')
        if (K or M):
            if not any(label(l).startswith('핵심 정리') for l in K): X(f"pexp {a[:40]}: K '핵심 정리:' 줄 없음")
            if any(label(l).startswith('정답') for l in K): X(f"pexp {a[:40]}: '정답:' 줄(답은 pred A:에 — 쓰지 않음)")
            for l in M:
                if label(l).startswith('변형 대비'):
                    noar = [p_ for p_ in pieces(l) if ' → ' not in p_]
                    if noar: X(f"pexp {a[:40]}: 변형 대비 조각에 ' → 답' 없음: {noar[0][:40]}…")
            for l in K + M:
                if len(plain(l)) > 520: X(f'pexp {a[:40]}: {len(plain(l))}자 줄')
        elif not u: X(f'pexp {a[:40]}: 빈 블록(u= 또는 K·M)')
    if P:
        none = []
        for x in P['preds']:
            if x.get('k') != k or x.get('x') or x.get('fn'): continue
            e = pex.get(x['aid'])
            if e and (attr(e['head'], 'u') or any(l.startswith('K:') for l in e['lines'])): continue
            if any(b_ in jbof.get(k, []) and b_ in core_ids for b_ in (x.get('b') or [])): continue
            none.append(x['aid'])
        if none: W(f'예상문제 {len(none)}개에 붙는 해설 없음(물려받을 기출도 pexp 블록도 없음): ' + ' · '.join(a_[-28:] for a_ in none[:4]) + (' …' if len(none) > 4 else ''))
print(f'RESULT {"PASS" if not bad else "FAIL " + str(bad)} · ✗ {bad} · △ {warn} · 강의 {len(done_keys)}')
sys.exit(1 if bad else 0)
