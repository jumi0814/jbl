# U_MMA — OMS2 MMA(최진영 25 임시본 · 78쪽 촬영본 · 26 수업 표에 없음) 표 담당 보고

읽음: 조각 work/OMS2/parts/tables_MMA.txt(표 8 = 전체정리표 2 + 비교표 6 · 기준본 work/OMS2/tblfmt/before/tables_MMA.txt와 diff로 같음을 확인한 뒤 시작) · 원고 tools/oms2/lec_MMA.txt의 `!` 경향·공부 전략·@MAP·@G 7묶음·E: 줄(O04 L23 · O08 L58 · O06 L119 · O10 L125) · questions.md 강의별 연결(MMA: 기출 없음 — 다른 강의 O04·O06·O08·O10 축만) · TREND_OMS2 3-4(MMA)·14절(26 수업 표에 MMA 없음 · 최진영 25 문항은 26판에 없음) · pred.txt @MMA 블록 22개(상 6: O06 p.8 · O08 p.3 · p.2 Rationale 4 · p.5 primary · O04 p.1 · p.62 결론) · table_audit_OMS2.md MMA(칩 없는 기출 0 · 안 걸리는 카드 0).
과목 메모대로 MMA는 '과하게 늘리지 않음'을 기준으로 봄.

## 1. 진단
| 물음 | MMA |
|---|---|
| 1 기출 답이 한 자리 | 충분 — 이 강의 기출 0. 다른 강의 축 O04(24·23·21·18 — 직전 2년 24 · 2회 이상) = 전체정리표 ① 'OSA 수술 두 갈래' 행 한 칸 · O08(22·20) = ① 'Phased Surgery 도식' 행 + 'phased vs primary vs UPPP' 표 · O06(23) = '적응증 vs 금기증' 표 + N: 줄(답 'Failure of Phase I surgery' ↔ p.8 목록 구별) · O10(20·18) = 같은 표 '막힌 높이(Fujita)' 행 |
| 2 교수 꼴 | 충분 — 최진영 = 서술·나열·단답(객관식·T/F 0). 목록 칸이 모두 '이름 + 개수'(Rationale 4 · Rationale 7 · Primary 3 · Unsuccessful UPPP 3 · Indication 6 · Contraindication 3 · Cure 정의 3 · 예측 인자 3 · Adverse 3 · Higher risk 3 · modified 대상 3 · Preop 4×2) + ①②③ 순서로 되어 있어 나열 답 그대로 |
| 3 통합 | 충분 — 전체정리표 ①②가 강의 전체(p.1-78)를 행 하나씩 꿰고, 시험 축은 비교표 6장이 각각 한 장에 모음(적응↔금기 · 단계 수술 축 · 외모 축 · 증례 술식·AHI 축 · STO Step 1~5 · 논문 축). 수치도 ① '외울 목록·수치' 열·논문 표에 모여 있음 |
| 4 헷갈리는 짝 | 충분 — 섞이기 쉬운 네 목록(Rationale 4 / 7 / Primary 3 / Unsuccessful UPPP 3)은 'phased vs primary vs UPPP' 표 + ① N: 줄 · Fujita type·PAS 9mm 방향 짝 · 외모 좋아짐(Open·Pronounced·retrusion) ↔ 나빠짐(Acute·small·Procheilia) · 서양 vs 동양 · Conventional vs Rotational vs Segmental 다 나란히 |
| 5 탈 대비 | 충분 — 기출 0 카드 17이 모두 전체정리표 행에 걸림(table_audit 0) · 예상 상 6·중 전부(p.1·2·3·5·8·9·44·61·62 · p.15 cure · p.20 예측 인자 · p.7 술식 구성 · p.37·39·41 외모)가 표 칸에 있음 |

판정: **충분**(손대지 않음 — 새 표 0 · 새 행 0 · 덧붙임 0).
까닭: 이 강의는 이미 표 8장으로 강의 전 축을 덮고 있고, 26 수업 표에 없는 25 임시본 강의라(과목 메모) 표를 더 늘리면 한눈에서 멀어짐. 생각해 본 후보 — '목록 개수 한눈표'(나열 목록 12개를 한 장에) = 전체정리표 ① 행 이름이 이미 '이름 + 개수'라 같은 축의 베낌 · '수치 모음표' = ① 수치 열·논문 표와 축이 같음 → 둘 다 만들지 않음.

## 2. tbl_fmtcheck
```
OMS2 MMA: 표 8 → 8 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
```
merge_parts --check: 검사 통과(쓰지 않음).

## 3. 근거
더한 칸 없음 — 근거 목록 없음.

## 4. 메인 몫
- 이 강의 조각은 바뀐 것 없음 — 합칠 것 없음.
- 원고·annot에서 틀린 곳 찾지 못함(이번에 칸을 대조하지 않음 — 손댄 칸이 없어서).

## 5. 사용자 확인
- MMA는 26 수업 표에 없는 강의(25 최진영 임시본) — 지금 표 8장 그대로 둠. 26 MMA 자료가 오면(또는 26 시험 범위에서 빠지면) 그때 표를 다시 봄.
