"""강의자료(materials/<과목>/) → work/<SID>/mat/<파일id>/ 쪽별 추출 + 정리본 키별 쪽 이미지 연결.
사용: .venv/bin/python tools/matx.py [SID ...]        (인자 없으면 전 과목)
- t/<쪽>.txt  pymupdf 텍스트층 + PDF 주석(필기) 내용('[주석] …')
- i/<쪽>.jpg  쪽 이미지(폭 1100, 필기 주석 포함해 렌더)
- o/<쪽>.txt  tesseract OCR(kor+eng) — 텍스트층이 150자 미만인 쪽만(스캔·촬영본·이미지 슬라이드)
- pptx: t/<슬라이드>.txt(텍스트·발표자 노트), i/ 없음(그림은 pptx 안의 이미지만 p<슬라이드>_<n>.<ext>로 저장)
- index.json  파일별 쪽수·원본 파일명
- work/<SID>/lec/<폴더> → mat/<파일id>/i 연결(subject.py LECMAP 폴더 이름 = SRC 표) — build4가 이 쪽 이미지를 씀"""
import os, sys, re, json, subprocess, unicodedata
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jblpaths as J
import pymupdf

import quarters as QS   # 11-04 분기 등록표 — 과목 폴더 이름(mat) → SID · 4Q 과목은 materials/4Q/<과목>/(3Q와 같은 과목 이름이 있어도 섞이지 않게)
SUBJ = {v['mat']: k for k, v in QS.SUBJ.items() if v['q'] == '3q'}
MATDIR = {k: os.path.join(v['q'].upper(), v['mat']) for k, v in QS.SUBJ.items()}   # 11-15 materials/<3Q|4Q>/<과목>(tools/folders.py가 정리) — 3Q는 옛 자리 materials/<과목>도 읽음(run)
# 정리본 키의 쪽 이미지 폴더(subject.LECMAP[키][0], OMS1은 끝에 'i'가 붙음) ← 강의자료 파일 앞머리
SRC = {
    'ESTH4': {'CERi': '261106_', 'CER5i': '251107_', 'RBRi': '261113(2)_', 'RBR5i': '251114_', 'CADi': '251121_', 'DIGi': '261127_', 'DIG5i': '251128_', 'RPDi': '261204_', 'RPD5i': '251205_', 'PERi': '261211_', 'PER5i': '251212_', 'SMIi': '251219_', 'LAMi': '261116(3)_', 'MCPi': '261113(1)_'},   # 11-16 JB 단계(R_JB 2절)
    'OPATH': {'BXi': '260904_', 'BX5i': '250905_', 'REQi': '260911_', 'REQ5i': '250912_', 'IMMi': '260918_', 'IMM5i': '250919_', 'OPMDi': '261002_', 'OPMD5i': '250926_', 'MUC1i': '251010_', 'MUC2i': '251017_', 'INFi': '251017,', 'BNTi': '261023_', 'BNT5i': '251024_', 'GCLi': '251107_', 'CYSi': '251114_', 'ODTi': '261113_', 'ODT5i': '251121_', 'PIGi': '251128_', 'CC1i': '251205_', 'CC2i': '251212_', 'CC3i': '251219_', 'INFXi': '261016_', 'SOFTi': '261021_'},   # 11-16 JB 단계(R_JB 2절)
    'RAD': {'HN1i': '261126_', 'HN2i': '261203_', 'PERi': '261001_허민석_치주', 'PER5i': '250904_', 'JUSi': '260903_', 'JUS5i': '250911_', 'IMPi': '260917_', 'IMP5i': '250918_', 'CTMRi': '261119_', 'CTMR5i': '250925_', 'PTLi': '261001_허민석_치아', 'PTL5i': '251016_', 'DSRi': '251023(1)_', 'DLi': '261020_', 'DL5i': '251023(2)_', 'TRLi': '261105_', 'TRL5i': '251106_', 'MIXi': '261112_', 'MIX5i': '251113_', 'TDIi': '251120(1)_', 'GAIi': '261027_', 'GAI5i': '251120(2)_', 'HNAi': '251127(0)_', 'HC1i': '251127(1)_', 'HC2i': '251127(2)_', 'HC3i': '251127(3)_', 'HD1i': '251211(1)_', 'HD2i': '251211(2)_', 'HD3i': '251211(3)_', 'LAWi': '251218_', 'PTOi': '261008_'},   # 11-16 JB 단계(R_JB 2절)
    'PHARM4': {'DSi': '261105_조영단', 'SEDi': '261112_서광석', 'SED5i': '251113_서광석', 'LAi': '261119_김우진', 'LA5i': '251120_김우진', 'DIi': '261203_김우진', 'DI5i': '251127_이윤실', 'HORi': '261126_노상호', 'HOR5i': '251204_노상호', 'PGXi': '261210_백정화', 'PGX5i': '251211_백정화', 'GERi': '261217_백정화', 'GER5i': '251218_백정화'},   # 11-16 JB 단계 — DS5i(25 = 3Q 자료 251023_조영단 · materials/3Q)는 4Q 폴더 밖이라 SRC에 없음(클라우드 링크 ../../PHARM/mat · 인용 0)
    'GERI4': {'SYSi': '261105_', 'PERi': '261112_', 'PER5i': '251113_', 'BIOi': '261119_', 'BIO5i': '251120_', 'DENi': '261203_', 'PROi': '261126_', 'PRO5i': '251204_', 'OMFi': '251211_', 'OSCi': '261217_', 'OSC5i': '251218_', 'HARDi': '261210_', 'HARD5i': '250904_'},   # 11-16 JB 단계(R_JB 2절) · 12-10 HARDi = 유연지 250904(3Q 자료 — 26 4Q로 옮겨 옴 · 맥에서 materials/4Q/노인치과학/에도 둘 것)
    'HINS': {'HSYSi': '260902_', 'HSYS5i': '250903_', 'INSi': '260909_', 'INS5i': '250910_', 'MEDi': '260916_', 'MED5i': '250917_', 'BLAWi': '260930_', 'BLAW5i': '250924_', 'NHIi': '261014_', 'BEMi': '260923_', 'BEM5i': '251022_', 'INFi': '261007_pf.한동헌_감염병', 'INF5i': '251105_한동헌_감염병', 'HOSi': '261104_', 'HOS5i': '251105_한동헌_호스피스', 'AIDSi': '261007_pf.한동헌_후천성', 'AIDS5i': '251105_한동헌_후천성', 'QUAi': '261007_pf.한동헌_검역법', 'QUA5i': '(미수업)241002_', 'PRACi': '261216_', 'PRAC5i': '251217_'},   # 11-16 JB 단계(R_JB 2절)
    'ANAT4': {'LLi': '치의학도를 위한 사람해부학', 'ULi': '치의학도를 위한 사람해부학', 'SPLi': '치의학도를 위한 사람해부학', 'HNi': '머리 및 목 해부학'},   # 11-16 교과서 — 같은 책을 세 폴더가 씀(참고 강의 꼴)
    'IMPL4': {'AUGi': '261103_', 'COMPi': '261110_', 'COMP5i': '251111_', 'EDENi': '261117_', 'EDEN5i': '251118_', 'SOFTi': '261124_', 'SOFT5i': '251125_', 'PERIi': '261208_', 'PERI5i': '251202_', 'PROGi': '261201_', 'PROG5i': '251209_', 'SURGi': '261215_', 'SURG5i': '251216_'},   # 11-16 JB 단계(R_JB 2절)
    'CONS4': {'IRRi': '261103_', 'SFAi': '261110_', 'SFA5i': '251111_', 'SFBi': '261117_', 'SFB5i': '251118_', 'EMSi': '251104_', 'TEMSi': '261124_', 'TEMS5i': '251125_', 'REPi': '261201_', 'REP5i': '251202_', 'VPTi': '261208_', 'VPT5i': '251209_', 'IMPi': '251216_'},   # 11-16 JB 단계(R_JB 2절)
    'OMS2': {'OSAi': '261116_', 'OSA5i': '251103_', 'AESi': '261109_', 'RHNi': '261111_', 'MMAi': '251110_', 'POPAi': '251117_', 'SOFTi': '261123_', 'SOFT5i': '251124_', 'BONEi': '261130_', 'BONE5i': '251201_', 'TEi': '261207_', 'TE5i': '251208_'},   # 11-16 JB 단계(R_JB 2절)
    'OMS1': {'L08i': '260831_', 'L09i': '260907_', 'L10i': '260914_', 'L03i': '0922_', 'L04i': '0929_', 'L05i': '1013_', 'L06i': '1020(1)_', 'L07i': '1020(2)_', 'L11i': '260916_', 'L12i': '260928_', 'L13i': '261012_'},
    'CONS': {'C01c': '250902_', 'C09i': '260908_', 'C02i': '250909(1)_', 'C03i': '250909(2)_', 'C04i': '250923_', 'C05i': '250930_', 'C06i': '251014_', 'C07i': '251021_', 'C08i': '260901_', 'C10i': '260922_', 'C11i': '260929_', 'C12i': '261002_', 'C13i': '261013_'},
    'IMPL': {'I01i': '260901_', 'I02i': '250909_', 'I03i': '260915_', 'I04i': '250916_명훈_ONJ', 'I05i': '250923_', 'I06i': '260908_', 'I07i': '250930_', 'I08i': '251014_', 'I09i': '251021_', 'I10i': '250902_', 'I11i': '260922_', 'I12i': '260929_', 'I13i': '261006_', 'I14i': '261013_'},
    'ANAT': {'A01i': '260902_', 'A02i': '260909_', 'A03i': '250915_', 'A04i': '260916_', 'A05i': '250917_', 'A06i': '250924_', 'A07i': '251001_', 'A08i': '251022_', 'A09i': '251027_', 'A10i': '250903_', 'A11i': '260923_', 'A12i': '260930_', 'A13i': '261007_', 'A14i': '261014_'},
    'GERI': {'G01i': '250904_', 'G02i': '250911_', 'G03i': '260903_', 'G04i': '250925_', 'G05i': '251002_', 'G06i': '260917_', 'G07i': '251016_', 'G08i': '251023_', 'G09i': '261001_', 'G10i': '261008_', 'G11i': '261020_', 'G12i': '260910_', 'G13i': '261022_'},
    'PHARM': {'P01i': '260903_', 'P02i': '250904_', 'P03i': '260910_', 'P04i': '250911_', 'P05i': '260917_', 'P06i': '250925_', 'P07i': '251002_', 'P08i': '251016_', 'P09i': '251023_', 'P10i': '250918_', 'P11i': '261001_', 'P12i': '261008_', 'P13i': '261020_', 'P14i': '261022_'},
    # ESTH: 강의 주제마다 가장 최신 연도(26 → 없으면 25). E08i~E10i는 26 강의의 25년도 판(보조 키 — 25 필기·그림)
    'ESTH': {'E01i': '260911_이창하_Introduction', 'E02i': '260911_이창하_Fundamentals', 'E03i': '260918_', 'E04i': '250926_', 'E05i': '251010_',
             'E06i': '251017_', 'E07i': '251024_', 'E08i': '250905_', 'E09i': '250912_', 'E10i': '250919_', 'E11i': '261002_', 'E12i': '261016_', 'E13i': 'TXT_치과보존학', 'E14i': '261023_이창하_심미', 'E15i': '261023_이창하_Direct'}   # E13i = 10-17 대화 첨부 교과서(맥 materials/에 'TXT_치과보존학_6장_심미수복의개요.pdf'로 두면 추출),
}
nfc = lambda s: unicodedata.normalize('NFC', s)
def fid(fn): return re.sub(r'[^0-9A-Za-z가-힣()_.-]+', '_', nfc(os.path.splitext(fn)[0]))[:80]

