# F_CAD — ESTH4 표 손질 (CAD · CER) · 12-09

## 결과 (tbl_fmtcheck 출력 그대로)
- ESTH4 CAD: 표 8 → 8 · 줄바꿈만 24칸 · 덧붙임 1칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
  - 덧붙임 1칸 = 밀링 vs 3D 프린팅 표 '한계' 행 3D 프린팅 칸의 `{n:A · B · C}` → `{n:A} / {n:B} / {n:C}`(표시를 닫고 다시 엶 — 낱말 그대로)
- ESTH4 CER: 표 8 → 8 · 줄바꿈만 21칸 · 덧붙임 3칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)

## 끝 검사
- tbl_fmtcheck ✗ 0 (두 강의)
- `merge_parts.py ESTH4 --check` 통과
- 표마다 R: 칸 수 = H: 칸 수 · `{}` 짝 맞음
- `{f:` 없음(두 조각) → tfig 해당 없음
- `{jb:` 수: CAD 6 → 6 · CER 52 → 55(줄지 않음)
- table_audit: 두 강의 모두 '칩 없는 기출 0 · 안 걸리는 카드 0'(손질 전부터)

## 열마다 정한 기준
- 전체정리표(CAD) 핵심 열: 라벨이 여럿(DB=·DM=·NC= / DD=·DA=·CC=)이면 라벨마다 한 줄 · 슬로건 목록과 'built on …'은 갈라 둠 · 수치 묶음 뒤 다른 사실은 새 줄 · 35자 안쪽·짝(vs)은 그대로
- 전체정리표(CAD) 외울 열: 이미 ` / `로 나뉜 칸 유지 · 흐름(→) 앞 평가 목록 / 결과(→ DL은 …)를 나눔 · 수치 묶음끼리(Curing depth / 수축 → rescaling / support·layer·파장) 한 줄씩
- 전체정리표(CAD) 필기 열: 필기 사실마다 한 줄(목록 `A · B · C`와 흐름 →는 그대로)
- 전체정리표(CER) 외울·함정 열: 라벨(`castable = …`·`산화물 = …`)마다 한 줄 · 연도 나열은 시대 묶음 3줄 · 다른 연구·다른 수치 묶음은 새 줄 · 같은 종류 목록(Challenges 6·crack 7·원칙 5)은 한 줄 그대로
- 비교표: 칸 안 서로 다른 사실(공정 → 적응증 · 결정화 조건 → 성질 · 슬라이드 원문 3문장)만 나눔 · 수치 나열·제품 목록은 그대로 · 행 머리 열은 그대로
- N: 줄은 손대지 않음(덧말 하나 덧붙임만 — 아래)

## 덧붙인 것 (낱말 = 원고·JB 그대로)
1. CER 「Metal-ceramic vs All-ceramic」 대합치 마모(p.22) 행 기출 칸 `—` → `{jb:C14}(25 나열 — 대합치 마모가 심한 순: Feldspathic porcelain > Leucite-reinforced glass-ceramic > Lithium disilicate glass-ceramic)` — 근거: questions.md C14(출제 25) JB 답 그대로 · lec_CER.txt 286행 E: C14. (그 표가 바로 C14가 물은 p.22 내용인데 칩이 없었음)
2. CER 같은 표 수리·조정(p.23) 행 기출 칸 `—` → `{jb:C15}(25 서술 — PFM 전치부, silica based 전치부에서 incisal chipping 시 구강내 수리방법 → p.23 Repair with resin is possible)` — 근거: questions.md C15 문제 글 · lec_CER.txt 306·308행(p.23 "Tooth-supported metal-ceramic restoration — Repair with resin is possible").
3. CER 「코어별 비니어」 Core와의 결합 행 기출 칸에 ` / {jb:C13}(25 단답 — lithium disilicate 랑 zirconia core와 도재 결합 방식)` — 근거: questions.md C13 문제 글(25) · lec_CER.txt 196행 E: C13. 이 행 칸 글이 C13 JB 답과 글자 그대로인데 C08만 걸려 있었음.
4. CER 「치아 삭제량」 표 변형 대비 N: 끝에 ` · {e:{n:26 예고 '내년 국시 볼 때는 올세라믹 프렙하는 문제가 나올 수도 있다'}}(전부도재관 행)` — 근거: 같은 조각 전체정리표 '치아 삭제 원칙' 행의 같은 글 · lec_CER.txt 4·397행(p.33 26 필기). 삭제량 비교표에 26 예고가 없었음.

## 바로잡은 틀린 칸
- 없음

## 메인 몫·사용자 확인
- CAD는 기출이 K01(21 한중석) 하나뿐 — 26판 JB에도 윤형인 교수 CAD 문항 없음(questions.md 'CAD: K01') · 표 N:의 '윤형인 교수 기출은 아직 없음' 그대로 맞음.
- C15 JB 답의 '실란·접착제'는 CER 쪽에 없고 DIG 강의에 있다는 원고 메모(questions.md C15 요점) — 표에는 p.23 슬라이드 글만 넣음.
- 원고·annot에서 고칠 문제는 찾지 못함.
