# UR_DL — RAD Deep Learning in Dentistry(이원진) 표 보강 독립 검수 (12-10)

맡은 조각 `work/RAD/parts/tables_DL.txt` · 기준본 `work/RAD/tblfmt/before/tables_DL.txt`와 diff로 더한 것 확인 — 새 표 1개(28-44줄)뿐 · 기존 14표는 바뀐 글자 0.
읽은 것: 조각 15표 · 원고 `tools/rad/lec_DL.txt`(인용 줄 139-143 · 230-234 · 334-358 · 359-372 · 391-427 · 476-512 · 548-562 · 612-618 · 712-724 · 800-812) · questions.md L01·L02 · pred.txt @DL Q줄 전부 · 쪽 그림 Read 8장(p.31 · 33 · 37 · 45 · 47 · 49 · 63 · 68).
※ 과목 메모의 '조규동·이삼선·허민석 꼴'은 DL과 무관 — 출제 교수 = 이원진(subject.py 2024·2025).

## 1. 대조 — 새 표 「총정리표 문제 → 해결」 12행 + N 2줄 = 14
| 행 | 근거 | 판정 |
|---|---|---|
| pooling의 공간 정보 손실 → Skip connection | lec 232 · 334 · 339 · 504 · 559 / p.31·47·49 Read(p.47 필기 "Skip connection으로 공간정보 손실 완화") | 통과 |
| 깊은 망의 기울기 소실 → Skip connections in U-Net | lec 141 · 149('깊은 망') · 336-338 · 343 · 356({u:} 카드) · 366(F: 34) / p.31·33 Read | 통과 |
| class imbalance — pixel accuracy에 속음 → IoU · DSC | lec 409 · 413 · 424 · 425 | 통과 |
| foreground-background class imbalance → Focal loss / Global-to-local loss | lec 398 · 808({u:}) / p.37·68 Read | 통과 |
| 작은 병소 → Multi-scale prediction | lec 551 · 560 / p.47 Read(필기 "작은 병소 탐지 성능 향상") | 통과 |
| receptive field → ASPP | lec 507 / p.49 Read | 통과 |
| training stability → deep supervision | lec 505 · 508 / p.49 Read | 통과 |
| morphological variation · metal artifacts → Attention | lec 506 · 508 / p.49 Read | 통과 |
| CBCT 낮은 대조도 · 하악관의 연속성 → convLSTM · MPL | lec 476 · 482 · 486-487 · 493 / p.45 Read(필기 "낮은 대조도" · "하악관의 연속성") | 통과 |
| 2D volumetric context ↔ 3D computational resources → 2.5D | lec 614 · 616 · 802 · 807 / p.68 Read | 통과 |
| R-CNN 계열의 속도 → YOLO → SSD | lec 393({n:}) · 397 / p.37 Read | 통과 |
| superimposition and distortion · binary classifications → M3CNet | lec 715-717 · 722 / p.63 Read | 통과 |
| N 2줄(읽는 법 · 같은 해결이 두 문제) | questions.md L01 답 'A : pooling · B : skip connection' · L02 답 'skip connections, vanishing gradient' · lec 334 | 통과 |
→ **대조 14(통과 14 · 고침 0 · 뺌 0)**. 연도·id = L01 24 · L02 25(questions.md 머리줄 그대로). 자료에 없는 낱말·분류·짝 0 — 한글 머리 낱말은 모두 원고 줄 또는 쪽 필기 글.

## 2. 쓸모 판정
- 새 표 = 24년 L01 꼴('A를 하면 데이터 loss → B로 복구')의 **변형**(A·B 자리에 다른 짝 — small lesions/Multi-scale prediction · receptive field/ASPP · foreground-background imbalance/Focal loss · vanishing gradient/skip connection)과 25년 L02 꼴(부품 문장 빈칸) · pred '네트워크 부품 ↔ 하는 일' · 'Skip connection 옳은 것' 보기에 답이 이 한 장에서 나옴. 기존 표의 베낌 아님(축 = 문제 → 해결 · 기존 표는 주제·논문 축). 12행 × 5열 — 기준 안.
- 1절 다섯 물음 다시: ① L01·L02 답 이제 한 자리(새 표 1·2행) ② 이원진 꼴(긴 지문 A·B · 슬라이드 빨간 글 빈칸) 맞음 ③ 역사·CNN·과제·지표·탐지·논문·2D/2.5D/3D 표로 통합 충분 ④ 짝(ML vs DL · IoU vs DSC · semantic vs instance) 충분 ⑤ 26 새 쪽(p.22·33·63·68) 걸림. pred @DL Q 37블록 축도 모두 기존 15표 안. → **검수가 더한 것 0**(억지로 더하지 않음).

## 3. 읽기
같은 열 같은 꼴(문제 = 굵은 이름 · 해결 = {r:} 부품 · 문장 = 슬라이드 글 ` / ` 줄 · 어디 = 모델 p.쪽 · ★ = 칩 + 한 마디) · 제목이 무엇을 한눈에 보는지 말함 · 고칠 것 0.

## 4. 끝 검사
```
RAD DL: 표 14 → 15 · 줄바꿈만 0칸 · 덧붙임 0칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)
```
`merge_parts.py RAD --check` → 검사 통과.

## 5. 메인 몫
- build4 뒤 table_audit(새 표 칩 L01·L02 — 기존 id).
- (참고) 원고 lec 562 {n:}에 p.47 필기 셋째 줄("Skip connection으로 공간정보 손실 완화, multi-scale prediction으로 작은 병소 탐지 성능 향상")이 빠져 있음 — 틀림은 아니고 필기 한 줄 누락(원고는 고치지 않음).

## 6. 사용자 확인
- 표 담당 제안 그대로: 논문 응용 행(Canal-Net · 2.5D · M3CNet · R-CNN 속도)을 빼고 기초 부품 8행만 둘지(검수 판단 = 두는 편 — 24 A·B 지문이 논문 쪽 문장(p.47·49)에서 나왔으므로 같은 꼴 대비).
