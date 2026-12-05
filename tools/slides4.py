"""한 쪽에 슬라이드 여러 장인 핸드아웃의 큰 쪽 그림(mat/<파일id>__w2200/i)을 슬라이드 한 장씩으로 자름(12-05 HINS 송영하 — 사용자 '모든 강의본 사진이 각각 해당하는 카드마다').
  .venv/bin/python tools/slides4.py <SID> <파일id 앞머리> [--grid 2x2]
→ work/<SID>/mat/<파일id>__slides/i/<n>.jpg (n = (쪽-1)×칸수 + 칸 — 왼쪽 위 → 오른쪽 위 → 왼쪽 아래 → 오른쪽 아래 = 핸드아웃 'Slide n' 차례) · 빈 칸(끝 쪽)은 건너뜀
쓰는 법: subject.py LECMAP '<KEY>S': ('<KEY>Si', '… 슬라이드') + IMG_ALIAS '<KEY>S': '<KEY>' + PAGE_LABEL '<KEY>S': 'Slide ' · work/<SID>/lec/<KEY>Si → ../mat/<파일id>__slides/i
  원고 `F: <KEY>S:<n>=캡션` · 예상 `f=<KEY>S:<n>`(가림막 m= 은 그 슬라이드 그림 기준 %) — 쪽 칩·쪽 범위는 원래 쪽 그대로"""
import os, sys, re, glob, unicodedata
from PIL import Image, ImageStat
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jblpaths as J
a = sys.argv[1:]; sid, pre = a[0].upper(), a[1]; gx, gy = (int(x) for x in (a[a.index('--grid') + 1] if '--grid' in a else '2x2').split('x'))
nfc = lambda s: unicodedata.normalize('NFC', s)
mat = J.work(sid, 'mat'); hit = [d for d in os.listdir(mat) if nfc(d).startswith(pre) and re.search(r'__w\d+$', d)]
if len(hit) != 1: sys.exit(f'✗ {sid} {pre}: 큰 쪽 그림 폴더 {hit}')
src = os.path.join(mat, hit[0], 'i'); dst = os.path.join(mat, re.sub(r'__w\d+$', '__slides', hit[0]), 'i'); os.makedirs(dst, exist_ok=True)
pages = sorted(int(os.path.basename(f)[:-4]) for f in glob.glob(src + '/*.jpg')); n = 0
for p in pages:
    im = Image.open(f'{src}/{p}.jpg').convert('RGB'); W, H = im.size
    for r in range(gy):
        for c in range(gx):
            k = (p - 1) * gx * gy + r * gx + c + 1
            q = im.crop((W * c // gx, H * r // gy, W * (c + 1) // gx, H * (r + 1) // gy))
            if ImageStat.Stat(q.convert('L')).stddev[0] < 6: continue   # 빈 칸
            q.save(f'{dst}/{k}.jpg', quality=88); n += 1
print(f'{sid} {hit[0]}: {len(pages)}쪽 → 슬라이드 {n}장 · {dst}')
