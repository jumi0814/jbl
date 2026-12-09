export const meta = {
  name: 'q4-tblfmt',
  description: '정리표·비교표 줄바꿈 손질(낱말 불변) + 가벼운 내용 검토 — 강의 묶음마다 손질 담당 → 독립 검수 / 26판 JB 최종 감사(과목마다)',
  whenToUse: "args = 'FA:opus'~'FE:opus'(표 줄바꿈 — 과목 묶음 다섯) · 'JA:opus'(26판 JB 최종 감사 8과목) 또는 {mode:'fmt', model, subjects:[{sid, dir, ko, units:[[KEY…]…]}]} · {mode:'audit', model, subjects:[{sid, dir, ko}]}",
  phases: [
    { title: 'F', detail: '표 손질 — 줄바꿈(구분 자리만) + 빠짐·감별 검토 · tbl_fmtcheck' },
    { title: 'FR', detail: '독립 검수 — DIFF의 덧붙임·바뀜 전부 근거 대조 · 잘못 끊긴 줄' },
    { title: 'JA', detail: '26판 JB 최종 감사 — 누락·글자·연도·해설·연동·경향·예상·프로필' },
  ],
}
// 12-09 사용자 "정리표랑 비교표 … 줄바꿈만 최적으로 … 내용 자체를 바꿀 필요는 전혀 없고 … paraphrase 하면 안되구" · "26년도 jb까지 모든게 잘 반영되었고 … 확인"
// 지시문 guide/handoff/TBL_FMT_BRIEF.md · guide/handoff/JB26_AUDIT_BRIEF.md. 메인이 먼저: split_parts(전 과목) → tools/tbl_fmtcheck.py <SID> --save(기준본) → dump_review·link_audit --md·table_audit --md.
// 끝난 뒤 메인: tbl_fmtcheck 전 과목 → merge_parts → build4 → 옛 팩과 표 글자 대조 → 검사 → 화면 확인 → 배포.
const N = { OMS2: ['oms2', '구강악안면외과학 2'], CONS4: ['cons4', '임상치과보존학'], IMPL4: ['impl4', '치과임플란트학'], ANAT4: ['anat4', '임상두경부해부학'], HINS: ['hins', '의료전달체계와 건강보험'], GERI4: ['geri4', '노인치과학'], PHARM4: ['pharm4', '임상치과약물치료학'], RAD: ['rad', '임상영상치의학'], OPATH: ['opath', '임상구강악안면병리학'], ESTH4: ['esth4', '심미치과학'] }
const UNITS = {
  OMS2: [['AES', 'MMA'], ['OSA', 'RHN'], ['SOFT']], CONS4: [['IRR', 'SFA'], ['SFB', 'TEMS'], ['REP']], IMPL4: [['AUG', 'COMP'], ['EDEN'], ['PROG', 'SOFT']], ANAT4: [['HN']],
  HINS: [['AIDS'], ['BEM'], ['BLAW', 'HOS'], ['HSYS', 'INF'], ['INS', 'MED'], ['NHI', 'PRAC'], ['QUA']], GERI4: [['PER', 'SYS'], ['BIO', 'PRO', 'DEN']], PHARM4: [['DS', 'HOR'], ['LA', 'SED']],
  RAD: [['TRL'], ['CTMR'], ['DL'], ['GAI'], ['IMP', 'JUS'], ['MIX', 'PER'], ['PTL'], ['PTO']],
  OPATH: [['BNT'], ['BX'], ['CYS'], ['GCL'], ['IMM', 'ODT'], ['OPMD'], ['PIG', 'REQ'], ['INFX', 'SOFT']], ESTH4: [['CAD', 'CER'], ['DIG', 'PER'], ['RBR', 'RPD'], ['SMI', 'LAM'], ['MCP']],
}
const subj = (ks, withUnits) => ks.map(s => ({ sid: s, dir: N[s][0], ko: N[s][1], ...(withUnits ? { units: UNITS[s] } : {}) }))
const SAVED = {
  FA: { mode: 'fmt', subjects: subj(['OPATH'], 1) }, FB: { mode: 'fmt', subjects: subj(['RAD'], 1) }, FC: { mode: 'fmt', subjects: subj(['HINS', 'ANAT4', 'PHARM4'], 1) },
  FD: { mode: 'fmt', subjects: subj(['ESTH4', 'OMS2'], 1) }, FE: { mode: 'fmt', subjects: subj(['CONS4', 'IMPL4', 'GERI4'], 1) },
  JA: { mode: 'audit', subjects: subj(['PHARM4', 'RAD', 'OPATH', 'HINS', 'GERI4', 'ESTH4', 'IMPL4', 'OMS2']) },
}
let A = args, MDL = null
if (typeof A === 'string') { const [k, m] = A.split(':'); MDL = m || null; A = SAVED[k] }
else if (A && A.model) MDL = A.model
if (!A || !A.mode || !Array.isArray(A.subjects)) throw new Error("args = 'FA:opus'…'FE:opus' · 'JA:opus' 또는 {mode, subjects, model}")
const O = o => ({ ...o, ...(MDL ? { model: MDL } : {}) })
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
const B0 = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어. 사용자 지시 원문 = guide/피드백기록.md 맨 아래 12-09 두 줄(먼저 읽음). 규칙 = .claude/skills/jbl-update/RULES.md 0절(절대 규칙 — 내용은 강의자료와 JB에서만)·14절(4Q).
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 파일 상태를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목의 다른 담당이 돎 — 맡은 파일만 고침. build4·merge_parts(--check 말고)·split_parts·rehub·커밋·브라우저 금지.
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로) 읽기는 한 응답에 여러 개를 나란히(쪽 그림은 8장씩 묶어 한 응답에 Read 8개).`
if (A.mode === 'fmt') {
  const items = A.subjects.flatMap(s => s.units.map(u => ({ s, u })))
  const head = x => `${B0}
