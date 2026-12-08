# TB_DL — RAD 강의 DL(Deep Learning in Dentistry) 표 담당(T)

## 시작 상태(12-08)
- 조각 `work/RAD/parts/tables_DL.txt` · 사본 `work/RAD/tbl/before_DL.txt`
- 표 8개(정리표 1 `sum=1` · 비교표 7) · R: 행 73
- `{jb:}` 토큰 10개 — 고유 id 2개: L01(9곳) · L02(1곳) · 이 강의 기출 = L01(24) · L02(25)
- 유형 = 지시문 1절 ③(AI 강의 — 항목 × 값 표 · 글은 그대로 두고 사진·도식만 더함)

## 읽음: 쪽 71/71(DLi 1~71 전부 Read — 영상·도식 쪽 전부)
쪽 번호는 파일 번호(`DLi/<n>.jpg` = `{f:DL:n}`) — 슬라이드 아래 번호와 다름(예 파일 54 = 슬라이드 63).

### 사진 쪽 표(어느 쪽에 무엇이 있나)
| 쪽 | 그림 | 표에 씀 |
|---|---|---|
| 1·43·58·71 | 표지·섹션 표지(장식) | — |
| 2 | 노벨상 2024 인물 사진 | —(인물 사진 — 시험 재료 아님) |
| 3 | Gartner Hype Cycle 2019·2020 | — |
| 4 | AI ⊃ ML ⊃ DL ⊃ Generative AI 상자 도식 | 정리표 |
| 5·6 | Mapping Y(X) · feature space 도식 | —(글로 충분) |
| 7 | Feature Engineering 흐름 도식 | ML vs DL 새 표 |
| 8 | ML vs DL 흐름 도식 · AlphaGo · 데이터 곡선 | 정리표 · ML vs DL 새 표(곡선은 필기 상자가 겹쳐 뺌) |
| 9 | 생물 뉴런 · 인공 뉴런 도식 | 정리표 |
| 10 | McCulloch-Pitts neuron · Hebbian · Mark I Perceptron · and/or/xor | 정리표 · 역사표 |
| 11 | 고양이 시각피질 실험 · Neocognitron | 역사표 |
| 12 | 인기 곡선(1. Winter) | 역사표 |
| 13 | MLP · backpropagation · gradient descent | 정리표 · 역사표 |
| 14 | LeNet · gradient vanishing 곡면 | 정리표 · 역사표 |
| 15 | AlexNet 도식 · pooling · dropout · ReLU · ImageNet | 역사표 |
| 16 | ImageNet Challenge Winners 막대 | 정리표 |
| 17·18 | 인기 곡선(Revolution) · 연표 | —(12쪽·N: 연표 글과 같음) |
| 19 | Neural Networks 2019 차트 | —(장식에 가까움) |
| 20 | CNN 전체 · convolution · pooling · dropout · sigmoid/tanh/ReLU | 정리표 · CNN표 |
| 21 | 경계 필터 2(얼굴) | CNN표 |
| 22 | Element-wise product → Sum up · stride | CNN표 |
| 23 | Dropout 앙상블 도식 | CNN표 |
| 24 | distributed representation · layer · saddle point | 정리표 |
| 25~28 | 뇌 시냅스·미세아교·gut-brain 그림 | —(글 행만 — 시험 재료 그림 아님) |
| 29 | 글만 | — |
| 30 | 치아 영상 + segmentation map | 정리표 · 영상과제표 |
| 31 | U-Net(Crop and Copy) · 피라미드 뉴런 | 정리표 |
| 32 | 대뇌피질 그림 | — |
| 33 | without / with skip connections 손실 곡면 | U-Net표 |
| 34 | U-Net (2015) · Dense-Unet · EfficientNet·NAS | U-Net표 |
| 35 | Classification · Localization · Detection · Instance 고양이 | 정리표 · 영상과제표 |
| 36 | R-CNN · Fast · Faster · Mask R-CNN 도식 | 탐지표 |
| 37 | SSD · RetinaNet(Focal loss) · EfficientDet | 탐지표 |
| 38 | 배 영상 95% class imbalance | 지표표 |
| 39 | IoU 도식 · DSC 원 도식 | 정리표 · 지표표 |
| 40 | Detection TP/FP 상자 · PR curve | 지표표 |
| 41 | ROC · confusion matrix(2×2 · 다중) | 지표표 |
| 42 | 파노라마 · CBCT 장비·영상 | 정리표 |
| 44 | AI 로봇 그림 | — |
| 45 | Canal-Net 도식 · Mandibular Canal in CBCT | 논문표 |
| 46 | 하악관 3D 재구성 비교 | 정리표 |
| 47 | YOLOv3 파노라마 framework | 정리표 · U-Net표 |
| 48 | YOLOv3 파노라마 결과 | 논문표 |
| 49 | MAFNet 도식 · 두개골 | U-Net표 |
| 50 | MAFNet CT 결과 | 논문표 |
| 51 | 후상치조동맥 3D 재구성 | 논문표 |
| 52 | CAC 파노라마 · CT | 논문표 |
| 53 | CACSNet 결과(ROC·분할) | —(52쪽으로 충분) |
| 54 | 상악동 CBCT · 2D/2.5D/3D 도식 | 정리표 · 논문표 · 2D/2.5D/3D 새 표 |
| 55 | 상악동 결과 표·영상 | —(글 행에 수치) |
| 56 | 하악관 CBCT · 2D/2.5D/3D 도식(작음) | 논문표 |
| 57 | 부비동 CT · 결과 | 논문표 |
| 59 | 치주 파노라마 hybrid framework | 정리표 |
| 60 | 치주 파노라마 detection 결과 | 논문표 |
| 61 | M3–MC 도식(MC and M3 in CBCT 작음) | —(62쪽으로) |
| 62 | M3·MC 3D 분할 결과 | 논문표 |
| 63 | M3CNet Type 1~5 | 정리표 · 논문표 |
| 64 | SinusC-Net · landmark heatmaps | 정리표 |
| 65 | SinusC-Net landmark predictions(CBCT) | 논문표 |
| 66 | NHP-Net 흐름 | — |
| 67 | NHP 3D skull 오차 | 논문표 |
| 68 | 2.5D multi-view network(3D ceph) | 논문표 · 2D/2.5D/3D 새 표 |
| 69 | ForensicNet 도식 | — |
| 70 | 파노라마 Grad-CAM | 정리표 · 논문표 |

