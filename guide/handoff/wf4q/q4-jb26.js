export const meta = {
  name: 'q4-jb26',
  description: '4Q 새 JB 판(26판) 전면 반영 — 과목마다 기준본 → J(분해·연결·새 문항·해설·⭐·앞면) → 검사 → 독립 검수 JR → 검사 → 그림 조각 JF → 마무리 / 예상 단계: 경향 T → 교수 프로필 합치기 → q4-pred → 끝 검사',
  whenToUse: '새 JB 판본이 cloud-materials에 올라온 뒤(work/jb/<SID>_2026) — 과목 하나도 됨(CONS4·ANAT4가 나중에 오면 같은 스크립트 · guide/handoff/JB26_4Q_BRIEF.md 메인 절차)',
  phases: [
    { title: 'Prep', detail: '통합 담당(sonnet) — 기준본(예상 pred_dump · 검사 결과 · 원고 사본) · 26판 쪽 목록' },
    { title: 'J', detail: '과목마다 한 담당 — JB26_BRIEF 1~8 + JB26_4Q_BRIEF' },
    { title: 'Check', detail: '통합 담당 — build4 · 잠금 · 연도 · 줄바꿈 · 연결 검사(실패하면 고침 담당 → 다시)' },
    { title: 'JR', detail: '다른 담당의 독립 검수(26판 전 쪽 대조 · 새 문항 해설 자료 대조 · 앞면 바뀐 카드)' },
    { title: 'JF', detail: '그림 문항 조각(새 문항 · 앞면이 옮겨 간 그림 문항)' },
    { title: 'T', detail: '교수별 경향(25년 4Q 시험 반영) · 25 문항 × 예상 대조표 · subject.py 경향 글' },
    { title: 'PROF', detail: '교수 프로필 합치기(교수마다 한 담당)' },
    { title: 'Pred', detail: '하위 workflow q4-pred.js(P → 합치기 → PA → 끝)' },
    { title: 'Final', detail: '통합 담당 — 과목 끝 검사' },
  ],
}
// args = {stage: 'jb'|'pred'|'all', model?: 'opus', subjects: [{sid, dir, ko, groups?: [[KEY…]…], note?, alt?: 'sonnet'}]}
//      또는 저장해 둔 설정 글자 'JB8'·'PRED8'(+ ':opus' 모델) — resume 때 긴 설정을 다시 적지 않게(글자 하나도 바꾸지 않음: 지시문이 달라지면 캐시가 깨짐)
// 과목끼리 나란히(과목마다 파일이 다름 — tools/<dir>/ · docs/packs/<SID>.js) · 한 과목 안은 차례로. 공통 파일·rehub·커밋은 메인(이 run 밖).
const BASE = '/home/user/jbl/guide/handoff/wf4q/'
const S8 = [
  { sid: 'OMS2', dir: 'oms2', ko: '구강악안면외과학 2', groups: [['OSA', 'MMA', 'CMP'], ['AES', 'RHN', 'SOFT']] },
  { sid: 'IMPL4', dir: 'impl4', ko: '치과임플란트학', groups: [['AUG', 'COMP', 'EDEN'], ['SOFT', 'PROG']] },
  { sid: 'HINS', dir: 'hins', ko: '의료전달체계와 건강보험', groups: [['HSYS', 'INS', 'MED'], ['BEM', 'NHI', 'BLAW'], ['INF', 'QUA'], ['AIDS', 'HOS', 'PRAC']] },
  { sid: 'GERI4', dir: 'geri4', ko: '노인치과학', groups: [['SYS', 'PER', 'BIO'], ['PRO', 'DEN']] },
  { sid: 'PHARM4', dir: 'pharm4', ko: '임상치과약물치료학', groups: [['DS', 'HOR'], ['SED'], ['LA']], alt: 'sonnet', note: '(12-05 선례) SED·LA 문항은 opus 담당의 응답이 안전 분류기에 막힌 적이 있음 — 평소처럼 JB·강의자료 그대로 다루되, 응답이 막히면 말을 바꾸거나 쪼개어 피해 쓰지 말고 거기서 멈춰 done=false와 막힌 문항 id만 보고(다음 담당이 다른 모델로 이어 감)' },
  { sid: 'RAD', dir: 'rad', ko: '임상영상치의학', groups: [['JUS', 'IMP', 'PER'], ['PTL', 'PTO', 'DL'], ['GAI', 'TRL', 'FRAC'], ['MIX', 'CTMR']] },
  { sid: 'OPATH', dir: 'opath', ko: '임상구강악안면병리학', groups: [['BX', 'REQ', 'OPMD'], ['IMM'], ['INFX', 'SOFT'], ['BNT'], ['ODT', 'CYS'], ['GCL', 'PIG']] },
  { sid: 'ESTH4', dir: 'esth4', ko: '심미치과학', groups: [['CER', 'MCP', 'RBR'], ['LAM', 'CAD', 'DIG'], ['RPD', 'PER', 'SMI']] },
]
const SAVED = {
  JB8: { stage: 'jb', subjects: S8 },      // 12-08 사용자 "임상치과보존학 빼고는 모든 과목 … 26년도 버전" — 해부(ANAT4)는 26판이 아직 안 옴(jbx 연도 읽기 고침 뒤 다시 올리면 JBA)
  PRED8: { stage: 'pred', subjects: S8 },
  JBA: { stage: 'all', subjects: [{ sid: 'ANAT4', dir: 'anat4', ko: '임상두경부해부학', groups: [['HN']], note: 'ANAT4 = 교과서 참고 강의 과목(LL·UL·SPL·HN) + 기출 참고 MH · 기존 판 폴더 ANAT4_2024의 원본 이름은 "2024_2025 4Q …"(= 25년까지 든 판) — 새 판과 겹치는 범위를 먼저 확인' }] },
  JBC: { stage: 'all', subjects: [{ sid: 'CONS4', dir: 'cons4', ko: '임상치과보존학', groups: [['IRR', 'SFA', 'SFB'], ['TEMS', 'REP']] }] },
  JBCj: { stage: 'jb', subjects: [{ sid: 'CONS4', dir: 'cons4', ko: '임상치과보존학', groups: [['IRR', 'SFA', 'SFB'], ['TEMS', 'REP']], note: '(12-09) 같은 날 새 26 자료 VPT(손원준 261208 · 176쪽)가 와서 LECMAP VPT = 26 · VPT5 = 25로 연결만 해 둠 — VPT 정리본은 이 JB 단계가 끝난 뒤 따로 씀: VPT는 아직 자리 표시(annot만) · EMS·IMP도 자리 표시' }] },   // 12-09 CONS4 26판 — JB 단계만(예상은 VPT 정리본 뒤 PRC)
  PRC: { stage: 'pred', subjects: [{ sid: 'CONS4', dir: 'cons4', ko: '임상치과보존학', groups: [['IRR', 'SFA', 'SFB'], ['TEMS', 'REP'], ['VPT']], note: '(12-09) VPT = 26 정리본 방금 끝(예상 조각은 정리본 단계 초안 — 26판 반영 회차로 다시 봄)' }] },
}
// 12-08 이 컨테이너는 run 하나에 담당 2명까지(CPU 4 → 상한 2) — 8과목을 한 run에 넣으면 2과목씩 차례 → 2과목씩 run 넷으로 나눠 나란히(JBa~JBd · 예상 PRa~PRd)
const pick8 = ks => S8.filter(s => ks.includes(s.sid))
for (const [k, ks] of Object.entries({ a: ['OMS2', 'IMPL4'], b: ['HINS', 'GERI4'], c: ['PHARM4', 'ESTH4'], d: ['RAD', 'OPATH'] })) { SAVED['JB' + k] = { stage: 'jb', subjects: pick8(ks) }; SAVED['PR' + k] = { stage: 'pred', subjects: pick8(ks) } }
const AK = typeof args === 'string' ? args.replace(/[^A-Za-z0-9:\-]/g, '').split(':') : null
const A = AK ? SAVED[AK[0]] : args
const MDL = AK ? (AK[1] || null) : (args && args.model) || null
if (!A || !Array.isArray(A.subjects) || !A.stage) throw new Error("args = 'JB8:opus'·'PRED8:opus'·'JBC:opus'·'JBA:opus' 또는 {stage, subjects: [{sid, dir, ko, groups}], model}")
const O = (o, m) => (m || MDL) ? { ...o, model: m || MDL } : o

