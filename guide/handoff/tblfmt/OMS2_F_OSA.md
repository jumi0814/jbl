# F_OSA — OMS2 표 손질(F) · 묶음 OSA · RHN (12-09)

맡은 파일 = work/OMS2/parts/tables_OSA.txt · tables_RHN.txt (기준본 before/는 읽기만).

## 결과(tbl_fmtcheck 출력 그대로)
- OMS2 OSA: 표 9 → 9 · 줄바꿈만 22칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- OMS2 RHN: 표 9 → 9 · 줄바꿈만 9칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- 덧붙임 20칸 중 18칸 = 필기 표시를 줄마다 닫고 다시 연 것(`{n:A · B}` → `{n:A} / {n:B}` — 낱말 그대로, 늘어난 글자는 `}`·`{n:`뿐) · 진짜 내용 덧붙임 = OSA 2칸(아래).

## 열마다 정한 기준
- 전체정리표 '핵심(슬라이드)'·'외울 목록·수치': 라벨·사실이 다른 덩어리 사이 ` · ` → ` / `(근거 연구 수치·Fujita type 셋·My experience 증례 → 술식 짝·Summary 다섯 문장·New approach 술식 다섯·W-plasty/술후 관리·Z-plasty 설계) · 같은 종류 낱말 나열(Medical 8·Clinical observation 9·적응증·금기 목록·결정 표 9 요소)과 `라벨: 값 · 값`(Unfortunately: … · Rationale 5: … · 선택 = … / pitfalls = …)은 한 줄 그대로 · ①②③ 차례 칸은 빌드가 나눔.
- 전체정리표 '함정·구별': 필기 두 사실이면 `{n:}`를 나눠 두 줄 · 35자 안쪽·A vs B 짝은 그대로.
- 비교표 '필기 풀이' 열: 서로 다른 두 진술이면 한 줄씩(결정 표 9의 Obstruction site·Preference·Age · 치료 특성 Effect·Compliance·Challenge · 쌍꺼풀 방법 · Z/W 정의·설계 · 자가연골 이갑개) · 한 문장 필기는 그대로.
- 술식별 Rationale 표: Rationale 열 = 항목마다 한 줄(4행 모두) · Indication 열 = 한 줄 목록 그대로 · 단점·합병증 열 = 전체정리표 ②와 같은 자리에서 나눔(Tracheostomy·Hyoid).
- 쌍꺼풀 표: 대상 환자·쓰는 경우 = 환자/경우마다 한 줄(장점 칸이 이미 그 꼴).
- JB 답 원문 칸(R01 실리콘·고어텍스 ★ 칸)·N: 줄은 손대지 않음.
- 잘못 나뉜 곳 되돌림 1: RHN 전체정리표 ② 'Scar 유형 3' 함정 칸 — `재발 = 장력에 따라 / 낮음 / 높음 · 치료 = … / … / …`가 '높음 · 치료' 처럼 짝이 갈려 있어 → 값 사이는 ` · `, 재발|치료 사이만 ` / `(글자 그대로 · 줄바꿈만 판정).

## 덧붙인 것(내용 — 2칸)
1. OSA 전체정리표 ① '범주(ICSD-2)' ★ 칸 `{jb:O01}` 뒤 + "정의 = 범주(p.5)부터 — 기준 목록만 쓰면 반쪽" — 근거 tools/oms2/lec_OSA.txt 48줄 E: O01 ⚠ 함정 글 그대로(24년 정의 문제 — 범주 빠뜨리는 함정).
2. OSA 전체정리표 ② 'UPPP' ★ 칸 `{jb:O09}` 뒤 + "두 해 발문이 다름(무엇·합병증 ↔ rationale·indication) — 셋 다 준비" — 근거 lec_OSA.txt 352줄 E: O09 ⚠ 함정 글 그대로(20·19년 발문 차이).

## 내용 검토(2절)
- ① 칩 없는 기출: table_audit OSA 0 · RHN 0 · 문항 OSA O01~O10 · RHN R01 모두 칩 있음(questions.md — 두 강의 25년 새 문항 없음).
- ② 빠진 시험 재료: RHN 유일 수업 강조 `{e:}`(scar 세 유형 — lec_RHN 312줄)는 전체정리표·Scar 표 모두 있음 · OSA 기출 답 뼈대(Fujita %·phased protocol 6 months·MMA indication·UPPP 합병증 11·결정 표 9)는 표에 다 있음.
- ③ 헷갈리는 짝: 이미 함정 칸·변형 대비 N:이 있음(MMA Rationale vs Indication · 필기 1/3 vs 슬라이드 % · Silicone vs Gortex · 비후성 vs 켈로이드) → 위 2칸만 더함.
- ④ 틀린 칸: 없음.

## 끝 검사
- tbl_fmtcheck ✗ 0(두 강의) · merge_parts OMS2 --check 통과 · R: 칸 수 = H: 칸 수(어긋남 0) · tfig --check OSA 그림 0 ✗0 · RHN 그림 15 ✗0 · `{jb:` OSA 33 → 33 · RHN 6 → 6.

## 메인 몫·사용자 확인
- 메인 몫: 없음(원고·annot에서 문제 못 찾음).
- 사용자 확인: 같은 종류 낱말 긴 나열(OSA Clinical observation 9 · 진단 기준 다섯 증상 · RHN 얼굴 지방흡입 '선택 = … / pitfalls = …')은 지시 1절 ②대로 한 줄로 둠 — 화면에서 더 나누길 원하면 알려 주기.