## 표 설계(지시문 1절 ③ — AI 강의: 글은 그대로 · 사진·도식만 더함 · 같은 종류 견주는 것은 비교표)
| 표 | 꼴 | 바뀐 것 | 사진 |
|---|---|---|---|
| 전체정리표(sum=1) | 항목 17행 × 5열 | 그대로 + 끝 열 `그림` | 21 |
| **새** 머신러닝 vs 딥러닝 — 갈리는 점 | 갈리는 점 5행 × ML │ DL | 새 비교표(p.5~8 — 정리표 '머신러닝 vs 딥러닝' 행 글과 p.7·8 필기) · 정리표 바로 뒤 | 3 |
| 인공신경망의 역사 | 해 12행 | 그대로 + `그림` 열 | 8 |
| CNN 구성 요소 | 6행 | 그대로 + `그림` 열 | 7 |
| 영상 과제 | 4행 | 그대로 + `그림` 열 | 4 |
| 탐지 네트워크 | 7행 | 그대로 + `그림` 열 | 7 |
| 성능 지표 | 6행 | 그대로 + `그림` 열 | 6 |
| U-Net 계열 | 6행 | 그대로 + `그림` 열 | 7 |
| 치과 영상 AI 논문 | 15행 | 그대로 + `그림` 열(영상 쪽 — 파노라마·CBCT·CT·3D) | 15 |
| **새** 2D · 2.5D · 3D 분할 네트워크 — 대상마다 가장 좋은 것 | 갈리는 점 5행 × 2D │ 2.5D │ 3D | 새 비교표(p.54·55·56·68 — 논문표 행과 정리표 '2D · 2.5D · 3D 비교' 행을 열로 나란히) + 부비동 CNN/ViT/Hybrid는 N: | 4 |

