# TB_GAI — RAD 강의 GAI(Generative AI in Dentistry · 이원진) 표 담당(T)

읽음: 쪽 56/56(GAIi 1~56 전부 — 영상·도식 쪽 전부 Read) · 원고 tools/rad/lec_GAI.txt · 지금 표 · 기출(questions.md 'GAI:' 연결 0)

## 시작 상태(12-08)
- 조각 `work/RAD/parts/tables_GAI.txt` · 사본 `work/RAD/tbl/before_GAI.txt`
- 표 8개(정리표 1 `sum=1` · 비교표 7) · R: 행 62
- `{jb:}` 4개(고유 4): D02 · D03 · D04 · L01 — 모두 '다른 강의 축' N: 줄(GAN 표). 이 강의 자체 기출 = 0(25년 새 파일 · JB는 2024년 시험까지)
- 유형 = 지시문 1절 ③(AI 강의 — 병소 강의 아님): 지금 표가 이미 '항목 × 값' · 모델 A vs B 견줌 꼴이고 읽기 좋음 → **글은 한 글자도 바꾸지 않고** 사진·도식만 더함

## 표 설계(틀 그대로 — 사진만 더함 · 같은 사진 두 번 안 씀)
| 표 | 행×열 | 더한 사진 |
|---|---|---|
| 정리표 전체정리표(sum=1) | 20×5 | 10장 — 자리(p.2 도식 · p.3 Hype Cycle) · 생성 vs 판별(p.6) · LLM(p.35 · p.37 8단계) · DenAI 에이전트 영상 4(p.49 주석 파노라마 · p.50 악교정 3D · p.52 임플란트 가이드 · p.53 Biomechanical) · SMART(p.54) — 모델 행(GAN·Diffusion 등)은 아래 비교표에 사진이 있어 겹치지 않게 비움 |
| 생성형 AI의 종류 | 4×5 | 4장 — p.7 GAN · VAE · Diffusion 흐름 줄을 행마다 잘라 '그림 흐름' 칸 · Transformer 구조 |
| 모델 연표 | 7×5 | 8장 — DALL.E 2 구조 · IMAGEN 64→256→1024 · Stable Diffusion 구조 · Flamingo 대화 · DreamBooth · GPT-4 예 · Sora(Diffusion Transformer 구조 + 생성 장면) |
| GAN 계열과 CBCT 응용 | 8×5 | 10장 — GAN 도식 · GAN medical imaging(CT·MR) · StackGAN · CycleGAN · Pix2pix · StyleGAN · SRGAN · QCBCT-NET(CBCT·CT 단면) · BMD distribution(필기 색 설명) · Contrastive GAN(Input CBCT → Generated CT-like) |
| CNN vs Transformer | 4×5 | 7장 — 얼굴 두 개 · Convolution of CNN · Transformer 구조 · 식 · ViT · Attention of ViT · Swin |
| Diffusion 계열과 치과 응용 | 6×5 | 7장 — 확산 비커 · Forward/Backward · DDPM · DDIM · Stable Diffusion(cross attention) · **파노라마**(Anatomical guide/Unlabeled/Synthetic p.33) · **파노라마**(Input/Predict/GT — 필기 '종양 부분만 빨갛게' p.34) |
| 치과 생성형 AI 논문 | 6×6 | 5장 — DCrownFormer(설계 그림 · grooves/cusps/curvature · Ground Truth 비교) · OrthoMorphNet(구조 · Malocclusion → Normal Occlusion 비교) |
| LLM → RAG → Agentic RAG | 7×5 | 5장 — RAG 흐름 · Conventional RAG · Agentic RAG 5단계 · Agentic RAG 도식 · 의료 AI 에이전트 틀 |

## 표마다 한 줄
- 정리표 전체정리표 — 그대로(글) · 사진 10장
- 생성형 AI의 종류 — 그대로 · 사진 4장
- 모델 연표 — 그대로 · 사진 8장
- GAN 계열과 CBCT 응용 — 그대로 · 사진 10장
- CNN vs Transformer — 그대로 · 사진 7장
- Diffusion 계열과 치과 응용 — 그대로 · 사진 7장
- 치과 생성형 AI 논문 — 그대로 · 사진 5장
- LLM → RAG → AI 에이전트 — 그대로 · 사진 5장
- 합계: 표 8(그대로 8 · 틀 바꿈 0 · 새 0) · 사진 56장(같은 좌표 겹침 0) · src= 에 쓴 쪽 더함(정리표 3·37·49·50·52·53 · 논문 27·29 · LLM 42)

