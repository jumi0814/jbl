"""맥 넘버링 자료 올리기(12-08 사용자 "4Q materials 폴더에 넘버링 폴더를 추가해서 거기에 과목별 넘버링 자료를 추가했어 … 업로드해줘")
push_materials.sh가 부름(따로 돌릴 일 없음):
  python3 tools/num_push.py --stage <cloud-materials 작업 폴더> --rev <커밋> [--dry]

찾는 곳: materials/4Q/ 아래 이름에 '넘버링'이 든 폴더(예 materials/4Q/넘버링/) · 그 안의 하위 폴더(과목별)도 전부.
  · Word(.docx) = 그대로 · .doc·.rtf·.odt = 맥 textutil로 .docx로 바꿔서 · .pdf·.hwpx·.hwp·.pages·.xlsx·.pptx·사진 = 그대로(클라우드에서 읽음)
  · 숨김 파일·'~$' 임시 파일·'여기에_넣는_법.txt'는 건너뜀
올리는 자리: cloud-materials 브랜치 work/num/src4q/<폴더 안 경로 그대로(한글 이름은 NFC)> + work/num/src4q/manifest.json(파일마다 크기·sha1)
  · 이미 같은 내용(sha1)이 올라가 있으면 건너뜀 · 고친 파일은 다시 올림 · 맥에서 지운 파일은 브랜치에 남겨 두고 manifest에서만 뺌(클라우드는 manifest만 믿음)
출력: 올린 파일 줄('  + 넘버링 …') · <stage>/.num_add(올릴 경로 — NUL로 구분) · <stage>/.num_n(개수)"""
import os, sys, json, hashlib, shutil, subprocess, unicodedata, tempfile
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS)
OK_EXT = {'.docx', '.doc', '.rtf', '.odt', '.pdf', '.hwpx', '.hwp', '.pages', '.xlsx', '.xls', '.pptx', '.ppt', '.txt', '.md',
          '.jpg', '.jpeg', '.png', '.heic', '.webp'}
CONV = {'.doc', '.rtf', '.odt'}   # 맥 textutil이 .docx로 바꿈
DEST = 'work/num/src4q'

def nfc(s): return unicodedata.normalize('NFC', s)

def roots():
    """materials/4Q/ (또는 materials/) 아래 이름에 '넘버링'이 든 폴더"""
    out = []
    for base in (os.path.join(ROOT, 'materials', '4Q'), os.path.join(ROOT, 'materials')):
        if not os.path.isdir(base): continue
        for x in sorted(os.listdir(base)):
            p = os.path.join(base, x)
            if os.path.isdir(p) and '넘버링' in nfc(x) and p not in out: out.append(p)
    return out

def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def to_docx(src, tmpd):
    """.doc·.rtf·.odt → .docx(맥 textutil) — 못 바꾸면 None(원본 그대로 올림)"""
    if not shutil.which('textutil'): return None
    out = os.path.join(tmpd, os.path.splitext(os.path.basename(src))[0] + '.docx')
    r = subprocess.run(['textutil', '-convert', 'docx', '-output', out, src], capture_output=True, text=True)
    return out if r.returncode == 0 and os.path.exists(out) else None

def main():
    a = sys.argv[1:]
    dry = '--dry' in a
    stage = a[a.index('--stage') + 1] if '--stage' in a else None
    rev = a[a.index('--rev') + 1] if '--rev' in a else None
    R = roots()
    if not R:
        print('  (넘버링 폴더 없음 — materials/4Q/넘버링/ 에 과목별 넘버링 파일을 넣으면 함께 올라감)')
        if stage: open(os.path.join(stage, '.num_n'), 'w').write('0')
        return 0
    old = {}
    if stage and rev:   # 브랜치에 이미 올린 것(manifest)
        r = subprocess.run(['git', '-C', stage, 'show', f'{rev}:{DEST}/manifest.json'], capture_output=True, text=True)
        if r.returncode == 0:
            try: old = {f['p']: f for f in json.loads(r.stdout).get('files', [])}
            except ValueError: old = {}
    files, add, skip = [], [], []
    tmpd = tempfile.mkdtemp(prefix='numpush')
    try:
        for root in R:
            top = nfc(os.path.basename(root))
            for dp, dns, fns in os.walk(root):
                dns[:] = sorted(d for d in dns if not d.startswith('.'))
                for fn in sorted(fns):
                    n = nfc(fn); ext = os.path.splitext(n)[1].lower()
                    if n.startswith('.') or n.startswith('~$') or n == '여기에_넣는_법.txt': continue
                    src = os.path.join(dp, fn)
                    rel_src = nfc(os.path.relpath(src, root))
                    if ext not in OK_EXT: skip.append(f'{top}/{rel_src}'); continue
                    up, conv = src, ''
                    if ext in CONV:
                        c = to_docx(src, tmpd)
                        if c: up, conv = c, ext[1:] + '→docx'
                    rel = nfc(os.path.join(top, os.path.relpath(src, root)))
                    if conv: rel = os.path.splitext(rel)[0] + '.docx'
                    rel = rel.replace(os.sep, '/')
                    h = sha1(up)
                    e = {'p': rel, 'src': f'{top}/{rel_src}', 'size': os.path.getsize(up), 'sha1': h, 'conv': conv}
                    files.append(e)
                    if old.get(rel, {}).get('sha1') == h: continue
                    add.append((rel, up, e))
        print(f'== 넘버링 자료: 폴더 {", ".join(nfc(os.path.relpath(r, ROOT)) for r in R)} · 파일 {len(files)}개 · 새로 올릴 것 {len(add)}개')
        for rel, up, e in add: print(f'  + 넘버링  {rel}' + (f'  ({e["conv"]})' if e['conv'] else '') + ('  (고침)' if rel in old else ''))
        for s in skip: print(f'  ? 넘버링 건너뜀(모르는 형식): {s}')
        gone = sorted(set(old) - {f['p'] for f in files})
        for g in gone: print(f'  - 넘버링 맥에 없음(클라우드 목록에서만 뺌): {g}')
        if any(e['p'].lower().endswith('.pages') for e in files): print('  ! .pages 파일은 Pages에서 [파일 → 내보내기 → Word]로 .docx를 만들어 함께 넣어 주세요(그대로는 읽기 어려움)')
        changed = bool(add) or bool(gone) or (len(old) != len(files))
        if not stage or dry:
            if stage: open(os.path.join(stage, '.num_n'), 'w').write(str(len(add)))
            return 0
        paths = []
        for rel, up, e in add:
            d = os.path.join(stage, DEST, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(up, d); paths.append(f'{DEST}/{rel}')
        if changed:
            m = os.path.join(stage, DEST, 'manifest.json'); os.makedirs(os.path.dirname(m), exist_ok=True)
            json.dump({'v': 1, 'files': files}, open(m, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            paths.append(f'{DEST}/manifest.json')
        open(os.path.join(stage, '.num_add'), 'wb').write(b''.join(p.encode('utf-8') + b'\0' for p in paths))
        open(os.path.join(stage, '.num_n'), 'w').write(str(len(add) + (1 if changed and not add else 0)))
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    return 0

if __name__ == '__main__':
    sys.exit(main())
