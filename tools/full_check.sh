#!/bin/sh
# 빌드 + 전 검사 + 브라우저 테스트 한 번에(10-07 — jbl-update 스킬 F단계). 로그 work/_tmp/full_check.log, 끝에 '== 요약'.
#   sh tools/full_check.sh            → 7과목 빌드·검사·테스트·감사
#   sh tools/full_check.sh --no-ui    → 브라우저 테스트·디자인 감사 빼고(빠른 확인)
# 오래 걸린다(전체 약 40분) — Claude는 Bash run_in_background로 돌린다('&'로 띄우면 호출이 끝날 때 같이 죽음).
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python; L=work/_tmp/full_check.log; mkdir -p work/_tmp; : > $L; : > work/_tmp/full_check.fail
UI=1; [ "$1" = "--no-ui" ] && UI=0
# 과목 목록(새 과목은 여기 두 줄에 더함)
Q=${JBL_Q:-$($PY tools/quarters.py current)}; export JBL_Q=$Q   # 11-04 분기(tools/quarters.json) — 그 분기 과목만 · 보관(frozen) 분기는 빌드 대신 rehub --stage + 테스트
SIDS=$($PY tools/quarters.py sids $Q); sids=$(echo $SIDS | tr A-Z a-z)
if [ -n "$JBL_FC_SKIP" ]; then   # 11-22 작성 중인 과목(원고가 반쯤 쓰인 채)은 빌드·과목 검사에서 빼고 배포본 팩 그대로(예 JBL_FC_SKIP="HINS ESTH4" — 팩은 git checkout <배포 커밋> -- docs/packs/<SID>.js docs/packs/img/<SID>로 먼저 되돌림)
  SIDS=$(for s in $SIDS; do case " $JBL_FC_SKIP " in *" $s "*) ;; *) printf "%s " $s;; esac; done); sids=$(echo $SIDS | tr A-Z a-z)