const HW = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일을 읽는 파이썬은 -I). 보고는 한국어.
공통 머리 = .claude/skills/jbl-update/AGENTS.md 맨 위 '공통 머리' 블록 전체를 그대로 따른다(먼저 읽기 · 금지 · 자료 = 쪽 이미지를 Read로 직접 · 최종 답 5줄) — RULES.md는 0·0-1·9·10·12·13-A·14절을 꼭.
이 일 = 4Q 과목에 새 JB 판(26판 = 2025년 4Q 시험까지)을 반영. 지시문 = guide/handoff/JB26_4Q_BRIEF.md(4Q 덧글 — 먼저) + guide/handoff/JB26_BRIEF.md 1~8(바탕) + .claude/skills/jbl-update/AGENTS.md 'J 새 JB 판본' 블록의 검사 줄.
같은 시각에 다른 과목 담당이 돈다 — 맡은 과목의 tools/<dir>/ 파일과 work/<SID>/ 만 · 빌드는 tools/<dir>/build4.py만(다른 과목 빌드·rehub·sync_common·full_check·merge_parts·split_parts·커밋·git stash·브라우저 금지) · 공통 파일(tools/cons/* 와 tools/<dir>/ 안의 같은 이름 복사본 build4.py·lecparse.py·shell.html·reflow.py·trend.py 등)은 고치지 않음(고칠 것이 있으면 보고 '공통 파일 몫') · pred.txt는 예상 단계 담당만.
보고 파일이 이미 있으면(앞 담당이 한도로 멈춤) 그 보고와 지금 파일 상태(기준본 work/<SID>/jb26/base/src/ 와 diff)를 먼저 확인하고 남은 것만 — 보고는 지우지 않고 이어 씀.
(사용량 아끼기 — 품질 기준·읽을 자료·검사는 그대로 · 일하는 방식만) ① 읽기는 한 응답에 여러 개를 나란히(쪽 이미지는 8장씩 묶어) ② 큰 파일은 필요한 절만(Grep으로 자리 찾고 그 둘레만 Read) ③ 같은 파일을 두 번 통째로 읽지 않음 ④ 고침은 Edit로 그 줄만 ⑤ 검사 출력은 끝줄·✗ 줄만.
최종 답 = schema(done = 맡은 일 전부와 끝 검사까지 마쳤으면 true — 한도·분량·막힘으로 다 못 했으면 false(다음 담당이 보고를 보고 이어 감) · summary = 5줄).`
const HM = `저장소 /home/user/jbl. 파이썬 .venv/bin/python. 보고는 한국어. 너는 통합 담당 — 글 내용(문제·답·해설·원고)은 고치지 않음 · 명령을 돌리고 결과를 그대로 적음 · 맡은 과목 밖 빌드·rehub·sync_common(검사 말고)·full_check·커밋·git stash 금지.
최종 답 = schema(ok = 막힘 없음(아래 '실패' 조건 0) · fails = 실패 항목마다 한 줄(명령 · 무엇이 · 어디 — 고칠 담당이 이것만 보고 고칠 수 있게) · summary = 단계·명령마다 결과 한 줄).`
const MS = { type: 'object', properties: { ok: { type: 'boolean' }, fails: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['ok', 'fails', 'summary'] }
const WS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' } }, required: ['done', 'summary'] }
const TS = { type: 'object', properties: { done: { type: 'boolean' }, profs: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['done', 'profs', 'summary'] }
const sub = s => `과목 ${s.sid}(tools/${s.dir}/ · ${s.ko} · 26판 work/jb/${s.sid}_2026/ · 보고 폴더 work/${s.sid}/jb26/).${s.note ? ' 과목 메모: ' + s.note : ''}`

async function main(s, step, body, ph, strict) {
  const r = await agent(`${HM}
${sub(s)} 단계 '${step}'. 보고 파일 work/${s.sid}/jb26/M_${step}.md(머리 먼저 · 명령마다 덧붙임).
${body}`, { label: `main:${s.sid}:${step}`, phase: ph, model: 'sonnet', schema: MS })
  if (r == null) throw new Error(`main ${s.sid} ${step}: 결과 없음(한도·오류) — resume`)
  if (strict && !r.ok) throw new Error(`main ${s.sid} ${step} 막힘: ${(r.fails || []).join(' / ').slice(0, 600)}`)
  return r
}
async function worker(s, prompt, label, ph, schema) {
  const again = n => `\n(앞 담당${n > 1 ? ' 둘' : ''}이 다 못 끝냄 — 보고 파일과 지금 파일 상태를 보고 남은 것만 · 보고 이어 씀)`
  let r = await agent(prompt, O({ label, phase: ph, schema: schema || WS }))
  if (!r || !r.done) r = await agent(prompt + again(1), O({ label: label + ':2', phase: ph, schema: schema || WS }, s.alt || null))
  if (!r || !r.done) r = await agent(prompt + again(2), O({ label: label + ':3', phase: ph, schema: schema || WS }))
  if (!r || !r.done) throw new Error(`${label}: 다 못 끝냄 — resume`)
  return r
}
const CHECKS = s => `할 일(차례로 — 출력은 work/${s.sid}/jb26/chk/<단계>_<이름>.txt로도 남김):
1. \`.venv/bin/python tools/${s.dir}/build4.py > work/_tmp/b_${s.dir}_jb26.log 2>&1\` → 종료 코드 0 · 로그 끝의 '⭐ … 다뤄지지 않은'·'연결 안 된'·'없는 문항' 모두 [] · 'JB id 잠금' 줄(새로 잠금 k)·'되돌림' 줄·'자리 표시 강의 몫' 줄(정리본이 아직 없는 강의의 문항 — 실패 아님 · 적기만)을 그대로 적음. 실패 = 종료 코드 ≠ 0 · [] 아닌 것 · 'JBFIX 못 찾음'.
2. \`.venv/bin/python -c "import sys;sys.path.insert(0,'tools');import jblock;print([e for e in jblock.lock_errors('docs') if '${s.sid}' in str(e)])"\` = [] (기존 문항 id·표시 원문 불변). 실패 = [] 아님.
3. 기존 판 분해 불변: tools/${s.dir}/parse_*.py를 기준본 때와 같은 방법(work/${s.sid}/jb26/base/parse_cmd.txt)으로 돌려 base/parse_before.txt와 견줌 — 23·24·25판 줄이 하나도 안 바뀌고 26판 줄만 늘었는지(diff 요약). 실패 = 기존 판 줄이 바뀜.
4. 검사(기준본 base/ 의 같은 이름 파일과 견줘 '새로 생긴 것'만 실패): \`tools/check_years.py ${s.sid}\` 새 경고 0 · \`tools/check_eyears.py ${s.sid}\` 0건 · \`tools/check_lec.py ${s.sid}\` ✗0 · \`tools/check_abbr.py ${s.sid}\` 새 약어(기준본에 없던 것 — 이름을 적음) · \`tools/check_breaks_jb.py ${s.sid}\` 새 0 · \`tools/check_yearprof.py ${s.sid}\` ✗0 · \`tools/check_25only.py ${s.sid}\` (a) 0 · \`tools/fmt_audit.py ${s.sid}\` PASS · \`tools/scan_render.py ${s.sid}\` PASS · \`tools/pred_check.py ${s.sid}\` ✗0 · \`tools/link_audit.py ${s.sid}\` ✗0(△ '최근 해 예상 연결 없음' 수는 적기만 — 예상 단계 몫 · 실패 아님). 새 약어는 실패가 아니라 fails에 '확인: 새 약어 …'로(담당이 쪽 이미지로 확인).
5. \`JBL_FRONT_ONLY=1 .venv/bin/python tools/${s.dir}/build4.py\` → work/${s.sid}/front_auto.json: front[] 가운데 asim < 0.97 또는 qsame == false인 카드 id 목록(수) — 적기만.
6. \`.venv/bin/python tools/sync_common.py --check\`(없으면 \`.venv/bin/python tools/sync_common.py\`는 돌리지 말고 \`git status --short tools/${s.dir}/\`로 공통 파일 복사본(build4.py·lecparse.py·shell.html·reflow.py·trend.py·emph.py)이 바뀌지 않았는지만) · \`git status --short\`에서 이 과목 밖(tools/${s.dir}/ · docs/packs/${s.sid}.js · docs/packs/img/${s.sid}/ 말고) 바뀐 파일이 이 단계 것이 아닌지(다른 과목 담당 것은 괜찮음 — 적기만). 실패 = 공통 파일 복사본이 바뀜.
7. \`.venv/bin/python tools/dump_review.py ${s.sid}\`(questions.md·qids.json 새로 — 다음 담당이 읽음).`

async function check(s, tag, by) {
  let r = await main(s, `chk_${tag}`, CHECKS(s), 'Check', false)
  if (!r.ok) {
    await worker(s, `${HW}

${sub(s)} 고침 담당 — 통합 담당의 검사(${tag} 단계 뒤)가 아래에서 실패함. 원인을 찾아 고치고(J 담당과 같은 파일 범위 · 보고 work/${s.sid}/jb26/R_FIX_${tag}.md) 같은 명령으로 다시 확인. '확인: 새 약어'는 쪽 이미지로 확인해 자료에 있으면 보고에 근거 쪽, 없으면 원래 용어로.
실패 목록:
${(r.fails || []).map(x => '- ' + x).join('\n')}`, `FIX:${s.sid}:${tag}`, by)
    r = await main(s, `chk_${tag}2`, CHECKS(s), 'Check', false)
    const hard = (r.fails || []).filter(x => !x.startsWith('확인:'))
    if (!r.ok && hard.length) throw new Error(`${s.sid} ${tag} 검사 실패(고침 뒤에도): ${hard.join(' / ').slice(0, 700)}`)
  }
  return r
}

async function jbStage(s) {
  await main(s, 'prep', `할 일(차례로):
1. \`mkdir -p work/${s.sid}/jb26/base/src work/${s.sid}/jb26/chk\` · work/${s.sid}/review/questions.md가 없거나 팩보다 낡았으면 \`.venv/bin/python tools/dump_review.py ${s.sid}\`.
2. 예상 기준본(어떤 변경보다 먼저): work/${s.sid}/pred26/pred_before.json·.md가 있으면 pred_before_old_<그 파일 수정 날짜>.*로 이름 바꿈 → \`.venv/bin/python tools/pred_dump.py ${s.sid}\`.
3. 원고 사본: \`cp tools/${s.dir}/{annot.txt,tables.txt,pred.txt,subject.py,assemble.py,jb_lock.json} tools/${s.dir}/parse_*.py tools/${s.dir}/lec_*.txt work/${s.sid}/jb26/base/src/\` (jb_crops.json이 있으면 그것도).
4. 분해 기준본: tools/${s.dir}/parse_*.py의 \`__main__\` 출력(판마다 블록 수·번호)을 work/${s.sid}/jb26/base/parse_before.txt로(돌린 명령 한 줄을 base/parse_cmd.txt에 — 인자가 필요하면 파일 맨 위 설명대로).
5. 검사 기준본(base/ 에 이름 그대로): check_years · check_eyears · check_lec(요약 줄) · check_abbr · check_breaks_jb · check_yearprof · check_25only · fmt_audit · link_audit · pred_check · \`grep -c '버튼에서 쪽 전체로' docs/packs/${s.sid}.js\`.
6. 강의 목록: 팩 docs/packs/${s.sid}.js의 lect를 \`.venv/bin/python -c "import sys;sys.path.insert(0,'tools');import jblpaths as J;[print(l['k']+('*' if l.get('wip') else ''), l.get('yr',''), l.get('prof',''), l.get('title','')) for l in J._load_js('docs/packs/${s.sid}.js')['lect']]"\` → work/${s.sid}/jb26/base/lects.txt('*' = 자리 표시 강의).
7. 26판: work/jb/${s.sid}_2026/ 쪽 수(N.txt·N.jpeg) · manifest의 has_visual_content 쪽 번호 · 기존 판(2023~2025) 쪽 수 → 보고.
실패 = 26판 폴더 없음 · pred_dump 실패 · parse 기준본을 못 만듦.`, 'Prep', true)

  await worker(s, `${HW}

${sub(s)} J 담당(새 JB 판 통합) — guide/handoff/JB26_BRIEF.md 1~8을 JB26_4Q_BRIEF.md '4Q에서 다른 것' 1~8에 맞춰 처음부터 끝까지.
먼저: guide/handoff/trend4q/${s.sid}_R_JB.md(이 과목 JB를 처음 넣을 때 보고 — 판 구조·id 꼴·parse 방식) · guide/과목노트_${s.sid}.md · tools/${s.dir}/parse_*.py·assemble.py·subject.py · work/${s.sid}/jb26/base/lects.txt(자리 표시 강의) · work/${s.sid}/jb26/M_prep.md.
26판은 전 쪽을 그림(work/jb/${s.sid}_2026/N.jpeg)으로 직접 보고 글(N.txt)과 맞춤 — 글층이 표·그림·기호를 잃는 쪽이 많음.
쓸 것: tools/${s.dir}/{parse_*.py, assemble.py, subject.py, annot.txt, tables.txt, lec_*.txt(자리 표시 강의 제외), jb_lock.json(build4가 씀)} · 보고 work/${s.sid}/jb26/R_JB26.md(JB26_BRIEF '보고' 꼴 + '자리 표시 강의 몫' 표 + '그림 문항 표' + '앞면 바뀐 카드(답 바뀜·문제 꼴 바뀜) 표' + '사용자 확인').
끝 검사(직접): kx_check <SID> --tools --all --nobase ✗0(새 문항 K·M = KX_BRIEF 2절 꼴) · JB26_BRIEF 8 전부 + JB26_4Q_BRIEF 2·3·6 — 기존 판 블록 동일 ✓ · LEDGER 미연결 0 · '새로 잠금 k' = 새 문항 수 · lock_errors 0 · check_years 새 0 · check_eyears 0 · check_lec ✗0 · check_breaks_jb 새 0 · link_audit ✗0 · check_yearprof 0 · check_25only 0 · 앞면 바뀐 카드 annot 손질.`, `J:${s.sid}`, 'J')
  await check(s, 'J', 'J')

  await worker(s, `${HW}

${sub(s)} JR 담당(독립 검수 — J 담당과 다른 사람) — guide/handoff/JB26_4Q_BRIEF.md 'JR 독립 검수' ①~⑧을 차례로. J 보고(work/${s.sid}/jb26/R_JB26.md)는 26판 전 쪽을 직접 훑어 문항 목록을 만든 **뒤에** 읽고 견줌.
자료: 26판 쪽 그림 work/jb/${s.sid}_2026/N.jpeg(전부) · 기존 판 work/jb/${s.sid}_2023~2025/ · 지금 사이트 문항 work/${s.sid}/review/questions.md(방금 새로 만든 것 — 새 문항·26판 앞면 포함) · 앞면 목록 work/${s.sid}/front_auto.json · 강의 쪽 이미지 work/${s.sid}/lec/<폴더>/<쪽>.jpg(LECMAP).
틀린 것은 직접 고침(J와 같은 파일 범위 — tools/${s.dir}/{parse_*·assemble·subject·annot·tables·lec_*(자리 표시 제외)}) · 고친 뒤 \`.venv/bin/python tools/${s.dir}/build4.py\` + 고친 것에 해당하는 검사.
보고 work/${s.sid}/jb26/R_JR26.md: 맨 위 한 줄 '26판 쪽 n · 문항 n(J 집계 n) · 빠짐 n · 잘못 묶음 n · 연도 고침 n · 해설 고침 n · 앞면 손질 n' → 문항마다 한 줄(문제 없으면 묶어서) → 사용자 확인.`, `JR:${s.sid}`, 'JR')
  await check(s, 'JR', 'JR')

  await worker(s, `${HW}

${sub(s)} JF 담당(JB 그림 조각) — 지시문 = AGENTS.md 'JF JB 그림 조각 검수' 블록 + RULES.md 0-1 'JB 그림 조각' 줄 + tools/SPEC.md 'JB 그림 조각' 절 + tools/jbfig.py 맨 위 설명 그대로(4Q = 그림 파일 방식 — build4가 조각을 docs/packs/img/${s.sid}/에 씀 · JB 쪽 그림 924폭 — 상자 좌표는 이 픽셀 · tesseract(kor) 없으면 apt-get install -y tesseract-ocr tesseract-ocr-kor).
맡을 id = ① R_JB26.md·R_JR26.md '그림 문항 표'의 새 문항 ② 빌드 뒤 팩에서 '쪽 전체로 확인' 안내가 남은 카드 ③ 앞면이 26판으로 옮겨 간 기존 그림 문항(work/${s.sid}/front_auto.json front[] ∩ tools/${s.dir}/jb_crops.json — 조각이 화면 앞면과 같은 판·쪽을 가리키는지 · 26판 그림이 더 또렷하거나 달라졌으면 26판 쪽으로) ④ 26판에서 표로 된 답이 글층에서 열을 잃어 한 줄씩 이어져 보이는 새 문항(ANAT4 선례 — 답 표를 a 조각으로). 해당 없으면 '맡을 id 0'으로 끝(done=true).
쓸 것: tools/${s.dir}/jb_crops.json(맡은 id 줄만 — 다른 줄 그대로) · 보고 work/_tmp/jbfig/REPORT_${s.sid}_jb26.md(+ 같은 글을 work/${s.sid}/jb26/R_JF26.md로). 빌드는 tools/${s.dir}/build4.py만. 그림 속 글자·답 추측 금지 · 문제 조각(q)에 답 글자 0.`, `JF:${s.sid}`, 'JF')

  const fin = await main(s, 'wrap', `${CHECKS(s)}
8. \`grep -c '버튼에서 쪽 전체로' docs/packs/${s.sid}.js\`(기준본 base/ 값과 견줌 — 늘었으면 실패).
9. 보고 복사(work/는 커밋 안 됨): work/${s.sid}/jb26/R_JB26.md → guide/handoff/trend4q/${s.sid}_R_JB26.md · R_JR26.md → guide/handoff/trend4q/${s.sid}_V_JB26.md · R_JF26.md가 있으면 ${s.sid}_R_JF26.md.
10. 요약(이 단계 summary에): 26판 블록 수 = 기존 연결 a + 새 문항 b · 연도가 는 기존 문항 수 · 앞면 답 바뀐 카드 수 · 새 문항 id 목록 · 자리 표시 강의 몫 수 · '사용자 확인' 줄(두 보고에서 그대로).`, 'Check', false)
  return { sid: s.sid, stage: 'jb', ok: fin.ok, fails: fin.fails, summary: fin.summary.slice(0, 1500) }
}

async function trend(s) {
  return worker(s, `${HW}

${sub(s)} T 담당(교수별 출제 경향 — 25년 4Q 시험 반영) — 지시문 = AGENTS.md 'T 교수별 출제 경향' 블록 + guide/handoff/JB26_4Q_BRIEF.md 'T 경향' 절 그대로.
먼저: work/${s.sid}/jb26/R_JB26.md·R_JR26.md(새 문항 표 · 없으면 guide/handoff/trend4q/${s.sid}_R_JB26.md·_V_JB26.md) · \`.venv/bin/python tools/dump_review.py ${s.sid}\`(questions.md 새로) · \`.venv/bin/python tools/fmt_audit.py ${s.sid}\` · work/${s.sid}/pred26/pred_before.md(없으면 \`.venv/bin/python tools/pred_dump.py ${s.sid}\`).
쓸 것: work/${s.sid}/pred26/TREND_${s.sid}.md(이어 씀 — '2025 4Q 시험(26판)' 절 + 25 문항 × 예상 대조표 + 요약표·강의별 기준 갱신) · tools/${s.dir}/subject.py의 TREND_NOTE·PROF_NOTE·FINAL_NOTE 값(낡은 글만) · work/${s.sid}/jb26/PROF_<교수>.md(교수마다 프로필 몫 — guide/prof/ 파일은 직접 고치지 않음) · 보고 work/${s.sid}/jb26/R_T26.md. 끝에 \`.venv/bin/python tools/${s.dir}/build4.py\` traceback 없음 · TREND를 guide/handoff/trend4q/TREND_${s.sid}.md로 복사.
최종 답의 profs = PROF_<교수>.md를 쓴 교수 이름 목록(파일 이름의 교수 이름 그대로).`, `T:${s.sid}`, 'T', TS)
}
async function profMerge(names, sids) {
  return agent(`${HW.replace('이 일 = 4Q 과목에 새 JB 판(26판 = 2025년 4Q 시험까지)을 반영.', '이 일 = 교수 프로필에 2025년 4Q 시험(26판)을 합침.')}

PROF 담당 — 교수 ${names.join(' · ')}. 지시문 = AGENTS.md 'PROF 교수 프로필' 블록(형식 guide/prof/README.md) 그대로 · 교수마다 guide/prof/<이름>.md(없으면 새로)에 과목별 몫 work/<SID>/jb26/PROF_<이름>.md(과목 ${sids.join('·')} 가운데 있는 것 전부)를 합침: '4Q 기출' 칸들에 2025년 4Q(26판) 줄 · 짤 n/m·형식·탈 출처 꼴 합계를 25년 포함해 다시 · 근거 = 문항 id. 답 내용(사실 글)은 쓰지 않음.
쓸 것: 위 교수들의 guide/prof/<이름>.md만(다른 교수 파일 금지 — 다른 담당이 씀) · 보고 work/_tmp/prof/R_jb26_${names[0]}.md. tools/·docs 수정·빌드 금지.`, O({ label: `PROF:${names[0]}+${names.length - 1}`, phase: 'PROF', schema: WS }))
}
async function predStage(s) {
  if (!s.groups || !s.groups.length) return { sid: s.sid, stage: 'pred', ok: true, summary: '예상 묶음 없음 — 건너뜀' }
  const note = `(12-08 26판 반영 회차 — guide/handoff/JB26_4Q_BRIEF.md '예상 단계' 그대로) 2025년 4Q 시험 문항이 방금 통합됨: 새 문항·연도 는 문항 표 = work/${s.sid}/jb26/R_JB26.md(없으면 guide/handoff/trend4q/${s.sid}_R_JB26.md) · 경향·25 문항 × 예상 대조표 = work/${s.sid}/pred26/TREND_${s.sid}.md('2025 4Q 시험(26판)' 절 — 12-08 갱신) · 12-05에 전 블록 판정·순위가 끝났으므로 이번엔 ① 25년 문항마다 b=·t= 고침(25 문항과 글이 그대로 같은 예상은 꼴 바꿈 — oid=) ② 대조표 '없음' 자리·25 탈 문항 옆 칸·같은 표 다른 행에 새 문항 ③ 순위 다시(guide/handoff/PR_RANK_BRIEF.md — 직전 2년 = 25·24 · 상 = 활성의 1/4~1/3) ④ link_audit '최근 해 예상 연결 없음' △0 — 쪽 이미지는 고치거나 새로 내는 문항의 근거 쪽 + 상 전부만 · 그 밖 블록은 그대로 둠(다시 판정하지 않음) · 자리 표시 강의는 묶음에 없음.${s.note ? ' ' + s.note : ''}`
  const r = await workflow({ scriptPath: BASE + 'q4-pred.js' }, { subjects: [{ sid: s.sid, dir: s.dir, ko: s.ko, groups: s.groups, note }], ...(MDL ? { model: MDL } : {}) })
  const bad = Array.isArray(r) && r.some(x => x == null)
  if (bad) throw new Error(`${s.sid} 예상 하위 run 일부 실패 — resume`)
  const fin = await main(s, 'final', `${CHECKS(s)}
8. \`.venv/bin/python tools/link_audit.py ${s.sid} --md work/_tmp/link_audit_${s.sid}.md\` → '예상 연결 없음' 줄 수(0이어야 함 — 0이 아니면 실패: 문항 id를 fails에).
9. 예상 전(work/${s.sid}/pred26/pred_before.json) → 후: 블록 수 · 강의마다 활성·상/중/하 · 새 문항 수 · oid 수(pred_check 출력 그대로).
10. TREND·예상 보고 복사: work/${s.sid}/pred26/TREND_${s.sid}.md → guide/handoff/trend4q/ · work/${s.sid}/pred26/M_final.md → guide/handoff/trend4q/${s.sid}_M_PRED26.md.`, 'Final', false)
  return { sid: s.sid, stage: 'pred', ok: fin.ok, fails: fin.fails, summary: fin.summary.slice(0, 1500) }
}

const out = []
const S = A.subjects
if (A.stage === 'jb' || A.stage === 'all') {
  const r = await parallel(S.map(s => () => jbStage(s)))
  r.forEach((x, i) => out.push(x || { sid: S[i].sid, stage: 'jb', ok: false, summary: '실패(한도·오류·검사) — 같은 args로 resume' }))
  log(`JB 단계 끝: ${r.filter(Boolean).length}/${S.length}`)
}
if (A.stage === 'pred' || A.stage === 'all') {
  const okS = A.stage === 'all' ? S.filter(s => out.some(x => x.sid === s.sid && x.stage === 'jb' && x.ok)) : S
  const tr = await parallel(okS.map(s => () => trend(s)))   // 장벽: 교수 프로필은 과목들의 몫을 다 모은 뒤 교수마다 한 담당
  const profs = [...new Set(tr.filter(Boolean).flatMap(x => x.profs || []))].sort()
  const chunks = []; for (let i = 0; i < profs.length; i += 6) chunks.push(profs.slice(i, i + 6))
  await parallel(chunks.map(c => () => profMerge(c, okS.map(s => s.sid))))
  const tOK = okS.filter((s, i) => tr[i])
  const r = await parallel(tOK.map(s => () => predStage(s)))
  r.forEach((x, i) => out.push(x || { sid: tOK[i].sid, stage: 'pred', ok: false, summary: '실패(한도·오류) — 같은 args로 resume' }))
  okS.filter((s, i) => !tr[i]).forEach(s => out.push({ sid: s.sid, stage: 'pred', ok: false, summary: 'T 담당 실패 — resume' }))
  log(`예상 단계 끝: ${r.filter(Boolean).length}/${okS.length}`)
}
return out
