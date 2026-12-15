export const meta = {
  name: 'q4-kx',
  description: '해설 디벨롭(KX) — JB·예상 해설을 핵심 정리 + 변형 대비(묻는 꼴 → 답)로 다시 쓰고 독립 검수',
  phases: [{ title: '작성' }, { title: '검수' }],
}
// args = { model: 'opus', note: '(선택) 이번 회차 초점', units: [ { sid: 'HINS', keys: ['BLAW'], chunks: ['전부'] }, … ] }
//   unit 하나 = 담당 한 줄기(작성 X → 검수 V) · keys = 그 줄기가 맡는 강의들(강의마다 parts/annot_<KEY>.txt · tools/<sid>/pexp_<KEY>.txt)
//   chunks = 큰 강의를 나눠 차례로 맡길 때 문항 범위 글(예 ['JB 문항 M01~M21 + 예상 앞 절반', 'JB 문항 M22~M42 + 예상 뒤 절반']) — 같은 파일이라 차례로
const A = args || {}
const MODEL = A.model || 'opus'
const UNITS = A.units || []
const OUT = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' } }, required: ['done', 'summary'] }
const NOTE = A.note ? `\n이번 회차에 특히 볼 것(사용자 지시): ${A.note}\n` : ''   // '해설 다시 손봐 줘' 때 사용자 원문·초점을 args.note로
const head = (u) => `저장소 /home/user/jbl (CLAUDE.md의 '절대 규칙' 그대로 — 내용은 강의자료·JB에서만 · JB 답 글자 불변 · 실리지 않은 출제 연도 금지).\n과목 ${u.sid} · 강의 ${u.keys.join(', ')}.\n먼저 guide/handoff/KX_BRIEF.md를 처음부터 끝까지 읽으세요(이 일의 기준 — 사용자 원문 · 새 K·M 꼴 · 예시 · 금지).\n${NOTE}`
const files = (u) => u.keys.map(k => `- ${k}: 목록 work/${u.sid}/kx/${k}_jobs.md · 고칠 파일 work/${u.sid}/parts/annot_${k}.txt(K·M 줄만 — 머리 줄·A:·N: 줄은 글자 하나 바꾸지 않음) · tools/${u.sid.toLowerCase()}/pexp_${k}.txt(예상 해설 블록 — 없으면 새로) · 원고 tools/${u.sid.toLowerCase()}/lec_${k}.txt · JB 원문·답 work/${u.sid}/review/questions.md · 쪽 이미지 폴더는 work/${u.sid}/review/materials.md`).join('\n')
const rules = `하지 말 것: 위 두 종류 밖의 파일 고치기 · 빌드(build4)·merge_parts·split_parts 돌리기 · 커밋·푸시 · 8747/8731 포트 쓰기. 다른 담당이 같은 과목의 다른 강의 파일을 동시에 고치고 있으니 내 강의 파일만.\n끝내기 전 검사: .venv/bin/python tools/kx_check.py <SID> <KEY…> — ✗ 0(△는 까닭이 맞으면 두고 보고에).`
const xPrompt = (u, ch) => `${head(u)}당신은 **작성 담당**입니다(KX_BRIEF 2·3·4절).\n${files(u)}\n맡은 범위: ${ch}\n\n할 일:\n1. 내 강의의 JB 문항마다 annot 블록의 K:·M: 줄을 새 기준으로 다시 씁니다 — '정답' 한 줄 → **'핵심 정리'(그 문제가 뽑혀 나온 단원 한 덩어리 — 목록이면 전부 · 문제와 따로 읽히게)** → 같이 외울 것/구별 → ⚠ 함정 / '변형 대비'는 한 줄에 '묻는 꼴 → 답' 3~6조각. 옛 K·M의 사실은 버리지 않고 녹입니다. 목록 항목 수·수치는 쪽 이미지(Read)로 직접 확인합니다.\n2. 내 강의의 활성 예상문제를 하나씩 판정합니다(KX_BRIEF 3절 가/나/다/라) — 물려받는 기출의 핵심 정리가 그 문제 단원과 맞으면 그대로, 아니면 pexp 블록(u= 또는 K·M 직접).\n3. 길게 늘이지 않습니다(카드 하나 K+M 4~8줄 · 한 번 훑어 단원이 잡히는 양).\n4. 보고 work/${u.sid}/kx/R_<KEY>.md(강의마다) — KX_BRIEF 4절 5번 항목대로.\n${rules}\n돌려줄 것: done(전부 끝났으면 true) · summary(강의마다 문항 수 · 핵심 정리 못 쓴 문항 · 예상 판정 수 · kx_check 결과 · 사용자 확인 — 8줄 안).`
const vPrompt = (u, ch) => `${head(u)}당신은 **독립 검수 담당**입니다(KX_BRIEF 5절). 작성 담당이 방금 K·M과 pexp 블록을 새로 썼습니다. 작성 보고(work/${u.sid}/kx/R_<KEY>.md)는 참고만 하고 믿지 않습니다 — 원고·쪽 이미지·JB 원문으로 직접 다시 봅니다.\n${files(u)}\n맡은 범위: ${ch}\n고치기 전 글 = work/${u.sid}/kx/annot_before.txt(같은 @id 블록).\n\n문항마다 볼 것:\n① 목록 완전성 — 핵심 정리의 항목 수·낱말이 쪽 이미지·원고와 같은가(빠진 항목 · 자료에 없는 항목)\n② 사실 — 정답 까닭·같이 외울 것·변형 대비의 답이 자료와 같은가 · 연도가 그 문항 배지 연도인가\n③ 혼자 읽히는가 — 문제를 보지 않고 K·M만 읽어도 무슨 단원인지 · 답 없는 가리킴/쪽·조문 번호만 대는 말/'이 문제'·보기 기호가 핵심 정리에 남았는가\n④ 분량 — 한 번 훑을 양인가(늘어졌으면 줄이고, 빈약하면 채움)\n⑤ 옛 K·M에 있던 사실이 사라지지 않았는가\n⑥ 머리 줄·A:·N:이 그대로인가\n예상문제: 물려받는 단원이 그 문제와 맞는지 전부 다시 판정(jobs.md) · pexp 블록의 사실 대조 · 해설이 안 붙는 예상문제(kx_check △)가 정말 붙일 것이 없는지.\n틀린 곳·모자란 곳은 **직접 고칩니다**. 보고 work/${u.sid}/kx/V_<KEY>.md(고친 곳 · 남은 것 · 사용자 확인).\n${rules}\n돌려줄 것: done · summary(강의마다 본 문항 수 · 고친 수(사실/완전성/가리킴/분량) · 남은 것 · kx_check 결과 — 8줄 안).`
const lab = (u) => `${u.sid}:${u.keys.join('+')}`
const results = await pipeline(
  UNITS,
  async (u) => {
    const out = []
    for (const [i, ch] of (u.chunks || ['전부']).entries()) out.push(await agent(xPrompt(u, ch), { label: `X:${lab(u)}${(u.chunks || []).length > 1 ? '#' + (i + 1) : ''}`, phase: '작성', schema: OUT, model: MODEL }))
    return out
  },
  async (xs, u) => {
    const out = []
    for (const [i, ch] of (u.chunks || ['전부']).entries()) out.push(await agent(vPrompt(u, ch), { label: `V:${lab(u)}${(u.chunks || []).length > 1 ? '#' + (i + 1) : ''}`, phase: '검수', schema: OUT, model: MODEL }))
    return { unit: lab(u), x: xs, v: out }
  }
)
return results
