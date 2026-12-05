# R_MOVE — OPATH 이재일 강의 기출 → 26 오규영 강의(12-05 · 구조 담당)

지시문 guide/handoff/OPATH_MOVE_BRIEF.md · 사용자 12-05 "OPATH 이재일 교수 강의의 기출문제는 오규영 강의로 옮겨놓되 …". 대응표 자세히 = work/OPATH/move/MAP.md.
상태: **끝**(대응표 · 옮기기 · 빌드 · 검사) — rehub·커밋·브라우저는 하지 않음(메인 몫).

## 1. 대응표(문항 19 → 새 강의)
| 새 강의 | 문항 | 카드 | 26 근거 |
|---|---|---|---|
| IMM 면역매개점막질환 9 | N03(20·19) | Pemphigus Vulgaris(p.25-28) — `jb=N03` | 있음(보통 ⭐ — 'intermediate cell' 낱말만 26에 없음) |
| | N02(22) | Epidermolysis Bullosa Acquisita(p.32 cf. 유전성) — `jb=N02` | 일부(26 cf. 유전성 + 📜 [[MUC2:34]]) |
| | M01·M05·M02·M06 | 끝 묶음 📜 'White Sponge Nevus · Leukoedema'(쪽 0) | 없음 — 📜 [[MUC1:13]]·[[MUC1:20]]·[[MUC1:19]] |
| | M03·M04·M07 | 끝 묶음 📜 'Peutz-Jeghers Syndrome · Hypohidrotic Ectodermal Dysplasia · Pachyonychia Congenita'(쪽 0) | 없음 — 📜 [[MUC1:37]]·[[MUC1:10]]·[[MUC1:25]] |
| INFX 감염성 구강점막질환 3 | N01(24) | Acute Primary Herpetic Gingivostomatitis(p.8) — `jb=N01` | 있음(보기 4) 면역억제만 26에 글 없음) |
| | N04(20 · C 참고) | Tuberculosis(p.25-26) — `jb=N04` | 일부(결핵 p.26 · 헤르페스 p.8 · 매독 p.27 — lymphoma·SCC 근거 없음) |
| | J06(22·21·20·16) | Bacterial Infections — Bacteria(p.22-23) — `jb=J06` | 이름만(p.23 분류표) + 📜 [[INF:27]] |
| BNT 비치성 악골종양 7 | J01·J02·J05 | 끝 묶음 📜 'Dentoalveolar Infection → Osteomyelitis → Cellulitis'(쪽 0) | 없음 — 📜 [[INF:4]]·[[INF:17]]·[[INF:22]] |
| | J04·J08·J07 | 끝 묶음 📜 'Condensing Osteitis · Alveolar Osteitis'(쪽 0) | 없음 — 📜 [[INF:31]]·[[INF:12]]·[[INF:30]] |
| | J03 | 끝 묶음 📜 'BRONJ'(쪽 0) | 없음 — 📜 [[INF:40]] [[INF:41]] |

- 합: IMM 9 · INFX 3 · BNT 7 / 26 근거 있음 2 · 일부 3 · 📜만 14.
- 📜 카드(새로 5장 — IMM 2 · BNT 3): `@G 📜 25 기출 근거 — …` 묶음 · 쪽 칸 `0`(+ 태그 '기출 참고 …' → 카드 머리 '올해 자료 없음') · 본문은 `>` 한 줄 · 🔑 JB 답 뼈대 · ⭐ 📜 줄 · ⚡ JB 답·해설 뼈대만(25 덱 본문은 옮기지 않음). 기존 26 카드에는 ⭐ 줄과 머리 `jb=`·태그 '기출 NN'만 더함(구조 그대로).
- 📜 줄 24(check_25only · 줄 기준) = BNT 14(옛 7 + 새로 J 7) · IMM 8(M 7 + N02) · INFX 1(J06) · OPMD 1(O02 — [[MUC1:14]]·[[MUC1:20]] 칩이 25 보조 키가 되어 ⚠ 꼬리를 📜 꼴로).

