# UR_SMI — ESTH4 Esthetic smile(백승학 · 25 임시본) 표 보강 독립 검수 (12-10)

읽음: 조각 tables_SMI.txt 전부(표 11) · DIFF_SMI.md · U_SMI.md · lec_SMI.txt 195-265 · questions.md S01 머리줄(출제 25,24,23,22,20 · 백승학) · pred.txt @SMI 14문항 · 쪽 그림 Read 4장(p.18 · 21 · 22 · 26).

## 1. 낱말 대조(더한 것 전부 = 덧붙임 2칸)
| # | 자리 | 더한 글 | 근거 | 판정 |
|---|---|---|---|---|
| 1 | 8 component 표 · 1 행 · 슬라이드 요점 끝 | `→ 다음 쪽 Causes of gummy smile 4(p.22)` | p.22 Read — 제목 'Causes of gummy smile' · 1)~4) 넷 · p.19-21('1. Incisor and Gingival Display') 바로 뒤, p.23('2.') 앞 · lec 205-212 | 통과 — '다음 쪽'은 쪽 차례만 말하고 component 1의 하위라고 짓지 않음 |
| 2 | 같은 표 · 4 행 · 슬라이드 요점 끝 | `Guideline for Setting of the Smile Arc (Insignia) 3 · Br. Position Deep bite {r:4.5–5.5mm} · Open bite {r:6.5–7.5mm}(p.26)` | p.26 Read — 제목 글자 그대로 · ● 3개 · '- Br. Position: Deep bite : 4.5–5.5mm / Open bite: 6.5–7.5mm' · lec 251-255 · {r:} = 원고 255·261줄 표시 | 통과 — 제목이 Smile Arc라 4 행 자리 맞음 |

대조 2(통과 2 · 고침 0 · 뺌 0). 연도·id 더한 것 없음(기존 {jb:S01}만).

## 2. 다섯 물음 다시 판정(표 담당 말을 믿지 않고)
1. 기출 답 한 자리: S01(25·24·23·22·20 — 이름 8 나열)이 8 component 표 Component 열(순서 1~8 · 6번 JB 표기 Occlusal frontal plane 병기)과 전체정리표 한 칸에 모임 — 예.
2. 교수 꼴: 넘버링 이름 나열(내용 쓰지 마 — p.1·18·46) → 번호·이름 열 그대로 맞음. 예상 상 3(칸 빈칸 · 그림빵 p.18 · 설명 → 이름)도 Component·사진 표시·슬라이드 요점 열로 바로 답함.
3. 통합: 강의 축 = 8 component 하나 → 이번 덧붙임으로 component 1·4의 따로 떨어진 쪽(p.22 · p.26)까지 한 표에서 이어짐. 8번 → Gingival margin discrepancies · Missing papilla 연결도 이미 있음.
4. 헷갈리는 짝: 6번 낱말 순서 · 2-4 ↔ 1-2 mm · Posed ↔ Spontaneous · 5) Slow forced eruption ↔ 6) Slow intrusion · Korean ↔ Caucasian — 기존 표·N: 줄에 나란히.
5. 탈 대비: 기출 없는 카드 전부 전체정리표 행 · 예상 중(목록 4·3·7·3, 수치 빈칸 2-4/1-2/4.5–5.5/6.5–7.5/0.5-0.75)은 각 비교표·component 표에 있음.
→ 판정 **덧붙임(표 담당 그대로)** · 새 표 0이 맞음 — 총정리표를 만들면 전체정리표와 같은 component 축을 베끼게 됨. 빠진 통합 표 없음 → 검수가 더한 것 0.

## 3. 읽기
- 덧붙인 두 칸 모두 ` / `로 끝에 붙어 같은 칸 다른 줄들과 같은 꼴(요점 · 쪽 번호 괄호) · 칸 줄 수 3·2 — 2~5줄 안.
- 표 11 · 새 표 없음 — 행·열 한도 해당 없음.

## 4. 끝 검사
```
ESTH4 SMI: 표 11 → 11 · 줄바꿈만 0칸 · 덧붙임 2칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
```
merge_parts.py ESTH4 --check: 검사 통과.

## 5. 메인 몫
- 원고·annot 틀린 곳 찾지 못함.
- (작은 것) 8 component 표 머리 src에 [[SMI:22]] · [[SMI:26]]이 없음 — 칸 글에 (p.22)·(p.26)이 있어 충분하나, 쪽 칩을 원하면 #TBL 줄 src 끝에 더할 수 있음(#TBL 줄은 닻이라 검수가 손대지 않음).
- build4 · table_audit(빌드 뒤) · 26 자료가 오면 SMI 표 전면(RULES 14).

## 6. 사용자 확인
- SMI는 해마다 같은 한 문제(8 component 이름) — 새 총정리표를 일부러 더하지 않음. 'component별 세부 목록·수치 한 장'을 따로 원하면 새 표 1개로 만들 수 있음.
