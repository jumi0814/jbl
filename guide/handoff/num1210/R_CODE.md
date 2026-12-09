# 넘버링 — 불러오기 창 기억 + 겹침(충돌) 검토 · 화면 코드 보고(12-10 · 지시 NUM_CONFLICT_BRIEF.md)

## 1. 지금 동작(고치기 전) — '넣기' 길마다 dupOf·planOf

| 길 | 판정 | same(글 같음) | sim(0.75↑) | 기록 |
|---|---|---|---|---|
| 불러오기 목록 행(칩·체크 끄기) | `dupOf(x, target)`(11-11 F3 캐시) | 칩 '같은 문제 있음 → 출처만 연결' | 칩 '비슷한 문제 있음(n%)' | — |
| 불러오기 '추가'·고른 것·이 강의 전체·거른 결과 전체·과목 전체 | `confirmAdd → planOf → addMany` | 출처만 잇기(자동) | 확인 상자에서 체크하면 잇기 · 기본 따로 넣기(표시 없음) | 없음 |
| JB·예상 카드 '✎ 넘버링'(한 문제) | `open({find}) → findSrc → addOne → planOf → addMany` | 출처만 잇기 | **자동으로 출처 잇기**(simMerge = {0}) | 없음 |
| 넘버링 자료 미리 보기 행 | `dupOf({t:'word'…}) + lib_jb jhit` | 칩 '같은 문제 → 출처 연결·스토리 채움' | 칩 | — |
| 넘버링 자료 넣기·전체/나머지·이 과목 모두 | `libRun → dupOf(pool) + jhit` | 출처 잇고 빈 스토리 채움 | 따로 넣고 rv ⚠ 검토 | rv 한 줄 |
| 열 때 `libJbSync` | lib_jb(build) → 넣어 둔 자료 문제에 JB 출처·연도 자동 | — | — | 끊을 길 없음 |
| Word 파일 가져오기 | 자체 판정(문제·답 모두 같을 때만 잇기) | 잇기 | (없음) 글만 같으면 따로 + rv | rv |
| ChatGPT 스토리 가져오기 | id로만(dupOf 없음) | — | — | — |
| 여러 개 선택 '합치기' | 사용자 직접 | — | — | 없음 |

문제: ① 자동 same/sim 잇기가 틀려도 알 길·되돌릴 길 없음(특히 '✎ 넘버링'의 sim 자동 잇기) ② 같은 문제인데 글이 달라 두 번 ③ 자료 ↔ JB·예상·AI 문제 겹침 쌍을 찾을 곳·'둘 다 두기'·'다른 문제' 기억 없음 · lib_jb 연결이 틀려도 끊을 수 없음(연도 배지 그대로).

## 2. 설계(한 문단)
판정은 `dupOf` 하나로 모든 넣기 길(불러오기·✎ 넘버링·넘버링 자료·겹침 찾기)이 같게 쓰고, 자동으로 버리는 것은 '같은 출처'뿐 — '같은 문제'는 엄격(글 키 같음 + 그림 없음 + 짧은/일반 물음 아님 + 답이 뚜렷이 다르지 않음), 나머지 겹침은 **따로 넣고** 결정 기록(`num.x.<과목>.dp`)에 'ask'로 남긴다. 자동으로 이은 것도 'link'로 남겨 나중에 떼어 낼 수 있다. 화면은 새 꼴 없이 기존 부품만: 겹침 알약 = '답안 보기'와 같은 `.nm-ivb` → 펼치면 기존 `.nm-body` 두 칸 나란히 보기 + 기존 `nm-btn` 동작. 검토함은 기존 `dlg`·`nm-ilist`·`nm-lsech`로, 사이드바는 기존 `nm-si` + 배지. 결정은 새 저장 키 대신 이미 백업·합치기·동기화되는 과목 정보 `num.x.<과목>`에 `dp` 필드로(허브 mergeData num.x 갈래에 '쌍마다 더 최근 t' 합집합 한 줄) — 옛 기록은 dp가 없을 뿐이라 그대로 읽힘. 창 거르기 기억은 화면 설정이라 `num.cfg`처럼 기기 전용 LS `num.fcfg`.

## 3. 판정 표(바뀐 뒤)

