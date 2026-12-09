# F_GCL — OPATH 표 손질(줄바꿈 + 가벼운 내용 검토) · 12-09

## GCL (Giant cell lesion — 홍성두 · 25 자료 임시본)
OPATH GCL: 표 5 → 5 · 줄바꿈만 44칸 · 덧붙임 1칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
(덧붙임 1칸 = 정리표 Reed–Sternberg '외울' 칸 `{n:A · B}` → `{n:A} / {n:B}` 표시 닫고 다시 열기(낱말 불변) · N: 줄 2곳 바로잡음은 아래)

### 열마다 정한 기준
- 정리표 '핵심(슬라이드)': 정의 문장 / 다른 사실(핵 배열·원인·부위·방사선)을 줄마다(Foreign-body · Temporal arteritis · Langhans 4줄 · Cat-scratch · Warthin-Finkeldey/Koplik · Cementoblastoma · CGCG · Cherubism 3줄 · ABC) · 목록 칸(형태 분류 ①~⑤ · Touton · Osteoclast형 5 · Brown)은 그대로.
- '외울 목록·수치': 나이 / 부위 / 증상·재발처럼 다른 종류 수치끼리만 나눔(Cementoblastoma · CGCG · Cherubism · ABC · Temporal arteritis) · 같은 종류 목록(Langhans 질환 · HSV 소견 · 크기별 기전 `라벨: 값`)은 한 줄.
- '함정·구별': 조직 소견 / 치료처럼 다른 사실이면 한 줄씩(Langhans · Cementoblastoma · CGCG · Cherubism · ABC) · 짝(A ↔ B)은 한 줄.
- '★ 시험': 칩만 있는 짧은 칸 — 그대로.
- 비교표 '거대세포 종류': 필기 풀이 열 = 사실마다 한 줄(전 행) · 핵 배열 Touton 2줄 · Giant cell fibroma 대표 질환 2줄 · 짧은 열(무엇이 융합 · 기출)은 그대로.
- 비교표 'Osteoclast형 5병소': 정체 = 정의 / 원인·필기 · 임상·방사선 = 임상 / 방사선(기존 ` / ` 꼴에 맞춤) · 조직 = 세포 / 출혈·색소 / 골 형성 · 치료·예후 = 치료 / 재발·예후. 나이·부위 열은 이미 ` / `로 나뉘어 그대로.
- 'matching 한눈표'·'Foreign-body 크기별 기전' 표: 짧은 칸뿐 — 그대로. 첫 칸·N: 줄은 손대지 않음(아래 바로잡음 2곳만).

### 덧붙인 것(근거)
- 없음(새 행·새 표·새 칸 글 0). table_audit: 칩 없는 기출 0 · 안 걸리는 카드 0 — 원고 카드 14개의 기출 답 뼈대·수치·함정(Fat 함정 · Langhans/Langerhans · Rubeola/Rubella · CGCG↔ABC 부위·재발 짝 · 방사선 치료 금기)이 이미 표에 다 있어 더하지 않음.

### 바로잡은 틀린 칸(N: 줄 — tbl_fmtcheck는 N: 덧붙임으로 셈, ✗ 0)
1. 정리표 N: 출처 줄 — `{jb:G01} 22·21·19·18·17` → `{jb:G01} 25·22·21·19·18·17` (questions.md G01 머리줄 '출제 25,22,21,19,18,17' · 26판 JB '[22,25]' — 12-08 26판 반영 뒤 25가 빠져 있었음 · 원고 lec_GCL.txt 51줄 E:도 25 포함)
2. matching 한눈표 N: — `JB 앞면(25판 2022 칸)` → `JB 앞면(26판 2025 칸 · 25판 2022 칸도 같음)` (questions.md G01: 앞면 출처 '2025-4Q · Pf.홍성두 - 올해 수업은 안하심 2번' 답 2)·8) 'Langerhans giant cell' · '이전 출제 꼴 · JB 25판 · 2022-4Q … 답은 위 JB 답안과 같음' · 26판 과거 통합 칸 답은 'Langhans giant cell')

### 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts --check 통과 · R: 칸 수 = H: 칸 수(5표 전부) · tfig --check 표 칸 그림 77 ✗0 · `{jb:` 59 → 59(줄지 않음) · `{` `}` 짝 238 = 238.

### 메인 몫·사용자 확인
- 메인 몫: 원고 lec_GCL.txt 7줄 '출제 경향'의 "matching이 22·21·19·18·17년 5회"는 같은 줄 끝에서 25를 더해 '6회째'라 말함 — 앞 문구만 보면 5회로 읽힘(원고라 고치지 않음 · 필요하면 메인이 정리). 4Q 규칙: 26 자료 없음(26판 '올해 수업은 안하심') — 25 임시본 그대로.
- 사용자 확인: 정리표 Langhans '외울' 칸의 질환 목록(슬라이드 4줄)은 같은 종류 목록이라 한 줄로 둠 — 화면에서 길면 슬라이드 4줄대로 나눌 수 있음.
