export const meta = {
  name: 'q4-exam',
  description: '시험장 대비 검수·개선 — 강의마다 감사·개선(X) → 독립 검수·기출 재현 시험(XR) · 지시문 guide/handoff/EXAM_READY_BRIEF.md',
  whenToUse: "args = 'SYH:opus'(12-13 HINS 송영하 다섯 강의) 또는 {model, units: [{sid, dir, ko, key, note}]}",
  phases: [
    { title: 'X', detail: '감사(슬라이드 대조·기출 재현·탈 출처 점검) → 표·그림·정리본·예상 개선 → 끝 검사' },
    { title: 'XR', detail: '독립 검수 — 더한 글 전부 슬라이드 대조 · 기출 재현 시험 · 그림 미리보기 · 끝 검사' },
  ],
}
// 12-13 사용자 "송영하 보험 파트에서 정리표랑 비교표가 가장 최적으로 … 이것만 보고 시험장에 들어가도 괜찮을만큼 … 누락 오류 없이 … 검토 개선"
// 새 교수·과목 = SAVED에 묶음 추가(units: [{sid, dir, ko, key, note}] — note 예: '의료법(26 260916 · 8쪽 = 슬라이드 32장) · 기출 42 · 예시 문제 Slide 10 · 조문 빈칸 축') · 준비·바꿔 읽기 = EXAM_READY_BRIEF.md 맨 위 절
// 메인이 먼저: split_parts --force → tbl_keepcheck·tbl_fmtcheck --save(기준본 새로) → text_diff --save(lec·annot·pred). 끝난 뒤 메인: merge_parts → build4 → 과목 검사 → 화면 → full_check → 배포.
const HN = { sid: 'HINS', dir: 'hins', ko: '의료전달체계와 건강보험' }
const SAVED = {
  SYH: { units: [
    { ...HN, key: 'HSYS', note: '보건의료체계(26 260902 · 5쪽 = 슬라이드 19장) · 기출 16(송영하 22~25 + 김현덕) · 그림 칸 기출 2(22 S08 Health system dynamic framework · 23 S04 구강보건의료체계 비교 모형) — 모형·체계 그림이 이 강의의 축 · 25 S16 정의 → 용어' },
    { ...HN, key: 'INS', note: '건강보험제도(26 260909 · 5쪽 = 슬라이드 18장 · PDF 4쪽은 필기 쪽) · 기출 21 · 그림 칸 기출 2(24 I04 건강보험 운영 체계 빈칸 2 · 25 I21 그림 칸) · 사회보장(사회보험 ↔ 공공부조) 짝 · 진료보수 지불제도 · 연혁 연도(22 I09)' },
    { ...HN, key: 'MED', note: '의료법(26 260916 · 8쪽 = 슬라이드 32장) · 기출 42(전임 김현덕 조문 빈칸 축 많음 — 25 M42 제65조 "취소"가 그 축에서 나옴) · PPT 예시 문제 슬라이드(Slide 10 등) · 의료기관 종류 · 법·시행령·시행규칙 위계 · 조문이 많아 주체·기간·수치 표가 중심' },
    { ...HN, key: 'BLAW', note: '보건의료기본법·지역보건법·국민건강증진법(26 260930 · 7쪽 = 슬라이드 28장) · 기출 20 · **PPT 예시 문제 슬라이드 Slide 8·14·21**(22~25 해마다 여기서 — 24 L02 → 25 L02 그대로) · 세 법의 같은 꼴 조항(계획 수립 주체·주기 · 위원회 · 기금) 비교가 축 · 지금 표 칸 그림 0 · 그림빵 0(글 슬라이드가 대부분이면 그대로가 정답 — 흐름·체계 그림이 있을 때만)' },
    { ...HN, key: 'PRAC', note: '건강보험과 치과진료의 실제(25 자료 = 25 임시본 — 26 수업 261216 예정 · 5쪽 = 슬라이드 19장) · 기출 4(23 P01·P02·P03 → 25 P01·P03 다시) · 25 필기 "주관식 2개 … 높은 확률로 송영하" 적중 · 26 자료가 오면 전면이니 틀은 가볍게, 구멍·오류·기출 재현은 똑같이' },
  ] },
}
let A = args, MDL = null
if (typeof A === 'string') { const [k, m] = A.replace(/[^A-Za-z0-9:\-]/g, '').split(':'); MDL = m || null; A = SAVED[k] }
else if (A && A.model) MDL = A.model
if (!A || !Array.isArray(A.units) || !A.units.length) throw new Error("args = 'SYH:opus' 또는 {model, units: [{sid, dir, ko, key, note}]}")
const O = o => ({ ...o, ...(MDL ? { model: MDL } : {}) })
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
const B0 = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어. 사용자 지시 원문 = guide/피드백기록.md 맨 아래 12-13 줄(먼저 읽음).
지시문 = guide/handoff/EXAM_READY_BRIEF.md 전부(그 0절 '먼저 읽기'를 그대로 읽고 시작).
보고 파일이 이미 있으면(앞 담당이 사용 한도로 멈춤) 그 보고와 파일 상태(끝 검사)를 먼저 확인하고 남은 것만(보고는 지우지 않고 이어 씀). 같은 시각에 같은 과목의 다른 강의 담당이 돎 — 맡은 파일과 보고 파일만 고침. build4·merge_parts(쓰기)·split_parts·rehub·커밋·푸시·브라우저 금지(메인 몫).
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로) 읽기는 한 응답에 여러 개를 나란히(슬라이드 그림은 8장씩 묶어 한 응답에 Read 8개).`
const head = x => `${B0}

