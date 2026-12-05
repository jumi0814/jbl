import re, html, unicodedata
STARTER = re.compile(r'^\s*(?:\d{1,2}\s?[\).]\s?\S|\d{1,2}\s?[~-]\s?\d{1,2}\s?\)|\d{1,2}-\d\.|\(\s?\d{1,2}\s?\)|[①-⑳㉠-㉭]|[-•·▶▷→※*✓◆■□○●]\s?\S?|[가-하]\.\s|[a-zA-Z][\).]\s|\[답\]|답\s*[:：)]|답\s*$|해설\s*[:：)]|해설\s*$|참고\s*[:：)]|참고\s*$|출처\s*[:：)]|참조\s*[:：)]|\d{6}(?:,\s?\d{6})*_\S|[가나다라마바사아자차카타파하]\s?[:：]\s?\S|유사복원|추가복원|복원 원문|(?:\d{2,4}\s*년?\s*|과거\s*)학습부\s*\)|\*?\s?비슷한 복원|<[^>]+>|\(T/F\)|장점\s*[:：]?\s*$|단점\s*[:：]?\s*$|cf[\.\)]|ex[\.\)]|Q\d|\[[^\]]+\]\s*$|\[[^\]]+\]\s)')
LABEL = re.compile(r'^\s*(\[답\]|답\s*[:：)]?|해설\s*[:：)]?|참고\s*[:：)]?|출처\s*[:：)]|참조\s*[:：)]|\[참[고조]\]\s*[:：]?)(.*)$')   # 12-05 '출처 :' 라벨(OPATH 25판 — 답 상자에 출처가 붙던 것)
LISTM = re.compile(r'^\s*(?:\d{1,2}\s?[\).]|\(\s?\d{1,2}\s?\)|[①-⑳㉠-㉭]|[-•·▶▷→※*✓◆■□○●]|[가-하]\.|[가나다라마바사아자차카타파하]\s?[:：]|[a-zA-Z][\).])\s?')
NUMM = re.compile(r'^\s*(?:\d{1,2}\s?[\).]|\(\s?\d{1,2}\s?\)|[①-⑳]|[가-하]\.)')   # 번호 단계
BULM = re.compile(r'^\s*[-•·▶▷→※*✓◆■□○●]')                                         # 그 아래 세부 항목
HARD = '\u2063'   # 10-25 JBFIX 강제 줄바꿈 표시(INVISIBLE SEPARATOR) — reflow가 지움
glue_inline = [None]   # 12-05 build_glue가 만든 줄 안 띄어쓰기 고침 함수(fix_inline)
_ONE_X = set('이그저한두세네각본전후중내외약총및등수것때더또안못잘좀다큰새첫위밑옆앞뒤온매제타양몇왜즉단곧꼭참늘딱꽤')   # 혼자 서는 한 글자 낱말(앞)
_ONE_Y = set('수것등때중후전내외및더또안못잘좀번개명회년월일시분초배층급형군과면점선쪽칸줄장권편종위차상하측부성적가나다라마를을은는이의에도로와만씩째간쯤제')   # 혼자 서는 한 글자 낱말·조사(뒤)
GLUE = None   # 12-05 사용자 '띄어쓰기 오류가 많고' — build4가 넣는 함수 (앞 글, 다음 줄) → '' 또는 ' ': PDF 단 폭에서 낱말 가운데가 끊긴 줄('아' | '래 문제')은 띄우지 않고 잇기
def _sep(a, b):
    if GLUE is None: return ' '
    try: return GLUE(a, b)
    except Exception: return ' '
