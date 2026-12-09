# R_C01 — 26판 JB 수정본(261209) C01 답 바뀜 반영 (12-09)

C01 = 26판 2025년 칸 2번 "…항응고제 4 가지 이상 적으세요. (23’,24’,25’)"
- 옛 답: aspirin, warfarin, dabigatran, apixaban 등
- 새 답: warfarin, dabigatran, apixaban, rivaroxaban 등 (work/jb/IMPL4_2026/2.jpeg·2.txt 15줄 — 그림으로 확인)

## 근거 (rivaroxaban)
- COMP p.7 (work/IMPL4/lec/COMPi/7.jpg) Anti-thrombic agents 표 — 오른쪽 **Anti-coagulant agents** 열 · **Factor Xa inhibitors** 칸 세 번째 줄 "Rivoraxaban (Xarelto)"(슬라이드 철자 Rivoraxaban · 형광 · 'xa'에 빨간 동그라미). 같은 칸 Apixaban (Eliquis) · Edoxaban (Lixiana).
- COMP p.8 (8.jpg) TABLE 7.1 Common Anticoagulants 머리 "Xarelto (rivaroxaban)" = JB 답 철자.
- 새 답 넷 = 모두 Anti-coagulant agents 칸: warfarin(Vitamin K antagonist) · dabigatran(Direct thrombin inhibitors) · apixaban · rivaroxaban(Factor Xa inhibitors).
- 26판 JB 해설 표(2.jpeg)도 Factor Xa inhibitors 칸 "Apixaban (Eliquis), Edoxaban (Lixiana), Rivaroxaban (Xarelto)".
- 이전 판 답 aspirin: questions.md C01의 📜 이전 답(25판 2024년 칸 8번)·다른 판본(24판 2023 13번 · 24판·23판 2022 1번)에 'aspirin, warfarin, dabigatran, apixaban 등'으로 보임 → '이전 판(25·24·23판) 답'이라고만 씀(수정 전 26판은 화면에 안 보이므로 언급 안 함).

## 고친 곳 (파일:줄 · 옛 → 새)
### tools/impl4/lec_COMP.txt (4줄)
- 95 🔑 `=` 줄: "대표 4 = Aspirin · Warfarin · Dabigatran · Apixaban" → "기출 답 4 = Warfarin · Dabigatran · Apixaban · Rivaroxaban — 넷 다 항응고제 칸"
- 111 ⭐ E: C01: "→ aspirin, warfarin, dabigatran, apixaban 등 — p.7 표: aspirin = Anti-platelet COX1 inhibitors · … ⚠ 함정: JB 답의 aspirin은 표의 항혈소판제 칸 · 발문은 '항응고제'여도 답은 항혈전제 표 전체에서 고름" → "→ warfarin, dabigatran, apixaban, rivaroxaban 등(26판 수정본 261209 답) — p.7 표: 넷 다 Anti-coagulant agents 칸 · warfarin = Vitamin K antagonist · dabigatran = Direct thrombin inhibitors · apixaban · rivaroxaban = Factor Xa inhibitors(슬라이드 철자 Rivoraxaban (Xarelto)) ⚠ 함정: 이전 판(25·24·23판) 답엔 aspirin(항혈소판제 COX1 inhibitors 칸)이 들어 있었음 · 발문 '항응고제'면 Anti-coagulant agents 칸에서 고름"
- 121 ⚡ M: "기출 답 4가지: aspirin · warfarin · dabigatran · apixaban(+ 등)" → "기출 답 4가지: warfarin · dabigatran · apixaban · rivaroxaban(+ 등) — 넷 다 항응고제 칸" **(⚡ 줄 바뀜 — 사용자 암기 줄)**
- 140 ⭐ E: C07 함정: "같은 축의 22~24년 문항은 답이 aspirin·warfarin·dabigatran·apixaban(p.7)" → "같은 축의 22~25년 문항(C01)은 답이 warfarin·dabigatran·apixaban·rivaroxaban(p.7 · 26판 수정본)"
- 그대로 둔 것: 94 `>` 요지(항혈소판제(aspirin·clopidogrel) — 자료 분류) · 97 ① COX1 Aspirin · 110 형광 목록 · 114·123 필기 · 119 ⚡ 항혈소판제 5계열 — 모두 슬라이드·필기 글.

