#!/bin/sh
# 맥 전용 한 줄(11-15): 파일을 넣은 뒤 jbl 폴더 터미널에서  git pull && sh tools/push_materials.sh
#   0) 폴더 정리(tools/folders.py — 처음이면 자리를 만들고 옛 3Q 파일을 3Q 칸으로 옮김 · 지우는 것 없음)
#   1) 강의자료 추출(matx — materials/4Q/<과목>/의 PDF·PPTX → 쪽 이미지·글·필기·OCR · 이미 뽑은 쪽은 건너뜀)
#   2) JB 풀기(jbx — jb/ 아래 전부: jb/4Q/<과목>/<연도 든 이름>.pdf · jb/3Q/'20YY 3Q <과목> JB.pdf' · 이미 푼 판은 건너뜀)
#   3) cloud-materials 브랜치에 아직 없는 추출본만 올림 → 4) 끝에 '이 대화에 보낼 한 줄'을 보여 줌
#   2b) (12-08) 넘버링 자료 — materials/4Q/넘버링/(과목별 Word 등)을 그대로 올림(tools/num_push.py · 바뀐 파일만)
#   sh tools/push_materials.sh               # 지금 쿼터 과목 강의자료 + 모든 JB
#   sh tools/push_materials.sh CONS4 RAD     # 고른 과목만(그 과목 JB도)
#   sh tools/push_materials.sh --dry         # 올릴 목록만 보기(올리지 않음 · 폴더 정리도 보기만)
# 원본 PDF(materials/·jb/)는 올리지 않는다 — 추출본(work/<SID>/mat/<파일id>/ · work/jb/<SID>_20YY/)만.
# 클라우드 세션은 sh tools/cloud_materials.sh 로 받아 작업한다(guide/handoff/4Q_자료_보내는_법.md).
set -e
cd "$(dirname "$0")/.."
ROOT=$(pwd)
DRY=0; SIDS=""; PICK=0
for a in "$@"; do case "$a" in --dry) DRY=1;; *) SIDS="$SIDS $a"; PICK=1;; esac; done
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
[ -n "$SIDS" ] || SIDS=$($PY tools/quarters.py sids)   # 기본 = 지금 쿼터 과목(tools/quarters.json current) · 3Q 과목은 이름을 주면 됨
if [ $DRY = 1 ]; then $PY tools/folders.py --dry; else $PY tools/folders.py; fi
[ -n "$NO_MATX" ] || [ -x .venv/bin/python ] || { echo '.venv 없음 — CLAUDE.md 「첫 세션에서 할 일」 2번으로 먼저 준비'; exit 1; }
if [ -z "$NO_MATX" ]; then
  command -v tesseract >/dev/null || { echo 'tesseract 없음 — brew install tesseract tesseract-lang'; exit 1; }
  echo "== 1) 강의자료 추출(이미 뽑은 쪽 이미지·OCR은 건너뜀):$SIDS"
  .venv/bin/python tools/matx.py $SIDS
  echo "== 1b) JB 풀기(이미 푼 판은 건너뜀)"
  if [ $PICK = 1 ]; then .venv/bin/python tools/jbx.py $SIDS; else .venv/bin/python tools/jbx.py; fi
