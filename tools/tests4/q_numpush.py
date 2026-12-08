"""넘버링 자료 올리기 회귀(12-08 — tools/num_push.py + tools/push_materials.sh 2b)
임시 저장소(가짜 origin · cloud-materials 브랜치)에 맥 모양 materials/4Q/넘버링/<과목>/(한글 이름 NFD · 띄어쓰기 · 임시 파일 · 모르는 형식)을 만들고:
  ① push_materials.sh --dry = 넘버링 줄이 보이고 아무것도 안 올림 ② push_materials.sh = work/num/src4q/<NFC 경로> + manifest.json만 올림(다른 경로 그대로)
  ③ 다시 = '새로 올릴 것 없음' ④ 파일을 고치면 그 파일만(고침) ⑤ 맥에서 지우면 manifest에서만 빠짐(브랜치 파일은 그대로)
  ⑥ 넘버링 폴더가 없어도 멈추지 않음"""
import os, sys, shutil, subprocess, tempfile, unicodedata, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
F = []
def ok(c, m): print(('  OK   ' if c else '  FAIL ') + m); c or F.append(m)
NFD = lambda s: unicodedata.normalize('NFD', s)
T = tempfile.mkdtemp(prefix='qnump_')
def sh(*a, cwd=None, env=None, check=True):
    r = subprocess.run(list(a), cwd=cwd or T, capture_output=True, text=True, env=env)
    if check and r.returncode: raise SystemExit(f'{a} → {r.returncode}\n{r.stdout}\n{r.stderr}')
    return r.returncode, r.stdout + r.stderr
G = ['git', '-c', 'user.email=t@t', '-c', 'user.name=t']
# 가짜 origin: cloud-materials 브랜치에 이미 다른 추출본 하나
O = os.path.join(T, 'origin.git'); sh('git', 'init', '-q', '--bare', O)
W0 = os.path.join(T, 'seed'); os.makedirs(os.path.join(W0, 'work', 'RAD', 'mat', 'x1', 't')); open(os.path.join(W0, 'work', 'RAD', 'mat', 'x1', 't', '1.txt'), 'w').write('old')
sh('git', 'init', '-q', W0); sh(*G, '-C', W0, 'add', '-f', '.'); sh(*G, '-C', W0, 'commit', '-q', '-m', 'seed'); sh('git', '-C', W0, 'push', '-q', O, 'HEAD:refs/heads/cloud-materials')
# 맥 쪽 저장소(도구만) — origin = 가짜
R = os.path.join(T, 'jbl'); os.makedirs(os.path.join(R, 'tools'))
for f in ('push_materials.sh', 'folders.py', 'quarters.py', 'quarters.json', 'num_push.py'): shutil.copy(os.path.join(ROOT, 'tools', f), os.path.join(R, 'tools'))
sh('git', 'init', '-q', R); sh('git', '-C', R, 'remote', 'add', 'origin', O)
open(os.path.join(R, 'README'), 'w').write('x'); sh(*G, '-C', R, 'add', '.'); sh(*G, '-C', R, 'commit', '-q', '-m', 'init')
env = dict(os.environ, NO_MATX='1', GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
def push(*a): return sh('sh', 'tools/push_materials.sh', *a, cwd=R, env=env, check=False)
def branch_files():
    _, o = sh('git', '-c', 'core.quotepath=off', '-C', O, 'ls-tree', '-r', '--name-only', 'cloud-materials'); return sorted(o.split('\n')) if o else []
# ⑥ 넘버링 폴더 없음
rc, o = push(); ok(rc == 0 and ('넘버링 폴더 없음' in o or '파일 0개 · 새로 올릴 것 0개' in o) and '새로 올릴 것 없음' in o, '⑥ 넘버링 폴더가 비어 있어도(처음) 멈추지 않음')
ok(os.path.isdir(os.path.join(R, 'materials', '4Q', '넘버링')), "⑥ 폴더 정리가 materials/4Q/넘버링/ 자리를 만듦")
# 맥 모양: NFD 한글 · 띄어쓰기 · 하위 폴더 · ~$ 임시 · .DS_Store · 모르는 형식
N = os.path.join(R, 'materials', '4Q', NFD('넘버링'))
def put(rel, data):
    p = os.path.join(N, *[NFD(x) for x in rel.split('/')]); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)
put('임상영상치의학/영상 넘버링 최종.docx', b'PK-docx-1'); put('노인치과학/노인 넘버링(교수별).docx', b'PK-docx-2'); put('전체 우선순위.pdf', b'%PDF-1')
put('노인치과학/~$노인 넘버링(교수별).docx', b'tmp'); put('.DS_Store', b'x'); put('노인치과학/묶음.zip', b'zip')
before = branch_files()
rc, o = push('--dry'); ok(rc == 0 and '+ 넘버링  넘버링/임상영상치의학/영상 넘버링 최종.docx' in o and branch_files() == before, '① --dry = 넘버링 줄이 보이고 올리지 않음')
ok('? 넘버링 건너뜀(모르는 형식): 넘버링/노인치과학/묶음.zip' in o and '~$' not in o.split('== 2b)')[-1], '① 임시 파일(~$·.DS_Store)은 조용히 · 모르는 형식은 알림')
rc, o = push(); after = branch_files()
want = ['work/num/src4q/manifest.json', 'work/num/src4q/넘버링/노인치과학/노인 넘버링(교수별).docx', 'work/num/src4q/넘버링/임상영상치의학/영상 넘버링 최종.docx', 'work/num/src4q/넘버링/전체 우선순위.pdf']
ok(rc == 0 and all(w in after for w in want), f'② 올림 = NFC 경로 그대로 + manifest ({sum(w in after for w in want)}/{len(want)})')
ok(set(after) - set(want) == set(before), '② 다른 경로(앞서 올린 추출본) 그대로 · 그 밖에 더 올린 것 없음')
ok('4Q 자료 올렸어: 넘버링 3' in o, '② 대화창에 보낼 한 줄 = "4Q 자료 올렸어: 넘버링 3"')
_, m = sh('git', '-C', O, 'show', 'cloud-materials:work/num/src4q/manifest.json'); man = json.loads(m)
ok(len(man['files']) == 3 and all(len(f['sha1']) == 40 for f in man['files']), '② manifest = 파일 3 · sha1')
rc, o = push(); ok(rc == 0 and '새로 올릴 것 없음' in o, '③ 다시 = 새로 올릴 것 없음')
put('임상영상치의학/영상 넘버링 최종.docx', b'PK-docx-1-v2'); rc, o = push()
ok(rc == 0 and '(고침)' in o and '4Q 자료 올렸어: 넘버링 1' in o, '④ 고친 파일만 다시(고침)')
_, d = sh('git', '-C', O, 'show', 'cloud-materials:work/num/src4q/넘버링/임상영상치의학/영상 넘버링 최종.docx'); ok(d == 'PK-docx-1-v2', '④ 브랜치 파일 = 새 내용')
os.remove(os.path.join(N, NFD('전체 우선순위.pdf'))); rc, o = push()
_, m = sh('git', '-C', O, 'show', 'cloud-materials:work/num/src4q/manifest.json'); man = json.loads(m)
ok(rc == 0 and '맥에 없음' in o and len(man['files']) == 2 and 'work/num/src4q/넘버링/전체 우선순위.pdf' in branch_files(), '⑤ 맥에서 지운 파일 = manifest에서만 빠짐(브랜치 파일 그대로)')
shutil.rmtree(T, ignore_errors=True)
print('RESULT', 'PASS' if not F else f'FAIL {len(F)}')
sys.exit(1 if F else 0)
