# GERI4 — 유연지 교수 '노인환자의 치아경조직 질환의 진단과 치료' 3Q → 4Q 이관 (12-10 사용자)

사용자 원문(12-10): "노인치과학의 유연지 교수님 파트는 3큐에서 4큐 범위로 넘어온거니까 관련한 강의자료 jb문제 및 26년도 4큐 jb에 반영되어있는 유연지 교수님 파트 등등까지 다 4큐로 가장 최적으로 효과적으로 반영되게끔 너가 업데이트해줘!"

## 사실(메인이 확인한 것)
- 26판 4Q JB(work/jb/GERI4_2026 · 20쪽) 멘트: "4 쿼터의 명훈 교수님과 3 쿼터의 유연지 교수님 강의가 서로 교환되었습니다. 그렇기에 명훈 교수님 파트 문제는 제외하고 유연지 교수님 파트 문제를 3 쿼터 JB 에서 가져왔습니다." · 수업 표 261210(예정) '노인환자의 치아경조직 질환의 진단과 치료 유연지(ETL)'. **그런데 받은 20쪽에는 유연지 문제가 실려 있지 않음**(12-08·12-09 두 번 전 쪽 확인 — 다시 한 번만 확인) → 문제는 **3Q JB**(멘트가 말한 출처)에서 가져온다.
- 3Q 사이트(보관 `docs/3q` · 도구 `tools/geri/`)에 이 강의 = 키 **HARD**: 정리본 `tools/geri/lec_HARD.txt`(404줄 · 카드·⭐·⚡ — 작성·검토 3회·다듬기·QA 끝난 승인본) · 기출 7문항 **Y01~Y07**(`tools/geri/assemble.py` CANON·OTHER·CANON26·OTHER26 · 유연지 25·24 · 전임 백승호 22~19) · annot 7블록 · 표 7(`tools/geri/tables.txt` k=HARD) · 예상 14(`tools/geri/pred.txt`).
- 자료: 25 3Q 강의자료 `250904_유연지_노인 환자의 치아경조직 질환`(45쪽 · 글층 없는 슬라이드 + 25 학습부 필기) — 메인이 `work/GERI4/mat/250904_유연지_노인_환자의_치아경조직_질환/`(i·o·t)에 두고 `work/GERI4/lec/HARDi` 링크·index.json까지 함. **26 자료(261210 수업)는 아직 없음 → 25 임시본**(RULES 14 — 26이 오면 전면).
- 3Q JB 추출본: `work/jb/GERI_2023`·`GERI_2024`·`GERI_2025`(3Q 23·24·25판 — cloud-materials에 있어 다음 세션도 받음). **3Q 26판(2025년 3Q 시험 — Y07 등)은 추출본이 없음** → 보관 팩 `docs/3q/packs/GERI.js`(카드 글 = JB 원문 글자 그대로 · 앞면·다른 판본)와 `docs/3q/packs/GERI.img.jb26.js`(JB 원본 쪽 그림)에서 그 칸을 뜬다.
- GERI4에 'Y' 접두어 id 없음 → **Y01~Y07 그대로 씀**(정리본·annot·표·예상의 id가 그대로 맞음).