fi
echo "== 2) cloud-materials 브랜치에 없는 새 파일 찾기"
git fetch -q origin cloud-materials
REV=$(git rev-parse FETCH_HEAD)
TMP=$(mktemp -d)
git worktree add -q --no-checkout --detach "$TMP" "$REV"
trap 'cd "$ROOT"; git worktree remove --force "$TMP" 2>/dev/null || true' EXIT
git -C "$TMP" read-tree "$REV"   # 파일은 풀지 않고 목록(index)만 — 이미 올린 추출본은 그대로 둠
N=0
changed() {   # $1 = 이 컴퓨터의 추출 폴더 · $2 = 브랜치 안 경로 → 파일 목록이나 내용(git blob)이 올린 것과 다르면 참(12-09 고쳐 넣은 자료·JB)
  ( cd "$1" && find . -type f ! -name '.DS_Store' | sed 's|^\./||' | LC_ALL=C sort > "$TMP/.locn" && sed "s|^|$(pwd -P)/|" "$TMP/.locn" | git hash-object --no-filters --stdin-paths | paste "$TMP/.locn" - ) > "$TMP/.loc" 2>/dev/null
  git -C "$TMP" -c core.quotepath=off ls-tree -r "$REV:$2" 2>/dev/null | awk -F'\t' '{split($1,a," "); print $2 "\t" a[3]}' | LC_ALL=C sort > "$TMP/.rem"
  ! cmp -s "$TMP/.loc" "$TMP/.rem"
}
for S in $SIDS; do
  [ -d "$ROOT/work/$S/mat" ] || continue
  for D in "$ROOT/work/$S/mat"/*/; do
    [ -d "$D" ] || continue
    F=$(basename "$D")
    if ! git -C "$TMP" cat-file -e "$REV:work/$S/mat/$F/t" 2>/dev/null; then
      echo "  + $S  $F ($(ls "$D/i" 2>/dev/null | wc -l | tr -d ' ')쪽)"; N=$((N+1))
      if [ $DRY = 0 ]; then mkdir -p "$TMP/work/$S/mat"; cp -R "${D%/}" "$TMP/work/$S/mat/$F"; NEW="$NEW $S"; ADD="$ADD work/$S/mat/$F"; fi
    elif changed "$D" "work/$S/mat/$F"; then   # 12-09 같은 이름으로 고쳐 넣은 자료(쪽 그림·글이 올린 것과 다름) — 통째로 바꿔 올림
      echo "  ~ $S  $F ($(ls "$D/i" 2>/dev/null | wc -l | tr -d ' ')쪽 · 고친 파일)"; N=$((N+1))
      if [ $DRY = 0 ]; then git -C "$TMP" rm -r -q --cached -- "work/$S/mat/$F" >/dev/null 2>&1 || true; mkdir -p "$TMP/work/$S/mat"; rm -rf "$TMP/work/$S/mat/$F"; cp -R "${D%/}" "$TMP/work/$S/mat/$F"; NEW="$NEW $S"; ADD="$ADD work/$S/mat/$F"; fi
    fi
  done
done
JBS=$SIDS; [ $PICK = 1 ] || JBS=$($PY -c "import sys; sys.path.insert(0,'tools'); import quarters as Q; print(' '.join(Q.all_sids()))")   # 11-15 JB = 모든 쿼터(3Q 26판도 한 번에)
for S in $JBS; do   # 10-07 새 과목·새 JB 판본: work/jb/<SID>_20xx(jbx.py 추출본)도 cloud-materials에 없으면 올림
  for D in "$ROOT/work/jb/${S}_"[0-9]*/; do
    [ -d "$D" ] || continue
    F=$(basename "$D")
    if ! git -C "$TMP" cat-file -e "$REV:work/jb/$F/manifest.json" 2>/dev/null; then
      echo "  + JB  $F"; N=$((N+1))
      if [ $DRY = 0 ]; then mkdir -p "$TMP/work/jb"; cp -R "${D%/}" "$TMP/work/jb/$F"; NEW="$NEW $S"; ADD="$ADD work/jb/$F"; JBN=1; fi
    elif changed "$D" "work/jb/$F"; then   # 12-09 같은 해 판을 고쳐 넣은 JB(수정본) — 전엔 '이미 올린 판'으로 건너뜀
      echo "  ~ JB  $F (고친 판)"; N=$((N+1))
      if [ $DRY = 0 ]; then git -C "$TMP" rm -r -q --cached -- "work/jb/$F" >/dev/null 2>&1 || true; mkdir -p "$TMP/work/jb"; rm -rf "$TMP/work/jb/$F"; cp -R "${D%/}" "$TMP/work/jb/$F"; NEW="$NEW $S"; ADD="$ADD work/jb/$F"; JBN=1; fi
    fi
  done
done
echo "== 2b) 넘버링 자료(materials/4Q/넘버링/ — 과목별 넘버링 Word 등)"
if [ $DRY = 1 ]; then $PY tools/num_push.py --stage "$TMP" --rev "$REV" --dry; else $PY tools/num_push.py --stage "$TMP" --rev "$REV"; fi
NN=$(cat "$TMP/.num_n" 2>/dev/null || echo 0); N=$((N+NN))
if [ $N = 0 ]; then echo '새로 올릴 것 없음 — 파일을 materials/4Q/<과목>/(강의자료)·jb/4Q/<과목>/(JB)·materials/4Q/넘버링/(넘버링)에 넣었는지 위 "지금 들어 있는 파일"에서 확인'; exit 0; fi
if [ $DRY = 1 ]; then echo "(--dry: ${N}개 — 올리지 않음)"; exit 0; fi
echo "== 3) 올리기 (${N}개 파일)"
cd "$TMP"
for S in $(echo $NEW | tr ' ' '\n' | sort -u); do [ -f "$ROOT/work/$S/mat/index.json" ] || continue; mkdir -p "work/$S/mat"; cp "$ROOT/work/$S/mat/index.json" "work/$S/mat/index.json"; ADD="$ADD work/$S/mat/index.json"; done
if [ -n "$ADD" ]; then git add -f -- $ADD; fi   # 새 폴더와 index.json만(다른 경로는 손대지 않음 · work/는 main의 .gitignore 대상이라 -f)
if [ -s .num_add ]; then git add -f --pathspec-from-file=.num_add --pathspec-file-nul; fi   # 12-08 넘버링 자료(한글·띄어쓰기 이름 그대로)
LST=$(echo $NEW | tr ' ' '\n' | sort -u | tr '\n' ' ' | sed 's/^ *//')   # 올린 과목(앞 빈칸 없이)
NUMT=""; [ "$NN" -gt 0 ] && NUMT="넘버링 ${NN} "
git commit -q -m "새 강의자료 추출본: ${LST}${NUMT}($(date +%m-%d) · ${N}개)"
git push -q origin HEAD:cloud-materials
echo ""
echo "== 올림 (${N}개) — 이제 Claude 대화창에 아래 한 줄을 보내 주세요"
echo "   4Q 자료 올렸어: ${LST}${NUMT}" | sed 's/ *$//'

