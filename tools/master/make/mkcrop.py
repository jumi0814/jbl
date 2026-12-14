"""out/pic_<KEY>.json의 box대로 잘라 확인용 묶음을 만든다.
  python3 mkcrop.py <SID> <KEY>   → crop/<KEY>_sheet<n>.png (12장씩 · 조각마다 id) — 반드시 눈으로 확인
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
B = os.getcwd()   # 작업 폴더에서 실행한다
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'   # 저장소
def font(n):
    p = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    return ImageFont.truetype(p, n) if os.path.exists(p) else ImageFont.load_default()
sid, key = sys.argv[1], sys.argv[2]
L = {x['page']: x for x in json.load(open(B + f'/in/img_{sid}.json'))[key]}
P = json.load(open(B + f'/out/pic_{key}.json'))['pics']
W, H = 420, 330; n = 0
for s in range(0, len(P), 12):
    sh = Image.new('RGB', (W * 4, (H + 26) * 3), 'white'); d = ImageDraw.Draw(sh)
    for i, x in enumerate(P[s:s + 12]):
        pg = L[x['page']]; im = Image.open(R + f"docs/packs/img/{sid}/{pg['id']}.{pg['hash']}.webp").convert('RGB'); w, h = im.size
        x0, y0, x1, y1 = x['box']; c = im.crop((int(w * x0 / 100), int(h * y0 / 100), int(w * x1 / 100), int(h * y1 / 100))); c.thumbnail((W - 8, H - 8))
        ox, oy = (i % 4) * W + 4, (i // 4) * (H + 26) + 24
        sh.paste(c, (ox, oy)); d.text((ox, oy - 22), x['id'] + (' Q' if x.get('quiz') else ''), fill='red', font=font(17))
    n += 1; fn = B + f'/crop/{key}_sheet{n}.png'; sh.save(fn); print(fn)
