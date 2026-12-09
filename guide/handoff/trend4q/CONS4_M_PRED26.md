# M_final (CONS4)
## .venv/bin/python tools/pred_merge.py CONS4 work/CONS4/pred26/PA1.txt work/CONS4/pred26/PA2.txt work/CONS4/pred26/PA3.txt
CONS4: 블록 150 → 150 · 바꾼 강의 ['IRR', 'REP', 'SFA', 'SFB', 'TEMS', 'VPT'] · 옛 문항 보존 ✓(150)
exit 0
## .venv/bin/python tools/pred_check.py CONS4
  IRR: 활성 25 · 보관 0 · 상 7 · 중 14 · 하 4 · 그림빵 3 · 그림 3
  SFA: 활성 38 · 보관 0 · 상 12 · 중 23 · 하 3 · 그림빵 1 · 그림 1
  SFB: 활성 21 · 보관 1 · 상 6 · 중 14 · 하 1 · 그림빵 1 · 그림 2
  TEMS: 활성 19 · 보관 0 · 상 5 · 중 10 · 하 4 · 그림빵 0 · 그림 0
  REP: 활성 25 · 보관 0 · 상 5 · 중 16 · 하 4 · 그림빵 1 · 그림 1
  VPT: 활성 21 · 보관 0 · 상 5 · 중 12 · 하 4 · 그림빵 0 · 그림 1
✗ 0 · △ 0
exit 0
## .venv/bin/python tools/cons4/build4.py
JB 앞면 = 가장 최신 판(자동) 24장 · front= 2장
카드 aid 잠금: IRR 유지 19·이관 0·신규 0 / SFA 유지 19·이관 0·신규 0 / SFB 유지 17·이관 0·신규 0 / EMS 유지 1·이관 0·신규 0 / TEMS 유지 17·이관 0·신규 0 / REP 유지 19·이관 0·신규 0 / VPT 유지 19·이관 0·신규 0 / IMP 유지 1·이관 0·신규 0
/home/user/jbl/tools/cons4/build4.py:1401: DeprecationWarning: 'maxsplit' is passed as positional argument
  ulabs = [re.split(r'\s*[:：]', lecparse._plain(x), 1)[0].strip() for x in L.get('upd') or []]; ulabs = [x for x in ulabs if 0 < len(x) <= 16][:4]
⭐ 시험포인트 구조화(ux2 D04): 47/47줄
🔑 줄 나누기(ux3 N1 key_lines): 상자·칸 224 · 새 구조 114 · 글자가 달라 옛 렌더로 되돌림 0
요지 → 흐름(ux3 fix flow V07 gist_html): 요지 224 · 단계 흐름 10
🔑 180자 초과 카드(상자 밖으로 나눔 대상): IRR 0 · SFA 2 · SFB 2 · EMS 0 · TEMS 12 · REP 16 · VPT 13 · IMP 0
그림빵(S3): 강의 6 · 기출 5 · 예상 6 | IRR(0+3) SFA(1+1) SFB(0+1) EMS(2+0) REP(0+1) VPT(2+0)
예상문제(S3): 활성 149 · 보관 1 · 우선 상/중/하 40/89/20 · oid 5 · 그림 8 · 그림빵 5 
공부 순서 1단계: ⭐ 2회 이상 17문항 | 교수별 최근 짤 비율 [17, 75, 100, 100]
JB 카드 → 예상 칩: 41 문항
JB id 잠금: 50 | 새로 잠금 0 | 옮김 표 24 
그림 파일(packs/img/CONS4): 강의 쪽 698장(새로 인코딩 0 · 원본 같음 698 · 원본 없이 지난 파일 0) · JB 원본 쪽 61장(지난 파일 유지 61) · 쓴 파일 0 · 지난 세대 남김 0 · 지움 0 · 합 32.16MB · 가장 큰 파일 153KB
⭐ 시험포인트로 다뤄지지 않은 연결 기출: []
정리본에 연결 안 된 현 교수·겹침 기출(미복원 제외): []
자리 표시 강의 몫(정리본을 쓸 때 ⭐): ['M08']
정리본이 가리키는 없는 문항: []
lecture images 698 | sizes MB: {'docs/packs/CONS4.js': 4.43, 'work/임상치과보존학_JBL.html': 48.7} | img chunks MB {}
exit 0
## tools/link_audit.py CONS4
CONS4: ✗ 0 · △ 0 (최근 해 25) · 정리본 작성 중 강의 2(⭐ 검사 건너뜀: EMS IMP)
RESULT PASS
## tools/fmt_audit.py CONS4
  ? CONS4 L01 [서술형] 형식 단서 없음 — 서술형 근거 불명 — 7. 근관치료의 성공의 임상적 기준 (23,21)
  ? CONS4 L12 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 17. MTA 의 임상적 적용 (23,22)
  ? CONS4 L24 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 29. 한국인의 C-shaped canal 의 incidence (20,16,14,11)
  ? CONS4 L26 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 9. strip perforation 의 원인(3 점) (25) [25 탈]
  ? CONS4 I05 [서술형] 형식 단서 없음 — 서술형 근거 불명 — 40. 교정적 맹출 시킬때 두 방법의 차이 (23)
CONS4: 문항 43 · 형식 {객관식 11, 빈칸 1, 단답형 9, 넘버링 5, 서술형 17} · 의심 5
  md → work/_tmp/fmt26/CONS4.md
RESULT PASS
## tools/check_lec.py CONS4
· CONS4: 팩이 qids.json보다 새것 — 문항·연결이 바뀌었으면 .venv/bin/python tools/dump_review.py CONS4 다시
✓ CONS4/IRR: 카드 19 · 항목 211 · 표 9 · ⭐ 0 · 그림 71 · 암기 97 · 쪽 72   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 170자 넘는 한 덩어리 1줄(줄 214) — 120자 넘는 줄은 ' / '·하위 '  - '로 나눔(RULES 3·4)
✓ CONS4/SFA: 카드 19 · 항목 166 · 표 3 · ⭐ 25 · 그림 147 · 암기 91 · 쪽 147   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 카드11 "Furcation Perforation Repair —": 빨강 31% (30% 넘음 — 🔑·⚡와 겹치는 본문 {r:}는 **굵게**로)
✓ CONS4/SFB: 카드 17 · 항목 184 · 표 2 · ⭐ 8 · 그림 146 · 암기 66 · 쪽 146   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
· CONS4/EMS: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
✓ CONS4/TEMS: 카드 17 · 항목 171 · 표 7 · ⭐ 2 · 그림 57 · 암기 63 · 쪽 56   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ CONS4/REP: 카드 19 · 항목 213 · 표 12 · ⭐ 6 · 그림 89 · 암기 86 · 쪽 89   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ CONS4/VPT: 카드 19 · 항목 341 · 표 8 · ⭐ 6 · 그림 139 · 암기 88 · 쪽 176   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
· CONS4/IMP: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
🔑 렌더(ux3 N): 🔑 110 · 요지 110 · 옛 렌더와 글자 다름 0 · key_lines 되돌림 0 · 80자 넘는 한 줄 덩어리 44 → 20 (🔑 상자 기준 — 정리표 🔑 칸도 같은 수)
## tools/check_eyears.py CONS4
== CONS4: 배지에 없는 해를 쓴 ⭐·🎯 0건
## tools/scan_render.py CONS4
CONS4 결함 0
RESULT PASS