## 할 일
### 1. JB(분해·조립) — `tools/geri4/parse_geri4.py`·`assemble.py`·`subject.py`
- 3Q 판을 **다른 쿼터 판**으로 더함(선례 `tools/pharm/parse_pharm.py`·`assemble.py`의 '23q4' — 판 이름·출처 줄·원본 쪽 그림·멘트): 판 `23q3`·`24q3`·`25q3`(← work/jb/GERI_2023·2024·2025) · `26q3`(← 보관 팩에서 뜬 것). 분해 규칙은 `tools/geri/parse_geri.py`·`assemble.py` 그대로(학번 판 연도 +2 · 괄호 연도 · Y 문항의 CANON/OTHER 짝) — **유연지·백승호 치아경조직 문항만**(다른 3Q 교수 문항은 들이지 않음).
- 26q3: 보관 팩 카드에서 뜬 글을 저장소 파일(예 `tools/geri4/jbq3_26.json` — 판·칸·번호·문제·답 원문 줄 · 쪽 번호)로 두고 원본 쪽 그림은 `docs/3q/packs/GERI.img.jb26.js`에서 읽음(그 쪽만). 빌드가 **이 컨테이너와 다음 세션(cloud_materials.sh가 받는 work/jb + 저장소 파일)만으로 재현**되어야 함 — work/에만 있는 손 파일에 기대지 않음. (맥에 3Q 26판 PDF가 있으면 뒤에 추출본으로 바꿀 수 있게 `guide/handoff/로컬에서_할_일.md`에 한 줄.)
- **대조(필수)**: 새 GERI4 팩의 Y01~Y07 = 보관 3Q 팩의 Y01~Y07과 ① 문제·답 글자(공백 제외) 같음 ② 연도 배지 같음 ③ 다른 판본 수·출처 같음(판 이름 표기만 다름) — 스크립트로 비교해 보고에 표. 다른 것이 있으면 까닭(4Q 파서의 하이픈 복원 `\x02` → '-' 등)을 적음.
- 판 이름 표기: 카드 출처·📜 이전 답·기출 대장에서 4Q 판과 헷갈리지 않게 **'3Q JB 26판'** 꼴(코드 값은 26q3). 앞면 = 가장 최신 판(자동 — 26q3 > 25q3 …). 4Q 판(23~26)과 3Q 판의 '최신' 비교가 섞이지 않는지 확인(Y 문항은 3Q 판에만 있음).
- subject.py: `LECMAP['HARD'] = ('HARDi', '노인환자의 치아경조직 질환의 진단과 치료(25 — 3Q 자료 · 26 자료 대기)')` · `LEC_ORDER`에서 DEN 뒤·OSC 앞(26 수업 표 261210) · `PROF_LEC`·`PROF_ORDER`·`COVER`(유연지 23 · 백승호 19 — 3Q 값) · `YEAR_PROF['HARD']`(3Q subject.py 값 그대로 — 근거 주석) · `PROF_NOTE`·`MENT_PROF`(3Q JB 멘트 인용 — "…"(3Q 25판) 꼴로 출처 판을 밝힘) · `TIERS` 글 · `MENT_ALL`/수업 표 줄의 '261210(예정) … 사이트에 강의 없음' 같은 낡은 말 고침 · assemble `LK_PROF`. `tools/matx.py` SRC GERI4에 `'HARDi': '250904_'`.
- **짤/탈·경향**: 이 강의의 25까지 기출은 3Q 시험에서 나온 것(같은 교수·같은 강의) — 연도 배지·짤/탈 계산은 3Q 때와 같게(Y01 24·22·21·20·19 등) · 과목 홈 '교수별 경향'에 유연지 줄.
- jb_lock: 새 id만 더해짐(기존 불변) · `JBL_FRONT_ONLY=1`로 front_auto 확인.
### 2. 해설 — `tools/geri4/annot.txt`(tools 직접 — parts 쓰지 않음)
- `tools/geri/annot.txt`의 Y01~Y07 블록을 옮김(머리 `lec=HARD:쪽` · v= · rel= 그대로 — rel이 4Q에 없는 id를 가리키면 뺌). N 줄의 판 이름은 '3Q JB 26판'처럼 · '26년엔 수업 없음' 같은 3Q 기준 말은 4Q 기준으로(26년 4Q 261210 수업).
### 3. 정리본 — `tools/geri4/lec_HARD.txt`
- `tools/geri/lec_HARD.txt`를 옮김. **카드 본문·🔑·⭐·⚡·그림 줄의 낱말은 바꾸지 않음**(승인본). 바꾸는 것: `#LEC` 줄(4Q 꼴 — GERI4 다른 강의 참고 · 연도 칸 25 · 파일 칸 '250904_유연지_… (25년도, 45쪽 — 3Q 자료 · 26 자료 대기)') · `@TIP`(4Q 규칙 — 직전 2년 = 25·24 먼저) · `!` 줄(담당 변화·'26년엔 유연지 교수님 수업 없음' → 26년 4Q로 옮겨 옴 + 26판 4Q 멘트 인용 · 25까지 기출은 3Q 시험 · JB 경향 줄 수치는 그대로) · 3Q 다른 강의를 가리키는 쪽 칩·`{jb:}`·'○○ 강의 참고'가 있으면 4Q에 맞게(없는 강의는 글로) · RULES 14의 25 임시본 표기(`.claude/skills/jbl-update/RULES.md` 14절 — 26이 아직 없으면 25 임시본).
- `check_lec GERI4 HARD` ✗0 · 쪽 범위·그림 쪽은 같은 45쪽 자료라 그대로여야 함(표본 10쪽은 쪽 그림을 Read로 직접 확인).
### 4. 표·예상 — `tools/geri4/tables.txt`·`pred.txt`
- 표 7: 3Q `tables.txt`의 HARD 표를 옮기고 칸 줄바꿈을 12-09 규칙(`guide/handoff/TBL_FMT_BRIEF.md` 1절 — 낱말 불변 · ` / ` = 줄)으로 맞춤.
- 예상 14: 3Q `pred.txt`의 HARD 블록을 4Q 머리 꼴(GERI4 pred.txt의 다른 블록 참고 · `.claude/skills/jbl-update/RULES.md` 11·14절)로 옮김 — 문제·답 글은 그대로. 순위·새 문항은 뒤의 예상 단계 담당 몫(여기선 꼴·연결 b=·쪽 칩만 맞춤).
### 5. 빌드·검사·문서
- `.venv/bin/python tools/geri4/build4.py` → '⚠'·'못 찾음' 0 · ⭐ 안 다뤄진/연결 안 된/없는 문항 [] · `check_lec`·`check_years`·`check_eyears`·`check_abbr`·`check_yearprof`·`link_audit`·`pred_check`·`fmt_audit`·`check_25only`·`check_breaks_jb`·`scan_render` GERI4 · `.venv/bin/python -c "import sys;sys.path.insert(0,'tools');import jblock;print(jblock.lock_errors('docs'))"`의 GERI4 오류 0 · `tools/tests4/q_hyphen.py`.
- 화면 확인: playwright로 로컬 팩(`tools/tests4/qsite.py` 방식 또는 `tools/rehub.py --site work/_tmp/qsite`)에서 GERI4 HARD 학습·정리표·기출(7)·예상·과목 홈 강의 카드·기출 대장(3Q 판 표기) 스크린샷 → `work/_tmp/geri_hard/` · 직접 봄.
- 문서: `guide/과목노트_GERI4.md`(이관 기록 — 무엇을 어디서·판 이름 규칙·26 자료가 오면 할 일) · `guide/handoff/로컬에서_할_일.md`(맥: 250904 유연지 PDF를 `materials/4Q/노인치과학/`에도 둠 · 3Q 26판 노인치과학 JB PDF가 있으면 `jb/3Q/`에 두고 push) · 보고 `guide/handoff/trend4q/GERI4_R_HARD.md`(대조 표·바꾼 파일·검사 결과·사용자 확인).
- 공통 코드(`tools/cons/build4.py`·`trend.py`·`shell.html`·`reflow.py`)를 고쳐야 하면 `tools/cons/`에서 고치고 `.venv/bin/python tools/sync_common.py`(다른 과목 팩이 바뀌지 않는지 한 과목 빌드로 확인) — 가능하면 과목 파일(parse·assemble·subject)만으로.

## 절대
- 내용은 강의자료(쪽 그림)·JB 글에서만 · JB 답안 글자 불변(공백·줄바꿈만) · 실리지 않은 해를 배지에 붙이지 않음 · 기존 GERI4 문항 id·글 불변(jb_lock) · `docs/3q`·`tools/geri/`(3Q)는 **읽기만** · 커밋·푸시 금지 · `tools/num/`·넘버링 파일은 다른 담당 몫(읽기만).
