# F_DL — RAD Deep Learning in Dentistry 표 손질(F)

맡은 파일 = work/RAD/parts/tables_DL.txt (기준본 work/RAD/tblfmt/before/tables_DL.txt — 읽기만)

## 결과(tbl_fmtcheck 그대로)
- DL: 표 14 · 줄바꿈만 47칸 · 덧붙임 9칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- 덧붙임 9칸 가운데 1칸(정리표 ① CNN 구성 '외울 목록' 칸)은 글자 덧붙임이 아니라 `{u:…}` 표시를 닫고 다시 연 것(`{u:A · B}` → `{u:A} / {u:B}` — 지시문 1절 ④)

## 열마다 정한 기준
- 전체정리표 ①②③ '핵심(슬라이드)': `네트워크/라벨 = …`가 여러 개면 라벨마다 한 줄 · 같은 종류 낱말 나열(Pooling · Dropout · ReLU 등)은 한 줄 그대로
- '외울 목록·수치': 사람/해/모델이 다르면 줄 나눔(McCulloch·Hebb·Rosenblatt · R-CNN 계열 4줄 · 지표 식 3줄) · 같은 연구의 수치 묶음·흐름(→)은 한 줄
- '함정·구별': 사실 2개 이상이면 한 줄씩(Pooling/Dropout/ReLU 구별 3줄 등) · 짝(A → B · 95% · 47.5%)은 한 줄
- '★ 시험'·'기출': 칩 하나 = 한 줄, 칩 뒤에 연도·답 낱말(JB 답 그대로)
- 역사 ①② '슬라이드 핵심', 탐지 네트워크 '슬라이드 핵심', CNN 구성 '슬라이드 정의·식', 성능 지표 '슬라이드 정의·식': 슬라이드 문장 하나 = 한 줄
- 치과 영상 AI 논문 ①② · 2D/2.5D/3D 표: 칸이 이미 짧거나 ` / `로 나뉘어 있어 그대로(3D cephalometry 2.5D 칸은 ' — ' 대시가 있어 나누면 글자가 빠지므로 그대로)
- N: 줄·첫 칸(행 머리)·`{f:}` 칸은 건드리지 않음

## 덧붙인 것(2절 — 기출 칩 설명만)
table_audit: DL 기출 L01·L02 모두 이미 칩 있음(칩 없는 기출 0). 칩만 덩그러니 있던 시험 칸에 '연도 + 무엇을 물었나'를 붙임 — 연도 = questions.md 머리줄 '출제'(L01 24 · L02 25), 낱말 = JB 답 그대로(L01 "A : pooling / B : skip connection" · L02 "skip connections, vanishing gradient") · 근거 원고 tools/rad/lec_DL.txt 344·345·512·563줄(E:).
1. 정리표 ① CNN 구성 ★ — `{jb:L01} 24년 A pooling`
2. 정리표 ② U-Net · skip connection ★ — `{jb:L01} 24년 A pooling · B skip connection / {jb:L02} 25년 skip connections · vanishing gradient`
3. 정리표 ③ 해부 구조 분할 ★ — `{jb:L01} 24년 B skip connection`(MAFNet 문장 · 원고 512줄)
4. 정리표 ③ 병소 탐지·분류 ★ — `{jb:L01} 24년 B skip connection`(YOLOv3 문장 · 원고 563줄)
5. CNN 구성 요소 표 Pooling 기출 — `{jb:L01} 24년 A pooling`
6. U-Net 계열 표 U-Net (2015) 기출 — 2와 같음
7. U-Net 계열 표 YOLOv3 modified 기출 — `{jb:L01} 24년 B skip connection`
8. U-Net 계열 표 MAFNet 기출 — `{jb:L01} 24년 B skip connection`

내용 검토(②③): 원고의 E:·@UPD 26 새/바뀐 쪽(p.22 stride · p.33 손실 표면 · p.63 M3CNet · p.68 3D cephalometry · p.69-70 ForensicNet) 모두 이미 표에 있음 · pooling ↔ dropout ↔ ReLU 구별(24 기출 함정)도 CNN 구성 표 N:·정리표 ① 함정 칸에 있음 → 새 행·새 표 없음.

## 바로잡은 틀린 칸
- 없음(✗ 0)

## 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts RAD --check 통과 · 표마다 R: 칸 수 = H: 칸 수 · tfig --check ✗ 0(표 칸 그림 82) · `{jb:` 12 → 12

## 메인 몫 · 사용자 확인
- 메인 몫: 없음(원고·annot에서 고칠 것 못 찾음)
- 사용자 확인: 없음