_EDGE = re.compile(r'^[^가-힣A-Za-z]+|[^가-힣A-Za-z]+$')
_LIGHT = {'한다', '된다', '하는', '되는', '하여', '되어', '하고', '되고', '하며', '되며', '합니다', '됩니다', '하였다', '되었다', '했다', '됐다', '하면', '되면', '하지', '되지', '하기', '되기', '하므로', '되므로', '함', '됨', '할', '될', '한', '된'}
_PART = {'은', '는', '을', '를', '의', '에', '과', '와', '도', '로', '으로', '에서', '에게', '까지', '부터', '이며', '이고', '이다', '입니다', '습니다', '니다'}   # 줄 첫머리에 홀로 설 수 없는 조사·어미('이'·'가'는 뺌 — '이 경우'·'가.' 번호)
def build_glue(lines):
    """줄 안(끊기지 않은 자리)의 낱말 증거로 판정: 이어 붙인 꼴(x+y)이 줄 안 낱말로 띄어 쓴 꼴(x y)보다 많이 나오면 붙임 · 조사·어미로 시작하는 줄도 붙임.
    증거가 없으면 그대로 띄움(보수적). 글자는 바꾸지 않음(공백만)."""
    from collections import Counter
    pre, big = Counter(), Counter()
    for l in lines:
        ws = [_EDGE.sub('', w).lower() for w in l.split()]
        n = len(ws)
        for i, w in enumerate(ws):
            if not w: continue
            if i + 1 < n and ws[i + 1]: big[(w, ws[i + 1])] += 1
            if 0 < i < n - 1 or n <= 3: pre[w] += 1   # 줄 가운데 낱말만(줄 처음·끝 낱말은 끊긴 조각일 수 있어 뺌 · 짧은 줄은 끊긴 줄이 아님) — 낱말 통째로 같을 때만 증거('감염병예방법'이 '감염병 예방'을 붙이지 않게)
    pfx = Counter(); sfx = Counter()   # 줄 가운데 낱말의 앞머리(2~6자)·끝 세 글자 — 끊긴 자리 조각의 증거
    for l in lines:
        ws = [_EDGE.sub('', w).lower() for w in l.split()]
        for i, w in enumerate(ws):
            if w and (0 < i < len(ws) - 1 or len(ws) <= 3) and '가' <= w[0] <= '힣':
                for k in range(2, min(len(w), 6) + 1): pfx[w[:k]] += 1
                if len(w) >= 3: sfx[w[-3:]] += 1
    def fix_inline(s):
        """줄 안에 원래 들어 있던 낱말 가운데 공백('자 유'·'준 용 한다' — PDF 글층) · 영문 뒤 조사 앞 공백('OSA 를'): 한 글자 조각 + 이어 붙인 꼴이 줄 안 낱말 앞머리로 자주 나올 때만 붙임"""
        if '  ' in s or len(s) < 4: pass
        s = re.sub(r'(?<=[A-Za-z0-9)%])[ ](?=(?:을|를|은|는|의|에|로|으로|와|과|도|에서|이다|입니다)(?:[\s.,)?!]|$))', '', s)
        return s
    glue_inline[0] = fix_inline
    def glue(a, b):
        ta = a.split()[-1] if a.split() else ''; tb = b.split()[0] if b.split() else ''
        if not ta or not tb: return ' '
        ha, hb = '가' <= ta[-1] <= '힣', '가' <= tb[0] <= '힣'
        la, lb = ta[-1].isascii() and ta[-1].isalpha(), tb[0].isascii() and tb[0].islower()
        if not ((ha and hb) or (la and lb)): return ' '
        x = _EDGE.sub('', ta).lower(); y = re.sub(r'[^가-힣A-Za-z]+$', '', tb); yc = re.match(r'[가-힣A-Za-z]+', y).group(0).lower()
        if not x: return ' '
        sp = big[(x, yc)]
        if pre[x + yc] > sp: return ''
        if ha and sp == 0 and (yc in _PART or (yc == '다' and tb[1:2] == '.')): return ''
        if ha and sp == 0 and len(x) >= 2 and yc in _LIGHT and (pfx[x + '하'] + pfx[x + '되'] + pfx[x + '한'] + pfx[x + '된']) >= 1: return ''   # '조절' | '된다' — 하다·되다가 붙는 낱말(줄 안에 '조절하…'·'조절되…'가 있을 때만)
        if ha and sp == 0:   # 끊긴 자리의 조각 — 증거 = 줄 안 낱말의 앞머리(pfx)·끝머리(sfx)
            c = x + yc
            if len(x) == 1 and x not in _ONE_X and (pfx[c[:4]] >= 3 or (pfx[c[:2]] >= 5 and pfx[c[:3]] >= 1)): return ''   # '자' | '유를' · '교' | '수님' · '기' | '재한다'
            if len(yc) == 1 and yc not in _ONE_Y and tb[1:2] in ('', ' ', '.', ',', ')') and (pfx[c] >= 3 if len(x) <= 3 else False or sfx[(x + yc)[-3:]] >= 3): return ''   # '전자문' | '서' · '보관하여' | '야 한다'
            if len(x) >= 2 and len(yc) >= 2 and pfx[x + yc[:2]] >= 3: return ''   # '마약' | '류취급승인자' · '개원신' | '고 시'는 아님(뒤 두 글자 필요)
        return ' '
    return glue