| 결과 | 조건 | 넣기 | dp |
|---|---|---|---|
| have | 살아 있는 문제에 같은 출처(합쳐서 뺀 문제보다 먼저 — 옛: 순서대로라 뺀 쪽이 먼저 걸리면 '다시 넣기'로 되살아남) | 건너뜀 | — |
| back | 같은 출처가 뺀 문제에만 | 다시 넣기 | — |
| same | 키 같음 · 그림 없음 · 키 14자↑(30자 아래면 그림·도표·사진·빈칸·다음중·보기 없음) · 답 안 어긋남 / 사용자 same / lib_jb(w jb) | 출처 잇기(자료 = 빈 스토리 채움) | link / same |
| sim | 키 같지만 걸림(img·gen·ans) · 문제 dice ≥ 0.75 + 물음 낱말 집합 같음 · 답 dice ≥ 0.75(30자↑) · 문제↔답 교차 ≥ 0.7 | **따로 넣음**(확인 상자에서 체크하면 잇기) | ask |
| — | diff·both로 정한 쌍은 판정에서 뺌 | 새로 | — |

답 어긋남 = 두 답(‘참고:’ 뒤 뺀 앞 600자) 12자↑이고 cover(짧은 쪽 bigram이 긴 쪽에 든 비율) < 0.3, 또는 둘 다 30자↑이고 dice < 0.3. qKey: `(25-21)`·`(5점)`·`(출제년도 미상)`·앞머리 ★도 꼬리표로 뺌.

### 감사 담당 제안 — 채택·기각
1. 짧은 일반 물음 + 그림·표 → same 대신 sim: **채택**(그림이 든 문제는 모두 · 키 14자 아래 · 30자 아래 일반 낱말).
2. 물음 낱말 사전으로 sim에서 뺌: **채택**(감사 담당 wordrule.py 낱말 그대로 · 단 'high'·'low'는 정규화 글에서 'follow'·'flow'에 걸려 영어 낱말 경계로만). 0.75↑ sim에만 적용(답·교차 규칙에는 안 씀).
3. 답 dice로 sim을 자동으로 빼지 않음: **채택**. ① 두 답 30자↑ + dice < 0.3 → same을 sim으로: **채택**(내 cover < 0.3 규칙과 함께 — 하나라도 걸리면 sim · 같은 문제인 McCartney(답 dice 0.17)도 '확인'으로 내려가지만 합치지 않는 쪽이 원칙). ② 답 dice ≥ 0.75 또는 교차 ≥ 0.7 → 겹침(확인): **채택**(w ansim·swap — 자동 합침 아님). 계산은 길이 비로 미리 거름(dice가 그 값에 못 미치는 쌍은 건너뜀).
4. 0.75 유지: **채택**.

실제 자료 결과(`tools/num/dup_eval.py` — 감사 담당 raw·cfg·메인 lib_jb.json · 결과 /home/user/jbl/work/_tmp/num1210/EVAL_dupOf.md): 자료 333문제 중 same 28 = **전부 맞음(틀린 합침 0)** · sim 110 = 같은 문제 96 · 감사가 다른 문제로 본 14(대부분 '관련 ~' — 사용자가 검토함에서 '다른 문제임') · 놓침 = JB 49(화면은 lib_jb로 같은 문제로 봄) · 예상·자료 12(감사 ⓒ 29 → 12).

## 4. 바꾼 파일
- `tools/num/num.js` — 판정(`dupOf`·`ansRel`·`qWords`·`cover`·qKey/YTAG) · `planOf`(sim 자리표) · `addOne`(sim 자동 잇기 → 따로+ask) · `addMany`(dp 기록 · ask 수) · `libRun`(`libDup` · dp · `libYrs` · o.stay/quiet) · `libJbSrc`(diff 뺌) · `libJbSync` · `importDlg` 다시 씀(거르기 기억 · 겹침 알약·나란히 보기 · 펼친 답안 기억 · 거르기 초기화 · 캐시 무효화 고침) · `libDlg`(마지막 자료 창) · `libPreview` 다시 씀(기억 · 겹침 · JB 연결 나란히 보기) · 새 묶음 '12-10 겹침 검토'(`ovApply`·`ovPut`·`ovList`·`ovBox`·`ovPre`·`ovMerge`·`ovSplit`·`ovScan`·`ovGo`·`recEdit`·`ovUndo`) · 사이드바 '겹침 검토' · ⋯ 연결 끊기(연도·diff) · 선택 합치기(same 기억) · CSS `.nm-ovp` 등(배치만) · `ICO.ovl` · 시험 고리 `_imp`·`_ovBox`·`_dupOf`·`_qKey`.
- `tools/cons/shell.html`(+ sync_common 사본들 — `tools/geri4/shell.html` 사본도 공통 동기화로 같이 바뀜: 내용은 이 shell과 같음) — `mergeData` num.x에 dp 합집합 · toast `actions` 여러 단추 · NUMV(build_num).
- `tools/num/build_lib.py` — JB와 이은 자료 문제에 `y0`(자료에 적힌 연도만) — 끊으면 연도를 y0으로. **docs/num/lib*.js는 메인이 build_lib으로 다시 만들어야 y0이 들어감**(없으면 화면은 '끊은 JB의 연도만 뺌'으로 대신).
- `tools/num/dup_eval.py`(새 — 실제 자료 시험) · `tools/tests4/q_numdup.py`(새) · `tools/tests4/q_numlib.py`(④ 기억에 맞춤 · ⑤ 칩 글 · ⑧ JB 연결 끊기 더함).
- 문서: `guide/넘버링_따기.md` 끝 절 · `tools/SPEC.md` 끝 절 '12-10 넘버링'.

