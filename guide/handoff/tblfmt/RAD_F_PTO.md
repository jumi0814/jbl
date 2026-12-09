# F PTO — RAD 임상영상치의학 · 치아 주위 방사선불투과성 병소 (표 손질 담당)

tbl_fmtcheck: `RAD PTO: 표 8 → 8 · 줄바꿈만 19칸 · 덧붙임 7칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)`
- 덧붙임 7칸 = 모두 `{n:…}` 표시를 닫고 다시 연 것(`} / {n:`)뿐 — 낱말 추가 0(DIFF_PTO.md 확인).

## 열마다 정한 기준
- 정리표 ①: '소견' = 사실마다 한 줄(cemental tear · osteosclerosis · cementoblastoma — `{n:…} / {n:…}`) · sclerosing osteitis 흐름(caries → PA lesion → sclerotic change)과 겹침 3 목록은 한 줄 그대로 · '판별 단서·짝' = ↔ 짝마다 한 줄(osteosclerosis 행) · '처치·의미·확인' = 사실마다 한 줄(COD · osteosclerosis · cementoblastoma).
- 정리표 ②: '판별' = 과잉치(하나) / odontoma(여러개) 두 줄 · '처치·의미' = sialolith duct / CT 두 줄 · 이미 ` / `로 나뉜 칸은 그대로.
- 목록 두 칸: ①②③ 목록(빌드가 나눔)·쪽 나열 — 그대로.
- 치근 주위 불투과상 5가지(행 = 갈리는 점): '치근·PDL'·'사진 소견'·'처치' 행의 여러 사실 칸을 사실마다 한 줄(COD 사진 쪽 나열·hypercementosis p.11/p.12처럼 짧은 나열은 그대로).
- 다른 사진으로 판별: '판별' 열 전 행 사실마다 한 줄(쉼표 한 문장인 과잉치 행·한 사실 행은 그대로) · 사진 열·쪽 열 그대로.
- 미맹출 치아 주위: '소견' 열 사실마다 한 줄 · '가르는 점' 열은 짧아 그대로.
- 치아와 관련 없는: 35자 넘는 두 사실 칸만(bone graft) · 짧은 칸 그대로.
- 상악동 쪽: 'sinus floor exostoses 무엇' 두 필기 두 줄 · 시험 칸 기출 칩마다 한 줄 · 📜 25 필기 인용(한 따옴표 안)은 그대로.
- N: 줄 · 표 제목 · H: · 행 차례 · `{f:}` · `{jb:}` · `[[…]]` 그대로.

## 내용 검토(2절)
- ① table_audit: PTO 칩 없는 기출 0 · 안 걸리는 카드 0 — 이 강의 기출 9문항(K03·K08·K09·K10·K13·K14·K15·K19·K24) 모두 칩 있음. `{jb:` 19 = 기준본 19.
- 연도 대조(lec_PTO.txt E: 줄 148·165·166·258·268·282·293·317·318): 표의 K10 22 땡시 · K13 21 땡시 · K14 21 땡시 — 맞음.
- ②③ 원고 E: 줄의 기출 답 뼈대(osteosclerosis·COD 두 칸 · sialolith 두 시기 위치관계 · AOT 여러가지 calcified · torus · retention pseudocyst ↔ periapical cyst · COF·osteoma 근거 없음)가 이미 표·N: 줄에 있음. 원고에 `{e:}` 없음 → 덧붙임 없음(RAD 12-08 재구성 — 줄바꿈만).
- ④ 틀린 칸: 없음.

## 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts RAD --check 통과 · tfig --check 표 칸 그림 86 ✗ 0 · R: 칸 수 = H: 칸 수(전 표) · 중괄호 짝 맞음 · `{jb:` 19 → 19.

## 메인 몫 · 사용자 확인
- 메인 몫: 없음.
- 사용자 확인: 없음.
