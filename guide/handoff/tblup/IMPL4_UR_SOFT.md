# UR_SOFT — IMPL4 SOFT(조영단) 표 보강 독립 검수

읽음: 조각 tables_SOFT.txt 전부 · 기준본 diff(before ↔ 지금) · DIFF_SOFT.md · U_SOFT.md · 원고 lec_SOFT.txt 1-383 · questions.md S01·S02 · pred.txt SOFT 블록(379·385·391·397) · guide/prof/조영단.md(§ '짝 쪽 주어 바꾸기') · 쪽 그림 Read p.6·15·24·25·34·44·46·52.

## 1. 대조(새로 더한 것 전부 — 낱말 단위)
대조 20(새 표 행 17 · N 줄 2 · 덧붙임 1): **통과 17 · 고침 3 · 뺌 0**

| 자리 | 판정 | 근거 |
|---|---|---|
| ② KG vs VD ★ 덧붙임 '답 ① … ④' | 통과 | 원고 L206 M: 글 그대로 = JB 24판 답(questions S01 '📜 이전 답' 24판 글자 · 번호만 ①~④). 최신 판 'Resis Recssion'은 카드 E: L199·함정 줄에 있음 |
| 술식 축 ARP · ARA · extension 1) · 2) | 통과 | L34·37-38·44·48·55·57·92·108·114·127·131·134·141·145 · p.6(Case 1 = membrane) |
| FGG + Vestibuloplasty · APF · FGG · Periosteal fenestration · PBM | 통과 | L154-155(p.25 확인)·202-203·212-213·217-219·245-253·263/278·277·286(p.44 확인 — 하악 전치 퇴축)·290(p.46) · PBM '술식 = FGG · sCTG · Collagen matrix(p.44-52)' = 기존 '쓰는 술식' 칸 |
| sCTG 짝 칸 | **고침** | '↔ FGG(두께↑ · 색·질감 어긋남)' = 바꿔 쓰기(↑) → 원고 L282 글 '↔ FGG(두께가 크게 늘지만 색·질감이 어긋남)' |
| Collagen matrix 행 | **고침** | ① 이름 '(Palate Free)' 뺌 — p.46 Palate Free는 로고·'biomaterial 이용' 필기로, collagen matrix와 같다고 쓴 자료 글 없음(재료 칸 'Put Palate Free → Happy!'는 둠) ② 'Part 1 ARP 덮개 · Case 1 open healing'은 틀림 — Part 1의 Case 1은 ARP **membrane**(p.6), collagen matrix + open healing은 Part 2 Case 1(p.33-37 For stable GBR & enough K.G. · L231-232 · p.34 확인) → 'Part 1 ARP 덮개(Case 2) / Part 2 Case 1 For stable GBR & enough K.G.(open healing) · PBM' |
| 술식 축 N ① | 통과 | 표 안 낱말 |
| 술식 축 N ② | **고침** | 화면 글에 파일 경로 'guide/prof/조영단 §3'이 들어 있었음 → 뺌(뜻 '짝 쪽 주어 바꾸기'는 prof 글 그대로 둠) |
| 결론 문장 표 6행 | 통과 | SS ① L82(p.15 확인) · ② L141(p.24 확인 — 쉼표까지) · ③ L251 · ④ L312(p.52 확인 — 두 문장 ` / `) · Take home L376-378 · 26 강조 L113 · 근거·짝 칸 L57·79-80·142·144·245-248·272·290-291·309-310 |

연도·칩: 새 칩 없음 — S01(23·20)·S02(23)·S04(25)는 기존 칩 글 그대로(questions 출제 줄과 같음).

## 2. 쓸모(새 표마다 한 줄)
- **총정리표 술식 축(11행 × 6열)**: 예상 SOFT 385·379(객관식 '옳은 것' — 전치부 ↔ 구치부 · KG height ↔ Thickness/Volume 주어 바꾸기)와 S01(KG·전정 깊이 축) 보기에서 '이 술식은 어디에·무엇을 늘리나'를 한 행에서 바로 판정. 11행·6열 = 기준 안.
- **총정리표 결론 문장(6행 × 5열)**: 예상 SOFT 391(pr=상 — Short Summary 4장 '옳은 것을 모두', 오답 = 쉽게 ↔ 어렵게 · 두꺼운 ↔ 얇은)의 보기 네 개를 한 장에서 글 그대로 맞춰 봄. 기존 표 6곳에 흩어진 문장을 모은 것이라 축이 다름(베낌 아님).

## 3. 다섯 물음 다시(독립)
1 기출 답 한 자리: S01 답 4 덧붙임으로 해결 · S02·S03·S04 한 자리 ✓ / 2 교수 꼴: 짝·결론 문장 표로 객관식 대비 ✓ / 3 통합: 술식 축 표로 ✓(collagen matrix 세 곳이 한 행) / 4 짝 ✓ / 5 탈: table_audit 0 · Part 3 수치 기존 표 ✓ → **더할 것 없음**.

## 4. 읽기
같은 열 같은 꼴 ✓ · 표 제목이 축·무엇을 한눈에 말함 ✓ · 11행·6열 / 6행·5열(기준 안) ✓.

## 5. 검사
- `tbl_fmtcheck.py IMPL4 SOFT` 끝 출력: `IMPL4 SOFT: 표 10 → 12 · 줄바꿈만 0칸 · 덧붙임 1칸 · 새 행 0 · 새 표 2 · ✗ 0(바뀜 0 · 사라짐 0)`
- `merge_parts.py IMPL4 --check`: 검사 통과

## 6. 메인 몫 · 사용자 확인
- 메인: merge_parts → build4 → table_audit(새 두 표가 전체정리표 ② 뒤 · `{e:{n:}}` 겹침 렌더).
- 원고·annot 틀린 곳: 못 찾음.
- 사용자 확인: ★ 덧붙임의 S01 답은 24판 글자(Resist recession · Self-cleansing) — 최신 판 글자(Resis Recssion · self-cleansing)로 둘지 · 술식 축 11행을 Part 1 / Part 2로 나눌지.
