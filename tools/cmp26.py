"""25 ↔ 26 강의자료 추출본 한눈 대조(12-17 — 새 26 자료가 오면 모드(같은 파일·같은 덱 + 26 필기·덱 개편)를 가리는 첫 단계 · 읽기만 함).
사용: .venv/bin/python -I tools/cmp26.py <SID> <26 폴더 앞머리> <25 폴더 앞머리> [--sid25 <SID>]
  예) tools/cmp26.py IMPL4 261215_ 251216_      tools/cmp26.py GERI4 261210_ 250904_ --sid25 GERI
보는 것(work/<SID>/mat/<폴더>/{i,t,o}):
  · 쪽 수 · 쪽 번호 그대로 견줌: 슬라이드 글(글층 t/에서 [주석] 줄을 뺀 글 — 비면 o/ OCR)·쪽 그림 차이 → '같은 덱'인지
  · 26 쪽마다 가장 닮은 25 쪽(쪽이 밀린 개편 덱) → 같음(≥0.95)·바뀜(0.8~0.95)·새로 짬(<0.8)·짝 없는 25 쪽
  · [주석] 줄(= PDF 주석 필기) 수 — 26 필기 쪽 목록 · 25 필기가 26 파일에 그대로 실렸는지(누적본)는 쪽 그림으로 확인할 것
판정 길잡이(SKILL B 2c·2c-1): 쪽 수 같고 쪽 그림이 거의 같음 = 같은 덱(필기만 다름) · 같은 쪽이 드묾 = 덱 개편(전면)
주의: 옛 파일 글층에 필기가 [주석] 표시 없이 섞여 있으면 닮음이 낮게 나옴(12-17 PHARM4 PGX — 이 도구 '같음 3' ↔ 쪽 이미지 대조 '같은 쪽 28 · 바뀐 5 · 새 6') → '덱 개편'으로 나와도 갱신/전면은 작성 담당의 쪽 대조표(<KEY>_cmp26.md)로 정함.
주의: 필기가 글층이 아니라 그림으로 박힌 파일(주석 0줄인데 쪽 그림이 다름)은 그 쪽을 이미지로 직접 볼 것 — 글자 대조만 믿지 않음."""
import os, sys, glob, re, difflib, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def find(sid, pre):
    d0 = os.path.join(ROOT, 'work', sid, 'mat')
    c = [d for d in sorted(os.listdir(d0)) if U.normalize('NFC', d).startswith(pre) and '__' not in d and os.path.isdir(os.path.join(d0, d))]
    if len(c) != 1: sys.exit(f'✗ {sid} "{pre}" 폴더 {len(c)}개: {c}')
    return os.path.join(d0, c[0])
def raw(d, p, sub):
    f = os.path.join(d, sub, f'{p}.txt')
    return open(f, encoding='utf-8', errors='replace').read() if os.path.exists(f) else ''
def slide(d, p):
    r = raw(d, p, 't'); ns = [re.sub(r'\s+', '', l[4:]) for l in r.split('\n') if l.startswith('[주석]')]
    t = re.sub(r'\s+', '', '\n'.join(l for l in r.split('\n') if not l.startswith('[주석]')))
    for n in sorted((x for x in ns if len(x) >= 4), key=len, reverse=True): t = t.replace(n, '')   # FreeText 필기는 본문 글층에도 찍힘 → 슬라이드 글에서 뺌
    return t if t else re.sub(r'\s+', '', raw(d, p, 'o'))
def notes(d, p): return sum(1 for l in raw(d, p, 't').split('\n') if l.startswith('[주석]'))
def pix(a, b, p):
    try:
        from PIL import Image, ImageChops
        x, y = Image.open(f'{a}/i/{p}.jpg').convert('L'), Image.open(f'{b}/i/{p}.jpg').convert('L')
        if x.size != y.size: y = y.resize(x.size)
        h = ImageChops.difference(x, y).histogram(); return sum(h[40:]) / (x.size[0] * x.size[1])
    except Exception: return -1
