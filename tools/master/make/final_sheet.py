#!/usr/bin/env python3
"""병리 시험 직전 최종 정리(12-17 v3 — 핵심어 보강 · 구역 색 · v2 — 사용자 예시 꼴: '질환 → 특징 / 특징 / …' · 연도·출처 표시 없음).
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
  ('Biopsy', ['*representative sample* → *definite diagnosis*', '유용성 3 = 진단 · 치료(*treatment strategy*) · 기록(*healing or relapse*)']),
  ('Incisional biopsy', ['병소 + *주변 정상 조직* 일부', '깊이 *3-4 mm* · 길이 3-6mm', '병소에서 *1㎝* 떨어져 전달마취', '타원형 V자형', '*봉합사*로 변연부 표시(잔존 병소)', '조직겸자 → 표본 눌려 손상 주의']),
  ('Excisional biopsy', ['*entire lesion*', '*<1cm* · *presumed benign*', '*curative + diagnostic*', 'Small benign lesions 5 = Irritation fibroma · Pyogenic granuloma · Mucocele · Squamous papilloma · Verruca vulgaris']),
  ('Punch', ['*circular blade*', '*full thickness* of the mucosa', '원통 *2-8mm*(*4-5mm*)']),
  ('FNAB', ['*23 gauge*', '*경부 림프절* · *타액선(특히 이하선)*', '*95% ethyl alcohol* · *Papanicolaou*']),
  ('Smear(Brush) · Frozen', ['Smear 판정 = Negative · Atypical · Positive · Inadequate', 'Frozen = *동결표본* · 상피 기원 악성종양 *safety margin*(sarcoma엔 X)']),
  ('조직 고정', ['채취 즉시 *혈액 제거*', '표본의 *약 10배 이상* *10% 포르말린*에 완전히 잠기도록', 'FNAB만 95% ethyl alcohol']),
  ('적응증 · 금기', ['*3주 이상* · 자극원 제거에도 회복 X', '*모든 적색 patch* · 원인 모를 *대부분의 백색 patch*', '금기 = 매우 깊은 곳 · 주변 구조물 손상 · 과도한 출혈 → 외과로']),
  ('생검하기 쉬운 부위', ['*Buccal mucosa · gingiva*(통증 · 부종 낮음)', 'tongue은 부종 큼 · 어려움']),
  ('특수염색', ['*PAS* → 당성분(glycogen) · *candidal hyphae*', '*Mucicarmine* → *Mucin*', '*GMS* → *Fungus ball*', '*AFB* → 결핵균', 'H&E = 기본염색']),
  ('면역조직화학', ['*항원항체 반응* → 특정 protein 검출', '*Cytokeratin* · *Vimentin* · SMA · NSE · S-100 · p53']),
  ('면역형광 감별 4', ['Pemphigus → *IgG/M & C3*', 'Pemphigoid → *IgG & C3*', 'Chronic ulcerative stomatitis → *IgG*', 'Lichen planus → *Fibrinogen*']),
  ('의뢰서', ['필수 임상 정보 5 = 채취부위 · 수술명 · 수술소견 · 병력 및 임상소견 · 임상진단', '감염성 질환 = HIV · TB · HBV · HCV · *VDRL* · *CJD*', '*charting*이 매우 중요']),
 ]),
]),
('면역매개 점막질환', [
 ('궤양', [
  ('Recurrent aphthous stomatitis', ['*가장 흔한* 질환 · *15~20%*', '조직 *비특이적* → 임상으로 진단', '스테로이드']),
  ('Aphthous minor · major · herpetiform', ['minor = *≤1cm* · 10~14일 · *비각화 점막* · *홍반성 테두리(halo)*', 'major = *1~3cm* · 6주 · *반흔*', 'herpetiform = *1~3mm* · 수십 개 · *10대 후반* · *수포 없음*']),
  ('Behçet syndrome', ['구강 궤양 + 성기 궤양 · 안구(포도막염) · 피부 · *pathergy* 중 *둘 이상*']),
 ]),
 ('태선 · 태선양', [
  ('구강 편평태선(OLP)', ['기저막 *액화* · 기저세포 *공포화*(hydropic degeneration)', '상피 아래 *band like T cell*(*CD8+*) 침윤', '*hyperkeratosis* · *acanthosis*', '*Wickham striae*', '*saw tooth rete pegs*', '*Civatte body*', '*fibrinogen shaggy* pattern', '*양측성* 발생', '피부+구강 40% · 피부만 35% · 구강만 25% · 피부는 2년 내 소실', '미란형 = 붉은 미란 + 백선 → 생검 · 스테로이드']),
  ('Lichenoid contact reaction', ['*수복물(아말감) 인접 점막에만*', '*제4형 과민반응*(만성)', '림프구 + *형질세포* · *심부 perivascular* 침윤', '*수복물 제거* → 소실']),
  ('Lichenoid drug reaction', ['*약물*', '중심 *홍반* + 주변 *방사상 백색 선조*']),
  ('Chronic ulcerative stomatitis', ['*50대 여성* · 미란형 OLP와 유사', '기저층 *핵*에 IgG(*ΔNp63α*)', '스테로이드 반응 X → *항말라리아제(hydroxychloroquine)*']),
  ('GVHD', ['*동종 골수이식* · *HLA*', '망상형 백색 선조(OLP 유사) · 호발 *혀*', '*SCC 위험 ↑*']),
 ]),
 ('수포성(자가면역)', [
  ('Pemphigus vulgaris', ['*40~60세*', '니콜스키 양성', '*desmosome*(desmoglein 3)', '*acantholysis*', '*Tzanck cell*', '*IgG fishnet* pattern', '*suprabasilar* bulla', '정상 두께 상피 · *정상 rete peg*', '면역형광 = 진단에 *가장 유용* · *초기 · 병소 주위 조직*', '구강이 피부보다 먼저', '*고용량 스테로이드* · 미치료 치사율 60~90%']),
  ('Paraneoplastic pemphigus', ['*악성종양 연관*', '*비호지킨 림프종* · *CLL*(혈액암)']),
  ('Mucous membrane pemphigoid', ['니콜스키 양성', '*hemidesmosome*', '*IgG + C3 smooth linear* pattern', '*subbasilar* bulla', '*치은*(박리성 치은염)', '*검구유착*(반흔성)']),
  ('Epidermolysis bullosa acquisita', ['*제7형 교원질 anchoring fibril*(기저막을 결합조직에 부착)에 대한 자가항체', '제7형 교원질에 *IgG* 항체 침착', '*성인* · H&E는 MMP와 유사']),
  ('Hereditary EB', ['*소아* · 자가면역 아님', '*EBS · JEB · DEB*', '*마찰 · 외상 부위*']),
 ]),
 ('그 밖', [
  ('Erythema multiforme', ['*촉발인자*(herpes virus 등)', '피부 *target lesion* = *표적 · 과녁병소 · 황소 눈(bull’s eye)*', '구강 = *입술 출혈성 가피* · *치은 침범 거의 없음*', '조직 비특이적', '촉발인자 제거 · 자가면역 아님']),
  ('Benign migratory glossitis', ['*매일 크기 · 모양 변함*', '*사상유두 소실* 홍반 + 아치형 백선', '*Munro microabscess*(*호중구*)']),
  ('전신질환 구강 소견', ['SLE = *ANAs* · *butterfly rash*', 'Systemic sclerosis = *collagen deposition* · *microstomia*', 'Angioedema = *IgE-mediated* · *Type I*', 'Crohn = *granulomatous inflammation* · ileum, colon', 'Wegener = *systemic vasculitis* · *strawberry gingivitis*']),
 ]),
]),
('OPMD · 하얀 · 붉은 병소', [
 (None, [
  ('OPMD', ['*heterogeneous group* · *variable risk*', '*increased but not inevitable*', 'prevalence *4.5%* · 악성 전환 약 *8%*(PVL 44-100%)']),
  ('Leukoplakia', ['*most common OPMD*', '*diagnosis of exclusion*(다른 어떤 질환으로도 규정 불가)', 'prevalence *4.1%* · 40세 이상 남성', '*hyperkeratosis* · *acanthosis*', '*biopsy mandatory*(가장 심한 부위)', '악성 전환 *4-22%* · 이형성 동반 *12%*', 'non-homogeneous(granular) = *early invasive SCC* 가능 · 여러 군데 biopsy']),
  ('Epithelial dysplasia → CIS → SCC', ['*cellular atypia* · *mild · moderate · severe*', 'dysplastic cells *a~h*', 'CIS = *entire thickness* · *no invasion* = severe dysplasia', 'SCC = *basement membrane* 침습 · *tumor island* → *Cancer surgery*', '*Excise and observe*']),
  ('Erythroplakia', ['*red patch*', 'prevalence *0.01-0.83%*', '*severe dysplasia · CIS · OSCC*', '*greater risk for malignancy* · 백반증보다 훨씬 위험']),
  ('PVL', ['*irregular, rough surface* · 하악 순측 치은', '강력한 전암병소 · up to *70%*', '보면 바로 biopsy · Verrucous carcinoma와 감별']),
 ]),
 ('하얀 병소 감별', [
  ('History of trauma', ['*Frictional keratosis*', '*Linea alba* = *white line* · *keratinocyte edema* · 교합 외상', '*Alveolar ridge keratosis* = *retromolar pad* · *poorly demarcated* · *무치악 씹는 부위* · *No atypia*']),
  ('잡아당기면 사라짐', ['*Leukoedema*']),
  ('Candidal infection', ['*Chronic hyperplastic candidiasis*', '*PAS* → *keratin층* 침습 *candidal hyphae*', 'routine leukoplakia와 감별 어려움', '*Antifungal* · 주기적 *re-biopsy*']),
  ('Band like T cell', ['*Lichen planus*']),
  ('Perinuclear condensation', ['*White sponge nevus*']),
  ('Epithelial atypia', ['*Epithelial dysplasia*']),
 ]),
]),
('감염성 점막질환', [
 ('바이러스', [
  ('헤르페스 병소', ['*풍선변성* + 상피세포 *다핵화* + *호산성 봉입체*(HSV · VZV 같음)', '풍선변성 = *수분 축적* · 다핵 = 세포 *융합*']),
  ('Primary herpetic gingivostomatitis', ['대부분 무증상 · *1%*만 급성', '*어린아이*', '*각화 · 비각화* 점막 다발성 소포 → *다발성 궤양*', '발열 · 림프절병증 2~10일']),
  ('Recurrent herpes', ['*삼차신경절* 잠복 → 재활성화', '입술 = *cold sore* · 가장 흔한 형태 · *상기도 감염* 후', '구내 = *치과치료 · 국소마취* 후 *대구개공* 주변']),
  ('Herpetic whitlow', ['*손가락*', '활성 병소와 *직접 접촉* · 과거 *치과 의료인* · 자가감염']),
  ('Varicella · Herpes zoster', ['HHV-3', '수두 = 원발 · *소아* · 원발에도 증상 · 발진 → 수포/농포 → 딱지', '대상포진 = 재발 · *편측성* · *T3~L3* · *V1 · V2 · V3*', '*포진후 신경통*(한 달 이상)', '*Ramsay-Hunt* = 동측 안면마비 · 외이도 · 혀 전방 2/3 미각']),
  ('Herpangina ↔ 수족구병', ['콕사키', '헤르판지나 = *학령기* · *목젖 근처 연구개* · 1주 이내', '수족구병 = *1~5세* · 전염성 매우 강함 · 손 · 발바닥 · 구강 *전방* · 1~2주']),
  ('EBV', ['*Infectious mononucleosis* = *청소년 · 젊은 성인* · *타액* · 연구개 점상출혈', '*Hairy leukoplakia* = *혀 측면 변연부* 백색반 · *과부전각화증* · EBV 양성 세포', 'Burkitt lymphoma']),
  ('Kaposi sarcoma', ['*HHV-8* · *혈관종양*', 'HIV 양성 남성 *10~20%*', '*경구개 · 연구개*', '*과염색 내피세포*']),
  ('HIV', ['*역전사효소* · *CD4 200개/μl 이하*', '그룹 1(강한 연관) = 칸디다증 · 털백반증 · 카포시 육종 · 비호지킨 림프종 · 치주질환', '치주 = *선상 치은홍반 · 괴사성 치은염 · 괴사성 치주염*']),
 ]),
 ('세균', [
  ('Scarlet fever', ['*베타 용혈성 연쇄상구균* · *발적독소*', '*딸기혀*(버섯유두 커짐)', '류마티스열 → 관혈적 치료 전 *예방적 항생제*']),
  ('Tuberculosis', ['*호기성 간균* · 구강은 *이차감염*', '*건락괴사 육아종* · *Langhans cells*', '*Ziehl-Neelsen*(항산성)', '만성 궤양 · 경부림프절']),
  ('Syphilis', ['*Treponema pallidum*', '1기 *chancre*(굳은 궤양 · 접촉부위) · 2기 *mucous patch*(1기 미치료) · 3기 *gumma*(*육아종성 염증* · 코 · 구개 · 혀 파괴)', '선천 = *Hutchinson triad*(실명 · 청각장애 · 치아이상 = *Hutchinson incisor* · *mulberry molar*)']),
 ]),
 ('진균', [
  ('Pseudomembranous candidiasis', ['*Thrush*(아구창) · 가장 흔함', '*쉽게 닦임* · 하방 *홍반성 점막*', '*부전각화층* 균사 · *PAS 자홍색*']),
  ('Atrophic candidiasis', ['*붉고 매끄러운* 점막', '*Denture stomatitis* = *잘 맞지 않는 상악 의치* 하방 · 야간 의치사용', '*Angular cheilitis* = *양쪽 입꼬리 열구* · *수직고경 ↓*', '*Median rhomboid glossitis* = *혀 등쪽 정중부* · 미치료 시 홍반성 결절']),
  ('Chronic hyperplastic candidiasis', ['*칸디다 백반증*', '*교합선 협점막* · 안 닦임', '백반증과 유사 → *생검*']),
 ]),
]),
('구강점막 종창성 병소', [
 (None, [
  ('Squamous papilloma ↔ SCC', ['유두종 = *HPV* · *cauliflower* · 유두상 · 백색 또는 분홍색', 'SCC = *가장 흔한 악성* · 궤양 · *경결감* · 사마귀 모양 · *형성이상* 세포가 *기저막 침습*']),
  ('Irritation fibroma', ['*만성자극* → *과증식* · 가장 흔한 결절성 증식(traumatic fibroma)', '*정상 색깔* *돔* 결절', '성숙 *교원질*']),
  ('Peripheral ossifying fibroma', ['*골막 또는 치주인대* 기원', '단단한 종창', '*유골(osteoid)* · *골소주*']),
  ('Peripheral giant cell granuloma', ['*적색 · 보라색* 돔', '*다핵거대세포* + 단핵세포(조직구) · *적혈구 배경*']),
  ('Pyogenic granuloma', ['*혈관 내피세포의 반응성 증식*', '*붉은* · *표면 궤양* · 빠르게 자람', '*육아조직* · 적혈구 찬 *다수의 혈관*']),
  ('Lipoma · Leiomyoma', ['지방종 = *부드러운 유동성* · *성숙 지방조직*', '평활근종 = 동맥 · 세동맥 둘레 · 혈관 기원은 *푸른색* · *cigar 모양 핵* 평행한 다발 · *Masson trichrome* 붉은색']),
  ('Venous malformation', ['*정상 내피세포* 혈관 기형', '*푸른 결절* · 나이 들며 커짐', '*확장된 정맥*']),
  ('Lymphangioma ↔ Schwannoma', ['둘 다 *혀 등쪽 면*', '림프관종 = *개구리알 · 자갈* · 얇은 관벽 림프관 · 호산성 림프액', '신경초종 = *슈반세포* · *Antoni A · B* · *palisading* · *Verocay body*']),
  ('Necrotizing sialometaplasia', ['*구개* · 초기 *무통성 종창* → *분화구 궤양*', '소타액선 *소엽 괴사* + 도관 *편평상피 화생*']),
  ('Pleomorphic adenoma', ['느림 · 경계 명확', '도관 상피 + *근상피세포* · 다양한 간질(*점액성 · 유리질화*)']),
  ('Adenoid cystic carcinoma', ['*perineural invasion* → 재발 ↑', '*과염색된 핵*', '*cribriform*(스위스치즈 · 벌집)']),
 ]),
]),
('비치성 악골종양', [
 (None, [
  ('Osteoma', ['피질골 · 해면골의 *결절성 종양*', '*periosteal · endosteal*', '*compact · cancellous*']),
  ('Gardner syndrome', ['*APC* · 상염색체 우성', '*다발성 골종*', '*미맹출치 · 과잉치 · 치아종*', '*다발성 장내 용종*']),
  ('Osteosarcoma', ['가장 흔한 악성 골종양', '경계 불분명 *파괴성 병소* · *햇살 모양 골막반응*', '*악성 결합조직세포*가 만든 *비정상적인 유골(osteoid)* · pleomorphic']),
  ('Chondrosarcoma', ['*비정상적인 연골*', '투과상 내 *불투과성 물질 산재*(석회화 정도 따라)', '연보라색 matrix · 큰 lacuna']),
  ('Burkitt lymphoma', ['*어린이 턱뼈*', '*starry-sky*(대식세포)', '*EBV* · *MYC* · *CD20*']),
  ('Multiple myeloma', ['*punched-out*(두개관)', '*Bence-Jones* · *아밀로이드*', '*핵 편심 형질세포* · *단클론성* 면역글로불린']),
  ('Intraosseous vascular malformation', ['20대 이전 · 하악', '*치은열구 자발적 출혈*', '다방성 · 간혹 *sunburst*', '동정맥기형 = *심각한 출혈* → *조직검사 전 혈관 의심*']),
  ('Central neurofibroma', ['*신경 주위 섬유모세포* 기원', '*하악관과 연결*', '방추형 세포 *불규칙* 배열 · *콤마 모양 핵* · *S-100*+']),
  ('Central mucoepidermoid carcinoma', ['악골 내(하악) · *치성상피* 기원', '*점액세포 · 표피양세포 · 중간형세포*', '*낭성* · 대부분 *low-grade*']),
 ]),
]),
('치성종양', [
 (None, [
  ('다방성 투과상 감별 3', ['*Ameloblastoma · Odontogenic myxoma · OKC*']),
  ('Ameloblastoma', ['여포형 = 상피 섬 · *reverse polarization*(역극성) · *peripheral palisading* · *성상세망* 유사 세포', '망상형 = *그물망 · 얇은 끈* · 역극성 없음']),
  ('Unicystic ameloblastoma', ['*단방성*(multilocular면 X)', '강형(*luminal*) · 내강형(*intraluminal* · 내강 내 돌출) = 적출', '*벽재형(mural)* = 섬유성 피막 침범 → *적출 후 변연절제술*']),
  ('AOT', ['*rosette-like · duct-like*', '*두꺼운 피막*', '*snowflake*', '수술 간편 · 재발 적음']),
  ('CEOT', ['*Liesegang ring*', '*amyloid*(*Congo red*)', '세포간교 뚜렷한 *다각형* 상피 · 유사분열 없음']),
  ('COC', ['*β-catenin*', '*ghost cells* = *핵 소실 호산성 상피세포*', '투과상 내 *불투과성 반점*']),
  ('Odontoma', ['*가장 흔한 치성종양(70%)* · *hamartoma*', '*0~20세* · *맹출지연*', '복합 = *전방부 · 치아 모양* · 복잡 = *구치부 · 덩어리*', '*쉽게 적출*']),
  ('Ameloblastic fibro-odontoma', ['*법랑모세포 섬유종 + 복잡치아종*(이름 = 조직)']),
  ('Odontogenic myxoma', ['*myxoid stroma*', '*stellate* 세포', '*gelatinous*']),
 ]),
]),
('착색 병소 (25 자료)', [
 (None, [
  ('파랑 · 보라 · 빨강', ['*혈액 · 혈관 병소*', 'Submucosal hemorrhage(petechiae · purpura · ecchymosis · hematoma)', '*Varix* = 노년 · *혀 측방* · *푸른색* · 하지 정맥류와 유사 · 혈전', 'Vascular malformation · hemangioma = *입술, 특히 혀* · *혈관 수 증가*']),
  ('외인성(약물 · 중금속)', ['*Minocycline* = blue gray · *치은*', '*Hydroxychloroquine*(말라리아 치료제) = gray · blue black · *입천장*', '*Imatinib*(글리벡) = *dark brown* · 구개', '중금속(*lead · silver · bismuth*) = *blue gray line @ marginal gingiva*']),
  ('Amalgam ↔ Graphite tattoo', ['Amalgam = *reticulin fibers* · encircling vascular channels · foreign body reaction', 'Graphite(흑연) = 까만 물질 주위 염증세포 · reticulin 착색 *없음*']),
  ('Diffuse 3', ['*Smoker’s melanosis* = *전방부 순측 치은* · free radical', '*Peutz-Jeghers* = *STK11*(종양억제 유전자) · *장 다발성 용종*', '*Addison* = Hypoadrenocorticism · *ACTH & MSH ↑*']),
  ('Localized', ['Post-inflammatory = 염증 부위 인근 · *dendritic melanocyte* · 멜라닌 granule', 'Oral melanotic macule = *granule만 증가*(melanocyte 수 그대로)', 'Nevus = *Nevus cell*(동글동글) · Junctional → Compound → *Intramucosal*', 'Melanoacanthosis = *rapidly increasing size* · *R/O melanoma* · *spinous layer*까지 melanocyte · 스스로 사라짐', 'Blue nevus = 깊은 *spindle*(길쭉길쭉) · 약간 파란색']),
  ('Malignant melanoma', ['*ABCDE*(Color variegation · Diameter *>6mm* · *Evolving*)', 'in situ = *basal layer 국소* · 세포질 *clearing* · 핵 pleomorphism', 'radial = *palate* · 경계 모호 · *상피 아래로 안 내려감*', 'vertical = *결합조직 침습* · *종괴* · *polygonal* 핵', 'benign 같아도 *biopsy*']),
  ('Racial pigmentation', ['*attached gingiva* · 상악 labial · 균일 · 정상']),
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
@page{{size:A4 landscape;margin:5.5mm 6mm 5mm}}
*{{box-sizing:border-box}}
body{{margin:0;font:8.1pt/1.37 -apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif;color:#1f2733;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.wrap{{max-width:1400px;margin:0 auto;padding:12px}}
@media print{{.wrap{{padding:0;max-width:none}}}}
h1{{font-size:11.5pt;margin:0 0 4px;display:flex;align-items:baseline;gap:8px;border-bottom:2px solid #0f2a44;padding-bottom:2px}}
h1 small{{font-weight:500;font-size:7.4pt;color:#64748b}}
h1 small b{{color:#b3261e}}
.cols{{column-count:3;column-gap:13px;column-rule:1px solid #e2e8f0}}
@media screen and (max-width:1000px){{.cols{{column-count:2}}}}
@media screen and (max-width:640px){{.cols{{column-count:1}}body{{font-size:10pt}}}}
section{{margin:0 0 5px;--c:#0f2a44;--t:#eef2f7}}
section:nth-child(8n+1){{--c:#334155;--t:#f1f5f9}}
section:nth-child(8n+2){{--c:#7c2d6b;--t:#faf0f7}}
section:nth-child(8n+3){{--c:#9a3412;--t:#fdf3ec}}
section:nth-child(8n+4){{--c:#0f5f4a;--t:#ecf7f3}}
section:nth-child(8n+5){{--c:#1d4e89;--t:#eef4fb}}
section:nth-child(8n+6){{--c:#5b4a1e;--t:#f8f4e8}}
section:nth-child(8n+7){{--c:#4338ca;--t:#f0f0fd}}
section:nth-child(8n+8){{--c:#3f3f46;--t:#f4f4f5}}
h2{{font-size:9.4pt;margin:0 0 1px;padding:1.5px 6px;background:var(--c);color:#fff;border-radius:3px;break-after:avoid;letter-spacing:.2px}}
h3{{font-size:8pt;margin:3px 0 0;padding:0 5px;color:var(--c);background:var(--t);border-left:3px solid var(--c);break-after:avoid;font-weight:800}}
ul{{margin:0;padding:0;list-style:none}}
li{{padding:1px 0 1.3px 9px;text-indent:-9px;border-bottom:1px solid #eef1f5;break-inside:avoid}}
li:last-child{{border-bottom:0}}
.d{{font-weight:800;color:var(--c)}}
.ar{{color:#94a3b8;font-weight:700}}
.sl{{color:#c3ccd8;margin:0 1px}}
li b{{color:#b3261e;font-weight:700}}
</style></head><body><div class="wrap">
<h1>구강병리 시험 직전 최종 정리 <small>윤혜정 · 오규영 · 질환 → 특징 / 특징 · <b>빨간 글씨</b> = 핵심어</small></h1>
<div class="cols">
{chr(10).join(body)}
</div></div></body></html>'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(doc)
    print(OUT, sum(len(i) for _, g in S for _, i in g), 'items')


if __name__ == '__main__':
    build()
