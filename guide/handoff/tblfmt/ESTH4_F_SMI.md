# F — ESTH4 표 손질(SMI · LAM) — 12-09

## 결과(tbl_fmtcheck 출력)
- ESTH4 SMI: 표 11 → 11 · 줄바꿈만 29칸 · 덧붙임 2칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- ESTH4 LAM: 표 5 → 5 · 줄바꿈만 3칸 · 덧붙임 8칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- 덧붙임 가운데 형식만인 칸: SMI 1 · LAM 5(`{n:A · B}` → `{n:A} / {n:B}`처럼 표시를 닫았다가 다시 여는 것 — 글자는 그대로)
- 끝 검사: merge_parts --check 통과 · R: 칸 수 = H: 칸 수(두 조각 다) · `{jb:` SMI 11 → 11 · LAM 14 → 14 · `{f:` 없음(tfig 검사 대상 아님) · 중괄호 짝 이상 없음

## 열마다 정한 기준
### SMI
- 정리표 '핵심(슬라이드)': 이미 ` / `로 나뉜 소주제는 그대로 둠. 긴 항목(목적 2 · Angular/Linear/VTO/STO · buccal corridor 요인 3 · Causes 7과 Tx.)은 한 줄에 하나. 원인 → 결과 짝(Muscle-driven → not affected)과 짧은 낱말 나열은 한 줄로 둠.
- 정리표 '외울 목록·수치': 계측값 하나에 한 줄(NFr · NFa · Nose tip · UL). 근거·표 설명 · Br. Position · crown labial torque는 따로 한 줄. `라벨: 값 · 값`은 나누지 않음.
- 정리표 '필기 요점': 필기 한 문장에 한 줄. 같은 생각 안의 짝(석사 논문 · Normalization · 어른은 recession 고지 · 천천히 extrusion · Transverse cant ↔ 미니스크류)은 한 줄로 둠. gummy 치료 4개는 원인 ①~④에 맞춰 한 줄에 하나.
- 비교표: Paradigm 'Treatment approach'의 두 문장은 마침표 뒤에서 나눔. 8 component 표의 슬라이드 요점은 정리표와 같은 꼴(2 · 5). Gummy 치료(필기)는 치료 단계마다 한 줄. Gingival margin(4)의 두 문장과 6) 필기 두 마디, Missing papilla 1)의 Tx. 3개(Stripping · Reshaping · Space closure)는 한 줄에 하나. VTO·STO 표의 '계측 → 결정' 칸은 흐름이 끊어지므로 그대로 둠.
### LAM
- 정리표: 필기 묶음 `{n:…}` 안 사실 둘은 표시를 닫았다가 다시 열어 나눔(레진 laminate · 절단부 '마지막' · 임상 증례). 절단부 이름 셋(위 왼쪽 / 위 오른쪽 / 아래)은 한 줄에 하나.
- 접착 두 면 표: 필기 두 열은 필기 하나에 한 줄(두 행 같은 꼴).
- 금기증 표와 형성 목록 표는 ①②가 빌드에서 나뉘므로 그대로 둠.

## 덧붙인 것(근거)
1. SMI 정리표 'Components of Aesthetic Smile' ★ 칸: `{jb:S01}` 뒤에 ` 25·24·23·22·20년 넘버링 "Components of aesthetic smile 8가지"`를 붙임 — 근거 = tools/esth4/lec_SMI.txt 156줄 E: 글자 그대로 · 출제 연도 = questions.md S01 머리줄 '출제 25,24,23,22,20'.
2. SMI 8 component 표 N: 줄: 연도 `22·23·24년` → `22·23·24·25년`(25 덧붙임). 근거 = questions.md S01 머리줄(25 출제 · 출처 2025-4Q 23번). 원래 줄에 25가 빠져 있었음(④ 빠진 연도 — 글자는 덧붙임만 했고 다른 글자는 바꾸지 않음).
3. LAM 정리표 ★ 칸의 연도·형식(원고 E: 줄 그대로):
   - Tooth preparation `{jb:L03}` 뒤 '22년 서술' — lec_LAM.txt 40줄
   - Labial reduction `{jb:L01}` 뒤 '22년 단답(그림)' — lec_LAM.txt 60줄
   - 절단부 단면 그림 셋 `{jb:L02}` 뒤 '22년 넘버링(그림) 세 분류' — lec_LAM.txt 74줄 ('22년 넘버링(그림)' + 발문 '분류 세개')
- 새 행 · 새 표: 0. table_audit 결과 SMI·LAM 둘 다 칩 없는 기출 0 · 안 걸리는 카드 0이었고, 원고의 {e:} 강조 2개(LAM p.2·p.3)와 S01 예고 3곳은 이미 표에 있음. 헷갈리는 짝도 이미 표마다 '변형 대비'로 정리돼 있어 새 표는 만들지 않음.

## 바로잡은 틀린 칸
- 없음(✗ 0). 위 2번은 빠진 연도를 덧붙이기만 함.

## 메인 몫 · 사용자 확인
- SMI는 아직 25 자료 임시본이다(@UPD '25 자료 임시 — 26 수업 뒤 26 기준으로 다시'). 26 자료가 오면 표의 '필기 요점 = 25 학습부 필기'와 쪽 번호를 다시 맞춰야 한다.
- LAM: L01(depth guide bur) 근거 없음, L03 ②~⑤ 근거 없음 — 22·23 이창하 자료를 받은 자료에서 찾을 수 없음(원고·표에 이미 적혀 있음). 손대지 않음.
