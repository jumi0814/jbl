# FR PTO — RAD 임상영상치의학 · 치아 주위 방사선불투과성 병소 (검수 담당 · 독립)

tbl_fmtcheck(검수 뒤): `RAD PTO: 표 8 → 8 · 줄바꿈만 18칸 · 덧붙임 8칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)`

## 1. DIFF 대조(✗·덧붙임·새 행·새 표 전부)
- ✗ 0 · 새 행 0 · 새 표 0.
- 덧붙임 7칸(F) 전부 기준본과 한 줄씩 diff로 대조 — 모두 `{n:A · B}` → `{n:A} / {n:B}`(표시 닫고 다시 엶)뿐, 낱말·순서 불변 → **통과 7 · 고침 0 · 뺌 0**.
- 칩 연도(K10 22 땡시 · K13 21 땡시 · K14 21 땡시) = questions.md 머리줄 '출제' 그대로.

## 2. 조각 전체 읽기(8표 전 행)
- **더 나눔 1칸**: 정리표 ① Sclerosing osteitis '소견' — `{n:secondary caries · mesial root 끝 PA lesion · 염증 주위로 {r:sclerotic change}}(p.16)`(74자 · 사실 3) → `{n:secondary caries} / {n:mesial root 끝 PA lesion} / {n:염증 주위로 {r:sclerotic change}}(p.16)`. 같은 열 다른 행(cemental tear·osteosclerosis·cementoblastoma)이 사실마다 한 줄이고, 비교표 '치근 주위 불투과상 5가지' 사진 소견 행도 같은 글을 이미 세 줄로 나눴음 → 꼴 맞춤. 흐름(caries → PA lesion → sclerotic change)은 '판별 단서·짝' 칸에 그대로 있음. (덧붙임 1칸 늘어난 것 = 이 칸 — 표시 닫고 다시 엶뿐)
- **되돌림 1칸**: 정리표 ① Cementoblastoma '처치·의미·확인' — `{n:36번} / {n:…}` → 기준본 그대로 `{n:36번} · {n:치근이 흡수되었다고 생각해도 됨}`(낱말 하나 줄 방지 — 지시문 1절).
- 그 밖: 짝·흐름 갈림 0 · 괄호 안 끊김 0 · 표시 짝 깨짐 0 · 70자 넘고 사실 3개 이상 남은 칸 0(남은 긴 칸 = ①②③ 목록 · 쪽 나열 · 같은 종류 낱말 나열(겹침 3) · 25 필기 한 따옴표 인용 — 나누지 않는 것).
- 참고(그대로 둠): 상악동 표 '무엇' 칸 `{n:이것도 sinus floor에 exostoses} / {n:bone 자체가 큰}(p.44)` — 쪽이 다른 두 필기라 줄 나눔 유지.

## 3. 빠짐 한 번 더
- table_audit_RAD.md PTO: 칩 없는 기출 0 · 안 걸리는 카드 0. questions.md 강의별 연결 PTO 9문항(K03·K08·K09·K10·K13·K14·K15·K19·K24) 모두 표에 칩 있음.

## 4. 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts RAD --check 통과 · tfig --check 표 칸 그림 86 ✗ 0 · 표마다 R: 칸 수 = H: 칸 수 · 중괄호 짝 맞음 · `{jb:` 줄 19 → 19(나온 수 35 → 35).

## 남은 것 · 메인 몫 · 사용자 확인
- 없음.
