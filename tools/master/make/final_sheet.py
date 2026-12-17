#!/usr/bin/env python3
"""병리 시험 직전 최종 정리(12-17 v2 — 사용자 예시 꼴: '질환 → 특징 / 특징 / …' · 연도·출처 표시 없음).
병리 총정리 9강(윤혜정 · 오규영 26 자료 · 착색만 25 자료) — 병소 한눈표(fix_les 반영)·JB 답의 슬라이드 원어만.
python3 tools/master/make/final_sheet.py → work/master/병리_시험직전_최종정리표.html (PDF는 playwright로 인쇄)
표기: *낱말* = 굵은 빨강 핵심어
"""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, 'work', 'master', '병리_시험직전_최종정리표.html')

# (구역, [(소제목 또는 None, [(질환, 특징 목록)])])
S = [
('검사 · 생검', [
 (None, [
  ('Incisional biopsy', ['병소 + *주변 정상 조직* 일부', '깊이 *3-4 mm* · 길이 3-6mm', '병소에서 *1㎝* 떨어져 전달마취', '타원형 V자형']),
  ('Excisional biopsy', ['*entire lesion*', '*<1cm* · *presumed benign*', '*curative + diagnostic*', 'Small benign lesions 5 = Irritation fibroma · Pyogenic granuloma · Mucocele · Squamous papilloma · Verruca vulgaris']),
  ('Punch · FNAB · Smear · Frozen', ['Punch = circular blade · 원통 2-8mm', 'FNAB = 경부 림프절 · 이하선 · *95% ethyl alcohol* · Papanicolaou', 'Smear(Brush) 판정 = Negative · Atypical · Positive · Inadequate', 'Frozen = *safety margin*(sarcoma엔 X)']),
  ('조직 고정', ['채취 즉시 *혈액 제거*', '표본의 *약 10배 이상* *10% 포르말린*에 완전히 잠기도록', 'FNAB만 95% ethyl alcohol']),
  ('적응증 · 금기', ['*3주 이상* · *모든 적색 patch* · 원인 모를 *대부분의 백색 patch*', '금기 = 매우 깊은 곳 · 주변 구조물 손상 · 과도한 출혈']),
  ('생검하기 쉬운 부위', ['*Buccal mucosa · gum*', 'tongue은 어려움']),
  ('특수염색', ['*PAS* → 당성분 · *candida hyphae*', '*Mucicarmine* → *Mucin*', '*GMS* → *Fungus ball*', '*AFB* → 결핵균', 'H&E = 기본염색']),
  ('면역형광 감별 4', ['Pemphigus → *IgG/M & C3*', 'Pemphigoid → *IgG & C3*', 'Chronic ulcerative stomatitis → *IgG*', 'Lichen planus → *Fibrinogen*']),
  ('의뢰서 필수 임상 정보 5', ['채취부위 · 수술명 · 수술소견 · 병력 및 임상소견 · 임상진단', '*charting*이 매우 중요']),
 ]),
]),
('면역매개 점막질환', [
 ('궤양', [
  ('Recurrent aphthous stomatitis', ['가장 흔함', '조직 *비특이적* → 임상으로 진단', '스테로이드']),
  ('Aphthous minor · major · herpetiform', ['minor = *≤1cm* · 10~14일 · *비각화 점막* · halo', 'major = *1~3cm* · 6주 · *반흔*', 'herpetiform = *1~3mm* · 수십 개 · *수포 없음*']),
  ('Behçet syndrome', ['구강 궤양 + 성기 궤양 · 안구(포도막염) · 피부 · *pathergy* 중 *둘 이상*']),
 ]),
 ('태선 · 태선양', [
  ('구강 편평태선(OLP)', ['기저막 *액화* · 기저세포 *공포화*(hydropic degeneration)', '상피 아래 *band like T cell* 침윤', '*hyperkeratosis* · *acanthosis*', '*Wickham striae*', '*saw tooth rete pegs*', '*Civatte body*', '*fibrinogen shaggy* pattern', '*양측성* 발생', '미란형 = 붉은 미란 + 백선 → 스테로이드']),
  ('Lichenoid contact reaction', ['*수복물(아말감) 인접 점막에만*', '제4형 과민반응', '림프구 + *형질세포* · *심부 perivascular* 침윤', '*수복물 제거* → 소실']),
  ('Chronic ulcerative stomatitis', ['*50대 여성* · 미란형 OLP와 유사', '기저층 *핵*에 IgG(*ΔNp63α*)', '스테로이드 반응 X → *항말라리아제(hydroxychloroquine)*']),
 ]),
 ('수포성(자가면역)', [
  ('Pemphigus vulgaris', ['니콜스키 양성', '*desmosome*(desmoglein 3)', '*acantholysis*', '*Tzanck cell*', '*IgG fishnet* pattern', '*suprabasilar* bulla', '구강이 피부보다 먼저', '*고용량 스테로이드* · 미치료 치사율 60~90%']),
  ('Mucous membrane pemphigoid', ['니콜스키 양성', '*hemidesmosome*', '*IgG + C3 smooth linear* pattern', '*subbasilar* bulla', '*치은*(박리성 치은염)', '*검구유착*(반흔성)']),
  ('Epidermolysis bullosa acquisita', ['*제7형 교원질 anchoring fibril*(기저막을 결합조직에 부착)에 대한 자가항체', '제7형 교원질에 *IgG* 항체 침착', '*성인* · H&E는 MMP와 유사', '유전성 EB = *소아* · 자가면역 아님']),
 ]),
 ('그 밖', [
  ('Erythema multiforme', ['*촉발인자*(herpes virus 등)', '피부 *target lesion*', '*입술 출혈성 가피*', '촉발인자 제거 · 자가면역 아님']),
  ('Benign migratory glossitis', ['*매일 크기 · 모양 변함*', '*사상유두 소실* 홍반 + 아치형 백선', '*Munro microabscess*(*호중구*)']),
  ('GVHD', ['동종 골수이식', '망상형 백색 선조(OLP 유사)', 'SCC 위험 ↑']),
  ('Wegener granulomatosis', ['*strawberry gingivitis*']),
 ]),
]),
('OPMD · 하얀 · 붉은 병소', [
 (None, [
  ('OPMD', ['*heterogeneous group* · *variable risk*', '*increased but not inevitable*', 'prevalence *4.5%* · 악성 전환 약 *8%*']),
  ('Leukoplakia', ['*most common OPMD*', '*diagnosis of exclusion*', '*hyperkeratosis* · *acanthosis*', '*biopsy mandatory*', '악성 전환 *4-22%* · 이형성 동반 *12%*', 'non-homogeneous = 여러 군데 biopsy']),
  ('Epithelial dysplasia → CIS → SCC', ['dysplastic cells *a~h*', 'CIS = *entire thickness* · *no invasion*', 'SCC = *basement membrane* 침습 · *tumor island*', '*Excise and observe*']),
  ('Erythroplakia', ['*red patch*', '*severe dysplasia · CIS · OSCC*', '백반증보다 훨씬 위험']),
  ('PVL', ['*irregular, rough surface*', '강력한 전암병소 · up to *70%*', 'Verrucous carcinoma와 감별']),
 ]),
 ('하얀 병소 감별', [
  ('History of trauma', ['*Frictional keratosis*(Linea alba · Alveolar ridge keratosis — *retromolar pad* · No atypia)']),
  ('잡아당기면 사라짐', ['*Leukoedema*']),
  ('Candidal infection', ['*Hyperplastic candidiasis*(*PAS* → 균사)']),
  ('Band like T cell', ['*Lichen planus*']),
  ('Perinuclear condensation', ['*White sponge nevus*']),
  ('Epithelial atypia', ['*Epithelial dysplasia*']),
 ]),
]),
('감염성 점막질환', [
 ('바이러스', [
  ('헤르페스 병소', ['*풍선변성* + 상피세포 *다핵화* + *호산성 봉입체*(HSV · VZV 같음)']),
  ('Primary herpetic gingivostomatitis', ['*어린아이*', '*각화 · 비각화* 점막 다발성 소포 → 궤양', '발열 · 림프절병증']),
  ('Recurrent herpes', ['삼차신경절 잠복', '입술 = *cold sore*', '구내 = 치과치료 후 *대구개공* 주변']),
  ('Varicella · Herpes zoster', ['HHV-3', '수두 = 원발 · 소아', '대상포진 = 재발 · *편측성*', '*Ramsay-Hunt* = 동측 안면마비 · 외이도 · 혀 전방 2/3 미각']),
  ('Herpangina ↔ 수족구병', ['헤르판지나 = *목젖 근처 연구개*', '수족구병 = 손 · 발바닥 · 구강 *전방*']),
  ('EBV', ['*Infectious mononucleosis*(연구개 점상출혈)', '*Hairy leukoplakia* = *혀 측면 변연부*', 'Burkitt lymphoma']),
  ('Kaposi sarcoma', ['*HHV-8*', '*경구개 · 연구개*', '과염색 내피세포']),
  ('HIV 강한 연관(그룹 1)', ['칸디다증 · 털백반증 · 카포시 육종 · 비호지킨 림프종 · 치주질환']),
 ]),
 ('세균', [
  ('Scarlet fever', ['*딸기혀*', '류마티스열 → 관혈적 치료 전 *예방적 항생제*']),
  ('Tuberculosis', ['*건락괴사 육아종*', '*Langhans cells*', '*Ziehl-Neelsen*(항산성)', '만성 궤양 · 경부림프절']),
  ('Syphilis', ['1기 *chancre* · 2기 *mucous patch* · 3기 *gumma*', '선천 = *Hutchinson triad*(실명 · 청각장애 · Hutchinson incisor · mulberry molar)']),
 ]),
 ('진균', [
  ('Pseudomembranous candidiasis', ['*쉽게 닦임* · 하방 홍반', '*PAS 자홍색* 균사']),
  ('Atrophic candidiasis', ['*Denture stomatitis* · *Angular cheilitis*(수직고경 ↓) · *Median rhomboid glossitis*']),
  ('Chronic hyperplastic candidiasis', ['*교합선 협점막* · 안 닦임', '백반증과 유사 → *생검*']),
 ]),
]),
('구강점막 종창성 병소', [
 (None, [
  ('Squamous papilloma ↔ SCC', ['유두종 = *HPV* · *cauliflower*', 'SCC = 궤양 · *경결감* · *기저막 침습*']),
  ('Irritation fibroma', ['정상색 *돔* 결절 · 가장 흔함', '성숙 *교원질*']),
  ('Peripheral ossifying fibroma', ['단단한 종창', '*유골(osteoid)* · *골소주*']),
  ('Peripheral giant cell granuloma', ['*적색 · 보라색*', '*다핵거대세포* · 적혈구 배경']),
  ('Pyogenic granuloma', ['*붉은* · *표면 궤양* · 빠르게 자람', '*육아조직* · *혈관 증식*']),
  ('Lipoma · Leiomyoma', ['지방종 = *부드러운 유동성*', '평활근종 = *cigar 모양 핵* · *Masson trichrome*']),
  ('Venous malformation', ['*푸른 결절* · 나이 들며 커짐', '*확장된 정맥*']),
  ('Lymphangioma ↔ Schwannoma', ['둘 다 *혀 등쪽 면*', '림프관종 = *개구리알 · 자갈* · 호산성 림프액', '신경초종 = *Antoni A · B* · *palisading* · *Verocay body*']),
  ('Necrotizing sialometaplasia', ['구개 · *분화구 궤양*', '도관 *편평상피 화생*']),
  ('Pleomorphic adenoma', ['느림 · 경계 명확', '*근상피세포* · 다양한 간질']),
  ('Adenoid cystic carcinoma', ['*perineural invasion*', '*cribriform*(스위스치즈)', '재발 ↑']),
 ]),
]),
('비치성 악골종양', [
 (None, [
  ('Osteoma', ['*periosteal · endosteal*', '*compact · cancellous*']),
  ('Gardner syndrome', ['*APC* · 상염색체 우성', '*다발성 골종*', '*미맹출치 · 과잉치 · 치아종*', '*다발성 장내 용종*']),
  ('Osteosarcoma', ['가장 흔한 악성 골종양', '*햇살 모양 골막반응*', '*비정상적인 유골(osteoid)* · pleomorphic']),
  ('Chondrosarcoma', ['투과상 내 *불투과성 물질 산재*', '비정상 *연골* · 큰 lacuna']),
  ('Burkitt lymphoma', ['*어린이 턱뼈*', '*starry-sky*', '*EBV* · *MYC* · *CD20*']),
  ('Multiple myeloma', ['*punched-out*(두개관)', '*Bence-Jones* · *아밀로이드*', '*핵 편심 형질세포*']),
  ('Intraosseous vascular malformation', ['20대 이전 · 하악', '*치은열구 자발적 출혈*', '다방성 · 간혹 sunburst', '*조직검사 전 혈관 의심*(심각한 출혈)']),
  ('Central neurofibroma', ['*하악관과 연결*', '*콤마 모양 핵* · *S-100*+']),
  ('Central mucoepidermoid carcinoma', ['*점액세포 · 표피양세포 · 중간형세포*', '낭성 · 대부분 *low-grade*']),
 ]),
]),
('치성종양', [
 (None, [
  ('다방성 투과상 감별 3', ['*Ameloblastoma · Odontogenic myxoma · OKC*']),
  ('Ameloblastoma', ['*reverse polarization*(역극성)', '*peripheral palisading*', '*성상세망* 유사 세포 · 상피 섬']),
  ('Unicystic ameloblastoma', ['*단방성*', '강형 · 내강형 = 적출', '*벽재형 = 적출 후 변연절제술*']),
  ('AOT', ['*rosette-like · duct-like*', '*두꺼운 피막*', '*snowflake*', '수술 간편 · 재발 적음']),
  ('CEOT', ['*Liesegang ring*', '*amyloid*(*Congo red*)', '다각형 상피']),
  ('COC', ['*ghost cells*', '투과상 내 불투과성 반점']),
  ('Odontoma', ['*가장 흔한 치성종양* · *hamartoma*', '맹출지연', '복합 = *전방부 · 치아 모양* · 복잡 = *구치부 · 덩어리*']),
  ('Ameloblastic fibro-odontoma', ['*법랑모세포 섬유종 + 복잡치아종*']),
  ('Odontogenic myxoma', ['*myxoid stroma*', '*stellate* 세포', '*gelatinous*']),
 ]),
]),
('착색 병소 (25 자료)', [
 (None, [
  ('파랑 · 보라 · 빨강', ['*혈액 · 혈관 병소*', 'Submucosal hemorrhage(petechiae · purpura · ecchymosis · hematoma)', '*Varix* = 노년 · *혀 측방* · 혈전', 'Vascular malformation · hemangioma = *혈관 수 증가*']),
  ('외인성(약물 · 중금속)', ['*Minocycline* = blue gray · *치은*', '*Hydroxychloroquine* = gray · blue black · *입천장*', '*Imatinib* = *dark brown* · 구개', '중금속 = *blue gray line @ marginal gingiva*']),
  ('Amalgam ↔ Graphite tattoo', ['Amalgam = *reticulin fibers* · encircling vascular channels · foreign body reaction', 'Graphite = reticulin 착색 *없음*']),
  ('Diffuse 3', ['*Smoker’s melanosis* · *Peutz-Jeghers*(*STK11*) · *Addison*(*ACTH & MSH ↑*)']),
  ('Localized', ['Post-inflammatory', 'Oral melanotic macule = *granule만 증가*', 'Nevus = Junctional → Compound → *Intramucosal*', 'Melanoacanthosis = *빨리 커짐* · 스스로 사라짐', 'Blue nevus = 깊은 *spindle*']),
  ('Malignant melanoma', ['*ABCDE*(Diameter *>6mm* · *Evolving*)', 'in situ = *basal layer 국소*', 'vertical = *결합조직 침습*', 'benign 같아도 *biopsy*']),
  ('Racial pigmentation', ['*attached gingiva* · 균일 · 정상']),
 ]),
]),
]