## 2. 고친 파일(tools/opath/)
- `assemble.py`: G의 M·N·J 19줄 강의 키 → IMM·INFX·BNT(id·tier·블록 그대로 — jb_lock '새로 잠금 0 · 글자 바뀜 없음') · `LK_PROF`에서 MUC1·MUC2·INF 줄 뺌 · `PROF_Q = {'J08': '이재일'}` 새로(연도 없는 J08이 강의 연결 교수 오규영으로 보이지 않게 — 옮기기 전과 같게).
- `subject.py`: `LEC_ORDER`에서 MUC1·MUC2·INF 뺌(강의 20 → 17) · LECMAP 그 세 키는 25 쪽 그림 보조 키로 남김 · `IMG_ALIAS` += MUC1 → IMM · MUC2 → IMM · INF → BNT · `PROF_LEC['이재일']` = IMM·INFX·BNT · `YEAR_PROF`의 MUC1·MUC2·INF 줄 → `YEAR_PROF_Q` 문항별 17줄(옛 값 그대로 이재일 · 옛 '뺀 해' INF 21·20·19·16은 '-' — 강의 연결 교수가 오규영이 되어서, BNT 20 이전과 같게) · `TIERS['A']`·`PROF_NOTE` 이재일·오규영 · `TREND_NOTE['오규영']`(26 새로 맡은 강의·옮겨 온 범위 = 첫 출제 → 예고·강조 말고는 꼴 불확실 · 옛 이재일·윤혜정·홍성두 축 참고).
- `annot.txt`: 19블록 — 머리 `lec=` 새 키(IMM · INFX:8·23·26 · IMM:25·32 · BNT) · 📜만 14블록은 v=part + K ⚠ '26 덱에는 이 주제가 없음 …' + 쪽 글을 '25 이재일 자료 p.n'·'25 슬라이드 n'·'25 필기'로 · N01·N02·N03·N04·J06 다섯 블록은 26 덱 기준으로 다시 씀(26 쪽 칩 + 26에 없는 칸은 '26 자료에 없음 — 25 기출 근거' + 25 칩) · JB 답 글자는 손대지 않음 / 다른 블록 글귀 8곳(B04·I01·I05·O02의 '구강점막질환(1)·(2)'·'MUC2' 낱말)만 지금 구성으로.
- 원고: `lec_IMM.txt`(@TIP 꼬리 · `!` 옛 이재일 강의 기출 줄 · PV·EBA 카드 ⭐·jb= · 끝 묶음 📜 카드 2) · `lec_INFX.txt`(`!` 줄 · p.8 헤르페스 카드 N01 주 ⭐·jb= · 결핵 카드 N04 주 ⭐·jb= · 세균 분류표 카드 J06 📜 ⭐·jb=) · `lec_BNT.txt`(@TIP 꼬리 · `!` 줄 · 끝 묶음 📜 카드 3) · `lec_OPMD.txt`(O02 ⭐ ⚠ 꼬리 📜 꼴 · 공부 전략·⚡ 한 줄의 '구강점막질환(1)' 낱말) · `lec_PIG.txt`(M03 짧은 ⭐·공부 전략의 '주 카드' 낱말) · #LEC 자료 칸에 25 보조 파일 이름(IMM·INFX·BNT).
- `lec_MUC1.txt`·`lec_MUC2.txt`·`lec_INF.txt` → `work/OPATH/move/old/`로 옮김(git 기록에도 남음 — 되돌리기: 세 파일을 tools/opath/에 돌려놓고 subject.py LEC_ORDER·assemble G를 `old/subject_before.py`·`assemble_before.py`대로).
- `tables.txt`: k=MUC1 8 · k=MUC2 6 · k=INF 8 = **22개 지움**(115 → 93 · 사본 `old/tables_<KEY>.txt`·`tables_before.txt`) + 다른 표 글귀 5곳(IMM·OPMD·PIG 표의 옛 강의 이름).
- `pred.txt`(1128줄 그대로 — 지운 블록 0): 옛 82블록 → 새 키 아래로. **활성 13**(26 쪽으로 답 근거 바꾼 것 2 = INFX N01 꼴 그대로 · IMM 천포창 vs 유천포창 비교 / JB 대비 11 = pr 중 · t '… · 26에서 빠짐 · JB 대비' · 25 칩 — IMM 4 · BNT 6 · INFX 1) · **보관 69**(x=1 · why '보관 — … · 25 전용 — 26 자료에 없음' — IMM 37 · INFX 8 · BNT 24 · 그 가운데 4개는 '25 문장 판 — 26 같은 축 활성 있음(겹침)'). 예상 aid는 문제 글 기준이라 그대로(채점·★ 이어짐). 기존 활성 2블록(IMM b=N03,B04 · INFX b=N01)의 t·why '다른 강의' 낱말만 '옛 이재일 기출 축'으로.
- 조각: 다른 담당이 아직 parts를 건드리지 않은 것(전부 06:04 판)을 확인하고 `split_parts.py OPATH --force`로 지금 tools에서 다시 나눔 + 옛 키 조각 9개(annot·tables·pred × MUC1·MUC2·INF) 지움(사본 old/) → `merge_parts.py OPATH --check` 통과 · .stamp = 지금 tools. `dump_review.py OPATH`도 다시(work/OPATH/review — 89문항).

