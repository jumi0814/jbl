# U_MCP — ESTH4 금속-도재 보철수복을 위한 지대치 형성(26 여인성 새 강의) · 표 담당

읽음: 조각 tables_MCP.txt(표 4) · tools/esth4/lec_MCP.txt(253줄) · questions.md(MCP 연결 0 — JB 기출 없음) · TREND_ESTH4.md 여인성 절(16·18절 — 3Q 꼴 고르기 객관식 + 빈칸 · 탈 자리 = 강의 앞부분 분류 목록) · guide/prof/여인성.md §57 · pred.txt @MCP 블록(빈칸 수치 상·중 · 옳지 않은 것 상 · 옳은 것 중 · 원칙 5 고르기 상 · plane 빈칸 · 두 경사 평행 빈칸 상) · table_audit(MCP: 칩 없는 기출 0 · 안 걸리는 카드 0) · 쪽 그림 Read 14장(p.7·9·10·12·13·23·25·28·29·30·31·32·33·34).

## 1. 진단
| 물음 | 답 |
|---|---|
| 1 기출 답이 한 자리 | JB 기출 0(26 새 강의) → 예상 답 기준: 수치 빈칸은 '단계별 삭제량·bur' 표 한 행에서 나옴 ✓ · 원칙 5·재료 4는 전체정리표 한 행 ✓ |
| 2 교수 꼴 | 여인성 = 고르기 객관식(옳지 않은 것/옳은 것) + 빈칸. 빈칸(수치) ✓. 객관식 예상 보기는 **값·bur를 다른 면 것과 맞바꿈**(설측 축면 ↔ 순면 heavy chamfer · 기능 ↔ 비기능 교두 · 설면 bur ↔ L₀ · 순면 홈 ↔ 절단) — 기존 표는 단계 → 값 방향뿐이라, 보기의 값/bur 하나를 보고 '어느 면 것인가'를 갈라 볼 칸이 N: 변형 대비 두 줄에만 있음 △ |
| 3 통합 | 수치는 표 2·3·4와 전체정리표에 흩어짐, bur는 표 2의 bur 열(셀 안에 구치/전치 섞임)과 전체정리표 여러 행 — bur별로 쓰는 자리를 한 줄로 훑을 수 없음 △ |
| 4 헷갈리는 짝 | 표 2 N:·표 3 N:에 0.7–0.8·0.8–1.0·plane 짝 있음 ✓ · 1.2–1.5 vs 1.5–2.0, 5RG(설측 축면) vs football(설면) vs L₀(인접면) 짝은 없음 △ |
| 5 탈 대비 | 강의 전체가 탈 자리 — 카드 13개 모두 전체정리표에 걸림 ✓ · 26 강조(p.11 평행 · p.12 수치 · p.17 opaque) 표에 있음 ✓ |

판정: **새 표 1**(기존은 충분히 촘촘 — 빠진 것은 '값·bur → 어느 면' 역방향 축 하나). 덧붙임·새 행 0.

더한 것: `총정리표 수치·bur — 값 하나·bur 하나가 어느 면·단계인가(#25 vs #12)`(sum=1 · 전체정리표 바로 뒤) — 행 10(수치 6: 1.2–1.5 · 0.8–1.0 · 0.7–0.8 · 1.5–2.0 · 0.3–0.5 · 6° / bur 4: 10G · 5RG · L₀ · football-shaped diamond bur) × 열 4(값·bur | 구치부 #25 | 전치부 #12 | 함정·구별) + N: 3. 맞춘 예상: pred @MCP 빈칸(수치) 2개 · 옳지 않은 것(④ 설측 축면 값 · ⑤ L₀ 6°) · 옳은 것(① 비기능 1.2–1.5 · ④ 설면 L₀ · ⑤ 순면 홈 1.5–2.0) — 보기의 값/bur 하나로 한 행에서 갈림.

## 2. tbl_fmtcheck 끝 출력
`ESTH4 MCP: 표 4 → 5 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)` · merge_parts --check: 검사 통과

## 3. 근거(새 표 칸마다 — 원고 lec_MCP.txt 줄 · 쪽 그림 Read로 슬라이드 캡션·bur 상자 확인)
- 1.2–1.5 / 0.8–1.0(#25): 원고 61줄 · p.9 캡션 'Finished depth orientation groove: functional cusp, 1.2–1.5 mm reduction, non-functional cusp, 0.8–1.0 mm reduction' · bur 상자 10G
- 0.8–1.0(#12): 원고 195줄 · p.30 'Labial reduction: 0.8–1.0 mm of heavy chamfer margin'
- 0.7–0.8(#25): 원고 87줄({e:} 그대로) · p.12 'Buccal reduction: 2-plane reduction, 0.7–0.8 mm of depth' · bur 5RG / 필기: 원고 90·91줄 · p.12 필기 상자
- 0.7–0.8(#12): 원고 158·159줄 · p.23 'Preparation of the depth orientation grooves' · '0.7–0.8 mm of depth' · bur 5RG
- 1.5–2.0: 원고 173줄 · p.25 '1.5–2.0 mm reduction by 10G or 5RG bur' · bur 상자 5RG·10G
- 0.3–0.5: 원고 208줄 · p.31 'Lingual axial reduction: 0.3–0.5 mm chamfer' · bur 5RG
- 6°: 원고 230줄 · p.34 'Proximal reduction: convergence angle of 6°'
- 10G: 원고 60·61·71줄 · p.7('Depth orientation groove: non-functional cusp, functional cusp bevel' · 10G) · p.9 · p.10('Occlusal reduction' · 10G)
- 5RG: 원고 85·158·171·185·190·206줄 · p.12 · p.23 · p.25 · p.28('Labial reduction' · 5RG) · p.29('Axial reduction' · 5RG) · p.31('Lingual axial reduction' · 5RG)
- L₀: 원고 97·229줄 · p.13 'Proximal reduction: L₀ bur' · p.33 'Proximal reduction: L₀ bur'(L₀ 상자)
- football: 원고 212·214줄 · p.32 'Lingual reduction: football-shaped diamond bur' · p.33 'Lingual reduction for occlusal clearance'
- 함정·구별 칸 글 = 기존 표 칸 글('구치 기능 교두 1.2–1.5 mm보다 큼' · '인접면 bur = 구치부와 같은 L₀' · '순면 heavy chamfer 0.8–1.0 ↔ 설면 축면 chamfer 0.3–0.5') · 원고 223줄 margin 짝 · 원고 229줄 '구치부(#25)와 같은 bur'
- p.34 Incisal bevel bur 라벨 없음(쪽 그림 — 원고 232줄과 같음)

## 4. 메인 몫
- 원고·annot 틀린 곳: 없음(새 표 칸 전부 쪽 그림과 맞음).
- 빌드 뒤 table_audit(메인).

## 5. 사용자 확인
- 새 표는 기존 '단계별 삭제량·bur' 표를 거꾸로 본 표(값·bur → 면) — 둘 다 두면 겹침이 있음(목적). 하나로 충분하다고 보면 이 표를 비교표 자리(sum 없이)로 옮길 수 있음.