def width(s): return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in s)
CHOICE = re.compile(r'^\s*(?:\d{1,2}(?:\s?[~-]\s?\d{1,2})?\s?\)|\(\s?\d{1,2}\s?\)|[①-⑳])')   # 보기 번호 줄(n) · n~m) · (n) · 원문자)
def stray(prev, s, W):
    """ux2 F12 문제 보기 줄 중간 끊김: 앞 줄이 보기(번호로 시작)이고 마침표·물음표로 끝나지 않았는데, 이 줄은 보기 번호·라벨로 시작하지 않는 짧은 줄 → 앞 보기에 붙일 줄
    (0.2ml 같은 소수로 시작하는 줄은 번호 줄이 아님). verify.py가 같은 규칙으로 남은 줄을 셈"""
    if not CHOICE.match(prev) or re.search(r'[.?？。:：]\s*$', prev): return False
    if CHOICE.match(s) or LABEL.match(s) or (STARTER.match(s) and not re.match(r'^\s*\d+\.\d', s)): return False
    return len(s) <= 40 and width(s) <= W * 0.6
TROW = re.compile(r'^[A-Za-z][A-Za-z0-9 /+()\-]*$')   # 영문 표 행(한글·문장 부호 없음)
def is_thead(s):
    """ux2 fixB VIS10 영문 표 머리 줄: 대문자로 시작하는 줄 · 대문자 낱말 3개↑·문장 부호 없음(예: 'Fused suture Name Description') — 10-05 소문자로 시작하면 앞 줄에서 끊긴 것(ANAT R03 'Coronoid' | 'process / Ramus / Body / Angle')"""
    w = s.split()
    return len(w) >= 3 and s[:1].isupper() and sum(1 for x in w if x[:1].isupper()) >= 3 and not re.search(r'[.,:;?!]', s)
