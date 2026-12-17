#!/usr/bin/env python3
"""사진 퀴즈 Netlify 사이트 묶기: opq_site.py <보완된 퀴즈 html> <출력 폴더>
→ <출력>/opq_site/ (index.html + 저장 함수 + 설정 + 안내) 와 <출력>/opq_site.zip"""
import shutil, sys, zipfile
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
here = Path(__file__).resolve().parent / 'opq_site'
d = out / 'opq_site'
if d.exists(): shutil.rmtree(d)
shutil.copytree(here, d)
shutil.copyfile(src, d / 'index.html')
z = out / 'opq_site.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    for p in sorted(d.rglob('*')):
        if p.is_file(): f.write(p, Path('opq_site') / p.relative_to(d))
print(d, z, f'{z.stat().st_size/1e6:.1f}MB')
