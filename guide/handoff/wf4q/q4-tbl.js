export const meta = {
  name: 'q4-tbl',
  description: '정리표·비교표를 표만 보고 공부할 수 있게(틀 다시 짜기 + 표 칸 사진) — 강의마다 표 담당 → 독립 검수',
  whenToUse: "args = 'RADa:opus'·'RADb:opus'·'RADc:opus'·'RADd:opus'(영상 10강의를 넷으로) 또는 {sid, dir, ko, brief, keys: ['TRL', …], model} — 새 26 자료로 정리본을 다시 쓴 강의만 다시 돌릴 땐 keys에 그 강의만",
  phases: [
    { title: 'T', detail: '표 담당 — 강의 하나: 표 설계 → 표 → 사진(좌표·미리보기) → 검사' },
    { title: 'TR', detail: '독립 검수 — 사진마다 미리보기 · 칸 글 쪽 그림 대조 · 빠짐 · 읽기' },
  ],
}
// 12-08 사용자 "임상영상치의학 … 정리표와 비교표 … 방사선 사진이나 ct 영상 … 그것만 보고도 공부" — 지시문 guide/handoff/RAD_TBL_BRIEF.md(바탕 OPATH_TBL_BRIEF.md)
// 이 컨테이너는 run 하나에 담당 2명까지 → 강의를 넷으로 나눠 run 넷을 나란히. 끝난 뒤 메인: merge_parts → build4 → 검사 → 화면 확인 → 배포(BRIEF 4절).
const RAD = { sid: 'RAD', dir: 'rad', ko: '임상영상치의학', brief: 'guide/handoff/RAD_TBL_BRIEF.md' }
const SAVED = {
  RADa: { ...RAD, keys: ['TRL', 'JUS'] }, RADb: { ...RAD, keys: ['MIX', 'IMP'] },
  RADc: { ...RAD, keys: ['PTO', 'PER', 'PTL'] }, RADd: { ...RAD, keys: ['CTMR', 'DL', 'GAI'] },
}
let A = args, MDL = null
if (typeof A === 'string') { const [k, m] = A.split(':'); MDL = m || null; A = SAVED[k] }
else if (A && A.model) MDL = A.model
if (!A || !A.sid || !Array.isArray(A.keys) || !A.keys.length) throw new Error("args = 'RADa:opus' 또는 {sid, dir, ko, brief, keys, model}")
const O = o => ({ ...o, ...(MDL ? { model: MDL } : {}) })
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
const B = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어. 사용자 지시 원문 = guide/피드백기록.md 맨 아래 줄(먼저 읽음). 규칙 = .claude/skills/jbl-update/RULES.md 0절(절대 규칙 — 내용은 강의자료와 JB에서만)·5절(표)·14절(4Q). 지시문 = ${A.brief} 전부(그 바탕 문서 guide/handoff/OPATH_TBL_BRIEF.md 포함 — 표 칸 그림 문법).
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 조각 상태를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목 다른 강의 담당이 돎 — 맡은 조각 파일 하나와 보고 파일만 고침. build4·merge_parts(--check 말고)·split_parts·rehub·커밋·브라우저 금지.
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로) 읽기는 한 응답에 여러 개를 나란히(쪽 그림은 8장씩 묶어 한 응답에 Read 8개 · 미리보기도 여러 장 한 번에).`
const pT = k => `${B}

과목 ${A.sid}(tools/${A.dir}/ · ${A.ko}) 강의 ${k} — **표 담당(T)**: 지시문 3절 '표 담당' 차례 그대로. 맡은 파일 = work/${A.sid}/parts/tables_${k}.txt · 보고 work/${A.sid}/tbl/TB_${k}.md.
시작 때: 조각의 지금 {jb:} id 목록·표 수·행 수를 보고에 적고, 조각 사본을 work/${A.sid}/tbl/before_${k}.txt로 둠(이미 있으면 그대로 — 앞 담당 것).
영상·도식이 있는 쪽은 모두 Read(쪽 수가 많아도 건너뛰지 않음 — 어느 쪽에 어떤 병소 사진이 있는지 보고에 '사진 쪽 표'로) · 사진 좌표는 하나하나 미리보기로 확인.
최종 답 = schema(done = 표·사진·끝 검사까지 끝 · summary = 표 n(그대로 a · 틀 바꿈 b · 새 c) · 사진 n장 · {jb:} id 전 n → 후 m · main_items = 메인 몫·사용자 확인).`
const pR = (k, prev) => `${B}

과목 ${A.sid}(tools/${A.dir}/ · ${A.ko}) 강의 ${k} — **표 검수 담당(TR · 독립)**: 지시문 3절 '표 검수 담당' ①~⑤ 그대로. 맡은 파일 = work/${A.sid}/parts/tables_${k}.txt(직접 고침) · 보고 work/${A.sid}/tbl/TR_${k}.md. 표 담당 보고 = work/${A.sid}/tbl/TB_${k}.md(사진 쪽 표·{jb:} 목록) · 고치기 전 표 = work/${A.sid}/tbl/before_${k}.txt(빠진 글이 없는지 견줌).
표 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 600) : '(없음 — 보고 파일로)'}
사진은 **전부** 미리보기를 Read로 봄(표본 금지) · 칸 글은 쪽 그림으로 대조(병소 × 소견 뒤바뀜이 가장 흔한 잘못).
최종 답 = schema(done = 검수·고침·끝 검사까지 끝 · summary = 사진 n장 다 봄(고침 a · 뺌 b · 더함 c) · 칸 글 고침 n · 표 나눔/합침 · 끝 검사 결과 · main_items = 메인 몫·사용자 확인).`
const res = await pipeline(A.keys,
  k => agent(pT(k), O({ label: `T:${A.sid}:${k}`, phase: 'T', schema: DS })),
  (prev, k) => agent(pR(k, prev), O({ label: `TR:${A.sid}:${k}`, phase: 'TR', schema: DS })).then(r => ({ key: k, t: prev, tr: r })))
return res.map((x, i) => x ? { key: x.key, ok: !!(x.t && x.t.done && x.tr && x.tr.done), t: x.t && x.t.summary.slice(0, 500), tr: x.tr && x.tr.summary.slice(0, 700), main: [...((x.t && x.t.main_items) || []), ...((x.tr && x.tr.main_items) || [])].slice(0, 12) } : { key: A.keys[i], ok: false, t: '실패(한도·오류) — 같은 args로 resume' })
