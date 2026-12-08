# M_final OMS2 (P1,P2)
pred_merge 실제 병합: 블록 132 → 132 (옛 문항 보존 131)
## .venv/bin/python tools/pred_check.py OMS2
△ OSA 줄 187: 같은 문제 글(줄 103)
  AES: 활성 24 · 보관 0 · 상 8 · 중 14 · 하 2 · 그림빵 2 · 그림 2
  CMP: 활성 7 · 보관 0 · 상 5 · 중 1 · 하 1 · 그림빵 0 · 그림 0
  MMA: 활성 21 · 보관 1 · 상 6 · 중 11 · 하 4 · 그림빵 0 · 그림 0
  OSA: 활성 30 · 보관 0 · 상 8 · 중 19 · 하 3 · 그림빵 1 · 그림 1
  RHN: 활성 26 · 보관 0 · 상 8 · 중 14 · 하 4 · 그림빵 1 · 그림 1
  SOFT: 활성 23 · 보관 0 · 상 7 · 중 11 · 하 5 · 그림빵 7 · 그림 7
✗ 0 · △ 1
## .venv/bin/python tools/oms2/build4.py
JB 앞면 = 가장 최신 판(자동) 11장 · front= 2장
카드 aid 잠금: OSA 유지 19·이관 0·신규 0 / AES 유지 16·이관 0·신규 0 / RHN 유지 19·이관 0·신규 0 / MMA 유지 17·이관 0·신규 0 / POPA 유지 1·이관 0·신규 0 / SOFT 유지 14·이관 0·신규 0 / BONE 유지 1·이관 0·신규 0 / TE 유지 1·이관 0·신규 0 / CMP 유지 1·이관 0·신규 0 / FG 유지 1·이관 0·신규 0 / LOAD 유지 1·이관 0·신규 0
/home/user/jbl/tools/oms2/build4.py:1384: DeprecationWarning: 'maxsplit' is passed as positional argument
  ulabs = [re.split(r'\s*[:：]', lecparse._plain(x), 1)[0].strip() for x in L.get('upd') or []]; ulabs = [x for x in ulabs if 0 < len(x) <= 16][:4]
⭐ 시험포인트 구조화(ux2 D04): 43/44줄
🔑 줄 나누기(ux3 N1 key_lines): 상자·칸 182 · 새 구조 120 · 글자가 달라 옛 렌더로 되돌림 0
요지 → 흐름(ux3 fix flow V07 gist_html): 요지 182 · 단계 흐름 8
🔑 180자 초과 카드(상자 밖으로 나눔 대상): OSA 14 · AES 1 · RHN 1 · MMA 2 · POPA 0 · SOFT 1 · BONE 0 · TE 0 · CMP 0 · FG 0 · LOAD 0
그림빵(S3): 강의 6 · 기출 4 · 예상 11 | OSA(0+1) AES(0+2) RHN(0+1) SOFT(2+7) BONE(1+0) TE(1+0)
예상문제(S3): 활성 131 · 보관 1 · 우선 상/중/하 42/70/19 · oid 4 · 그림 11 · 그림빵 11 
공부 순서 1단계: ⭐ 2회 이상 26문항 | 교수별 최근 짤 비율 [71, 86, 73]
JB 카드 → 예상 칩: 32 문항
JB id 잠금: 48 | 새로 잠금 0 | 옮김 표 8 
그림 파일(packs/img/OMS2): 강의 쪽 278장(새로 인코딩 0 · 원본 같음 278 · 원본 없이 지난 파일 0) · JB 원본 쪽 48장(지난 파일 유지 48) · 쓴 파일 0 · 지난 세대 남김 0 · 지움 0 · 합 14.45MB · 가장 큰 파일 120KB
⭐ 시험포인트로 다뤄지지 않은 연결 기출: []
정리본에 연결 안 된 현 교수·겹침 기출(미복원 제외): []
자리 표시 강의 몫(정리본을 쓸 때 ⭐): ['B01', 'B05']
정리본이 가리키는 없는 문항: []
lecture images 278 | sizes MB: {'docs/packs/OMS2.js': 3.49, 'work/구강악안면외과학2_JBL.html': 24.13} | img chunks MB {}
## .venv/bin/python tools/link_audit.py OMS2
OMS2: ✗ 0 · △ 0 (최근 해 25) · 정리본 작성 중 강의 3(⭐ 검사 건너뜀: BONE POPA TE)
RESULT PASS
## .venv/bin/python tools/fmt_audit.py OMS2
  ? OMS2 O06 [단답형] 형식 단서 없음(물음표·쓰시오 없음) — 기본값 단답형 — 10. 양악전진술(MMA)의 적응증(23)
  ? OMS2 S02 [객관식] 객관식인데 번호 붙은 보기 줄 없음 — 3. 다음 피부 단면 그림에서 STSG 와 FTSG 의 경계부위를 고르시오. (25,24,23,22)
  ? OMS2 S06 [객관식] 객관식인데 번호 붙은 보기 줄 없음 — 9. 피지샘 모근 땀샘 위치 그려진 그림과 깊이에 따른 설명이 주어진 객관식 문항(22)
  ? OMS2 S07 [객관식] 객관식인데 번호 붙은 보기 줄 없음 (보기 미복원 표기) — 1. 옳은선지 고르기(객관식) (2021,2020)
  ? OMS2 S08 [객관식] 객관식인데 번호 붙은 보기 줄 없음 — 4. 그림 주고 FTSG 부위 고르기(2021,2020)
  ? OMS2 T04 [객관식] 객관식인데 번호 붙은 보기 줄 없음 — 2. PRP 의 특징 관련 객관식 문항