def main():
    av = sys.argv[1:]; sid5 = None
    if '--sid25' in av: k = av.index('--sid25'); sid5 = av[k + 1].upper(); av = av[:k] + av[k + 2:]
    a = [x for x in av if not x.startswith('--')]
    if len(a) != 3: sys.exit(__doc__)
    sid, p6, p5 = a[0].upper(), a[1], a[2]; sid5 = sid5 or sid
    A, B = find(sid, p6), find(sid5, p5)
    na, nb = len(glob.glob(A + '/i/*.jpg')), len(glob.glob(B + '/i/*.jpg'))
    print(f'26 = {os.path.basename(A)} · {na}쪽\n25 = {os.path.basename(B)} · {nb}쪽')
    SA = [slide(A, p) for p in range(1, na + 1)]; SB = [slide(B, p) for p in range(1, nb + 1)]
    n6 = [(p, notes(A, p)) for p in range(1, na + 1) if notes(A, p)]; n5 = [(p, notes(B, p)) for p in range(1, nb + 1) if notes(B, p)]
    # ① 쪽 번호 그대로
    same = []; diff = []
    for p in range(1, min(na, nb) + 1):
        r = difflib.SequenceMatcher(None, SA[p - 1][:1500], SB[p - 1][:1500]).ratio() if SA[p - 1] or SB[p - 1] else 1.0
        px = pix(A, B, p)
        (same if r > 0.97 and 0 <= px < 0.01 else diff).append((p, round(r, 2), round(px, 3)))
    print(f'\n① 쪽 번호 그대로: 같음 {len(same)} · 다름 {len(diff)}(쪽, 슬라이드 글 닮음, 쪽 그림 차)')
    print('   다른 쪽:', ' '.join(f'{p}({r},{x})' for p, r, x in diff) or '없음')
    pic_same = sum(1 for p, r, x in same + diff if 0 <= x < 0.01)
    # ② 가장 닮은 쪽
    used = set(); rows = []
    for i, x in enumerate(SA, 1):
        best = (0.0, 0)
        for j, y in enumerate(SB, 1):
            if not x or not y: continue
            q = difflib.SequenceMatcher(None, x[:1500], y[:1500]).quick_ratio()
            if q > best[0]: best = (q, j)
        cand = {best[1], i if i <= nb else 0} - {0}; best = (0.0, 0)   # 가장 닮아 보이는 쪽 + 같은 쪽 번호를 정확히 다시 잼
        for j in cand:
            r = 1.0 if not x and not SB[j - 1] else difflib.SequenceMatcher(None, x[:1500], SB[j - 1][:1500]).ratio()
            if r > best[0] or (r == best[0] and j == i): best = (r, j)
        if not x and i <= nb and pix(A, B, i) >= 0 and pix(A, B, i) < 0.01: best = (1.0, i)   # 글 없는 쪽(그림 쪽)은 쪽 그림으로
        rows.append((i, best[1], round(best[0], 2)))
        if best[0] >= 0.8: used.add(best[1])
    s2 = [r for r in rows if r[2] >= 0.95]; c2 = [r for r in rows if 0.8 <= r[2] < 0.95]; n2 = [r for r in rows if r[2] < 0.8]
    print(f'\n② 가장 닮은 25 쪽: 같음 {len(s2)} · 바뀜 {len(c2)} · 새로 짬·글 없음 {len(n2)} · 짝 없는 25 쪽 {nb - len(used)}')
    print('   26→25:', ' '.join(f'{i}→{j}({r})' for i, j, r in rows))
    print('   짝 없는 25 쪽:', [j for j in range(1, nb + 1) if j not in used])
    print(f'\n③ 글층 필기([주석] 줄): 26 = {sum(k for _, k in n6)}줄 · {len(n6)}쪽 {[p for p, _ in n6]}\n                       25 = {sum(k for _, k in n5)}줄 · {len(n5)}쪽   (0줄 ≠ 필기 없음 — 그림으로 박힌 필기·안내 상자는 쪽 이미지로)')
    kind = ('한두 쪽짜리 자료 — 수업 슬라이드가 아니라 안내 쪽인지 이미지로 확인(SKILL B 2c-2 라)' if na <= 2 else '같은 파일·같은 덱(쪽 그림 거의 같음) — 다른 쪽만 이미지로 확인(필기·안내 상자)' if na == nb and pic_same >= 0.9 * na
            else '같은 덱 + 필기 차이로 보임 — 다른 쪽을 이미지로 확인(누적 필기인지 26 필기만인지)' if na == nb and len(same) + len([d for d in diff if d[1] >= 0.75]) >= 0.85 * na
            else '덱 개편으로 보임(전면 후보) — 쪽 이미지로 대조표를 먼저')
    print(f'\n판정 길잡이: {kind}')
if __name__ == '__main__': main()
