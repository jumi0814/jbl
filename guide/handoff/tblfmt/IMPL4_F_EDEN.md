# F_EDEN — IMPL4 표 손질(줄바꿈 + 가벼운 내용 검토) · 12-09

맡은 조각: work/IMPL4/parts/tables_EDEN.txt (기준본 work/IMPL4/tblfmt/before/tables_EDEN.txt 그대로)

## 결과 (tbl_fmtcheck 출력)
IMPL4 EDEN: 표 8 → 8 · 줄바꿈만 17칸 · 덧붙임 22칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- 덧붙임 22칸 가운데 13칸은 표시 `{n:A · B}` → `{n:A} / {n:B}`로 닫고 다시 연 것뿐(낱말 그대로 — 검사기가 `} {n:` 글자 때문에 덧붙임으로 셈). 내용 덧붙임 = 9칸(아래).

## 열마다 정한 기준
- 전체정리표 ①② '핵심(슬라이드)': 정의 + 같은 이름처럼 사실 둘이면 ` / ` · 짧은 칸 그대로.
- '외울 목록·수치': ①②③ 목록 = 빌드가 번호마다 나눔(그대로) · 갈래·라벨이 여럿이면 라벨마다 한 줄(Overdenture vs Fixed 4갈래 · 환자 요소 3 세부) · `라벨 값 · 값`(하악 2 … · 4 …)은 한 줄 유지 · POOR TREATMENT PLAN 9개는 원고 번호 ①~⑨를 붙여 번호마다 줄.
- '함정·구별': 서로 다른 사실(필기·26 강조·JB 철자) = 한 줄씩 · 같은 종류 짧은 나열(square 2 · ovoid 3 · v shape 4)은 한 줄.
- '★ 시험': 칩 하나 + 설명 = 한 줄(이미 그런 꼴 · 최소 개수 표 기출 칸만 `〃 / {jb:E05}`로).
- 검사 양식 25항목 '판정 칸': 부위 열의 두 갈래(Anterior · Posterior / quantity · quality)와 짝이 되는 두 척도는 줄 나눔(20·22) · 25 Prognosis 3줄 · 나머지(한 척도) 그대로. '필기': 사실 둘이고 긴 칸(17)만 나눔.
- DeBoer 표 · 최소 개수 표 · 선택지 표 '필기': 서로 다른 필기 둘 이상이면 표시를 닫고 다시 열어 한 줄씩.
- arch form 표 '상악 overdenture'·'하악 bar 설계': 사실마다 한 줄(Square·Taper 행 같은 꼴).
- 7가지 짝 표 · N: 줄: 그대로.

## 덧붙인 것(근거 = tools/impl4/lec_EDEN.txt 줄 — 글자 그대로)
1. ② For the success of osseointegration · 외울 목록: 4요소마다 세부(systemic health · Adequate bone quality & quantity / 2-stage/ 1-stage · Immediate/ early/ delayed loading / Minimal tissue violence · Cooling · Drilling · Modified surgery in poor bone / passive fit of prosthetic superstructure · correct occlusal relationships) — 원고 218-221(p.17 표) · 까닭: {jb:E08}(25) 답이 바로 이 세부인데 표엔 4요소 이름뿐.
2. 같은 행 함정: ⚠ JB 'bond'·'drillling' = JB 철자 ↔ 슬라이드 'Adequate bone quality & quantity'·'Cooling'·'Drilling'(원고 229 · 슬라이드는 Cooling/Drilling 두 줄이라 ' / ' 대신 따로 따옴) + 26 강조 {e:{n:수술 자신 없다면 surgical stent꼭 만드세요!(26)}}(원고 228 — 표 어디에도 없던 26 강조).
3. Prosthodontic Consideration · 외울 목록: 7가지 중 3개만 있던 것을 ①~⑦ 전부로(기능적 고려 · 심미적 고려 (특히, 전치부 포함) · implant system · 연조직 처치 더함) — 원고 241 · 까닭: 행 이름이 '보철적 고려 7' · E09 변형 대비 '7가지와 p.19 6가지를 섞은 옳지 않은 것'.
4. 최종 보철 결정 요소 6 · ④ '전 구치부 pontic' → '전 구치부 pontic 처리'(원고 262 · JB E09 '처리 여부') · 함정: {n:Screw-retained = abutment 개별 + 위 보철물 따로}(원고 264 — SCRP와 감별 짝) + ⚠ p.18 보철적 고려 7과 헷갈리지 않게(원고 257).
5. 환자 요소 3 · 외울 목록: 요소마다 세부(Degree of resorption : minimal/ advanced · Angle class: class I, II, III / Realistic · unrealistic / Limited · Unlimited) — 원고 271-273(p.20 표) · 까닭: {jb:E10}(25) 답 = 이 세부. 함정: {n:II, III 에서는 fixed보다 removable이 더 좋을 수도 있음}(원고 274 — p.30 removable ③과 이어짐) + ⚠ 발문은 보철 '종류'지만 답은 종류를 가르는 환자 요소 3(종류 자체는 p.21 선택지 4)(원고 291).
6. removable 먼저 7가지 · 함정: {n:crown/implant 2:1, 2.5:1 → fixed면 실패 걱정}(원고 412) · {e:{n:crown fixture ratio 반드시 기억하세요(26)}}(원고 407 — 전체정리표에 없던 26 강조).
7. POOR TREATMENT PLAN · 목록 9개에 원고 번호 ①~⑨(원고 479 · 낱말 그대로 — 줄 나눔용).
8. DeBoer 표 entire patients · economics 필기: {n:overdenture는 교합력에 의한 lever 효과가 픽스처에 덜 걸림(26)}(원고 337).

바로잡은 틀린 칸: 없음.

## 기출 연결 확인
- EDEN 문항 E01~E10 + X02(참고) 모두 표에 `{jb:}` 있음(table_audit '칩 없는 기출 0' · `{jb:` 줄 수 14 → 14 · 칩 17개).
- 표의 연도 = questions.md '출제' 그대로(E03 24·23·22·21 · E04 25·24·23·22 · E07~E10 25 · E01·E02 24 · E05 23 · E06 22 · X02 22·20).
- 25년 새 4문항(E07~E10)의 답 뼈대가 이제 전체정리표에 다 있음(E08·E10 세부를 이번에 더함).

## 끝 검사
- tbl_fmtcheck ✗ 0 · merge_parts --check 통과 · 표마다 R: 칸 수 = H: 칸 수 · `{ }` 짝 맞음(괄호 짝 안 맞는 5줄은 기준본부터 — 'Implant-)'·'1)' 슬라이드·JB 글자) · tfig --check ✗0(표 칸 그림 4) · {jb: 줄 수 기준본과 같음(14).

## 메인 몫(고치지 않음) · 사용자 확인
- 메인 몫: 없음(원고·annot에서 틀린 곳 못 찾음).
- 사용자 확인: POOR TREATMENT PLAN 9개를 번호 줄로 바꾼 것(원래는 한 줄 나열) — 한 줄이 나으면 번호만 빼면 됨.
