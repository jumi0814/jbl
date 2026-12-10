# UR 검수 RAD GAI (Generative AI in Dentistry · 이원진) — 독립

## 1. 다시 판정(1절 다섯 물음 — 표 담당 보고와 따로)
| 물음 | 검수 판정 |
|---|---|
| 1 기출 답 한 자리 | JB 기출 0(강의 새 파일). pred '상' 8블록(p(x)↔p(y/x) · GAN 짝 · attention 식 · forward↔reverse · LLM 한계 4 · RAG · Agentic RAG · DenAI 에이전트 정의 → 이름)을 답 뼈대로 봄. 앞 7개는 기존 ①②③ 전체정리표·비교표 한 행에 모여 있음(Innovation Trigger~Plateau 5단계도 ① 표에). DenAI 정의 → 이름만 흩어져 있었음 → 새 표 ②로 해결 |
| 2 교수 꼴 | 이원진 = 정의 문단 빈칸·정의 → 용어. 표의 {r:} 칸이 정의 문장 원문 그대로라 맞음 |
| 3 통합 | 축별 표는 충분. 연도 축이 5개 표에 흩어져 있었음 → 새 표 ①(연도 총정리표)로 해결 |
| 4 헷갈리는 짝 | 충분(기존 표 N줄) |
| 5 탈 대비 | 26 새 쪽 p.28-29·34·35-53 모두 표에 걸림. 8단계 이름·SMART 제목은 덧붙임 2칸으로 채움 |
→ 표 담당 판정(새 표 2 + 덧붙임 2)에 동의. 더 넣을 빠진 통합 표 없음(억지로 더하지 않음).

## 2. 낱말 대조(DIFF 전부 — 원고 줄 + 쪽 그림 Read)
쪽 그림 Read: p.19 · 28 · 32 · 35 · 36 · 37 · 48 · 54(모두 표 글과 일치).
- 덧붙임 ① 'LLM · AI 진화' 8단계 = lec 585·593(M) · p.37 그림 1~8 상자 — **통과**
- 덧붙임 ② 'SMART · Take-home' S·M·A·R·T 제목 = lec 742-746·754 · p.54 — **통과**
- 새 표 ① 연도 총정리표 12행:
  - 2014 · 2017 · 2018 · 2019 · 2020~2025 칸 = lec 7절 M(연도 순서) · 63 · 258·267-271(p.19) · 340-378 · 458-466 · 49 · 33 · 112-221 · 287·307·319 · 395·438 · 481(p.32 '…, 2024') · 567-589(p.35 TEXT 2020 → VOICE 2021 → CODE 2023 → IMAGE 2025 · Top 5) · p.36 필기 '2020년에 처음 시장에 상장됨'(2020 화살표 옆) · 765 '대한인공지능치의학회, 2021' — **통과**
  - 2016 '헷갈리는 짝' 칸: '2017 둘(CycleGAN · Pix2pix) = Image-to-Image' — p.19에서 Pix2pix는 'Conditional Adversarial Nets'로만 쓰이고 'Image-to-Image'는 쪽 제목·CycleGAN 이름의 낱말 → 자료가 그렇게 묶지 않은 분류라 **고침**: `StackGAN = Text description → 새 그림 / CycleGAN 2017 = {r:Unpaired} Image-to-Image Translation`(lec 258·269 글 그대로)
  - 2026 '헷갈리는 짝' 칸: '치과 논문 중 26 새 쪽 = … Anomaly diffusion(연도 없음)' — 'Anomaly diffusion'은 자료에 없는 줄임 이름이고 짝도 아님 → **고침**: `{u:OrthoMorphNet} 2026 ↔ DCrownFormer MICCAI 2024 — 둘 다 Transformer 치과 응용 / {u:Anomaly Localization of Jaw Cysts and Tumors}는 쪽에 연도 없음`(lec @MAP 'Transformer 치과 응용(DCrownFormer · OrthoMorphNet)' · @G ④ 'Transformer와 치과 응용' · 529·532 제목 · p.28 '…, 2026')
  - 나머지 짝 칸(SRGAN ↔ IMAGEN 해상도 · DDPM→DDIM · ViT→Swin · DALL-E / DALL.E 2 · 2022 셋 · 2023 둘 · Sora Feb→May · LLM 연도 순)은 같은 표 칸 낱말만 다시 묶음 — **통과**
  - N 줄 — **통과**
- 새 표 ② DenAI 에이전트 8행 × 4열 + N 2 = lec 704-758 · p.48(01.01~01.04 글 일치) · p.47-53 · 54-55 — 하는 일 칸의 ' · '·' / '는 원문 쉼표·and 자리의 줄 나눔뿐(낱말 그대로) — **통과**

대조 n = 덧붙임 2칸 + 새 표 2(20행 + N 3) = 25 단위 → 통과 23 · 고침 2 · 뺌 0.

## 3. 쓸모 판정(새 표마다)
- ① 연도 총정리표: 정의 문단 속 '(2014)'·'(2017)'·'(2020)' 연도 빈칸과 'EVOLUTION OF LLMS 2020 → 2021 → 2023 → 2025' 빈칸 · 같은 해 모델 맞바꾸기(2017 CycleGAN·Pix2pix·Transformer / 2020 DDPM·ViT / 2022 IMAGEN·SD·Flamingo) 보기에 행 하나만 보고 답이 나옴.
- ② DenAI 에이전트: pred 상 '정의 문장 → 에이전트 이름'(이원진 탈 꼴)과 하 '에이전트 설명 빈칸(unified patient record · surgical feasibility · manufacturable surgical guide · PINN and FEM)'에 한 열을 훑어 답이 나옴. 원고 카드 표와 같은 글이지만 정리표 탭엔 없던 것이라 베낌 아님.

## 4. 읽기
같은 열 같은 꼴(① 연도 행 굵게 · 열마다 '이름(회사·기반)' 꼴 / ② 이름 · 자리 · 문장 · 목록) · 12행 × 6열, 8행 × 4열 — 한도 안 · 제목이 무엇을 한눈에 보는지 말함. ① 표는 '치과 논문' 열이 8행에서 '—'(빈 칸 많음 — 취향 거리, 아래).

## 5. 끝 검사
```
RAD GAI: 표 10 → 12 · 줄바꿈만 0칸 · 덧붙임 2칸 · 새 행 0 · 새 표 2 · ✗ 0(바뀜 0 · 사라짐 0)
merge_parts.py RAD --check → 검사 통과
tfig.py RAD --check → RAD tables.txt: 표 칸 그림 620 · ✗ 0
```

## 6. 메인 몫
- build4 뒤 table_audit 다시(새 표 2 — `{jb:}` 칩 없음).
- 원고·annot에서 틀린 곳: 찾지 못함.

## 7. 사용자 확인(취향)
- 연도 총정리표의 2016·2018·2019 행(각 한 칸)을 'GAN 변형 2016~2019' 한 행으로 묶을지 — 지금은 연도 빈칸 대비로 해마다 한 행.
- '치과 논문' 열이 2021·2023·2024·2026만 차 있음 — 열을 빼고 치과 논문 표(기존)로만 볼지.
