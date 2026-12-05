export const meta = {
  name: 'q4-r5',
  description: '4Q 12-05 둘째 묶음 — 과목마다: (OPATH 이재일 기출 → 오규영 강의) → 준비 → (HINS 큰 그림 판독·슬라이드 그림 / OPATH 표 + 사진) → 예상 상·중·하 다시 매기기 → 통합·검사 → JB 그림·표 전 문항',
  whenToUse: "args = 'HINS' · 'OPATH' · 'CONS4,IMPL4,ANAT4'처럼 과목 목록(차례대로)",
  phases: [
    { title: 'Move', detail: 'OPATH만 — 구조 담당 + 독립 확인' },
    { title: 'Prep', detail: '통합 담당(sonnet) — build4·split·dump_review' },
    { title: 'Content', detail: 'HINS 큰 그림 판독 · OPATH 표·사진 — 강의(묶음)마다' },
    { title: 'Rank', detail: '강의 묶음마다 상·중·하 다시 매기기' },
    { title: 'Merge', detail: '통합 담당(sonnet) — merge_parts·build4·검사' },
    { title: 'JF', detail: 'JB 문제·해설 그림·표 전 문항 조각(opus)' },
  ],
}
const SUBJ = [{"sid": "OMS2", "dir": "oms2", "ko": "구강악안면외과학 2", "groups": [[{"key": "OSA", "kind": "25", "prof": "최진영"}, {"key": "AES", "kind": "26", "prof": "양훈주"}], [{"key": "MMA", "kind": "25", "prof": "최진영"}]], "note": "RHN(26 심미수술 II — 12-05 방금 새 규칙으로 씀)은 다시 매기지 않음"}, {"sid": "CONS4", "dir": "cons4", "ko": "임상치과보존학", "groups": [[{"key": "IRR", "kind": "26", "prof": "손원준"}, {"key": "SFA", "kind": "26", "prof": "이우철"}], [{"key": "SFB", "kind": "26", "prof": "이우철"}, {"key": "TEMS", "kind": "26", "prof": "금기연"}]]}, {"sid": "IMPL4", "dir": "impl4", "ko": "치과임플란트학", "groups": [[{"key": "AUG", "kind": "26", "prof": "명훈"}, {"key": "COMP", "kind": "26", "prof": "서미현"}, {"key": "PAST", "kind": "기출참고", "prof": ""}]]}, {"sid": "ANAT4", "dir": "anat4", "ko": "임상두경부해부학", "groups": [[{"key": "HN", "kind": "교과서", "prof": "방강미 · 이승표"}], [{"key": "LL", "kind": "기출참고", "prof": "방강미"}, {"key": "UL", "kind": "기출참고", "prof": "장미숙"}, {"key": "SPL", "kind": "기출참고", "prof": "방강미"}, {"key": "MH", "kind": "기출참고", "prof": "명훈"}]]}, {"sid": "HINS", "dir": "hins", "ko": "의료전달체계와 건강보험", "groups": [[{"key": "HSYS", "kind": "26", "prof": "송영하"}, {"key": "INS", "kind": "26", "prof": "송영하"}], [{"key": "MED", "kind": "26", "prof": "송영하"}], [{"key": "BEM", "kind": "26", "prof": "한동헌"}], [{"key": "NHI", "kind": "25", "prof": "한동헌"}], [{"key": "BLAW", "kind": "26", "prof": "송영하"}], [{"key": "INF", "kind": "26", "prof": "한동헌"}], [{"key": "QUA", "kind": "26", "prof": "한동헌"}], [{"key": "AIDS", "kind": "26", "prof": "한동헌"}], [{"key": "HOS", "kind": "26", "prof": "한동헌"}, {"key": "PRAC", "kind": "25", "prof": "송영하"}, {"key": "EXT", "kind": "기출참고", "prof": "외래교수"}, {"key": "OHL", "kind": "기출참고", "prof": "김현덕"}]], "big": ["HSYS", "INS", "MED", "BLAW", "PRAC"]}, {"sid": "GERI4", "dir": "geri4", "ko": "노인치과학", "groups": [[{"key": "SYS", "kind": "26", "prof": "조영단"}], [{"key": "PER", "kind": "26", "prof": "이용무"}]], "note": "BIO·PRO(26 — 12-05 방금 새 규칙으로 씀)는 다시 매기지 않음"}, {"sid": "PHARM4", "dir": "pharm4", "ko": "임상치과약물치료학", "groups": [[{"key": "DS", "kind": "26", "prof": "조영단"}, {"key": "SED", "kind": "26", "prof": "서광석"}], [{"key": "LA", "kind": "26", "prof": "김우진"}], [{"key": "HOR", "kind": "26", "prof": "노상호"}, {"key": "ANX", "kind": "기출참고", "prof": "이윤실"}, {"key": "XE", "kind": "기출참고", "prof": "이윤실"}]]}, {"sid": "RAD", "dir": "rad", "ko": "임상영상치의학", "groups": [[{"key": "JUS", "kind": "26", "prof": "조규동"}, {"key": "IMP", "kind": "26", "prof": "이삼선"}], [{"key": "PER", "kind": "26", "prof": "허민석"}, {"key": "PTL", "kind": "26", "prof": "허민석"}, {"key": "PTO", "kind": "26", "prof": "조규동"}], [{"key": "DL", "kind": "26", "prof": "이원진"}, {"key": "FRAC", "kind": "기출참고", "prof": "이원진"}], [{"key": "GAI", "kind": "26", "prof": "이원진"}], [{"key": "TRL", "kind": "26", "prof": "조규동"}, {"key": "MIX", "kind": "26", "prof": "허민석"}, {"key": "CTMR", "kind": "26", "prof": "조규동"}]]}, {"sid": "OPATH", "dir": "opath", "ko": "임상구강악안면병리학", "groups": [[{"key": "BX", "kind": "26", "prof": "윤혜정"}, {"key": "REQ", "kind": "26", "prof": "오규영"}], [{"key": "IMM", "kind": "26", "prof": "오규영"}, {"key": "OPMD", "kind": "26", "prof": "윤혜정"}], [{"key": "INFX", "kind": "26", "prof": "오규영"}, {"key": "SOFT", "kind": "26", "prof": "오규영"}], [{"key": "BNT", "kind": "26", "prof": "오규영"}, {"key": "GCL", "kind": "25", "prof": "홍성두"}], [{"key": "ODT", "kind": "26", "prof": "오규영"}, {"key": "CYS", "kind": "25", "prof": "홍성두"}], [{"key": "PIG", "kind": "25", "prof": "윤혜정"}]], "move": true, "tbl": true}, {"sid": "ESTH4", "dir": "esth4", "ko": "심미치과학", "groups": [[{"key": "CER", "kind": "26", "prof": "조준호"}, {"key": "MCP", "kind": "26", "prof": "여인성"}], [{"key": "RBR", "kind": "26", "prof": "여인성"}, {"key": "LAM", "kind": "26", "prof": "여인성"}, {"key": "CAD", "kind": "25", "prof": "윤형인"}], [{"key": "DIG", "kind": "25", "prof": "최순영"}, {"key": "RPD", "kind": "25", "prof": "곽재영"}], [{"key": "PER", "kind": "25", "prof": "이용무"}, {"key": "SMI", "kind": "25", "prof": "백승학"}]]}]
const PICK = typeof args === 'string' ? args.replace(/[^A-Za-z0-9,]/g, '').split(',').filter(Boolean) : (args && args.sids) || []
if (!PICK.length) throw new Error("args = 'CONS4,IMPL4'처럼 과목 목록")
const B = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어. 사용자 12-05 지시 원문 = guide/피드백기록.md 맨 아래 12-05 줄(먼저 읽음). 규칙 = .claude/skills/jbl-update/RULES.md(0절 절대 규칙 — 내용은 강의자료와 JB에서만 · 13절 12-05 결정 줄 · 14절 4Q).
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 파일 상태를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목 다른 담당이 돌 수 있음 — 맡은 파일만 고침.`
const HM = `저장소 /home/user/jbl. 파이썬 .venv/bin/python. 보고는 한국어. 지시문 = guide/handoff/Q4_MAIN_BRIEF.md(통합 담당 — 글 내용은 고치지 않음 · 그 '금지' 그대로). 최종 답 = schema(ok = 막힘 없음 · summary = 그 BRIEF '돌려줄 것' 꼴 전체).`
const MS = { type: 'object', properties: { ok: { type: 'boolean' }, summary: { type: 'string' } }, required: ['ok', 'summary'] }
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
async function pool(thunks, k) { const res = new Array(thunks.length).fill(null); let i = 0; const w = async () => { while (i < thunks.length) { const j = i++; try { res[j] = await thunks[j]() } catch (e) { res[j] = null } } }; await Promise.all(Array.from({ length: Math.min(k, thunks.length) }, w)); return res }
async function main(s, step, tag, extra, ph) {
  const r = await agent(`${HM}