지시문 = guide/handoff/TBL_FMT_BRIEF.md 전부.

과목 ${x.s.sid}(tools/${x.s.dir}/ · ${x.s.ko}) 강의 묶음 ${x.u.join(' · ')}`
  const res = await pipeline(items,
    x => agent(`${head(x)} — **표 손질 담당(F)**: 지시문 3절 'F' 차례 그대로. 맡은 파일 = ${x.u.map(k => `work/${x.s.sid}/parts/tables_${k}.txt`).join(' · ')} · 보고 work/${x.s.sid}/tblfmt/F_${x.u[0]}.md. 기준본 work/${x.s.sid}/tblfmt/before/는 읽기만.
먼저 줄바꿈(1절 — 이 일의 중심 · 낱말 불변)을 조각 전체에 하고, 그다음 내용 검토(2절 — 분명한 것만).
최종 답 = schema(done = 손질·검토·끝 검사까지 끝 · summary = 강의마다 '표 n · 줄바꿈만 n칸 · 덧붙임 n칸 · 새 행 n · 새 표 n · ✗ n'(tbl_fmtcheck 출력 그대로) + 덧붙인 것 요지 · main_items = 메인 몫·사용자 확인).`, O({ label: `F:${x.s.sid}:${x.u.join('+')}`, phase: 'F', schema: DS })),
    (prev, x) => agent(`${head(x)} — **검수 담당(FR · 독립)**: 지시문 3절 'FR' 1~4 그대로. 맡은 파일 = ${x.u.map(k => `work/${x.s.sid}/parts/tables_${k}.txt`).join(' · ')}(직접 고침) · 보고 work/${x.s.sid}/tblfmt/FR_${x.u[0]}.md · 손질 담당 보고 = work/${x.s.sid}/tblfmt/F_${x.u[0]}.md.
손질 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 700) : '(없음 — 보고 파일로)'}
DIFF의 ✗·덧붙임·새 행·새 표는 **전부** 근거(원고 줄·쪽 그림)와 대조 · 줄바꿈은 조각 전체를 읽음(표본 금지).
최종 답 = schema(done = 검수·고침·끝 검사까지 끝 · summary = 강의마다 tbl_fmtcheck 끝 출력 + 덧붙임 대조 n(통과 a · 고침 b · 뺌 c) · 줄바꿈 되돌림/더 나눔 n칸 · main_items = 메인 몫·사용자 확인).`, O({ label: `FR:${x.s.sid}:${x.u.join('+')}`, phase: 'FR', schema: DS })).then(r => ({ sid: x.s.sid, unit: x.u, f: prev, fr: r })))
  return res.map((r, i) => r ? { sid: r.sid, unit: r.unit.join('+'), ok: !!(r.f && r.f.done && r.fr && r.fr.done), f: r.f && r.f.summary.slice(0, 400), fr: r.fr && r.fr.summary.slice(0, 500), main: [...((r.f && r.f.main_items) || []), ...((r.fr && r.fr.main_items) || [])].slice(0, 10) } : { sid: items[i].s.sid, unit: items[i].u.join('+'), ok: false, f: '실패(한도·오류) — 같은 args로 resume' })
}
const res = await parallel(A.subjects.map(s => () => agent(`${B0}
지시문 = guide/handoff/JB26_AUDIT_BRIEF.md 전부.

과목 ${s.sid}(tools/${s.dir}/ · ${s.ko}) — **26판 JB 최종 감사 담당(JA · 독립)**: 지시문 항목 1~8 전부. 보고 work/${s.sid}/jb26/A_FINAL.md(끝나면 guide/handoff/trend4q/${s.sid}_A_FINAL.md로 복사).
26판 쪽 그림은 전부 다시 봄(누락 감사가 첫째) · 고칠 수 있는 것은 지시문이 정한 파일에 직접 고침 · 문제가 없으면 '없음'.${s.note ? '\n과목 메모(이번 회차에 더 볼 것): ' + s.note : ''}
최종 답 = schema(done = 항목 1~8·끝 검사까지 끝 · summary = 항목마다 '본 것 n · 문제 m · 고침 k' + ✗ 누락·✗ 글자(있으면 문항·쪽) · main_items = 메인 몫(누락·글자·표 {jb:}·공통 코드)·사용자 확인).`, O({ label: `JA:${s.sid}`, phase: 'JA', schema: DS })).then(r => ({ sid: s.sid, ok: !!(r && r.done), summary: r && r.summary.slice(0, 1200), main: (r && r.main_items || []).slice(0, 14) }))))
return res.map((r, i) => r || { sid: A.subjects[i].sid, ok: false, summary: '실패(한도·오류) — 같은 args로 resume' })
