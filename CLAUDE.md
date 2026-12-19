# JBL — 3학년 쿼터별 시험 대비 시스템 (Claude Code 작업 지침)

이 저장소는 치의학대학원 3학년 쿼터별 과목의 **JB(과거 기출) 기반 학습 사이트**다(3Q 7과목 = 보관 · 4Q = 지금 — 11-04).
`docs/`가 GitHub Pages(공개 저장소, main 브랜치 /docs)로 공개되는 사이트이고, 사용자는 그 링크로 공부한다.
사용자가 "○○과 강의자료 작업해줘"라고 하면 아래 절차대로 팩을 만들고/갱신하고, 빌드·검증 후 **커밋·푸시까지** 한다.

## 쿼터(11-04 — 4Q 시작 · 계획 guide/handoff/UPD_4Q_진행.md)
- **등록표 `tools/quarters.json`**(읽기·검사 `tools/quarters.py`) = 쿼터마다 docs 폴더·이름·저장 정체성, 과목마다 쿼터·이름·짧은 이름·색·JB 이름·자료 폴더. 과목 목록이 필요한 도구는 모두 여기서 읽는다(`J.sids()`·`quarters.py sids`) — 새 과목은 **`tools/new_subject.py`**(등록표·tools/<sid>/ 빈 틀·matx SRC·과목노트 — 첫 build4 확인됨).
- **전환 뒤 자리**: `docs/` = 4Q(지금 쿼터 — 홈 화면 앱·링크 그대로) · `docs/3q/` = 3Q 보관(`frozen` — build4가 쓰지 않음, 고칠 땐 사용자 허락 뒤 `JBL_UNFREEZE=1`). **전환 11-04 끝**(`tools/cutover.py` — 3Q 파일은 이름 바꿈만 · 되돌릴 기준 태그 `3q-final`) · 3Q 회귀 테스트(tools/tests)는 `JBL_Q=3q` → 3Q 스테이징(`rehub.py --q 3q --stage` → work/_tmp/hub3q) · 진짜 3Q 폴더 확인은 `JBL_Q=3q JBL_HUB_DIR=docs/3q tools/verify.py`.
- **저장 정체성**(같은 주소의 두 허브가 서로 기록을 건드리지 않게): 3Q = 원래 상수(`jblhub.v1.`·`jblsync`·`jblhub-*` — **절대 바꾸지 않음**, 바꾸면 3Q 기록이 안 보임) · 4Q = `jbl4q.v1.`·`jbl4qsync`·`jbl4q-*`·Gist 'JBL 4Q 동기화'. 허브 코드는 `const QC=/*QCFG*/`에서 읽음(shell에 저장 이름 글자를 새로 쓰지 말 것 · 이름은 `QC`로만 — `Q`는 동기화 지역 배열과 겹침 · `tools/tests4/q_ident` 린트 · 같은 쿼터 동기화 `q_sync`). 4Q 첫 실행 = 3Q의 화면 설정·동기화 토큰만 가져옴(사용자 11-04 결정).
- **맥 자료 넣기(11-15)**: 사용자는 `materials/4Q/<과목>/`(강의자료)·`jb/4Q/<과목>/`(JB)·`materials/4Q/넘버링/`(12-08 과목별 넘버링 Word → 사이트 '넘버링 자료' — `tools/num/build_lib.py` · `guide/넘버링_따기.md` 끝 절)에 넣고 `git pull && sh tools/push_materials.sh` 한 줄(폴더 정리 → 추출 → JB 풀기 → cloud-materials에 새 추출본만 → '4Q 자료 올렸어: …' 한 줄 출력) → 클라우드 `sh tools/cloud_materials.sh --q 4q` · 안내 `guide/handoff/4Q_자료_보내는_법.md` · 회귀 `tools/tests4/q_folders.py`.
- **도구 쿼터**: `$JBL_Q`(없으면 등록표 current · tools/tests 안 = 3q) · `rehub.py [--q 4q] [--site <폴더>] [--q 3q --stage]` · `full_check.sh`는 `JBL_Q`의 과목만(3q = tools/tests 회귀 · 그 밖 = tools/tests4) · `jbx.py`는 `20YY 4Q <과목> JB.pdf`도 · 4Q 강의자료 = `materials/4Q/<과목>/`.
- **새 넘버링 자료(12-13 — 'by mini' 보존·임플 2개)**: Word(.docx)만 읽음(PDF는 '읽지 않음' — Word로 받음) · `build_lib` 뒤 **읽은 결과를 원본과 먼저 견줌**(문제 수·꼬리표·문제/정답 칸 뒤바뀜 — 옛 보존 자료 15문제가 뒤바뀌어 있던 것을 12-13에 고침) → JB 대조(`lib_match` + 담당 전부 판정 → 연도) → `build_num` — 스킬 `jbl-update` SKILL.md '새 넘버링 자료가 오면' · `guide/넘버링_따기.md` 12-13 줄.
- **4Q 새 JB 판(12-08 — 26판 8과목 넣음 · CONS4는 JB가 오면)**: `guide/handoff/wf4q/q4-jb26.js`(`args: 'JBC:opus'`) + `guide/handoff/JB26_4Q_BRIEF.md` · 넘버링 자료 ↔ JB = `tools/num/lib_match.py` → `lib_jb.json` → `build_lib.py` → `build_num.py` — 스킬 `jbl-update` SKILL.md '4Q 새 JB 판'.
- **GERI4 유연지 강의 HARD(12-10 — 3Q에서 4Q로 옴)**: 기출 Y01~Y07 = 3Q JB 판(판 코드 `23q3`~`26q3` · 화면 '3Q JB NN판' — subject.py `ED_LABEL` · 26q3은 `tools/geri4/jbq3_26.json`) · 쪽 그림 = 3Q 추출본(`cloud_materials.sh`가 GERI4와 함께 받음) · 지시문 `guide/handoff/GERI4_HARD_BRIEF.md` · 보고 `guide/handoff/trend4q/GERI4_R_HARD.md`·`GERI4_V_HARD.md` · 26 자료(261210)가 오면 전면.
- **표 보강(12-10 — 전 과목 새 표 119)**: 정리표·비교표는 그 교수 기출 꼴에 맞춰(총정리표 `sum=1` · 객관식 보기 판정표 · 수치·목록·짝 표) · 있는 표는 지우지 않고 더하기만 — 규칙 `guide/handoff/TBL_UP_BRIEF.md` · 워크플로 `guide/handoff/wf4q/q4-tblup.js` · 검사 `tools/tbl_fmtcheck.py` ✗ 0 · 기록 `guide/handoff/tblup/` · 스킬 RULES 5절.
- **표 그림·틀 검토(12-10 — 전 과목 새 그림 227 · 틀 바꾼 표 11)**: 표 칸 그림은 '그림이 곧 답·이해'인 행에만(기출 그림 문항·분석법·분류·술식 도식 — 모든 그림이 아님) · 틀은 좋은 표는 그대로 — 규칙 `guide/handoff/TBL_FIG_BRIEF.md` · 워크플로 `guide/handoff/wf4q/q4-tblfig.js` · 검사 `tools/tbl_keepcheck.py` ✗ 0(낱말 보존) · 기록 `guide/handoff/tblfig/DONE_TBLFIG.md`.
- **유형·답 글머리(12-10)**: '단답형' 분류 없음(옛 단답 → 답이 항목 나열이면 넘버링형, 아니면 서술형 — `tools/cons/trend.py`) · JB·예상 답의 글머리 기호는 나란한 항목 2개 이상에만, 목록 앞뒤 빈 틈 없음(build4 `bul_ul` · shell `ul.bx`) — 보고 `guide/handoff/num1210/R_FMT.md` · 검사 `tools/tests4/q_fmt.py`.
- **강의 숨김(12-11)**: 과목마다 사용자가 강의를 숨김(과목 메뉴 '강의 N' 줄·과목 홈 강의 절의 '숨김 관리' → 목록 끝 '숨긴 강의 n ▸'에서 다시 보이기) — 저장 `lhide.<과목>`(동기화·백업 포함) · 헬퍼 `vlect(p)`(강의 목록·수·넘김·고르기 칸·과목 전체 예상·N제·비교표·그림빵에서 빠짐 · JB 문제·기출 대장·사용자 기록은 그대로) — SPEC '12-11 강의 숨김' · 보고 `guide/handoff/num1210/R_HIDE.md` · 검사 `tools/tests4/q_hide.py` · 새 화면이 강의를 나열하면 `p.lect` 대신 `vlect(p)`.
- **시험장 대비 검수(12-13 — HINS 송영하 다섯 강의)**: '정리표·비교표만 보고 시험장에 들어가도 되는가' — 슬라이드 전수 대조 · 기출 재현(선지마다 표로 가려지는지) · 교수 탈 출처 꼴 점검 → 표·그림·예상 보강(있는 글은 더하기만) → 독립 검수 — 지시문 `guide/handoff/EXAM_READY_BRIEF.md` · 워크플로 `guide/handoff/wf4q/q4-exam.js` · 보고 `guide/handoff/exam1213/` · 스킬 SKILL.md 같은 이름 줄 · QA 114.
- **해설 디벨롭(12-15 — KX · 4Q 전 과목 JB·예상 해설)**: JB 🎯 요점 `K:` = 정답 → `핵심 정리:`(그 문제가 나온 단원 한 덩어리 — 목록이면 전부 · 문제와 따로 읽히게) → 같이 외울 것/구별 → ⚠ · 🧭 `M:` = `변형 대비:` 한 줄 '묻는 꼴 → 답' + 같은 단원 + 강조 필기 · `A:`·`N:`·머리 불변 · 답 보기만 눌러도 주변부까지 펼침 · 예상 카드 = `tools/<sid>/pexp_<KEY>.txt` 또는 관련 기출 해설을 물려받음 · 길게 늘이지 않음 — 기준 `guide/handoff/KX_BRIEF.md` · 워크플로 `guide/handoff/wf4q/q4-kx.js` · 검사 `tools/kx_check.py <SID> --all` ✗ 0 · `tools/tests4/q_kx.py` · 스킬 RULES 10·11절 첫 줄 · QA 116 · SPEC '12-15 해설 디벨롭(KX)' · 확인 `guide/handoff/kx1215/KX_확인모음.md`.
- **새 26 자료 꼴 가리기(12-17)**: `tools/cmp26.py <SID> <26 앞머리> <25 앞머리>`(쪽 수·같은 쪽·가장 닮은 쪽·글층 필기 — 다른 쪽·첫 쪽은 이미지로) → 같은 파일+안내(갱신·필기 유지) · 같은 덱+누적 필기 · 덱 개편+26 필기만(전면·25 필기 지움) · 한 쪽짜리 안내 쪽(그 쪽+JB 답만) — 스킬 SKILL.md B '2c·2c-1·2c-2' · 과목마다 q4-queue2 묶음 하나씩 동시에 · QA 120.
- **따로 만드는 사진 퀴즈(12-19 — RAD 땡시)**: 허브와 별개인 한 파일 `docs/quiz/rad26.html`(585문항 — 정상구조물·병소·증례·JB 기출 사진 · 그림은 파일 안 · 저장 키 `radq26.v1`) — 문항 `tools/quiz/rad/*.json` → `tools/quiz/build_rad_quiz.py`(✗ 0 · 기출 해는 팩에서만) · 미리보기 `tools/quiz/qz_preview.py` · 지시문 `guide/handoff/RAD_QUIZ_BRIEF.md` · 워크플로 `guide/handoff/wf4q/q4-radquiz.js` — 스킬 SKILL.md '따로 만드는 사진 퀴즈 HTML' · QA 121.
- **같은 교수의 올해 다른 과목 실제 출제 → 예상 전면(12-19 — GERI4 BIO 오규영)**: 복원 파일(학생 이름 — 커밋 금지) → 분석 `guide/handoff/trend4q/OKY26_출제꼴.md` → 그 강의 예상 전면 + 예상 해설 — 워크플로 `guide/handoff/wf4q/q4-bio.js` → q4-kx — 스킬 SKILL.md 그 줄 · RULES 11 첫 줄 · QA 122.
- **4Q 내용 규칙** = `.claude/skills/jbl-update/RULES.md` 14절(26 PPT가 본문 · 25 전용 내용은 JB 기출 근거 `📜 25 기출 근거` ⭐ 줄만 · 26이 아직 없으면 25 임시본 → 26이 오면 전면·기출 무관 25 내용은 지움 · 교수 프로필 `guide/prof/` · 3Q 적중 분석 · 과목마다 🎯 최종 N제) · 검사 `tools/check_25only.py`.

