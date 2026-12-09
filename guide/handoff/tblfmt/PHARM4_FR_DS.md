# FR 보고: PHARM4 DS · HOR (검수 담당 · 독립 · 12-09)

맡은 파일: work/PHARM4/parts/tables_DS.txt · tables_HOR.txt · 손질 담당 보고 F_DS.md

## 끝 검사(tbl_fmtcheck 그대로)
- PHARM4 DS: 표 8 → 8 · 줄바꿈만 74칸 · 덧붙임 16칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- PHARM4 HOR: 표 11 → 11 · 줄바꿈만 49칸 · 덧붙임 2칸 · 새 행 0 · 새 표 0 · ✗ 0(바뀜 0 · 사라짐 0)
- merge_parts PHARM4 --check 통과 · R: 칸 수 = H: 칸 수(어긋남 0) · `{jb:` DS 102 → 120 · HOR 55 → 57 · `{f:` 없음(tfig 해당 없음)

## 1. 덧붙임 대조: F 덧붙임 16건 (통과 16 · 고침 0 · 뺌 0)
questions.md 머리줄(DS32~36 · SX23·24 = 모두 '출제 25')과 원고 E: 줄을 하나씩 맞춰 봄.
- DS32 칩(정의 · 1. Alcohols · 7. ZOE · 농도 Alcohol/CHX): 선지 1)·2)·4)·5)와 맞음. 근거는 lec_DS 223.
- DS34 칩·설명(1. Alcohols · Oxygenating 용도 · 농도 Alcohol/CHX/H2O2 3%): 선지 글자 그대로. 근거는 lec_DS 303.
- DS35(General Features Oxygenating = 3) 고농도 폭발성 · Precautions = 4)·5) · 농도 30%/1.5% 뒤바꿈): 근거는 lec_DS 304.
- DS33(General Features Iodine · Precautions Iodine = ㄷ 피부염): 근거는 questions.md 요점 p.8.
- 'Soft wound and mouth cleanser · ' = DS36 답 첫 줄. 근거는 lec_DS 271 · 306 M:(p.19) 글자 그대로.
- FYI 칸 `4%/0.12%` 붙임: 빈칸만 바뀌었고 낱말은 그대로라 통과.
- SX24(Male(Gossypol)): lec_HOR 527. SX23(spironolactone): lec_HOR 508. 둘 다 통과.

## 검수에서 더한 것 (덧붙임 3칸 · 칩만, 낱말은 더하지 않음)
- DS 전체정리표 **2. Iodine compounds** ★ 시험 + `{jb:DS32}`: 25년 선지 3) 'Iodine은 … 진균을 죽이지는 못 한다' ✗(lec_DS 223 '3) iodine fungicidal(p.7)'). 같은 행 핵심 칸 fungicidal.
- DS General Features **Iodine compounds** 기출 + `{jb:DS32}`: 같은 근거. 항균 범위 칸 fungicidal.
- DS 전체정리표 **CHX 농도·주의** ★ + `{jb:DS34}`: 25년 선지 3)·4) 손 0.12% · 가글 4% 뒤바꿈(lec_DS 303). F는 농도 표에만 걸었고, 함정 칸 '수술 scrub 0.12% ✗ · mouthwash 4% ✗'가 바로 이 꼴임.

## 2. 줄바꿈 전체 읽기 (두 조각 전부 · 되돌림 0칸 · 더 나눔 1칸)
- 더 나눔: HOR 전체정리표 **Androgen 효과·치료** 핵심 칸. `효과 = Early(…) → Advanced(…) → Adult(…)` 한 줄이 약 150자에 세 단계가 뭉쳐 있었음. 그래서 `Early(…) / → Advanced(…) / → Adult(…)`로 단계마다 한 줄로 나눔. 화살표는 줄 머리에 남겨 흐름이 보이게 했고 글자는 그대로.
- 되돌림 0: 짝·흐름이 갈린 줄, 낱말 하나만 남은 줄, `{…}` 안·괄호 안 끊김이 없었음. HOR 합성 함정 칸 `Testosterone —5α-reductase→ DHT / —aromatase→ Estradiol`은 두 갈래라 그대로 둠.
- 같은 열 같은 꼴: 확인함. 칩만 있는 기출 칸은 한 줄, 칩과 설명이 있는 칸은 칩마다 한 줄. 용도·항균 O/+ 표, 표 40-2·40-3, N: 줄, 첫 칸은 손대지 않음(맞음).

## 3. 빠짐 한 번 더
questions.md 강의별 연결 DS 36문항 · HOR 24문항이 모두 그 조각에 `{jb:}` 칩이 있음(빠짐 0).

## 메인 몫 · 사용자 확인
- 메인 몫: DS 전체정리표 N: 줄 '20~24년 기출 31문항'은 25년 문항이 들어오기 전 문구(F도 적음 · N: 줄은 손대지 않음). HOR N: 줄 '21~24년 노상호 출제 39문항'도 같은 꼴. 필요하면 메인이 25년을 반영.
- 사용자 확인: DS FYI `4%/0.12%`가 한 줄로 보이는지, HOR Androgen 효과 칸의 `→` 줄 머리가 어색하지 않은지 빌드 뒤 한 번.