def page_job(a):
    src, out, i, need_ocr = a
    doc = pymupdf.open(src); pg = doc[i - 1]
    t = pg.get_text()
    notes = []
    for an in (pg.annots() or []):
        c = (an.info.get('content') or '').strip()
        if c: notes.append('[주석] ' + c.replace('\n', ' '))
    open(f'{out}/t/{i}.txt', 'w', encoding='utf-8').write(t + ('\n' + '\n'.join(notes) if notes else ''))
    if not os.path.exists(f'{out}/i/{i}.jpg'):
        z = 1100 / pg.rect.width
        pg.get_pixmap(matrix=pymupdf.Matrix(z, z), annots=True).pil_save(f'{out}/i/{i}.jpg', quality=82)
    if need_ocr and not os.path.exists(f'{out}/o/{i}.txt'):
        z = min(2200 / pg.rect.width, 4.0); tmp = f'{out}/o/_{i}.png'
        pg.get_pixmap(matrix=pymupdf.Matrix(z, z), annots=True).save(tmp)
        r = subprocess.run(['tesseract', tmp, 'stdout', '-l', 'kor+eng', '--psm', '3'], capture_output=True)
        open(f'{out}/o/{i}.txt', 'w', encoding='utf-8').write(r.stdout.decode('utf-8', 'replace')); os.remove(tmp)
    return i