def md(s):
    s = html.escape(s, quote=False)
    return re.sub(r'\*([^*]+)\*', r'<b>\1</b>', s)


def build():
    body = []
    for sec, groups in S:
        body.append(f'<section><h2>{html.escape(sec)}</h2>')
        for sub, items in groups:
            if sub:
                body.append(f'<h3>{html.escape(sub)}</h3>')
            body.append('<ul>')
            for name, feats in items:
                body.append(f'<li><span class="d">{md(name)}</span> <span class="ar">→</span> ' + ' <span class="sl">/</span> '.join(md(f) for f in feats) + '</li>')
            body.append('</ul>')
        body.append('</section>')
    doc = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>구강병리 시험 직전 최종 정리</title><style>
@page{{size:A4 landscape;margin:6mm 6mm 5mm}}
*{{box-sizing:border-box}}
body{{margin:0;font:8.7pt/1.42 -apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif;color:#1c2430;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.wrap{{max-width:1400px;margin:0 auto;padding:12px}}
@media print{{.wrap{{padding:0;max-width:none}}}}
h1{{font-size:12pt;margin:0 0 4px}}
.cols{{column-count:3;column-gap:12px;column-rule:1px solid #e5e7eb}}
@media screen and (max-width:1000px){{.cols{{column-count:2}}}}
@media screen and (max-width:640px){{.cols{{column-count:1}}body{{font-size:10pt}}}}
section{{margin:0 0 5px}}
h2{{font-size:9.8pt;margin:0 0 2px;padding:1.5px 5px;background:#0f2a44;color:#fff;border-radius:3px;break-after:avoid}}
h3{{font-size:8.7pt;margin:3px 0 1px;color:#0f2a44;border-bottom:1px solid #cbd5e1;break-after:avoid}}
ul{{margin:0;padding:0;list-style:none}}
li{{padding:1px 0 1.5px;border-bottom:1px dotted #e5e7eb;break-inside:avoid}}
.d{{font-weight:800;color:#0f2a44}}
.ar{{color:#94a3b8}}
.sl{{color:#cbd5e1;margin:0 1px}}
li b{{color:#b3261e}}
</style></head><body><div class="wrap">
<h1>구강병리 시험 직전 최종 정리 <span style="font-weight:500;font-size:7.6pt;color:#64748b">윤혜정 · 오규영 · <b style="color:#b3261e">빨간 글씨</b> = 핵심어</span></h1>
<div class="cols">
{chr(10).join(body)}
</div></div></body></html>'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(doc)
    print(OUT, sum(len(i) for _, g in S for _, i in g), 'items')


if __name__ == '__main__':
    build()
