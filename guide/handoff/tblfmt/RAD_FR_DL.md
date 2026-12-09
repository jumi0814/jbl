# FR_DL — RAD Deep Learning in Dentistry 표 검수(FR · 독립)

맡은 파일 = work/RAD/parts/tables_DL.txt · 손질 보고 = work/RAD/tblfmt/F_DL.md

## 끝 검사(tbl_fmtcheck 그대로)
- RAD DL: 표 14 → 14 · 줄바꿈만 49칸 · 덧붙임 9칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- merge_parts RAD --check 통과 · 표마다 R: 칸 수 = H: 칸 수 · tfig --check ✗ 0(표 칸 그림 82) · `{jb:` 12 → 12

## 1. 덧붙임 대조: 9칸(통과 7 · 고침 2 · 뺌 0)
- 연도는 questions.md 머리줄과 맞습니다(L01 `출제 24` · L02 `출제 25`). 문항 id도 맞습니다.
- 낱말은 JB 답(L01 "A : pooling / B : skip connection")과 맞고, 걸린 행도 원고 E: 줄과 맞습니다. L01은 tools/rad/lec_DL.txt 344·512·563줄(U-Net·MAFNet p.49·YOLOv3 p.47), L02는 345줄입니다.
  - 정리표 ① CNN 구성 · CNN 구성 요소 표 Pooling = A pooling: 통과
  - 정리표 ③ 해부 구조 분할(MAFNet) · 병소 탐지·분류(YOLOv3) · U-Net 계열 표 YOLOv3·MAFNet = B skip connection: 통과
  - 정리표 ① CNN 구성 '외울 목록' `{u:A · B}` → `{u:A} / {u:B}`: 표시를 닫고 다시 연 것뿐이라 통과
- **고침 2칸**: 정리표 ② U-Net · skip connection ★ 칸과 U-Net 계열 표 U-Net (2015) 기출 칸
  - L02 답 `skip connections · vanishing gradient` → `skip connections, vanishing gradient`
  - JB 답 "skip connections, vanishing gradient"의 쉼표를 그대로 살렸습니다. 덧붙인 글 안에서만 바꾼 것이라 ✗ 0입니다.

## 2. 줄바꿈 전체 읽기(14표 전부)
- 되돌림 0칸
  - 짝·흐름(→)·수치 묶음·괄호·표시 `{…}` 안에서 끊긴 곳이 없습니다.
  - 낱말 하나만 남은 줄도 없습니다.
- **더 나눔 2칸**: 영상 과제 표의 '슬라이드 정의' 열입니다. 같은 강의의 다른 '슬라이드 핵심/정의' 열처럼 슬라이드 문장 하나를 한 줄로 맞췄습니다.
  - Object Detection: `{r:bounding box and classification} · Classify individual …` → ` / `
  - Semantic segmentation: `What's in this image, and where … ? · {r:Segmentation map}: …` → ` / `
  - Classification 칸(낱말 나열)과 Instance 칸(한 문장)은 그대로 두었습니다.
- 3D cephalometry 2.5D 칸은 `{u:…}` 안에 ' — '가 있어 그대로 두었습니다. F와 판단이 같습니다.
- 성능 지표 Detection 판정 칸(`TP, if … · FP, if … · FN, if …`)도 그대로 두었습니다. 한 라벨의 값 나열이고, 정리표 ②와 꼴이 같습니다.

## 3. 빠짐 한 번 더
- table_audit DL의 '칩 없는 기출'은 0입니다. 이 강의 문항 L01·L02는 둘 다 표에 칩이 있습니다.
- 빠진 것이 없습니다.

## 남은 것 · 메인 몫 · 사용자 확인
- 없음
