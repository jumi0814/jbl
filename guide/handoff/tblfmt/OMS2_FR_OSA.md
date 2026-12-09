# FR_OSA — OMS2 표 검수(FR · 독립) · 묶음 OSA · RHN (12-09)

맡은 파일 = work/OMS2/parts/tables_OSA.txt · tables_RHN.txt · 손질 보고 = F_OSA.md · 기준본 before/ 읽기만.

## tbl_fmtcheck 끝 출력(검수 뒤 그대로 — 고친 칸 없음)
- OMS2 OSA: 표 9 → 9 · 줄바꿈만 22칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- OMS2 RHN: 표 9 → 9 · 줄바꿈만 9칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)

## 1. 덧붙임 대조 — 20칸(통과 20 · 고침 0 · 뺌 0)
- 18칸 = `{n:A · B}` → `{n:A} / {n:B}`(DIFF 덧붙임 글자가 `}`·`{n:`뿐 — diff로 칸마다 확인, 낱말 그대로).
  OSA: Snoring→OSA 함정 · New approach 함정(셋으로) · 결정 표 Obstruction site·Preference·Age · 특성 표 Effect·Compliance·Challenge / RHN: 교정 범위 4 · 외비 해부 4 · 술식·주입 · 얼굴 지방흡입 · W-plasty·술후 · 자가연골(이갑개) · 쌍꺼풀 방법(필기) 2칸 · Z/W 정의·목적 · 설계.
- 내용 2칸 — 원고 글자 그대로 확인:
  - OSA ① '범주(ICSD-2)' ★ `{jb:O01} 정의 = 범주(p.5)부터 — 기준 목록만 쓰면 반쪽` = tools/oms2/lec_OSA.txt 48줄 E: O01 ⚠ 함정 끝 글 그대로 · O01 출제 24(questions.md 5줄) — 연도 안 씀.
  - OSA ② 'UPPP' ★ `{jb:O09} 두 해 발문이 다름(무엇·합병증 ↔ rationale·indication) — 셋 다 준비` = lec_OSA.txt 352줄 E: O09 ⚠ 함정 끝 글 그대로 · O09 출제 20,19(questions.md 782줄) = '두 해'와 맞음.
- ✗·새 행·새 표 = 0.

## 2. 줄바꿈 — 조각 전체 읽음(OSA 100줄 · RHN 110줄) · 되돌림 0 · 더 나눔 0
- 바뀐 칸 31(OSA 22 · RHN 9) 모두 뜻 단위 사이 ` · ` → ` / `만: 짝·흐름(→ · vs · 수치+단위) 갈림 0 · 낱말 하나만 남은 줄 0 · 표시 `{…}`·괄호 안 ` / ` 0(스크립트로 전 R: 줄 확인) · 표시 짝 깨짐 0.
- 눈여겨본 곳: OSA 진단 기준 `… and / EDS · Or 2 or more …`(and 뒤 EDS-or 짝은 한 줄 — 논리 그대로) · RHN Z/W '설계' `흉터 = 가운데 선 / 이완피부긴장선과 평행 · 가운데 선과 같은 길이의 두 선 …`(평행·같은 길이가 '두 선' 쪽으로 묶여 전체정리표 Z-plasty 행 '두 선 = 이완피부긴장선과 평행·같은 길이'와 같은 뜻 — 오히려 분명해짐) · RHN Scar 유형 3 함정 칸(F가 바로잡은 재발 | 치료 짝 — 맞음).
- 열 꼴: 술식별 Rationale 표 Rationale 열 4행 모두 줄마다 · Tracheostomy·Hyoid '단점' 칸 같은 자리 · 결정 표·특성 표 필기 풀이 열 두 진술 칸 모두 나눔 · 쌍꺼풀 표 두 열 같은 꼴 — 어긋남 없음.
- 70자 넘는 한 줄로 남긴 칸(OSA Clinical observation 9 · Medical 8 · 적응증/금기 목록 · Tracheostomy 'Unfortunately: …' · RHN 얼굴 지방흡입 '선택 = … / pitfalls = …' · 매몰법/절개법 요약)은 같은 종류 낱말 나열이거나 `라벨: 값 · 값`(지시 1절 ②③) — 그대로 둠.

## 3. 빠짐 한 번 더
- table_audit_OMS2.md: OSA·RHN 칩 없는 기출 0 · 안 걸리는 카드 0.
- 조각 안 칩 = OSA O01~O10 전부 · RHN R01 — questions.md '연결 강의 OSA' 10문항 · 'RHN' 1문항과 같음(25년 새 문항 없음).
- 표 안 연도 글(R01 '20' · O09 '20년' · O06 '23년' · O07 '22년')이 questions.md '출제'와 맞음.

## 4. 끝 검사
- tbl_fmtcheck ✗ 0(두 강의) · merge_parts OMS2 --check 통과 · R: 칸 수 = H: 칸 수(어긋남 0) · tfig --check OSA 그림 0 ✗0 · RHN 그림 15 ✗0 · `{jb:` OSA 33 → 33 · RHN 6 → 6.

## 남은 것·사용자 확인
- 메인 몫: 없음.
- 사용자 확인: 긴 같은 종류 나열·`라벨: 값 · 값` 칸(위 2절 끝)을 한 줄로 둠 — 화면에서 더 나누길 원하면 그 칸만 따로.
