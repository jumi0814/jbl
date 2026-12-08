"""표 칸 그림 `{f:KEY:쪽@x0,y0,x1,y1=설명}` 미리보기(12-05 병리 정리표·비교표) — 쪽 그림의 그 부분(% 좌표)을 잘라 저장.
  .venv/bin/python tools/tfig.py <SID> <KEY> <쪽> [x0,y0,x1,y1]   → work/_tmp/tfig/<SID>_<KEY>-<쪽>[_x0-y0-x1-y1].jpg (상자를 안 주면 5×5 눈금을 그린 쪽 전체 — 좌표 읽기용)
  .venv/bin/python tools/tfig.py <SID> --check [tables 파일]      → 그 파일(기본 tools/<sid>/tables.txt)의 {f:} 토큰이 문법에 맞고 쪽 그림이 있는지 · 좌표 범위"""
import os, sys, re
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
a = sys.argv[1:]; sid = a[0].upper(); d = sid.lower()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), d)); import subject as S
TF = re.compile(r'\{f:([A-Z0-9]+):(\d+)(?:@([\d.]+),([\d.]+),([\d.]+),([\d.]+))?(?:=([^{}|]*))?\}')
if '--check' in a:
    f = a[a.index('--check') + 1] if len(a) > a.index('--check') + 1 else os.path.join(J.ROOT, 'tools', d, 'tables.txt'); bad = n = 0
    for i, l in enumerate(open(f, encoding='utf-8'), 1):
        for m in re.finditer(r'\{f:[^}]*\}?', l):
            n += 1; t = m.group(0); mm = TF.fullmatch(t)
            if not mm: print(f'✗ {f}:{i} 문법: {t[:60]}'); bad += 1; continue
            k, p = mm.group(1), int(mm.group(2)); pth = S.lec_img_path(k, p) if k in S.LECMAP else None
            if not pth or not os.path.exists(pth): print(f'✗ {f}:{i} 쪽 그림 없음: {k}:{p}'); bad += 1
            if mm.group(3) and not (float(mm.group(3)) < float(mm.group(5)) <= 100 and float(mm.group(4)) < float(mm.group(6)) <= 100): print(f'✗ {f}:{i} 좌표: {t[:60]}'); bad += 1
            if not l.startswith('R:'): print(f'✗ {f}:{i} R: 줄(표 칸)에서만: {t[:40]}'); bad += 1
    pk = os.path.join(J.ROOT, 'docs', 'packs', sid + '.js')   # 12-08 빌드된 표에 `{f:` 글자가 그대로 남았는지(RAD — 표 첫 칸에 넣은 그림이 글자로 보였음 → build4 cell0)
    if os.path.basename(f) == 'tables.txt' and os.path.exists(pk):
        raw = sum(len(re.findall(r'\{f:[^}]*\}', x.get('html', ''))) for x in J._load_js(pk).get('tables', []))
        if raw: print(f'✗ docs/packs/{sid}.js 표에 그림 문법 글자가 그대로 {raw}곳(빌드가 그림으로 바꾸지 못함)'); bad += raw
    print(f'{sid} {os.path.basename(f)}: 표 칸 그림 {n} · ✗ {bad}'); sys.exit(1 if bad else 0)
k, p = a[1], int(a[2]); im = Image.open(S.lec_img_path(k, p)).convert('RGB'); W, H = im.size; out = os.path.join(J.TMP, 'tfig'); os.makedirs(out, exist_ok=True)
if len(a) > 3:
    x0, y0, x1, y1 = (float(v) for v in a[3].split(',')); im = im.crop((int(W * x0 / 100), int(H * y0 / 100), int(W * x1 / 100), int(H * y1 / 100))); f = f'{out}/{sid}_{k}-{p}_{a[3].replace(",", "-")}.jpg'
else:
    dr = ImageDraw.Draw(im)
    for i in range(1, 20):
        c = (255, 0, 0) if i % 2 == 0 else (255, 170, 170)
        dr.line([(W * i // 20, 0), (W * i // 20, H)], fill=c, width=1); dr.line([(0, H * i // 20), (W, H * i // 20)], fill=c, width=1)
        if i % 2 == 0: dr.text((W * i // 20 + 2, 2), str(i * 5), fill=(255, 0, 0)); dr.text((2, H * i // 20 + 2), str(i * 5), fill=(255, 0, 0))
    f = f'{out}/{sid}_{k}-{p}.jpg'
im.save(f, quality=88); print(f, im.size)
