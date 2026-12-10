# U_PIG — OPATH PIG Pigmented lesions(윤혜정 · 25 임시본 251128 · 26 자료 없음) 표 담당 보고(12-10)

읽음: 조각 tables_PIG.txt(표 8 — 기준본과 같음 확인) · tools/opath/lec_PIG.txt(370줄) · questions.md P01~P07·M03 · TREND_OPATH 6-12·5절 · pred.txt @PIG 블록 전부(상 = 증례 빈칸 · ABCDE · Blue/purple/red 갈래 · 치은·입천장 부위 · black/gray/brown 갈래) · table_audit_OPATH PIG(칩 없는 기출 0 · 안 걸리는 카드 0) · 쪽 그림 p.4·6·8·10·12·13·15·16·18·23 Read.

## 1. 진단
| 물음 | 답 |
|---|---|
| 1 기출 답이 한 자리 | 예 — P01(25·24) = Amalgam vs Graphite 표 · P06(25) = 색 지도 약물 3행 + ①표 discoloration 행 · P07(25) = 혈액·혈관 표 세 열 · P02(22) = ②표 Intrinsic 행(8개 한 칸) · P03(22) = 색 지도 · P05 = ①표 ABCDE 행. P04(22 혀)만 '혀' 근거가 혈액·혈관 표 '누구·어디' 행 + 색 지도 N: 줄에 흩어짐 |
| 2 교수 꼴(개수 붙은 나열 · 증례 빈칸 · 단답) | 나열 칸·빈칸 수치 맞음. pred 상 '치은·입천장 부위' 꼴(부위 → 병소)은 표가 아니라 색 지도 N: 줄 한 줄뿐 |
| 3 통합 | 색 축(색 지도)·갈래 축(①② 정리표)은 통합됨. **부위 축**(혀·치은·입천장·구개부·palate)은 카드 5곳 필기에 흩어짐 — 강의 `!` 공부 전략 ②가 '색깔별·부위별 병소를 3~4개씩'이라 함 |
| 4 헷갈리는 짝 | 출혈 vs varix vs 혈관 기형 · Amalgam vs Graphite · Diffuse 3 / Localized 5 · melanoma 3단계 — 나란함. 치은 세 자리(attached ↔ marginal ↔ 전방부 순측)·입천장 ↔ 구개부 ↔ palate는 나란하지 않음 |
| 5 탈 대비 | 기출 0 카드(Racial · Diffuse 기전 · nevus 3 type · melanoma 단계)가 모두 표 행에 걸림 |

판정: **새 표 1(비교표)** — 기존 8표는 충분(손대지 않음). 22 '혀' 문항(P04)·pred 상 '치은·입천장' 꼴·`!` 공부 전략 ②의 '부위별'에 맞춰 부위 축 하나만 더함.

## 2. 더한 것
- 새 표(비교표 · 파일 끝): **부위 지도 — 부위(필기·슬라이드) → 병소 · 색** · 12행 × 5열(부위 · 병소 · 색·단서(자료 글) · 쪽 · 기출) · 맞춘 기출 P04(22 혀) · P03 · P06 · P07 · P01 · P02 · P05 + pred 상 '치은·입천장'.
- 한눈에: 부위를 말하면 병소(혀 = 출혈·varix·혈관 기형 · 치은 = Racial/heavy metal/Minocycline/Smoker’s · 입천장 = Hydroxychloroquine · 구개부 = Imatinib · palate = melanoma)가, 병소를 말하면 부위가 바로 나옴.

### 칸 근거(낱말은 원고 줄·쪽 그림 글 그대로)
| 행 | 근거 |
|---|---|
| attached gingiva · 상악 labial side · 정상 소견 | lec 57·59·61·62 · p.4 Read(슬라이드 + 필기) |
| 혀 (사진) — submucosal hemorrhagic lesion | lec 103(왼쪽 아래 사진 — 라벨 없음) · lec 110 · p.6 Read |
| 혀의 측방 — varix | lec 123·125·124 · p.8 Read(필기) |
| 입술, 특히 혀 — vascular malformation | lec 139·143·144 · p.10 Read(필기) |
| marginal gingiva — Heavy metal | lec 166·167 · p.12 Read |
| 치은 / 입천장 / 구개부 — 약물 3 | lec 170~172·182 · p.13 Read(필기) |
| 착색 부위 주변 원인 물질 — amalgam tattoo or graphite | lec 191·196 · p.13 Read(아래 필기 상자) |
| 전방부 순측 치은 — Smoker’s melanosis | lec 210 · p.16 Read(필기) · Diffuse — Smoking = p.15 |
| 염증 부위 인근 · OLP — post-inflammatory | lec 228 · p.18 Read |
| palate — mucosal lentiginous melanoma | lec 312·324 · p.23 Read(필기) |
| 기출 칩 | questions.md 머리줄(P01 25·24 · P02·P03·P04 22 · P05 21·18·17 · P06·P07 25) · 색 지도 같은 병소 행의 칩과 같음 |

## 3. tbl_fmtcheck 끝 출력
OPATH PIG: 표 8 → 9 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)
merge_parts --check: 검사 통과 · 새 표에 {f:} 새 좌표 없음(tfig 불필요)

## 4. 메인 몫 · 사용자 확인
- 메인 몫: 원고·annot 틀린 곳 없음. merge_parts(쓰기)·build4·table_audit 다시. 26 PIG 자료가 오면 이 표도 26 기준으로 다시(RULES 14).
- 사용자 확인: 새 표는 비교표 탭(sum 없음) — 색 지도 바로 뒤에 두고 싶으면 블록 자리만 옮기면 됨.
