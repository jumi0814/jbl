#!/usr/bin/env python3
"""26 범위만 남기기(12-17 사용자 — '25 → 26 넘어가며 빠진 파트는 다 없애 줘').
compose.py가 data/를 만든 뒤 부른다(여러 번 돌려도 같음).

빼는 것
- 개념 카드: OLD(26 강의자료에 없는 주제만 다룬 '과거 기출' 카드) — 기출 회독도 함께 빠짐
- 그 카드에만 걸린 기출(OLDJB = 옛 카드 기출 − 26 카드에도 걸린 기출)
- 문제 풀이: OLDJB 기출 · 26 자료 밖 병소 카드(태그 '옛 기출(26 자료 밖)') · 기대는 기출이 모두 OLDJB인 단서·예상
  · 근거 줄이 '26 자료에 없음 · 26에서 빠짐 · 25 전용'인 예상 · 🧭 줄의 '전임 기출(26 자료에 없는 …)'
- 표: 병소 한눈표·감별표의 26 자료 밖 병소 행 / tables.txt의 25 덱 표·'📜 25' 표와 OLDJB 📜 칩(build.py가 review/trim26.json으로)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'data')
OUT = os.path.join(HERE, 'review', 'trim26.json')

OLD = {'OPATH': ['IMM-8', 'IMM-N5', 'SOFT-5', 'BNT-N2', 'BNT-5', 'BNT-N3', 'BNT-6', 'BNT-N4'],
       'HINS': ['HSYS-N3', 'INS-N6', 'MED-N9']}
# 병소 한눈표에서 26 자료 밖(old)으로 표시된 병소 이름 — 표 행을 가를 때
OLDLES = ['Alveolar osteitis', 'Aneurysmal bone cyst', 'BRONJ', 'Cellulitis', 'Central hemangioma', 'Cervicofacial actinomycosis',
          'Cherubism', "Darier's disease", 'Drug-induced gingival hyperplasia', 'Exostoses and Tori', 'Fibrous dysplasia',
          'Focal sclerosing osteomyelitis', 'Hypohidrotic ectodermal dysplasia', "Ludwig's angina", 'Ossifying fibroma',
          'Osteoid osteoma', 'Osteomyelitis of the jaws', 'Pachyonychia congenita', 'Periapical cemento-osseous dysplasia',
          'Peutz-Jeghers syndrome', 'Simple bone cyst', 'Xeroderma pigmentosum']
BASIS = re.compile(r'26 자료에 없음|26에서 빠짐|25 전용')
TXT = [   # 남은 표의 옛 주제 꼬리말(문자 그대로 지움)
    (' · 페니토인·니페디핀·사이클로스포린 → 치은비대 20', ''),
    (" · Darier's disease(옛 기출)도 acantholysis — corps ronds로 가름", ''),
    ("Darier's disease(옛 기출)도 acantholysis — corps ronds로 가름", '—'),
]
LEDE = {   # 옛 카드를 가리키던 강의 첫 줄
    'BNT': ('JB 27문항은 대부분 전임 교수 출제라 본강의 뒤 기출 참고 카드 5장에 병소별로 묶었다.',
            '26 강의자료에 없는 옛 주제(골 융기 · 섬유골성 병소 · 악골 감염 등)의 전임 기출은 뺐다 — 26 9병소와 거기 걸린 기출만.'),
}


def q(u, e):
    return e if ':' in e else u + ':' + e


def run():
    rep = {}
    for sid, olds in OLD.items():
        fp = os.path.join(DATA, sid + '.json')
        L = json.load(open(fp, encoding='utf-8'))
        old, keep = set(), set()
        for l in L:
            for c in l['cards']:
                for e in c.get('exam', []):
                    (old if c['id'] in olds else keep).add(q(l['key'], e[1]))
        prev = json.load(open(OUT, encoding='utf-8')).get(sid, {}) if os.path.exists(OUT) else {}
        oj = (old - keep) | set(prev.get('oldjb', []))   # 두 번째로 돌 때는 카드가 이미 빠져 있음
        nc = 0
        for l in L:
            n0 = len(l['cards'])
            l['cards'] = [c for c in l['cards'] if c['id'] not in olds]
            nc += n0 - len(l['cards'])
            if l['key'] in LEDE and LEDE[l['key']][0] in l.get('lead', ''):
                l['lead'] = l['lead'].replace(*LEDE[l['key']])
        json.dump(L, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

        dp = os.path.join(DATA, sid + '_drill.json')
        D = json.load(open(dp, encoding='utf-8'))
        drop = {}
        items = []
        for i in D['items']:
            u = i['u']
            jbs = {q(u, j) for j in (i.get('jb') or [])}
            why = None
            if i['src'] == '기출' and (i.get('jbid') in oj or i.get('card') in olds):   # 옛 카드에 걸린 연계 사본(본래 강의 쪽 문항은 남음)
                why = '옛 기출'
            elif '옛 기출(26 자료 밖)' in i.get('tags', []):
                why = '26 자료 밖 병소'
            elif jbs and jbs <= oj:
                why = '옛 기출에만 기댐'
            elif BASIS.search(i.get('basis') or ''):
                why = '25 전용 예상'
            if why:
                drop[why] = drop.get(why, 0) + 1
                continue
            if jbs & oj:
                i['jb'] = [j for j in i['jb'] if q(u, j) not in oj]
            if i.get('mix'):
                i['mix'] = [m for m in i['mix'] if not re.match(r'전임 기출\(26 자료에 없는', m)]
            items.append(i)
        D['items'] = items
        rx = re.compile('|'.join(re.escape(n) for n in OLDLES))
        nx = 0
        for t in D.get('xtables', []):
            keepi = [k for k, r in enumerate(t['rows']) if not (r and rx.search(re.sub(r'\*\*', '', r[0])))]
            nx += len(t['rows']) - len(keepi)
            t['rows'] = [t['rows'][k] for k in keepi]
            if t.get('pics'):
                t['pics'] = [t['pics'][k] for k in keepi if k < len(t['pics'])]
        if 'xtables' in D:
            D['xtables'] = [t for t in D['xtables'] if t['rows']]
        txt = json.dumps(D, ensure_ascii=False, indent=1)
        for a, b in TXT:
            txt = txt.replace(json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1])
        open(dp, 'w', encoding='utf-8').write(txt)
        rep[sid] = dict(oldjb=sorted(oj), cards=nc, items=drop, xrows=nx, left=len(items))
        print(f'  26 정리 {sid}: 옛 카드 {nc} · 문항 뺌 {sum(drop.values())} {drop} · 표 행 {nx} → 남은 문항 {len(items)}')
    json.dump(rep, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    run()
