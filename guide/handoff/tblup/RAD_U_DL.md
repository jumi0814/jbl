# U_DL — RAD Deep Learning in Dentistry(이원진) 표 보강 보고 (12-10 표 담당)

맡은 조각 `work/RAD/parts/tables_DL.txt` · 기준본 `work/RAD/tblfmt/before/tables_DL.txt`(읽기만).
읽은 것: 조각 14표 전부 · 원고 `tools/rad/lec_DL.txt` 80-850(+머리 1-13) · questions.md L01·L02 전부 · TREND_RAD 6-8 DL·이원진 줄 · pred.txt @DL 37블록 · table_audit(DL — 칩 없는 기출 0 · 안 걸리는 카드 0).
※ 과목 메모의 '조규동·이삼선·허민석 꼴'은 이 강의와 무관 — DL 출제 교수 = 이원진(subject.py YEAR_PROF 2024·2025).

## 1. 진단(다섯 물음)
| 물음 | 진단 |
|---|---|
| 1 기출 답이 한 자리 | L02(25 빈칸 skip connections · vanishing gradient) = U-Net 표 한 행에 모임 · L01(24 A pooling · B skip connection) = 답 문장이 CNN 구성(pooling) · U-Net 표(YOLOv3·MAFNet 행) · 전체정리표 ①②③에 **흩어짐** — 'A(문제) → B(해결)' 짝이 한 줄로 안 보임 |
| 2 교수 꼴 | 이원진 = 긴 지문 A·B 칸(문제 → 해결) · 슬라이드 빨간 글 문장 빈칸(25 탈 2/2). 빈칸 꼴은 기존 표의 {r:} 문장으로 충분 · **A·B 짝 꼴에 맞는 '문제 ↔ 해결' 축 표가 없음** (annot L01 '변형 대비'가 Focal loss · Multi-scale prediction · ASPP · 47.5% 짝을 이미 꼽음) |
| 3 통합 | 역사·CNN·과제·지표·탐지 모델·논문 표 14개로 주제별로는 충분. 다만 '부품이 하는 일 문장(To …)'이 6쪽(p.31·37·45·47·49·68)에 흩어짐 |
| 4 헷갈리는 짝 | 충분(ML vs DL · semantic vs instance · IoU vs DSC · 2D/2.5D/3D · R-CNN 계열) · 다만 skip connection이 '두 문제'를 맡는다는 점은 함정 칸에만 |
| 5 탈 대비 | 26 새 쪽(p.22 stride · p.33 · p.63 · p.68) 모두 기존 표에 걸림 — 충분 |

**판정: 새 표 1** (기존 표·행·칸 손대지 않음 · 덧붙임 0).

## 2. 더한 것(전체정리표 ③ 바로 뒤 · sum=1)
**총정리표 문제 → 해결 — 'A 때문에 생긴 문제를 B로' 짝(24 A·B 지문 꼴) · 부품이 하는 일 문장 한눈에** — 12행 × 5열(문제(A) · 해결(B) · 슬라이드 문장(빈칸 자리) · 어디 · ★) + N 2줄.
- 행: pooling 공간 정보 손실 → skip connection({jb:L01}) · vanishing gradient → skip connections in U-Net({jb:L02}) · class imbalance → IoU·DSC(95% ↔ 47.5%) · foreground-background imbalance → Focal loss / {u:Global-to-local loss} · small lesions → Multi-scale prediction · receptive field → ASPP · training stability → deep supervision · morphological variation · metal artifacts → Attention · CBCT low contrast · canal continuity → convLSTM · MPL · 2D volumetric context ↔ 3D computational resources → 2.5D · R-CNN 속도 → YOLO → SSD · {u:superimposition · binary classifications → M3CNet 5-class}.
- 맞춘 기출: L01(직전 2년 24 · A·B 꼴 — 문제 칸 = A, 해결 칸 = B로 다른 짝 변형 대비) · L02(25 · 문장 칸 빨간 글 빈칸). pred @DL 상 블록(#184·187·190·193 · 265·268 '부품 ↔ 하는 일')의 답이 이 표 한 장에서 나옴.

## 3. tbl_fmtcheck 끝 출력
```
RAD DL: 표 14 → 15 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)
```
`merge_parts.py RAD --check` → 검사 통과.

## 4. 근거(행마다 — 원고 줄 · 쪽 그림 Read 확인)
- pooling → skip connection: lec 504·559(p.47·49 Read) · Pooling 문장 lec 232(p.20) · Crop and Copy lec 339(p.31 Read) · L01 답 = questions.md L01.
- vanishing gradient: lec 336-338(p.31 Read) · p.33 문장 lec 356(p.33 Read · {u:} 그대로) · Gradient Vanishing/Exploding lec 141(p.14) · 함정 {n:} lec 343 · L02 답 = questions.md L02.
- class imbalance: lec 413·424(p.38·39 Read) · {n:IoU·DSC 모두 TN을 뺌} lec 425.
- Focal loss: lec 398(p.37 Read) · Global-to-local loss lec 808({u:} — p.68 Read).
- Multi-scale prediction: lec 560·551(p.47 Read).
- ASPP · deep supervision · Attention · metal artifacts: lec 504-508(p.49 Read).
- Canal-Net: lec 482·486·487(p.45 Read).
- 2D/2.5D/3D: lec 802·807({u:} — p.68 Read) · lec 614·616(p.54 Read).
- R-CNN 속도: {n:} lec 393(p.36 Read 필기) · SSD lec 397(p.37 Read).
- M3CNet: lec 715-717·722({u:} — p.63 Read).
- 머리 칸 이름은 슬라이드 낱말(영문) 또는 필기 낱말 그대로(예: '기울기 소실' = lec 343 필기 · 'pixel accuracy에 속음' = 기존 성능 지표 표의 '속음').

## 5. 메인 몫
- 원고·annot에서 틀린 곳: 찾지 못함.
- build4 뒤 table_audit 다시(새 표의 {jb:} 칩 L01·L02 — 기존 id).
- 과목 메모의 교수 이름(조규동·이삼선·허민석)은 DL에 해당 없음 — 다른 RAD 강의 지시를 그대로 쓴 듯(확인만).

## 6. 사용자 확인(취향)
- 12행 중 논문 응용 행(Canal-Net · M3CNet · 2.5D)은 경향상 '하~중' — 기초 부품 8행만 남기고 응용 4행은 빼는 편이 더 한눈일지.
