# UR_OPMD — OPATH OPMD(윤혜정 · 26 자료 261002) 독립 검수 보고(12-10)

읽음: 조각 tables_OPMD.txt 전부(9표) · DIFF(before 대비 = 새 표 1 · 기존 8표 글자 그대로 확인) · lec_OPMD.txt 해당 줄(27-28·75-78·114-122·150-155·168-181·207-215·272-277·358-366) · questions.md O03·O05 · pred.txt @OPMD 빈칸 3문항 · 쪽 그림 p.2·4·8·11·12·15·20·31 Read(8장).

## 1. 새 표 낱말 대조 — 「수치·순서 모음」 10행 × 5열
| 행 | 근거 | 판정 |
|---|---|---|
| OPMD 전체 | p.2 그림 "worldwide prevalence: 4.5% · approximately 8% · considerably variable by disorder type (ex. PVL 44-100%)" · lec 27-28 | 통과 · 기출 칸 고침(아래) |
| Leukoplakia | p.4 "4.1% (1.5-4.3%) · 4-22%" · lec 75-76 | 통과 · 기출 칸 고침 |
| 성별·나이 | p.4 "Male predilection: 60-80% of cases · older than 40 years (average age=60; similar to that of cancer)" · p.11 여성 환자·비흡연자 | 통과 |
| 악성 전환 시기 | p.8 "보통 백반증이 처음 발생한 후 2-4년 내 악성 전환" · p.11 "수 년 이상 지속된 병소" | 통과 |
| epithelial dysplasia 동반 | p.8 "12% (from the meta-analysis)" · O05 답 첫 줄 | 통과 |
| HIGH-RISK SITES | p.8 순서 그대로 · p.11 "구강저 및 혀 ventral" | 통과 |
| Erythroplakia | p.12 "Prevalence: 0.01-0.83% · greater risk for malignancy" | 통과 |
| PVL | p.15 "Malignant potential : up to 70%" · p.2 44-100% | **고침** — O03 보기 5) 인용이 'PVL보다'로 줄여 쓴 글 → JB 글 그대로 "악성 전환 빈도는 proliferative verrucous leukoplakia보다 높다" |
| candidal hyphae | p.20 "2 µm in diameter" | 통과 |
| 치료 흐름 수치 | p.31 "10-35% · * verruciform: 83% · 바로 제거하기보다는 6개월마다 f/u · Excision of mild dysplasias at the discretion of the clinician · Excise and observe" | 통과 |
| N: 두 줄 | pred @OPMD 빈칸(수치) 중 · 빈칸(순서·수치) 중 · 빈칸(치료 흐름) 하 · O03 보기 5) | 통과 |

대조 11(행 10 + N:) — 통과 9 · 고침 2(PVL 보기 인용 · OPMD/Leukoplakia 행 기출 칸 "{jb:O01} 정의 칸/임상명 칸" → "{jb:O01} 같은 쪽(수치는 안 물음)" — O01 답에 수치가 없어 '그 칸이 기출'로 읽히는 오해 막음) · 뺌 0.

## 2. 쓸모 판정
- 새 표 = 예상 빈칸 @OPMD '빈칸(수치)'(p.2·4 일곱 칸)과 '빈칸(순서·수치)'(HIGH-RISK SITES·2-4년·epithelial dysplasia·12%)의 답이 표 한 장에서 전부 나옴 · 23 객관식 보기 5)(홍반증 ↔ PVL 수치)와 '남성·흡연자' 함정을 이웃 값 열로 바로 가름. 기존 '백반증·홍반증·PVL' 표와 숫자가 겹치나 축(병소 × 정의)이 달라 베낌 아님 — 유지.
- 다시 판정(1절 다섯 물음): 표 담당 진단에 동의 — O01~O06 답 뼈대가 모두 한 표 한 자리에 있음 · 감별 양방향·a~h·조건 5+1·등급 → 치료가 이미 통합 · 기출 0 카드 모두 표에 걸림. 빠진 통합 표 없음 → 검수가 더한 것 0.

## 3. 읽기
같은 열 같은 꼴(값 열 = 슬라이드 글 / 줄 · 쪽 열 = p.N · 기출 열 = 칩 + 한 마디) · 10행 × 5열(기준 안) · 제목이 '무엇을 한눈에'를 말함.

## 4. 끝 검사
tbl_fmtcheck: `OPATH OPMD: 표 8 → 9 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)`
merge_parts --check: 검사 통과 · 새 표 {f:} 없음.

## 5. 메인 몫 · 사용자 확인
- 메인: merge_parts(쓰기) · build4 · table_audit. 원고·annot 틀린 곳 없음.
- (참고) O03 JB 해설 5)의 마지막 문장 "따라서 맞는 진술"은 답 2, 4와 어긋나 보이나 JB 글이라 그대로 — 표는 답(2, 4)대로 5) ×.
- 사용자 확인: 새 표는 비교표 탭(sum 없음) — 정리표 탭에 두려면 `sum=1`.
