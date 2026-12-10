export const meta = {
  name: 'q4-tblup',
  description: '정리표·비교표 보강(기출 경향에 맞춘 총정리표·분류표·함정표 — 내용은 빼지 않음) — 강의마다 표 담당 → 독립 검수',
  whenToUse: "args = 'A:opus'~'F:opus'(12-10 묶음) 또는 {model, units: [{sid, dir, ko, keys: ['DI'], note}]}",
  phases: [
    { title: 'U', detail: '표 담당 — 진단(다섯 물음) → 새 표·행·덧붙임 → tbl_fmtcheck ✗0' },
    { title: 'UR', detail: '독립 검수 — 더한 것 전부 자료 대조 · 쓸모 판정 · 빠진 것 보강' },
  ],
}
// 12-10 사용자 "정리표 및 비교표 … 내용을 빼거나 삭제하지 말되 … jb 및 교수님 기출 경향에 맞게끔 … 미흡한 정리표나 비교표를 개선 … 총정리표를 추가하는 등" — 지시문 guide/handoff/TBL_UP_BRIEF.md
// 메인이 먼저: split_parts --force(전 과목) → tools/tbl_fmtcheck.py <SID> --save(기준본) → dump_review·link_audit --md·table_audit --md. 끝난 뒤 메인: tbl_fmtcheck 전 과목 → merge_parts → build4 → 검사 → 화면 확인 → 배포.
// 컨테이너 4코어 = run 하나에 담당 2명 → 묶음 여섯을 run 여섯으로 나란히.
const S = { CONS4: ['cons4', '임상치과보존학'], IMPL4: ['impl4', '치과임플란트학'], ANAT4: ['anat4', '임상두경부해부학'], HINS: ['hins', '의료보험과 의료제도'], GERI4: ['geri4', '노인치과학'], PHARM4: ['pharm4', '임상치과약물치료학'], RAD: ['rad', '임상영상치의학'], OPATH: ['opath', '임상구강악안면병리학'], ESTH4: ['esth4', '심미치과학'], OMS2: ['oms2', '구강악안면외과학 2'] }
const NOTE = {
  PHARM4: 'DI(김우진 26 새 덱) = 사용자가 직접 든 예 — "약물-약물 상호작용 및 분류를 쫙 한눈에 이해 암기 할 수 있게끔 정리한 총정리표": 26 덱에 나온 약물 쌍 전부를 행으로, 결과 분류·기전 분류·무슨 일·대처·★ 기출을 열로(자료 글 그대로 · 옛 이윤실·백정화 기출 쌍은 26 덱에 있으면 그 행에 칩, 없으면 📜 25 기출 근거 표) · SED·LA는 앞서 작성 담당 응답이 안전 분류기에 막힌 적이 있는 강의 — 평소처럼 강의자료 그대로 다루되 응답이 막히면 말을 바꾸거나 쪼개어 피해 쓰지 말고 거기서 멈춰 done=false와 막힌 범위만 보고',
  RAD: '12-08에 병소 행 × 판독 열로 다시 짜고 사진 620칸을 넣은 표(guide/handoff/RAD_TBL_BRIEF.md) — 그 틀·사진은 그대로 · 이번엔 기출 꼴(조규동·이삼선·허민석 등 — TREND_RAD) 기준으로 빠진 통합 표(감별 한눈표·판독 용어 ↔ 병소 등)만',
  OPATH: '12-05에 질환 행 × 특징 열 + 사진 725칸(guide/handoff/OPATH_TBL_BRIEF.md) — 그 틀·사진 그대로 · 26 오규영 교수 첫 해(옛 이재일 기출 축은 📜 표) · 강의를 가로지르는 감별 축이 그 강의 안에서 닫히는 것만',
  HINS: '법규·제도 과목 — 수치·기한·주체·대상이 객관식 보기로 바뀌어 나옴(TREND_HINS · 송영하·김현덕 등) → 수치·기준 모음 표와 제도 행 × (대상·기준·주체·기한) 표가 효과 큼 · 법 조문 글자 그대로',
  ANAT4: '교과서 참고 강의 과목(HN만 표 있음) — 기출 축(도식·경로·가지 나열) 기준',
  GERI4: 'HARD(유연지) = 12-10에 3Q에서 옮겨 온 강의(25 자료 임시본 · 기출은 3Q JB — 화면 "3Q JB NN판") · 26 자료가 오면 전면이니 과하게 늘리지 않음',
  OMS2: 'OSA = 12-10에 26 양훈주 덱으로 전면 새로 씀(옛 최진영 기출 축은 📜) · MMA(최진영 25 — 26 수업 표에 없음)는 과하게 늘리지 않음',
}
const U = (sid, ...keys) => keys.map(k => ({ sid, dir: S[sid][0], ko: S[sid][1], keys: [k], note: NOTE[sid] || '' }))
const SAVED = {
  A: { units: [...U('PHARM4', 'DI', 'LA', 'SED', 'DS', 'HOR'), ...U('ANAT4', 'HN'), ...U('CONS4', 'IRR', 'SFA', 'SFB', 'TEMS', 'REP', 'VPT')] },
  B: { units: U('HINS', 'HSYS', 'INS', 'MED', 'BEM', 'NHI', 'BLAW', 'INF', 'QUA', 'AIDS', 'HOS', 'PRAC') },
  C: { units: U('RAD', 'JUS', 'IMP', 'PER', 'PTL', 'PTO', 'DL', 'GAI', 'TRL', 'MIX', 'CTMR') },
  D: { units: U('OPATH', 'BX', 'REQ', 'IMM', 'OPMD', 'INFX', 'SOFT', 'BNT', 'GCL', 'ODT', 'CYS', 'PIG') },
  E: { units: [...U('ESTH4', 'CER', 'MCP', 'RBR', 'LAM', 'CAD', 'DIG', 'RPD', 'PER', 'SMI'), ...U('GERI4', 'SYS', 'PER', 'BIO', 'PRO', 'DEN', 'HARD')] },
  F: { units: [...U('IMPL4', 'AUG', 'COMP', 'EDEN', 'SOFT', 'PERI', 'PROG'), ...U('OMS2', 'OSA', 'AES', 'RHN', 'MMA', 'SOFT')] },
  F1: { units: U('IMPL4', 'AUG', 'COMP', 'EDEN', 'SOFT', 'PERI', 'PROG') },
  F2: { units: U('OMS2', 'OSA', 'AES', 'RHN', 'MMA', 'SOFT') },
}
let A = args, MDL = null
if (typeof A === 'string') { const [k, m] = A.replace(/[^A-Za-z0-9:\-]/g, '').split(':'); MDL = m || null; A = SAVED[k] }
else if (A && A.model) MDL = A.model
if (!A || !Array.isArray(A.units) || !A.units.length) throw new Error("args = 'A:opus'~'F:opus' 또는 {model, units: [{sid, dir, ko, keys, note}]}")
const O = o => ({ ...o, ...(MDL ? { model: MDL } : {}) })
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
const B0 = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어. 사용자 지시 원문 = guide/피드백기록.md 맨 아래 12-10 줄(먼저 읽음). 규칙 = .claude/skills/jbl-update/RULES.md 0절(절대 규칙 — 내용은 강의자료·JB에서만)·5절(표)·14절(4Q 내용 규칙).
지시문 = guide/handoff/TBL_UP_BRIEF.md 전부.
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 조각 상태를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목의 다른 강의 담당이 돎 — 맡은 조각 파일과 보고 파일만 고침. build4·merge_parts(쓰기)·split_parts·커밋·푸시 금지(메인 몫).
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로) 읽기는 한 응답에 여러 개를 나란히(쪽 그림은 8장씩 묶어 한 응답에 Read 8개).`
const head = x => `${B0}