과목 ${s.sid}(tools/${s.dir}/ · ${s.ko}). 단계 '${step}'. 보고 파일 work/${s.sid}/main/M_${tag}.md. 이번 일 = 12-05 둘째 묶음(예상 상·중·하 다시 매기기${s.big ? ' · 송영하 강의 큰 그림 판독·슬라이드 그림' : ''}${s.tbl ? ' · 표 + 사진' : ''}) · 강의 = ${s.groups.map(g => g.map(L => L.key).join(' ')).join(' / ')}.
${extra || ''}`, { label: `main:${s.sid}:${tag}`, phase: ph, model: 'sonnet', schema: MS })
  if (r == null) throw new Error(`main ${s.sid} ${tag}: 결과 없음(한도·오류) — resume`)
  if (!r.ok) throw new Error(`main ${s.sid} ${tag} 막힘: ${r.summary.slice(0, 400)}`)
  return r
}
const gname = g => g.map(L => `${L.key}(${L.kind === '기출참고' ? '기출 참고 키' : L.kind === '25' ? '25 임시본' : L.kind === '교과서' ? '교과서' : '26 강의'} · ${L.prof})`).join(' · ')
// 12-05 11:50 세션 모델(Fable) 한도(12-10 풀림) — 남은 검수·표·순위 담당은 opus로(이미 끝난 과목 CONS4·IMPL4·ANAT4와 끝난 담당 move·big은 옵션 그대로 = 캐시 유지)
const KEEP = new Set(['CONS4', 'IMPL4', 'ANAT4'])
const OP = (sid, o) => KEEP.has(sid) ? o : { ...o, model: 'opus' }
const out = []
for (const sid of PICK) {
  const s = SUBJ.find(x => x.sid === sid); if (!s) throw new Error('모르는 과목 ' + sid)
  const res = { sid }
  if (s.move) {
    const mv = await agent(`${B}
