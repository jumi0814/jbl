# F PTL — RAD 임상영상치의학 · 치아 주위 방사선투과성 병소의 영상감별진단 (표 손질 담당)

tbl_fmtcheck: `RAD PTL: 표 10 → 10 · 줄바꿈만 13칸 · 덧붙임 2칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)`
- 덧붙임 2칸은 표시를 닫고 다시 연 것뿐(증례 #25 `{u:…} / {u:…}` · Periapical abscess `{n:…} / {n:…}`) — 낱말 추가 0(DIFF_PTL.md 확인).
- 이 조각은 이미 ` / `로 나뉜 칸이 많아(12-08 재구성) 덜 나뉜 칸만 손질.

## 열마다 정한 기준
- ① 투과상 지도·판독 축: '해당 병소' = 병소마다 한 줄(margin · trabecular pattern · PDL·lamina dura 행 — `{n:…}(병소)` 덩어리 하나씩) · '뜻·판단' = 증례 #25/#43/#47 필기 한 줄씩(다음 검사 행) · `정상 = … / 병소 = …`·`있음 = … / 없음 = …` 라벨 값 나열은 한 줄 그대로 · 치근 주위/치관 주위 목록은 낱말 나열이라 그대로.
- ② 정상 구조물·증례: '26 필기 소견' = 환자 정보 / 주소 / 영상 소견 한 줄씩(#25 · #43 같은 꼴) · 판단·다음 검사 = → 흐름이라 그대로.
- ③ 치근단 투과상: 'margin·trabecular pattern' = 사실 하나에 한 줄(abscess · simple bone cyst · 수술 자국 같은 꼴) · '크기·주변' = simple bone cyst 두 사실 나눔 · PDL 칸(연결/→ 흐름)·↔ 짝 칸은 그대로.
- ④ 소아·치아 모양 이상: 이미 짧거나 나뉨 — 그대로(기출 답 `periapical rarefaction #35 · dens evaginatus …`는 JB 답 꼴 그대로).
- ⑤ 종양·악성·치관 주위: '감별·함정' = malignancy 행 필기 짝 / 기출 감별점 두 줄 · ameloblastoma '기출 = …' 라벨 값 나열은 그대로.
- 치근단 감별 비교표: 'trabecular pattern·margin' = ③과 같은 기준(abscess · simple bone cyst · 수술 자국 나눔).
- 정상 구조물 vs 병소 비교표: '26 필기 소견' = 사진 단계(파노라마 / IO · 파노라마 / CT)마다 한 줄(#25 · #43) · 35자 안쪽 칸 그대로.
- 얌전 vs 공격적 vs 악성 · 소아 치아 비교표: 짧거나 한 문장 — 그대로.
- 치관 주위 감별표: '기출 답 꼴' dentigerous 칸 = 23 답 / 25 같은 진단 다른 사진 두 줄.
- N: 줄 · 표 제목 · H: · 행 차례 · `{f:}` · `{jb:}` · `[[…]]` 그대로.

## 내용 검토(2절)
- ① table_audit: PTL 칩 없는 기출 0 · 안 걸리는 카드 0 — 26판 새 25 문항 K25(dentigerous cyst)·K26(simple bone cyst)도 칩 있음. `{jb:` 71 = 기준본 71.
- N: 줄 연도 대조(questions.md 머리줄): K18 20 · K06 22·21 · K26 25 · K07 22·21 · K04 23 · K12 21 · K20 20 · K02 23 · K25 25 · R10 22 · R11 21 — 맞음.
- ②③ 원고 lec_PTL.txt E: 줄(62·84~87·107~109·126·140·158·174·204~210·226~229·242~243행)과 대조 — 기출 답 뼈대(periapical cyst ↔ NPC · simple bone cyst ↔ benign tumor 치근흡수 · malignancy 주위 sclerotic change 없음 · pericoronitis ↔ dentigerous cyst · 파노라마 → periapical radiography)가 이미 표에 있음. 원고에 `{e:}` 없음. 분명히 빠진 것 없음 → 덧붙임 없음(RAD 12-08 재구성 — 줄바꿈만).
- ④ 틀린 칸: 없음.

## 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts RAD --check 통과 · tfig --check 표 칸 그림 79 ✗ 0 · R: 칸 수 = H: 칸 수(전 표) · 중괄호 짝 맞음 · `{jb:` 71 → 71.

## 메인 몫 · 사용자 확인
- 메인 몫: 없음(원고·annot에서 고칠 것 발견 못 함).
- 사용자 확인: 없음.