과목 ${x.sid}(tools/${x.dir}/ · ${x.ko}) 강의 ${x.keys.join(' · ')}${x.note ? '\n과목 메모: ' + x.note : ''}`
const res = await pipeline(A.units,
  x => agent(`${head(x)} — **표 담당(U)**: 지시문 1절 진단 → 2절 → 3절 'U' 차례 그대로. 맡은 파일 = ${x.keys.map(k => `work/${x.sid}/parts/tables_${k}.txt`).join(' · ')} · 보고 work/${x.sid}/tblup/U_${x.keys[0]}.md. 기준본 work/${x.sid}/tblfmt/before/는 읽기만.
'충분'이 정답이면 손대지 않고 그렇게 보고(억지로 더하지 않음) · 더할 땐 직전 2년 기출(25·24)과 2회 이상 기출·교수 꼴에 가장 효과가 큰 것부터.
최종 답 = schema(done = 진단·작성·끝 검사까지 끝 · summary = 강의마다 '판정 · 새 표 n(제목) · 새 행 n · 덧붙임 n칸 · ✗ n'(tbl_fmtcheck 출력 그대로) + 무엇을 한눈에 보게 했는지 요지 · main_items = 메인 몫·사용자 확인).`, O({ label: `U:${x.sid}:${x.keys.join('+')}`, phase: 'U', schema: DS })),
  (prev, x) => agent(`${head(x)} — **검수 담당(UR · 독립)**: 지시문 3절 'UR' 1~4 그대로. 맡은 파일 = ${x.keys.map(k => `work/${x.sid}/parts/tables_${k}.txt`).join(' · ')}(직접 고침 — 새로 더한 것만 · 기존 칸은 손대지 않음) · 보고 work/${x.sid}/tblup/UR_${x.keys[0]}.md · 표 담당 보고 = work/${x.sid}/tblup/U_${x.keys[0]}.md.
표 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 800) : '(없음 — 보고 파일로)'}
더한 것(새 표·새 행·덧붙임)은 **전부** 근거(원고 줄·쪽 그림 Read·JB 글)와 낱말 단위로 대조 · 표 담당이 '충분'이라 한 강의도 1절 다섯 물음으로 스스로 다시 판정(빠진 통합 표가 분명하면 더함).
최종 답 = schema(done = 검수·고침·끝 검사까지 끝 · summary = 강의마다 tbl_fmtcheck 끝 출력 + 더한 것 대조 n(통과 a · 고침 b · 뺌 c) · 검수가 더한 것 · 새 표마다 '어떤 기출·예상 꼴에 답이 빨라지나' 한 줄 · main_items = 메인 몫·사용자 확인).`, O({ label: `UR:${x.sid}:${x.keys.join('+')}`, phase: 'UR', schema: DS })).then(r => ({ sid: x.sid, key: x.keys.join('+'), u: prev, ur: r })))
return res.map((r, i) => r ? { sid: r.sid, key: r.key, ok: !!(r.u && r.u.done && r.ur && r.ur.done), u: r.u && r.u.summary.slice(0, 500), ur: r.ur && r.ur.summary.slice(0, 600), main: [...((r.u && r.u.main_items) || []), ...((r.ur && r.ur.main_items) || [])].slice(0, 8) } : { sid: A.units[i].sid, key: A.units[i].keys.join('+'), ok: false, u: '실패(한도·오류) — 같은 args로 resume' })
