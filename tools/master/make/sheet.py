"""쪽 그림 보기 도구.
  python3 sheet.py <SID> <KEY>            # 훑어보기 묶음(쪽 9장씩) → sheets/<KEY>_ov<n>.png
  python3 sheet.py <SID> <KEY> 12 13 27   # 그 쪽들에 10% 눈금을 그린 그림 → sheets/<KEY>-<쪽>.png (box 좌표 잡기용)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
B = os.getcwd()   # 작업 폴더에서 실행한다
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'   # 저장소
def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
def path(sid, x): return R + f"docs/packs/img/{sid}/{x['id']}.{x['hash']}.webp"
def main():
    sid, key = sys.argv[1], sys.argv[2]; pages = [int(x) for x in sys.argv[3:]]
    L = json.load(open(B + f'/in/img_{sid}.json'))[key]
    os.makedirs(B + '/sheets', exist_ok=True)
    if not pages:
        for n in range(0, len(L), 9):
            W, H = 560, 420; sh = Image.new('RGB', (W * 3, (H + 26) * 3), 'white'); d = ImageDraw.Draw(sh)
            for i, x in enumerate(L[n:n + 9]):
                im = Image.open(path(sid, x)).convert('RGB'); im.thumbnail((W - 8, H - 8))
                ox, oy = (i % 3) * W + 4, (i // 3) * (H + 26) + 24
                sh.paste(im, (ox, oy)); d.text((ox, oy - 22), f"p.{x['page']}  ({x['id']})", fill='red', font=font(18))
            fn = B + f'/sheets/{key}_ov{n // 9 + 1}.png'; sh.save(fn); print(fn)
        return
    by = {x['page']: x for x in L}
    for p in pages:
        if p not in by: print('쪽 없음', p); continue
        im = Image.open(path(sid, by[p])).convert('RGB'); w, h = im.size; d = ImageDraw.Draw(im)
        for i in range(1, 10):
            x, y = w * i // 10, h * i // 10
            d.line([(x, 0), (x, h)], fill=(255, 0, 0), width=1); d.line([(0, y), (w, y)], fill=(255, 0, 0), width=1)
            d.text((x + 2, 2), str(i * 10), fill=(255, 0, 0), font=font(15)); d.text((2, y + 2), str(i * 10), fill=(255, 0, 0), font=font(15))
        fn = B + f'/sheets/{key}-{p}.png'; im.save(fn); print(fn, f'{w}x{h}')
main()
