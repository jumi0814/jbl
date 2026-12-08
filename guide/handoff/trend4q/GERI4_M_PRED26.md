# M_final GERI4 (단계 final)

묶음: P1 = SYS PER BIO · P2 = PRO DEN
## 명령
1. pred_merge GERI4 PA1 PA2 --dry → 통과(옛 문항 보존 ✓139) → 실제 병합: 블록 139 → 140 표기(pred.txt에 이미 merge1 반영분이 있었음 · 이번 병합은 PA 최신본으로 다시 씀 · @블록 140 = SYS41 PER33 BIO27 PRO19 DEN20 중복 Q 0)
2. 검사 전부 다시: work/GERI4/pred26/M_final_checks.txt (pred_dump는 안 함)
   - pred_check ✗0 △1(DEN 상자 16 · 답 번호 15) · build4 exit0(예상 활성 139 · 보관 1 · 상/중/하 40/71/28 · 그림 13 · 그림빵 4) · link_audit ✗0 △0 · fmt_audit PASS(의심 8) · check_lec 통과 · scan_render 결함 0 · check_eyears 0건
## 예상 전 → 후
- 전(prep 기준): 블록 132 (활성 131 · 보관 1) → 후: 활성 139 · 보관 1(DEN x=1) · 상40 중71 하28
- 강의별 활성(상/중/하): SYS 41(10/22/9) · PER 33(12/17/4) · BIO 27(8/10/9) · PRO 19(5/11/3) · DEN 19(5/11/3)+보관1
## 남은 △
- pred_check DEN 줄 370 상자 16개 · 답 번호 15개
- fmt_audit 형식 단서 없음 8(P05 D01 D02 D03 D04 R05 R06 R08 — 기출 문항, 예상 아님)
## 사용자 확인 모음
- PER T/F 보기 6: 교과서('숙주 반응 변화') vs 슬라이드 p.17 McAthur('방어기전 변화 없음')가 갈림 — 뒤집은 판이 나오면 교과서 기준 F로 할지
- B11·B12 25 전용 하 2개(이재일 은퇴·26 덱 밖) — 불필요하면 x=1
- 25 조영단 T/F 5(ARA)가 26에 그대로 나올지 불확실 — 덱 문장 T/F로만 냄
- DEN Tooth exposure 상 → 중 한 개로 낮춤(되돌리려면 why 한 줄)
