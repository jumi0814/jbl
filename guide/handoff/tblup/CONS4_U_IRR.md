# U_IRR — CONS4 IRR(손원준 · Current Updated Concept of Root Canal Irrigation · 26 새 강의) 표 담당 보고

읽음: 조각 work/CONS4/parts/tables_IRR.txt(표 9) · 원고 tools/cons4/lec_IRR.txt 1-599 전부 · questions.md(IRR 연결 0) · TREND_CONS4 4절(IRR) · pred_IRR.txt 25문항 · table_audit_CONS4.md(IRR: 칩 없는 기출 0 · 안 걸리는 카드 0) · 쪽 그림 p.2·8·23·31·49·50·53·54·55·56·58·60·62·67·68·70(Read).

## 1. 진단
| 물음 | IRR |
|---|---|
| 1 기출 답이 한 자리 | JB 기출 0(26 새 강의). 예상 '상'(Summary 표 p.72 · Modern 표 p.13 · 세척 목표 3 · Path 1/2 · RINSE 풀이 · gas vs vapor · boundary layer)은 기존 표 한 장씩에 모여 있음 — 충분 |
| 2 교수 꼴 | 손원준 = 서술(목록·표 그대로) + 객관식('옳은/틀린 것' — 여러 쪽 문장·칸 맞바꾸기) + 빈칸(수치·약어). 표 칸 맞바꾸기는 Summary 표 N:'변형 대비'로 됨. **수치 빈칸·수치 짝 고르기**(예상 '97% · 97.3% · 97.2%' · '#20/.04 ↔ #20/.07' 객관식)는 숫자가 실험마다 4개 표에 흩어져 있음 — 미흡 |
| 3 통합 | 장비·원리 축은 통합됨. **세척법 이름**이 실험마다 바뀜(EA · PSI · Sonic irrigation - Endoactivator / UAI · PUI · Passive Ultrasonic System / SI · NI · Syringe-needle / RS · Rinse · RINSE)인데 이를 한 줄로 꿴 표가 없음 — 여러 쪽 문장 객관식에서 약어를 읽는 데 걸림 |
| 4 헷갈리는 짝 | 97 셋은 GentleWave 표 N:에 있음 · #크기/taper 넷(#20/.07 · #20/.04 · #20/0.02 · #20/0.00) · 200 μm 둘(치근단부 직경 ↔ 평가 영역 폭) · 24 gauge(not side-vented) ↔ 30G(side-vented) · 18 · 11 · 15 mm는 나란히 없음 |
| 5 탈 대비 | 강의 전체가 26 새 쪽 · 26 강조 6쪽은 전체정리표 {e:}로 걸림 · 카드 19 모두 전체정리표에 걸림 — 충분 |

판정: **새 표 2**(덧붙임·새 행 0 — 기존 표는 손대지 않음).