## 사진 쪽 표(어느 쪽에 어떤 영상·도식)
| 쪽 | 내용 | 표에 |
|---|---|---|
| 1 | 간지(CBCT·파노라마 콜라주 — 장식) | 안 씀 |
| 2 | AI ⊃ ML ⊃ DL ⊃ Generative AI 원 도식 | 정리표 |
| 3 | Hype Cycle 2022·2023 | 정리표 |
| 4 | ChatGPT·TIME·Bing/Bard 로고 | 안 씀(로고·장식) |
| 5 | 얼굴 합성 2014~2023 | 안 씀(시험 낱말 없음 — 원고 F: 에 있음) |
| 6 | Generative model p(x) vs Discriminative p(y/x) 도식 | 정리표 |
| 7 | GAN · VAE · Diffusion 흐름 · Transformer 구조 | 종류 표 4장 |
| 8~14 | DALL-E · IMAGEN · Stable Diffusion · Flamingo · DreamBooth · GPT-4 · Sora 구조·예 | 연표 |
| 15 | Sora 예(매머드·골드러시) | 안 씀(p.14와 같은 몫) |
| 16 | Sora 뮤직비디오 장면 | 안 씀(글만 시험 재료) |
| 17 | 치과 응용 목록 + 삽화 | 안 씀(글 슬라이드·삽화) |
| 18 | GAN 도식 · GAN medical imaging(CT·MR·안저·장기) | GAN 표 2장 |
| 19 | CycleGAN · Pix2pix · StackGAN · StyleGAN · SRGAN | GAN 표 5장 |
| 20 | QCBCT-NET 구조 + CBCT·CT axial | GAN 표 |
| 21 | QCBCT vs QCT 단면 · BMD distribution(필기 색) · BMD profile | GAN 표(분포 그래프) |
| 22 | Contrastive Learning GAN 구조 + Input CBCT · Generated CT-like | GAN 표 |
| 23 | Transformer 구조 · 식 | CNN vs Transformer 표 2장 |
| 24 | ViT · Swin 구조 | 같은 표 2장 |
| 25 | 얼굴 두 개 · Convolution of CNN · Attention of ViT | 같은 표 3장 |
| 26·27 | DCrownFormer 설계·구조·Ground Truth 비교 | 논문 표 3장 |
| 28·29 | OrthoMorphNet 구조·Malocclusion→Normal Occlusion | 논문 표 2장 |
| 30·31 | Diffusion 비커·Forward/Backward · DDPM·DDIM·Stable Diffusion | Diffusion 표 5장 |
| 32 | Anatomy-guided LDM 구조 + 파노라마 3장(작음) | p.33 쪽이 같은 세 파노라마를 크게 이름표와 함께 보여 p.33 씀 |
| 33 | 파노라마 Anatomical guide / Unlabeled / Synthetic + 표 | Diffusion 표 |
| 34 | 파노라마 Input/Predict/GT + 표 | Diffusion 표 |
| 35 | LLM PIPELINE · Top 5 2025 | 정리표 |
| 36 | LLM 계통도(작고 흐림) | 안 씀 |
| 37 | AI 진화 8단계 | 정리표 |
| 38 | LLM 한계 4(글 상자) | 안 씀(글 — 표 글에 있음) |
| 39~42 | RAG · Conventional RAG · Agentic RAG 5단계 · Agentic RAG 도식 | LLM 표 4장 |
| 43 | 6칸 글 상자 | 안 씀(글) |
| 44 | LLM-based medical AI agents 틀 | LLM 표 |
| 45·46 | DenAI 보고서(글) | 안 씀 |
| 47·48 | DenAI 첫 화면 · 에이전트 4(글) | 안 씀 |
| 49 | Diagnostic Agent — Annotated panoramic sample(파노라마) | 정리표 DenAI 행 |
| 50·51 | Orthognathic Surgery Agent 3D(51 = 50과 같은 화면) | 정리표(50) |
| 52 | Implant surgical guide sample | 정리표 |
| 53 | Biomechanical simulation sample | 정리표 |
| 54 | SMART 순환 도식 | 정리표 |
| 55·56 | Take-home 삽화 · 학회 로고 | 안 씀 |

## 지금 표에서 빠진 글 0 확인
- `{f:}` 토큰과 src= 를 뺀 조각 = before_GAI.txt 와 글자 그대로 같음(diff 0) — 칸 글 이동·삭제 없음 → 사용자 형광펜 영향 거의 없음(칸 끝에 그림만 붙음)

## 끝 검사
- `tools/tfig.py RAD --check work/RAD/parts/tables_GAI.txt` → 표 칸 그림 56 · ✗ 0
- `merge_parts.py RAD --check` → 검사 통과
- 표마다 R: 칸 수 = H: 칸 수(어긋남 0)
- `{jb:}` 전 4(D02·D03·D04·L01) → 후 4(같은 id)
- ★/☆ = H: 머리 말고 0
- 사진 설명 낱말 = 그 쪽 슬라이드 글(구조 이름·라벨) 또는 필기('종양 부분만 빨갛게' p.34 · 'BMD 색' p.21) · 쉼표·`|` 0 · 같은 좌표 겹침 0

## 메인 몫
- 없음(원고에서 틀린·빠진 내용 못 찾음). 이 강의는 기출 0이라 ★ 시험 열은 모두 '—'(그대로).
- 화면 확인 때: 정리표 DenAI 행 '외울 목록' 칸에 사진 3장 — 폰 393px에서 칸 높이·크기 확인 · p.13(GPT-4 예)·p.14(DiT 구조)·p.24(Swin)는 원본 사진이 흐려 작게 보이면 빼도 됨.

## 사용자 확인
- 영상 강의지만 이 강의(생성형 AI)는 병소 판독표 대상이 아니라 표 틀은 그대로 두고 그림·실제 파노라마/CBCT·CT 영상(QCBCT-NET · CT-like · 합성 파노라마 · anomaly 파노라마 · DenAI 주석 파노라마)을 그 행에 넣음.