과목 OPATH(tools/opath/). 지시문 = guide/handoff/OPATH_MOVE_BRIEF.md 전부(구조 담당 — 이 일만은 tools/opath/ 아래 assemble.py·subject.py·annot.txt·tables.txt·pred.txt·lec_*.txt를 직접 고치고 tools/opath/build4.py로 빌드·검사까지 함 · 다른 과목·rehub·커밋·브라우저 금지). 먼저 읽기: tools/opath/assemble.py · subject.py · work/OPATH/jb/R_JB_OPATH.md(있으면) · guide/prof/오규영.md·이재일.md(있으면) · 옮길 강의 원고 3개와 26 오규영 강의 원고 6개.
최종 답 = schema(done = 대응표·옮기기·빌드·검사까지 끝 · summary = 문항 → 새 강의 수 · 예상 옮김/보관 · 지운 표 · 검사 결과 · main_items = 메인이 볼 것).`, { label: 'move:OPATH', phase: 'Move', schema: DS })
    if (mv == null || !mv.done) throw new Error('OPATH move 덜 끝남 — resume: ' + (mv ? mv.summary.slice(0, 300) : '결과 없음'))
    const mr = await agent(`${B}
과목 OPATH(tools/opath/). 독립 확인 담당(앞 담당과 다른 눈) — 앞 담당이 guide/handoff/OPATH_MOVE_BRIEF.md대로 이재일 강의(MUC1·MUC2·INF) JB 기출을 26 오규영 강의로 옮겼다(보고 work/OPATH/move/R_MOVE.md · 대응표 MAP.md). 할 일: ① 옮긴 문항마다 새 강의·카드가 맞는지 26 쪽 이미지(work/OPATH/lec/<KEY>i/)로 직접 확인(답 근거가 그 쪽에 있는지 · 📜로 둔 것이 정말 26에 없는지) ② annot K·A·M이 26 쪽 글과 맞는지 · JB 답 글자 불변 ③ ⭐ E: 줄 꼴(RULES 9)·카드 jb= ④ 옮긴 예상의 답 근거 쪽 · 보관(x=1) 판단 ⑤ subject.py LEC_ORDER·PROF_LEC·YEAR_PROF·TREND_NOTE 글 ⑥ 빌드·검사(BRIEF 7번 명령 전부) 다시. 틀린 것은 그 자리에서 고침(같은 파일 범위 — tools/opath/). 보고 work/OPATH/move/V_MOVE.md(문항마다 한 줄 판정 · 고친 것).
최종 답 = schema(done = 확인·고침·빌드·검사 끝 · summary 5줄 · main_items).`, OP(s.sid, { label: 'movecheck:OPATH', phase: 'Move', schema: DS }))
    res.move = [mv.summary.slice(0, 500), mr ? mr.summary.slice(0, 500) : '확인 결과 없음']
  }
  await main(s, '준비', 'r5prep', `준비: ① tools/${s.dir}/build4.py(로그 '연결 안 된 현 교수 기출 []' 확인) ② .venv/bin/python tools/split_parts.py ${s.sid} --force ③ tools/dump_review.py ${s.sid} ④ tools/merge_parts.py ${s.sid} --check '검사 통과' ⑤ 강의마다 활성 예상 수·상·중·하 수 표를 보고에(지금 값 — 다시 매기기 전).`, 'Prep')
  const C = []
  if (s.big) for (const k of s.big) C.push(() => agent(`${B}