def reflow(text, choices=False):
    raw = [l.rstrip() for l in text.split('\n')]
    lines = [l for l in raw if l.strip()]
    if not lines: return []
    ws = sorted(width(l) for l in lines)
    W = ws[int(len(ws) * 0.9)] if len(ws) >= 6 else max(ws)
    W = max(W, 30)
    out = []; prev_full = False; prev_raw = ''; tbl = False
    for l in lines:
        s = l.strip()
        if s.startswith(HARD):   # 10-25 강제 줄바꿈(subject.py JBFIX가 줄 앞에 넣는 보이지 않는 표시 U+2063) — 앞 줄에 잇지 않고 표시는 지움
            s = s.lstrip(HARD).strip(); tbl = False; out.append(s); prev_full = False; prev_raw = l; continue
        if out and s.startswith('>') and re.search(r'[-=]$', out[-1]):   # 10-25c 사용자 'jb 답안에 -> 등의 기호가 이상하게 깨지는' — PDF 줄 끝에서 끊긴 화살표('accumbens -' | '> frontal') → 띄우지 않고 붙임
            out[-1] += s; prev_full = width(l) >= W * 0.74; prev_raw = l; continue
        if out and GLUE is not None and re.match(r'^다\.(\s|$)', s) and re.search(r'[가-힣]$', out[-1]) and not any(re.match(r'^\s*나\.\s', x) for x in out[-8:]):   # 12-05 검수 OPATH: 줄 끝에서 '…있' | '다. 감별에…'로 끊긴 문장 — '다.'를 '가. 나. 다.' 번호로 보고 잇지 않던 것(앞에 '나.' 줄이 없으면 문장 끝)
            out[-1] += s; prev_full = width(l) >= W * 0.74; prev_raw = l; continue
        single = len(s) == 1 and '가' <= s <= '힣'
        if tbl and (STARTER.match(s) or LABEL.match(s) or not TROW.match(s)): tbl = False
        if tbl and out:   # ux2 fixB VIS10 영문 표 블록: 소문자 한 낱말 줄(skull) = 앞 칸의 끝 · 앞 행이 3낱말 미만이면 아직 한 행 · 그 밖에 대문자로 시작하면 새 행(앞 줄이 넓어도 붙이지 않음)
            if re.fullmatch(r'[a-z]+', s) or len(out[-1].split()) < 3: out[-1] += ' ' + s
            else: out.append(s)
            prev_full = False; prev_raw = l; continue
        if TROW.match(s) and is_thead(s): tbl = True; out.append(s); prev_full = False; prev_raw = l; continue
        nm_ = re.match(r'^(\d{1,2})([.)])\s', s); inl_ = re.findall(r'(?:^|[\s,，:])(\d{1,2})([.)])\s', out[-1]) if out else []
        if out and nm_ and len(inl_) >= 2 and inl_[-1][1] == nm_.group(2) and int(nm_.group(1)) == int(inl_[-1][0]) + 1 and re.search(r'[,，]\s*$', out[-1]):
            out[-1] += ' ' + s                             # 10-05 사용자 '1. 면허종류, 2. 번호, 3. 분량, 4. 용법,' | '5. 용량, 6. 사용기간' — 한 줄 나열(앞 줄에 번호 둘 이상 + 쉼표로 끝남)이 다음 번호에서 끊긴 것 → 이어 붙임
        elif out and not STARTER.match(s) and not LABEL.match(s) and not re.match(r'^\s*(?:<[^>]+>|\[[^\]]+\])\s*$', out[-1]) and not re.search(r'[.?!:：;)\]”"…]\s*$', out[-1]) and (
                re.search(r'(?:[을를에의및]|하고|하며|하여|되어|이며|이고|에서|으로|에게|부터|까지|처럼|보다|에는|에도|으며|지만|는데|[,，]|\b(?:and|or|of|the|to|a|an|in|with|for|by|from|at|on|as|that|which|is|are))\s*$', out[-1]) or (re.match(r'^[a-z(]', s) and not re.match(r'^(?:e\.g|i\.e|cf|ex)\b', s)) or width(out[-1]) >= W * 0.6):
            out[-1] += _sep(out[-1], s) + s                # 10-05 문장 중간 끊김: 앞 줄이 문장부호로 끝나지 않고(조사·접속어·쉼표로 끝나거나 넓은 줄) 다음 줄이 번호·라벨·글머리가 아니면(소문자·여는 괄호로 시작하면 특히) → 이어 붙임
        elif out and out[-1].count('(') > out[-1].count(')') and s.count(')') > s.count('(') and not NUMM.match(s) and not LABEL.match(s) and width(s) <= W:
            out[-1] += _sep(out[-1], s) + s                # 10-05 JB 가독성: 괄호가 열린 채 끊긴 줄('… (necrosis' | '-> degradation products)') → 이어 붙임(글자 그대로)
        elif out and single and len(prev_raw.strip()) == 1 and '가' <= prev_raw.strip() <= '힣':
            out[-1] += s                                   # 세로로 끊긴 표 머리("장"/"점") → 붙임
        elif out and not STARTER.match(s) and (prev_full or prev_raw.rstrip().endswith((',', '，'))) and not prev_raw.rstrip().endswith((':', '：')) and not re.search(r'\(\s*\d{0,2}\s*\)\s*$', prev_raw):   # 12-05 '→ ( 4 )' 빈칸 표시로 끝난 줄 뒤는 새 줄
            out[-1] += _sep(out[-1], s) + s                # 단 폭 때문에 끊긴 줄 → 이어 붙임
        elif choices and out and stray(out[-1], s, W):
            out[-1] += _sep(out[-1], s) + s                # ux2 F12 보기 줄 중간 끊김 → 앞 보기에
        else:
            out.append(s)
        prev_full = width(l) >= W * 0.74
        prev_raw = l
    if GLUE is not None and glue_inline[0]:
        try: out = [glue_inline[0](x) for x in out]
        except Exception: pass
    return out
