"""고쳐 넣은 자료·JB 다시 올리기 회귀(12-09 — 사용자 '수정된 자료들이랑 … 수정 JB를 올렸어': 같은 이름의 판은 '이미 올린 것'으로 건너뛰어 오지 않았음)
  .venv/bin/python tools/tests4/q_pushrev.py
  ① 올린 것과 같은 JB·자료 = 다시 올리지 않음 ② JB 글이 바뀜 = '~ JB … (고친 판)' + 브랜치 파일이 새 내용 ③ 쪽이 줄어든 JB = 남은 쪽 파일이 브랜치에서 사라짐
  ④ 자료(mat) 쪽 글이 바뀜 = '~ <SID> … 고친 파일' ⑤ --dry = 알려만 주고 안 올림 ⑥ 다른 폴더는 그대로"""
import os, sys, subprocess, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
T = tempfile.mkdtemp(prefix='qprev_')
def sh(*a, cwd=None, env=None, check=True):
    r = subprocess.run(list(a), cwd=cwd or T, capture_output=True, text=True, env=env)
    if check and r.returncode: raise SystemExit(f'{a} → {r.returncode}\n{r.stdout}\n{r.stderr}')
    return r.returncode, r.stdout + r.stderr
G = ['git', '-c', 'user.email=t@t', '-c', 'user.name=t']
def w(p, s): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
O = os.path.join(T, 'origin.git'); sh('git', 'init', '-q', '--bare', O)
W0 = os.path.join(T, 'seed')
JB0 = {'manifest.json': '{"source":"2026 4Q 치과임플란트학 JB.pdf"}', '1.txt': '쪽1 옛', '2.txt': '쪽2', '3.txt': '쪽3', '1.jpeg': 'J1', '2.jpeg': 'J2', '3.jpeg': 'J3'}
MAT0 = {'t/1.txt': '글1', 't/2.txt': '글2', 'i/1.jpg': 'I1', 'i/2.jpg': 'I2', 'o/1.txt': 'O1'}
for k, v in JB0.items(): w(os.path.join(W0, 'work', 'jb', 'IMPL4_2026', k), v)
for k, v in MAT0.items(): w(os.path.join(W0, 'work', 'IMPL4', 'mat', '261208_가_자료', k), v)
w(os.path.join(W0, 'work', 'jb', 'CONS4_2026', 'manifest.json'), '{}'); w(os.path.join(W0, 'work', 'jb', 'CONS4_2026', '1.txt'), '보존')
w(os.path.join(W0, 'work', 'IMPL4', 'mat', 'index.json'), '{}')
sh('git', 'init', '-q', W0); sh(*G, '-C', W0, 'add', '-f', '.'); sh(*G, '-C', W0, 'commit', '-q', '-m', 'seed'); sh('git', '-C', W0, 'push', '-q', O, 'HEAD:refs/heads/cloud-materials')
R = os.path.join(T, 'jbl'); os.makedirs(os.path.join(R, 'tools'))
for f in ('push_materials.sh', 'folders.py', 'quarters.py', 'quarters.json', 'num_push.py'): shutil.copy(os.path.join(ROOT, 'tools', f), os.path.join(R, 'tools'))
sh('git', 'init', '-q', R); sh('git', '-C', R, 'remote', 'add', 'origin', O)
w(os.path.join(R, 'README'), 'x'); w(os.path.join(R, '.gitignore'), 'work/\nmaterials/\njb/\n'); sh(*G, '-C', R, 'add', '.'); sh(*G, '-C', R, 'commit', '-q', '-m', 'init')
env = dict(os.environ, NO_MATX='1', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
def push(*a): return sh('sh', 'tools/push_materials.sh', *a, cwd=R, env=env, check=False)
def show(p):
    rc, o = sh('git', '-C', O, 'show', 'cloud-materials:' + p, check=False); return o if rc == 0 else None
def files(pre):
    _, o = sh('git', '-c', 'core.quotepath=off', '-C', O, 'ls-tree', '-r', '--name-only', 'cloud-materials', '--', pre); return sorted(x for x in o.split('\n') if x)
# 이 컴퓨터 = 올린 것과 같은 추출본
for k, v in JB0.items(): w(os.path.join(R, 'work', 'jb', 'IMPL4_2026', k), v)
for k, v in MAT0.items(): w(os.path.join(R, 'work', 'IMPL4', 'mat', '261208_가_자료', k), v)
w(os.path.join(R, 'work', 'jb', 'CONS4_2026', 'manifest.json'), '{}'); w(os.path.join(R, 'work', 'jb', 'CONS4_2026', '1.txt'), '보존'); w(os.path.join(R, 'work', 'IMPL4', 'mat', 'index.json'), '{}')
rc, o = push('IMPL4', 'CONS4'); ok(rc == 0 and '~' not in o.replace('~$', '') and '새로 올릴 것 없음' in o, f'① 같은 내용 = 다시 올리지 않음 {o[-160:]!r}')
# JB 고침: 1쪽 글 바뀜 + 3쪽 없어짐
w(os.path.join(R, 'work', 'jb', 'IMPL4_2026', '1.txt'), '쪽1 새'); os.remove(os.path.join(R, 'work', 'jb', 'IMPL4_2026', '3.txt')); os.remove(os.path.join(R, 'work', 'jb', 'IMPL4_2026', '3.jpeg'))
w(os.path.join(R, 'work', 'IMPL4', 'mat', '261208_가_자료', 't', '2.txt'), '글2 필기 더함')
rc, o = push('IMPL4', 'CONS4', '--dry'); ok(rc == 0 and '~ JB  IMPL4_2026 (고친 판)' in o and '고친 파일' in o and show('work/jb/IMPL4_2026/1.txt') == '쪽1 옛', f'⑤ --dry = 알려만 줌 {o[-220:]!r}')
rc, o = push('IMPL4', 'CONS4'); ok(rc == 0 and '~ JB  IMPL4_2026 (고친 판)' in o, f'② 고친 JB를 찾음 {o[-260:]!r}')
ok(show('work/jb/IMPL4_2026/1.txt') == '쪽1 새', '② 브랜치 JB 1쪽 = 새 글')
ok(files('work/jb/IMPL4_2026') == ['work/jb/IMPL4_2026/' + x for x in sorted(['1.jpeg', '1.txt', '2.jpeg', '2.txt', 'manifest.json'])], f"③ 없어진 쪽 파일이 브랜치에서도 사라짐 {files('work/jb/IMPL4_2026')}")
ok('~ IMPL4  261208_가_자료' in o and show('work/IMPL4/mat/261208_가_자료/t/2.txt') == '글2 필기 더함' and show('work/IMPL4/mat/261208_가_자료/i/1.jpg') == 'I1', '④ 고친 자료 = 바뀐 글 + 나머지 그대로')
ok(show('work/jb/CONS4_2026/1.txt') == '보존' and '~ JB  CONS4_2026' not in o, '⑥ 안 고친 판은 그대로')
rc, o = push('IMPL4', 'CONS4'); ok(rc == 0 and '새로 올릴 것 없음' in o, '① 다시 돌리면 올릴 것 없음')
shutil.rmtree(T, ignore_errors=True)
print('RESULT ' + ('PASS' if not F else f'FAIL {len(F)}')); sys.exit(1 if F else 0)