- 표마다 한 줄: 정리표 그대로(+그림 21) · 역사 그대로(+8) · CNN 그대로(+7) · 영상 과제 그대로(+4) · 탐지 그대로(+7) · 지표 그대로(+6) · U-Net 그대로(+7) · 논문 그대로(+15) · ML vs DL 새로(3) · 2D/2.5D/3D 새로(4).
- 표시 닻: 옛 표 제목 8개 그대로 · 옛 H:/R: 줄 81개 모두 글자 그대로 앞에 남고 끝에 ` | 그림 칸`만 붙음(스크립트로 '옛 줄 + " | "'이 새 줄의 머리인지 셈 — 빠짐 0). 열이 하나 늘어 형광펜 위치는 그대로일 것이나 메인이 화면에서 확인.
- src=: 정리표·논문표에 사진 쪽 추가(정리표 +4·9·13·14·16·42·46·63·70 · 논문표 +48·50·60·62·65·67·70).
- 같은 사진이 두 표에 9장(정리표 ↔ 세부표 — 13·14·20·30·39·47·63·68·70 쪽 같은 자르기). 한 표 안 겹침 0.
- 설명(=) 낱말은 그 쪽 슬라이드 글·필기 낱말만(예 '경계 필터' = p.21 필기 '경계 검출 필터' · '낭·종양' = p.47 필기). 영상 종류가 슬라이드에 없으면 '영상'(p.30).

## 사진 좌표 확인
73개 서로 다른 자르기 모두 미리보기(tfig → 여섯 장씩 묶은 판)로 확인 — 고친 것: p.8 데이터 곡선(필기 상자가 겹침 → 뺌) · p.47 Modified YOLOv3 작은 도식(옆 글 섞임 → framework로 바꿈) · p.36 R-CNN·Fast·Faster(아래 글머리 → 도식만) · p.20 pooling·activation·dropout 끝 글 조각 · p.7 위 필기 줄 · p.54 (b) 아래 '3D segmentation' 글 · p.65·p.62 아래 caption·옆 칸 조각. 처음에 쪽 번호를 슬라이드 번호로 잘못 짚은 53·55쪽(실제 CACSNet·결과표)은 54·56쪽으로 바로잡음.

## 끝 검사
- `tools/tfig.py RAD --check work/RAD/parts/tables_DL.txt` → 표 칸 그림 82 · ✗ 0
- `merge_parts.py RAD --check` → 검사 통과
- 표마다 R: 칸 수 = H: 칸 수(불일치 0)
- `{jb:}`: 시작 L01×9 · L02×1(10) → 끝 L01×9 · L02×1(10) — 이 강의 기출 L01(24)·L02(25) 둘 다 걸림
- ★/☆: H: 머리 '★ 시험' 1곳뿐
- 표 10개 · R: 83행(시작 8개 · 73행)

## 메인 몫
- 원고(lec_DL.txt)에서 빠진·틀린 내용 못 찾음.
- 화면 확인: 정리표 열이 6개가 됨(그림 열) — 폰 393px에서 가로 넘침·사진 크기 확인 필요. 논문표 15행에 사진 15장 — 길이 확인.
- 형광펜: 옛 칸 글은 그대로지만 열이 하나씩 늘어난 표 8개 — 표시가 끊기지 않는지 화면에서 확인.

## 사용자 확인
- 정리표 그림 열에 사진 21장(행마다 1~2장) — 너무 많으면 정리표는 개념 도식만 두고 영상 사진은 세부표로 몰 수 있음.
- 새 비교표 2개(ML vs DL · 2D/2.5D/3D) 추가 — 정리표 안 같은 행 글과 내용이 겹침(표로 견주기 위한 것).
