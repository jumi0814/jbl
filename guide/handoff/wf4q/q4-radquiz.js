export const meta = {
  name: 'q4-radquiz',
  description: '12-19 영상치의학 땡시 사진 퀴즈 — 강의 묶음마다 문항(사진 자르기·가림막·답·해설) 만들기 → 독립 검수(쪽 그림으로 답·가림막·번호 다시 확인)',
  phases: [
    { title: '작성', detail: '묶음마다 tools/quiz/rad/<UNIT>.json — 쪽 그림을 직접 보고 문항·좌표 · 미리보기 전수 확인' },
    { title: '검수', detail: '다른 담당이 미리보기 전수 + 쪽 그림으로 답·짝·가림막·빠진 쪽 확인하고 고침' },
  ],
}
// args = 'R1'·'R2'·'R3'(아래 묶음 — 'R1:fable'처럼 모델) 또는 {model?, units: [{u, kind, src, pages?, note}]}
const SETS = {
 "R1": [
  {
   "u": "HNA1",
   "src": "HNA(work/RAD/lec/HNAi)",
   "pages": "1~52",
   "kind": "CT 정상구조물 아틀라스(25 — 허경회 251127(0) 154쪽 · 26 수업은 새 증례 덱이지만 시험 공지 \"CT 정상해부 구조는 반드시 나오니까\" + 20~25 기출 정상구조물 맞추기의 사진 출처) — sec A · 쪽마다 CT에 화살표 + 쪽 아래 캡션(구조물 이름 = 답 · 왼쪽 그림 // 오른쪽 그림) → 캡션은 crop으로 잘라 내고 화살표 있는 그림만(뼈 창·연조직 창 두 장이 나란하면 화살표가 있는 쪽 · 둘 다 있으면 각각) · 화살표가 둘 이상이면 marks 번호 · 기출 구조물(TREND 6-13 목록)은 pr 상 · 정리본 tools/rad/lec_HNA.txt는 자리 표시라 근거 = 쪽 그림 캡션 + JB(H01~H22 — 참고 쪽이 적힌 문항은 그 쪽을 꼭 문항으로)"
  },
  {
   "u": "HNA2",
   "src": "HNA(work/RAD/lec/HNAi)",
   "pages": "53~104",
   "kind": "CT 정상구조물 아틀라스(25 — 허경회 251127(0) 154쪽 · 26 수업은 새 증례 덱이지만 시험 공지 \"CT 정상해부 구조는 반드시 나오니까\" + 20~25 기출 정상구조물 맞추기의 사진 출처) — sec A · 쪽마다 CT에 화살표 + 쪽 아래 캡션(구조물 이름 = 답 · 왼쪽 그림 // 오른쪽 그림) → 캡션은 crop으로 잘라 내고 화살표 있는 그림만(뼈 창·연조직 창 두 장이 나란하면 화살표가 있는 쪽 · 둘 다 있으면 각각) · 화살표가 둘 이상이면 marks 번호 · 기출 구조물(TREND 6-13 목록)은 pr 상 · 정리본 tools/rad/lec_HNA.txt는 자리 표시라 근거 = 쪽 그림 캡션 + JB(H01~H22 — 참고 쪽이 적힌 문항은 그 쪽을 꼭 문항으로)"
  },
  {
   "u": "HNA3",
   "src": "HNA(work/RAD/lec/HNAi)",
   "pages": "105~154",
   "kind": "CT 정상구조물 아틀라스(25 — 허경회 251127(0) 154쪽 · 26 수업은 새 증례 덱이지만 시험 공지 \"CT 정상해부 구조는 반드시 나오니까\" + 20~25 기출 정상구조물 맞추기의 사진 출처) — sec A · 쪽마다 CT에 화살표 + 쪽 아래 캡션(구조물 이름 = 답 · 왼쪽 그림 // 오른쪽 그림) → 캡션은 crop으로 잘라 내고 화살표 있는 그림만(뼈 창·연조직 창 두 장이 나란하면 화살표가 있는 쪽 · 둘 다 있으면 각각) · 화살표가 둘 이상이면 marks 번호 · 기출 구조물(TREND 6-13 목록)은 pr 상 · 정리본 tools/rad/lec_HNA.txt는 자리 표시라 근거 = 쪽 그림 캡션 + JB(H01~H22 — 참고 쪽이 적힌 문항은 그 쪽을 꼭 문항으로)",
   "note": "p.106~149 = 근육·구조 개별 쪽(같은 구조물의 여러 단면 묶음) — 기출 구조물은 단면마다 문항"
  },
  {
   "u": "HN1a",
   "src": "HN1(work/RAD/lec/HN1i) 증례 #1(어린 남자아이 개구 장애)",
   "pages": "1~99",
   "kind": "26 덱(허경회 두경부 영상해부학 — 증례 CT 전 단면 · 빨간 글 상자 = 26 학습부 필기 이름표·판독 메모) — 이름표가 붙은 쪽 = sec A(정상구조물 — 이름표 글 상자를 masks로 가리고 선은 남김 · 한 쪽에 이름표가 여럿이면 marks 번호 · 26 수업에서 짚은 구조물이라 pr 상) · 병소·증례 쪽 = sec B(슬라이드 질문 그대로: \"병소가 기원한 것으로 추정되는 정상 구조물 명칭(1)을 쓰고, 병소의 impression(2)을 쓰시오\" · \"어떤 병적인 변화가 관찰되는지\" · 답 = 26 필기 판정 글자 — 정리본 tools/rad/lec_HN1.txt·lec_HN2.txt) · 26 예고 \"땡시로만 문제 출제 예정 · 정상구조물, 병소를 물어보는 문제일 것\"(HN2 p.127) · 수업 화면 촬영 쪽(비교 증례)도 sec B",
   "note": "이름표 쪽 p.54·64·65·66·81·83·84·88·92·94 등(저작근) · p.89 판정(lateral pterygoid m. 기원 · 횡문근육종) · 연속 단면은 대표 장만"
  }
 ],
 "R2": [
  {
   "u": "HN1b",
   "src": "HN1(work/RAD/lec/HN1i) 증례 #2(고름) + 비교 증례",
   "pages": "100~160",
   "kind": "26 덱(허경회 두경부 영상해부학 — 증례 CT 전 단면 · 빨간 글 상자 = 26 학습부 필기 이름표·판독 메모) — 이름표가 붙은 쪽 = sec A(정상구조물 — 이름표 글 상자를 masks로 가리고 선은 남김 · 한 쪽에 이름표가 여럿이면 marks 번호 · 26 수업에서 짚은 구조물이라 pr 상) · 병소·증례 쪽 = sec B(슬라이드 질문 그대로: \"병소가 기원한 것으로 추정되는 정상 구조물 명칭(1)을 쓰고, 병소의 impression(2)을 쓰시오\" · \"어떤 병적인 변화가 관찰되는지\" · 답 = 26 필기 판정 글자 — 정리본 tools/rad/lec_HN1.txt·lec_HN2.txt) · 26 예고 \"땡시로만 문제 출제 예정 · 정상구조물, 병소를 물어보는 문제일 것\"(HN2 p.127) · 수업 화면 촬영 쪽(비교 증례)도 sec B",
   "note": "p.107 OKC 판정 · p.156~160 retention pseudocyst 비교 증례"
  },
  {
   "u": "HN2a",
   "src": "HN2(work/RAD/lec/HN2i)",
   "pages": "1~64",
   "kind": "26 덱(허경회 두경부 영상해부학 — 증례 CT 전 단면 · 빨간 글 상자 = 26 학습부 필기 이름표·판독 메모) — 이름표가 붙은 쪽 = sec A(정상구조물 — 이름표 글 상자를 masks로 가리고 선은 남김 · 한 쪽에 이름표가 여럿이면 marks 번호 · 26 수업에서 짚은 구조물이라 pr 상) · 병소·증례 쪽 = sec B(슬라이드 질문 그대로: \"병소가 기원한 것으로 추정되는 정상 구조물 명칭(1)을 쓰고, 병소의 impression(2)을 쓰시오\" · \"어떤 병적인 변화가 관찰되는지\" · 답 = 26 필기 판정 글자 — 정리본 tools/rad/lec_HN1.txt·lec_HN2.txt) · 26 예고 \"땡시로만 문제 출제 예정 · 정상구조물, 병소를 물어보는 문제일 것\"(HN2 p.127) · 수업 화면 촬영 쪽(비교 증례)도 sec B"
  },
  {
   "u": "HN2b",
   "src": "HN2(work/RAD/lec/HN2i)",
   "pages": "65~127",
   "kind": "26 덱(허경회 두경부 영상해부학 — 증례 CT 전 단면 · 빨간 글 상자 = 26 학습부 필기 이름표·판독 메모) — 이름표가 붙은 쪽 = sec A(정상구조물 — 이름표 글 상자를 masks로 가리고 선은 남김 · 한 쪽에 이름표가 여럿이면 marks 번호 · 26 수업에서 짚은 구조물이라 pr 상) · 병소·증례 쪽 = sec B(슬라이드 질문 그대로: \"병소가 기원한 것으로 추정되는 정상 구조물 명칭(1)을 쓰고, 병소의 impression(2)을 쓰시오\" · \"어떤 병적인 변화가 관찰되는지\" · 답 = 26 필기 판정 글자 — 정리본 tools/rad/lec_HN1.txt·lec_HN2.txt) · 26 예고 \"땡시로만 문제 출제 예정 · 정상구조물, 병소를 물어보는 문제일 것\"(HN2 p.127) · 수업 화면 촬영 쪽(비교 증례)도 sec B",
   "note": "p.127 = 시험 예고 필기 쪽(문항 아님 — tip 근거)"
  },
  {
   "u": "JB1",
   "src": "JB 기출 사진(그림이 실린 JB 문항 — work/RAD/review/questions.md에서 그림 문항 · tools/rad/jb_crops.json의 q 상자(문제 그림 자리) · JB 쪽 그림 work/jb/RAD_2026·RAD_2025·RAD_2024·RAD_2023/<쪽>.jpeg) + 25 증례 덱 HC1·HC2·HC3·HD1·HD2·HD3(work/RAD/lec/HC1i … — 기출 축: 24 X01·X02 · 25 증례)",
   "kind": "sec C — JB에 그림이 실린 문항을 **JB 그림 그대로**(문제 그림만 crop — 답·해설 글자는 자름 · \"jb\": {\"ed\",\"page\"}) · q = JB 문제 글(짧게 — 번호·연도 괄호는 빼고 물음만) · a = JB 답 글자 그대로(가장 최신 판) · JB에 그림이 없고 \"예상 사진\"·참고 쪽만 적힌 문항(H01 등)은 그 참고 쪽(강의 쪽 그림)으로 sec C 문항(lec·page) · 같은 문항이 여러 판에 실렸으면 가장 선명한 판 하나 · 25 증례 덱은 기출이 닿은 쪽(X01·X02·25년 증례 문항의 CT·파노라마)과 교수 피드백이 적힌 대표 사진만 sec B pr 중(26 수업 증례가 아님) · jb_crops.json의 상자 좌표는 그 파일의 꼴(쪽 % 인지 확인 — tools/jbfig.py·SPEC \"JB 그림 조각\")을 읽고 옮김"
  }
 ],
 "R3": [
  {
   "u": "PTLPER",
   "src": "PTL(work/RAD/lec/PTLi 28쪽 — 허민석 치아 주위 방사선투과성 병소 26) + PER(work/RAD/lec/PERi 76쪽 — 허민석 치주질환의 영상진단 26)",
   "kind": "26 덱(교수 케이스) — sec B: 병소 사진(파노라마·치근단·CBCT·CT·MR)마다 \"이 영상의 impression은?\"(그 교수 기출 꼴 — TREND) · 답 = 슬라이드 제목·캡션·26 필기의 진단명 글자 · 26 필기 상자(판독 메모·\"땡시\"·\"시험\" 표시)는 masks로 가리고 펼치면 보이게 · see = 필기가 짚은 판독 소견 · key = 정리본의 감별 포인트 · 교과서 그림 캡션(\"그림 22-10. 편평세포암종 …\")이 사진 아래 있으면 crop/masks로 가림 · 수업 화면을 찍은 사진은 스크린 안 영상만 crop · 용어·분류 도식 쪽(변연 4종 · 다방성 5종 같은 그림 라벨)은 그림빵 꼴(라벨 masks)로 sec B pr 중 · 글만 있는 쪽은 건너뜀 · 이미 검수된 그림빵 예상(tools/rad/pred.txt f=<KEY>:<쪽>)이 있는 쪽은 꼭 포함",
   "note": "PER = 치주 영상(골소실 양상·단계 사진 — \"그림 보고 단계/소견\" 꼴 · staging 표는 그림빵 꼴 1) · 글 문항 축(법규·지필)은 이 퀴즈 범위 밖"
  },
  {
   "u": "PTO",
   "src": "PTO(work/RAD/lec/PTOi 50쪽 — 조규동 치아 주위 방사선불투과성 병소 26)",
   "kind": "26 덱(교수 케이스) — sec B: 병소 사진(파노라마·치근단·CBCT·CT·MR)마다 \"이 영상의 impression은?\"(그 교수 기출 꼴 — TREND) · 답 = 슬라이드 제목·캡션·26 필기의 진단명 글자 · 26 필기 상자(판독 메모·\"땡시\"·\"시험\" 표시)는 masks로 가리고 펼치면 보이게 · see = 필기가 짚은 판독 소견 · key = 정리본의 감별 포인트 · 교과서 그림 캡션(\"그림 22-10. 편평세포암종 …\")이 사진 아래 있으면 crop/masks로 가림 · 수업 화면을 찍은 사진은 스크린 안 영상만 crop · 용어·분류 도식 쪽(변연 4종 · 다방성 5종 같은 그림 라벨)은 그림빵 꼴(라벨 masks)로 sec B pr 중 · 글만 있는 쪽은 건너뜀 · 이미 검수된 그림빵 예상(tools/rad/pred.txt f=<KEY>:<쪽>)이 있는 쪽은 꼭 포함"
  },
  {
   "u": "TRL",
   "src": "TRL(work/RAD/lec/TRLi 71쪽 — 조규동 치아와 관련없는 방사선투과성 병소 26)",
   "kind": "26 덱(교수 케이스) — sec B: 병소 사진(파노라마·치근단·CBCT·CT·MR)마다 \"이 영상의 impression은?\"(그 교수 기출 꼴 — TREND) · 답 = 슬라이드 제목·캡션·26 필기의 진단명 글자 · 26 필기 상자(판독 메모·\"땡시\"·\"시험\" 표시)는 masks로 가리고 펼치면 보이게 · see = 필기가 짚은 판독 소견 · key = 정리본의 감별 포인트 · 교과서 그림 캡션(\"그림 22-10. 편평세포암종 …\")이 사진 아래 있으면 crop/masks로 가림 · 수업 화면을 찍은 사진은 스크린 안 영상만 crop · 용어·분류 도식 쪽(변연 4종 · 다방성 5종 같은 그림 라벨)은 그림빵 꼴(라벨 masks)로 sec B pr 중 · 글만 있는 쪽은 건너뜀 · 이미 검수된 그림빵 예상(tools/rad/pred.txt f=<KEY>:<쪽>)이 있는 쪽은 꼭 포함"
  },
  {
   "u": "MIX",
   "src": "MIX(work/RAD/lec/MIXi 50쪽 — 허민석 치아와 관련이 없는 혼합성/방사선불투과성 병소 26)",
   "kind": "26 덱(교수 케이스) — sec B: 병소 사진(파노라마·치근단·CBCT·CT·MR)마다 \"이 영상의 impression은?\"(그 교수 기출 꼴 — TREND) · 답 = 슬라이드 제목·캡션·26 필기의 진단명 글자 · 26 필기 상자(판독 메모·\"땡시\"·\"시험\" 표시)는 masks로 가리고 펼치면 보이게 · see = 필기가 짚은 판독 소견 · key = 정리본의 감별 포인트 · 교과서 그림 캡션(\"그림 22-10. 편평세포암종 …\")이 사진 아래 있으면 crop/masks로 가림 · 수업 화면을 찍은 사진은 스크린 안 영상만 crop · 용어·분류 도식 쪽(변연 4종 · 다방성 5종 같은 그림 라벨)은 그림빵 꼴(라벨 masks)로 sec B pr 중 · 글만 있는 쪽은 건너뜀 · 이미 검수된 그림빵 예상(tools/rad/pred.txt f=<KEY>:<쪽>)이 있는 쪽은 꼭 포함",
   "note": "26 필기 \"땡시 빈출\"·\"맨날 땡시에 나옴\" 표시 쪽(phlebolith · FOD 등)은 pr 상 + tip"
  },
  {
   "u": "CTMRIMP",
   "src": "CTMR(work/RAD/lec/CTMRi 44쪽 — 조규동 CT 및 MRI의 임상적 이용 26) + IMP(work/RAD/lec/IMPi 87쪽 — 이삼선 임플란트를 위한 영상진단 26)",
   "kind": "26 덱(교수 케이스) — sec B: 병소 사진(파노라마·치근단·CBCT·CT·MR)마다 \"이 영상의 impression은?\"(그 교수 기출 꼴 — TREND) · 답 = 슬라이드 제목·캡션·26 필기의 진단명 글자 · 26 필기 상자(판독 메모·\"땡시\"·\"시험\" 표시)는 masks로 가리고 펼치면 보이게 · see = 필기가 짚은 판독 소견 · key = 정리본의 감별 포인트 · 교과서 그림 캡션(\"그림 22-10. 편평세포암종 …\")이 사진 아래 있으면 crop/masks로 가림 · 수업 화면을 찍은 사진은 스크린 안 영상만 crop · 용어·분류 도식 쪽(변연 4종 · 다방성 5종 같은 그림 라벨)은 그림빵 꼴(라벨 masks)로 sec B pr 중 · 글만 있는 쪽은 건너뜀 · 이미 검수된 그림빵 예상(tools/rad/pred.txt f=<KEY>:<쪽>)이 있는 쪽은 꼭 포함",
   "note": "CTMR = CT·MR 영상 증례(창·조영·T1/T2 구분 같은 \"이 영상은 무엇\" 꼴 포함) · IMP = 인접 해부 구조(sinus septum · PSAA · NPC · mandibular canal · mental foramen 등 — 영상에서 구조물 짚기)·식립 전후 영상 판독"
  }
 ]
}
const AK = typeof args === 'string' ? args.replace(/[^A-Za-z0-9:\-]/g, '').split(':') : null
const UNITS = AK ? SETS[AK[0]] : args.units
const MODEL = (AK ? AK[1] : (args && args.model)) || 'fable'
if (!Array.isArray(UNITS)) throw new Error("args = 'R1'·'R2'·'R3' 또는 {units: […]}")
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
const out = await pipeline(UNITS,
  async u => { phase('작성'); let r = null; for (let k = 0; k < 3; k++) { r = await agent(wPrompt(u) + (k ? `\n(앞 담당이 다 못 끝냄 — 파일·보고를 읽고 남은 쪽만 이어서 · ${k + 1}번째)` : ''), { label: `W:${u.u}${k ? '#' + (k + 1) : ''}`, phase: '작성', model: MODEL, schema: WS }); if (!r || r.done) break } return r },
  async (r, u) => { const v = await agent(vPrompt(u), { label: `V:${u.u}`, phase: '검수', model: MODEL, schema: WS }); return { unit: u.u, w: r, v } })
return out
