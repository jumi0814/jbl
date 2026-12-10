# GR_PROG — IMPL4 임플란트의 보철적 예후(박지만 26) 검수(독립)

맡은 파일 = work/IMPL4/parts/tables_PROG.txt · 기준본 work/IMPL4/tblfig/before/tables_PROG.txt · 표 담당 보고 G_PROG.md

## 1. 그림 — 7장 다 봄(자른 미리보기 Read)
| 쪽 | 자리 | 판정 |
|---|---|---|
| p.31 INSERTION TORQUE VS. HEALING | 골유착 표 Insertion torque 그래프 칸 | 통과 — 곡선 꼴이 곧 답(2주차 떨어짐) · 잘림 없음 |
| p.46 Cylinder vs Screw 그래프 | 골 소실 표 디자인 — 그래프 | **고침** — 왼쪽 위 축 글자 'mm'가 잘려 있었음 → 좌표 `26.3,29.5,88,88.5` → `33,28,88,88.5`(쪽 왼쪽 빈 바탕도 덜어냄 · 위에 방사선 띠 가는 줄만 남음) |
| p.47 microthread ST·TB | 골 소실 표 Effect of microthread | 통과 — ST/TB 생김새 + 그래프 판독 값의 근거 |
| p.83 Astra family 파절 기전 | 총정리표 ③ Abutment fracture | 통과 — 필기 메모 상자 포함(자료 필기) |
| p.84 연결 부위 a·b | 총정리표 ③ Abutment fracture 예방법 칸 | 통과 — b·a·c 표시 보임 · (a)(b) 글과 짝 |
| p.107 O ring | 보철물 합병증 O ring | 통과 — 작지만(쪽 폭 32%) 18% 기준 위 · 장치 생김새 |
| p.108 Hader bar | 보철물 합병증 Hader bar | 통과 |

**더함 1**: p.64 '고정체 실패 및 파절 예방 — 1. 양호한 Biomechanic 환경' 도식(하중 화살표 · 1치 : 1 implant · 수직 식립) + 26 필기 '항상 2.5mm 유격을 지켜야 한다는 점을 강조하심'(@UPD 26 강조 3곳 가운데 그림이 있는 유일한 쪽 — p.52는 증례 PA · p.139는 글 슬라이드) → 합병증 6가지 표 ⑤ Mechanical complications 예방 칸 끝 `{f:PROG:64@31.5,42.5,84.5,90.5=양호한 Biomechanic 환경}`(설명 = 슬라이드 글 그대로) · 미리보기 Read로 필기 상자 잘림 없음 확인(첫 자름은 오른쪽 필기 상자가 잘려 넓힘).
뺌 0 — 7장 모두 '그래프 꼴·도식·장치 생김새'로 그림이 곧 이해. 기출 그림 문항은 questions.md R01~R05에 없음(G 판정 맞음).

## 2. 틀 바꾼 표 — 0(대조할 것 없음)

## 3. 손대지 않은 표 물음 여섯 — 스스로 훑음
13표 모두 행 = 대상·열 = 기준 · 열 ≤ 6 · 같은 열 같은 꼴. 골유착 표의 같은 행 머리 되풀이(Fixture Failure ×2 · Success Rate ×4)는 묶음 표시라 둠 · 보철물 합병증 PFG 행 '—'는 자료에 값 없는 칸. 고칠 것 없음.

## 4. 끝 검사
- tbl_keepcheck: `IMPL4 PROG: 표 13 → 13 · 그대로 8 · 손질(틀 그대로) 5 · 틀 바뀜 0 · 새 표 0 · 새 그림 8 · 쪼개짐 0 · 옮김 0 · ✗ 0`
- `tfig --check`: 표 칸 그림 8 · ✗ 0 · `merge_parts IMPL4 --check` 통과 · `{jb:` 줄 수 60 = 기준본 60(G 보고의 93은 셈법 차이 — 같은 셈으로 줄지 않음)

## 요약
그림 8장(7장 검수: 통과 6 · 고침 1 · 뺌 0 · 더함 1) · 틀 바꾼 표 0.
메인 몫: 없음(G가 적은 keepcheck `/ {jb:…} 낱말` 가짜 ✗ 버릇은 그대로 남김).
사용자 확인: p.64 도식(26 강조 2.5mm 유격 필기)을 합병증 6가지 표에 더함 — 과하면 뺄 수 있음.