## 폴더
| 경로 | 내용 | git |
|---|---|---|
| `docs/index.html` | 허브(지금 쿼터 — 전환 뒤 4Q · 모든 과목 공통, 도구·검색·백업 내장) · `docs/3q/` = 3Q 보관 허브 | O |
| `tools/quarters.json` · `tools/quarters.py` · `tools/new_subject.py` · `tools/tests4/` | 쿼터 등록표 · 새 과목 · 쿼터 분리·4Q 범용 테스트(11-04) | O |
| `docs/packs/<SID>.js`, `<SID>.img.<강의키>.js`, `<SID>.img.jb.js` | 과목 팩 | O |
| `tools/<sid>/` (oms1·cons·impl·anat·geri·pharm·esth) | 과목별 빌드 파이프라인. 모든 과목이 같은 스크립트, `subject.py`·`assemble.py`·`parse_<sid>.py`·원고만 다름 | O |
| `guide/` | 정리본 원칙·피드백기록·과목노트 — **작업 전 반드시 읽을 것** | O |
| `tools/SPEC.md` | 파이프라인 상세 스펙 — 작업 전 반드시 읽을 것 | O |
| `tools/num/` → `docs/num/` | 내 넘버링(10-10 · 처음 이름 넘버링 따기) — 화면 모듈 num.js·Word 읽기 docx.js(파일 가져오기)·기본 자료 seed(지금 비어 있음 — 첨부 Word는 참고용 예시라 뺌). 고친 뒤 `tools/num/build_num.py` · 자세히 `guide/넘버링_따기.md` | O |
| `.claude/skills/jbl-numbering/` | 넘버링 스토리 제작 Skill(10-11) — JBL 내 넘버링에서 내보낸 JSON → 문제마다 제작·자체 검수·독립 블라인드 검수 → 통과본만 JBL 가져오기 JSON(파일 + 채팅 붙여 넣기). 원칙 PRINCIPLES·사례 EXEMPLARS·검수 REVIEW·형식 FORMAT·피드백 FEEDBACK·확장 ROADMAP · 도구 `scripts/nb.py`(세션 `work/numbering/`) · 회귀 `tools/tests/nb_numbering.py` | O |
| `materials/<3Q·4Q>/<과목명>/` | 사용자가 넣는 강의자료(PDF·PPTX — 11-15 쿼터별 칸 · 옛 3Q 자리 `materials/<과목명>/`도 읽음 · 정리 `tools/folders.py`) | X |
| `jb/` | JB 파일 — `jb/3Q/2025 3Q <과목> JB.pdf` · `jb/4Q/<과목>/<연도 네 자리가 든 아무 이름>.pdf`(11-15 · 표준 이름은 어느 폴더든). `tools/jbx.py`가 `work/jb/<SID>_20xx/`에 N.txt·N.jpeg·manifest.json으로 풂(이미 푼 판은 건너뜀 · ZIP판도) | X |
| `reference/` | 승인된 형식 예시(윤혜정 정리본 HTML, 지난 학기 HUB) | X |
| `work/` | 추출·OCR·중간 산출물 | X |