## 2. 더한 것
1. `#TBL 총정리표 수치 — 같은 꼴 숫자끼리(%·#크기·길이·직경·압력·gauge·시간) 무엇의 값인지 한눈에` (sum=1 · 전체정리표 ② 바로 뒤 · 7행 × 4열) — 행 = 숫자 꼴, 열 = 원리·GentleWave(p.2-37) / RINSE 연구(p.49-71) / 섞기 쉬운 짝. 예상 수치 빈칸(50 to 65% · 0.03 atm · 15 mmHg · #20/0.02 · 200 μm)과 '옳은 것' 수치 짝(97·97.3·97.2 · #20/.07 ↔ #20/.04)을 한 장에서. (기출 id 없음 — 예상 pred_IRR '수치 빈칸'·'GentleWave 수치 옳은 것'·'유출 조건'·'만곡 모형' 문항에 맞춤)
2. `#TBL 세척법 이름 — 연구마다 바뀌는 약어(SI·NI·EA·PSI·UAI·PUI·RS)와 결과 한눈에` (비교표 · 끝 · 4행 × 4열) — 행 = Summary 표 Actuation 계열(syringe · Vibrating tip (sonic) · Endoactivator · Vibrating tip (ultrasonic) · High power ultrasonic transducer (RINSE)), 열 = 쓰인 이름·약어 / 연구마다 결과 / 섞기 쉬운 것. 기존 'RINSE 연구 모형' 표(실험 축)를 세척법 축으로 다시 꿴 것 — 여러 쪽 문장 객관식('PC model 제거율 순서' · '만곡 모형 비교 기구' · 'Novel model') 대비.

## 3. tbl_fmtcheck
```
CONS4 IRR: 표 9 → 11 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 2 · ✗ 0(바뀜 0 · 사라짐 0)
```
merge_parts --check: 검사 통과.

## 4. 근거(칸마다 — 원고 lec_IRR.txt 줄 · 쪽 그림 Read)
### 수치 총정리표
- %: 50 to 65% L21 (p.2 ✓) · 약 50~60% L23 · 97% L207 (p.19) · 97.3% · 97.2% · Pain L279-282 (p.31 ✓) · % removed hydrogel L426 (p.50 ✓) · Cleaning efficiency (%) L532 (p.68 ✓)
- #크기: #20/.07 L281 (p.31 ✓) · 18 mm, #20/.04 L419 (p.49 ✓) · #20/0.02 L481 (p.56 ✓) · Irrisafe tip, #20/0.00 L483 (p.58 ✓) · endentics 크기 L551-556 (p.70 ✓)
- 길이: 18 mm · 4×5.1×4 · 2×0.40×4 L419 (p.49 ✓) · 11 mm L481 (p.56 ✓) · 15 mm L494 (p.60 ✓) · 칩 4 mm L513 (p.62 ✓)
- 직경: ~300 μm (24 gauge) L458 (p.54 ✓) · 400 · 200 μm L481 (p.56 ✓) · 800~1000 · 300~400 μm L494 (p.60 ✓) · 200 μm 노출 영역 L514 (p.62 ✓)
- 압력: 1atm 100°C · 0.03 atm L98 · 1.013 · 0.006 bar L97 (p.8 ✓) · 기준선 L118 (p.10) · 15 mmHg(~2 kPa) L457 (p.54 ✓) · Path 1/2 L99
- gauge: 24 gauge not side-vented · ~6 m/s L458 (p.54 ✓) · NI L452 (p.53 ✓) · Safety Nozzle L466 (p.55 ✓) · SI 30-gauge L482 (p.56 ✓)
- 시간: 3 Months · 6 month L291-292 · 40 days · 7 mo L303 · 만곡 영상 L482-483 (p.56·58 ✓) · endentics 작동 시간 L551-556 (p.70 ✓) · 전복 L564 (p.71)
- '가장 김 S자형 04:00 ↔ 가장 짧음 측방 01:00' = pred_IRR endentics 문항 답 글과 같음(값 비교만)
### 세척법 이름 비교표
- syringe: SI = syringe L582 (p.72) · SI, Syringe Irrigation L425 (p.50 ✓) · NI L452-453 (p.53 ✓) · Syringe 30 Gauge (side-vented) · 유출 흔적 L466-467 (p.55 ✓) · SI ( 30-gauge side vented needle) L482 (p.56 ✓) · Syringe-needle 잔존 물질 L525 · 만곡부 오염 L484 · SI·EA 낮음 L426-427 · (b) 바닥 L536 (p.68 ✓) · Summary SI low · medium L585-586
- sonic · Endoactivator: Endo Activator · Streaming Action L50-51 (p.4) · EA, EndoActivator L425 (p.50 ✓) · PSI (Endoactivator) · 23s 15 L482 (p.56 ✓) · Sonic irrigation - Endoactivator 잔사·구멍 흐림 · 필기 L527 (p.67 ✓) · SA = Vibrating tip (sonic) L582 — 첫 열 머리 'Endoactivator'는 p.67 제목 'Sonic irrigation - Endoactivator'의 낱말(SA와 같은 장비라는 말은 쓰지 않고 '(Summary 표에는 제품 이름 없음)'으로 둠)
- ultrasonic: UAI L425 (p.50 ✓) · PUI Irrisafe L483 (p.58 ✓) · PUI L532 · L580 · Passive Ultrasonic System L235-236 (p.23 ✓) · RS 다음 L427 · PUI/UAI 아래 → 위 L436 · (a) RS > PUI > SI > Control L535 (p.68 ✓) · Summary PUI L583·586
- RINSE: 풀이 L366 (p.44) · RS, RINSE System L425 · RS L451 · Rinse L483 · endentics rinse L550 · 위 → 아래 L436 · 유출 거의 없음 L467 · 위·가운데 밝음 L484 · 구멍 뚜렷 L526 · RS만 높음 L536 · RS with/without degassing L432 · Summary L584-586 · 유출 0 아님 L469
- N: 'in vitro isthmus 모델 … 동일시하지 않도록 주의' L428 (p.50 ✓)

## 5. 메인 몫
- 원고·annot에서 틀린 곳 찾지 못함(이 강의는 annot 없음 — JB 0).
- build4·table_audit 다시(새 sum=1 표 1 · 비교표 1 늘어남 — 전체정리표 3 · 비교표 8).

## 6. 사용자 확인(취향)
- 수치 총정리표를 '정리표' 탭(sum=1)에 둠 — 비교표 탭으로 옮기길 원하면 `sum=1`만 빼면 됨.
- 세척법 이름 표는 Endoactivator·ultrasonic 행 칸이 5~6줄로 긺 — 줄일지(결과 열을 그래프 2개만으로) 취향.