def same_chars(a, b): return re.sub(r'[\s\u2063]+', '', a) == re.sub(r'[\s\u2063]+', '', b)
SRCREF = re.compile(r'\d{4,6}[_\s]|\d{6}[가-힣A-Za-z]|pf[_ ]|_p\.?\s?\d|\bp\.?\s?\d|\d+\s?pg\b|\d+\s?p\b|PPT|ppt|강의자료|교과서|슬라이드|핸드아웃|\.pdf')
SRCLINE = re.compile(r'^\s*(?:\d{6}(?:,\s?\d{6})*_\S.*(?:p\.?\s?\d|\d\s?p\b|\d\s?pg\b)|[-–]\s*[가-힣]{2,4}\s?교수님\s*p\.?\s?\d[\d,\s\-~]*$)')   # 날짜_교수_강의_쪽 꼴 출처 줄
def render(text, first_bold=False, ans=False, choices=False):
    """논리 줄 단위 HTML. 글자는 원문 그대로, 라벨(답·해설·참고)만 굵게.
    ans=True(JB 답안 칸): 첫 '답' 라벨 줄에 .ans0(크게·흰 칸), 첫 '해설' 라벨부터 끝까지를 .exw로 감싸고
    해설이 6줄 또는 400자를 넘으면 .exw.clamp(허브가 높이를 줄이고 '해설 전체 보기'를 붙임)"""
    L = reflow(text, choices); assert same_chars(text, '\n'.join(L)), 'reflow changed characters'
    h = []; a0 = None; ex_at = None; innum = False; insrc = False; seenlab = False   # 번호 단계 아래 '-'·'·' 줄은 .sub(들여쓰기) — 클래스만, 글자 불변(V04)
    for i, s in enumerate(L):
        m = LABEL.match(s); was_src = insrc; insrc = False
        if first_bold and i == 0:
            h.append(f'<div class="ln q1">{html.escape(s)}</div>')
        elif m:
            lab, rest = m.group(1), m.group(2); seenlab = True
            kind = 'a' if '답' in lab else ('e' if '해설' in lab else 'r')
            extra = ''
            if ans and kind == 'a' and a0 is None: a0 = i; extra = ' ans0' if rest.strip() else ' lab0'   # 값 없는 '답:'은 빈 흰 칸 대신 라벨만
            if ans and kind == 'e' and ex_at is None: ex_at = i
            srcl = kind == 'r' and (not rest.strip() or bool(SRCREF.search(rest))); insrc = srcl and not rest.strip()
            if kind == 'e' and SRCLINE.match(rest) and len(rest) < 220: extra += ' lab-src'   # 12-05 '해설:251113_서광석_…_p.12'처럼 출처뿐인 해설 머리 줄(PHARM4 80줄) — 숨김
            if srcl: extra += ' lab-src'   # 10-05 사용자 'jb원문 해설에 달려있는 출처 표시란은 아예 없애줘' — 출처뿐인 '참고:' 줄은 화면에서 숨김(글자는 그대로 · 내용이 있는 참고 줄은 보임)
            h.append(f'<div class="ln lab lab-{kind}{extra}"><b>{html.escape(lab)}</b>{html.escape(rest)}</div>'); innum = False
            continue
        elif was_src and SRCREF.search(s) and len(s) < 160: h.append(f'<div class="ln lab-src">{html.escape(s)}</div>'); insrc = True; continue
        elif SRCLINE.match(s) and len(s) < 220: h.append(f'<div class="ln lab-src">{html.escape(s)}</div>'); insrc = True; continue   # 12-05 라벨 없이 답 아래 놓인 출처 줄('251111_이우철 pf_…_p.84') — 답처럼 보이지 않게 숨김(글자는 그대로)
        elif LISTM.match(s):
            if NUMM.match(s): cls = ' num'; innum = True
            elif innum and BULM.match(s): cls = ' sub'
            else: cls = ''; innum = False
            h.append(f'<div class="ln li{cls}">{html.escape(s)}</div>')
        elif re.match(r'^(장점|단점)\s*[:：]?\s*$|^<[^>]+>$|^\[[^\]]+\]\s*$', s): h.append(f'<div class="ln hd">{html.escape(s)}</div>')
        else: h.append(f'<div class="ln{" q2" if (first_bold and not seenlab) else ""}">{html.escape(s)}</div>')   # 12-05 사용자 '기출문제의 문단이 나뉘면 문제 강조표시가 사라지거나' — 문제 글 이어지는 문단(보기·라벨 아님)도 강조(.q2)
    if ans and ex_at is not None and (a0 is None or ex_at > a0):
        long_ = len(L) - ex_at > 6 or sum(len(x) for x in L[ex_at:]) > 400
        h = h[:ex_at] + [f'<div class="exw{" clamp" if long_ else ""}">'] + h[ex_at:] + ['</div>']
    return ''.join(h)
if __name__ == '__main__':
    import json
    b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jb_blocks.json')))
    bad = 0; n = 0; before = after = 0
    for ed in b:
        for q in b[ed]:
            t = '\n'.join(q['lines']); L = reflow(t); n += 1
            before += len([x for x in t.split('\n') if x.strip()]); after += len(L)
            if not same_chars(t, '\n'.join(L)): bad += 1
    print('blocks', n, 'char-mismatch', bad, '| lines', before, '→', after)
    for q in b['25']:
        if q['num'] in (4, 32, 22):
            print('-----', q['num']); print('\n'.join(reflow('\n'.join(q['lines']))))