과목 코드: OMS1 구강악안면외과학1 · CONS 임상치과보존학 · IMPL 치과임플란트학 · ANAT 임상두경부해부학 · GERI 노인치과학 · PHARM 임상치과약물치료학 · ESTH 심미치과학

## 첫 세션에서 할 일 (한 번만)
1. `tools/*/` 스크립트에 하드코딩된 경로(`/home/claude/...`, `/mnt/user-data/outputs/...`, `/home/claude/tessdata`)를 저장소 기준 상대 경로로 바꾼다: 과목 작업 폴더 = `work/<SID>/`, JB 추출 = `work/jb/<SID>_20xx/`, 출력 = `docs/`(허브는 `docs/index.html`). 단일 파일판(`<과목>_JBL.html`)은 `work/`에 만들고 커밋하지 않는다.
2. 환경: 파이썬은 저장소의 가상환경 `.venv/`를 쓴다(`source .venv/bin/activate` 후 실행, 없으면 `/opt/homebrew/bin/python3.14 -m venv .venv && .venv/bin/pip install pymupdf pypdfium2 pillow playwright && .venv/bin/python -m playwright install chromium` — 스크립트가 Python 3.12+ 문법이라 시스템 3.11로는 안 됨). OCR은 Homebrew의 `tesseract`(kor 포함, `tesseract --list-langs`로 확인). 없으면 사용자 동의를 받고 설치.
3. 기존 OMS1·CONS 팩을 다시 빌드해 `docs/`와 결과가 같은지 확인.

