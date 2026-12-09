# FR — IMPL4 표 손질 검수(PROG · SOFT) 12-09

## tbl_fmtcheck 끝 출력
- IMPL4 PROG: 표 11 → 11 · 줄바꿈만 51칸 · 덧붙임 10칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- IMPL4 SOFT: 표 10 → 10 · 줄바꿈만 11칸 · 덧붙임 11칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
  (F 때는 12/12였습니다. 아래 되돌림 2칸 가운데 1칸이 `{n:}`를 닫았다 다시 연 덧붙임 칸이었으므로 덧붙임이 1 줄었고, 다른 1칸은 줄바꿈만 칸에서 빠졌습니다.)

## 1. 덧붙임 대조 — 22칸(통과 22 · 고침 0 · 뺌 0)
- PROG R05 칩 4곳을 questions.md 2967줄(R05 · 출제 25,24 · JB 답 1) 원인 `screw loosening, poor passive fit, 교합간섭` · 2) 해결방법 (1)~(3) · 3) 예방 (1)·(2))과 원고 lec_PROG.txt E: 줄(원인 = p.83 Astra family · 해결 = p.71 세 줄 · 예방 = p.78·79)에 대조했습니다. 낱말과 연도(25·24)가 그대로이고 교합간섭은 같은 칸에 이미 '자료에 없음'으로 있습니다 → 4칸 통과.
- SOFT S04 '→ Mental Nerve, Inferior Labial Artery'는 questions.md 2211줄의 JB 답, 원고 lec_SOFT.txt E: S04와 글자가 같습니다. 이미 '📜 25 근거' 칸이라 RULES 14에 맞습니다 → 통과.
- 나머지(PROG 6칸 · SOFT 10칸)는 `{n:}`를 닫았다가 다시 연 것뿐이고, 낱말은 그대로입니다 → 통과.

## 2. 줄바꿈 — 두 조각 전체를 읽음 · 되돌림 2칸 · 더 나눔 0칸
- 되돌림(SOFT 전체정리표 ① '비글 실험' 함정 칸): `{n:Matrix = 뼈가 더 차오름} / {n:rete peg 더 명확}`로 나뉘어 있었습니다. 둘 다 Matrix 쪽 결과인 짝인데 둘째 줄이 주어 없이 남아, 원래대로 `{n:Matrix = 뼈가 더 차오름 · rete peg 더 명확}` 한 표시로 되돌렸습니다.
- 되돌림(SOFT 전체정리표 ② 'FGG vs sCTG' 핵심 칸): 네 줄로 나뉘어 'Disadvantage …' 줄이 어느 이식인지 떨어져 있었습니다. 이식마다 한 줄인 `FGG Advantage … · Disadvantage … / sCTG Advantage … · Disadvantage …`로 되돌렸습니다(장단점 짝).
- PROG는 51칸 모두 짝·흐름이 갈리지 않았습니다. 표시 `{ }` 짝, 괄호, 같은 열 꼴도 맞아 그대로 두었습니다. 합병증 6 표의 원인·예방·처치 열과 기계적 3 표의 해결방법 열(Reamer / Ranch / Electrical 단계)이 그 예입니다.
- 일부러 나누지 않은 칸이 있습니다. PROG '디자인 — 그래프'(Cylinder vs Screw 짝)와 SOFT '<Periodontium>' 라벨 나열은 그대로 두었습니다. SOFT 'Soft tissue extension 2)'의 Short Summary도 '라벨: 값' 꼴이라 한 줄로 두었습니다.

## 3. 빠짐
- table_audit 'IMPL4' PROG · SOFT 칩 없는 기출 0. R01~R05와 S01~S04가 모두 `{jb:}`로 표에 걸려 있습니다. 연도는 questions.md의 '출제'와 같습니다(R01 24 · R02 24 · R03 23 · R04 20 · R05 25·24 · S01 23·20 · S02 23 · S03 22·21·19 · S04 25).

## 4. 끝 검사
- merge_parts --check 통과 · R: 칸 수 = H: 칸 수(어긋남 0) · 줄마다 `{ }` 짝 맞음
- `{jb:`: PROG 62 → 66 · SOFT 11 → 11 · `{f:}` 없음(tfig 대상 아님)

## 남은 것 · 메인 몫
- 없습니다.
