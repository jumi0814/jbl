# 지시문 — 병리 총정리: 윤혜정 교수 강의를 '처음부터' 개념 카드로 짓기

먼저 `/tmp/claude-0/s/812313908734/scratchpad/ml/brief_concept.md`를 끝까지 읽는다(절대 규칙·카드 형식·exam 5칸·why/mem/trap·출력 규칙은 그대로). 다른 점만 여기 적는다.

- 맡은 강의는 **기존 카드가 없다**(`in/concept_<KEY>.json`의 cards = []). 원고 `tools/opath/lec_<KEY>.txt`를 읽고 **의미 단위 주제마다 카드**를 새로 짓는다(강의 흐름 순 · 보통 8~14장 · id = `<KEY>-1`, `<KEY>-2` …). 좋은 본보기: `out/concept_IMM.json`, `out/concept_SOFT.json`(같은 과목의 검수 끝난 판 — 깊이·문체·표 쓰는 법을 맞춘다).
- 담당 교수 = **윤혜정**. 출제 교수가 윤혜정이 아니면 연도 표지 뒤에 ` 전임`. JB(`in/jb_OPATH_<KEY>.json`) 전수.
- 사용자 목표(원문): "병소별 핵심 특징들을 매치하거나 감별 비교 정리할 수 있게끔, 이것만 쭉 보더라도 각 질환 감별 정리, 기출 경향, 예상시험문제들에 대비해서 지식들을 정리, 구조화, 암기" → 카드마다 **표를 적극적으로**(병소 × 정의·임상·조직·치료 / 헷갈리는 짝 / 수치 모음). 원고의 `|` 표와 `tools/opath/tables.txt`의 `k=<KEY>` 표를 살린다. 표 칸은 짧게.
- 25 자료 강의(PIG)는 `year`를 원고 머리 줄대로 두고 lead에 "25 자료 기준(26 자료 대기)"을 밝힌다. 원고의 📜 25 기출 근거 줄은 '과거 기출'로.
- **그림**: 원고 `F:` 줄이 가리키는 쪽 가운데 '그림이 곧 답·이해'인 것(기출 그림 문항 · 조직·임상 사진 · 분류 도식)만 카드 `fig`에 넣는다(카드당 0~3장). `in/fig_<KEY>.json`에 있는 `{id, hash}`만 쓸 수 있다(id = `<KEY>-<쪽>`). 형식 `{"id":"BX-5","hash":"…","cap":"p.5 · 짧은 설명"}` — cap은 원고 F: 줄·필기에 설명이 있을 때만 그 말로, 없으면 `p.N`만. `ratio`·`style`은 쓰지 않는다.
- `mins`: 1.5배속 강의로 읽을 때 예상 분(카드당 1~2분).
- 검사: `python3 validate_concept.py <KEY>` ✗ 0. 보고서 `out/concept_<KEY>_report.md`.

## 이어서 — 병소 한눈표·단서 드릴
카드를 끝낸 뒤 `/tmp/claude-0/s/812313908734/scratchpad/ml/brief_les.md`대로 같은 강의의 `out/les_<KEY>.json`도 만든다(`python3 validate_les.py <KEY>` ✗ 0).
