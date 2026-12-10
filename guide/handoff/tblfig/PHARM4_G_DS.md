# G_DS — PHARM4 살균제와 소독제(조영단) 표 그림·틀 검토

요약: `PHARM4 DS: 표 10 → 10 · 그대로 8 · 손질(틀 그대로) 2 · 틀 바뀜 0 · 새 표 0 · 새 그림 4 · 쪼개짐 2 · 옮김 0 · ✗ 0` · 그림 4장(CHX 기전 도식 — Antibacterial 1 · Antiplaque ①②③ 3) · 틀 바꾼 표 0

## 계획
### (가) 그림 후보
| 쪽 | 무엇 | 까닭 | 넣을 표·행 |
|---|---|---|---|
| 13 | Antiplaque ① Reduced protein adsorption 도식 | 1·2 — DS05 서술 "CHX의 antiplaque 기전을 설명"(24·21·20·19) · DS30(22) · p.10 필기 "2023)이 action은 반드시 시험에 나옵니다" | 전체정리표 · **CHX 기전** 행 '외울 목록·수치' 칸 끝 |
| 14 | Antiplaque ② Interfering bacterial adsorption 도식 | 같음 | 같은 칸 |
| 15 | Antiplaque ③ Competing with Ca2+ 도식 | 같음 | 같은 칸 |
| 12 | Antibacterial Action of Chlorhexidine 도식(a→d Cell Lysis) | 2·3 — DS30 함정·원고 E: "antibacterial action(plasma membrane 파괴)과 섞지 말 것" → antiplaque 셋과 갈라 보기 | Mode of Action 비교 · **Bis-biguanides(CHX)** 행 Mode of Action 칸(Antibacterial 뒤) — 한 행 3장 한도라 전체정리표에 넣지 않고 이쪽으로 |

뺀 후보: p.8·9 구조식(필기 "화학적 구조를 알려는 건 아니니 한번 보면 됨" · 기출 없음) · p.21 black hairy tongue 사진(DS15 빈칸 답은 낱말 — 글로 충분 · 증례 사진) · p.7·22·26·29·30·35·36 제품·사진(장식·이름은 글에 있음) · p.41 용도표·p.42·43 항균 범위표(이미 표로 옮겨 적음 — 되풀이) · 그 밖 F: 쪽(글 슬라이드).

### (나) 표마다 물음 여섯
- 전체정리표 살균제와 소독제: 5열 승인 틀 — 그대로(그림 3장만).
- 총정리표 Clinical Uses(12-10 총정리표 — 물음 2·6만): 그대로 — 칸이 길지만 ①~⑤ 번호·` / `로 이미 나뉨.
- 1~5번 General Features 비교: 그대로 — 행 = 제제 · 열 = 기준.
- 6~10번 제제 비교: 그대로.
- Mode of Action 비교: 그대로(그림 1장만).
- 농도 — 제제·용도별: 그대로 — 같은 제제 여러 행은 용도별 농도라 행이 맞음.
- Precautions 비교: 그대로.
- 용도 정리표: 그대로(슬라이드 표 꼴).
- 항균 범위: 그대로(7열 — 한도 안 · 슬라이드 표 꼴).
- 용도 → 제제(12-10 판정표 — 물음 2·6만): 그대로 — '한 제제뿐인 용도' 칸이 6줄로 길지만 한도 안 · ` / `로 나뉨.

## 넣은 그림
| 표·행 | 문법 | 까닭 |
|---|---|---|
| 전체정리표 · CHX 기전 · 외울 목록 칸 | `{f:DS:13@19,35,86,71.5=Antiplaque ① Reduced protein adsorption}` | 4회 서술 기출 답의 ① 도식(범례 포함) |
| 같은 칸 | `{f:DS:14@21,33,49,85=Antiplaque ② Interfering bacterial adsorption}` | ② 도식(오른쪽 범례는 필기 상자와 겹쳐 뺌) |
| 같은 칸 | `{f:DS:15@28.5,42,48,77=Antiplaque ③ Competing with Ca2+}` | ③ 도식(범례는 필기 상자와 겹쳐 뺌 — 폭 19.5%) |
| Mode of Action · Bis-biguanides(CHX) · Mode of Action 칸 | `{f:DS:12@19,13,80,88=Antibacterial Action of Chlorhexidine — Cell Lysis}` | antibacterial ↔ antiplaque 혼동 함정(DS30) |

미리보기 모두 Read로 확인(잘림·옆 글 없음 — p.12는 맨 아래 c) 설명 줄이 반쯤 잘림: 아래 왼쪽 필기 상자를 피하려 88%에서 끊음).

## 틀 바꾼 표
없음.

## 끝 검사
- tbl_keepcheck ✗ 0 · tfig --check 표 칸 그림 4 ✗ 0 · merge_parts --check 통과 · `{jb:` 164 = 기준본 164.

## 메인 몫
- 없음(원고·annot 문제 발견 없음).

## 사용자 확인
- p.14·15 그림은 범례(Chlorhexidine·Bacteria·Plaque 기호 설명)를 빼고 도식만 — 범례 옆 필기 상자가 같이 잘려 들어와서. 범례가 필요하면 p.13처럼 넓게 자를 수 있음.