## 5. 검사(워크트리 docs — build_num 뒤 · 마지막 판)
- 새 `tools/tests4/q_numdup.py` **PASS**(① 거르기 기억: 닫고 열기·새로고침·과목 오가기·강의 지정·펼친 답안·초기화 ② 이미 넣음 ③ 글 같고 답 다름 = 따로+ask·사이드바 ⑤ 합치기·되돌리기 ⑥ 다른 문제임 — 새로고침·겹침 찾기·동기화 합치기(mergeData)·백업 데이터 합치기 ④ 따로 넣기 ⑦ 요약 1+1+1 = 고른 3 = 실제 ⑧ 콘솔 0 ⑨ 폰 393 넘침 0(패널 안 요소까지)).
- `q_numlib` **PASS**(④ 자료 창 거르기 기억 · ⑧ JB 연결 끊기 더함) · `q_numpush` PASS · `q_ident` PASS(처음 ⑥ 실패 — 검토함 지역 이름 `LS`가 허브 전역을 가림 → `OL`로 고침) · `q_sync` PASS · `q_backup` PASS · `q_store` PASS.
- 3Q 스테이징(`rehub.py --q 3q --stage` · `JBL_Q=3q`): `ux8_num`·`ux14_numjb`·`ux18_numpred`·`ux24_numsrc`·`ux_sync_num` 모두 PASS(STATUS.json에 이 다섯은 알려진 실패 없음 · 스테이징의 num은 얼린 docs/3q/num — shell 변경만 시험됨).
- `tools/num/dup_eval.py` 실제 자료: 틀린 자동 합침 0.

## 6. 스크린샷(직접 봄 — 겹침·잘림·가로 넘침 없음)
/home/user/jbl/work/_tmp/num1210/: `imp_memory_1280.png` · `imp_overlap_1280.png`(나란히 보기) · `review_1280.png`·`review_merge_1280.png`(검토함·합치기 고르기) · `imp_summary_1280.png` · `lib_jbpair_1366.png`(자료 ↔ JB 나란히) · `review_393.png`·`imp_393.png`(폰 — 위아래로 쌓임). 폰에서 처음엔 나란히 보기 칸이 넘쳤던 것(그리드 자동 칸 · 칩 nowrap)을 고치고 q_numdup ⑨가 '패널 안 넘침 요소 0'까지 봄.

## 7. 사용자 확인 거리
- '같은 문제' 자동 잇기를 더 엄격하게 해서, 문제 글은 같은데 답이 꽤 다르게 적힌 것(예: 한쪽이 훨씬 긴 해설형)도 '겹침 — 확인 필요'로 옵니다. 검토함에서 [같은 문제 — 합치기] 한 번이면 됩니다.
- JB·예상 카드 '✎ 넘버링'이 비슷한 Word·자료 문제에 바로 출처를 잇던 것 → 이제 따로 넣고 알림 [겹침 검토](같은 문제면 합치기).
- 넘버링 자료 창은 닫을 때 보던 자료 창으로 다시 열립니다(목록은 '← 자료 목록').
- 기존 불러오기 목록의 긴 강의 이름 칩이 폰에서 행 밖으로 잘리는 것은 전부터 있던 것(이번 패널 안은 고침).

## 8. 메인이 할 일
- `.venv/bin/python -I tools/num/build_lib.py`(메인의 새 lib_jb.json + y0) → `.venv/bin/python tools/num/build_num.py` → 허브 검사 → 배포.
- 감사 담당 `work/num/audit/`의 예상문제와 같은 37쌍은 lib_jb처럼 묶을 길이 없음 — 지금은 겹침(확인)으로만(놓침 12).

