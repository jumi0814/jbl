# GERI4 final (P1=HARD)
## .venv/bin/python tools/pred_merge.py GERI4 work/GERI4/pred26/PA1.txt --dry
GERI4: 블록 159 → 159 · 바꾼 강의 ['HARD'] · 옛 문항 보존 ✓(19)
## .venv/bin/python tools/pred_merge.py GERI4 work/GERI4/pred26/PA1.txt
exit 0
GERI4: 블록 159 → 159 · 바꾼 강의 ['HARD'] · 옛 문항 보존 ✓(19)
## .venv/bin/python tools/pred_check.py GERI4
exit 0
△ DEN 줄 370: 상자 16개 · 답 번호 15개
  PER: 활성 33 · 보관 0 · 상 12 · 중 17 · 하 4 · 그림빵 1 · 그림 1
  SYS: 활성 41 · 보관 0 · 상 10 · 중 22 · 하 9 · 그림빵 1 · 그림 1
  BIO: 활성 27 · 보관 0 · 상 8 · 중 10 · 하 9 · 그림빵 0 · 그림 8
  PRO: 활성 19 · 보관 0 · 상 5 · 중 11 · 하 3 · 그림빵 1 · 그림 1
  DEN: 활성 19 · 보관 1 · 상 5 · 중 11 · 하 3 · 그림빵 1 · 그림 2
  HARD: 활성 19 · 보관 0 · 상 6 · 중 10 · 하 3 · 그림빵 1 · 그림 1
✗ 0 · △ 1
## .venv/bin/python tools/geri4/build4.py
exit 0
JB 앞면 = 가장 최신 판(자동) 41장 · front= 0장
미복원 자리 카드 숨김(기출 대장에만): ['Z01', 'Z02', 'Z03', 'Z04', 'Z05', 'Z06', 'Z07', 'Z08', 'Z09', 'Z10', 'Z11', 'Z12', 'Z13', 'Z14', 'Z15', 'Z16', 'Z17']
카드 aid 잠금: SYS 유지 19·이관 0·신규 0 / PER 유지 18·이관 0·신규 0 / BIO 유지 13·이관 0·신규 0 / PRO 유지 19·이관 0·신규 0 / DEN 유지 19·이관 0·신규 0 / HARD 유지 16·이관 0·신규 0 / OSC 유지 1·이관 0·신규 0 / OMF 유지 1·이관 0·신규 0 / ARA 유지 1·이관 0·신규 0
/home/user/jbl/tools/geri4/build4.py:1405: DeprecationWarning: 'maxsplit' is passed as positional argument
  ulabs = [re.split(r'\s*[:：]', lecparse._plain(x), 1)[0].strip() for x in L.get('upd') or []]; ulabs = [x for x in ulabs if 0 < len(x) <= 16][:4]
⭐ 시험포인트 구조화(ux2 D04): 91/91줄
🔑 줄 나누기(ux3 N1 key_lines): 상자·칸 214 · 새 구조 110 · 글자가 달라 옛 렌더로 되돌림 0
요지 → 흐름(ux3 fix flow V07 gist_html): 요지 214 · 단계 흐름 6
🔑 180자 초과 카드(상자 밖으로 나눔 대상): SYS 2 · PER 0 · BIO 1 · PRO 3 · DEN 4 · HARD 0 · OSC 0 · OMF 0 · ARA 0
그림빵(S3): 강의 5 · 기출 0 · 예상 5 | SYS(0+1) PER(0+1) PRO(0+1) DEN(0+1) HARD(0+1)
예상문제(S3): 활성 158 · 보관 1 · 우선 상/중/하 46/81/31 · oid 5 · 그림 14 · 그림빵 5 
공부 순서 1단계: ⭐ 2회 이상 30문항 | 교수별 최근 짤 비율 [33, 60, 38, 100, 50, 93]
JB 카드 → 예상 칩: 65 문항
JB id 잠금: 81 | 새로 잠금 0 | 옮김 표 13 
그림 파일(packs/img/GERI4): 강의 쪽 237장(새로 인코딩 0 · 원본 같음 237 · 원본 없이 지난 파일 0) · JB 원본 쪽 92장(지난 파일 유지 77) · 쓴 파일 0 · 지난 세대 남김 0 · 지움 0 · 합 15.63MB · 가장 큰 파일 114KB
⭐ 시험포인트로 다뤄지지 않은 연결 기출: []
정리본에 연결 안 된 현 교수·겹침 기출(미복원 제외): []
자리 표시 강의 몫(정리본을 쓸 때 ⭐): []
정리본이 가리키는 없는 문항: []
lecture images 237 | sizes MB: {'docs/packs/GERI4.js': 4.12, 'work/노인치과학_JBL.html': 26.34} | img chunks MB {}
## .venv/bin/python tools/link_audit.py GERI4
exit 0
GERI4: ✗ 0 · △ 1 (최근 해 25) · 정리본 작성 중 강의 1(⭐ 검사 건너뜀: OSC)
RESULT PASS
## .venv/bin/python tools/fmt_audit.py GERI4
exit 0
  ⚠ GERI4 assemble에만 있는 문항 17개(팩에 없음 — 빌드 전?): Z01 Z02 Z03 Z04 Z05 Z06 Z07 Z08 Z09 Z10 Z11 Z12
  ? GERI4 P05 [서술형] 형식 단서 없음 — 서술형 근거 불명 — 20. 노인환자 치주치료 특성 (24 탈, 25 강조)
  ? GERI4 D01 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 22. Excessive interocclusal rest space의 문제점 (24 탈)
  ? GERI4 D02 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 24. Disadvantages of non-anatomical tooth (24 탈)
  ? GERI4 D03 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 8. Describe indication for non-anatomic tooth
  ? GERI4 D04 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 9. VD 높을 때 발생하는 문제점 (22,21)
  ? GERI4 R05 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 5. high VD와 low VD에서 발생하는 문제 (23,20)
  ? GERI4 R06 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 14-1. 교합고경 높을 때 발생하는 문제 (20)
  ? GERI4 R08 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 13. 노인 환자 진료 특성
