# G_PERI — IMPL4 Peri-implantitis(구기태) 정리표·비교표 그림·틀 검토(12-10)

## 요약
- keepcheck 끝 줄: `IMPL4 PERI: 표 11 → 11 · 그대로 8 · 손질(틀 그대로) 3 · 틀 바뀜 0 · 새 표 0 · 새 그림 5 · 쪼개짐 0 · 옮김 0 · ✗ 2`
  - **✗ 2는 G_COMP에 적힌 것과 같은 검사기 거짓 경보**: 전체정리표 ① Etiology 행 ★ 칸의 `… / {jb:P06} 단답(…)` · `/ {jb:P07} 넘버링(…)` 꼴(칩 바로 앞 ' / ')은 그 표의 어느 칸을 고쳐도(여기선 Early intervention 행에 그림 하나 더함) ✗가 됨. 두 원문 모두 지금 파일에 그대로 있음을 `grep -cF`로 확인(기준본 1 = 지금 1 — '/ {jb:P06} 단답(21·20·19 참고) — 허성주 systemic·local 표' · '/ {jb:P07} 넘버링(22 참고) — local factor 7'). diff = 그림 토큰 5개를 칸 끝에 더한 5줄뿐.
- 그림 5장 · 틀 바꾼 표 0.
- 끝 검사: `tfig.py IMPL4 --check work/IMPL4/parts/tables_PERI.txt` → 표 칸 그림 5 · ✗ 0 · `merge_parts.py IMPL4 --check` 통과 · `{jb:` 24 = 기준본 24.

## 계획
### (가) 그림 후보
| 쪽 | 무엇 | 까닭 | 넣을 표·행 | 결과 |
|---|---|---|---|---|
| 71 | 구멍 뚫은 막 사진 + 모형(막을 덮은 임플란트) · 슬라이드 글 '④ Transmucosal GBR using bone filler and a barrier membrane' | 1 — P03(25·24 빈칸 '다음 그림을 보고') JB 그림이 바로 이 쪽(questions.md '구멍을 뚫은 막 사진 + 모형 — JB 문제 그림과 같은 쪽') · 24 별표 쪽 | 전체정리표 ② `Regenerative — Transmucosal GBR` 핵심 칸 끝 | 넣음 |
| 29 | Evidence based treatment protocol 동그라미 도식(1~4 · 2. Surgical → Access; resective / regenerative) | 1·2 — P08(25 빈칸) 답이 이 그림의 두 갈래 그대로 · 24 필기 '시험문제 나올 수 있다' · 26 강조(modality 3) · 필기 3 vs 그림 2 함정이 그림으로 한눈에 | 전체정리표 ② `Evidence based treatment protocol` 핵심 칸 끝 | 넣음 |
| 67 | Schwarz 결손 도식(빨강 non-contained · 초록 contained) + 아래 'Access or Resective surgery / Regenerative surgery' 범례 | 2·3 — 분류 도식이 내용 자체(결손 꼴 칸이 그림을 읽은 것) · 26 필기 '핵심 구분은 contained vs non-contained' · TREND 7-6 그림빵 후보(p.66 defect 분류) | 전체정리표 ② `Defect configuration(Schwarz)` 핵심 칸 끝 | 넣음 |
| 19 | Gingibrush 기기 사진(슬라이드 이름표 'Gingibrush(electrical interdental brush)') | 3 — 26 필기 '이름과 사진 기억 (gingibrush)' = 사진으로 이름 맞히기 | 전체정리표 ① `Early intervention — mucositis` 핵심 칸 끝 | 넣음 |
| 91 | Diagnosis → Explantation · mucositis · implantitis 흐름도 | 2·3 — 흐름도(치료 결정) · 26 강조 p.91 제거 기준(2/3 → 1/2 필기 상자도 그림 안) · 표가 흐름도를 줄로 풀어 놓아 갈래 꼴을 그림으로 잡아 줌 | 치료 흐름도 표 `Diagnosis → Explantation` 행 처치 칸 끝 | 넣음 |

뺀 후보: p.4·5(진단 기준 — 글 표 · 이미 진단 기준 비교표로 글 그대로 있음) · p.31(Peri-implantitis Surgery 세 상자 — 글 세 낱말뿐, 수술 3방법 표 머리로 충분) · p.66(색 없는 도식 — p.67과 같은 그림 되풀이 · p.67이 술식 범례까지 있어 나음) · p.69·70(재생 술식 ②·④ 모형 — p.71과 같은 단원 되풀이 · 기출 그림은 p.71) · p.84(ITI 2004 흐름도 — 흰 상자 '스킵' 쪽 · 표가 줄로 다 풀어 놓음 · 한 표에 흐름도 두 장은 과함) · p.7(too close 1Y→5Y 방사선 — 증례 사진 나열 · 기출 글 문항 · 표 글 'interdental bone loss'로 충분) · p.11(too deep — 증례) · p.16(잔여 시멘트 사진 — 증례 · '정답은 시멘트' 글로 충분) · p.34(Access surgery 모형 — 23 '시험문제!!' 예고 0/2 · 글 순서로 충분) · p.54(APF flap design — 증례 모형) · 그 밖 증례 사진 쪽(p.36-80 · 93-106).

