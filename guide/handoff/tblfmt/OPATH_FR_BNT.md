# FR_BNT — OPATH 비치성 악골종양(BNT) 표 검수 보고 (12-09 · 독립)

`tbl_fmtcheck`(다시 돌림): OPATH BNT: 표 10 → 11 · 줄바꿈만 62칸 · 덧붙임 7칸 · 새 행 0 · 새 표 1 · ✗ 0(바뀜 0 · 사라짐 0)

## 1. 덧붙임·새 표 대조 — 14건(덧붙임 7칸 + 새 표 7행): 통과 14 · 고침 0 · 뺌 0
- 덧붙임 7칸(26 전체정리표 골종·골육종·골수종 Case · 골육종 vs 연골육종 Case · 버킷 vs 골수종 Case · Simple vs ABC 필기 풀이 2): 더한 글자는 모두 `}`·`{n:`뿐(표시를 닫고 다시 엶) — DIFF `+ } ‖ {n:`와 칸 글을 하나씩 봄 · 낱말 그대로 · 통과.
- 새 표 「전체정리표 📜 25 기출 근거 ③ 옛 Inflammation of Jaw」 7행: 칸마다 원고 `tools/opath/lec_BNT.txt` 274–300 줄(=·E·M)과 글자 대조 → 모두 원고 글 그대로. 슬라이드 글은 INF 쪽 텍스트층(work/OPATH/mat/251017_24_이재일_Inflammation_of_Jaw/t/) p.4 · 12 · 17 · 22 · 23 · 24 · 30 · 31 · 40 · 41과 대조 → 맞음(p.4 진행 목록 · p.17 Inflammation of the medullary cavity…/Follows dentoalveolar infections or trauma/Tooth motility · p.23 Ludwig · p.24 필기 '기도를 확보' · p.30 dry socket · p.31 Treat offending tooth · p.40-41 89%·63%·86%).
  - 연도·id: questions.md 머리줄 '출제'와 맞음 — J01·J02·J03·J04 = 24 · J05 = 22,21,20,19 · J07 = 19,16 · J08 = 출제 칸 빔(→ '연도 미상' · 원고 290) · J09·J10 = 25. J06(INFX 연결)은 넣지 않은 것 맞음.
  - ★ 칸의 짧은 말 가운데 J09 '동요도 · 발열 · 구취'는 원고 E: 줄 인용이 아니라 문제 글(치아의 동요도와 발열과 심한 구취)을 줄인 말 — 문제 낱말 그대로라 둠(N: 줄 '시험 열 글 = 정리본 끝 묶음 ⭐ 줄 그대로'는 대체로 맞음).
  - 자료에 없는 약어·사실 없음 · 쪽 칩 src [[INF:n]] 10개 = 원고가 쓰는 보조 키.

## 2. 조각 전체 읽기(141줄 · 표본 없이) — 되돌림 0칸 · 더 나눔 0칸
- 26 전체정리표: 열마다 꼴 같음(조직 기원 = '기원 · 정의' 한 줄 + 사실마다 · Case = 영상 / 조직 필기) · `{e:{n:…}}` 짝 맞음 · 괄호 안 끊김 없음.
- 짝 비교표 4개 · 25 ①·② · 거대세포 · Simple vs ABC · FD vs COD: 짝·흐름(→ · ↔ · vs)이 갈린 줄 없음 · 낱말 하나만 남은 줄 없음 · 70자 넘는 한 줄에 사실 3개 이상인 칸 없음(Cherubism 외울 첫 줄 '7세 · angle & ramus · Bilateral & symmetric · eye upturn' ≈ 60자 = 같은 열 Simple bone cyst '나이 · 부위 · 성별' 줄과 같은 꼴 — 둠).
- 새 표: ★ 칸 칩마다 한 줄 · 함정 칸 '도식 빈칸: … → granuloma · abscess'는 한 흐름이라 나누지 않음(맞음).
- 칸마다 `{}`·`()` 짝 맞음(스크립트로 확인).

## 3. 빠짐 한 번 더
- questions.md BNT 연결 27문항(T01–T18 · J01–J05 · J07–J10) 모두 이 조각에 `{jb:}` 있음 · table_audit '칩 없는 기출 9'(J01·J02·J03·J04·J05·J07·J08·J09·J10) 모두 새 표로 걸림.

## 4. 끝 검사
- tbl_fmtcheck ✗ 0 · `merge_parts.py OPATH --check` 검사 통과 · `tfig.py --check` 표 칸 그림 110 ✗ 0 · `{jb:` 75 → 94(줄지 않음) · 표마다 R: 칸 수 = H: 칸 수.

## 남은 것 · 메인 몫
- Osteoid osteoma 행(25 ① 표)의 `{r:1cm 이하}/ In or near`·`85%가 30세 이전/ 남성이` — 원문 빈칸 없는 `/`라 화면에서 줄이 안 됨. ` / `로 바꾸면 tbl_fmtcheck가 '/' 글자 빠짐으로 ✗ — 이 검수에서도 그대로 둠(F와 같은 판단). 메인이 고칠지 판단.
- 새 표는 sum=1 전체정리표(이 강의 전체정리표 3 → 4) · 25 전용 행만이라 RULES 14 안 — build 뒤 `check_25only.py` 확인은 메인 몫.
