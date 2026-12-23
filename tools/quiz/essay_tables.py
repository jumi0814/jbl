"""build_essay.py 의 한눈 표 — 칸 내용은 JB 답과 정리본에서만."""
def T(head,rows,cap,cls=''):
    return f'<figure class="tb {cls}"><figcaption>{cap}</figcaption><div class="tw"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join((f'<th>{x}</th>' if i==0 else f'<td>{x}</td>') for i,x in enumerate(r))+'</tr>' for r in rows)+'</tbody></table></div></figure>'
O='<b class="o">○</b>'; X='<span class="x">✗</span>'
TABLES={
'calc':T(['상황','리도카인 최대량','상한'],[
  ['건강한 성인 · epinephrine 포함','7 mg/kg','<b>500 mg</b>'],
  ['심혈관계질환 성인 또는 epinephrine 없음','4.4 mg/kg','<b>300 mg</b>'],
  ['소아','4.4 mg/kg','—'],
  ['epinephrine 기준','건강 <b>0.2 mg</b> · 심혈관계질환 <b>0.04 mg</b>','—']],
  '계산 순서 = 체중 × mg/kg → 상한과 비교 → <b>÷ 36 mg</b>(2% 1.8 mL 한 앰플). epinephrine은 1:100,000이면 앰플당 <b>0.018 mg</b>, 1:200,000이면 <b>0.009 mg</b>'),
'sed':T(['','Midazolam','Propofol','Ketamine','Dexmede<wbr>tomidine'],[
  ['진통',X,X,O,O],
  ['가역제','<b>flumazenil</b>',X,X,X],
  ['경구 투여',O,X,X,X],
  ['GABA 수용체',O,O,X,X],
  ['항불안',O,X,X,X],
  ['혈압','감소 가능','저하','<b>증가</b>','저혈압 · <b>서맥</b>'],
  ['떠올릴 단서','선행성 기억상실','우윳빛 · 주사 시 통증','해리성 · 섬망 · 악몽 · 타액 증가','α2 작용제 · non-REM · 호흡억제 거의 없음']],
  '네 가지 약만 가르면 진정수면제 단답은 거의 끝나요. N2O도 진통 효과가 있음'),
'di':T(['유형','뜻','JB에 나온 조합'],[
  ['Additive effect (summation)','1 + 1 = 2','Codeine + Acetaminophen · Diazepam + Zolpidem'],
  ['Synergism','1 + 1 &gt; 2','Penicillin + aminoglycoside'],
  ['Potentiation','0 + 1 &gt; 1','Penicillin + beta lactamase inhibitor'],
  ['Chemical antagonism','서로 직접 결합','Lewisite – dimercaprol · Acetaminophen 과량 – NAC'],
  ['Physiological antagonism','다른 수용체 · 반대 효과','Insulin – glucagon · Histamine – epinephrine'],
  ['Pharmacodynamic antagonism','같은 수용체 경쟁','Scopolamine(항멀미) · Diazepam – flumazenil'],
  ['Pharmacokinetic interaction','흡수·분포·대사·배설이 바뀜','<b>흡수</b> Tetracycline + antacid<br><b>분포</b> Warfarin + chloral hydrate · Verapamil + 항암제<br><b>대사</b> Warfarin + carbamazepine · Lidocaine + propranolol<br><b>배설</b> Penicillin + probenecid · Aspirin + sodium bicarbonate'],
  ['Pharmaceutical interaction','몸에 들어가기 전 섞여서 반응','Penicillin + aminoglycoside · Gentamicin + ampicillin']],
  '이름 문제와 조합 문제를 한 표로. penicillin + aminoglycoside는 <b>효과</b>를 물으면 synergism, <b>섞었을 때</b>를 물으면 pharmaceutical'),
'pick':T(['상황','고를 검사','나온 해'],[
  ['발치 다음날 종창 · 개구 제한','파노라마 + <b>MDCT</b>','24'],
  ['발치 후 혀 불편감 · 하악관은 정상','<b>MDCT</b>','24'],
  ['임플란트 식립 후 감각이상','<b>CBCT</b>','20'],
  ['임플란트 recall check','<b>치근단</b> · 평행촬영법','20 · 18 · 14'],
  ['관절원판 변위 · 하악과두 탈구 양상','<b>MRI</b>','21'],
  ['CT에서 경계 불명확 · 악성 의심','<b>MRI</b>','21'],
  ['치아 병소 I&amp;D 후 · 파노라마 다음','<b>치근단</b>(periapical)','22'],
  ['골 평가(osteolysis)','<b>CBCT</b>','22']],
  '뼈·임플란트 위치 = CBCT · 연조직·골수 = MDCT · 관절원판 = MRI. <b>감각이상은 상황으로</b> — 임플란트 뒤 = CBCT / 발치 뒤 하악관 정상 = MDCT'),
}
