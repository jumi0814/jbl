#!/usr/bin/env python3
"""병리 시험 직전 최종 정리표(12-17) — 병리 총정리 9강(윤혜정 · 오규영 26 자료 범위)의 대표 질환을 A4 가로 두 쪽 표로.
내용 = 병소 한눈표(out/les_*.json · fix_les.json 반영)와 JB 답에서 골라 줄인 것(자체 지식 없음 · 슬라이드 원어 그대로).
python3 tools/master/make/final_sheet.py → work/master/병리_시험직전_최종정리표.html (+ .pdf)
표기: *낱말* = 빨간 핵심어 · ⭐ = 실제 기출 연도 · 💬 = 26 수업 강조
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, 'work', 'master', '병리_시험직전_최종정리표.html')

# (구역 제목, 가르는 축, [(질환, 임상·영상, 조직·검사, 감별·치료·함정, ⭐)])
S = [
('검사·생검 (윤혜정 Biopsy · 오규영 의뢰서)', '종류는 떼는 양·도구로 · 고정액은 FNAB만 다름 · 특수염색은 성분 ↔ 염색 짝', [
 ('생검 종류', '*Incisional* = 병소 + 주변 정상 일부 · 깊이 *3-4 mm* · 길이 3-6mm · 병소에서 *1㎝* 떨어져 전달마취 / *Excisional* = *entire lesion* · *<1cm* · presumed benign · curative + diagnostic',
  '*Punch* = circular blade · 원통 2-8mm(4-5mm) · artifacts 적음 / *FNAB* = 경부 림프절 · 이하선 · 22-23 gauge / *Smear*(Brush) 판정 4 = Negative · Atypical · Positive · Inadequate / *Frozen* = safety margin(sarcoma엔 X)',
  'Small benign lesions 5(절제생검) = Irritation fibroma · Pyogenic granuloma · Mucocele · Squamous papilloma · Verruca vulgaris · 일반의가 생검하기 쉬운 부위 = *Buccal mucosa, gum*(tongue 어려움)', '25'),
 ('조직 고정 · 적응증', '채취 *즉시 혈액 제거* → 표본의 *약 10배 이상* *10% 포르말린*에 완전히 잠기도록 · *FNAB만 95% ethyl alcohol*(Papanicolaou) · 고정액 없으면 saline',
  '적응증 6: *3주 이상* · *모든 적색 patch* · 원인 모를 *대부분의 백색 patch* · 자극원 제거에도 회복 안 됨',
  '금기 3: 매우 깊은 곳 · 주변 구조물 손상 · 과도한 출혈(→ 외과)', '23·22·21·20'),
 ('염색', 'H&E = 기본염색 / 특수염색 4: *PAS* = 당성분 · *candida hyphae*(glycogen) / *Mucicarmine* = *Mucin* / *GMS* = *Fungus ball*(fungal hyphae) / *AFB* = 결핵균(→ Ziehl-Neelsen)',
  '면역조직화학 = 특정 protein: Cytokeratin · Vimentin · SMA · NSE · S-100 · p53',
  '면역형광 감별 4: Pemphigus *IgG/M & C3*(fishnet) · Pemphigoid *IgG & C3*(smooth & linear) · CUS *IgG*(핵) · Lichen planus *Fibrinogen*(shaggy)', '24·23'),
 ('의뢰서', '필수 임상 정보 *5*: 채취부위 · 수술명 · 수술소견 · 병력 및 임상소견 · 임상진단(+3 = 기재사항 8)',
  '동반 정보 9: restoration 관계 · drug history · Medical history · Smoking and alcohol … → *charting*이 매우 중요(💬)',
  '💬 7가지 질문 중 별표 = 7번 의뢰서 작성("병리의가 알고 싶어하는 정보")', '19'),
]),
('면역매개 점막질환 (오규영)', '분리 위치(상피 내 ↔ 기저막) · 면역형광 꼴 · 치료(스테로이드 ↔ 항말라리아제 ↔ 원인 제거)', [
 ('Recurrent aphthous stomatitis', '가장 흔함 · *minor* ≤1cm · 10~14일 · *비각화* 점막 · halo / *major* 1~3cm · 6주 · *반흔* / *herpetiform* 1~3mm · 수십 개 · *수포 없음*',
  '*비특이적* — 임상으로 진단', '스테로이드 · Behçet = 구강 궤양 + 성기 · 안구(포도막염) · 피부 · *pathergy* 중 *둘 이상*', ''),
 ('Lichen planus (OLP)', '*Wickham striae* · posterior buccal mucosa *bilaterally* · 망상형(흔함 · 무증상) / 미란형 = 붉은 미란 + 백선', '*saw-tooth rete pegs* · *band-like T lymphocytes* · *Civatte body* · basal *hydropic degeneration*(액화·공포화) / IF *fibrinogen shaggy*',
  '피부+구강 40% · 구강만 25% · 미란형 → 스테로이드', '25·24·21·20·19'),
 ('Lichenoid contact reaction', '*수복물(아말감) 인접 점막에만* · 제4형 과민반응(만성)', '림프구 + *형질세포* · *심부 perivascular* 침윤', '*수복물 제거* → 사라짐 / OLP = 양측성 · band-like', '25·24·23'),
 ('Pemphigus vulgaris', '40~60세 · 구강이 피부보다 1년 먼저 · 연구개·협점막 · *Nikolsky* 양성', '*desmoglein 3* · *suprabasilar* · *acantholysis* · *Tzanck 세포* · IF *IgG fishnet*(진단에 가장 유용)',
  '*고용량 스테로이드* · 미치료 치사율 60~90% · Paraneoplastic = 비호지킨 림프종 · CLL', '25·20·19'),
 ('Mucous membrane pemphigoid', '*치은*(박리성 치은염) · 반흔성 = 안구 *검구유착*', '*hemidesmosome* · 기저막 · *sub-basilar* · IF *IgG + C3 smooth & linear*', '천포창보다 덜 공격적 · 초기 치료로 안구 진행 방지', '25·23'),
 ('EBA (Epidermolysis bullosa acquisita)', '*성인* · (유전성 EB = *소아* · 자가면역 아님 · EBS · JEB · DEB ⭐22)', '*type VII collagen* · anchoring fibrils · H&E는 MMP와 유사',
  '⚠ "*기저막 하방 결합조직* 성분 자가항체" = EBA(MMP 아님)', '25·23'),
 ('Chronic ulcerative stomatitis', '*50대 여성* · 미란형 OLP와 유사 · 혀·협점막·치은', 'IF 기저층·부기저층 *핵*에 IgG(*ΔNp63α*) · 림프구 + 형질세포', '스테로이드 반응 X → *항말라리아제*(*hydroxychloroquine*)', '25·24·23'),
 ('Erythema multiforme', '촉발인자(*herpes virus* 등) · 피부 *target lesion* · 구강 = *입술 출혈성 가피*(💬) · 치은 거의 X', '비특이적', '*촉발인자 제거* · 자가면역 아님', '25·24'),
 ('Benign migratory glossitis', '*매일 크기·모양 변함*(💬 가장 중요) · *사상유두 소실* 홍반 + 아치형 백선', '*Munro microabscess*(부전각화층 *호중구*)', '자극요인 제거 · 혓솔질 피함', '23'),
 ('GVHD · Wegener', 'GVHD = 동종 골수이식 · 망상형 백색 선조(OLP 유사) · 혀 / Wegener = *strawberry gingivitis*', '', 'GVHD → SCC 위험 ↑ · 출혈성 치은 감별(Wegener · Leukemia · Scurvy)', '24'),
]),
('OPMD (윤혜정) · 하얗게 · 붉게 보이는 병소', '"increased but not inevitable" · 배제 진단 · 이형성 → CIS → SCC = invasion 유무', [
 ('OPMD 정의', '*heterogeneous group* · *variable risk* · *increased but not inevitable* · prevalence *4.5%* · 악성 전환 약 *8%*', '', 'PVL 44-100% 처럼 병소마다 크게 다름', '25·24·23·22·21·20'),
 ('Leukoplakia', '*most common OPMD* · *diagnosis of exclusion*(no evidence for any other disease) · 4.1% · 남 · 40세+', '*Hyperkeratosis* · *Acanthosis*', 'Biopsy mandatory(most severity) · 전환 *4-22%* · 2-4년 내 · 이형성 동반 *12%* · non-homogeneous = 여러 군데 biopsy(early invasive SCC)', '25·24·23·22·21·20'),
 ('Epithelial dysplasia → CIS → SCC', 'mild · moderate · severe · Dysplastic epithelial cells *a~h* 8가지', 'CIS = *entire thickness*(= severe dysplasia) · *no invasion* / SCC = *basement membrane* 넘어 *tumor island*', '*Excise and observe*(재발 10-35%) · SCC = Cancer surgery', '25·24·23·21·20·19'),
 ('Erythroplakia', '*red patch* · 0.01-0.83% · 백반증보다 드물지만 훨씬 위험', '*severe dysplasia* · *CIS* · *OSCC*', '*greater risk for malignancy*', '23'),
 ('PVL', 'Extensive white plaque · *irregular, rough surface* · 하악 협측 치은', 'biopsy하면 대부분 dysplasia', '강력한 전암병소 · up to *70%* · Verrucous carcinoma와 감별', '23'),
 ('하얀 병소 DDx (JB 빈칸)', 'History of trauma → *Frictional keratosis*(Linea alba · Alveolar ridge keratosis) / 잡아당기면 사라짐 → *Leukoedema*', 'Candidal infection → *Hyperplastic candidiasis*(*PAS* · 균사) / *Band like T cell* → *Lichen planus* / *Perinuclear condensation* → *White sponge nevus*',
  'Epithelial atypia → *epithelial dysplasia* · Alveolar ridge keratosis = *retromolar pad* · *No epithelial atypia*', '25·24·21·20·19'),
]),
('감염성 점막질환 (오규영)', '원발 ↔ 재발 · 잠복 신경절 · 부위(각화·비각화 · 연구개 · 전방) · 조직 열쇠', [
 ('HSV', '원발 = *어린아이* · *각화·비각화* 다발성 소포 → 궤양 · 발열(💬 위치) / 재발 = 삼차신경절 · *cold sore* · 구내 = 치과치료 후 *대구개공* 주변', '*풍선확장 변성* · *호산성 봉입체* · *다핵 상피거대세포*(VZV 동일)', '헤르페스모양 아프타 = 수포 없음 · 비각화 / Herpetic whitlow = 손가락', '24'),
 ('VZV (HHV-3)', '*Varicella* = 원발(소아 · 원발에도 증상) / *Herpes zoster* = 재발 · *편측성* · T3~L3 · V1·V2·V3', 'HSV와 동일', '포진후 신경통(한 달 이상) · *Ramsay-Hunt* = 무릎신경절 · 동측 안면마비 · 외이도 · 혀 전방 2/3 미각', '20'),
 ('Coxsackie · EBV', '*Herpangina* = *목젖 근처 연구개* · 1주 이내 / *Hand-foot-and-mouth* = 1~5세 · 손·발바닥·구강 *전방* · 1~2주', '', 'EBV = *Infectious mononucleosis*(연구개 *점상출혈*) · Burkitt · 비인두암 · Hairy leukoplakia', ''),
 ('HIV 구강 · Hairy leukoplakia · Kaposi', 'CD4 200/μl ↓ · 그룹 1(💬): 칸디다증 · 털백반증 · 카포시 · 비호지킨 림프종 · 치주질환', 'Hairy = *혀 측면 변연부* 백색반 · *EBV 양성* / Kaposi = *HHV-8* · *경구개·연구개* · 과염색 내피세포', '', ''),
 ('Scarlet fever · Tuberculosis', '성홍열 = 베타 용혈성 연쇄상구균 · *딸기혀* → 류마티스열 · 관혈적 치료 전 *예방적 항생제* / 결핵 = 폐에서 이차 · *만성 궤양* · 경부림프절', '결핵 = *건락괴사 육아종* · *Langhans cells* · 항산성(*Ziehl-Neelsen*)', '구강 궤양 + 림프절 감별 = 매독 · 헤르페스 · 결핵', '23·20'),
 ('Syphilis', '1기 *chancre*(하감) · 2기 *mucous patch* · 3기 *gumma*(구개 천공)', '고무종 = 육아종성 염증', '선천 = *Hutchinson triad* 💬 = 실명 · 청각장애 · 치아이상(*Hutchinson incisor* · *mulberry molar*)', '20'),
 ('Candidiasis', '*Thrush* = 크림 반점 *쉽게 제거* · 하방 홍반 / 위축성 3 = *Denture stomatitis*(상악 의치) · *Angular cheilitis*(수직고경 ↓) · *Median rhomboid glossitis* / 만성 증식성 = *교합선 협점막* · 닦이지 않음', '균사 *부전각화층* 침입 · *PAS 자홍색*', '만성 증식성 = 전암병소와 유사 → *생검* · Antifungal · re-biopsy', '25·24·21·20·19'),
]),
('구강점막 종창성 병소 (오규영)', '조직 기원 · 색(정상 ↔ 붉음 ↔ 푸름) · 반응성 ↔ 종양 ↔ 기형', [
 ('Squamous papilloma ↔ SCC', '유두종 = *HPV* · *cauliflower* · 백·분홍 / SCC = *궤양* · *경결감* · 구강 최다 악성', '유두종 = 유두상 증식 / SCC = 형성이상 상피 *기저막 침습*', '', ''),
 ('치은 종창 4 (정상색 ↔ 붉음)', '*Irritation fibroma* = 정상색 *돔* · 가장 흔함 / *Peripheral ossifying fibroma* = 단단 · 궤양 가능', '섬유종 = 성숙 *교원질* / POF = *유골(osteoid)* · *골소주*', 'JB 국소적 치은 종창 5: fibroma · pyogenic granuloma · POF · PGCG · parulis · epulis fissuratum 등', '21·20·19·17'),
 ('Pyogenic granuloma ↔ PGCG', 'PG = *붉은* · *표면 궤양* · 매우 빠르게 자람 / PGCG = *적색·보라색* 돔', 'PG = *육아조직* · 적혈구 찬 *혈관 증식*(💬 가장 중요) / PGCG = *다핵거대세포* · 적혈구 배경', '혈관이면 PG · 거대세포면 PGCG · 출혈성 치은 감별 3+', '24·21·20·19·17'),
 ('Lipoma · Leiomyoma · Venous malformation', '지방종 = *부드러운 유동성* · 경계 명확 / 평활근종 = *단단* · 혈관 기원 푸름 / 정맥 기형 = *푸른 결절* · 나이 들며 *증가*', '성숙 지방 / *cigar 모양 핵* · *Masson trichrome* 붉음 / *확장된 정맥*', '', '20'),
 ('Lymphangioma ↔ Schwannoma', '둘 다 *혀 등쪽 면* · 림프관종 = *자갈·개구리알* 표면', '림프관종 = 얇은 벽 · *호산성 림프액* / 신경초종 = *Antoni A*(*palisading* · *Verocay body*) · Antoni B', '', '21·20'),
 ('소타액선 3', '*Necrotizing sialometaplasia* = 구개 · 무통 종창 → *분화구 궤양* / *Pleomorphic adenoma* = 느림 · 경계 명확', '괴사 + 도관 *편평상피 화생* / *근상피세포* · 다양한 간질(점액 · 유리질화 · 연골)', '*Adenoid cystic carcinoma* = *perineural invasion*(💬) · *cribriform*(스위스치즈) · 재발 ↑', ''),
]),
('비치성 악골종양 (오규영 · 조직 기원 6)', '골 · 골수 · 연골 · 혈관 · 신경 · 치성상피 — 만드는 물질과 세포로 가름', [
 ('Osteoma · Gardner syndrome', '골종 = *periosteal*(표면) · *endosteal*(내부) · 결절성 / Gardner = *다발성 골종* · *미맹출치·과잉치·치아종* · *다발성 장내 용종*', '*compact* · *cancellous* osteoma', 'Gardner = *APC* · 상염색체 우성 · 용종 악성전환 → 장내시경', '25·22·21·20·19·18·17'),
 ('Osteosarcoma ↔ Chondrosarcoma', '골육종 = 가장 흔한 악성 골종양 · 경계 불명확 파괴성 · *햇살 모양 골막반응* / 연골육종 = 투과상 내 *불투과성 물질 산재*', '골육종 = *비정상적인 유골(osteoid)* · *pleomorphic*(💬) / 연골육종 = 비정상 *연골* · 큰 lacuna', '유골이면 골육종 · 연골이면 연골육종', '22'),
 ('Burkitt ↔ Multiple myeloma', 'Burkitt = *어린이 턱뼈* · *EBV* · *MYC* / MM = *두개관 punched-out* · *벤스-존스* · *아밀로이드*', 'Burkitt = *starry-sky*(*CD20*+ 림프구 + 대식세포) / MM = *핵 편심 형질세포* · 단클론성', '', ''),
 ('Intraosseous vascular malformation', '*20대 이전* · 하악 · *치은열구 자발적 출혈* · *다방성* 투과상 · 간혹 *sunburst* 골막반응', '여러 혈관 문합 · 빈 공간', '💬 골막반응만 보고 골육종 X · *조직검사 전 혈관 의심* · 동정맥기형 = *심각한 출혈*', '22·20·19·16'),
 ('Central neurofibroma ↔ Central MEC', '신경섬유종 = 하악 · *하악관과 연결* 경계 명확 투과상 / MEC = 대부분 하악 · *치성상피* 기원', '신경섬유종 = 방추형 · *콤마 모양 핵* · *S-100*+ / MEC = *점액세포 · 표피양세포 · 중간형세포* · 낭성 · 대부분 *low-grade*', '', ''),
]),
('치성종양 (오규영)', '영상(다방성 · 단방성 · 석회화) → 조직 열쇠말 하나', [
 ('Ameloblastoma', '*다방성* 투과상(감별 셋 = Ameloblastoma · *Odontogenic myxoma* · *OKC*)', '상피 섬 · *역극성(reverse polarization)* · *peripheral palisading*(💬) · *성상세망* 유사 / 망상형 = 그물망', '', '24·22·21·19·17'),
 ('Unicystic ameloblastoma', '*단방성* — multilocular하면 안 됨', '강형 · *내강형*(내강 돌출) · *벽재형*(피막 침범)', '강형·내강형 = 적출 / *벽재형 = 적출 후 변연절제술*', '20'),
 ('AOT · CEOT · COC (석회화 셋)', 'AOT = CEJ 아래 투과상 · *snowflake* / CEOT · COC = 투과상 내 *불투과성 반점*', 'AOT = *rosette-like* · *duct-like* · *두꺼운 피막*(💬) / CEOT = 다각형 상피 · *Liesegang ring* · *amyloid*(*Congo red*) / COC = *ghost cells*(💬)', 'AOT = 피막 덕에 수술 간편 · 재발 적음', '25·20'),
 ('Odontoma · AFO', '*가장 흔한 치성종양 70%* · *hamartoma* · 0~20세 · *맹출지연* · 복합 = *전방부 · 치아 모양* / 복잡 = *구치부 · 덩어리*', '복합 = 일정한 배열 / 복잡 = 불규칙 / AFO = 연조직 *법랑모세포 섬유종* + 경조직 복잡치아종', '쉽게 적출 · 재발 없음', '20'),
 ('Odontogenic myxoma', '*다방성* 투과상 · 절단면 *gelatinous*', '*myxoid stroma* · *stellate* 간엽세포', '바탕이 myxoid면 점액종', '24·22·21·19·17'),
]),
('착색 병소 (윤혜정 · 25 자료 — 26 미시행)', '색 → 원인(혈액·혈관 ↔ 외인성 ↔ 멜라닌) · 멜라닌은 Diffuse 3 · Localized 5 · 악성', [
 ('파랑·보라·빨강 = 혈액·혈관', '*Submucosal hemorrhage* = red/purple → blue-black · petechiae · purpura · ecchymosis · hematoma / *Varix* = 노년 · *혀 측방* · 혈전 / *Vascular malformation·hemangioma* = 입술·혀', '출혈 = 결합조직에 고인 RBC / varix = 늘어난 정맥 / 혈관종 = *혈관 수 증가*', 'Racial = *attached gingiva* · 균일(정상)', '25·22'),
 ('외인성 착색 (약물 3 · 중금속)', '*Minocycline* = blue gray · *치은* / *Hydroxychloroquine* = gray·blue black · *입천장* / *Imatinib* = *dark brown* · 구개 / 중금속 = *blue gray line @ marginal gingiva*', '', '', '25·22'),
 ('Amalgam ↔ Graphite tattoo', '착색 주변 *보철물 금속* · 무치악 회색 점 증례', 'Amalgam = *reticulin fibers* · *encircling vascular channels* · foreign body reaction / Graphite = reticulin 착색 *없음*', '가역적임을 알려 안심(extrinsic)', '25·24'),
 ('멜라닌 Diffuse 3', '*Smoker’s melanosis*(전방 순측 치은) · *Peutz-Jeghers*(*STK11* · 장 용종) · *Addison*(*ACTH & MSH ↑*)', '', 'Oral melanocytic lesion 3개 이상 = Diffuse 3 + Localized', '22'),
 ('멜라닌 Localized', '*Post-inflammatory*(OLP 인근) · *Oral melanotic macule*(갈색 점) · *Nevus*(Junctional → Compound → *Intramucosal*) · *Melanoacanthosis*(*빨리 커짐* · R/O melanoma · 스스로 사라짐) · *Blue nevus*(약간 파랑)', 'macule = *granule만 증가* · melanocyte 수 그대로 / melanoacanthosis = *spinous layer*까지 melanocyte / blue = 깊은 *spindle*', '', '25·24·22'),
 ('Malignant melanoma', '*ABCDE* = Asymmetry · Border · Color variegation · Diameter *>6mm* · *Evolving* · palate 발생 → biopsy', 'in situ = *basal layer 국소* / radial = basal 따라 전반 · 아래로 안 내려감 / vertical = *결합조직 침습* · 종괴', 'benign 같아도 *biopsy*', '25·24·22·21·18·17'),
]),
]


def md(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*([^*]+)\*', r'<b>\1</b>', s)
    s = s.replace(' / ', ' <em class="sep">▸</em> ')
    return s


def build():
    rows = []
    for title, axis, items in S:
        rows.append(f'<tr class="sec"><th colspan="4">{html.escape(title)}<span>{html.escape(axis)}</span></th></tr>')
        for name, c1, c2, c3, y in items:
            yy = ''.join(f'<i>{v}</i>' for v in y.split('·')) if y else ''
            rows.append(f'<tr><td class="n">{md(name)}{"<span class=yy>"+yy+"</span>" if yy else ""}</td><td>{md(c1)}</td><td>{md(c2)}</td><td>{md(c3)}</td></tr>')
    doc = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>구강병리 시험 직전 최종 정리표</title><style>
@page{{size:A4 landscape;margin:5mm 5.5mm 4.5mm}}
*{{box-sizing:border-box}}
body{{margin:0;font:6.95pt/1.18 -apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif;color:#1c2430;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.wrap{{max-width:1400px;margin:0 auto;padding:10px}}
@media print{{.wrap{{padding:0;max-width:none}}}}
h1{{font-size:11.5pt;margin:0 0 2px;letter-spacing:-.2px}}
.sub{{color:#5b6573;font-size:7.3pt;margin-bottom:4px}}
.sub b{{color:#b3261e}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
col.c0{{width:13.5%}}col.c1{{width:32.5%}}col.c2{{width:30%}}col.c3{{width:24%}}
thead th{{background:#1f2937;color:#fff;font-weight:700;text-align:left;padding:3px 5px;font-size:7.4pt}}
td{{border-bottom:1px solid #e3e6ea;padding:1.1px 4px;vertical-align:top;word-break:keep-all;overflow-wrap:anywhere}}
td b{{color:#b3261e;font-weight:700}}
td.n{{font-weight:800;color:#0f2a44}}
td.n b{{color:#0f2a44}}
tr:nth-child(even) td{{background:#fafbfc}}
tr.sec th{{background:#e8eef6;color:#0f2a44;text-align:left;padding:1.6px 4px;font-size:7.6pt;border-top:1.5px solid #0f2a44;break-after:avoid}}
tr.sec th span{{font-weight:500;color:#4a5566;font-size:7.1pt;margin-left:8px}}
.n .yy{{margin-left:3px;line-height:1.1}}
td.n i{{display:inline-block;font-style:normal;font-weight:700;color:#7a4a00;background:#fdf1d6;border-radius:3px;padding:0 3px;margin:0 2px 1px 0;font-size:6.3pt;padding:0 2px;margin:0 1px 1px 0}}
tr{{break-inside:avoid}}
.sep{{font-style:normal;color:#9aa3ae;font-size:6pt;margin:0 1px}}
.foot{{margin-top:3px;color:#6b7280;font-size:6.6pt}}
</style></head><body><div class="wrap">
<h1>구강병리 시험 직전 최종 정리표 <span style="font-weight:500;font-size:8pt;color:#5b6573">윤혜정 · 오규영 · 26 강의자료 범위(착색 병소만 25 자료)</span></h1>
<div class="sub"><b>빨간 글씨</b> = 슬라이드 원어 핵심어 · <span style="background:#fdf1d6;color:#7a4a00;font-weight:700;padding:0 3px;border-radius:3px">25</span> = 실제 기출 연도 · 💬 = 26 수업 강조 · A ↔ B = 감별 짝 · 출처 = 26 윤혜정(Biopsy · OPMD) · 26 오규영(의뢰서 · 면역매개 · 감염 · 종창 · 비치성 악골종양 · 치성종양) · 25 윤혜정(착색) · JB 답 — 26 자료에 없는 옛 주제는 뺌</div>
<table><colgroup><col class="c0"><col class="c1"><col class="c2"><col class="c3"></colgroup>
<thead><tr><th>질환</th><th>임상 · 영상 (단서)</th><th>조직 · 검사</th><th>감별 · 치료 · 함정</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table>
<div class="foot" style="display:none">출처 = 26 윤혜정 Biopsy · OPMD / 26 오규영 의뢰서 · 면역매개 · 감염 · 종창 · 비치성 악골종양 · 치성종양 / 25 윤혜정 착색 병소 · JB 답(연도 = 복원 표기) — 26 자료에 없는 옛 주제(골 융기 · 섬유골성 병소 · 악골 감염 등)는 뺌.</div>
</div></body></html>'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(doc)
    print(OUT, sum(len(x[2]) for x in S), 'rows')


if __name__ == '__main__':
    build()