과목 HINS(tools/hins/ · 의료전달체계와 건강보험) 강의 ${k}. 지시문 = guide/handoff/HINS_BIG_BRIEF.md 전부. 먼저 읽기: 그 BRIEF · tools/hins/lec_${k}.txt · work/HINS/parts/{annot,tables,pred}_${k}.txt · 슬라이드 그림 work/HINS/lec/${k}Si/ 전부(한 장씩 Read — 조문·수치는 큰 쪽 그림을 잘라 더 크게).
최종 답 = schema(done = 표시 확인·F:·그림빵·검사까지 끝 · summary = 표시 n → 남은 m · 고친 수치·조문 · 되살린 예상 · F: 바꾼 카드 · main_items).`, { label: `big:HINS:${k}`, phase: 'Content', schema: DS }))
  if (s.tbl) for (const g of s.groups) C.push(() => agent(`${B}
과목 OPATH(tools/opath/ · 임상구강악안면병리학) 강의 묶음: ${gname(g)}. 지시문 = guide/handoff/OPATH_TBL_BRIEF.md 전부(표 + 사진 담당). 맡은 파일 = work/OPATH/parts/tables_<KEY>.txt (KEY = ${g.map(L => L.key).join(' · ')}). 사진이 있는 쪽 이미지는 모두 Read로 직접 보고 고름.
최종 답 = schema(done = 표 점검·사진·검사까지 끝 · summary = 표 n(그대로 a · 고침 b · 새 c) · 사진 n장 · main_items).`, OP(s.sid, { label: `tbl:OPATH:${g.map(L => L.key).join('+')}`, phase: 'Content', schema: DS })))
  if (C.length) { const cr = await pool(C, 2); if (cr.some(x => x == null || !x.done)) throw new Error(`${sid} Content 덜 끝남 — resume`); res.content = cr.map(x => x.summary.slice(0, 300)) }
  const RK = s.groups.filter(g => g.some(L => L.kind !== '기출참고')).map(g => () => agent(`${B}
과목 ${s.sid}(tools/${s.dir}/ · ${s.ko}) 강의 묶음: ${gname(g)}. 지시문 = guide/handoff/PR_RANK_BRIEF.md 전부(예상 상·중·하 다시 매기기 담당) + RULES 11절·14 c ⑥(1~8 — 8이 12-05 새 글). 맡은 파일 = work/${s.sid}/parts/pred_<KEY>.txt (KEY = ${g.map(L => L.key).join(' · ')} — 조각이 없거나 활성 예상이 0인 키는 건너뜀). ${s.note || ''}
교수 프로필 guide/prof/<교수>.md가 없거나 그 교수 기출이 어디에도 없으면 BRIEF 4절(첫 출제 교수 — 알아서 · 꼴이 달라질 수 있음 전제). 교수가 바뀐 강의(옛 교수 기출만 있음)도 4절을 따르되 옛 교수 최근 축을 참고.
최종 답 = schema(done = 매기기·검사·보고 끝 · summary = 강의마다 '활성 n · 상 a→b · 중 c→d · 하 e→f' + 새 문항 수 · main_items).`, OP(s.sid, { label: `rank:${s.sid}:${g.map(L => L.key).join('+')}`, phase: 'Rank', schema: DS })))
  const rr = await pool(RK, 2); if (rr.some(x => x == null || !x.done)) throw new Error(`${sid} Rank 덜 끝남 — resume`)
  res.rank = rr.map(x => x.summary.slice(0, 400))
  const mg = await main(s, '통합', 'r5merge', `통합: ① .venv/bin/python tools/merge_parts.py ${s.sid} ② tools/${s.dir}/build4.py(로그 '연결 안 된 [] · 없는 문항 []' · 'JBFIX 못 찾음' 0) ③ tools/pred_check.py ${s.sid} ✗0 · tools/link_audit.py ${s.sid} ✗0 · tools/check_lec.py ${s.sid} ✗0 · check_eyears·check_years·check_yearprof 0${s.tbl ? ' · tools/tfig.py OPATH --check ✗0 · tools/table_audit.py OPATH' : ''} ④ 강의마다 활성·상·중·하 수 표(다시 매긴 뒤) ⑤ tools/fc_carry.py ${s.sid}(⚡ 기록 끊김 수 — 있으면 줄 수만). 보고들의 '메인 몫'은 work/${s.sid}/main/HANDOFF_R5.md에 그대로 모음(고치지 않음).`, 'Merge')
  res.merge = mg.summary.slice(0, 900)
  const jf = await agent(`${B}
