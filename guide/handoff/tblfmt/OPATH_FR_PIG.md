# FR — OPATH 표 검수 · 묶음 PIG · REQ (12-09 · 독립)

## 끝 출력(tbl_fmtcheck — 검수 손질 뒤)
- OPATH PIG: 표 8 → 8 · 줄바꿈만 33칸 · 덧붙임 11칸 · 새 행 0 · 새 표 0 · ✗ 3(바뀜 3 · 사라짐 0) — ✗ 3 = F의 ④ 바로잡음(근거 확인 · 통과)
- OPATH REQ: 표 8 → 8 · 줄바꿈만 32칸 · 덧붙임 0칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- 끝 검사: merge_parts --check 통과 · tfig --check ✗0(PIG 73 · REQ 8) · `{jb:` PIG 67 → 83 · REQ 12 → 12 · R: 칸 수 = H: 칸 수(전 표)

## 1. 덧붙임·✗ 대조 — 14건(통과 14 · 고침 0 · 뺌 0)
근거 = questions.md P01·P06·P07 머리줄·JB 답 · lec_PIG.txt 71행(jb=P03,P04,P07)·89행 E: P07 · 156행(jb=P06)·176행 E: P06 · 246·319·343·363행 E: P01 '25·24년' · 쪽 그림 PIGi/5.jpg(Blue/purple/red → blood, vascular lesion · hemorrhage (hematoma) · vessel-related (varix, vascular malformation, hemangioma..)) · PIGi/13.jpg(Minocycline (blue gray) · Hydroxychloroquine (gray or blue black) · Imatinib (dark brown)).
- `{jb:P07}` 9칸(전체정리표① 3행 · 색 지도 3행 · 혈액·혈관 비교표 기출 행 3칸) — P07 답의 세 병소 갈래와 행이 정확히 맞음 · 통과
- 혈액·혈관 표 N: 덧붙임 — 물음 글 'Benign lesion 중 Blue/purple/red의 느낌이 나는 병소들'·JB 답 'submucosal hemorrhagic lesion(petechiae, purpura, ecchymosis, hematoma), vessel-related lesions(varix or varicosity, vascular malformation or hemangioma)'·'p.6~11' 글자 그대로 · 통과
- `{jb:P06}` 색 지도 Minocycline·Hydroxychloroquine 2칸 + Imatinib '—' → {jb:P06}(✗) — P06 답 세 약물 = p.13 세 사진 · 통과
- 색 지도 N: 'Imatinib dark brown은 기출 칸 없음…' → 약물 3 = 25년 P06 답(✗) — 옛 글이 26판으로 틀려짐 · 답 철자 'hydroxychlorquinine' JB 그대로 · 통과
- 전체정리표① N: '5문항' → '7문항'(✗) — questions.md PIG 연결 7(P01~P07) · 통과
- P01 '24' → '25·24' N: 3곳 — questions.md '출제 25,24' · 통과

## 2. 줄바꿈 — 조각 전체 읽음(PIG 98줄 · REQ 85줄) · 되돌림 0칸 · 더 나눔 3칸 · 연도 맞춤 1곳
- 잘못 끊긴 줄·표시 짝 깨짐·괄호 안 끊김: 없음(F 손질 그대로 둠). Amalgam 표 '슬라이드 / — {n:필기}' 꼴은 F가 정한 열 기준이라 둠.
- 더 나눔:
  - PIG 전체정리표① 「Normal vs Lesional」 필기 칸: '… = 하방 혈관 증식 · 갈색·흑색 + … = Melanoma 의심' → ` / ` (정상 / 혈관 증식 / Melanoma 의심 세 판정이 한 줄씩 — 70자 넘는 한 줄에 판정 2개였음)
  - REQ 필수 임상 정보 5 표 '작성 내용 우수 예' 열 「2. 수술명」 · 「5. 임상진단」: p.16 예 / p.17 예 두 줄 — 같은 열 1·3·4행(F가 p.16 ↔ p.17로 나눔)과 꼴 맞춤
- 연도 맞춤(덧붙임 계열 · 낱말 추가만): PIG 전체정리표② 둘째 N: '24년 증례 다른 칸' → '25·24년 증례 다른 칸'(F가 같은 사유로 고친 N: 3곳과 맞춤 · questions.md P01 '출제 25,24')

## 3. 빠짐 재확인
- table_audit: PIG·REQ 모두 '칩 없는 기출 0'. 문항별 확인 — PIG P01~P07 모두 표에 칩 있음 · REQ Q01 있음 · B01·B03(BX 강의 문항 — 결과보고서 PAS 행에 참고 칩) 그대로.

## 남은 것(메인 몫·사용자 확인 — 고치지 않음)
- PIG 표 제목 「Amalgam tattoo vs Graphite tattoo — 24년 증례」: 문항이 25·24인데 #TBL 제목은 표시 닻이라 그대로 — 메인 판단(F와 같은 의견).
- lec_PIG.txt 156행 카드 태그 '기출 22'(jb=P06은 25년) · 350행 '기출 24'(P01 25·24) — 원고 태그 연도 갱신은 메인 몫(F 지적 확인).