## 과목 작업 절차 ("○○ 작업해줘")
1. `materials/<과목>/`과 `jb/`의 해당 과목 3개 판본(23·24·25판)을 확인. 강의자료는 **26년도 우선, 없으면 25년도**, 둘 다 없으면 사용자에게 말한다.
2. JB 분해: 판본 구조를 전부 읽고(연도 칸형 / 교수별 괄호형) `tools/<sid>/parse_<sid>.py` 작성 → 블록 수·번호 검증. 판본 간 같은 문제는 OTHER로 연결, 대조표에서 연결 안 된 블록 0.
3. 강의자료 읽기: `.venv/bin/python tools/matx.py <SID>` → `work/<SID>/mat/<파일>/`(t/ 텍스트층+PDF 주석 필기, o/ OCR — 텍스트층이 빈 쪽, i/ 쪽 이미지 폭 1100). 텍스트층 글자가 깨진 PDF는 전 쪽 OCR. 필기·그림·표는 i/ 이미지를 직접 본다. 필기의 '강조 페이지'·'시험문제' 메모를 찾는다. 정리본 키 ↔ 파일은 matx.py의 SRC 표 + subject.py LECMAP 폴더(쪽 이미지 `work/<SID>/lec/<폴더>`). **Mac의 한글 파일명은 NFD — unicodedata NFC로 정규화해서 비교.**
4. `subject.py`(과목 설정) → `lec_<키>.txt`(강의별 정리본) → `annot.txt`(문항별 대조) → `tables.txt` → `pred.txt` → `build4.py`.
   - 여러 강의를 병렬로 쓸 때: `tools/dump_review.py <SID>`로 문항·자료 안내를 만들고, 강의마다 원고는 `tools/<sid>/lec_<키>.txt`, 대조·표·예상은 `work/<SID>/parts/{annot,tables,pred}_<키>.txt`에 쓴 뒤 `tools/merge_parts.py <SID>`로 합친다(이번 전면 개편 방식: 강의별 작성 → 독립 검토자가 자료 대조·수정).
   - 원고 하나 점검: `tools/check_lec.py <SID> [키]`(문법·기출 ⭐ 연결·그림 쪽·쪽 범위 커버리지·밀도).
5. 검증(아래) → playwright로 과목 홈·JB·정리본·이미지·도구 동작 확인 → 커밋·푸시.

## 새 연도 강의자료(26년도 등)·새 강의·새 과목 — 스킬 `jbl-update`로 한 번에 완성본까지
- **`.claude/skills/jbl-update/SKILL.md`를 따른다**("26년도 자료 반영해 줘"·"○○ 정리본 만들어 줘"·`/jbl-update [SID…]`): 받기 → 연결 → 작성(처음부터 최종형 `RULES.md`) → 독립 검토 3회 → 화면 다듬기(🔑⚡·JB 해설·줄바꿈·표·예상·공부 전략) → 사용자 눈 QA(`QA.md`) → `sh tools/full_check.sh` → 배포·보고. 사용자 피드백을 받으면 RULES.md·QA.md에도 규칙을 더한다.

