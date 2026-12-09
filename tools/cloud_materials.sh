#!/bin/sh
# 클라우드 세션(또는 원본이 없는 컴퓨터): 작업용 추출본(origin의 cloud-materials 브랜치) → 저장소 work/ 로 풀기.
#   sh tools/cloud_materials.sh [SID…|--q 4q]   # 인자 없으면 전부(약 470MB) — 7과목 강의자료 쪽 이미지·텍스트·OCR, JB 3판본, ESTH 작업 조각
# work/는 .gitignore — 여기서 고친 것(특히 work/<SID>/parts·notes)은 커밋되지 않는다. 남겨야 할 것은 tools/·guide/에.
# 다시 돌리면 같은 이름의 파일을 덮어쓴다(클라우드에서 고친 parts가 있으면 먼저 다른 곳에 복사).
set -e
cd "$(dirname "$0")/.."
git fetch --depth 1 origin cloud-materials
mkdir -p work
# 11-04 과목·분기만 받기: sh tools/cloud_materials.sh OMS2 CONS4 · sh tools/cloud_materials.sh --q 4q (인자 없으면 전부 — 약 470MB+)
if [ "$1" = "--q" ]; then set -- $(python3 tools/quarters.py sids "$2"); fi
if [ $# -gt 0 ]; then
  P=""; for S in "$@"; do for x in "work/$S" $(git ls-tree --name-only FETCH_HEAD work/jb/ 2>/dev/null | grep "^work/jb/${S}_"); do git cat-file -e "FETCH_HEAD:$x" 2>/dev/null && P="$P $x"; done; done
  # 12-10 GERI4 유연지 강의(HARD — 3Q에서 4Q로 옴): 기출은 3Q JB 판(work/jb/GERI_20YY) · 쪽 그림은 3Q 추출본(work/GERI/mat/250904_…)에서 — tools/geri4/subject.py lec_img_path·parse_geri4 '23q3'~
  case " $* " in *" GERI4 "*) for x in $(git ls-tree --name-only FETCH_HEAD work/jb/ 2>/dev/null | grep "^work/jb/GERI_") "work/GERI/mat/250904_유연지_노인_환자의_치아경조직_질환"; do git cat-file -e "FETCH_HEAD:$x" 2>/dev/null && P="$P $x"; done ;; esac
  git cat-file -e "FETCH_HEAD:work/num/src4q" 2>/dev/null && P="$P work/num/src4q"   # 12-08 넘버링 자료(materials/4Q/넘버링 — tools/num_push.py)
  [ -n "$P" ] && git archive FETCH_HEAD $P | tar -x -C . || echo "cloud-materials에 그 과목 추출본 없음: $*"
else
  git archive FETCH_HEAD work | tar -x -C .
fi
mkdir -p work/_tmp
echo "풀림: $(ls work | tr '\n' ' ')"
du -sh work 2>/dev/null | cut -f1
[ -d work/jb ] && echo "work/jb 있음 — 전체 빌드(sh tools/build_all.sh) 가능"