OMS2: 문항 39 · 형식 {객관식 9, 빈칸 1, 단답형 10, 넘버링 5, 서술형 14} · 의심 6
  md → work/_tmp/fmt26/OMS2.md
RESULT PASS
## .venv/bin/python tools/check_lec.py OMS2
· OMS2: 팩이 qids.json보다 새것 — 문항·연결이 바뀌었으면 .venv/bin/python tools/dump_review.py OMS2 다시
✓ OMS2/OSA: 카드 19 · 항목 169 · 표 13 · ⭐ 11 · 그림 71 · 암기 93 · 쪽 79   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ OMS2/AES: 카드 16 · 항목 133 · 표 1 · ⭐ 2 · 그림 35 · 암기 58 · 쪽 41   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ OMS2/RHN: 카드 19 · 항목 114 · 표 3 · ⭐ 2 · 그림 28 · 암기 69 · 쪽 32   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
✓ OMS2/MMA: 카드 17 · 항목 156 · 표 11 · ⭐ 4 · 그림 77 · 암기 74 · 쪽 78   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
· OMS2/POPA: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
✓ OMS2/SOFT: 카드 14 · 항목 77 · 표 10 · ⭐ 13 · 그림 28 · 암기 55 · 쪽 34   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
· OMS2/BONE: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
· OMS2/TE: 정리본 작성 중(자리 표시 카드 — Q4_JB_BRIEF 6) · 검사 안 함 — 작성 담당이 쓰면 검사
✓ OMS2/CMP: 카드 1 · 항목 0 · 표 0 · ⭐ 6 · 그림 0 · 암기 8 · 쪽 0   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 카드1 "Past exams only": # 소제목·- 항목이 하나도 없음(🔑 줄에 몰아씀?)
✓ OMS2/FG: 카드 1 · 항목 0 · 표 0 · ⭐ 4 · 그림 0 · 암기 7 · 쪽 0   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
   · 카드1 "Past exams only": # 소제목·- 항목이 하나도 없음(🔑 줄에 몰아씀?)
✓ OMS2/LOAD: 카드 1 · 항목 1 · 표 0 · ⭐ 2 · 그림 0 · 암기 3 · 쪽 0   (승인 기준 DD1: 카드 19 · 항목 75 · 표 4 · ⭐ 19 · 그림 40 · 75쪽)
🔑 렌더(ux3 N): 🔑 88 · 요지 88 · 옛 렌더와 글자 다름 0 · key_lines 되돌림 0 · 80자 넘는 한 줄 덩어리 24 → 7 (🔑 상자 기준 — 정리표 🔑 칸도 같은 수)
## .venv/bin/python tools/scan_render.py OMS2
OMS2 괄호 짝(블록) 1
RESULT PASS
## .venv/bin/python tools/check_eyears.py OMS2
== OMS2: 배지에 없는 해를 쓴 ⭐·🎯 0건
## .venv/bin/python tools/check_years.py OMS2
== OMS2: 의심 0건
## .venv/bin/python tools/check_abbr.py OMS2
== OMS2: 자료·JB에 없는 약어 20개
   APAP      17회  lec_MMA.txt:133, lec_MMA.txt:134, lec_MMA.txt:135, lec_MMA.txt:135, lec_MMA.txt:138, lec_MMA.txt:139
   OMS2       4회  pred.txt:19, pred.txt:49, pred.txt:178, pred.txt:358
   FAMS       2회  lec_MMA.txt:385, lec_MMA.txt:385
   FRCS       1회  lec_MMA.txt:385
   ORL        1회  lec_MMA.txt:385
   OMS        1회  lec_MMA.txt:385
   C3A2       1회  lec_OSA.txt:188
   C4A1       1회  lec_OSA.txt:188
   O2A1       1회  lec_OSA.txt:188
   REOG       1회  lec_OSA.txt:188
   LEOG       1회  lec_OSA.txt:188
   EMG        1회  lec_OSA.txt:188
   PTAF       1회  lec_OSA.txt:188
   FLW        1회  lec_OSA.txt:188
   THO        1회  lec_OSA.txt:188
   ABD        1회  lec_OSA.txt:188
   ECG        1회  lec_OSA.txt:188
   PTV        1회  lec_OSA.txt:264
   PNS        1회  lec_OSA.txt:264
   PHW        1회  lec_OSA.txt:264
## 요약: pred_check ✗0 △1(OSA 187=103) · 나머지 PASS · 약어 OMS2(pred.txt 4곳)·lec 약어는 예상 무관