JB 그림·표 조각 — 전 문항 훑기(사용자 12-05 "jb 문제나 해설에 그림, 표가 실려있는경우 3큐와 마찬가지로 jb 문제/해설란에 함께 표시되게끔"). 과목 ${s.sid}(tools/${s.dir}/). 지시문 = .claude/skills/jbl-update/AGENTS.md 'JF JB 그림 조각 검수' 블록 + RULES.md 0-1 'JB 그림 조각' 줄 + tools/SPEC.md 'JB 그림 조각' 절 + tools/jbfig.py 맨 위 설명. JB 쪽 그림 = work/jb/${s.sid}_20<판>/<쪽>.jpeg(924폭 — 상자 좌표는 이 픽셀) · 지금 조각 = tools/${s.dir}/jb_crops.json(fix 항목은 앞 검수가 끝낸 것).
할 일: ① \`.venv/bin/python tools/jbfig.py ${s.sid} --dump --dry\` 출력의 '안 쓰인 그림'(쪽 · 상자 · 앞 줄)마다 그 쪽 그림을 Read — 어느 문항의 문제(q)·답/해설(a)에 딸린 그림·표인지 정해 그 문항 항목에 상자를 더함(쪽 머리에 이어진 그림 = 앞 쪽에서 시작한 문항의 것 · 머리말·쪽 장식·남의 과목 찌꺼기는 버림) ② 가장 최신 판(카드 앞면이 쓰는 판)의 쪽 그림을 처음부터 끝까지 한 장씩 Read: 문제·답·해설 구역에 사진·도식·그림으로 된 표·글상자 표·붙여 넣은 슬라이드가 있는데 그 문항 카드에 조각이 없으면 더함 — 글층이 열을 잃어 답이 한 줄씩 이어져 보이는 **표 답**도 a(답 쪽)에 표 전체 조각 ③ 최신 판에 없는 문항(옛 판에만)은 그 판 쪽도 ④ 쪽 ↔ 문항 대응 = docs/packs/${s.sid}.js cards의 'JB 원본 n쪽' 단추(data-jb="<판>-<쪽>")와 work/jb/${s.sid}_20<판>/<쪽>.txt 글.
규칙: 문제 쪽(q) 조각에 답 글자가 보이면 안 됨 · 그림 속 글자가 곧 답이면 a에만 · 상자는 그림·표가 잘리지 않게 · 여러 쪽에 걸친 표는 조각 여러 개 · 더한 문항 항목에 "fix": true + "note"(무엇을 봤는지 한 줄) · 이미 fix인 문항은 빠진 종류(q만 있고 a가 없는 등)만 더함 · jb_crops.json에서 맡은 과목 것만.
끝: \`.venv/bin/python tools/jbfig.py ${s.sid} --ids <더한 id> --dump\`로 조각을 다시 그려 한 장씩 Read로 확인 → tools/${s.dir}/build4.py 빌드(그림 파일 수) → 보고 work/_tmp/jbfig/ALL_${s.sid}.md(맨 위 '안 쓰인 그림 n → 붙임 a · 버림 b / 쪽 훑기 p쪽 → 더한 문항 c' + 문항마다 한 줄).
금지: annot·lec·subject·assemble·shell·rehub·sync_common·full_check·커밋·git stash · 다른 과목.
최종 답 = schema(done = 훑기·더하기·빌드·보고 끝 · summary 5줄 · main_items).`, { label: `jfall:${s.sid}`, phase: 'JF', model: 'opus', schema: DS })
  res.jf = jf ? jf.summary.slice(0, 500) : '결과 없음(resume)'
  if (jf == null || !jf.done) { out.push(res); throw new Error(`${sid} JF 덜 끝남 — resume`) }
  out.push(res); log(`끝: ${sid}`)
}
return out
