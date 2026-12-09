# FR_GAI — RAD 표 검수 (GAI · Generative AI in Dentistry · 독립)

맡은 파일 = work/RAD/parts/tables_GAI.txt · 손질 보고 = F_GAI.md · 기준본 before/tables_GAI.txt(읽기만)

## tbl_fmtcheck (다시 돌림 — 출력 그대로)
RAD GAI: 표 10 → 10 · 줄바꿈만 40칸 · 덧붙임 13칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)

## 1. 덧붙임 대조 — 13칸 + N: 1줄 = 14건 (통과 14 · 고침 0 · 뺌 0)
- `} / {u:` 표시 닫고 다시 열기 10칸(②OrthoMorphNet 3·4칸 · ③Anomaly diffusion 2칸 · ③DenAI 4칸 · Diffusion 표 DentalDiff+ 4·5칸 · 논문 표 OrthoMorphNet 5·6칸 · Anomaly Localization 6칸 · LLM 표 Autonomous agent 2칸) — DIFF의 덧붙임 글자가 `}`·`{u:`·` / `뿐, 낱말 그대로 · 통과.
- ③ 'LLM · AI 진화' EVOLUTION OF LLMS: TEXT 2020 → VOICE 2021 → CODE 2023 → IMAGE 2025 — 원고 lec_GAI.txt 592행(M:)과 글자 같음 · 567행 · 쪽 그림 GAI p.35 Read로 확인(EVOLUTION OF LLMS 상자 · 2020/2021/2023/2025) · 통과.
- ③ 'SMART · Take-home' Take-home 4 — 원고 763행(M:)과 글자 같음 · 쪽 그림 p.55 확인(01~04 제목 그대로) · 통과.
- LLM 표 'Autonomous agent · Multi-agent system' {n:multimodal …} / {n:multi-agent …} — 원고 667행(M:)과 글자 같음 · 658-659행 · 쪽 그림 p.43 필기 확인 · 통과.
- 표 ① N: 'JB 26판(2025년 시험)에도 이 강의 문항 없음' — questions.md 강의별 연결 'GAI: '(빈칸) · table_audit 'GAI … 기출 0' 확인 · 통과.

## 2. 줄바꿈 — 조각 전체(10표 · 103줄) 읽음 · 되돌림 0칸 · 더 나눔 0칸
- 짝·흐름(→ 사슬 · A ↔ B · IoU 0.65 · AP 0.70 · 라벨: 값 · 값)이 갈린 줄 없음 · 낱말 하나만 남은 줄 없음 · 괄호 안 끊김 없음 · `{ }` 짝·괄호 짝 전 줄 맞음(스크립트 확인).
- 70자 넘는 한 줄은 같은 종류 낱말 나열뿐(② GAN 변형 연표 · ③ DenAI 에이전트 8 · LLM 표 장점·한계 목록) — 브리프 '나누지 않는 것 ②'에 맞아 그대로.
- 같은 열 꼴: 행마다 기준 일치(모델·슬라이드 글머리 한 줄씩 · 결과 수치마다 한 줄).

## 3. 빠짐 한 번 더
- 이 강의 JB 문항 0(26판 포함) — 칩 없는 기출 해당 없음.

## 4. 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts --check 검사 통과 · tfig --check 표 칸 그림 56 · ✗ 0 · R: 칸 수 = H: 칸 수(10표) · `{jb:` 4 → 4(줄지 않음 — F 보고의 '1 → 1'은 셈 차이일 뿐).

## 남은 것 · 메인 몫
- (작음) 표 ③ src=에 [[GAI:55]]가 없음(Take-home 4 덧붙임의 쪽) — #TBL 줄은 손대지 않음 · 필요하면 메인이 src에 더함.
- F_GAI 메인 몫(원고 8행 JB 경향에 '26판(2025년 시험)에도 없음' 덧붙이기) 동의.
- 사용자 확인: 없음.