### work/IMPL4/parts/annot_COMP.txt (C01 7줄 → 8줄 · C07 1줄)
- C01 K 정답(2): "aspirin, warfarin, dabigatran, apixaban 등 — 칸마다 하나씩(항혈소판제 1 + 항응고제 3)" → "warfarin, dabigatran, apixaban, rivaroxaban 등 — Anti-coagulant agents 칸에서(Vitamin K antagonist 1 + Direct thrombin 1 + Factor Xa 2)"
- C01 K 외울 것(3): ① Aspirin … ④ Apixaban → ① Warfarin ② Dabigatran (Pradaxa) ③ Apixaban (Eliquis) ④ Rivoraxaban (Xarelto)(슬라이드 철자 · JB 철자 rivaroxaban) + Edoxaban도 Factor Xa · Aspirin·Clopidogrel·Cilostazol은 항혈소판제 칸
- C01 K 함정(4): "JB 답의 aspirin은 항혈소판제 칸 — 표 전체에서 4가지" → "이전 판(25·24·23판) 답의 aspirin은 항혈소판제 칸 — 26판 수정본은 aspirin을 빼고 rivaroxaban(Factor Xa)을 넣음 · Anti-coagulant agents 칸에서 4가지 이상"
- C01 A(5~9): aspirin 줄 1)을 빼고 warfarin 1)·dabigatran 2)·apixaban 3)으로 번호만 당김 · 새 줄 "4) rivaroxaban: p.7 Factor Xa inhibitors … Rivoraxaban (Xarelto)(형광 · xa 동그라미) / p.8 'Xarelto (rivaroxaban)' = JB 철자 [[COMP:7]] [[COMP:8]]" · aspirin 줄은 "A: 이전 판 답 — aspirin(25·24·23판 답 · 26판 수정본에서 빠짐): …"으로 표시해 맨 끝에 남김
- C01 N(14): 앞에 "답 = 26판 수정본(261209) 'warfarin, dabigatran, apixaban, rivaroxaban 등' — 이전 판 답 'aspirin, warfarin, dabigatran, apixaban 등'" 덧붙임
- C07 K 함정(72): "다른 문항(22~24 출제)은 답이 aspirin, warfarin, dabigatran, apixaban 등(p.7)" → "다른 문항(C01 · 22~25 출제)은 답이 warfarin, dabigatran, apixaban, rivaroxaban 등(p.7 · 26판 수정본 — 이전 판 답은 aspirin 포함)"

### work/IMPL4/parts/tables_COMP.txt (4줄)
- 7 정리표 Anti-thrombic agents 행: 목록 "{r:Aspirin} · {r:Warfarin} · {r:Dabigatran} · {r:Apixaban} · Clopidogrel · Cilostazol · Edoxaban · Rivoraxaban" → "{r:Warfarin} · {r:Dabigatran} · {r:Apixaban} · {r:Rivoraxaban} · Aspirin · Clopidogrel · Cilostazol · Edoxaban" · 함정 칸 "aspirin = 항혈소판제 칸(발문 '항응고제')" → "기출 답 4 = 넷 다 항응고제 칸 / aspirin = 항혈소판제 칸(이전 판 답에만 · 발문 '항응고제')"
- 45 비교표 COX1 행: "**{r:Aspirin}** {jb:C01}" → "**{r:Aspirin}**"(칩 뺌 · 자료 글 그대로)
- 52 비교표 Factor Xa 행: "**Rivoraxaban (Xarelto)**" → "**{r:Rivoraxaban (Xarelto)}** {jb:C01}"(칩 옮김)
- 56 N 변형 대비: "'항응고제 4가지'는 aspirin(항혈소판제)까지 포함한 JB 답" → "'항응고제 4가지' JB 답(26판 수정본) = 항응고제 칸 넷(warfarin · dabigatran · apixaban · rivaroxaban — 이전 판 답의 aspirin은 항혈소판제 칸)"
- {jb:} 칩 개수 그대로(줄 수로는 27→26 — 45줄의 유일한 칩이 52줄로 옮겨감)

### 고치지 않음 (확인)
- pred_COMP.txt: b=C01 블록 5개(1·4·25·28·61줄 머리) — 어느 것도 aspirin을 답에 넣은 C01 답을 전제하지 않음(항혈소판제 계열 표 · 항응고제 계열 표 · TABLE 7.1 · bridging · 분류 객관식 — 모두 자료 글) → 고칠 것 없음 · oid 없음.
- subject.py: TREND/PROF '항응고제 4가지 이상 22~25년 해마다' — 답 언급 없음 · _AC/_C01_26 JBFIX는 JB 글 정리(손대지 않음). final.txt 없음.
- PROG 쪽 Aspirin(lec_PROG·annot/tables/pred_PROG) = p.21·26 자료 글 'Aspirin, 항혈전제 1주 투약 중지'·'Aspirin enteri' — C01 무관.

## 끝 검사
- check_lec IMPL4 COMP ✓(✗0) · merge_parts --check 검사 통과 · pred_check --file pred_COMP ✗0 △0
- grep: 남은 aspirin = 자료 글(슬라이드 표·필기·형광 목록)과 '이전 판 답' 표시뿐 — 옛 답을 지금 답으로 전제한 곳 0
- check_eyears는 docs/packs 빌드 기준이라 빌드 뒤 메인이 다시 돌릴 것(E: 줄에 쓴 해 25·24·23·22는 모두 배지에 있음).

## 사용자 확인
- ⚡ 'M: 기출 답 4가지' 줄이 바뀜(aspirin 빠지고 rivaroxaban) — 사용자가 외운 줄이면 알림 필요.
- 🔑 줄 '대표 4'를 '기출 답 4'로 바꿈(옛 대표 4가 곧 옛 JB 답이었기 때문).
- 철자: JB 답 'rivaroxaban' · 슬라이드 p.7 'Rivoraxaban' — 각 출처 글자 그대로 둠.
