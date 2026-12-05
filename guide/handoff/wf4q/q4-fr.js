export const meta = {
  name: 'q4-fr',
  description: '4Q 전면 검수(사용자 12-05 "fable로 쫙 검토 개선") — 과목마다 준비 → 강의 묶음별 검수·고침(연동 · 기출 해설·주변부 · 예상 ↔ 교수 경향 · 정리본 가독성) → 통합·검사',
  whenToUse: '4Q 과목 전면 검수(args = "CONS4,IMPL4"처럼 과목 목록 — 차례대로)',
  phases: [
    { title: 'Prep', detail: '통합 담당(sonnet) — build4·split·dump_review' },
    { title: 'Review', detail: '강의 묶음마다 검수 담당(세션 모델 = fable) — 동시 2명' },
    { title: 'Merge', detail: '통합 담당(sonnet) — merge_parts·build4·검사' },
  ],
}
const SUBJ = [{"sid": "OMS2", "dir": "oms2", "ko": "구강악안면외과학 2", "groups": [[{"key": "OSA", "kind": "25", "prof": "최진영"}, {"key": "AES", "kind": "26", "prof": "양훈주"}], [{"key": "MMA", "kind": "25", "prof": "최진영"}, {"key": "CMP", "kind": "기출참고", "prof": "서병무"}, {"key": "FG", "kind": "기출참고", "prof": "최진영"}, {"key": "RHN", "kind": "기출참고", "prof": "최진영"}, {"key": "LOAD", "kind": "기출참고", "prof": "한정준"}]]}, {"sid": "CONS4", "dir": "cons4", "ko": "임상치과보존학", "groups": [[{"key": "IRR", "kind": "26", "prof": "손원준"}, {"key": "SFA", "kind": "26", "prof": "이우철"}], [{"key": "SFB", "kind": "26", "prof": "이우철"}, {"key": "TEMS", "kind": "26", "prof": "금기연"}]]}, {"sid": "IMPL4", "dir": "impl4", "ko": "치과임플란트학", "groups": [[{"key": "AUG", "kind": "26", "prof": "명훈"}, {"key": "COMP", "kind": "26", "prof": "서미현"}, {"key": "PAST", "kind": "기출참고", "prof": ""}]]}, {"sid": "ANAT4", "dir": "anat4", "ko": "임상두경부해부학", "groups": [[{"key": "HN", "kind": "교과서", "prof": "방강미 · 이승표"}], [{"key": "LL", "kind": "기출참고", "prof": "방강미"}, {"key": "UL", "kind": "기출참고", "prof": "장미숙"}, {"key": "SPL", "kind": "기출참고", "prof": "방강미"}, {"key": "MH", "kind": "기출참고", "prof": "명훈"}]]}, {"sid": "HINS", "dir": "hins", "ko": "의료전달체계와 건강보험", "groups": [[{"key": "HSYS", "kind": "26", "prof": "송영하"}, {"key": "INS", "kind": "26", "prof": "송영하"}], [{"key": "MED", "kind": "26", "prof": "송영하"}], [{"key": "BEM", "kind": "26", "prof": "한동헌"}], [{"key": "NHI", "kind": "25", "prof": "한동헌"}], [{"key": "BLAW", "kind": "26", "prof": "송영하"}], [{"key": "INF", "kind": "26", "prof": "한동헌"}], [{"key": "QUA", "kind": "26", "prof": "한동헌"}], [{"key": "AIDS", "kind": "26", "prof": "한동헌"}], [{"key": "HOS", "kind": "26", "prof": "한동헌"}, {"key": "PRAC", "kind": "25", "prof": "송영하"}, {"key": "EXT", "kind": "기출참고", "prof": "외래교수"}, {"key": "OHL", "kind": "기출참고", "prof": "김현덕"}]]}, {"sid": "GERI4", "dir": "geri4", "ko": "노인치과학", "groups": [[{"key": "SYS", "kind": "26", "prof": "조영단"}], [{"key": "PER", "kind": "26", "prof": "이용무"}]]}, {"sid": "PHARM4", "dir": "pharm4", "ko": "임상치과약물치료학", "groups": [[{"key": "DS", "kind": "26", "prof": "조영단"}, {"key": "SED", "kind": "26", "prof": "서광석"}], [{"key": "LA", "kind": "26", "prof": "김우진"}], [{"key": "HOR", "kind": "26", "prof": "노상호"}, {"key": "ANX", "kind": "기출참고", "prof": "이윤실"}, {"key": "XE", "kind": "기출참고", "prof": "이윤실"}]]}, {"sid": "RAD", "dir": "rad", "ko": "임상영상치의학", "groups": [[{"key": "JUS", "kind": "26", "prof": "조규동"}, {"key": "IMP", "kind": "26", "prof": "이삼선"}], [{"key": "PER", "kind": "26", "prof": "허민석"}, {"key": "PTL", "kind": "26", "prof": "허민석"}, {"key": "PTO", "kind": "26", "prof": "조규동"}], [{"key": "DL", "kind": "26", "prof": "이원진"}, {"key": "FRAC", "kind": "기출참고", "prof": "이원진"}], [{"key": "GAI", "kind": "26", "prof": "이원진"}], [{"key": "TRL", "kind": "26", "prof": "조규동"}, {"key": "MIX", "kind": "26", "prof": "허민석"}, {"key": "CTMR", "kind": "26", "prof": "조규동"}]]}, {"sid": "OPATH", "dir": "opath", "ko": "임상구강악안면병리학", "groups": [[{"key": "BX", "kind": "26", "prof": "윤혜정"}, {"key": "REQ", "kind": "26", "prof": "오규영"}], [{"key": "IMM", "kind": "26", "prof": "오규영"}, {"key": "OPMD", "kind": "26", "prof": "윤혜정"}], [{"key": "MUC1", "kind": "25", "prof": "이재일"}, {"key": "INFX", "kind": "26", "prof": "오규영"}], [{"key": "MUC2", "kind": "25", "prof": "이재일"}, {"key": "INF", "kind": "25", "prof": "이재일"}], [{"key": "SOFT", "kind": "26", "prof": "오규영"}, {"key": "BNT", "kind": "26", "prof": "오규영"}, {"key": "GCL", "kind": "25", "prof": "홍성두"}], [{"key": "ODT", "kind": "26", "prof": "오규영"}, {"key": "CYS", "kind": "25", "prof": "홍성두"}], [{"key": "PIG", "kind": "25", "prof": "윤혜정"}, {"key": "HEMA", "kind": "기출참고", "prof": "황상미"}, {"key": "TRF", "kind": "기출참고", "prof": "김형석"}, {"key": "CHEM", "kind": "기출참고", "prof": "이경훈"}]]}, {"sid": "ESTH4", "dir": "esth4", "ko": "심미치과학", "groups": [[{"key": "CER", "kind": "26", "prof": "조준호"}, {"key": "MCP", "kind": "26", "prof": "여인성"}], [{"key": "RBR", "kind": "26", "prof": "여인성"}, {"key": "LAM", "kind": "26", "prof": "여인성"}, {"key": "CAD", "kind": "25", "prof": "윤형인"}], [{"key": "DIG", "kind": "25", "prof": "최순영"}, {"key": "RPD", "kind": "25", "prof": "곽재영"}], [{"key": "PER", "kind": "25", "prof": "이용무"}, {"key": "SMI", "kind": "25", "prof": "백승학"}]]}]
const PICK = typeof args === 'string' ? args.replace(/[^A-Za-z0-9,]/g, '').split(',').filter(Boolean) : (args && args.sids) || []
if (!PICK.length) throw new Error("args = 'CONS4,IMPL4'처럼 과목 목록")
const HM = `저장소 /home/user/jbl. 파이썬 .venv/bin/python. 보고는 한국어. 지시문 = guide/handoff/Q4_MAIN_BRIEF.md(통합 담당 — 글 내용은 고치지 않음 · 그 '금지' 그대로). 최종 답 = schema(ok = 막힘 없음 · summary = 그 BRIEF '돌려줄 것' 꼴 전체).`
const MS = { type: 'object', properties: { ok: { type: 'boolean' }, summary: { type: 'string' } }, required: ['ok', 'summary'] }
const FS = { type: 'object', properties: { done: { type: 'boolean' }, fixes_link: { type: 'integer' }, fixes_annot: { type: 'integer' }, fixes_pred: { type: 'integer' }, fixes_notes: { type: 'integer' }, mem_changed: { type: 'integer' }, hub_items: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['done', 'fixes_link', 'fixes_annot', 'fixes_pred', 'fixes_notes', 'mem_changed', 'hub_items', 'summary'] }
async function pool(thunks, k) { const res = new Array(thunks.length).fill(null); let i = 0; const w = async () => { while (i < thunks.length) { const j = i++; try { res[j] = await thunks[j]() } catch (e) { res[j] = null } } }; await Promise.all(Array.from({ length: Math.min(k, thunks.length) }, w)); return res }
async function main(s, step, tag, extra, ph) {
  const r = await agent(`${HM}
과목 ${s.sid}(tools/${s.dir}/ · ${s.ko}). 단계 '${step}'. 보고 파일 work/${s.sid}/main/M_${tag}.md. 이번 일 = 4Q 전면 검수(12-05 — 이미 배포된 강의를 검수 담당이 고침) · 강의 = ${s.groups.map(g => g.map(L => L.key).join(' ')).join(' / ')}.
${extra || ''}`, { label: `main:${s.sid}:${tag}`, phase: ph, model: 'sonnet', schema: MS })
  if (r == null) throw new Error(`main ${s.sid} ${tag}: 결과 없음(한도·오류) — resume`)
  if (!r.ok) throw new Error(`main ${s.sid} ${tag} 막힘: ${r.summary.slice(0, 400)}`)
  return r
}
const fr = (s, g) => `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어.
4Q 전면 검수(사용자 12-05 — guide/피드백기록.md 맨 아래 12-05 줄 원문을 먼저 읽음). 과목 ${s.sid}(tools/${s.dir}/ · ${s.ko}) 강의 묶음: ${g.map(L => `${L.key}(${L.kind === '기출참고' ? '올해 강의 없는 기출 참고 키 — 안내 카드' : L.kind === '25' ? '25 임시본 — 26 자료가 오면 다시 씀' : L.kind + ' 강의'} · ${L.prof})`).join(' · ')}.
이 강의들은 작성 → 독립 검토(자료 쪽 이미지 대조) 2~3회 → 다듬기 → QA를 거쳐 이미 배포된 판이다. 이번 일은 다시 쓰기가 아니라 **시험 직전에 이 사이트로 공부하는 학생 눈**으로 한 번 더 훑어, 찾은 것을 그 자리에서 고치는 것.
먼저 읽기: .claude/skills/jbl-update/RULES.md 0·2~11·14절(최종형 — 문서끼리 다르면 이 파일) · work/${s.sid}/pred26/TREND_${s.sid}.md에서 이 강의 교수 절 · guide/prof/<교수>.md(있으면) · QA.md는 필요할 때 그 항목만.
맡은 파일(이 파일만 고침): tools/${s.dir}/lec_<KEY>.txt · work/${s.sid}/parts/{annot,tables,pred}_<KEY>.txt (KEY = ${g.map(L => L.key).join(' · ')} — 조각이 없는 키는 그 종류 블록이 없는 것).
읽기 전용: work/${s.sid}/review/questions.md(이 강의 문항의 JB 원문·판본·확정 연도) · 쪽 이미지 work/${s.sid}/lec/<LECMAP 폴더>/<n>.jpg(폴더 = tools/${s.dir}/subject.py LECMAP) — **모든 쪽을 다시 읽지 않는다**(앞 회차가 전 쪽을 대조함): 의심 가는 사실·빠진 내용 확인·보강 근거·그림이 맞는 카드에 있는지 볼 때만 그 쪽을 읽음(여러 장이면 한 응답에 Read 여러 개).

볼 것(강의마다 차례대로):
① 연동 — 기출 ↔ 정리본 카드 ↔ 예상
 - 이 강의 JB 문항마다: annot 머리 lec=<KEY>:<쪽>이 그 내용을 실제로 다루는 카드의 쪽인지 · 그 카드에 그 문항 ⭐ 줄(E: <id> | …)이 있고 ⭐ 글이 그 문제의 물음·답과 맞는지(다른 문제의 답·연도가 붙지 않았는지) · 카드 머리 jb=와 E: id가 어긋나지 않는지 · 한 문항이 여러 카드에 걸리면 가장 맞는 카드가 대표인지.
 - 예상문제의 b=<JB id>·[[KEY:쪽]] 칩·f= 그림 쪽이 맞는 문항·쪽을 가리키는지.
② 기출 카드(annot)만 보고도 시험 대비가 되는지 — 문항마다
 - K(🎯 요점)가 '왜 이 답인지 + 외울 것'을 그 문제 꼴대로 주는지(객관식 = 선지마다 ○×와 이유 · 서술·넘버링 = 쓸 항목 · 빈칸 = 그 칸과 같은 문장의 다른 칸) · JB 답이 자료와 다르거나 부족하면(v=diff·part) 시험에 무엇을 쓰면 되는지 한 줄.
 - N(주변부)이 **이 문제가 '탈·변형'으로 바뀌어 나올 때 물을 것** — 같은 슬라이드·같은 표의 다른 칸/행 · 바로 옆 쪽의 목록 · 짝 개념 · 그 교수가 다른 해에 낸 꼴 — 을 자료 문장(쪽 표기)으로 갖고 있는지(RULES 10). 얇거나 K의 되풀이뿐이면 그 쪽 이미지를 보고 보강.
 - 교수 경향(TREND)이 짤 위주면 '그대로 외울 답'이 먼저 보이게 · 탈·변형 위주면 주변부를 두껍게.
③ 예상문제(pred)가 26 담당 교수의 출제 경향에 맞는지(RULES 11 · 14 c ⑥ · TREND · 교수 프로필)
 - 형식(객관식 '옳은/옳지 않은'·빈칸·서술·단답·그림 보고 답하기)과 보기 수·함정 꼴이 그 교수 실제 기출 꼴·비율과 맞는지 · 우선 상의 근거(why 첫머리)가 실제로 성립하는지(성립하지 않으면 중으로) · 기출 축마다 변형이 1개 이상 있는지 · 직전 2년 기출 축이 빠지지 않았는지.
 - 문제·답이 자료와 맞고 답이 하나로 갈리는지 · 'JB 그대로'를 다시 낸 문항 0 · 답·why에 내부 문항 id 0.
 - 빠진 축(26 새 표·목록·수업 강조 쪽·기출 쪽 옆 칸인데 예상 0)이 보이면 새 문항을 그 강의 조각 끝에 더함(RULES 11 꼴 · 자료 쪽 이미지 확인 뒤). 옛 문항은 Q 글자를 되도록 두고 A·why·pr만 고침(Q를 바꾸면 머리에 oid=<옛 aid> — RULES 11 · 기준 work/${s.sid}/pred26/pred_before.json).
④ 정리본이 읽기 쉽고 이해되게 짜였는지(26 강의 = 꼼꼼히 · 25 임시본·안내 카드 = 틀린 것·읽기 막히는 것만)
 - 카드 순서·분류(@G)·소제목이 강의 흐름대로 '틀 → 디테일'로 읽히는지 · 한 카드에 주제가 둘 이상 섞였거나 같은 내용이 두 카드에 되풀이되면 정리(카드를 합치거나 나눌 때 제목·jb=·쪽 범위를 맞춤).
 - 한 줄에 사실 하나 · 170자 넘는 줄·쉼표로 길게 이어진 나열 → ①②③·하위 항목(두 칸 들여 쓴 '  - ')·표(나란히 비교할 것 — RULES 5) · 영어 용어 뒤 한글 풀이(자료에 있는 말로) · 빨강({r:…})은 시험에 쓸 낱말·수치에만.
 - 🔑(= 줄)이 그 카드에서 '이것만은'인 한두 가지인지 — 조각이 4개를 넘거나 180자를 넘어 화면에서 길게 늘어지는 🔑는 핵심만 남기고 나머지는 본문·⚡로 · ⚡(M: 줄)이 🔑·⭐를 외울 꼴(라벨·①②③·논리 순서)로 받치는지(RULES 6).
 - 그림(F: 줄)이 그 내용 바로 아래에 있는지 — 다른 카드 내용의 쪽이 붙어 있으면 맞는 카드로 옮김. ※ 카드 쪽 범위 가운데 F:로 들지 않은 쪽은 빌드가 카드 끝에 작은 그림 줄로 자동으로 넣는다(12-05) — 빠진 쪽을 F:로 일일이 더할 필요 없음(설명에 꼭 필요한 그림만 제자리에 F:). 카드 쪽 범위(## 셋째 칸)가 실제 다루는 쪽과 맞는지는 확인.
 - 오탈자·띄어쓰기·깨진 표시({r:…}·==…== 짝) · 표 칸 어긋남 · 정리표(tables)의 행이 카드와 어긋나거나 빠진 기출 칩.
지킬 것:
- 내용은 강의자료·JB에서만(자체 지식·자료에 없는 약어 금지 — 근거가 없으면 쓰지 않음) · JB 원문 글자 불변 · 출제연도는 questions.md 확정 연도만.
- **고치는 글자는 꼭 필요한 만큼**: ⚡(M:)·🔑(=) 줄은 틀렸거나 읽기 막힐 때만 고침(플래시카드 기록·형광펜이 줄 글자에 묶여 있음 — 고친 ⚡·🔑 줄 수를 보고에) · 카드 영문 제목(## 첫 칸)도 같은 까닭으로 되도록 그대로 · 멀쩡한 문장을 취향으로 바꾸지 않음 · 26 표시({u:}·{e:}·{n:}) 수를 줄이지 않음.
- 맡은 파일만 · 같은 시각에 같은 과목 다른 묶음 담당이 돈다 · build4·rehub·merge_parts·split_parts·sync_common·full_check·커밋·git stash·브라우저 금지(검사 명령은 됨: tools/check_lec.py ${s.sid} <KEY> · tools/pred_check.py ${s.sid} --file <조각> · tools/check_eyears.py · tools/check_abbr.py ${s.sid} · tools/check_unote.py ${s.sid} · tools/dump_breaks.py · tools/render_line.py).
- 글이 아니라 화면 코드(허브·렌더러)가 고쳐야 할 문제는 손대지 말고 보고 '메인 몫'에 재현할 수 있게 한 줄(어느 강의·카드·줄 · 무엇이 어떻게 보이는지).
끝내기 전: 강의마다 check_lec ✗0 · pred_check --file ✗0 · check_eyears 0 · 고친 줄 dump_breaks로 줄바꿈 확인.
보고 work/${s.sid}/fr/FR_${g[0].key}.md(머리 먼저 쓰고 강의마다 덧붙임) — 절: ① 연동 고침 ② 기출 해설·주변부 고침 ③ 예상 고침(새·보관·pr 바꿈 수) ④ 정리본 고침(카드·줄 수 · 고친 ⚡/🔑 줄) ⑤ 못 고친 것·메인 몫 ⑥ 사용자 확인 — 고친 것마다 '파일:줄 · 무엇을 왜' 한 줄.
최종 답 = schema(done = 묶음의 모든 강의를 ①~④까지 보고 검사까지 마쳤으면 true — 사용 한도·분량으로 다 못 했으면 false(보고에 어디까지) · fixes_* = 고친 곳 수 · mem_changed = 고친 ⚡·🔑 줄 수 · hub_items = 메인 몫(화면 코드) 한 줄씩 · summary = 5줄).`
const out = []
for (const sid of PICK) {
  const s = SUBJ.find(x => x.sid === sid)
  if (!s) throw new Error('모르는 과목 ' + sid)
  log(`시작: ${sid} 검수 — 묶음 ${s.groups.length}`)
  await main(s, 'prep', 'FRprep', `추가: prep 1~4 뒤 ① mkdir -p work/${s.sid}/fr ② 예상 기준본 — work/${s.sid}/pred26/pred_before.json이 있으면 pred_before_old_<파일 수정일>.*로 이름을 바꿔 두고 .venv/bin/python tools/pred_dump.py ${s.sid}(지금 배포본 aid 기준 · oid 판정에 씀) ③ 강의 묶음마다 문항 id 목록.`, 'Prep')
  let rs = await pool(s.groups.map((g, i) => () => agent(fr(s, g), { label: `FR:${s.sid}:${g[0].key}`, phase: 'Review', schema: FS })), 2)
  const pend = s.groups.map((g, i) => (rs[i] == null || rs[i].done === false) ? i : -1).filter(i => i >= 0)
  if (pend.length) {   // 덜 끝난 묶음은 한 번만 이어서
    const r2 = await pool(pend.map(i => () => agent(fr(s, s.groups[i]) + `\n(이어서 — 앞 담당이 다 끝내지 못함: 보고 work/${s.sid}/fr/FR_${s.groups[i][0].key}.md와 파일 상태를 먼저 보고 남은 강의·남은 단계만)`, { label: `FR+1:${s.sid}:${s.groups[i][0].key}`, phase: 'Review', schema: FS })), 2)
    pend.forEach((i, j) => { if (r2[j] != null) rs[i] = r2[j] })
  }
  if (rs.some(r => r == null)) throw new Error(`${sid}: 검수 담당 일부 결과 없음(한도·오류) — resume`)
  const m = await main(s, 'merge', 'FR', `이번 회차 보고 = ${s.groups.map(g => `work/${s.sid}/fr/FR_${g[0].key}.md`).join(' · ')} → HANDOFF 파일 work/${s.sid}/main/HANDOFF_FR.md(보고들의 '메인 몫'·'사용자 확인'을 그대로 모음). merge 5의 split_parts --force는 하지 않아도 됨(다음 회차 없음).`, 'Merge')
  const sum = k => rs.reduce((a, r) => a + (r[k] || 0), 0)
  out.push({ sid, units: rs.length, undone: rs.filter(r => r.done === false).length, link: sum('fixes_link'), annot: sum('fixes_annot'), pred: sum('fixes_pred'), notes: sum('fixes_notes'), mem: sum('mem_changed'), hub: rs.flatMap(r => r.hub_items || []), merge: m.summary.slice(0, 600) })
  log(`끝: ${sid} — 연동 ${sum('fixes_link')} · 해설 ${sum('fixes_annot')} · 예상 ${sum('fixes_pred')} · 정리본 ${sum('fixes_notes')}`)
}
return out
