export const meta = {
  name: 'q4-memo1209',
  description: '같은 이름으로 다시 올라온 26 자료(필기 문장이 다듬어짐) — 강의마다 필기 인용 갱신 → 독립 확인',
  phases: [{ title: 'U', detail: '바뀐 쪽마다 옛 필기 인용을 새 글자로 · 새 시험 재료 더함' }, { title: 'UV', detail: '독립 확인 — 바뀐 쪽 전부 새 쪽 그림 · 옛 문구 잔존' }],
}
const KEYS = (args && args.keys) || ['SFA', 'SFB', 'TEMS', 'REP']
const O = o => ({ ...o, model: 'opus' })
const DS = { type: 'object', properties: { done: { type: 'boolean' }, summary: { type: 'string' }, main_items: { type: 'array', items: { type: 'string' } } }, required: ['done', 'summary', 'main_items'] }
const B = `저장소 /home/user/jbl. 파이썬 .venv/bin/python. 보고는 한국어. 사용자 지시 원문 = guide/피드백기록.md 맨 아래 줄(12-09 "수정된 자료들 … 반영"). 규칙 = .claude/skills/jbl-update/RULES.md 0절(내용은 강의자료와 JB에서만)·9절(필기 표시)·14절(4Q).
과목 CONS4(tools/cons4/ · 임상치과보존학). 배경: 26 강의 PDF 4개가 **같은 이름으로 다시 올라옴**(12-09) — 슬라이드·쪽 수는 그대로이고 쪽마다 붙은 학습부 필기(요약 문장·필기 상자)가 다듬어지거나 더해짐. 정리본·해설·표·예상이 옛 필기 글자를 인용한 곳을 새 자료 글자로 맞추는 일(경미 갱신 — RULES 12 '사용자 표시 보존': 바뀐 줄만 고침).
같은 시각에 같은 과목 다른 강의 담당이 돎 — 맡은 파일만. build4·merge_parts(--check 말고)·split_parts·rehub·커밋·브라우저 금지. 읽기는 한 응답에 여러 개 나란히(쪽 그림 8장씩).`
const files = k => `tools/cons4/lec_${k}.txt · work/CONS4/parts/annot_${k}.txt · work/CONS4/parts/tables_${k}.txt · work/CONS4/parts/pred_${k}.txt`
const res = await pipeline(KEYS,
  k => agent(`${B}

강의 ${k} — **갱신 담당(U)**. 차이 목록 = work/CONS4/upd1209/${k}_diff.md(쪽마다 옛 글층 줄 '-' / 새 글층 줄 '+') · 옛 추출본 = work/CONS4/upd1209/old/ · 새 쪽 그림 = work/CONS4/lec/${k}i/<쪽>.jpg · 새 글층 = work/CONS4/mat/<그 폴더>/t/<쪽>.txt.
맡은 파일 = ${files(k)}.
할 일(바뀐 쪽 전부):
1. 새 쪽 그림을 Read(바뀐 쪽 전부 — 필기 상자·요약 문장이 글층과 같은지 · 슬라이드 본문은 안 바뀜).
2. 맡은 파일에서 그 쪽의 **옛 필기를 인용한 곳**({n:…} · ✍ U: 줄 · P: 줄 · "26 필기"·'필기' 인용 · annot A/K/N 줄 · 표 칸 · 예상 답·why)을 찾아 **새 필기 글자 그대로** 바꿈. 찾는 법: diff의 '-' 줄에서 뜻 있는 조각(8~14자)을 뽑아 grep. 뜻이 같게 다듬어진 문장 = 글자만 새것으로(인용 길이는 지금 인용이 쓰던 범위만큼) · 옛 필기에만 있고 새 자료에서 사라진 내용 = 그 인용을 지움(그 줄이 필기 인용뿐이면 줄째 · 슬라이드 글이 섞였으면 필기 부분만) · 슬라이드 글(필기 아님)은 건드리지 않음.
3. 새 필기에 **새로 생긴 시험 재료**(강조·예고·수치·함정·감별)가 있으면 그 쪽을 다루는 카드에 ✍ 줄/{e:}로 더함(자료 글자 그대로 · 이미 있는 말이면 더하지 않음 · 요약 문장이 슬라이드 글을 되풀이한 것뿐이면 더하지 않음).
4. 🔑 '=' 줄과 ⚡ 'M:' 줄은 옛 필기 글자를 그대로 인용하고 있을 때만 그 인용 부분만 최소로(플래시카드 기록) · 표는 guide/handoff/TBL_FMT_BRIEF.md 1절 줄 꼴 유지 · JB 원문·카드 제목(##)·#TBL 제목은 그대로.
5. 끝 검사: \`.venv/bin/python tools/check_lec.py CONS4 ${k}\` ✗0 · \`.venv/bin/python tools/merge_parts.py CONS4 --check\` 통과 · \`.venv/bin/python tools/pred_check.py CONS4 --file work/CONS4/parts/pred_${k}.txt\` ✗0 · diff의 '-' 줄 조각으로 다시 grep해 옛 문구 잔존 0(남긴 것은 까닭).
보고 work/CONS4/upd1209/U_${k}.md: 맨 위 '본 쪽 n/N' → 쪽마다 한 줄(인용 n곳 고침 '옛 → 새' / 인용 없음 / 새로 더함 / 지움) → 🔑·⚡ 줄을 고친 곳(플래시카드 기록이 끊길 수 있는 줄) → 메인 몫·사용자 확인.
최종 답 = schema(done · summary = 바뀐 쪽 n 다 봄 · 인용 고침 a곳(원고 · 해설 · 표 · 예상) · 지움 b · 새로 더함 c · 🔑/⚡ 고침 d · 끝 검사 결과 · main_items).`, O({ label: `U:CONS4:${k}`, phase: 'U', schema: DS })),
  (prev, k) => agent(`${B}

강의 ${k} — **독립 확인 담당(UV)**. 차이 목록 work/CONS4/upd1209/${k}_diff.md · 갱신 담당 보고 work/CONS4/upd1209/U_${k}.md · 맡은 파일(직접 고침) = ${files(k)}.
갱신 담당이 한 말: ${prev && prev.summary ? prev.summary.slice(0, 600) : '(없음 — 보고 파일로)'}
할 일: ① 바뀐 쪽 **전부** 새 쪽 그림(work/CONS4/lec/${k}i/<쪽>.jpg)을 Read — 맡은 파일의 그 쪽 필기 인용이 새 자료 글자와 같은지(글자 하나하나 · 쪽 번호) · 새로 더한 줄이 자료 글자 그대로이고 그 카드 내용에 맞는지 ② diff의 '-' 줄 조각(8~14자)을 모두 grep해 옛 문구가 남은 곳을 찾음(슬라이드 글과 겹쳐 남은 것은 됨 — 까닭) ③ 갱신 담당이 **지운** 인용이 정말 새 자료에서 사라진 내용인지(새 쪽 그림에 있으면 되살림) ④ 바뀐 줄 밖의 글이 손대어지지 않았는지(\`git diff tools/cons4/lec_${k}.txt\`로 바뀐 줄만 봄 — 필기와 무관한 바꿔 쓰기는 되돌림) ⑤ 끝 검사(check_lec · merge_parts --check · pred_check --file) → 보고 work/CONS4/upd1209/UV_${k}.md(대조한 인용 n · 고침 '전 → 후' · 되살림 · 되돌림 · 남은 것).
최종 답 = schema(done · summary = 바뀐 쪽 n 다 봄 · 인용 대조 n(통과 a · 고침 b) · 옛 문구 잔존 n · 되돌림 n · 끝 검사 결과 · main_items).`, O({ label: `UV:CONS4:${k}`, phase: 'UV', schema: DS })).then(r => ({ key: k, u: prev, uv: r })))
return res.map((x, i) => x ? { key: x.key, ok: !!(x.u && x.u.done && x.uv && x.uv.done), u: x.u && x.u.summary.slice(0, 500), uv: x.uv && x.uv.summary.slice(0, 500), main: [...((x.u && x.u.main_items) || []), ...((x.uv && x.uv.main_items) || [])].slice(0, 10) } : { key: KEYS[i], ok: false, u: '실패 — resume' })
