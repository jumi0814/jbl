#!/bin/sh
# 해설 디벨롭(KX) 과목 마무리: 조각 검사 → 합치기 → 빌드 → 과목 검사 (guide/handoff/KX_BRIEF.md 7절)
#   sh tools/kx_finish.sh <SID>     — ✗가 있으면 합치지 않고 멈춤
S=$1; s=$(echo $S | tr A-Z a-z); PY=.venv/bin/python
echo "##### $S"
$PY tools/kx_check.py $S --all > work/$S/kx/check_parts.log 2>&1; r1=$?; tail -1 work/$S/kx/check_parts.log
[ $r1 = 0 ] || { grep '✗' work/$S/kx/check_parts.log | head -20; echo "STOP $S: 조각 ✗"; exit 1; }
$PY tools/merge_parts.py $S --check 2>&1 | tail -1 | grep -q '검사 통과' || { $PY tools/merge_parts.py $S --check 2>&1 | tail -3; echo "STOP $S: merge --check"; exit 1; }
$PY tools/merge_parts.py $S 2>&1 | tail -1
$PY tools/$s/build4.py > work/$S/kx/build.log 2>&1 || { tail -5 work/$S/kx/build.log; echo "STOP $S: build4"; exit 1; }
grep -E '예상문제 해설|연결 안 된 현 교수|가리키는 없는 문항' work/$S/kx/build.log | cut -c1-200
$PY tools/kx_check.py $S --tools --all 2>&1 | tail -1
for t in check_years check_eyears check_unote check_yearprof link_audit pred_check; do printf "%s: " $t; $PY tools/$t.py $S 2>&1 | tail -1 | cut -c1-160; done
printf "check_lec: "; $PY tools/check_lec.py $S 2>&1 | grep -c '^✗'
printf "scan_render: "; $PY tools/scan_render.py $S 2>&1 | tail -2 | tr '\n' ' '; echo
printf "check_abbr: "; $PY tools/check_abbr.py $S 2>&1 | grep "^==" | tail -1 | cut -c1-120
printf "annot A·N 글자: "; $PY - "$S" <<'EOF'
import sys, re
S = sys.argv[1]; s = S.lower()
def bl(t):
    out = {}; cur = None
    for ln in t.split('\n'):
        if ln.startswith('@'): cur = ln[1:].split('|')[0].strip(); out[cur] = [ln]
        elif cur and ln[:2] in ('A:', 'N:'): out[cur].append(ln)
    return out
a = bl(open(f'work/{S}/kx/annot_before.txt', encoding='utf-8').read()); b = bl(open(f'tools/{s}/annot.txt', encoding='utf-8').read())
d = [k for k in a if a[k] != b.get(k)]; n = [k for k in b if k not in a]
print(f'문항 {len(a)} · 머리·A·N 다름 {len(d)} {d[:5]} · 새 블록 {len(n)}')
EOF