### (세부) 26년도 갱신 절차
- `guide/handoff/26년도_업데이트_절차.md` 그대로: 맥은 materials/에 PDF를 넣고 `sh tools/push_materials.sh [SID…]` 한 줄 → 클라우드에서 `sh tools/cloud_materials.sh` 뒤 대조·수정·검토·빌드·배포. 사용자 표시(형광펜·빈칸·메모·북마크·채점·중요)는 반드시 유지 — `guide/정리본_원칙.md` '사용자 표시 보존' 절.

## 절대 규칙
- **내용은 사용자가 준 강의자료와 JB에서만.** Claude 자체 지식 금지. 근거가 없으면 "근거 없음". 자료에 없는 약어·사실을 쓰지 않는다(예: 슬라이드에 없는 'ITP').
- **JB 문항은 하나도 빠짐없이.** 그림 문항은 잘리지 않게.
- **출제연도** = JB 괄호 연도(문항 첫머리 전체에서 찾기, `(24, 탈)`·`(14~)`·`(…,13,)` 변형 포함) ∪ 문항이 실린 연도 칸 ∪ 다른 연도 칸의 같은 문제. 실리지 않은 해를 붙이는 것은 절대 금지. 비슷하지만 다른 문항은 별개로 두고 '관련 문항' 링크만. 판(JB 파일) 연도를 출제연도 배지·⭐ 문구에 섞지 않는다(출처 줄·📜 이전 답의 'JB 26판' 같은 판 이름은 됨 — 10-25c '가장 최신 jb판').
- **JB 답안은 글자 불변**, 줄바꿈만 정리(나열은 한 줄에 한 항목, 문장 중간 끊김은 이어 붙임). 공백 제외 글자 비교로 검증.
- 그림 캡션은 필기에 설명이 있을 때만. 없으면 쪽 번호만.

## 정리본 형식 (사용자가 승인한 형식 — 구강외과1 기준)
강의별 정리본은 "쑥쑥 넘기며 틀을 잡고 → 다시 읽으며 디테일 → 이해·암기"용이다. **슬라이드·필기를 쪽 순서로 옮겨 적고 JB만 매치한 필사본 금지, 요약+JB 언급뿐인 얇은 정리본 금지. 필기는 보조(한 줄 ✍ 이해)이고 강의자료가 메인.** `reference/예시정리본_윤혜정_혈액질환.html`의 학습 페이지·전체정리표 수준을 기준으로 한다.

- 강의 첫 화면 '이 강의의 틀': `@MAP` 흐름 + 분류(`@G`)별 카드 목차 + ⭐ 많이 나온 순 + 출제 경향(짤/탈·형식·탈 성격·공부 전략).
- 카드 = 의미 단위 주제 하나. 머리: 번호 · 영문 제목 · 국문 부제 · 쪽 범위 · 한 줄 요지 · 태그.
- 본문 순서: `=` 🔑 핵심 한 줄 → `#` 소제목(정의/특징/치료처럼 의미 단위) → `-` 항목(한 줄에 사실 하나, 영어 뒤 한글 풀이, ①②③) → `|` 표(나란히 비교할 것) → `E:` ⭐ 시험포인트(몇 년에 어떻게, 함정) → `P:` 💬 교수님 강조 → `U:` ✍ 이해 → `F:` 그림(해당 내용 바로 아래, 캡션에 쉼표 금지) → `M:` ⚡ 암기 줄(카드당 보통 3~7줄 — 라벨·논리 순서, `.claude/skills/jbl-update/RULES.md` 6절).
- 강조: `{r:…}` 빨간 핵심어·수치(자동 빈칸 대상) / `==…==` 시험에 그대로 나온 문장 / `**…**` 용어 / `{u:…}` 25 대비 26 PPT 새·바뀐 내용(초록 NEW 26) / `{e:…}` 26 수업 강조·시험 예고(보라 26 강조 — 25에도 강조했으면 '(25년도에도 강조함)' · 강의 머리 `@UPD` 줄 = 강의 틀 제목 줄의 접힌 초록 알약 '25 → 26 바뀐 점 펼치기 ▸'(누르면 펼침)) / `{n:…}` 필기 구간(앞에만 ✍ — 뒤에 강의 내용이 이어지면 줄바꿈).
- **화면 색·기호(10-24 디자인 v3 — v2 위에)**: (11-13 v3.3 — 회색 = 사다리 16단 · 의미 색 글자 = 대표 값 · 굵기 5단 · 작은 글자 11px부터 · 카드 보조 단추는 면 없이 · 교수 이름은 굵게 그대로 — SPEC '11-13 W7' · 새 색 확인 `tools/design/snap_neutral.py`·`snap_sem.py --dry` 0) 바탕 은은하게 따뜻한 회색·카드 흰색(v3.1 — 옛 누런 베이지·갈색은 없음) · 누르는 것 = 먹색 하나(주 단추·켜진 칸 채움, 보조 = 옅은 면) · **컴퓨터 화면이 기준(v3.2)**: 탭 줄 = 바탕과 한 면 · 카드 안 답 보기 = 옅은 면 굵은 글자(주 단추 숯색) · 과목·허브 홈 구역 흰 카드 · 도구 막대 = 아래 가운데 밝은 알약(10-25 가운데로) · 폰 위에 붙는 것 = 앱바 한 줄 + 탭 한 줄(내리면 앱바 숨김 · 거르기 막대는 안 붙음) · 과목 색은 메뉴 점·지금 탭 밑줄·선택 막대에만 · 금색 = ⭐ 기출(연도 칩 전부) · ⭐ = 기출만, ★/☆ = 내 북마크만(원고 제목 ★ → 화면 ⭐/💬) · 제목도 고딕 · 답 단추 '답 보기 → 해설 더 ▾ → 답 접기 ▲' · 시계 '공부 중' — 자세히 `guide/정리본_원칙.md` 7-1.
- 문법 전체와 예시는 `tools/SPEC.md`, 실제 원고는 `tools/oms1/lec_*.txt`, `tools/cons/lec_*.txt`.