BIG = os.environ.get('JBL_MATX_BIG', '')   # 12-05 한 쪽에 슬라이드 여러 장인 핸드아웃(HINS 송영하 — 폭 1100에선 조문 글자 5px): 이름에 이 글자가 든 PDF는 쪽 그림을 큰 폭으로도 뽑음 → mat/<파일id>__w<폭>/i (index.json 밖 · push_materials가 새 폴더로 올림)
BIGW = int(os.environ.get('JBL_MATX_W', '2200'))
def big_job(a):
    src, out, i = a
    if not os.path.exists(f'{out}/i/{i}.jpg'):
        pg = pymupdf.open(src)[i - 1]; z = BIGW / pg.rect.width
        pg.get_pixmap(matrix=pymupdf.Matrix(z, z), annots=True).pil_save(f'{out}/i/{i}.jpg', quality=80)
    return i

def pptx_job(src, out):
    from pptx import Presentation
    pr = Presentation(src); n = 0
    for i, sl in enumerate(pr.slides, 1):
        n = i; lines, k = [], 0
        for sh in sl.shapes:
            if sh.has_text_frame:
                for para in sh.text_frame.paragraphs:
                    t = ''.join(r.text for r in para.runs).strip()
                    if t: lines.append(('  ' * para.level) + t)
            if getattr(sh, 'has_table', False) and sh.has_table:
                for row in sh.table.rows: lines.append(' | '.join(c.text.strip() for c in row.cells))
            if sh.shape_type == 13:
                k += 1; im = sh.image; open(f'{out}/i/p{i}_{k}.{im.ext}', 'wb').write(im.blob)
        if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip():
            lines.append('[발표자 노트] ' + sl.notes_slide.notes_text_frame.text.strip())
        open(f'{out}/t/{i}.txt', 'w', encoding='utf-8').write('\n'.join(lines))
    return n

