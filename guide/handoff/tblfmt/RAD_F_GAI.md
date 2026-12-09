# F_GAI — RAD 표 손질 (GAI · Generative AI in Dentistry)

맡은 파일 = work/RAD/parts/tables_GAI.txt (기준본 work/RAD/tblfmt/before/tables_GAI.txt — 읽기만)

## 결과 (tbl_fmtcheck 출력 그대로)
RAD GAI: 표 10 → 10 · 줄바꿈만 40칸 · 덧붙임 13칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)

- 덧붙임 13칸 중 10칸 = 줄을 나누려고 `{u:…}` 표시를 닫았다가 다시 연 것(`} / {u:` — 낱말 그대로) · 3칸 + N: 줄 1개 = 내용 덧붙임(아래)
- 끝 검사: merge_parts --check 통과 · tfig --check 표 칸 그림 56 · ✗ 0 · R: 칸 수 = H: 칸 수(10표 전부) · `{` `}` 짝 맞음 · `{jb:` 1 → 1(줄지 않음)

## 열마다 정한 줄바꿈 기준
- 전체정리표 ①②③ '핵심(슬라이드)': 모델·종류 나열 칸(①의 Types · Text-to-Image · 이해·맞춤·동영상)은 모델 하나 = 한 줄 · 정의 문장 + 구성 요소(Transformer)는 '정의 / Encoder and Decoder · Positional encoding' · 포함 관계 사슬·인용은 그대로
- '외울 목록·수치': 라벨(ViT · Swin · Applications · Advantages · DSC · NA)마다 한 줄 · `A · B · C` 같은 종류 목록(Top 5 · RAG 4 · 에이전트 8)은 한 줄 그대로
- '함정·구별': 모델마다 설명이 붙은 나열(DDPM · DDIM · Stable Diffusion)은 한 줄씩 · 이름+연도만 있는 GAN 변형 연표는 한 줄 그대로 · 대비 두 사실(OrthoMorphNet 결과 · QA & Safety ↔ Biomechanical)은 나눔
- 비교표 '슬라이드 정의'·'슬라이드 핵심'·'핵심(슬라이드)': 슬라이드 글머리 하나 = 한 줄(GAN 3 · Diffusion 2 · DALL-E 3 · IMAGEN 3 · DreamBooth 3 · DDPM · Stable Diffusion(LDMs) · Anatomy-guided LDM)
- '예·결과'·'속도·특징'·'치과 응용·결과'·'결과·의의': 결과 수치·의의마다 한 줄 · 짝 수치(IoU 0.65 · AP 0.70)는 한 줄
- 첫 열(행 머리)·N: 줄·연도 열·35자 안쪽 칸·괄호 안·`{n:}` 필기 한 문장은 손대지 않음

## 덧붙인 것 (낱말 = 원고·쪽 그림 그대로)
1. 표 ③ 'LLM · AI 진화' 행 '외울 목록·수치' 끝에 `{u:EVOLUTION OF LLMS: TEXT {r:2020} → VOICE {r:2021} → CODE {r:2023} → IMAGE {r:2025}}` — 26 새 쪽 빨간 숫자 연도(이원진 꼴 = 빈칸)인데 표에 없었음 · 근거 = 원고 tools/rad/lec_GAI.txt 592행(M:) · 567행 · 쪽 그림 GAI p.35 확인
2. 표 ③ 'SMART · Take-home' 행 '외울 목록·수치' 끝에 `{u:Take-home 4: ① Seamless, automated workflow ② Multidisciplinary, personalized care ③ Evidence-grounded, safer decisions ④ {r:A dentist-led AI team}}` — 26 새 목록(SMART와 헷갈리기 쉬운 네 가지)이 표에 인용만 있었음 · 근거 = 원고 763행(M:) · 쪽 그림 GAI p.55 확인
3. 표 'LLM → RAG → Agentic RAG → AI 에이전트'의 'Autonomous agent · Multi-agent system' 행 '한계·구별' 끝에 `{n:multimodal = 여러 종류의 데이터(텍스트·영상·이미지·음성) 처리} / {n:multi-agent = 역할이 다른 여러 에이전트가 나눠 협력}` — 헷갈리는 짝(필기) · 근거 = 원고 667행(M:) · 658-659행(p.43 필기)
4. 표 ① N: 줄 괄호 안에 ` · JB 26판(2025년 시험)에도 이 강의 문항 없음` — 26판(12-08 반영)을 보고도 GAI 기출 0인 것을 밝힘 · 근거 = work/RAD/review/questions.md 2행 '강의별 연결 … GAI: '(빈칸) · table_audit 'GAI 기출 0' (2025 이원진 문항은 DL·TDI에만)

## 2절 검토
- ① 기출이 표에 안 걸림: 해당 없음 — 이 강의 JB 문항 0(26판 포함) · table_audit '칩 없는 기출 0 · 안 걸리는 카드 0'
- ② 빠진 시험 재료: 위 1·2(26 새 쪽 목록·빨간 수치) · 26 수업 강조 `{e:}` 0(원고 @UPD)
- ③ 헷갈리는 짝: 위 3 · 나머지 짝(p(x)↔p(y/x) · forward↔reverse · DDPM↔DDIM · CNN local↔Transformer global · Conventional↔Agentic RAG)은 이미 N:·칸에 있음
- ④ 틀린 칸: 없음
- 더하지 않은 것(가벼움): Generative AI battles(Microsoft · Google · Meta) · Face generation · Medical Reasoning 4 · Profile 3 · DenAI 판독 보고서 · DSC W/O 0.580

## 메인 몫 (고치지 않음)
- 원고 tools/rad/lec_GAI.txt 8행 `! JB 경향: 이 강의 JB 기출 없음(25년 새 파일 — JB 25판은 2024년 시험까지)` — 26판(2025년 시험)이 들어온 지금도 GAI 문항 0이므로 '26판(2025년 시험)에도 없음'을 덧붙이는 것이 맞음(표 ① N: 줄은 위 4로 맞춤). 5행 '이 강의는 JB 기출이 없어 25 전용 내용(📜 줄)은 없음'은 그대로 맞음.

## 사용자 확인
- 없음(내용 덧붙임 3칸 모두 26 쪽 그림·원고 M: 줄 그대로).