fi
say() { echo "$@" | tee -a $L; }
$PY tools/quarters.py check >/dev/null || { $PY tools/quarters.py check | tee -a $L; }
[ -n "$JBL_FC_SKIP" ] && say "== 건너뜀(작성 중 — 배포본 팩 그대로): $JBL_FC_SKIP"
say "== 동기화"; $PY tools/sync_common.py 2>&1 | tail -1 | tee -a $L
o=$($PY tools/num/build_num.py --check 2>&1 | tail -1); say "$o"; echo "$o" | grep -q OK || say "  ✗ 넘버링 모듈 사본(docs/num ↔ tools/num · NUMV) 다름 — tools/num/build_num.py"
say "== 도구 문법"; for f in tools/*.py tools/cons/*.py tools/num/*.py tools/tests/*.py tools/tests4/*.py; do $PY -m py_compile "$f" 2>/dev/null || say "  ✗ 도구 문법 오류 $f"; done   # 10-26 merge_parts가 10-24부터 문법 오류로 멈춰 있던 것을 못 잡음(스킬 점검 16 ✗4)
say "== 빌드"
for s in $sids; do
  $PY tools/$s/build4.py > work/_tmp/b_$s.log 2>&1; rc=$?
  say "$s rc=$rc $(grep -E '연결 안 된|없는 문항|되돌림' work/_tmp/b_$s.log | tr '\n' ' ' | cut -c1-200)"
done
$PY tools/rehub.py 2>&1 | tail -1 | cut -c1-80 | tee -a $L
say "== verify";        $PY tools/verify.py 2>&1 | grep -E 'FAIL|RESULT' | tee -a $L
say "== check_lec";     for s in $SIDS; do o=$($PY tools/check_lec.py $s 2>&1); sl=$(echo $s | tr A-Z a-z); fn=$($PY tools/check_unote.py $s | tail -1 | awk '{print $NF}'); printf "%s ✗%s 경고 %s @UPD없음 %s 필기NEW26 %s " $s "$(echo "$o" | grep -c '✗')" "$(echo "$o" | grep -c '^   · ')" "$(echo "$o" | grep -c '@UPD 없음')" "$fn"; done | tee -a $L; echo | tee -a $L   # 경고 수는 정보(기준과 견줌) · @UPD없음 = 26 갱신 강의 표시 빠짐(10-10)
[ "$Q" != 3q ] && [ -n "$SIDS" ] && { say "== check_25only"; $PY tools/check_25only.py $SIDS 2>&1 | grep -E "^== |  ✗|합계|RESULT" | tail -12 | tee -a $L; }   # 11-04 4Q RULES 14 — 25 전용 줄은 기출 근거 📜 ⭐ 줄만
say "== check_years";   $PY tools/check_years.py $SIDS 2>&1 | grep '^== ' | tee -a $L
say "== check_eyears";  $PY tools/check_eyears.py $SIDS 2>&1 | grep -v ' 0건' | tail -3 | tee -a $L
say "== check_abbr";    for s in $SIDS; do $PY tools/check_abbr.py $s 2>&1 | grep '^== '; done | tee -a $L
say "== scan_render";   $PY tools/scan_render.py $SIDS 2>&1 | tail -8 | tee -a $L
say "== check_links";   $PY tools/check_links.py $SIDS 2>&1 | grep -v '^    ' | tail -8 | tee -a $L
say "== pred_check";    for S in $SIDS; do say "$S $($PY tools/pred_check.py $S 2>&1 | tail -1)"; s=$(echo $S | tr A-Z a-z); [ -f tools/$s/final.txt ] && say "$S 최종 N제 $($PY tools/pred_check.py $S --file tools/$s/final.txt 2>&1 | tail -1)"; done   # 10-16 예상문제 문법·사라진 옛 문항(pred_before) ✗ · 10-29 final.txt(최종 N제)도
[ "$Q" != 3q ] && { say "== kx_check"; for S in $SIDS; do say "$S $($PY tools/kx_check.py $S --tools --all --nobase 2>&1 | tail -1)"; done; }   # 12-15 해설 디벨롭(KX_BRIEF) — K '핵심 정리'·M '변형 대비 → 답' 꼴 · pexp 블록(팩에 없는 aid) · △ = 정보 · 3Q 보관 과목은 옛 꼴이라 뺌
say "== link_audit";    $PY tools/link_audit.py $SIDS --md work/_tmp/link_audit.md 2>&1 | grep -E "^[A-Z0-9]+:|  ✗|RESULT" | tee -a $L   # 10-16 JB ↔ 강의·⭐·표·예상 연결 전수
n=$(grep -c '예상 연결 없음' work/_tmp/link_audit.md 2>/dev/null); [ "${n:-0}" -gt 0 ] && say "  ✗ link_audit 최근 해 문항 예상 연결 없음 $n"   # QA 49 — △도 0이어야 함
say "== check_yearprof"; $PY tools/check_yearprof.py $SIDS 2>&1 | grep -E "^[A-Z0-9]+:|  ✗|RESULT" | tee -a $L   # 10-16 출제 연도별 출제 교수 표(YEAR_PROF) 키·id·해
[ -f tools/fmt_audit.py ] && { say "== fmt_audit"; $PY tools/fmt_audit.py $SIDS 2>&1 | grep -E "^[A-Z0-9]+:|RESULT" | tee -a $L; }   # 10-16 형식 판정 표·의심(정보) → work/_tmp/fmt<YY>/<SID>.md
[ -f tools/tests/fmt_cases.py ] && say "fmt_cases $($PY tools/tests/fmt_cases.py 2>&1 | grep -E 'RESULT' | tail -1)"   # 형식 판정 회귀(브라우저 없음)
say "== table_audit"; for S in $SIDS; do say "$S $($PY tools/table_audit.py $S --md work/review_final2/TA_$S.md 2>&1 | tail -1)"; done
say "== tfig(표 칸 그림)"; for S in $SIDS; do sl=$(echo $S | tr A-Z a-z); grep -q '{f:' tools/$sl/tables.txt 2>/dev/null && { o=$($PY tools/tfig.py $S --check 2>&1 | tail -1); say "$o"; echo "$o" | grep -q '✗ 0' || say "  ✗ 표 칸 그림 $S"; }; done   # 12-08 문법·쪽 그림·빌드된 표에 `{f:` 글자가 남았는지
say "== check_nred"; for S in $SIDS; do say "$($PY tools/check_nred.py $S 2>&1 | tail -1)"; done   # 10-09 필기 쪽 강조(정보 — 예외가 있어 0 목표 아님 · 기준값 SKILL G1)
say "== v3_palette"; $PY tools/design/v3_palette.py tools/cons/shell.html tools/num/num.js --check 2>&1 | tail -1 | tee -a $L   # 10-24 디자인 v3 — 따뜻한 베이지·갈색 0(QA 70)
say "== check_breaks_jb"; $PY tools/check_breaks_jb.py $SIDS 2>&1 | tail -1 | tee -a $L
say "== check_numbering"; $PY tools/check_numbering.py $SIDS 2>&1 | tail -1 | tee -a $L
say "== fc_carry";      $PY tools/fc_carry.py $SIDS 2>&1 | tail -8 | tee -a $L
for s in $SIDS; do $PY tools/dump_jb.py $s >/dev/null 2>&1; $PY tools/dump_breaks2.py $s >/dev/null 2>&1; done   # QA(E)·D2b가 읽는 화면 덤프
if [ $UI = 1 ]; then
  say "== tests"
  if [ -d tools/tests4 ]; then for f in tools/tests4/q_*.py; do say "$(basename $f .py) $(JBL_HTTP=1 $PY $f 2>&1 | grep -E 'RESULT|FAIL' | tr '\n' ' ' | cut -c1-300)"; done; fi   # 11-04 분기 분리·4Q 범용 테스트(어느 분기든) · 11-12 q_crawl(전 화면 훑기 — 약 4분)·q_pos(자리 지킴이 — 약 6분)도 이 묶음(q_*.py 전부 · 판정 없는 수치는 q_pos.py --perf로 따로)
  if [ "$Q" = 3q ]; then   # 3Q 회귀(tools/tests — 3Q 문항·강의 이름이 박혀 있음) · 4Q는 위 tests4만
  # 11-12 ux_all이 기준 실패 정리표 tools/tests/STATUS.json을 읽음: 낡은 것(retired)·여기 없는 것이 필요한 것(local) = 'SKIP' 줄 · bug? = 'known'(알려진 실패) 줄 · 진짜 실패만 'FAIL' 줄 → 아래 '== 요약'은 PASS·SKIP·known뿐이면 깨끗함
  # 표시·북마크 테스트는 file:// 대신 로컬 http로(JBL_HTTP=1 — file://은 Chromium이 가끔 localStorage를 비워 거짓 실패). ux3_compat만 file://
  JBL_HTTP=1 $PY tools/tests/ux_all.py legacy_restore kt_migrate aidlock_test ux_u23 ux2_fixB ux4h_A ux4h_B ux4h_C ux_marks ux4f_P ux4g_A ux4g_C ux_u24 ux_u26 kt_sync ux5_sess ux5_hlm ux4f_C ux2_undo ux6_gap ux7_u26 ux8_num ux9_numai ux10_num5 jb_decide ux_arrow ux_sync ux_sync_num ux_sync_all ux_sync_real ux_predfmt ux_fmtcnt ux_hlpre ux_srchkeep ux_gbclick ux_final ux11_fix ux12_numrev ux13_numdrag ux14_numjb ux15_storage ux16_pred ux17_fig ux18_numpred ux19_yearprof ux20_numdocx ux21_numyrs ux22_markbridge ux23_bm ux24_numsrc ux25_numedit ux26_links ux_u27 ux_v3phone ux_align ux_fbar nb_numbering ux_kitfrev 2>&1 | cut -c1-300 | tee -a $L
  say "ux3_compat(file://) $($PY tools/tests/ux_all.py ux3_compat 2>&1 | grep -E '^(SKIP|FAIL|known| ok )|^RESULT' | tr '\n' ' ' | cut -c1-300)"
  fi
  say "== audit_design"; $PY tools/audit_design.py 2>&1 | tail -1 | tee -a $L
fi
say "== 요약"; grep -nE 'FAIL|rc=[1-9]|✗[1-9]|✗ [1-9]|  ✗ |의심 [1-9]|약어 [1-9]|합계 [1-9]|되돌림 [1-9]|끊김 [1-9]|칩 없는 기출 [1-9]|없는 id [1-9]|표 꼴 [1-9]|@UPD없음 [1-9]|필기NEW26 [1-9]' $L | grep -vE '^[0-9]+:== [^:]*$' | grep -v ' · 형식 {' >> work/_tmp/full_check.fail || true
grep -E '^합계: 기록 이어짐' $L | grep -v ' 0/0' | awk -F'[(%]' '{ if ($2+0 < 95) print "  ✗ 플래시카드 기록 이어짐 95% 미만:", $0 }' >> work/_tmp/full_check.fail   # 11-16 0/0 = 이어 갈 옛 ⚡ 없음(4Q 첫 배포) — 실패 아님
cat work/_tmp/full_check.fail | tee -a $L   # 요약은 로그 끝에도(10-09 — 기준값은 SKILL G1)
say "ALLDONE"
