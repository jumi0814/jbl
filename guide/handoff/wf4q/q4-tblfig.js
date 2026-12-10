export const meta = {
  name: 'q4-tblfig',
  description: '정리표·비교표 — 핵심 그림 넣기 + 행·열 틀 검토(낱말은 빼지 않음) — 강의마다 표 담당 → 독립 검수',
  whenToUse: "args = 'A:opus'~'F:opus'(12-10 묶음) 또는 {model, units: [{sid, dir, ko, keys: ['AES'], note}]}",
  phases: [
    { title: 'G', detail: '표 담당 — 그림 후보·틀 판정 계획 → 그림 넣기·틀 손질 → tbl_keepcheck ✗0' },
    { title: 'GR', detail: '독립 검수 — 그림마다 미리보기 · 틀 바꾼 표 기준본 대조 · 과한 것 덜기' },
  ],
}
// 12-10 사용자 "정리표나 비교표에 그림 … 모든 그림을 넣으라는 말이 절대 아니야 … 행과 열을 사용해서 가독성 좋게 … 검토 수정 개선" — 지시문 guide/handoff/TBL_FIG_BRIEF.md
// 메인이 먼저: split_parts --force(전 과목) → tools/tbl_keepcheck.py <SID> --save(기준본 work/<SID>/tblfig/before). 끝난 뒤 메인: 지시문 4절.
const S = { CONS4: ['cons4', '임상치과보존학'], IMPL4: ['impl4', '치과임플란트학'], ANAT4: ['anat4', '임상두경부해부학'], HINS: ['hins', '의료보험과 의료제도'], GERI4: ['geri4', '노인치과학'], PHARM4: ['pharm4', '임상치과약물치료학'], RAD: ['rad', '임상영상치의학'], OPATH: ['opath', '임상구강악안면병리학'], ESTH4: ['esth4', '심미치과학'], OMS2: ['oms2', '구강악안면외과학 2'] }
const NOTE = {
  OMS2: "AES(양훈주 26 새 강의) = 사용자가 직접 든 예 — '양훈주 분석법에서 각 분석법별 그림': 분석법·계측 기준·술식마다 그 도식을 그 행에 · OSA(양훈주 26)·RHN·SOFT도 술식·분류 도식이 답인 곳 · MMA(최진영 25)는 가볍게",
  RAD: '12-08에 병소 행 × 판독 열로 다시 짜고 사진 620칸을 넣음 — 1절(그림)은 건너뜀(분명히 빠진 핵심 한두 장만) · 2절은 물음 2·3·6만 · 12-10에 더한 총정리표는 물음 2·6만',
  OPATH: '12-05에 질환 행 × 특징 열 + 사진 725칸 — 1절(그림)은 건너뜀(분명히 빠진 핵심 한두 장만) · 2절은 물음 2·3·6만',
  HINS: '법규·제도 과목 — 그림 0장이 보통(제도 구조·전달 체계·흐름 도식이 기출 축이거나 26 강조일 때만 한두 장) · 표가 많고(강의마다 10개 안팎) 조문 낱말 그대로라 틀 검토가 중심 — 긴 조문 칸의 열 나누기·같은 열 꼴 맞추기',
  PHARM4: 'SED·LA는 앞서 담당 응답이 안전 분류기에 막힌 적이 있는 강의 — 평소처럼 강의자료 그대로 다루되 응답이 막히면 말을 바꾸거나 쪼개어 피해 쓰지 말고 거기서 멈춰 done=false와 막힌 범위만 보고 · 그림은 기전 도식·구조식·그래프가 기출 축인 곳만',
  ANAT4: '해부 — 도해가 곧 내용(경로·가지·구멍·층) · HN만 표 있음: 기출이 묻는 구조의 도해를 그 행에',
  GERI4: 'HARD(유연지) = 3Q에서 옮겨 온 25 임시본(쪽 그림은 3Q 추출본 — LECMAP 그대로) · 26 자료가 오면 전면이니 가볍게',
  CONS4: '술식 단계·기구·분류 도식(crack 분류 · 재식·이식 단계 · VPT 술식 · 세척 기구)이 기출 축인 곳',
  IMPL4: '술식 단계·분류 도식·합병증 사진 가운데 기출이 그림으로 물은 것(questions.md 그림 문항) 먼저',
  ESTH4: 'RPD(곽재영)는 attachment 사진 보고 이름 맞히기가 해마다 — attachment마다 그 사진 · CAD/DIG 장비·흐름 · SMI·PER 분석 기준선 도식',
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
지시문 = guide/handoff/TBL_FIG_BRIEF.md 전부(표 칸 그림 문법은 guide/handoff/OPATH_TBL_BRIEF.md 2절).
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 조각 상태(tbl_keepcheck)를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목의 다른 강의 담당이 돎 — 맡은 조각 파일과 보고 파일만 고침. build4·merge_parts(쓰기)·split_parts·커밋·푸시 금지(메인 몫).
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로) 읽기는 한 응답에 여러 개를 나란히(쪽 그림은 8장씩 묶어 한 응답에 Read 8개).`
const head = x => `${B0}