## 9. 덧붙임(12-10 2차 — 조정자 요청 세 가지)
### 9-1. 넘버링 자료 ↔ 예상문제 표 `tools/num/lib_pr.json`(새)
- 근거: 감사 담당 cfg_<SID>.json `pred_same` 37쌍(DUP 파일 끝 '사실상 같음'). 37쌍 모두 두 문제의 글·답을 직접 읽음(`/tmp` 대조 출력 — 문제 글 · 답 앞 200자): 답 항목이 같거나 한쪽이 다른 쪽의 요약·확장이라 전부 '사실상 같음'으로 넣음. 애매하다고 본 것 = #18 OMS2 `983291db` 'OSA의 증상' ↔ 79fe47 '코골이가 OSA로 넘어가면 나타나는 문제'(물음은 다르지만 답 3항목이 글자까지 같고 JB 이전 답과도 같음 — 자동 합침이 아니라 '확인'으로만 뜨므로 넣음) · #5·#6·#7 CONS4(Word 표에서 문제·답 칸이 뒤바뀐 카드 — 내용은 같음).
- 꼴 = lib_jb.json과 같음(자료 문제 id → 예상문제 id(aid — 넘버링 출처 id 그대로) 목록 · sorted · indent 0) · 37키.
- `build_lib.py`: 자료 문제에 `pr`(없어도 되는 필드) · 목록 lib.js 자료마다 `prl`(자료 문제 id → aid — 예상문제를 먼저/나중에 넣는 반대 방향용). 시험은 `JBL_LIB_PR`로 다른 파일.
- num.js: `prLinks(sj)`(lib.js prl → fwd·rev · 팩 jbList에 없는 예상문제 = 보관 x=1·aid 바뀜은 조용히 뺌) → `dupOf`에 c.lk(같은 쌍 넘버링 id) 단계: 글이 같은 문제(same·hold) 다음, 비슷함(dice) 앞 — **sim(w 'pr', d 1) = 겹침(확인)** · 자동 합침 없음. 자료 쪽(`libDup` — 미리 보기 칩·넣기) · 예상 쪽(불러오기·'✎ 넘버링' — c.t pred면 rev 표) · 겹침 찾기(`itemLinks`) 모두 같은 길 · '다른 문제임'·'둘 다 둠' 기억도 그대로. 알약·검토함 글 '같은 예상문제(확인)'. 불러오기 창은 열 때 lib.js를 먼저 받음.
- `dup_eval.py`(lk 포함 다시): 놓침 예상·자료 **12 → 2** · same 28 전부 맞음(틀린 합침 0) · sim 같은 문제 108 · 다른 13. 남은 2 = 그 자료 문제가 다른 상대(JB 등)와 먼저 겹쳐 한 후보에 하나만 보이는 것 — 그 겹침을 정하면 다음 판정에 나옴.
- q_numdup ⑩: CONS4 `lb:L9fb5b999:5cd044a7`(방사선 상 실패) ↔ 예상 911882 — 예상을 먼저 넣고 자료를 넣으면 알약 '같은 예상문제(확인)' · 따로 넣고 dp ask(w pr).
### 9-2. 폰 불러오기 목록 칩 잘림
- `.nm-irow .m` 안 칩·알약 = `max-width:100%` + 말줄임(꼴 그대로 · 강의 칩에 title = 전체 이름). q_numdup ⑨가 목록 행(`.nm-irow`) 안 요소까지 봄(말줄임 칩은 허용 · 가장자리 넘침 0).
### 9-3. JB 원본 쪽 창 제목(`tools/cons/shell.html`)
- `jbEdLab(ed)` — `NNqK`면 'KQ JB NN판' · 그 밖은 'JB NN판'(그대로). 쓰는 곳 = openImg 'jb' 순서 제목 한 곳(`'JB '+ed+'판 원본 '`) — shell에서 판 코드를 글로 내는 다른 자리는 없음(단추 라벨 'JB 원본 n쪽'·기출 대장의 판 글자는 build4가 팩에 박음 — 메인이 고친 build4 ED_LABEL 몫).
- 확인: 워크트리 허브에 메인 docs/packs/GERI4.js·img/GERI4만 가로채 실어(파일 복사 없이 playwright route) `__h.openImg('jb','26q3-5')` → 제목 '3Q JB 26판 원본 5쪽 (1/3)' · 콘솔 오류 0(스크린샷 work/_tmp/num1210/jb_ed_1280.png).
### 9-4. 바꾼 파일(덧붙임)
- 새 `tools/num/lib_pr.json` · `tools/num/build_lib.py`(pr·prl) · `tools/num/num.js` · `tools/num/dup_eval.py` · `tools/cons/shell.html`(+ sync_common 사본) · `tools/tests4/q_numdup.py` · docs(num·lib*.js — 워크트리에서 build_lib을 메인 lib_jb.json(`JBL_LIB_JB`)으로 돌림 · 메인이 다시 빌드).
- 손대지 않음: tools/cons/build4.py · tools/geri4/(공통 shell 사본만) · tools/num/lib_jb.json · tools/check_*.py · cloud_materials.sh.
### 9-5. 끝 검사(2차)
- q_numdup PASS(⑩ 더함 · ⑨ 목록 행까지) · q_numlib PASS · q_ident PASS · q_store PASS · q_backup PASS · q_sync PASS · `sync_common.py --check` OK(17 사본 동일).
