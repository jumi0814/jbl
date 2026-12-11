# R_HIDE — 12-11 강의 숨김 (보고)

사용자 원문(12-11): "강의목록에서 내가 각과목마다 특정 강의자료를 숨김처리할 수 있게끔 해줘! 그냥 강의목록 상의 숫자 카운팅및 보여지는 방식에서 작년에 비해 완전히 바뀐 강의자료 같은 경우 이전 작년 강의자료 정리본을 완전히 숨김처리하기 위해서 하는거니까 이건 간단한 업데이트"
(예: 영상(RAD) — 26 새 덱 '두경부 영상해부학 1·2'가 생겨 25 강의 'CT 정상 구조물'·증례 3개를 목록에서 치움)

## 화면 동작
- **숨기는 곳 두 군데(같은 관리 상태)**
  - 과목 메뉴(왼쪽·폰 메뉴) '강의 N' 줄 오른쪽 작은 단추 **숨김 관리**('과목 바꾸기 ▾'와 같은 꼴) → 강의 줄마다 **[숨기기] / [보이기]**(숨긴 줄은 흐리게·취소선) → **완료**.
  - 과목 홈 '강의' 절 머리 오른쪽 **숨김 관리**(머리 줄 글자 링크) → 강의 카드 자리에 같은 목록(강의마다 토글) → **완료**. 둘 중 어디서 켜도 두 곳이 같이 관리 상태.
  - 누를 때마다 알림 '숨겼어요 — <강의> (기록은 그대로)' + [되돌리기].
- **되돌리기**: 메뉴 강의 목록 끝·과목 홈 강의 절 끝 **'숨긴 강의 n ▸'**(보관된 예상문제 접힘과 같은 꼴) → 펼치면 이름 + **[다시 보이기]** · 0개면 줄 없음 · 펼침은 다시 그려도 기억.
- **모두 숨김**: 메뉴 '강의 — 모두 숨김' · 과목 홈 '강의 — 모두 숨김' + 접힌 줄.
- **숨긴 강의 주소로 직접**(옛 링크·↩·JB '📖 정리본' 칩): 화면은 그대로 열리고 강의 머리 아래 한 줄 '숨긴 강의 — 강의 목록·개수에서 빠져 있어요 [다시 보이기]'.
- **지금 보던 강의를 숨기면** 과목 홈으로.
- 폰 393: 메뉴(☰)·과목 홈 모두 같은 기능 · 터치 크기 44px(pointer:coarse).
- 도움말(?) 표에 '강의 숨김' 한 줄.

## 저장 키
- `lhide.<S>` = `{강의키: 숨긴 때(ms)}` — 강의 북마크 `lbm.<S>`과 같은 꼴·같은 규칙(4Q 저장 정체성 NS 안 — shell에 저장 이름 글자를 새로 쓰지 않음).
- 기기 동기화 SYNCK(과목 묶음) · 두 기기에서 다 바뀌면 항목(강의)마다 3방향 — 한쪽에서 다시 보인 강의는 보인 채 · 백업 합치기 = 합집합(lbm·done과 같음) · 공부 기록 STUDY · SUBKEY · BAKSIG · 저장 공간 분류 'mk'에 들어감.
- 다른 창·기기에서 바뀌면 storage 알림으로 메뉴·과목 홈이 바로 다시 그려짐.

