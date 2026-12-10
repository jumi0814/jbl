# UR_MMA — OMS2 MMA 독립 검수(최진영 25 임시본 · 26 수업 표에 없음)

읽음(표 담당 보고와 따로): 조각 work/OMS2/parts/tables_MMA.txt 전부(표 8). 시작할 때 기준본 work/OMS2/tblfmt/before/tables_MMA.txt와 diff로 비교해 같음을 확인했고, DIFF_MMA.md도 '바뀜 0'이었음. 그 밖에 읽은 것은 아래와 같음.
- questions.md: 강의별 연결에서 'MMA:'가 비어 있음. 같은 축인 OSA 강의 O04(24·23·21·18)·O06(23)·O08(22·20)·O10(20·18)의 머리줄을 확인함
- guide/prof/최진영.md: OMS2는 서술 27 · 단답 10 · 넘버링 6이고, 객관식·T/F·빈칸·그림은 0. '단답'으로 판정된 문항도 답은 목록임
- pred.txt @MMA 블록 22개
- 원고 lec_MMA.txt L407·L420-441(CFD 2015)
- 쪽 그림 MMAi/60.jpg(Read)

## 1. 다섯 물음 다시 판정
| 물음 | 판정 |
|---|---|
| 1 기출 답이 한 자리에 있나 | 충분. 이 강의에는 기출이 없음. OSA 쪽 축은 이렇게 걸려 있음: O04는 ① 'OSA 수술 두 갈래' 행 한 칸. O08은 ① 'Phased Surgery 도식' 행과 phased·primary·UPPP 표. O06은 '적응증 vs 금기증' 표이고, N: 줄이 답 'Failure of Phase I surgery'를 p.8 목록과 구별해 줌. O10은 같은 표의 Fujita 행. 흩어진 축은 없음 |
| 2 교수 꼴에 맞나 | 충분. 서술·나열·단답 꼴이고, 목록 칸은 '이름 + 개수 + ①②③'으로 되어 있음. 객관식이 없으니 '옳음 ↔ 틀림' 표는 필요 없음 |
| 3 통합해서 한눈에 보이나 | 충분. 전체정리표 ①②가 p.1-78을 다 덮음. 시험 축은 비교표 6장이 맡음(적응·금기, 단계 수술, 외모, 증례 술식, STO, 논문). 새 총정리표를 만들면 ①의 '외울 목록·수치' 열이나 논문 표와 축이 같아져 베낌이 됨 → 만들지 않음 |
| 4 헷갈리는 짝이 나란히 있나 | 충분. 이런 짝이 이미 나란히 있음: Rationale 4 / 7 / Primary 3 / UPPP 3, Fujita·PAS 9mm 방향, Open↔Acute, 서양↔동양, Con·Rot·Seg |
| 5 탈 대비가 되나 | 거의 충분. 한 칸만 비어 있었음. 예상 '중'(p.60) 'MMA-ASSO가 무엇의 줄임말인지'의 답(풀이 이름)이 표 어디에도 없었음. 표에는 'MMA-ASSO = effective treatment option'만 있었음 → 덧붙임 1 |

최종 판정은 **덧붙임 1칸**(새 표 0 · 새 행 0). 과목 메모에 따라 더 늘리지 않음.

## 2. 검수가 더한 것
- 표 'MMA 효과 논문 — 무엇을 보여 주나', 행 **Kim … Choi 2015**(p.60), 열 '대상·방법'의 칸 끝에 ` / conventional MMA vs modified MMA with {r:anterior segmental setback osteotomy (MMA-ASSO)}`를 붙임.
  - 근거 1: 원고 lec_MMA.txt L427 `- Objective: conventional MMA vs modified MMA with {r:anterior segmental setback osteotomy (MMA-ASSO)}.`와 글자·표시가 같음
  - 근거 2: 쪽 그림 MMAi/60.jpg Objective 줄의 "conventional maxillomandibular advancement (MMA) and modified MMA with anterior segmental setback osteotomy (MMA-ASSO)"와 낱말 단위로 대조해 맞음
  - 쓸모: 줄임말·풀이 이름을 묻는 단답 꼴, 그리고 'conventional과 modified를 비교한 연구' 서술 꼴(pred @MMA p.60 '중')에 이 칸 하나로 답할 수 있게 됨

## 3. 표 담당이 더한 것 대조
표 담당이 더한 것은 0이라 대조할 것이 없음. 대조 1(검수가 더한 칸) — 통과 1 · 고침 0 · 뺌 0.

## 4. 읽기
같은 열이 같은 꼴인지, 줄바꿈이 맞는지 확인함. 덧붙인 칸도 ' / ' 한 줄에 사실 하나임. 열 7개 이하이고, 12행을 넘는 표는 ①(13행) 하나인데 이는 기존 표라 손대지 않음.

## 5. tbl_fmtcheck(끝)
```
OMS2 MMA: 표 8 → 8 · 줄바꿈만 0칸 · 덧붙임 1칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
```
merge_parts --check: 검사 통과(쓰지 않음).

## 6. 메인 몫 · 사용자 확인
- 메인 몫: tables_MMA 조각에 덧붙임 1칸 → merge_parts로 합친 뒤 build4를 돌림. 원고·annot에서 틀린 곳은 찾지 못함.
- 사용자 확인: MMA는 26 수업 표에 없는 25 임시본 강의라 표 8장을 그대로 둠. 26 자료가 오거나 범위에서 빠지면 그때 다시 봄.