GERI4: 문항 70 · 형식 {객관식 18, T/F 16, 빈칸 4, 단답형 13, 넘버링 3, 서술형 16} · 의심 8 (참고 9)
  md → work/_tmp/fmt26/GERI4.md
RESULT PASS
## .venv/bin/python tools/check_lec.py GERI4
exit 0
· GERI4: 팩이 qids.json보다 새것 — 문항·연결이 바뀌었으면 .venv/bin/python tools/dump_review.py GERI4 다시
✓ GERI4/SYS: 카드 19 · 항목 189 · 표 9 · ⭐ 14 · 그림 44 · 암기 84 · 쪽 50   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 170자 넘는 한 덩어리 1줄(줄 546) — 120자 넘는 줄은 ' / '·하위 '  - '로 나눔(RULES 3·4)
✓ GERI4/PER: 카드 18 · 항목 139 · 표 7 · ⭐ 30 · 그림 27 · 암기 61 · 쪽 36   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ GERI4/BIO: 카드 13 · 항목 63 · 표 9 · ⭐ 15 · 그림 14 · 암기 48 · 쪽 16   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ GERI4/PRO: 카드 19 · 항목 137 · 표 2 · ⭐ 8 · 그림 32 · 암기 54 · 쪽 34   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 170자 넘는 한 덩어리 1줄(줄 303) — 120자 넘는 줄은 ' / '·하위 '  - '로 나눔(RULES 3·4)
✓ GERI4/DEN: 카드 19 · 항목 147 · 표 4 · ⭐ 8 · 그림 35 · 암기 66 · 쪽 36   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ GERI4/HARD: 카드 16 · 항목 106 · 표 16 · ⭐ 11 · 그림 42 · 암기 48 · 쪽 45   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 170자 넘는 한 덩어리 1줄(줄 108) — 120자 넘는 줄은 ' / '·하위 '  - '로 나눔(RULES 3·4)
   · 카드15 "Caries Control Restoration": 빨강 36% (30% 넘음 — 🔑·⚡와 겹치는 본문 {r:}는 **굵게**로)
· GERI4/OSC: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
✓ GERI4/OMF: 카드 1 · 항목 1 · 표 0 · ⭐ 0 · 그림 0 · 암기 6 · 쪽 64   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 카드 쪽 범위에 빠진 쪽: 2-64 (표지·목차·참고문헌이면 무시)
✓ GERI4/ARA: 카드 1 · 항목 1 · 표 0 · ⭐ 5 · 그림 0 · 암기 5 · 쪽 0   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
🔑 렌더(ux3 N): 🔑 106 · 요지 106 · 옛 렌더와 글자 다름 0 · key_lines 되돌림 0 · 80자 넘는 한 줄 덩어리 33 → 15 (🔑 상자 기준 — 정리표 🔑 칸도 같은 수)
## .venv/bin/python tools/scan_render.py GERI4
exit 0
GERI4 결함 0
RESULT PASS
## .venv/bin/python tools/check_eyears.py
exit 0
== OMS2: 배지에 없는 해를 쓴 ⭐·🎯 0건
== CONS4: 배지에 없는 해를 쓴 ⭐·🎯 0건
== IMPL4: 배지에 없는 해를 쓴 ⭐·🎯 0건
== ANAT4: 배지에 없는 해를 쓴 ⭐·🎯 0건
== HINS: 배지에 없는 해를 쓴 ⭐·🎯 0건
== GERI4: 배지에 없는 해를 쓴 ⭐·🎯 0건
== PHARM4: 배지에 없는 해를 쓴 ⭐·🎯 0건
== RAD: 배지에 없는 해를 쓴 ⭐·🎯 0건
== OPATH: 배지에 없는 해를 쓴 ⭐·🎯 0건
== ESTH4: 배지에 없는 해를 쓴 ⭐·🎯 0건

## 요약
전: 블록 154 (HARD 14) → 후: 블록 159 (HARD 19) · 활성 158(보관 1) · 상/중/하 46/81/31 · 그림 14 · 그림빵 5 · oid 5
HARD: 활성 19 · 상 6 · 중 10 · 하 3 · 그림빵 1 · 그림 1 · 검사 ✗0
남은 △: DEN 줄 370 상자16/답15(HARD 아님) · link_audit 최근 해 25 △1
