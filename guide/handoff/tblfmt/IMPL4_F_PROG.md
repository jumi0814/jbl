# F — IMPL4 표 손질(PROG · SOFT) 12-09

## 결과 (tbl_fmtcheck 그대로)
- IMPL4 PROG: 표 11 → 11 · 줄바꿈만 51칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- IMPL4 SOFT: 표 10 → 10 · 줄바꿈만 12칸 · 덧붙임 12칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)

끝 검사: merge_parts --check 통과 · R: 칸 수 = H: 칸 수(두 조각 어긋남 0) · 줄마다 `{ }` 짝 맞음 · `{jb:` PROG 62 → 66 · SOFT 11 → 11 · `{f:` 없음(tfig 대상 아님).

## 열마다 정한 기준
- 전체정리표 '핵심(슬라이드)': 다른 장·다른 소제목(예: Fractures mechanism in Astra family / 임플란트-지대주 연결 부위 / Two piece abutment fracture · Primary / Secondary stability · 위치 / 기구 / 결과)은 ` / ` · 같은 종류 목록(합병증 이름 · 키트 이름 · 장 목차)은 한 줄 유지.
- '외울 목록·수치': 번호 단계(1. 2. 3.)·수치 짝(High / Low · 출혈 24% / 투약 중지)·술식 단계(Reamer / Ranch tightening / Electrical ejection)마다 한 줄 · `라벨: 값 · 값`(O ring 문제점 · Short Summary · Bisphosphonates)과 대비 짝(machined vs rough · <1-2% · 최근 <0.3%)은 한 줄.
- '함정·구별': 필기 `{n:}`이 사실 둘 이상을 감싼 곳은 닫고 다시 엶(낱말 그대로) · 한 줄 흐름(→)은 그대로.
- '★ 시험'·'시험': 기출 칩마다 한 줄(이미 그런 꼴은 그대로).
- 비교표(합병증 6 · 기계적 3 · 나사 풀림 · 골유착 · 골 소실 · 보철물 · Food impaction · ARP/ARA · membrane/matrix · FGG+V/PBM · APF/FGG/fenestration · FGG/sCTG · Part 3): 한 칸 사실 둘 이상이면 ` / ` — 같은 열은 같은 꼴(합병증 6 표 원인·예방·처치 열 · 기계적 3 표 해결방법 열 · 필기 풀이 행 양쪽 열).
- 손대지 않음: 첫 칸 · N: 줄 · Bisphosphonate 표 · Table 3(VD) · Food impaction 통계 표 · 35자 안쪽 칸 · 괄호 안.

## 덧붙인 것
### PROG
- ① 기출 연결(R05 — 26판 25년 칸 9번 'Abutment screw fracture 원인·해결방법·예방법' (24’, 25’) · questions.md 머리줄 '출제 25,24')이 기계적 합병증 비교표 두 곳에 칩이 없었음 → 덧붙임(근거 = 원고 tools/impl4/lec_PROG.txt 349줄 E: · 374줄 E:):
  - '기계적 합병증 3' 표 Abutment screw fracture 행 원인 칸: `{jb:R05} 원인 screw loosening, poor passive fit = p.83 Astra family`(원고 349줄 글자 · JB 답 원인 낱말 그대로)
  - 같은 행 시험 칸: `{jb:R05} 서술(25·24) — 원인·해결방법·예방법`
  - '나사 풀림·파절' 표 예방 행 시험 칸: `{jb:R05} 3) 예방 (1)·(2)`(원고 374줄)
  - 같은 표 '해결 — 부러진 경우' 행 시험 칸: `{jb:R05} 2) 해결방법`(원고 349줄 — p.71 세 줄)
- 나머지 덧붙임 6칸 = 필기 표시 닫고 다시 엶(`}` `{n:`)뿐 — 낱말 추가 없음.
- 26 강조 3곳(p.64 2.5mm 유격 · p.139 나사형태 · p.52 디자인)은 이미 표에 있음 · table_audit 칩 없는 기출 0 · 연도(R01 24 · R02 24 · R03 23 · R04 20 · R05 25·24) questions.md와 같음.

### SOFT
- ② 기출 답 뼈대: 전체정리표 ① 'Soft tissue extension 1)' ★ 칸 {jb:S04}(25 김성태) 뒤에 답 `→ Mental Nerve, Inferior Labial Artery`(JB 답 글자 그대로 · 원고 lec_SOFT.txt 123줄 E: · 6줄 — 이미 '📜 25 근거' 표시가 붙은 칸이라 RULES 14 그대로).
- 나머지 덧붙임 11칸 = 필기 표시 닫고 다시 엶뿐.
- 26 강조 p.18(연조직이 완전히 커버)은 이미 표에 있음 · 연도(S01 23·20 · S02 23 · S03 22·21·19 · S04 25) questions.md와 같음 · 칩 없는 기출 0.

## 바로잡은 틀린 칸
- 없음.

## 메인 몫 · 사용자 확인
- 메인 몫: 없음(원고·annot에서 고칠 것 못 봄).
- 사용자 확인: 없음.