## 3. 빌드·검사(마지막 판)
- `build4.py`: 끝 · '⭐로 다뤄지지 않은 연결 기출 []' · '연결 안 된 현 교수 기출 []' · '없는 문항 []' · JB id 잠금 90 · 새로 잠금 0(글자 바뀜 없음) · ⭐ 구조화 147/148(남은 1 = J08 연도 미상 — 옮기기 전에도 같았음) · 예상 활성 277 · 보관 99 · JB 카드 → 예상 칩 69문항(옮기기 전 70 — 빠진 1 = M07) · 🔑 180자 초과 IMM 0 · BNT 1(옛 것).
- `check_lec.py OPATH` ✗0(📜 카드 5장에 '· # 소제목·- 항목 없음'·빨강 % 안내 — 올해 강의 없는 'Past exams only' 카드와 같은 꼴) · `link_audit.py OPATH` ✗0 · △1(옛 것 — INFX '미출제'인데 b=X02 · '최근 해 예상 연결 없음' 0) · `check_years.py` 의심 0 · `check_eyears.py` 0 · `check_yearprof.py` ✗0 △0(강의 14 · 문항 예외 21) · `pred_check.py` ✗0 △0 · `check_25only.py` (a) 0 · 📜 줄 24 · 25 보조 키에 INF·MUC1·MUC2 · `fmt_audit.py` PASS · `check_abbr.py` 새로 걸린 약어 없음.
- 그림 파일: docs/packs/img/OPATH 강의 쪽 596 → 561장(더 인용되지 않는 MUC1·MUC2·INF 쪽 35장을 빌드가 지움 — 인용하면 다시 생김).

## 4. 끊기는 기록(사용자 11-04 '그냥 지움' — 배포 보고에만)
- 강의 3개(구강점막질환(1) 카드 18 · (2) 15 · Inflammation of Jaw 19 = 카드 52장)의 형광펜·빈칸·✓(이해함)·★ 카드·메모 창(강의 키) · ⚡ 플래시카드 기록(M: 80 + 76 + 95 = 251줄) · 정리표·비교표 22개의 표시.
- 이어지는 것: JB 문항 19개의 채점·★·넘버링(문항 id 그대로) · 예상 82블록의 채점·★(aid 그대로 — 보관 69는 화면에서 숨음).
- 강의 틀·과목 홈: 강의 수 20 → 17 · 강의별 기출 수 IMM 5 → 14 · INFX 3 → 6 · BNT 10 → 17.

## 5. 지시문과 다르게 한 것 · 못 정한 것(메인이 볼 것)
1. **예상 11개를 보관하지 않고 'JB 대비'로 남김**(지시문 6 ②는 '26에 근거 없으면 x=1'): 전부 보관하면 24년 문항 M01·M04·J02·J04에 `link_audit` '최근 해 예상 연결 없음' △가 4개 생김(CLAUDE.md 검증 '△ 0') → RULES 14 c ⑤ 꼴(BNT T01·T05 예상과 같게)로 기출 축마다 대표 하나만 pr 중으로. 필요 없다고 보면 그 11블록 머리에 `x=1`만 붙이면 됨(그러면 △ 4).
2. **📜 카드 5장**: 지시문 1대로 강의 끝 `@G 📜 25 기출 근거` 묶음에 만들었음(RULES 14 a의 '25 전용 카드는 만들지 않음'과 다름 — 26 덱에 가까운 카드가 없는 14문항을 도입 카드·골종 카드에 몰아넣지 않으려는 지시문 쪽을 따름). 규칙에 '옮겨 온 옛 교수 기출 묶음(쪽 0)' 예외 한 줄이 필요할 수 있음.
3. **표 22개는 지시문대로 모두 지움** — 그 가운데 '24년 객관식 4문항 — 틀린 보기 ↔ 바른 슬라이드 글'(옛 MUC1)·'24년 객관식 4문항 — 보기 ↔ 슬라이드'(옛 INF)·'BRONJ 논문 수치'처럼 줄마다 기출 칩이 걸린 표는 RULES 14 a 표 규칙(기출 칩 행은 됨)으로 IMM·BNT 아래 되살릴 수 있음(사본 old/tables_MUC1·INF.txt) — 사용자 12-05 '표만 보고 공부'와 닿아 있어 표 담당(OPATH_TBL_BRIEF)에게 넘길지 메인 판단.
4. M07(pachyonychia congenita 21·18)만 활성 예상 0(옛 블록 오답 보기가 기출과 무관한 25 쪽 내용).
5. 옛 '뺀 해' INF 21·20·19·16(J05·J06·J07)의 출제 교수 = '-'로 둠 → 과목 홈 교수별 경향에서 이재일 출제 횟수가 그만큼 줄어듦(guide/prof/이재일.md 표의 `*` 해 — 프로필 글은 고치지 않음).
6. 고치지 않은 것(맡은 파일 밖): guide/과목노트_OPATH.md · guide/prof/오규영.md·이재일.md의 강의 키(MUC1·MUC2·INF) 글 · work/OPATH/pred26/TREND_OPATH.md · subject.py 맨 위 옛 주석('모든 강의 = 25 파일 임시본').
7. 오규영 교수 예상(첫 출제 — 알아서 뽑기)은 순위 담당(PR_RANK_BRIEF 4절) 몫 — 지금 IMM·INFX·BNT 활성 예상의 pr은 옮긴 13개 말고 그대로.
