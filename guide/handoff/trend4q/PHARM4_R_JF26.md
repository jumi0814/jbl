# REPORT_PHARM4_jb26 — PHARM4 26판 JB 그림 조각(JF · 12-08)
범위: tools/pharm4/jb_crops.json(맡은 id 줄만 — 다른 줄 그대로) · 빌드 tools/pharm4/build4.py만
단계: [x] 1 dump [x] 2 검수·fix [x] 3 빌드 [x] 4 검사 — 끝

## 맡을 id
- ① R_JB26·R_JR26 그림 문항 표 = LA03·LA04·GR05·GR15·GR16(모두 26판 답(해설) 쪽 표 그림 · 문제 쪽 그림 0)
- ② 빌드 뒤 팩 '쪽 전체로' 안내 = 0(전·후)
- ③ front_auto front[] ∩ jb_crops = LA03(앞면 26판 14쪽 · 옛 조각 25판 10쪽) → 26판으로 옮김. 나머지 jb_crops 항목(DI19·GR08·LA12·XE01·XE09)은 앞면이 26판으로 안 옮김(front[]에 없음) — 그대로
- ④ 글층에서 열 잃은 답 표 = ①과 같은 표들(26판 글층엔 표가 아예 없음 — 그림으로만) → a 조각으로 해결

## 결정(jbfig --dump 자동 결과 + 26판 쪽 그림 14·25·26 직접 봄 · 조각 다시 잘라 한 장씩 Read)
| id | 판-쪽 | 종류 | 상자 | 결정 |
|---|---|---|---|---|
| LA03 | 26-14 | a | [55,680,462,892] | 표 10-9 표면마취제의 종류 — 답 benzocaine 보임 → a만 · 옛 25판 10쪽 상자 대신(앞면 판과 같게) · 잘림 없음 |
| LA04 | 26-14 | a | [464,316,876,512] | 표 4-16 유효농도 — 해설 1)·2) 근거(자동이 못 찾음) → a · 잘림 없음 |
| GR05 | 26-25 | a | [50,528,458,1084] | Table 48-1(빨간 상자 = 답 근거) — 자동 '안 쓰인 그림'(앞 줄 '해설:')을 GR05에 → a · 제목·각주까지 |
| GR15 | 26-25 | a | [458,388,878,696] | Drugs·Direction of change 표(Isoproterenol Decreased 빨강 = 답) — 자동 상자 그대로 맞음 → a |
| GR16 | 26-26 | a | [48,56,460,372] | Enzyme·Pregnancy-induced change 표(25쪽 3번 해설이 26쪽 머리로 이어짐) — 자동 상자가 머리 경고 줄·오른 단 해설 글을 물고 표 3줄만 → 고침 · a |
- 모두 "fix": true + note · q 조각 0(문제 조각에 답 글자 0 — 해당 없음)

## 빌드·검사
- build4 rc0 · ⭐ 다뤄지지 않은 []·연결 안 된 []·없는 문항 [] · 잠금 215 새로 0 (work/PHARM4/jb26/chk/JF_build4.txt)
- 팩 카드 JB 그림(답): LA03 407×212 · LA04 412×196 · GR05 408×556 · GR15 420×308 · GR16 412×316(상자 크기와 같음 = 26판 조각)
- `grep -c '버튼에서 쪽 전체로' docs/packs/PHARM4.js` = 0 · '🖼 그림 문항' 안내 = DI19·XE01(nofig absent — 기존 결정, 26판 쪽 아님)
- 빌드가 함께 바꾼 파일: docs/packs/PHARM4.js · docs/index.html · tools/num/lib_jb.json(build4 산출 — 메인 확인)
- 기존 파일 사본: work/PHARM4/jb26/jb_crops.before.json