def run(sid, pool):
    d = None
    for sub in [MATDIR[sid]] + ([QS.SUBJ[sid]['mat']] if QS.SUBJ[sid]['q'] == '3q' else []):   # 3Q = materials/3Q/<과목> → 옛 materials/<과목>
        d = os.path.join(J.ROOT, 'materials')   # 맥 한글 파일명(NFD) — 마디마다 NFC로 견줌
        for part in sub.split(os.sep):
            hit = next((x for x in os.listdir(d) if nfc(x) == nfc(part)), None) if os.path.isdir(d) else None
            d = os.path.join(d, hit) if hit else None
            if not d: break
        if d and os.path.isdir(d): break
    if not d or not os.path.isdir(d): return
    if not any(x.lower().endswith(('.pdf', '.pptx')) for x in os.listdir(d)): return   # 11-15 빈 과목 폴더(folders.py가 미리 만든 자리) — 건너뜀
    idx = {}; mat = J.work(sid, 'mat'); os.makedirs(mat, exist_ok=True)
    for fn in sorted(os.listdir(d)):
        low = fn.lower(); src = os.path.join(d, fn)
        if not (low.endswith('.pdf') or low.endswith('.pptx')): continue
        out = os.path.join(mat, fid(fn))
        for s in ('t', 'i', 'o'): os.makedirs(f'{out}/{s}', exist_ok=True)
        if low.endswith('.pptx'):
            n = pptx_job(src, out); idx[fid(fn)] = {'file': nfc(fn), 'pages': n, 'kind': 'pptx'}; continue
        doc = pymupdf.open(src); n = len(doc)
        try:   # 12-09 같은 이름으로 고쳐 넣은 PDF(필기·쪽이 바뀜) — 원본이 이미 뽑은 쪽 그림보다 새것이면 그림·OCR을 지우고 다시 뽑음(전엔 글층만 새로 쓰고 그림은 옛것 그대로)
            old = sorted(x for x in os.listdir(f'{out}/i') if x.endswith('.jpg'))
            if old and os.path.getmtime(src) > max(os.path.getmtime(f'{out}/i/{x}') for x in old) + 1:
                for s_ in ('i', 'o', 't'):
                    for x in os.listdir(f'{out}/{s_}'): os.remove(f'{out}/{s_}/{x}')
                print(f'  {sid} 고친 파일 — 다시 뽑음: {nfc(fn)}', flush=True)
        except Exception as e_: print(f'  (고친 파일 확인 건너뜀: {e_})', flush=True)
        jobs = [(src, out, i, len(doc[i - 1].get_text().strip()) < 150) for i in range(1, n + 1)]
        pool.map(page_job, jobs, chunksize=2)
        idx[fid(fn)] = {'file': nfc(fn), 'pages': n, 'kind': 'pdf', 'ocr': sum(1 for j in jobs if j[3])}
        print(f'  {sid} {n:4}쪽 OCR {idx[fid(fn)]["ocr"]:3}  {nfc(fn)}', flush=True)
        if BIG and re.search(BIG, nfc(fn)):
            out2 = f'{out}__w{BIGW}'
            for s_ in ('t', 'i'): os.makedirs(f'{out2}/{s_}', exist_ok=True)
            open(f'{out2}/t/README.txt', 'w', encoding='utf-8').write(f'{nfc(fn)} 쪽 그림 폭 {BIGW}(글·OCR은 {fid(fn)}/ 그대로)\n')
            pool.map(big_job, [(src, out2, i) for i in range(1, n + 1)], chunksize=2)
            print(f'  {sid} {n:4}쪽 큰 그림(폭 {BIGW})  {nfc(fn)}', flush=True)
    json.dump(idx, open(os.path.join(mat, 'index.json'), 'w'), ensure_ascii=False, indent=1)
    # 정리본 키 폴더 연결
    lec = J.work(sid, 'lec'); os.makedirs(lec, exist_ok=True)
    for folder, pre in SRC.get(sid, {}).items():
        hit = [k for k, v in idx.items() if v['file'].startswith(pre)]
        if len(hit) != 1: print(f'  ✗ {sid} {folder}: {pre} → {hit}'); continue
        link = os.path.join(lec, folder)
        if os.path.islink(link) or os.path.exists(link):
            if os.path.islink(link): os.remove(link)
            else: continue
        os.symlink(os.path.join('..', 'mat', hit[0], 'i'), link)

if __name__ == '__main__':
    want = [a.upper() for a in sys.argv[1:]] or list(SRC)
    with Pool(7) as pool:
        for sid in want: run(sid, pool)
    print('DONE')