## 페이지 구성 (10-22 사용자 '구조·틀·탭 간 연계 전면 개선'으로 바뀐 판 — 이 판을 유지)
과목 홈(공부 순서(+기출 → 넘버링 · N제 있는 과목은 끝에 최종 N제) → 진행률 → 강의 카드(카드 아래 정리본·기출·예상·플래시카드·✎ 넘버링 바로가기) → 교수별 출제 경향·📌 공부 전략 → 예고·강조 → 2회 이상 출제) / 강의 탭(학습·정리표·비교표 │ 기출·예상 │ 플래시카드·그림빵 + 탭 밖 ✎ 넘버링 — 0개인 비교표·기출 탭은 숨김) / JB 문제(연도 배지 → 짤/탈 칩 → 📖 정리본 칩 → 대조 → 문제(가장 최신 판 · 문제 꼴이 바뀌었으면 아래 '이전 출제 꼴') → 답(가장 최신 판) → 📜 이전 답 → 해설·대조·주변부·다른 판본) / 비교표 / 기출 한눈표 / 기출 대장. 짤 = 이전 해에 한 번이라도 나온 문제, 탈 = 그 해 처음. 자료 시작 해는 '기준선'.
**JB 카드 앞면 = 가장 최신 JB 판(10-25c — 자동 · 옛 답은 답 아래 '📜 이전 답' · annot K·A·N도 최신 답 기준 · 끄기 `front=0` — SPEC 'JB 결정 반영')**.
**화면 연결(10-22)**: JB·예상·플래시카드 카드마다 📖 정리본·JB·✎ 넘버링(그 문제 넘버링 — 없으면 넣고 열기) · 과목 메뉴 '✎ 넘버링' · 넘버링 사이드바 'JBL 이 과목' · ↩ 돌아가기 = 최근 5곳 스택 · 과목/강의를 바꿔도 보던 화면·탭 유지 · 바로 가기 Ctrl·⌘ K · 회귀 `tools/tests/ux26_links.py` · 자세히 `guide/정리본_원칙.md` 7-2b.
허브 홈 과목 표 위 '넘버링'(① 내 넘버링 `#/_num/<과목>` · ② 넘버링 복습 `#/_numr/<과목>`) — 문제·답안·스토리를 Word처럼 한 문서로 · 들어가면 JBL 메뉴 대신 넘버링 전용 사이드바(위 '내 넘버링 ⇄ 넘버링 복습') · ChatGPT 주고받기(JSON 내보내기 → 미리 보기 뒤 스토리만 가져오기) · 인쇄·PDF·Word(.docx — 10-17) · 넘버링 복습 = 스크롤(정답|스토리|내 답안, 칸 너비 끌기)·카드(3방향) · 모름/애매함/암기 완료 → 재복습 — 원본은 내 넘버링과 같은 것(같은 편집기), 복습 기록은 따로(`num.r.*`·`num.rs.*`·`num.rl.*`·`num.rcfg`) · 복습 '내 답안' = 낙서장(저장·동기화 안 함 — 10-25c). 저장 키 `num.*`(백업·합치기 포함) · 회귀 `tools/tests/ux8_num.py`·`ux9_numai.py`·`ux10_num5.py`·`ux12_numrev.py`·`ux20_numdocx.py`·`ux21_numyrs.py`(JB 연도 따라감 — 10-18) · 자세히 `guide/넘버링_따기.md`.
넘버링 스토리를 만들어 달라고 하면(JSON을 주거나 `/jbl-numbering <파일>`) 스킬 `jbl-numbering`을 따른다 — 문제 하나하나의 완성도가 최우선 · 통과본만 내고 보류는 따로 · 사용자 스토리(keep)는 건드리지 않음 · 피드백은 그 스킬 FEEDBACK.md 절차로.

