export const meta = {
  name: 'q4-radquiz',
  description: '12-19 영상치의학 땡시 사진 퀴즈 — 강의 묶음마다 문항(사진 자르기·가림막·답·해설) 만들기 → 독립 검수(쪽 그림으로 답·가림막·번호 다시 확인)',
  phases: [
    { title: '작성', detail: '묶음마다 tools/quiz/rad/<UNIT>.json — 쪽 그림을 직접 보고 문항·좌표 · 미리보기 전수 확인' },
    { title: '검수', detail: '다른 담당이 미리보기 전수 + 쪽 그림으로 답·짝·가림막·빠진 쪽 확인하고 고침' },
  ],
}
// args = {model?, units: [{u, kind, src, pages?, note}]}
const MODEL = (args && args.model) || 'fable'
const WS = { type: 'object', properties: { done: { type: 'boolean' }, n: { type: 'number' }, summary: { type: 'string' } }, required: ['done', 'summary'] }
const H = `저장소 /home/user/jbl. 파이썬 .venv/bin/python(믿지 않는 파일은 -I). 보고는 한국어.
먼저 읽기: guide/handoff/RAD_QUIZ_BRIEF.md(전부 — 이 일의 규칙) · CLAUDE.md '절대 규칙' · guide/handoff/trend4q/TREND_RAD.md에서 맡은 강의 절(6절)과 10절 · tools/rad/subject.py TREND_NOTE·MENT_PROF.
금지: tools/quiz/rad/<맡은 UNIT>.json과 보고 파일 말고는 고치지 않음(정리본·pred·annot·subject.py·빌드·커밋·git stash 금지) · 같은 시각에 다른 묶음 담당이 돈다(다른 UNIT 파일을 건드리지 않음) · 로컬 서버 포트 8747·8731 쓰지 않음.
자료는 쪽 그림을 Read로 직접 본다(OCR·글층은 보조) — 한 번에 여러 쪽을 보려면 PIL로 여러 쪽을 한 장에 붙여(scratchpad /tmp/claude-0/s/462162994958/scratchpad/ 아래) Read. 내용은 강의자료·JB에서만(자체 지식 금지).`
function wPrompt(u) {
  return `${H}
너는 영상치의학 땡시 사진 퀴즈 **문항 작성 담당**. 맡은 묶음 = ${u.u} — ${u.src}${u.pages ? ` · 쪽 범위 ${u.pages}` : ''}.
만들 것: tools/quiz/rad/${u.u}.json(RAD_QUIZ_BRIEF '문항 파일' 꼴 그대로 — 파이썬 json.dump로 씀) · 보고 work/RAD/quiz/R_${u.u}.md.
이 묶음의 성격: ${u.kind}
${u.note ? '특히: ' + u.note : ''}
차례:
1. 맡은 쪽을 전부 본다(쪽 그림 — 8~12쪽씩 한 장에 붙여 훑고, 문항으로 만들 쪽은 한 쪽씩 다시). 쪽마다 '무엇을 물을 수 있는가'를 적어 둠(구조물 이름표·캡션 / 병소·증례 사진 / 글뿐 → 건너뜀).
2. 정리본(tools/rad/lec_<KEY>.txt)·JB(work/RAD/review/questions.md — 없으면 .venv/bin/python tools/dump_review.py RAD)에서 그 쪽의 답·필기·기출 연결을 찾음. 이미 있는 그림빵 예상(tools/rad/pred.txt의 f=<KEY>:<쪽> | m=… 블록)은 가림 좌표·답을 참고하되 쪽 그림으로 다시 확인.
3. 문항을 만든다 — 좌표는 눈금 그림(.venv/bin/python tools/quiz/qz_preview.py RAD --page <KEY>:<쪽>)을 Read해서 잡음(어림으로 적지 않음). crop = 사진 테두리 · masks = 그림 안 답 글자 · marks = 번호가 필요할 때만.
4. .venv/bin/python tools/quiz/qz_preview.py RAD ${u.u} → 미리보기 그림을 **전부 Read**(한 장에 6문항 — 왼쪽 = 시험 화면, 오른쪽 = 가림막 걷은 것): ⓐ 왼쪽에 답 글자·힌트가 남았는지 ⓑ 가림막이 병소·구조물을 덮지 않는지 ⓒ 번호가 맞는 화살표 옆인지 ⓓ 사진이 잘리거나 여백이 너무 크지 않은지 → 고치고 다시 미리보기(고친 문항만: qz_preview.py RAD ${u.u} <id …>). 꼴 검사 ✗ 0.
5. 보고(work/RAD/quiz/R_${u.u}.md): 문항 수(sec·pr별) · 구조물/병소 목록(grp — 몇 장씩) · 건너뛴 쪽과 까닭 · 짝이 불확실해 번호를 안 매긴 문항 · 정리본·기출에서 찾은 어긋남 · 사용자 확인.
분량이 많으면 쪽 차례대로 하다가 한도 전에 파일을 저장하고 done=false로 '어디까지'를 보고(다음 담당이 이어 감 — 파일이 이미 있으면 읽고 남은 쪽만).
최종 답 = schema(done · n = 문항 수 · summary = 5줄).`
}
function vPrompt(u) {
  return `${H}
너는 영상치의학 땡시 사진 퀴즈 **독립 검수 담당**(작성 담당과 다른 눈 — 작성 보고를 믿지 말고 쪽 그림으로 다시). 맡은 묶음 = ${u.u} — ${u.src}${u.pages ? ` · 쪽 범위 ${u.pages}` : ''}. 파일 tools/quiz/rad/${u.u}.json · 작성 보고 work/RAD/quiz/R_${u.u}.md · 검수 보고 work/RAD/quiz/V_${u.u}.md.
이 묶음의 성격: ${u.kind}
${u.note ? '특히: ' + u.note : ''}
차례:
1. .venv/bin/python tools/quiz/qz_preview.py RAD ${u.u} → 미리보기 **전부 Read**. 문항마다 먼저 왼쪽(시험 화면)만 보고 '이 화면만으로 무엇을 묻는지 분명한가 · 답 글자가 새는가'를 판단한 뒤 오른쪽·답과 견줌.
2. 문항마다 그 쪽 그림(필요하면 눈금 그림)으로 확인: ⓐ **답이 맞는가** — 이름표·캡션·필기·JB 답 글자와 같은가(철자 포함 · 자료에 없는 이름으로 바꿨으면 되돌림) ⓑ **번호 ↔ 이름 짝**(화살표 끝이 닿은 자리 — 25 아틀라스는 캡션 순서·같은 구조물이 이름표로 나온 다른 쪽(26 덱 포함)과 견줌 · 확신이 안 서면 번호를 빼고 '모두 쓰시오' 꼴로 바꿈) ⓒ 가림막이 답 글자를 다 덮고 병소·구조물은 안 덮는가 ⓓ crop이 사진을 자르지 않는가 ⓔ see·key·dd·tip 글이 정리본·필기 글자인가(자체 지식 문장은 지움) ⓕ jbq·yrs가 questions.md와 맞는가(배지에 없는 해 금지) ⓖ pr이 BRIEF 기준에 맞는가.
3. **빠진 것 찾기**: 맡은 쪽 범위를 다시 훑어(여러 쪽을 붙여서) 이름표·캡션이 있는데 문항이 없는 구조물, 문항이 없는 증례 사진을 찾아 **더함**(같은 꼴로 · 더한 문항도 미리보기 확인). 작성 담당이 done=false로 남긴 쪽이 있으면 그 쪽도 채움.
4. 고친 뒤 qz_preview.py 꼴 검사 ✗ 0 · 고친·더한 문항 미리보기 다시 Read.
5. 검수 보고(work/RAD/quiz/V_${u.u}.md): 본 문항 수 · 고친 것(답 n · 짝 n · 가림막 n · 좌표 n · 글 n) · 더한 문항 n · 뺀 문항 n(까닭) · 끝 문항 수(sec·pr별) · 남은 의심 · 사용자 확인.
최종 답 = schema(done · n = 끝 문항 수 · summary = 5줄).`
}
const out = await pipeline(args.units,
  async u => { phase('작성'); let r = null; for (let k = 0; k < 3; k++) { r = await agent(wPrompt(u) + (k ? `\n(앞 담당이 다 못 끝냄 — 파일·보고를 읽고 남은 쪽만 이어서 · ${k + 1}번째)` : ''), { label: `W:${u.u}${k ? '#' + (k + 1) : ''}`, phase: '작성', model: MODEL, schema: WS }); if (!r || r.done) break } return r },
  async (r, u) => { const v = await agent(vPrompt(u), { label: `V:${u.u}`, phase: '검수', model: MODEL, schema: WS }); return { unit: u.u, w: r, v } })
return out