과목 ${x.sid}(tools/${x.dir}/ · ${x.ko}) 강의 ${x.keys.join(' · ')}${x.note ? '\n과목 메모: ' + x.note : ''}`
const files = x => x.keys.map(k => `work/${x.sid}/parts/tables_${k}.txt`).join(' · ')
const res = await pipeline(A.units,
  x => agent(`${head(x)} — **표 담당(G)**: 지시문 0절 → 1절(그림) → 2절(틀 물음 여섯) → 3절 'G' 차례 그대로. 맡은 파일 = ${files(x)} · 보고 work/${x.sid}/tblfig/G_${x.keys[0]}.md. 기준본 work/${x.sid}/tblfig/before/는 읽기만.
좋은 표는 손대지 않는 것이 정답(괜히 고치면 사용자 표시가 끊김) · 그림은 '그림이 곧 답·이해'인 곳만(강의 하나 0~8장이 보통 — 모든 그림을 넣는 것이 아님) · 낱말은 하나도 빼거나 바꾸지 않음(tbl_keepcheck ✗ 0).
최종 답 = schema(done = 계획·고침·끝 검사까지 끝 · summary = tbl_keepcheck 끝 줄 그대로 + '그림 n장(어떤 것)' + 틀 바꾼 표 n(제목·어떻게) · main_items = 메인 몫·사용자 확인).`, O({ label: `G:${x.sid}:${x.keys.join('+')}`, phase: 'G', schema: DS })),
  (prev, x) => agent(`${head(x)} — **검수 담당(GR · 독립)**: 지시문 3절 'GR' 1~4 그대로. 맡은 파일 = ${files(x)}(직접 고침) · 보고 work/${x.sid}/tblfig/GR_${x.keys[0]}.md · 표 담당 보고 = work/${x.sid}/tblfig/G_${x.keys[0]}.md · 기준본 work/${x.sid}/tblfig/before/.
표 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 800) : '(없음 — 보고 파일로)'}
넣은 그림은 **전부** 자른 미리보기를 Read로 확인(과한 것은 뺌 · 기출 그림 문항·핵심 도식인데 빠진 것은 넣음) · 틀을 바꾼 표는 **전부** 기준본과 나란히 읽어 글이 다른 행·열로 뒤바뀌지 않았는지 확인(더 읽기 쉬워지지 않았으면 기준본 틀로 되돌림) · 표 담당이 '그대로'라 한 표도 물음 여섯으로 스스로 한 번.
최종 답 = schema(done = 검수·고침·끝 검사까지 끝 · summary = tbl_keepcheck 끝 줄 그대로 + 그림 n장(통과 a · 고침 b · 뺌 c · 더함 d) + 틀 바꾼 표 n(통과·되돌림) · main_items = 메인 몫·사용자 확인 — 틀을 바꾼 표 제목은 모두 적음).`, O({ label: `GR:${x.sid}:${x.keys.join('+')}`, phase: 'GR', schema: DS })).then(r => ({ sid: x.sid, key: x.keys.join('+'), u: prev, ur: r })))
return res.map((r, i) => r ? { sid: r.sid, key: r.key, ok: !!(r.u && r.u.done && r.ur && r.ur.done), g: r.u && r.u.summary.slice(0, 500), gr: r.ur && r.ur.summary.slice(0, 600), main: [...((r.u && r.u.main_items) || []), ...((r.ur && r.ur.main_items) || [])].slice(0, 8) } : { sid: A.units[i].sid, key: A.units[i].keys.join('+'), ok: false, g: '실패(한도·오류) — 같은 args로 resume' })