## 검증 (빌드 후 매번)
- 현 교수 기출 전부가 어느 카드의 ⭐ 시험포인트에 연결됨(누락 0), 정리본이 가리키는 문항 id가 실제 존재 — build4 출력 + `tools/check_lec.py <SID>`
- JB 원문 글자 불변, 대조표 연결 안 된 블록 0
- 출제연도: `tools/check_years.py`(문항·다른 판본 괄호의 해가 배지에 다 있는지 — 노인치과학 24·23판은 학번 +2), `tools/check_eyears.py`(⭐ 문구에 배지에 없는 해를 쓰지 않았는지)
- 자료에 없는 약어: `tools/check_abbr.py` — 걸린 약어는 쪽 이미지로 확인해 자료에 없으면 원래 용어로
- JB ↔ 강의·⭐·예상 연결 `tools/link_audit.py` ✗0(△ 최근 해 예상 연결 없음 0) · 예상문제 `tools/pred_check.py <SID>` ✗0 · 출제 연도별 교수 `tools/check_yearprof.py` 0 · 문제 형식 판정 `tools/fmt_audit.py <SID>`(형식 = 그 교수 꼴) — 10-16
- playwright: `tools/verify.py`(허브 홈에 모든 과목, 이미지 로딩, 형광펜·빈칸·실행취소·새로고침 후 복원, 콘솔 오류 0) + `tools/audit_design.py`(명암·긴 덩어리·가로 넘침) + `tools/tests/*.py` · 폰 위 고정 높이 `tools/tests/ux_v3phone.py`(10-24) · 한 줄 정렬 `tools/tests/ux_align.py`(10-24) · 상단 막대 한 문법 `tools/tests/ux_fbar.py`(10-24 — 범위 고르기 │ 상태 │ 정렬·필터 ··· 동작) · 도구 막대 가운데·모두 펼치기 고정·위 막대 불투명 `tools/tests/ux_kitfrev.py`(10-25) · JB 결정 반영 `tools/tests/jb_decide.py`(10-25 — 미복원 카드 0·관련 링크 양방향·이전 출제 꼴·잠금 · annot front=·subq=·st=·kind=·JBFIX — SPEC 'JB 결정 반영') · 기기 자동 동기화 `tools/tests/ux_sync.py`(10-24 — 💾 백업 창 ☁, 사용자 GitHub 비밀 Gist · 새 공부 기록 키는 SYNCK에 · SPEC '기기 자동 동기화') · 넘버링 기기 동기화 `tools/tests/ux_sync_num.py`(10-25c — 실제 화면 · 진행 중 회차 num.rs · 내 답안 낙서장) · 화살표 한 덩어리 `tools/tests/ux_arrow.py`(10-25c) · 모든 기록 실시간 `tools/tests/ux_sync_all.py`(10-25c — JB·예상 ★·채점·★ 카드·강의 북마크를 실제 단추로 · 동시 입력 충돌 0) · 막대 정돈·유형 여러 개·예상 줄 `tools/tests/ux_predfmt.py`(10-26 — 문제 집중·출제 횟수·대조 없음 · 유형 줄 서술형·넘버링형·빈칸·객관식·T/F 여러 개(12-10부터 '단답형' 분류 없음 — 4Q 검사 `tools/tests4/q_fmt.py`) · 예상 보기·답 줄 나눔 ✗0) · 쓰던 그대로 동기화 `tools/tests/ux_sync_real.py`(10-26 — 연결 전부터 많은 넘버링·그림·기기 저장소 · 실제 GitHub처럼 1MB 잘림·느린 응답·한 묶음 실패 · 압축 풀기 없는 휴대폰 · 화면마다 따로인 저장소 · 옛 판 기기 섞임 · 넘버링은 N<과목><조각> 묶음 v3 · ☁ 칩·띠·동기화 창 진단 — SPEC '기기 자동 동기화' 10-26) · 형광펜·빈칸 끄는 동안 고른 색 `tools/tests/ux_hlpre.py`(10-27) · 검색칸 비워도 유지 `tools/tests/ux_srchkeep.py` · 예상 그림빵 가림막 누름 `tools/tests/ux_gbclick.py`(10-27) · 과목 최종 N제 탭 `tools/tests/ux_final.py`(10-29 — final.txt · SPEC '최종 N제')
- 쿼터 범용(11-10 전면 점검 — `tools/tests4/` · 4Q 허브 + 시험대): 빈 과목 `q_stub` · 이동·↩·주소 `q_links` · 공부 시간(잠든 시간 자동 빼기·되돌리기·쿼터 공용 시계) `q_timer` · 저장 공간·밀린 쓰기 `q_store` · 백업·넘버링 되돌리기·밀린 판 `q_backup` · 4Q 그림 파일(`docs/packs/img/<SID>/` + 팩 `imgf` · `tools/<sid>/img_lock.json` — 3Q는 묶음 그대로) `q_img`·`q_imgbuild` · 같은 쿼터 동기화 `q_sync` · 쿼터 분리 `q_isolation`·`q_ident` · 링크 `tools/check_links.py`(3Q = `JBL_Q=3q` — 보관본의 알려진 5건은 KNOWN) · 자리 지킴이 `q_pos`(탭 전환·뒤로·새로고침·↩ 뒤 같은 카드 ±2px) · 화면 훑기 `q_crawl`(`JBL_CRAWL_VW=393`도) · 넘버링 겹침 검토·불러오기 창 분류 기억 `q_numdup`(12-10 — 자동 건너뜀은 같은 출처뿐 · 겹침 칩·나란히 보기·겹침 검토함·'다른 문제임' 기억 `num.x.<과목>.dp` · 창 거르기 기억 `num.fcfg` · 넘버링 자료 ↔ 예상 연결 표 `tools/num/lib_pr.json` — `guide/넘버링_따기.md` 끝 절 · SPEC '12-10 넘버링') · JB 글 하이픈 `q_hyphen`(12-09 — 추출본 `\x02` = 원본 하이픈 · 4Q 파서 rd()는 '-'로) · 고친 자료·JB 다시 올리기 `q_pushrev` · 기준 실패 분류 `tools/tests/STATUS.json`(ux_all이 읽음) · 묶음 보고 `guide/handoff/upg1110/DONE_*.md`