## `p.lect` 쓰는 곳 — 바꿈/그대로
| 곳 (shell.html) | 바꿈/그대로 | 까닭 |
|---|---|---|
| 과목 메뉴 강의 줄·'강의 N'(navSubj) | 바꿈 | 목록·수 |
| 과목 홈 강의 카드(subjHome lecs)·강의 절 머리 수 | 바꿈 | 목록·수 |
| 강의 바로가기 칩(공부 순서 아래 jump) | 바꿈 | 목록 |
| 과목 머리 '강의 N'(hero hlead) | 바꿈 | 수 |
| ★ 강의 북마크 줄(lbmRow) | 바꿈 | 목록 |
| 다음 강의(nextOf → nextHTML·nextLine) | 바꿈 | 숨긴 강의 건너뜀 |
| 이어서·시작(resumeTarget)·최근(resOk) | 바꿈 | 숨긴 강의로 안 보냄 |
| JB '강의' 거르기 칸(jbBar #flec) | 바꿈 | 강의 고르기 |
| 예상·N제 '강의' 거르기(predBar) | 바꿈(자동) | 목록(ids)을 따라감 |
| 공부 달력 강의 고르기(calLecOpts) | 바꿈 | 고른 강의가 숨긴 것이면 그 하나만 남김 |
| Ctrl K(qjIndex) | 바꿈 | 강의·탭·카드 항목 |
| 과목 검색 결과(SIDX 루프) | 바꿈 | 색인은 그대로, 결과에서 숨긴 강의 몫(r.d·r.lk) 뺌 — 과목 예상·N제·비교표 색인 항목은 `data-lk` 싸개로 강의를 앎 |
| 과목 예상문제(predOrd·predN) | 바꿈 | '완전히 숨김' |
| 최종 N제(finOrd·finN) | 바꿈 | 숨긴 강의에 걸린 N제 문항도 뺌 — **사용자 확인 1** |
| 비교표(tblN·tblAllHTML) | 바꿈 | '완전히 숨김' |
| 그림빵(gbAll·gbHas·강의 칸·메뉴 수) | 바꿈 | '완전히 숨김' |
| ★ 카드 모아 보기(cbmHTML)·메뉴 수(cbmN) | 바꿈 | 목록·수가 같게 |
| 허브 '내 강의목록'(hbmList·hbmN·과목 줄 '강의 n') | 바꿈 | 목록·수 |
| 시험 계획 남은 카드(subjProg) | 바꿈 | 분모·분자에서 뺌(강의별 per는 그대로) |
| 넘버링 'JBL 이 과목' 강의 메뉴·불러오기 창 강의 칸(num.js — host `vlect`) | 바꿈 | 강의 고르기 |
| 강의 찾기 find(openDoc·docName·sname·lmFix·hstat·retFrom·numLEC·nmLecGo·nmDeco·nxGo·goCard·lpopOpen·Flash links·go·where·resLab·5147·ux2L) | 그대로 | 주소·이름 — 숨긴 강의도 열림 |
| 팩 등록 정렬(register)·isStub·docTabs | 그대로 | 데이터 |
| JB 문제·기출 한눈표·기출 대장(p.order·sumall·ledger) | 그대로 | 실제 기출 |
| JB 거르기의 o.lec(그 강의 기출 탭) | 그대로 | 강의 안 화면 |
| finHead by | 그대로 | 이미 거른 문항만 셈 |
| 표시 색인 AMAP·aidIdx·ATXT·lecAlias·marks(5855~5865) | 그대로 | 형광펜·빈칸 복원·옛 aid 잇기 — 기록 |
| 정리표 이전 sumMig | 그대로 | 기록 이전 |
| 내 표시 묶음(6069) | 그대로 | 사용자 기록 모아 보기 |
| lastLec 기록(5802) | 그대로 | 기록 |
| 강의 북마크 토글(lbmToggle) | 그대로 | 기록 |
| 넘버링 강의 배정 lectures()·sortPY(num.js) | 그대로 | 넘버링 데이터 |

## 검사
- `tools/sync_common.py` sync check OK(17 사본) · `tools/rehub.py` 통과 · `tools/num/build_num.py --check` OK(num.js 바꿈 → build_num 뒤 OK).
- 새 검사 `tools/tests4/q_hide.py` — RESULT PASS(1280: ①~⑧ 전부 · 393: ①④⑧). RAD에서 HNA(25 'CT 정상 구조물')+FRAC(예상 3 — 예상 수가 줄어드는지 보려고) 숨김: 메뉴 '강의 21'→'강의 19' · 카드 21→19 · 예상 299→296(목록 296장, 숨긴 몫 0) · JB 176 그대로 · 다음 강의 TDI→HC2(HNA 건너뜀) · 새로고침 유지 · 다시 보이기 → 원래대로 · 숨긴 주소 열림+안내 · OMS2 그대로 · 심은 mk·lbm·ann 키 그대로 · 모두 숨김 줄 · 콘솔 오류 0.
- 회귀(tests4) 전부 RESULT PASS: q_links · q_pos · q_sync · q_backup · q_store · q_ident · q_isolation · q_timer · q_fmt · q_stub · q_crawl(1280) · q_crawl(`JBL_CRAWL_VW=393`).
- 스크린샷(직접 확인): `work/_tmp/hide1211/nav_manage_1280.png`·`nav_manage_393.png`(관리 상태 메뉴) · `home_fold_1280.png`·`home_fold_393.png`(과목 홈·메뉴 '숨긴 강의 2 ▾' 펼침).

## 사용자 확인이 필요한 것
1. **최종 N제**: 숨긴 강의에 걸린 N제 문항도 뺐음('완전히 숨김'에 맞춤). 시험 직전 묶음이라 그대로 두길 원하면 finOrd·finN의 `!H[...]` 두 곳만 되돌리면 됨.
2. **JB 문제 화면의 '강의' 거르기 칸**: 숨긴 강의는 칸에서 빠짐(기출 카드 자체는 '모든 강의'로 그대로 보임).
3. 과목 홈 '진행률'·허브 과목 표 진행은 JB 기출 기준이라 숨김과 무관(그대로).

## 메인이 복사할 파일(docs/는 메인에서 rehub로 다시 만듦 — 뺌)
- `tools/cons/shell.html` + 사본 16개(`tools/{oms1,impl,anat,geri,pharm,esth,oms2,cons4,impl4,anat4,hins,geri4,pharm4,rad,opath,esth4}/shell.html` — 또는 메인에서 `tools/sync_common.py`)
- `tools/num/num.js`(→ `tools/num/build_num.py`로 docs/num)
- `tools/tests4/q_hide.py`
- `tools/SPEC.md`('12-11 강의 숨김' 절 — 끝에 더함)
- `guide/정리본_원칙.md`(7-2b 'Ctrl·⌘ K' 줄 아래 한 줄)
- `guide/handoff/num1210/R_HIDE.md`(이 파일)
- 피드백 원문은 메인 작업본 `guide/피드백기록.md` 406줄에 이미 있음(워크트리엔 없어 건드리지 않음).
