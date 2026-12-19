"""땡시 퀴즈 문항 미리보기(12-19) — 담당이 자른 그림·가림막·번호가 맞는지 눈으로 보는 용도.
사용: .venv/bin/python tools/quiz/qz_preview.py <SID> <UNIT> [id …] [--page <LEC>:<쪽>] [--grid]
  <UNIT> = tools/quiz/<sid>/<UNIT>.json
  · 기본: 문항마다 두 장 붙인 그림(왼쪽 = 시험 화면 — 가림막·번호 / 오른쪽 = 가림막 걷은 것) + 아래 문제·답 → work/<SID>/quiz/prev/<UNIT>_<n>.png(한 장에 6문항)
  · --page HNA:24 : 그 쪽 그림 전체에 10% 눈금을 그려 줌(좌표 잡기용) → work/<SID>/quiz/prev/page_<LEC>_<쪽>.png
  · 꼴 검사(✗)도 함께 출력."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qz_lib as Q
from PIL import Image, ImageDraw, ImageFont
def font(sz):
    for f in ('/usr/share/fonts/truetype/nanum/NanumGothic.ttf', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f):
            try: return ImageFont.truetype(f, sz)
            except Exception: pass
    return ImageFont.load_default()
def page_grid(sid, lec, pg):
    S = Q.subject(sid); it = {'lec': lec, 'page': pg}
    im = Image.open(Q.src_path(sid, it, S)).convert('RGB'); W, H = im.size; d = ImageDraw.Draw(im); f = font(13)
    for k in range(0, 101, 5):
        x = k * W / 100; y = k * H / 100; col = (255, 80, 80) if k % 10 == 0 else (255, 190, 80)
        d.line([(x, 0), (x, H)], fill=col, width=1); d.line([(0, y), (W, y)], fill=col, width=1)
        if k % 10 == 0:
            d.text((x + 2, 2), str(k), fill=(255, 255, 0), font=f); d.text((2, y + 2), str(k), fill=(255, 255, 0), font=f)
    out = os.path.join(Q.ROOT, 'work', sid, 'quiz', 'prev', f'page_{lec}_{pg}.png'); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); print(out, f'{W}x{H}')
def render(sid, it, S, w=520):
    a = Q.crop_img(sid, it, S); sc = w / a.size[0]; a = a.resize((w, max(1, round(a.size[1] * sc)))); b = a.copy()
    d = ImageDraw.Draw(a); f = font(15)
    for m in it.get('masks') or []:
        x0, y0 = Q.rel(it, m[0], m[1]); x1, y1 = Q.rel(it, m[2], m[3])
        d.rectangle([x0 * a.size[0] / 100, y0 * a.size[1] / 100, x1 * a.size[0] / 100, y1 * a.size[1] / 100], fill=(60, 60, 60), outline=(255, 200, 0), width=2)
    for k in it.get('marks') or []:
        x, y = Q.rel(it, k['x'], k['y']); x = x * a.size[0] / 100; y = y * a.size[1] / 100
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(255, 220, 0), outline=(0, 0, 0)); d.text((x - 5, y - 9), str(k['n']), fill=(0, 0, 0), font=f)
    H = max(a.size[1], b.size[1]); out = Image.new('RGB', (w * 2 + 6, H + 78), 'white'); out.paste(a, (0, 0)); out.paste(b, (w + 6, 0))
    d = ImageDraw.Draw(out); f2 = font(14)
    d.text((4, H + 2), f"{it['id']} [{it.get('sec')}·{it.get('pr')}] {it.get('lec') or 'JB'} p.{it.get('page') or (it.get('jb') or {}).get('page')} · {it.get('grp', '')}", fill=(160, 0, 0), font=f2)
    d.text((4, H + 22), ('Q ' + it.get('q', ''))[:95], fill=(0, 0, 0), font=f2)
    d.text((4, H + 42), ('A ' + ' / '.join(it.get('a') or []))[:95], fill=(0, 90, 0), font=f2)
    d.text((4, H + 60), ('기출 ' + ','.join(it.get('jbq') or []) + ' ' + str(it.get('yrs', '')))[:95], fill=(90, 90, 90), font=f2)
    return out
def main():
    av = sys.argv[1:]
    if '--page' in av:
        sid = av[0].upper(); lec, pg = av[av.index('--page') + 1].split(':'); page_grid(sid, lec, int(pg)); return
    if len(av) < 2: sys.exit(__doc__)
    sid, unit = av[0].upper(), av[1]; ids = [x for x in av[2:] if not x.startswith('--')]
    S = Q.subject(sid); items = Q.load_items(sid, [unit])
    bad = Q.check(sid, items, S)
    for b in bad: print('✗', b)
    print(f'{unit}: 문항 {len(items)} · ✗ {len(bad)}')
    sel = [it for it in items if not ids or it['id'] in ids]
    okit = [it for it in sel if not any(f" {it.get('id')}:" in b for b in bad)]
    d = os.path.join(Q.ROOT, 'work', sid, 'quiz', 'prev'); os.makedirs(d, exist_ok=True)
    for n in range(0, len(okit), 6):
        tiles = [render(sid, it, S) for it in okit[n:n + 6]]
        w = max(t.size[0] for t in tiles); cols = 2; rows = (len(tiles) + 1) // 2; hs = [max(t.size[1] for t in tiles[r * 2:r * 2 + 2]) for r in range(rows)]
        sheet = Image.new('RGB', (w * cols + 10, sum(hs) + 10 * rows), (200, 200, 200)); y = 0
        for r in range(rows):
            for c, t in enumerate(tiles[r * 2:r * 2 + 2]): sheet.paste(t, (c * (w + 10), y))
            y += hs[r] + 10
        out = os.path.join(d, f"{unit}_{'sel' if ids else ''}{n // 6 + 1}.png"); sheet.save(out); print(out, ' '.join(it['id'] for it in okit[n:n + 6]))
if __name__ == '__main__': main()