## 사용자 피드백을 받았을 때 (매번 이 순서)
1. 피드백을 **원문 그대로** `guide/피드백기록.md`에 한 줄 추가하고, 규칙이 바뀌면 `guide/정리본_원칙.md`의 해당 항목을 고친다(예시도 갱신).
2. 어느 파일(원고 lec_*.txt / annot / tables / shell)을 어떻게 고칠지 먼저 한 문단으로 말하고 진행한다. 사용자는 대안을 여러 개 놓고 고르는 걸 선호한다 — 방향이 갈리면 2~3안을 제시.
3. 고친 뒤 빌드·검증·자기검토 체크리스트 → 결과를 사이트 기준으로 보고(어느 과목 어느 카드가 어떻게 바뀌었는지).
4. 같은 종류의 지적을 두 번 받지 않도록, 고친 규칙을 다른 과목 원고에도 적용해야 하는지 확인하고 사용자에게 묻는다.
5. **지시가 없어도** 스킬 `.claude/skills/jbl-update/`(RULES·QA·AGENTS·SKILL)를 최신 지시까지 갱신하고, 독립 담당에게 스킬 자기점검(스킬만으로 지금 품질이 나오는지·빠진 지시)을 시킨 뒤 고친다(사용자 10-07). 보고 끝에 "스킬에도 반영: …" 한 줄 — 절차는 SKILL.md '사용자 피드백을 받으면'.

## claude.ai 대화에서 작업한 결과를 받았을 때
- `JBL_HUB.zip`(허브): `JBL_HUB/JBL_HUB.html` → `docs/index.html`, `JBL_HUB/packs/*` → `docs/packs/`로 교체(README.md는 저장소 것 유지). 사용자가 직접 폴더를 바꿔도 된다.
- `JBL_master.zip`(도구·원고·지침): `.venv/bin/python tools/localize.py <zip>` → 출력된 CLAUDE.md·SPEC.md 차이 중 새 규칙만 손으로 합침 → 받은 과목을 재빌드해 `docs/`와 같은지 확인 → 커밋·푸시.
- `guide/정리본_원칙.md`·`guide/피드백기록.md`·`guide/과목노트_<SID>.md`는 다음 과목 작업 전에 반드시 읽는다(누적된 사용자 피드백).

## 클라우드 세션(원본 PDF가 없는 환경)에서 작업할 때
- 먼저 `guide/인수인계_클라우드.md`를 읽는다(A절 = 10-03 인계: 상태·자료 받기·남은 일·주의).
- 원본 PDF(`materials/`·`jb/`)와 `reference/`는 없다. `sh tools/cloud_setup.sh`로 환경을 준비하고, **`sh tools/cloud_materials.sh`로 작업용 추출본을 받는다**(origin `cloud-materials` 브랜치 → `work/`: 7과목 강의자료 쪽 이미지·텍스트·OCR, JB 3판본 추출, 강의 폴더 연결, ESTH 작업 조각 — 사용자가 2026-10-03에 "암호화 없이 그대로·7과목 전부"로 정해 올린 것. main에 합치지 않는다).
- 추출본을 받으면 원고·annot·build4 수정과 **전체 빌드 `sh tools/build_all.sh`**, 자료 대조(쪽 이미지 Read), check_lec·check_years·check_eyears·check_abbr를 클라우드에서 한다. 허브 코드(shell.html)만 고쳤으면 `sh tools/hub_all.sh`(= sync → `tools/rehub.py` → verify → audit → tests)도 된다.
- 맥에서만 되는 것: 새 PDF 추출(`tools/matx.py`·`tools/jbx.py` — pymupdf·tesseract·원본 필요)과 새 과목·새 연도 자료 반영 — `guide/handoff/로컬에서_할_일.md`에 적고 사용자에게 알린다.
- `work/`는 커밋되지 않는다 — `work/<SID>/parts`에서 고친 것은 `tools/merge_parts.py <SID>`로 `tools/<sid>/`에 합쳐야 남는다.
- 원본 자료를 더 올리는 것(원본 PDF·새 자료)은 사용자가 분명히 허락했을 때만.

## 커밋·푸시 정책
- 빌드·검증이 통과하면 `docs/`(와 바뀐 `tools/`)만 커밋하고 `git push`. 메시지 예: `CONS: 서덕규 26 강의자료 반영`.
- `materials/`·`jb/`·`reference/`·`work/`는 **절대 커밋하지 않는다**(.gitignore). 커밋 전 `git status`로 확인.
- 검증 실패 시 커밋하지 말고 사용자에게 무엇이 실패했는지 말한다.
- 푸시 후 Pages 반영까지 1~2분 걸린다고 안내.