### (나) 표마다 물음 여섯
- 전체정리표 ① 정의·진단·원인·위치 오류·비수술 — 그대로(5열 승인 틀 · 그림 1만). Etiology 핵심 칸 ①~⑨ 한 줄은 ' / '를 넣으면 '①… ⑨' 한 덩어리 낱말이 쪼개져 keepcheck가 사라짐으로 셈 + ①②가 이미 번호로 갈림 → 그대로.
- 전체정리표 ② 치료 protocol·수술·재생·소독·제거·Keys — 그대로(5열 승인 틀 · 그림 3만).
- 총정리표 수치 — 그대로(12-10 총정리표 · 물음 2·6 통과 — 칸마다 ' / '로 나뉨).
- 총정리표 원인 — 그대로(행 = p.6 번호 9 · 열 = 필기·이어지는 쪽·허성주 표 — 견주는 꼴 맞음).
- 진단 기준 — 그대로(행 = 기준 · 열 = mucositis·implantitis·baseline 없을 때·follow-up 4 — 5열, 공통 줄(출혈·고름)이 위 '갈리는 점'과 섞이나 자료 표 차례 그대로라 둠).
- 위치 오류 — 그대로(행 = 오류 3 · 열 = 슬라이드·결과·기준).
- 비수술 처치 — 그대로(행 = 질환 2 · 열 = 결과·기구·필기).
- 수술 3방법 — 그대로(행 = 견주는 기준 · 열 = 방법 3 — 슬라이드 p.32 표 틀).
- 결손 분류 — 그대로(행 = Class 6 · 열 = 정의·꼴·술식 — 도식은 전체정리표 ② 행에 한 장, 되풀이 피함).
- Decontamination 방법 — 그대로(행 = 방법 · 열 = p.83·그 밖·필기).
- 치료 흐름도 — 그대로(행 = 갈래 · 열 = 처치·쪽 / 그림 1만).

## 넣은 그림
1. `{f:PERI:19@5,16.5,49.5,41=Gingibrush(electrical interdental brush)}` — 전체정리표 ① Early intervention 핵심 칸 · 까닭 3(26 '이름과 사진 기억') · 미리보기 확인(기기·이름표 다 들어감, 아래 필기 상자 빠짐 · 오른쪽 끝에 파란 필기 상자 '이름과 사진 기억' 일부 — 필기라 둠).
2. `{f:PERI:29@25.5,16,92,78=2. Surgical treatment 두 갈래}` — 전체정리표 ② protocol 핵심 칸 · 까닭 1·2(P08 답 = 그림 두 갈래) · 미리보기 확인(동그라미 넷·화살표 두 갈래 다 들어감 · 필기 상자 일부(modality 3 · reconstructive)가 그림 위에 겹쳐 있어 함께 — 원본에서 겹침).
3. `{f:PERI:67@5,33.5,95,74=Access or Resective surgery(빨강) · Regenerative surgery(초록)}` — 전체정리표 ② Defect configuration 핵심 칸 · 까닭 2·3 · 설명 = 슬라이드 범례 글 + 색 · 미리보기 확인(도식 다섯 + Supraalveolar 일부 + 범례 · 위 파란 필기 상자 빠짐).
4. `{f:PERI:71@8,26.5,96,80=④ Transmucosal GBR using bone filler and a barrier membrane}` — 전체정리표 ② Transmucosal GBR 핵심 칸 · 까닭 1(P03 그림 문항) · 설명 = 슬라이드 글 그대로 · 미리보기 확인(막 사진·모형·캡션 다 들어감 · 위 필기 상자 빠짐 · 화상회의 '말하기' 띠는 사진 위에 겹쳐 있어 못 뺌).
5. `{f:PERI:91@13,16,88,81=Diagnosis → Explantation 흐름도}` — 치료 흐름도 표 Explantation 행 처치 칸 · 까닭 2·3 · 미리보기 확인(Explantation·mucositis·implantitis 갈래 · Supracrestal/Intrabony 다 들어감, 오른쪽 아래 인물 사진 빠짐 · 맨 아래 잘린 Re-evaluation 띠는 원본도 쪽 끝에서 잘림).

## 틀 바꾼 표
없음(11표 모두 물음 여섯 통과 — 좋은 표는 손대지 않음).

## 메인 몫
- **tbl_keepcheck 거짓 경보(G_COMP와 같음)**: 칸 안 `/ {jb:…} 낱말` 꼴이면 그 표 어디를 손대도 ✗. 이번 ✗ 2는 모두 그것 — 글 변화 0. 고칠 곳 = tools/tbl_keepcheck.py pieces()(조각 앞머리 '/' 떼기).
- 원고·annot에서 고칠 것 찾음: 없음.

## 사용자 확인
- p.67 도식은 전체정리표 ②에만 넣고 비교표 '결손 분류'(Class 행)에는 되풀이하지 않음 — 비교표 탭에서도 보고 싶으면 그 표로 옮기거나(행 하나에 붙음) 둘 다 둘 수 있음.
- p.84 ITI 2004 흐름도는 '스킵' 쪽이라 뺌 — 원하면 치료 흐름도 표 첫 행(PD ≤ 3 mm)에 더할 수 있음.