과목 ${x.sid}(tools/${x.dir}/ · ${x.ko}) 강의 ${x.key}\n강의 메모(메인): ${x.note}`
const files = x => `tools/${x.dir}/lec_${x.key}.txt · work/${x.sid}/parts/{annot,tables,pred}_${x.key}.txt`
const res = await pipeline(A.units,
  x => agent(`${head(x)} — **감사·개선 담당(X)**: 지시문 1절(감사 다섯 표를 보고 파일에 먼저) → 2절(개선) → 3절(금지) → 4절(끝 검사) → 5절(보고). 맡은 파일 = ${files(x)} · 보고 work/${x.sid}/exam/X_${x.key}.md.
기준 = "이 강의의 정리표·비교표만 보고 시험장에 들어가도 되는가". 슬라이드는 한 장도 빼지 않고 보고, 기출은 선지 하나하나 표에서 가릴 수 있는지 확인. 있는 글은 지우거나 바꾸지 않고 더함(틀린 글자 바로잡기만 예외) · 내용은 슬라이드 글자만(자체 지식 0).
최종 답 = schema(done = 감사·개선·끝 검사까지 끝 · summary = 보고 맨 위 요약 5줄 그대로 + 끝 검사 끝 줄 · main_items = 메인 몫·사용자 확인).`, O({ label: `X:${x.sid}:${x.key}`, phase: 'X', schema: DS })),
  (prev, x) => agent(`${head(x)} — **검수 담당(XR · 독립)**: 지시문 6절 1~6 그대로(0절 먼저 읽기 · 3절 금지 · 4절 끝 검사). 맡은 파일 = ${files(x)}(직접 고침) · 보고 work/${x.sid}/exam/XR_${x.key}.md · 앞 담당 보고 = work/${x.sid}/exam/X_${x.key}.md(믿지 않고 대조) · 기준본 = work/${x.sid}/tblfig/before/tables_${x.key}.txt · work/_before/tools/${x.dir}/lec_${x.key}.txt · work/_before/work/${x.sid}/parts/.
앞 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 1200) : '(없음 — 보고 파일로)'}
앞 담당이 더하거나 고친 글은 **전부** 슬라이드와 글자 단위로 대조(자료에 없는 글은 지움) · 기출 재현 시험과 가정 문제 시험을 직접 해서 표만으로 안 풀리는 곳을 보강 · 넣은 그림·그림빵은 전부 미리보기 확인.
최종 답 = schema(done = 검수·고침·끝 검사까지 끝 · summary = 보고 맨 위 요약(전 → 후 → 검수 후) + 검수가 고친 것 요약 + 끝 검사 끝 줄 · main_items = 메인 몫·사용자 확인).`, O({ label: `XR:${x.sid}:${x.key}`, phase: 'XR', schema: DS })).then(r => ({ sid: x.sid, key: x.key, x: prev, xr: r })))
return res.map((r, i) => r ? { sid: r.sid, key: r.key, ok: !!(r.x && r.x.done && r.xr && r.xr.done), x: r.x && r.x.summary.slice(0, 900), xr: r.xr && r.xr.summary.slice(0, 900), main: [...((r.x && r.x.main_items) || []), ...((r.xr && r.xr.main_items) || [])].slice(0, 10) } : { sid: A.units[i].sid, key: A.units[i].key, ok: false, x: '실패(한도·오류) — 같은 args로 resume' })
