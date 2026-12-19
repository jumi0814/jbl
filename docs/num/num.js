/* JBL 내 넘버링 (10-10 · 처음 이름 '넘버링 따기') — 허브(index.html)가 '#/_num' 화면을 열 때만 불러오는 모듈. 홈·과목 화면의 첫 로딩에는 들어가지 않는다.
   화면: Word 문서처럼 한 과목의 문제가 모두 펼쳐진 채 위에서 아래로 — 문제 머리(번호·출처·연도) → 문제 → 왼쪽 답안 | 오른쪽 넘버링 스토리.
   저장: 허브와 같은 localStorage 이름 공간(jblhub.v1.) — 문제마다 한 키 'num.i.<과목>.<id>'(고친 문제만 다시 씀) · 과목 정보 'num.x.<과목>' · 보기 설정 'num.cfg' · 내가 만든 과목 'num.subj'
     (10-15 저장 2단: num.i.*·num.r.*는 이 브라우저가 차면 허브가 기기 저장소(IndexedDB 'jblhub-xs')로 옮김 — 키·값 글은 그대로, 읽기·쓰기는 sGet·sSet·sDel·sKeys(허브 H.st))
     → 허브 백업 파일·자동 백업(dumpAll)에 그대로 들어가고, 백업 합치기(mergeData)는 문제마다 더 최근 것(u)이 이김.
   원본 보존: JB 기출·예상문제·Word 기본 자료(docs/num/seed.*.js)는 읽기만 — 고친 글은 작업본으로만 저장, '원본으로'로 언제든 되돌림. 목록에서 빼도 원본은 그대로.
   빠르게: 읽을 때는 가벼운 HTML만(content-visibility로 화면 밖 문제는 그리지 않음) · 편집기는 누른 칸 하나만 · 저장은 입력이 멈춘 뒤(0.7초) 그 문제만 · 검색은 0.2초 기다렸다가 숨김만 바꿈. */
(function () {
'use strict';
let H = null;   /* 허브가 넘겨 줌: LS·NS·LSQ·toast·PACKS·SUBJECTS·sjColor·openDoc·histSet·base·plStat */
const $ = (s, e) => (e || document).querySelector(s), $$ = (s, e) => [...(e || document).querySelectorAll(s)];
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const now = () => Date.now();
const TYPES = { num: '넘버링형', essay: '서술형', blank: '빈칸형', mc: '객관식', tf: 'T/F' };   /* 12-10 사용자 '단답형만 이라는 분류는 아예 없애고 다 서술형/넘버링에 편입' — 'short' 없음(옛 판정·옛 설정의 'short'는 qType이 넘버링형·서술형으로 · 저장된 거르기 값은 tyCfg로 무시) */
const tyCfg = v => v === 'ess' || TYPES[v] ? v : '';   /* 저장된 거르기에 남은 옛 값('short')은 무시 */
const FMTM = { es: 'essay', nu: 'num', bl: 'blank', mc: 'mc', tf: 'tf' };   /* 12-10 옛 팩의 'sh'는 없음 → qType(넘버링형/서술형) */   /* 10-26 JB·예상 카드의 data-fmt(허브 유형 줄과 같은 분류 trend.fmt_of) → 불러오기 유형 — 같은 문제가 두 곳에서 다른 유형으로 보이지 않게 */
const STN = ['미작성', '작성 중', '완성'];
const KIND = { seed: 'Word 자료', jb: 'JB 기출', pred: '예상문제', user: '직접 추가', word: 'Word 가져옴' };
const S = { root: null, app: 'make', sj: '', cfg: null, items: [], by: new Map(), lecs: [], seed: null, ed: null, q: '', sel: new Set(), selMode: false, tok: 0, saveSt: '', idxLoaded: null };

/* ---------- 글 ---------- */
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', nbsp: ' ', '#39': "'" };
const plain = h => String(h || '').replace(/<br\s*\/?>/gi, '\n').replace(/<\/(p|div|li|tr)>/gi, '\n').replace(/<\/t[dh]>/gi, ' ').replace(/<[^>]+>/g, '').replace(/&(#?\w+);/g, (m, k) => ENT[k] != null ? ENT[k] : k[0] === '#' ? String.fromCharCode(k[1] === 'x' ? parseInt(k.slice(2), 16) : +k.slice(1)) : m);
const norm = s => String(s || '').replace(/[\s ]+/g, '').replace(/[(){}\[\].,·:;!?~\-–—'"“”‘’/<>*]/g, '').toLowerCase();
const YTAG = /^\s*(?:(?:20)?\d{2}\s*(?:년도?)?\s*(?:탈|짤|매칭|객관식|객|빈칸|서술|기출|출제\s*예고|탈\s*대비|수업\s*강조|강조)?\s*[’']?\s*\??|(?:20)?\d{2}\s*[’']?\s*[-~]\s*(?:20)?\d{2}\s*[’']?|\d{1,2}\s*점|출제\s*[년연]도\s*\S*|과거\s*\S*|옛날\s*\S*|탈|짤|탈\s*대비\??|매칭|NEW|new|짤\s*변형)\s*$/;   /* 12-10 B-7 '(25-21,19)'·'(5점)'·'(출제년도 미상)'도 꼬리표(실제 자료 — 같은 문제가 이 괄호 하나로 '비슷함'이 되던 것) */
const qKey = h => norm(plain(h).replace(/^[\s★☆]*(?:\d{1,2}(?:-\d)?\s*[.)]\s*)?[\s★☆]*/, '').replace(/\(([^()]{0,60})\)/g, (m, x) => x.split(/[,，]/).every(t => YTAG.test(t)) ? '' : m));   /* 번호와 '(24,22)·(25탈)·(과거)'처럼 연도·꼬리표만 있는 괄호만 빼고 비교 — '(10 mm)'·'(전방 탈구)'는 남김 · 12-10 앞머리 ★도 뺌('★ 1. …') */
const keyOK = k => k && k.length >= 8 && !/미복원|복원불충분|복원부실/.test(k);   /* 너무 짧거나 '미복원' 같은 자리표는 글로 같다고 보지 않음 */
const isEmpty = h => !/<img\b/i.test(h || '') && !plain(h).replace(/\s/g, '');
function bigrams(s) { const m = new Map(); for (let i = 0; i < s.length - 1; i++) { const g = s.substr(i, 2); m.set(g, (m.get(g) || 0) + 1); } return m; }
function dice(a, b) { if (a === b) return 1; if (a.length < 2 || b.length < 2) return 0; const A = bigrams(a); let n = 0; for (let i = 0; i < b.length - 1; i++) { const g = b.substr(i, 2), c = A.get(g); if (c) { n++; A.set(g, c - 1); } } return 2 * n / (a.length + b.length - 2); }
function cover(a, b) { if (a.length < 2 || b.length < 2) return 0; const [s, l] = a.length <= b.length ? [a, b] : [b, a], L = bigrams(l); let n = 0; for (let i = 0; i < s.length - 1; i++) { const g = s.substr(i, 2), c = L.get(g); if (c) { n++; L.set(g, c - 1); } } return n / (s.length - 1); }   /* 12-10 짧은 쪽 글이 긴 쪽에 얼마나 들어 있나(답 하나가 다른 답의 요약일 때도 높음) */
const yrsTxt = y => (y || []).slice().sort((a, b) => b - a).join(' · ');
const parseYrs = s => [...new Set((String(s || '').match(/\d{2,4}/g) || []).map(x => +x < 100 ? 2000 + +x : +x).filter(y => y >= 2005 && y <= 2035))].sort((a, b) => b - a);
const stOf = it => it.done ? 2 : isEmpty(it.st) ? 0 : 1;
/* 문제 유형 — 기존 자료에 유형 정보가 없어(예상문제 v/n은 짤 변형·미출제) 문제 글과 답 모양으로 판정. 불러오기에서는 '전체 보기'로 직접 고를 수 있음 */
function qType(q, a) {
  const Q = plain(q).trim(), A = plain(a).trim(), L = Q.split('\n'), head = L[0] || '', rest = L.slice(1).join('\n');
  const opts = (rest.match(/^\s*(?:\(?\d{1,2}\)|\d{1,2}\s*[.)]|[①-⑳]|[ㄱ-ㅎ]\s*[-.)]|[a-e]\s*[.)])\s*\S/gm) || []).length;   /* 둘째 줄부터의 보기 */
  const write = /서술|설명\s*(?:하|해)|기술하|논하|쓰시오|쓰고|적으시오|그리시오|그려|도해|모식도|나열하|열거하|넘버링/.test(Q), cnt = /\d+\s*가지|몇\s*가지/.test(Q);   /* 10-10 점검: '서술형'·'설명하고'·모식도·넘버링도 서술 · 'n가지'는 객관식·빈칸 표시가 있어도 넘버링 */
  if (/고르시오|고르면|고르고|고르세요|골라|옳은\s*것|옳지\s*않은|틀린\s*것|맞는\s*것|T\s*\/\s*F|O\s*\/\s*X|참\s*\/\s*거짓|선지|객관식|\[객\]/.test(Q) && !write && !cnt) return 'mc';
  if (/빈칸|채우시오|채워\s*넣|완성하시오|\(\s{0,3}\)|_{3,}/.test(Q) && !write && !cnt) return 'blank';   /* 보기 줄보다 먼저 — '다음 빈칸을 채우시오 1.…8.' */
  if (opts >= 3 && !write && (/\?\s*(?:\(|\[|$)|다음\s*중|것은|것을|적합한|해당하는/.test(head) || A.replace(/\s/g, '').length < 80)) return 'mc';
  const n = Math.max((A.match(/^\s*(?:\d{1,2}\s*[.)]|[①-⑳]|\(\d{1,2}\)|[a-zA-Z]\s*[.)]|[-•▪◦➢*]|[가-하]\s*[.)])\s*\S/gm) || []).length, (A.match(/(?:^|[\s,;])(?:\d{1,2}\s*[.)]|[①-⑳])\s*\S/g) || []).length);   /* 한 줄에 '1. … 2. …'로 이어 쓴 답도 셈 */
  if (/\d+\s*가지|몇\s*가지|나열|열거|모두\s*(?:쓰|적|기술)|종류|분류|단계|순서|요소|조건|원인|증상|소견|합병증|적응증|금기|부작용|주의\s*사항|특징|방법|목표|이유|목적|고려\s*사항|변화/.test(Q) && n >= 2 || n >= 3) return 'num';
  if (write || /비교|이유|목적|기전|차이|정의|의의|어떻게|왜/.test(Q) || A.replace(/\s/g, '').length >= 150) return 'essay';
  return n >= 2 || /\d+\s*가지|두\s*가지|[2-9]\s*개/.test(Q) ? 'num' : 'essay';   /* 12-10 옛 '단답형' → 답이 2항목 이상 나열이거나 n가지를 물으면 넘버링형, 아니면 서술형 */
}
const essayish = t => t === 'num' || t === 'essay';

/* ---------- 붙여넣기·저장 전 정리(허용: 문단·줄바꿈·굵게·기울임·밑줄·위아래 첨자·글자색·형광펜·목록·표·그림 / 취소선은 글자만) ---------- */
const OKT = new Set(['P', 'BR', 'B', 'I', 'U', 'SUP', 'SUB', 'SPAN', 'TABLE', 'TBODY', 'THEAD', 'TR', 'TD', 'TH', 'UL', 'OL', 'LI', 'IMG']);
const REN = { STRONG: 'B', EM: 'I', DIV: 'P', H1: 'P', H2: 'P', H3: 'P', H4: 'P', H5: 'P', H6: 'P', BLOCKQUOTE: 'P', INS: 'U', TFOOT: 'TBODY', CAPTION: 'P', DT: 'P', DD: 'P', PRE: 'P', SECTION: 'P', ARTICLE: 'P', HEADER: 'P', FOOTER: 'P' };
const DROP = new Set(['SCRIPT', 'STYLE', 'INPUT', 'SELECT', 'TEXTAREA', 'IFRAME', 'OBJECT', 'EMBED', 'SVG', 'CANVAS', 'VIDEO', 'AUDIO', 'LINK', 'META', 'TITLE', 'HEAD', 'NOSCRIPT', 'TEMPLATE', 'COLGROUP', 'COL']);
const HLN = { yellow: '#FFFF00', green: '#00FF00', cyan: '#00FFFF', magenta: '#FF00FF', blue: '#0000FF', red: '#FF0000', darkblue: '#000080', darkcyan: '#008080', darkgreen: '#008000', darkmagenta: '#800080', darkred: '#800000', darkyellow: '#808000', darkgray: '#706C65', lightgray: '#CCC8C1', black: '#000000', white: '#FFFFFF' };
function hexc(v) {
  v = String(v || '').trim().toLowerCase(); if (!v || v === 'transparent' || v === 'inherit' || v === 'initial' || v === 'auto' || v === 'windowtext' || v === 'none') return '';
  let m = /^#([0-9a-f]{3})$/.exec(v); if (m) return '#' + m[1].split('').map(c => c + c).join('').toUpperCase();
  m = /^#([0-9a-f]{6})$/.exec(v); if (m) return '#' + m[1].toUpperCase();
  m = /^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)$/.exec(v); if (m) { if (m[4] != null && +m[4] < 0.1) return ''; return '#' + [m[1], m[2], m[3]].map(x => (+x).toString(16).padStart(2, '0')).join('').toUpperCase(); }
  if (HLN[v]) return HLN[v];
  return /^[a-z]+$/.test(v) && v.length < 20 ? v : '';
}
/* 11-11 W3 그림 파일 방식(4Q 팩 imgf) — 허브 화면에서 복사해 붙여 넣은 강의 쪽·JB 원본 쪽 그림(src = …/packs/img/<SID>/<키>.<h8>.webp|jpg)은 버리지 않고 자리표 data-lecimg="SID|키"로
   (이 허브의 그 과목 팩 그림 목록에 있는 것만 · 그림 글자를 저장하지 않음 — 화면·인쇄·Word는 허브가 주는 그림 주소로 · JB 원본 쪽 키 = 'jb<판>-<쪽>') */
const IMGFILE = /(?:^|\/)packs\/img\/([A-Za-z0-9]+)\/([A-Za-z0-9]+-\d{1,4})\.[0-9a-f]{6,32}\.(?:webp|jpe?g|png)$/;
function lecOfUrl(src) {
  try {
    const u = new URL(src, location.href), here = new URL('packs/img/', new URL(H.base || '', location.href)); if (u.origin !== here.origin || u.pathname.indexOf(here.pathname) !== 0) return '';
    const m = IMGFILE.exec(u.pathname), f = m && H.PACKS && H.PACKS[m[1]] && H.PACKS[m[1]].imgf; if (!f) return '';
    return (f.lec && f.lec[m[2]]) || (/^jb./.test(m[2]) && f.jb && f.jb[m[2].slice(2)]) ? m[1] + '|' + m[2] : '';
  } catch (e) { return ''; }
}
function sanitize(html, opt) {
  opt = opt || {};
  const t = document.createElement('template'); t.innerHTML = String(html || '');
  const walk = (el) => {
    for (let c = el.firstChild; c;) {
      const nx = c.nextSibling;
      if (c.nodeType === 8) { c.remove(); c = nx; continue; }
      if (c.nodeType === 3) { if (opt.paste) c.data = c.data.replace(/[\r\n\t ]*\n[\r\n\t ]*/g, ' '); c = nx; continue; }
      if (c.nodeType !== 1) { c.remove(); c = nx; continue; }
      let tg = c.tagName.toUpperCase();
      if (DROP.has(tg)) { c.remove(); c = nx; continue; }
      if (tg === 'IMG') {
        const src = c.getAttribute('src') || '', ni = c.getAttribute('data-nimg'), jf = c.getAttribute('data-jbfig'), jfOK = jf && JBFIG.test(jf), gm = c.getAttribute('data-gbm'); let li = c.getAttribute('data-lecimg'), liOK = li && LECIMG.test(li);
        if (!liOK && !jfOK && !(ni && /^[\w.-]+$/.test(ni)) && src) { const lf = lecOfUrl(src); if (lf) { li = lf; liOK = true; } }   /* 11-11 W3 허브에서 복사해 붙여 넣은 그림 파일(packs/img 주소) → 자리표 */
        if (!(ni && /^[\w.-]+$/.test(ni)) && !jfOK && !liOK && !/^data:image\/(png|jpe?g|gif|webp);base64,/i.test(src)) { if (opt.paste && src) S.pasteLost = (S.pasteLost || 0) + 1; c.remove(); c = nx; continue; }
        const w = +c.getAttribute('width') || 0, h = +c.getAttribute('height') || 0;
        for (const a of [...c.attributes]) c.removeAttribute(a.name);
        if (jfOK) c.setAttribute('data-jbfig', jf); else if (liOK) { c.setAttribute('data-lecimg', li); if (gm && GBM.test(gm)) c.setAttribute('data-gbm', gm); } else if (ni && /^[\w.-]+$/.test(ni)) c.setAttribute('data-nimg', ni); else c.setAttribute('src', src);   /* JB 그림 = 팩 카드를 가리키는 자리표만 저장(그림 글자를 이 기기 저장 공간에 넣지 않음) · S3 강의 쪽 그림(예상 f=)·그림빵(가림 상자 data-gbm) = 강의 이미지 청크 자리표 */
        if (w) c.setAttribute('width', String(Math.round(w))); if (h) c.setAttribute('height', String(Math.round(h))); c.setAttribute('alt', '');
        c = nx; continue;
      }
      if (tg === 'UL' && /\bkflow\b/.test(c.className || '')) {   /* 10-22 JBL에서 ' · '로 한 줄에 이어 보이던 목록(kflow) → 한 문단(글머리 기호가 갑자기 붙지 않게) */
        const p = document.createElement('p'); [...c.children].forEach((li, i) => { if (i) p.appendChild(document.createTextNode(' · ')); while (li.firstChild) p.appendChild(li.firstChild); }); walk(p); c.replaceWith(p); c = nx; continue;
      }
      if ((tg === 'OL' || tg === 'UL') && /\bcirc\b/.test(c.className || '')) {   /* 예상문제 답의 ①②③ 목록(번호가 글자에 이미 있음) → 문단 */
        const f = document.createDocumentFragment(); for (const li of [...c.children]) { const p = document.createElement('p'); while (li.firstChild) p.appendChild(li.firstChild); walk(p); f.appendChild(p); }   /* 칸 안도 정리(인용 단추·꾸밈 span이 남지 않게) */
        c.replaceWith(f); c = nx; continue;
      }
      if (/:/.test(c.tagName) || tg === 'FONT' && false) { walk(c); c.replaceWith(...c.childNodes); c = nx; continue; }   /* o:p·v:shape 등 Word 이름표 */
      if (REN[tg]) { const n = document.createElement(REN[tg]); for (const a of [...c.attributes]) if (a.name === 'style') n.setAttribute('style', a.value); while (c.firstChild) n.appendChild(c.firstChild); c.replaceWith(n); c = n; tg = REN[tg]; }
      walk(c);
      /* 모양(style) → 굵게·기울임·밑줄·글자색·형광펜만 */
      const st = c.getAttribute('style') || '', sv = {};
      st.split(';').forEach(d => { const i = d.indexOf(':'); if (i > 0) sv[d.slice(0, i).trim().toLowerCase()] = d.slice(i + 1).trim(); });
      const col = hexc(sv['color']), bg = hexc(sv['mso-highlight'] || sv['background-color'] || (sv['background'] && !/url\(/i.test(sv['background']) ? sv['background'].split(/\s+/)[0] : ''));
      const fw = sv['font-weight'] || '', bold = /bold|[6-9]00/.test(fw), ital = /italic/.test(sv['font-style'] || ''), und = /underline/.test(sv['text-decoration'] || sv['text-decoration-line'] || ''), al = /^(center|right)$/.test(sv['text-align'] || '') ? sv['text-align'] : '';
      if (tg === 'S' || tg === 'STRIKE' || tg === 'DEL') { c.replaceWith(...c.childNodes); c = nx; continue; }
      if (tg === 'FONT') { const fc = hexc(c.getAttribute('color')); const sp = document.createElement('span'); if (fc) sp.style.color = fc; while (c.firstChild) sp.appendChild(c.firstChild); c.replaceWith(sp); c = sp; tg = 'SPAN'; }
      if (!OKT.has(tg)) { c.replaceWith(...c.childNodes); c = nx; continue; }
      const keep = {};
      if (tg === 'TD' || tg === 'TH') { const cs = +c.getAttribute('colspan') || 0, rs = +c.getAttribute('rowspan') || 0; if (cs > 1) keep.colspan = String(cs); if (rs > 1) keep.rowspan = String(rs); }
      for (const a of [...c.attributes]) c.removeAttribute(a.name);
      for (const k in keep) c.setAttribute(k, keep[k]);
      let css = '';
      if (tg === 'SPAN' || tg === 'TD' || tg === 'TH' || tg === 'P' || tg === 'LI' || tg === 'B' || tg === 'U' || tg === 'I') { if (col && col !== '#000000') css += 'color:' + col + ';'; if (bg && bg !== '#FFFFFF') css += 'background-color:' + bg + ';'; }
      if ((tg === 'P' || tg === 'TD' || tg === 'TH') && al) css += 'text-align:' + al + ';';
      { const pl = /^(\d+(?:\.\d+)?)em$/.exec(sv['padding-left'] || ''); if ((tg === 'P' || tg === 'LI') && pl && +pl[1] <= 12) css += 'padding-left:' + pl[1] + 'em;'; }   /* Word 목록 들여쓰기 */
      if (css) c.setAttribute('style', css);
      let host = c;
      if (bold && tg !== 'B' && !(tg === 'TH')) { const b = document.createElement('b'); while (host.firstChild) b.appendChild(host.firstChild); host.appendChild(b); }
      if (ital && tg !== 'I') { const b = document.createElement('i'); while (host.firstChild) b.appendChild(host.firstChild); host.appendChild(b); }
      if (und && tg !== 'U') { const b = document.createElement('u'); while (host.firstChild) b.appendChild(host.firstChild); host.appendChild(b); }
      if (tg === 'SPAN' && !c.getAttribute('style')) { c.replaceWith(...c.childNodes); }
      c = nx;
    }
  };
  walk(t.content);
  /* 표 밖 맨글자 덩어리는 문단으로 묶음 */
  const d = document.createElement('div'); d.appendChild(t.content);
  let out = d.innerHTML.replace(/<p><\/p>/g, '<p><br></p>');
  return out;
}
const toStore = h => sanitize(h);
const JBFIG = /^[A-Za-z0-9]+\|[\w.-]+\|[qa]\|\d{1,2}$/;
const FIGC = new Map();
function jbFig(k) {   /* 'OMS1|Q35|q|0' → 그 JB 카드의 문제(q)·답(a) 그림 n번째 src(팩에서 · 한 번 풀면 기억) */
  const [sj, key, part, i] = k.split('|'), ck = sj + '|' + key; let f = FIGC.get(ck);
  if (!f) { const P = H.PACKS[sj], hh = P && P.cards[key]; if (!hh) return ''; const t = document.createElement('template'); t.innerHTML = hh; const a = t.content.querySelector('article'); if (!a) return ''; f = { q: figsOf(a, 'q').map(x => x.getAttribute('src') || ''), a: figsOf(a, 'a').map(x => x.getAttribute('src') || '') }; FIGC.set(ck, f); }
  return f[part][+i] || '';
}
function figsOf(art, part) { return part === 'q' ? [...art.querySelectorAll('.qtext img')].concat([...art.querySelectorAll(':scope > img.fig')]) : [...art.querySelectorAll('section.ab.jbans img')]; }
/* 10-25c 사용자 'jb 답안에 -> 등의 기호가 이상하게 깨지는 오류' — 브라우저가 '-' 뒤에서 줄을 바꿔 '>'만 다음 줄로 떨어지던 것 → 화면에서만 화살표를 줄바꿈 없는 묶음(span.nwa · 저장할 때 sanitize가 풀어 글은 그대로) */
const nwa = h => /-&gt;|&lt;-/.test(h) ? h.split(/(<[^>]*>)/).map((x, i) => i % 2 ? x : x.replace(/(?:&lt;)?-{1,2}&gt;|&lt;-{1,2}/g, '<span class="nwa">$&</span>')).join('') : h;
const disp = h => nwa(String(h || '')).replace(/<img data-nimg="([\w.-]+)"/g, (m, k) => '<img data-nimg="' + k + '" src="' + H.base + 'num/img/' + k + '" loading="lazy" decoding="async"').replace(/<img data-jbfig="([^"]+)"/g, (m, k) => JBFIG.test(k) ? '<img data-jbfig="' + k + '" src="' + jbFig(k) + '" loading="lazy" decoding="async" title="JB 그림"' : m)
  .replace(/<img data-lecimg="([^"]+)"(?: data-gbm="([^"]*)")?/g, (m, k, g) => LECIMG.test(k) ? m + lecSrc(k, g || '') + ' decoding="async" title="' + (g ? '그림빵 — 번호 상자 자리의 이름을 떠올리기' : '강의 그림') + '"' : m);
/* S3(10-16) 강의 쪽 그림 자리표 'SID|KEY-쪽'(예상문제 f=) · data-gbm = 그림빵 가림 상자(% x0,y0,x1,y1;… → ①②③ 번호 상자를 그려 넣은 그림) — 그림 글자는 저장하지 않고 허브 이미지 청크에서 받아 그때 그림(메모리에만 기억) */
const LECIMG = /^[A-Za-z0-9]+\|[A-Za-z0-9]+-\d{1,4}$/, GBM = /^\d{1,3}(?:\.\d+)?(?:[,;]\d{1,3}(?:\.\d+)?){3,159}$/, LECC = new Map(), LECW = new Map();
const CIRCN = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳';
function lecSrc(k, g) { const ck = k + '#' + g, v = LECC.get(ck); if (v) return ' src="' + v + '"'; lecLoad(k, g); return ''; }
function lecLoad(k, g) {
  const ck = k + '#' + g; if (LECW.has(ck)) return LECW.get(ck);
  const [sj, key] = k.split('|');
  const pr = (H.img ? H.img(sj, key) : Promise.resolve('')).then(src => (src && g ? gbCompose(src, g) : src)).then(v => {
    if (!v) { LECW.delete(ck); return ''; }
    LECC.set(ck, v);
    document.querySelectorAll('img[data-lecimg="' + CSS.escape(k) + '"]').forEach(im => { if ((im.getAttribute('data-gbm') || '') === g && im.getAttribute('src') !== v) im.setAttribute('src', v); });
    return v;
  }).catch(() => { LECW.delete(ck); return ''; });
  LECW.set(ck, pr); return pr;
}
/* 11-11 W3 나눠 그리기(step — 미리 만든 HTML을 조금씩 넣음)보다 그림이 먼저 오면(그림 파일 방식은 한 장씩이라 빠름 · 묶음이 이미 받아져 있을 때도) 뒤에 들어온 자리표에 그림이 안 붙던 것 → 넣을 때마다 받아 둔 그림(LECC)으로 채움 */
function lecFill(root) { (root || document).querySelectorAll('img[data-lecimg]:not([src])').forEach(im => { const v = LECC.get(im.getAttribute('data-lecimg') + '#' + (im.getAttribute('data-gbm') || '')); if (v) im.setAttribute('src', v); }); }
/* 11-11 W3 인쇄·Word 전 — 강의 그림 자리표를 다 받고(lecReady) 그 그림을 이 묶음(d)의 자리표에 넣은 뒤(lecFill) 다 뜰 때까지 기다림.
   (문제 글 HTML은 처음 그릴 때 것을 기억해 쓰는데(qDisp it._qd) 그때는 그림이 아직 없어 src가 없음 → 화면은 그림이 오면 채워지지만 인쇄·Word 묶음은 빈 채여서 강의 그림이 '[그림]'·빈 칸으로 나가던 것) */
function lecWait(d, ms) { return lecReady(d.innerHTML).then(() => { lecFill(d); return Promise.all([...d.querySelectorAll('img[data-lecimg]')].filter(i => i.getAttribute('src') && !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; }))); }).then(() => new Promise(r => setTimeout(r, ms))); }
function lecReady(html) { const L = []; String(html || '').replace(/<img data-lecimg="([^"]+)"(?: data-gbm="([^"]*)")?/g, (m, k, g) => { if (LECIMG.test(k)) L.push(lecLoad(k, g || '')); return m; }); return Promise.all(L); }   /* 인쇄 전 — 그림을 다 받아 둠 */
function gbCompose(src, g) {   /* 그림빵: 쪽 그림 위에 가림 상자(연노랑 + 번호) — 넘버링·복습·인쇄에서 같은 그림 */
  return new Promise(res => {
    const im = new Image();
    im.onload = () => {
      const c = document.createElement('canvas'), W = c.width = im.naturalWidth, Hh = c.height = im.naturalHeight, x = c.getContext('2d'); x.drawImage(im, 0, 0);
      const B = g.split(';').map(s => s.split(',').map(Number)).filter(b => b.length === 4 && b.every(v => isFinite(v)));
      B.forEach((b, i) => {
        const X0 = b[0] / 100 * W, Y0 = b[1] / 100 * Hh, w = (b[2] - b[0]) / 100 * W, h = (b[3] - b[1]) / 100 * Hh;
        x.fillStyle = '#FFF1C2'; x.fillRect(X0, Y0, w, h); x.strokeStyle = '#7A5300'; x.lineWidth = Math.max(1.5, W / 700); x.strokeRect(X0, Y0, w, h);
        const fs = Math.max(12, Math.min(h * 0.86, W / 34)); x.font = '700 ' + Math.round(fs) + 'px system-ui,-apple-system,sans-serif'; x.fillStyle = '#4A3500'; x.textAlign = 'center'; x.textBaseline = 'middle';
        x.fillText(CIRCN[i] || String(i + 1), X0 + w / 2, Y0 + h / 2 + 1);
      });
      try { res(c.toDataURL('image/jpeg', 0.86)); } catch (e) { res(src); }
    };
    im.onerror = () => res(''); im.src = src;
  });
}

/* ---------- 저장 ---------- */
const keyI = (sj, id) => 'num.i.' + sj + '.' + id;
/* 10-15 저장 2단 — 키는 NS를 뺀 것 · 허브의 H.st가 이 브라우저(localStorage)·기기 저장소(IndexedDB) 어느 쪽에 있든 같은 키로 읽고 씀 · 옛 허브(st 없음)면 localStorage 그대로 · sSet은 못 쓰면 예외(부르는 쪽이 되돌림) */
const sGet = k => { if (H.st) return H.st.get(k); try { return localStorage.getItem(H.NS + k); } catch (e) { return null; } };
const sSet = (k, s) => { if (H.st) H.st.set(k, s); else localStorage.setItem(H.NS + k, s); };
const sDel = k => { if (H.st) H.st.del(k); else { try { localStorage.removeItem(H.NS + k); } catch (e) {} } };
const sPut = (k, v) => { if (v == null) sDel(k); else sSet(k, v); };   /* 되돌리기 — 쓰기 전 값(없었으면 지움) */
const sKeys = pre => { if (H.st) return H.st.keys(pre); const o = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && k.indexOf(H.NS + pre) === 0) o.push(k.slice(H.NS.length)); } } catch (e) {} return o; };
function cfg() { if (!S.mkc) { const c = H.LS.get('num.cfg', null) || {}; S.mkc = { sj: c.sj || '', mode: c.mode === 'all' ? 'all' : 'grp', sort: c.sort || 'lec', f: Object.assign({ lec: '', type: '', st: '', src: '', yr: '', pr: '' }, c.f || {}, { type: tyCfg((c.f || {}).type) }), hide: Object.assign({ a: false, st: false }, c.hide || {}), side: c.side === 'c' ? 'c' : '', ljc: !!c.ljc }; } if (!S.rvc) S.rvc = rcfgLoad(); S.cfg = S.app === 'rev' ? S.rvc : S.mkc; return S.cfg; }   /* 내 넘버링(num.cfg)·넘버링 복습(num.rcfg) 보기 설정은 따로 */
function cfgSave() { H.LS.set(S.app === 'rev' ? 'num.rcfg' : 'num.cfg', S.cfg); }
function idx(sj) { const x = H.LS.get('num.x.' + sj, null); return x && typeof x === 'object' ? x : { v: 1, ul: [], lt: {} }; }
function idxPut(sj, x) { x.u = now(); H.LS.set('num.x.' + sj, x); }
function saveState(st, msg) {
  S.saveSt = st; const e = S.root && $('.nm-save', S.root); if (!e) return;
  e.className = 'nm-save ' + st; e.textContent = st === 'ok' ? '저장됨 ✓' : st === 'ing' ? '저장 중…' : st === 'bad' ? '⚠ ' + (msg || '저장 실패') : '';
  if (st === 'ok') { clearTimeout(saveState.t); saveState.t = setTimeout(() => { if (S.saveSt !== 'ok') return; S.saveSt = ''; const e2 = S.root && $('.nm-save', S.root); if (e2) { e2.className = 'nm-save'; e2.textContent = '자동 저장'; } }, 2500); }
}
function lqDrop(keys) {   /* 허브 저장 실패 대기열(LSQ)에서 이제 제대로 쓴 키를 빼고, 그 IndexedDB 비춤도 맞춤(안 하면 다음 부팅 때 옛 값이 되살아남) */
  if (!H.LSQ) return; let n = 0; for (const k of keys) if (H.LSQ.has(k)) { H.LSQ.delete(k); n++; }
  if (n && H.lqSync) { try { H.lqSync(); } catch (e) {} }
}
function rawPut(k, v) {   /* 바로 쓰고 결과를 돌려줌(실패하면 허브 LS 대기열 — 다음에 다시 씀 · IndexedDB 비춤) */
  const s = JSON.stringify(v);
  try { sSet(k, s); lqDrop([k]); return true; }
  catch (e) { try { H.LS.set(k, v); } catch (_) {} return false; }
}
function rawDel(k) { sDel(k); lqDrop([k]); }
const same = (a, b) => JSON.stringify(a || []) === JSON.stringify(b || []);
function toRec(it) {
  const o = { id: it.id, k: it.kind };
  if (it.kind === 'seed') {
    const b = it.base;
    if (it.lec !== b.lec) o.lec = it.lec; if (it.q !== b.q) o.q = it.q; if (it.a !== b.a) o.a = it.a; if (it.st !== (b.st || '')) o.st = it.st; if (it.note !== (b.note || '')) o.note = it.note;
    if (!same(it.tags, b.tags)) o.tags = it.tags; if (!same(it.yrs, b.yrs)) o.yrs = it.yrs; if (it.src.length !== 1 || it.src[0].t !== 'seed') o.src = it.src; if (it.o !== it.oi) o.o = it.o;
    if (Object.keys(o).length > 2) o.bq = plain(b.q).replace(/\s+/g, ' ').trim().slice(0, 160);   /* 기본 자료가 바뀌어 id를 못 찾을 때 알아볼 원래 문제 글 */
  } else Object.assign(o, { lec: it.lec, q: it.q, a: it.a, st: it.st, note: it.note, tags: it.tags, yrs: it.yrs, src: it.src, o: it.o, c: it.c }, it.ref ? { ref: it.ref } : {}, it.q0 != null ? { q0: it.q0 } : {}, it.a0 != null ? { a0: it.a0 } : {}, it.rv && it.rv.length ? { rv: it.rv } : {}, it.pm ? { pm: it.pm } : {});
  if (it.done) o.done = 1; if (it.del) o.del = 1; if (it.rvok) o.rvok = 1; if (it.prev) o.prev = it.prev;
  o.u = it.u || now(); if (it.c) o.c = it.c;
  return o;
}
function put(it) {
  const o = toRec(it), k = keyI(it.s, it.id);
  if (it.kind === 'seed' && Object.keys(o).every(x => x === 'id' || x === 'k' || x === 'u' || x === 'c' || x === 'bq')) { rawDel(k); saveState('ok'); return true; }   /* 원본과 같아짐 = 작업본 없음 */
  const ok = rawPut(k, o);
  saveState(ok ? 'ok' : 'bad', ok ? '' : '이 기기 저장 공간이 부족해요 — 백업 파일을 받아 두고 [복원] 창에서 공간을 정리해 주세요(쓴 글은 이 창이 열려 있는 동안 남아 있어요)');
  if (!ok) H.toast('넘버링 저장 공간이 부족해요 — 백업 파일을 받아 두세요', { level: 'error', id: 'nmquota' });
  return ok;
}
function touch(it) { it.u = now(); it._t = null; it._k = null; it._qd = null; }
const kOf = it => (it._k != null ? it._k : (it._k = qKey(it.q)));

/* ---------- 자료 ---------- */
function loadScript(src) { return new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = () => res(); s.onerror = () => { s.remove(); rej(new Error('불러오지 못했어요: ' + src.split('?')[0])); }; document.head.appendChild(s); }); }
async function index() { if (!window.JBLNUM_INDEX) { try { await loadScript(H.base + 'num/seed.js?v=' + H.v); } catch (e) { window.JBLNUM_INDEX = []; } } return window.JBLNUM_INDEX || []; }
async function seedOf(sj) { const x = (window.JBLNUM_INDEX || []).find(o => o.id === sj); if (!x) return null; window.JBLNUM_SEED = window.JBLNUM_SEED || {}; if (!window.JBLNUM_SEED[sj]) await loadScript(H.base + 'num/seed.' + sj + '.js?v=' + x.v); return window.JBLNUM_SEED[sj] || null; }
function subjects() {
  const out = [], X = window.JBLNUM_INDEX || [];
  for (const [id, ko, sh] of H.SUBJECTS) out.push({ id, t: ko, sh: sh || ko, jbl: true });
  for (const x of X) if (!out.some(o => o.id === x.id)) out.push({ id: x.id, t: x.t, sh: x.short || x.t, seed: x });
  for (const x of (H.LS.get('num.subj', []) || [])) if (x && x.id && !out.some(o => o.id === x.id)) out.push({ id: x.id, t: x.t, sh: x.t, user: true });
  return out;
}
const subjT = sj => { const x = subjects().find(o => o.id === sj); return x ? x.t : sj; };
function loadRecs(sj) {
  const P = H.NS + 'num.i.' + sj + '.', out = new Map();
  for (const k of sKeys(P.slice(H.NS.length))) { try { const r = JSON.parse(sGet(k)); if (r && r.id) out.set(r.id, r); } catch (e) {} }
  if (H.LSQ) for (const [k, v] of H.LSQ) if (k.indexOf('num.i.' + sj + '.') === 0) { try { const r = JSON.parse(v); if (r && r.id) out.set(r.id, r); } catch (e) {} }
  return out;
}
function seedLab(seed, b) { const m = seed.meta || {}; return (m.short || m.t) + ' Word' + (b.lab ? ' · ' + b.lab : ''); }
function mkSeed(sj, b, r, i, seed) {
  r = r || {};
  return { id: b.id, s: sj, kind: 'seed', base: b, oi: i, lec: r.lec != null ? r.lec : b.lec, q: r.q != null ? safe(r.q) : b.q, a: r.a != null ? safe(r.a) : b.a, st: r.st != null ? safe(r.st) : (b.st || ''), note: r.note != null ? r.note : (b.note || ''), tags: r.tags || b.tags || [], yrs: r.yrs || b.yrs || [], src: r.src || [{ t: 'seed', s: sj, id: b.id, lab: seedLab(seed, b), yrs: b.yrs || [] }], done: !!r.done, o: r.o != null ? r.o : i, c: r.c || 0, u: r.u || 0, del: !!r.del, rv: b.rv || [], rvok: !!r.rvok, prev: r.prev || null };
}
const RISK = /<(?:script|iframe|object|embed|style|link|meta|svg|math|form|input|textarea|button|select|base|frame)\b|\son[a-z]+\s*=|javascript:|data:(?!image\/(?:png|jpe?g|gif|webp);base64,)/i;
const safe = h => (h && RISK.test(h) ? sanitize(h) : (h || ''));   /* 저장·백업에서 읽은 글은 위험한 꼴이 보이면 정리해서 보여 줌 */
function mkRec(sj, r) { return { id: r.id, s: sj, kind: r.k || 'user', lec: r.lec || '', q: safe(r.q), a: safe(r.a), st: safe(r.st), note: r.note || '', tags: r.tags || [], yrs: r.yrs || [], src: r.src || [], ref: r.ref || null, q0: r.q0, a0: r.a0, pm: r.pm && typeof r.pm === 'object' ? r.pm : null, done: !!r.done, o: r.o != null ? r.o : 1e6, c: r.c || 0, u: r.u || 0, del: !!r.del, rv: r.rv || [], rvok: !!r.rvok, prev: r.prev || null }; }
function lecDisp(prof, t) { const p = String(prof || '').split('(')[0].trim(); return p ? p + ' - ' + t : t; }
function lectures(sj, seed) {
  const L = [], P = H.PACKS[sj], X = idx(sj);
  if (P) P.lect.forEach(l => L.push({ k: l.k, t: l.title, prof: l.prof || '' }));
  if (seed) seed.lecs.forEach(l => L.push({ k: l.k, t: l.t, prof: l.prof || '', lab: l.lab || '' }));
  (X.ul || []).forEach(l => { if (l && l.k && !L.some(x => x.k === l.k)) L.push({ k: l.k, t: l.t, user: 1 }); });
  for (const l of L) { if (X.lt && X.lt[l.k]) { l.t = X.lt[l.k]; l.d = l.t; } else l.d = lecDisp(l.prof, l.t); }   /* 10-22 사용자 '강의자료 이름이 아니라 교수님 이름 - 강의 제목 으로 … 임영준 - 진단과 치료~~' — 화면 이름 d(바꾼 이름은 그대로) · t = 원래 이름(Word 가져오기 맞춤) */
  L.push({ k: '', t: '강의 미분류', d: '강의 미분류' });
  return L;
}
function waitPack(sj) {   /* JB 과목이면 그 과목 팩(강의 목록)이 올 때까지 — 주소로 바로 열 때(팩은 허브가 부팅 때 차례로 받음) */
  if (!H.SUBJECTS.some(x => x[0] === sj) || H.PACKS[sj]) return Promise.resolve();
  return new Promise(res => { const t0 = now(), iv = setInterval(() => { if (H.PACKS[sj] || now() - t0 > 15000) { clearInterval(iv); res(); } }, 120); });
}
async function loadSubject(sj) {
  await waitPack(sj);
  const seed = await seedOf(sj).catch(e => { H.toast(e.message, { level: 'error', id: 'nmseed' }); return null; });
  const R = loadRecs(sj), items = [];
  if (seed) seed.items.forEach((b, i) => { items.push(mkSeed(sj, b, R.get(b.id), i, seed)); R.delete(b.id); });
  const orphan = [];
  for (const r of R.values()) { if (/^sd:/.test(r.id)) { if (seed) orphan.push(r); continue; } items.push(mkRec(sj, r)); }   /* 기본 자료를 못 불러왔으면 그 작업본은 화면에만 안 보임(저장은 그대로) */
  for (const r of orphan) { const it = mkRec(sj, Object.assign({}, r, { k: 'user', q: r.q || '<p>' + esc(r.bq || '(원래 문제 글을 찾지 못함)') + '</p>', rv: [{ k: 'orphan', m: '기본 자료(Word)가 바뀌어 원래 문제를 찾지 못했어요 — 내가 쓴 스토리·고친 글은 그대로 남겨 둠' }] })); it.orphan = 1; items.push(it); }
  if (!seed && (window.JBLNUM_INDEX || []).some(x => x.id === sj)) H.toast('Word 기본 자료를 불러오지 못했어요 — 인터넷 연결을 확인하고 새로고침해 주세요(쓴 글은 그대로 있어요)', { level: 'error', id: 'nmseed' });
  S.seed = seed; S.items = items; S.by = new Map(items.map(it => [it.id, it])); S.lecs = lectures(sj, seed);
  jbYrsSync(items); predSrcSync(items);
  setTimeout(() => { if (S.sj === sj) libJbSync(sj).catch(() => {}); }, 1200);   /* 12-08 넣어 둔 자료 문제 ↔ JB 연도 */
}
/* 10-18 사용자 '넘버링 문제 가져올 때 25년도 연도 표기가 누락되고 빠지는데, 원본 jb문제 가면 또 연도 표시는 잘 되어있거든' —
   가져온 문제의 연도는 가져온 그때의 사본이라, 그 뒤 사이트에 새 해가 붙으면(26 JB 통합으로 25 추가 등) 빠져 보였음 → 열 때마다 JB 출처 문제의 연도를 지금 팩(data-yrs)에 맞춤.
   내가 넣은 연도(그 JB 출처에 없던 해)·다른 출처의 해는 그대로 · 팩에서 못 찾는 JB 출처는 손대지 않음 · 고쳐 쓴 시각(u)은 바꾸지 않음 */
function jbYrsSync(items) {
  for (const it of items) {
    if (!it.src || !it.src.length) continue;
    const F = [], oth = new Set(), live = new Set();
    for (const s of it.src) { const m = s.t === 'jb' && s.s && s.id ? jbMaps(s.s) : null, y = m && m.yr.get(s.id); if (y) { F.push([s, y]); y.forEach(v => live.add(v)); } else (s.yrs || []).forEach(v => oth.add(v)); }
    if (!F.length) continue;
    const old = new Set(F.flatMap(([s]) => s.yrs || [])), ys = [...new Set((it.yrs || []).filter(v => !old.has(v) || oth.has(v) || live.has(v)).concat([...live]))].sort((a, b) => b - a);
    let ch = !same(ys, it.yrs);
    for (const [s, y] of F) if (!same(s.yrs, y)) { s.yrs = y.slice(); ch = true; }
    if (!ch) continue;
    it.yrs = ys; it._t = null; it._qd = null; it._qv = null; put(it);
  }
}
const lecOf = k => S.lecs.find(l => l.k === k) || S.lecs[S.lecs.length - 1];
const lecIdx = k => { const i = S.lecs.findIndex(l => l.k === k); return i < 0 ? S.lecs.length - 1 : i; };
function txt(it) { if (!it._t) it._t = (plain(it.q) + '\n' + plain(it.a) + '\n' + plain(it.st) + '\n' + it.note + '\n' + it.src.map(s => s.lab || '').join(' ') + ' ' + (KIND[it.kind] || '') + '\n' + lecOf(it.lec).t + ' ' + (it.tags || []).join(' ')).toLowerCase(); return it._t; }
function tyOf(it) { if (!it._ty) it._ty = qType(it.q, it.a); return it._ty; }   /* 유형은 저장하지 않고 글·답 모양으로 판정(옛 판의 'short' 저장값이 있어도 읽지 않음) */

/* ---------- 화면 ---------- */
/* 10-10 '내 넘버링' 개편: JBL 메뉴 대신 넘버링 전용 사이드바(접기 = 아이콘 줄 · 좁은 화면 = 서랍) · 위 막대 한 줄(검색·필터·보기·가리기·선택 — 상세 필터는 펼칠 때만) · 문제 머리 한 줄(표시 번호 + 문제 · 교수·연도 태그) · 작은 떠 있는 편집 도구(본문을 밀지 않음) */
const ICO = {
  home: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 9.2 10 4l6.5 5.2V16a.8.8 0 0 1-.8.8h-3.4v-4.3H7.7v4.3H4.3a.8.8 0 0 1-.8-.8z"/></svg>',
  plus: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4.5v11M4.5 10h11"/></svg>',
  imp: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3.5v9m-3.6-3.6L10 12.5l3.6-3.6M4 13.5v2.8h12v-2.8"/></svg>',
  file: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5.2 2.8h6.3L15 6.3v10.9H5.2z"/><path d="M11.5 2.8v3.5H15M7.4 10.2l1 3.9 1.6-3 1.6 3 1-3.9"/></svg>',
  search: '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.6" cy="8.6" r="5.1"/><path d="m12.6 12.6 4 4"/></svg>',
  filter: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 5.5h13M6 10h8M8.5 14.5h3"/></svg>',
  sel: '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="3.5" y="3.5" width="13" height="13" rx="2.6"/><path d="m7 10.2 2.1 2.1L13.3 8"/></svg>',
  view: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2.8 10s2.6-5 7.2-5 7.2 5 7.2 5-2.6 5-7.2 5-7.2-5-7.2-5z"/><circle cx="10" cy="10" r="2.2"/></svg>',
  aiout: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 12.5V3.5M6.6 6.9 10 3.5l3.4 3.4M4 11.5v4.8h12v-4.8"/></svg>',
  aiin: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 4h13v9h-5.6L7.6 16v-3H3.5z"/><path d="M10 6.2v4.3m-1.9-1.9L10 10.5l1.9-1.9"/></svg>',
  shuf: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 6h3.2c1.6 0 2.6.7 3.5 2l1.6 2.6c.9 1.4 1.9 2.1 3.5 2.1H17M3 13.7h3.2c1.2 0 2-.4 2.7-1.1M17 6h-2.2c-1.2 0-2 .4-2.7 1.1M14.8 4 17 6l-2.2 2M14.8 11.7l2.2 2-2.2 2"/></svg>',
  list: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 5.5h9M7.5 10h9M7.5 14.5h9"/><circle cx="4" cy="5.5" r=".9"/><circle cx="4" cy="10" r=".9"/><circle cx="4" cy="14.5" r=".9"/></svg>',
  up: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 16V4.5M5 9.5l5-5 5 5"/></svg>',
  print: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 7.5V3.5h8v4M6 14H4.2a.7.7 0 0 1-.7-.7V8.2a.7.7 0 0 1 .7-.7h11.6a.7.7 0 0 1 .7.7v5.1a.7.7 0 0 1-.7.7H14"/><path d="M6 11.5h8v5H6z"/></svg>',
  pen: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 16l.8-3.4L13 4.4a1.6 1.6 0 0 1 2.3 0l.3.3a1.6 1.6 0 0 1 0 2.3l-8.2 8.2z"/><path d="M11.6 5.8l2.6 2.6"/></svg>',
  cards: '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="3" y="5.5" width="11" height="11" rx="1.8"/><path d="M6.5 3.5h8.7A1.8 1.8 0 0 1 17 5.3V14"/></svg>',
  check: '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="6.8"/><path d="m7 10.2 2.1 2.1L13.2 8"/></svg>',
  lib: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4.2h3.4v11.6H4zM8.6 4.2H12v11.6H8.6zM13.2 4.9l3-.8 3 11.2-3 .8z" transform="translate(-.6 0)"/></svg>',
  hist: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3.6 10a6.4 6.4 0 1 0 1.9-4.5M3.5 3.8v2.6h2.6"/><path d="M10 6.6V10l2.4 1.6"/></svg>',
  ovl: '<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="3.2" y="3.2" width="9.4" height="9.4" rx="1.6"/><rect x="7.4" y="7.4" width="9.4" height="9.4" rx="1.6"/></svg>',   /* 12-10 겹침 검토 */
};
const STYLE = `
body.v-num #side,body.v-num #sideopen,body.v-num #navbg{display:none!important}
body.v-num #app{grid-template-columns:0 minmax(0,1fr);transition:none}
@media (min-width:861px){body.v-num #top #navbtn{display:none!important}}
body.v-num #home{max-width:none;margin:0;padding:0}
#numv{--nmsw:236px;--nmind:36px;display:grid;grid-template-columns:var(--nmsw) minmax(0,1fr);min-height:calc(100vh - var(--toph,52px));position:relative;color:var(--ink)}
#numv.sidec{--nmsw:56px}
#numv svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
#numv .nm-side{grid-column:1;grid-row:1;position:sticky;top:var(--toph,52px);align-self:start;height:calc(100vh - var(--toph,52px));height:calc(100dvh - var(--toph,52px));overflow-y:auto;overflow-x:hidden;background:#FAF8F4;border-right:1px solid var(--line);padding:10px 10px 0;display:flex;flex-direction:column;scrollbar-width:thin;overscroll-behavior:contain;z-index:22}
#numv .nm-sh{display:flex;align-items:center;gap:4px;margin:0 0 4px}
#numv .nm-si{display:flex;align-items:center;gap:10px;width:100%;min-height:34px;padding:0 10px;border:0;border-radius:6px;background:none;color:var(--ink);font:inherit;font-size:13.5px;line-height:1.3;text-align:left;cursor:pointer;white-space:nowrap;flex:none}
#numv .nm-si:hover,#numv .nm-si:focus-visible{background:var(--tint,#F1EEEA)}
#numv .nm-si .l{min-width:0;overflow-wrap:anywhere;word-break:keep-all;flex:1 1 auto}   /* 10-25 점검 C10 이름 줄이지 않음(7-5) — 좁으면 줄바꿈 */
#numv .nm-si small{color:var(--sub);font-size:12px;font-variant-numeric:tabular-nums;flex:none}
#numv .nm-si.pri{color:var(--acc,var(--brand,#1A1815));font-weight:700}
#numv .nm-si.on{font-weight:700}
#numv .nm-sh .nm-home{flex:none;width:34px;padding:0;justify-content:center;color:var(--sub)}
#numv .nm-ttl{flex:1 1 auto;font-size:15.5px;letter-spacing:-.01em;padding-left:4px;white-space:nowrap}
#numv .nm-rail{display:none}
#numv .nm-rsj .ab{display:inline-flex;align-items:center;justify-content:center;min-width:30px;height:24px;border:1.5px solid;border-radius:6px;font-size:11.5px;font-weight:700;padding:0 3px}
#numv button.nm-ssec{border:0;background:none;font-family:inherit;text-align:left;cursor:pointer;padding:4px 0;width:calc(100% - 20px);border-radius:4px}
#numv button.nm-ssec .cv{margin-left:auto;font-size:11px;transition:transform .15s}#numv button.nm-ssec[aria-expanded=false] .cv{transform:rotate(-90deg)}
#numv button.nm-ssec:hover{color:var(--ink)}
#numv .nm-sf2{display:flex;align-items:center;gap:6px;margin-top:8px;font-size:11.5px;color:var(--faint,#89857F)}#numv .nm-sf2 span{flex:1 1 auto;min-width:0}
#numv .nm-bk{flex:none;border:1px solid var(--line);background:var(--surface,#fff);color:var(--ink);border-radius:6px;font-family:inherit;font-size:12px;padding:0 9px;min-height:28px;cursor:pointer}#numv .nm-bk:hover{background:var(--tint,#F1EEEA)}
#numv .nm-top{position:fixed;right:20px;bottom:22px;z-index:24;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:rgba(255,255,255,.92);color:var(--ink);box-shadow:0 3px 12px rgba(0,0,0,.14);display:inline-flex;align-items:center;justify-content:center;cursor:pointer}#numv .nm-top[hidden]{display:none}#numv .nm-top:hover{background:#fff}
body:has(#retpill.on) #numv .nm-top{bottom:84px}   /* 10-25 점검 C4 ↩ 돌아가기 알약이 '맨 위로'를 덮던 것 — 알약 위로 */
#numv .nm-shf button{display:inline-flex;align-items:center;gap:4px}#numv .nm-shf svg{width:15px;height:15px}
#numv .nm-fold{flex:none;width:32px;height:32px;border:1px solid var(--line);border-radius:6px;background:var(--surface,#fff);color:var(--ink);font-size:14px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0}
#numv .nm-fold::before{content:'«'}#numv.sidec .nm-fold::before{content:'»'}
#numv .nm-sttl{padding:6px 10px 10px;margin:0 0 6px;border-bottom:1px solid var(--line)}
#numv .nm-sttl b{display:block;font-size:17px;letter-spacing:-.01em}
#numv .nm-sttl span{display:block;font-size:12px;color:var(--faint,#89857F);margin-top:3px}
#numv .nm-ssec{font-size:12px;color:#706C65;font-weight:600;letter-spacing:.04em;margin:14px 10px 4px;display:flex;align-items:baseline;gap:6px;flex:none}
#numv .nm-jbl{display:grid;grid-template-columns:1fr 1fr;gap:4px;margin:0 8px 2px;flex:none}#numv .nm-jbl button{font:inherit;font-size:13px;padding:6px 8px;border:1px solid var(--line,#E0DCD7);border-radius:8px;background:#fff;color:#393734;cursor:pointer;text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#numv .nm-jbl button:hover{border-color:var(--acc,var(--brand,#1A1815));color:var(--acc,var(--brand,#1A1815))}#numv.sidec .nm-jbl{display:none}   /* 10-22d JBL 이 과목 바로 가기 */
#numv .nm-ssec small{font-weight:400;letter-spacing:0;color:var(--faint,#89857F)}
#numv .nm-si .d{width:8px;height:8px;border-radius:50%;flex:none}
#numv .nm-sjd{flex:none;margin:2px 0 4px}#numv .nm-sjd>summary{list-style:none;background:var(--surface,#fff);box-shadow:inset 0 0 0 1px var(--line)}#numv .nm-sjd>summary::-webkit-details-marker{display:none}
#numv .nm-sjd .cv{margin-left:auto;color:var(--sub);font-size:11px;transition:transform .15s}#numv .nm-sjd[open] .cv{transform:rotate(180deg)}
#numv .nm-sjl{padding:4px 0 2px}
#numv .nm-sjl .nm-si.on{background:var(--tint,#F1EEEA)}
#numv .nm-ljl{flex:none}
#numv .nm-lj{min-height:32px;padding-top:5px;padding-bottom:5px;white-space:normal;margin:1px 0}
#numv .nm-lj .l{display:block;white-space:normal;word-break:keep-all;overflow-wrap:anywhere}   /* 10-25 점검 C10 강의 이름 2줄 말줄임 없앰(7-5) */
#numv .nm-lj.cur{background:var(--surface,#fff);box-shadow:inset 3px 0 0 var(--acc,var(--brand,#1A1815)),inset 0 0 0 1px var(--line);font-weight:700}
#numv .nm-lj.off{color:var(--faint,#89857F)}
#numv .nm-sempty{font-size:12.5px;color:var(--faint,#89857F);padding:4px 10px}
#numv .nm-sfoot{position:sticky;bottom:0;margin-top:auto;background:#FAF8F4;border-top:1px solid var(--line);padding:10px 10px 12px;font-size:12.5px;color:var(--sub);flex:none}
#numv .nm-sfoot b{color:var(--ink)}
#numv .nm-pg{height:5px;border-radius:3px;background:#E9E5DF;overflow:hidden;margin:6px 0 5px}#numv .nm-pg i{display:block;height:100%;background:#2E7D4F}
#numv .nm-sbg{display:none}
@media (min-width:861px){
 #numv.sidec .nm-side{padding:10px 8px 0;align-items:center}
 #numv.sidec .nm-side .l,#numv.sidec .nm-side small,#numv.sidec .nm-ttl,#numv.sidec .nm-ssec,#numv.sidec .nm-sjd,#numv.sidec .nm-ljl,#numv.sidec .nm-sfoot{display:none}
 #numv.sidec .nm-rail{display:flex}
 #numv.sidec .nm-sh{flex-direction:column-reverse;gap:6px;margin-bottom:8px}
 #numv.sidec .nm-si{width:40px;min-height:40px;padding:0;justify-content:center}
 #numv.sidec .nm-fold{width:40px;height:34px}
}
#numv .nm-main{grid-column:2;grid-row:1;min-width:0;width:100%;max-width:1360px;justify-self:center;padding:0 28px 120px;container:nmm/inline-size}
#numv .nm-stick{position:sticky;top:var(--toph,52px);z-index:18;background:var(--bg,#F7F4EF);margin:0 -28px;padding:10px 28px 8px}
#numv .nm-bar{display:flex;align-items:center;gap:8px;min-height:36px}
#numv .nm-ctx{display:none;align-items:stretch;flex:0 1 auto;max-width:34%;min-width:0;height:36px;border:1px solid var(--line);background:var(--surface,#fff);border-radius:8px;overflow:hidden}
#numv .nm-ctx button{border:0;background:none;font:inherit;font-size:13px;color:var(--ink);cursor:pointer;padding:0 9px;min-width:0;display:flex;align-items:center}#numv .nm-ctx button:hover{background:var(--tint,#F1EEEA)}
#numv .nm-ctx b{white-space:nowrap}#numv .nm-ctx button+button{padding-left:2px;flex:0 1 auto}#numv .nm-ctx span{color:var(--sub);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
#numv.sidec .nm-ctx{display:inline-flex}
#numv .nm-sch{flex:1 1 220px;min-width:110px;display:flex;align-items:center;gap:7px;height:36px;border:1px solid var(--line);border-radius:8px;background:var(--surface,#fff);padding:0 10px;color:var(--sub)}
#numv .nm-sch:focus-within{border-color:var(--acc,var(--brand,#1A1815));box-shadow:0 0 0 2px rgba(15,92,90,.12)}
#numv .nm-sch svg{width:16px;height:16px}
#numv .nm-sch input{flex:1;min-width:0;border:0;outline:0;background:none;font:inherit;font-size:14px;color:var(--ink);height:100%;padding:0}
#numv .nm-tbtn{display:inline-flex;align-items:center;gap:5px;height:36px;padding:0 11px;border:1px solid var(--line);border-radius:8px;background:var(--surface,#fff);color:var(--ink);font:inherit;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;flex:none}
#numv .nm-tbtn svg{width:16px;height:16px}
#numv .nm-tbtn:hover{background:var(--tint,#F1EEEA)}
#numv .nm-tbtn.on{border-color:var(--ink);background:var(--ink);color:var(--card,#fff)}
#numv .nm-tbtn .n{display:inline-block;min-width:18px;height:18px;line-height:18px;border-radius:9px;background:var(--acc,var(--brand,#1A1815));color:#fff;font-size:11px;text-align:center;padding:0 5px}
#numv .nm-tbtn.on .n{background:#fff;color:var(--ink)}
#numv .nm-seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;flex:none;background:var(--surface,#fff)}
#numv .nm-seg button{border:0;background:none;color:var(--ink);padding:0 10px;font:inherit;font-size:13px;height:34px;cursor:pointer;white-space:nowrap}
#numv .nm-seg button+button{border-left:1px solid var(--line)}
#numv .nm-seg button.on{background:var(--brand-w,#F1EEEA);border-color:var(--brand-l,#D8D4CE);color:var(--brand,#1A1815);font-weight:600}
#numv .nm-vopt{display:flex;align-items:center;gap:8px;flex:none}
#numv .nm-sel{height:34px;padding:0 8px;border:1px solid transparent;border-radius:8px;background:none;color:var(--sub);font:inherit;font-size:12.5px;cursor:pointer;display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
#numv .nm-sel:hover{background:var(--tint,#F1EEEA);color:var(--ink)}
#numv .nm-sel.on{color:var(--acc,var(--brand,#1A1815));border-color:var(--acc,var(--brand,#1A1815));font-weight:700}
#numv .nm-sel svg{width:15px;height:15px}
#numv .nm-vbtn{display:none}
#numv .nm-save{font-size:12px;color:var(--faint,#89857F);white-space:nowrap;min-width:5.4em;text-align:right;flex:none}
#numv .nm-save.ing{color:var(--sub)}#numv .nm-save.ok{color:#2E7D4F}#numv .nm-save.bad{color:#B3261E;font-weight:600;white-space:normal;min-width:0;flex:0 1 auto}
#numv .nm-fpan{position:absolute;right:28px;top:calc(100% - 4px);z-index:30;width:min(470px,calc(100vw - 24px));background:var(--card,#fff);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 36px rgba(0,0,0,.16);padding:12px 14px;display:grid;grid-template-columns:6.5em minmax(0,1fr);gap:8px 10px;align-items:center;font-size:13.5px}
#numv .nm-fpan[hidden]{display:none}
#numv .nm-fpan .k{color:var(--sub);font-size:12.5px;font-weight:600}
#numv .nm-fpan select{font:inherit;font-size:13.5px;height:34px;padding:0 8px;border:1px solid var(--line);border-radius:8px;background:var(--surface,#fff);color:var(--ink);width:100%;min-width:0}
#numv .nm-stg{display:flex;flex-wrap:wrap;gap:4px}
#numv .nm-stg button{border:1px solid var(--line);background:var(--surface,#fff);color:var(--ink);border-radius:999px;padding:0 10px;height:30px;font:inherit;font-size:12.5px;cursor:pointer}
#numv .nm-stg button b{font-weight:700;margin-left:2px;font-variant-numeric:tabular-nums}
#numv .nm-stg button.on{background:var(--brand-w,#F1EEEA);border-color:var(--brand-l,#D8D4CE);color:var(--brand,#1A1815)}
#numv .nm-fpan .ft{grid-column:1/-1;display:flex;gap:8px;justify-content:flex-end;border-top:1px solid var(--line);padding-top:10px;margin-top:2px}
#numv .nm-info{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12.5px;color:var(--sub);min-height:26px;margin:0 0 8px}
#numv .nm-info b{color:var(--ink)}
#numv .nm-info .nm-sync{margin-left:auto;display:inline-flex;align-items:center;gap:4px;min-height:26px;padding:2px 8px;border:0;border-radius:999px;background:none;font:inherit;font-size:12px;color:var(--faint,#89857F);cursor:pointer;white-space:nowrap}#numv .nm-info .nm-sync:hover{background:var(--tint,#F1EEEA);color:var(--ink)}#numv .nm-info .nm-sync.err{color:#B3261E;font-weight:600}#numv .nm-info .nm-sync.off{color:var(--sub)}
#numv .nm-syncban{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0 0 10px;padding:9px 12px;border:1px solid #E8D49A;border-radius:10px;background:#FFF8E1;color:#4A3B12;font-size:13px;line-height:1.5}#numv .nm-syncban[hidden]{display:none}#numv .nm-syncban.on{border-color:#BFD9C8;background:#EEF7F1;color:#163D27}#numv .nm-syncban .t{flex:1 1 280px}#numv .nm-syncban button{flex:none;min-height:30px;padding:3px 12px;border:1px solid var(--line,#E9E5DF);border-radius:8px;background:#fff;font:inherit;font-size:12.5px;color:var(--ink);cursor:pointer}#numv .nm-syncban button.pri{background:var(--ink,#2A2723);border-color:var(--ink,#2A2723);color:#fff}
#numv .nm-fchip{display:inline-flex;align-items:center;gap:3px;border:1px solid #D8D4CE;background:#F4F1ED;color:#393734;border-radius:999px;padding:0 3px 0 10px;height:26px;font:inherit;font-size:12.5px;cursor:pointer;max-width:100%}
#numv .nm-fchip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:22em}
#numv .nm-fchip i{font-style:normal;width:20px;height:20px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:11px}
#numv .nm-fchip:hover i,#numv .nm-fchip:focus-visible i{background:rgba(36,70,107,.14)}
#numv .nm-clr{border:0;background:none;color:var(--sub);font:inherit;font-size:12.5px;text-decoration:underline;cursor:pointer;padding:0 4px}
#numv .nm-srt{margin-left:auto;color:var(--faint,#89857F)}
#numv .nm-btn{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:0 11px;font-family:inherit;font-size:13px;min-height:32px;font-weight:600;cursor:pointer}
#numv .nm-btn.pri{background:var(--v-pri,var(--brand,#1A1815));border-color:var(--v-pri,var(--brand,#1A1815));color:#fff}#numv .nm-btn.pri:hover{background:var(--v-pri-h,#1A1815);border-color:var(--v-pri-h,#1A1815)}
#numv .nm-btn:disabled{opacity:.5;cursor:default}
#numv .nm-sp{flex:1 1 0}
#numv .nm-batch{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0 0;padding:6px 8px;border:1px solid var(--line);border-radius:10px;background:var(--card,#fff);font-size:13px;box-shadow:0 2px 10px rgba(0,0,0,.06)}
#numv .nm-doc{background:#FFFFFF;color:#1A1815;border:1px solid var(--line);border-radius:8px;padding:2px 30px 36px;box-shadow:0 1px 3px rgba(0,0,0,.04)}
#numv .nm-lec{font-family:inherit;font-size:17.5px;font-weight:800;margin:28px 0 0;padding:10px 0 7px;border-bottom:2px solid #1A1815;color:#1A1815;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;line-height:1.35;scroll-margin-top:calc(var(--toph,52px) + 62px)}
#numv .nm-lec small{font-size:12.5px;font-weight:500;color:#706C65}
#numv .nm-lec:first-child{margin-top:14px}
#numv .nm-it{content-visibility:auto;contain-intrinsic-size:auto 260px;padding:15px 0 16px;border-bottom:1px solid #E9E5DF;scroll-margin-top:calc(var(--toph,52px) + 62px)}
#numv .nm-it.flash{animation:nmfl 1.6s ease-out}@keyframes nmfl{0%{background:#FFF3C8}100%{background:transparent}}
#numv:not(.rv) .nm-it{--nmg:22px;position:relative;margin-left:calc(-1 * var(--nmg));padding-left:var(--nmg);border-bottom:0;padding-bottom:17px}
#numv:not(.rv) .nm-it::after{content:'';position:absolute;left:var(--nmg);right:0;bottom:0;border-bottom:1px solid #E9E5DF;pointer-events:none}
#numv .nm-drag{position:absolute;left:0;top:14px;width:var(--nmg,22px);height:24px;cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;border-radius:5px;opacity:0;transition:opacity .12s,background-color .12s}
#numv .nm-drag::before{content:'';position:absolute;left:50%;top:50%;width:10px;height:15px;margin:-7.5px 0 0 -5px;background:radial-gradient(circle,#89857F 1.2px,transparent 1.5px) 0 0/5px 5px}
#numv .nm-it:hover .nm-drag{opacity:.4}
#numv .nm-h:hover .nm-drag,#numv .nm-drag:hover{opacity:1}
#numv .nm-drag:hover{background-color:#F1EEEA}
@media (hover:none){#numv .nm-drag{opacity:.35}}
#numv .nm-it.nm-dsrc{opacity:.45}
#numv.nm-dg,#numv.nm-dg *{cursor:grabbing!important;user-select:none!important;-webkit-user-select:none!important}
#numv.nm-dg .nm-it:hover .nm-drag{opacity:0}#numv.nm-dg .nm-dsrc .nm-drag{opacity:1}
#numv .nm-dline{position:fixed;left:0;top:0;height:3px;margin-top:-1.5px;border-radius:2px;background:var(--acc,var(--brand,#1A1815));box-shadow:0 0 0 2px rgba(255,255,255,.85);z-index:57;pointer-events:none;will-change:transform}
#numv .nm-dline::before{content:'';position:absolute;left:-5px;top:-3.5px;width:10px;height:10px;border-radius:50%;background:var(--acc,var(--brand,#1A1815));box-shadow:0 0 0 2px #fff}
#numv .nm-dline[hidden]{display:none}
#numv .nm-dghost{position:fixed;left:0;top:0;z-index:58;pointer-events:none;max-width:min(360px,70vw);background:#fff;color:#1A1815;border:1px solid #D8D4CE;border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.16);padding:4px 10px;font-size:12.5px;line-height:1.5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;will-change:transform}
#numv .nm-dghost b{margin-right:6px;font-variant-numeric:tabular-nums}
#numv .nm-dghost.out{border-color:#F0C9B0;background:#FAF8F4;color:#9A3412}
#numv .nm-h{display:flex;align-items:flex-start;gap:8px;margin:0 0 8px}
#numv .nm-no{flex:none;min-width:28px;font-weight:800;font-size:15px;line-height:1.5;color:#1A1815;font-variant-numeric:tabular-nums;white-space:nowrap}
#numv .nm-it.ok .nm-no{color:#2E7D4F}#numv .nm-it.ok .nm-no::after{content:'✓';font-size:11px;margin-left:2px;vertical-align:2px}
#numv .nm-q{flex:1 1 auto;min-width:0;display:flex;gap:6px;align-items:flex-start;font-weight:650;font-size:15px;line-height:1.5;color:#1A1815}
#numv .nm-q>.nm-c{flex:1 1 0;min-width:0;font-size:inherit;line-height:inherit;min-height:0}
#numv .nm-tags{flex:none;display:flex;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:4px;max-width:40%;padding-top:1px}
#numv .nm-tag{display:inline-block;border:1px solid #E0DCD7;border-radius:5px;padding:0 6px;line-height:19px;font-size:11.5px;font-weight:500;color:#57534D;background:#FAF8F4;white-space:nowrap}
#numv .nm-tag.pf b{font-weight:800;color:#2A2723}#numv .nm-tag.yr{border-color:transparent;background:#FFF4D6;color:#7A5300;font-weight:600;font-variant-numeric:tabular-nums}
#numv .nm-qt{margin-left:7px;font-size:12px;font-weight:500;color:#706C65;white-space:nowrap;font-variant-numeric:tabular-nums;letter-spacing:0;user-select:none;-webkit-user-select:none}
#numv .nm-qt .p{margin-left:5px;font-weight:800;color:#393734}#numv .nm-qt .sep{margin:0 5px;color:#706C65}   /* 10-16 교수 태그 굵게(사용자 '지금은 잘 안 보여') */
#numv .nm-lcb{flex:none;border:1px solid var(--line,#E0DCD7);background:#fff;color:var(--brand,#1A1815);border-radius:5px;font-family:inherit;font-size:11.5px;font-weight:600;padding:0 6px;line-height:19px;cursor:pointer;white-space:nowrap}#numv .nm-lcb:hover,#numv .nm-lcb:focus-visible{background:var(--brand-w,#F1EEEA);border-color:var(--brand-l,#D8D4CE)}
#numv .nm-jbb{flex:none;border:1px solid var(--exam-b,#E3C267);background:var(--exam-bg0,#FFFFFF);color:var(--exam-fg,#6E5000);border-radius:5px;font-family:inherit;font-size:11.5px;font-weight:600;padding:0 6px;line-height:19px;cursor:pointer;white-space:nowrap}
#numv .nm-jbb:hover,#numv .nm-jbb:focus-visible{background:#FFF0C2;border-color:#C9A23F}
#numv .nm-edm{font-size:12px;color:#706C65;line-height:21px;padding:0 1px;cursor:help}
#numv .nm-rvb{border:1px solid #F0C9B0;background:#FAF8F4;color:#9A3412;border-radius:5px;font-size:11.5px;line-height:19px;padding:0 5px;cursor:pointer}
#numv .nm-more{flex:none;border:1px solid transparent;background:none;color:#706C65;border-radius:6px;padding:0;width:30px;height:24px;font-size:17px;line-height:20px;cursor:pointer}
#numv .nm-more:hover,#numv .nm-more:focus-visible{border-color:#E0DCD7;background:#FAF8F4}
#numv .nm-ck{display:none;align-items:center;padding-top:3px}#numv.selm .nm-ck{display:inline-flex}#numv .nm-ck input{width:17px;height:17px;margin:0}
#numv .nm-edb{flex:none;border:1px solid #E0DCD7;background:#fff;color:#706C65;border-radius:5px;font-family:inherit;font-size:11.5px;font-weight:500;padding:0 6px;line-height:19px;cursor:pointer;opacity:0;transition:opacity .12s}
#numv .nm-it:hover .nm-edb,#numv .nm-it:focus-within .nm-edb,#numv .nm-edb:focus-visible{opacity:1}
@media (hover:none){#numv .nm-edb{opacity:.75}}
#numv .nm-q>.nm-edb{margin-top:2px}
#numv .nm-body{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);border:1px solid #E0DCD7;border-radius:6px;margin-left:var(--nmind)}
#numv .nm-col{min-width:0;padding:6px 12px 9px}
#numv .nm-col+.nm-col{border-left:1px solid #E0DCD7}
#numv .nm-s{background:#FFFFFF;border-radius:0 6px 6px 0}
#numv .nm-lab{display:flex;align-items:center;gap:6px;font-size:11px;font-weight:700;color:#706C65;letter-spacing:.03em;margin:0 0 3px;min-height:20px}
#numv .nm-c{font-size:14.5px;line-height:1.62;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere;min-height:1.6em;outline:none}
#numv .nm-c p{margin:0}
#numv .nm-c table{border-collapse:collapse;margin:4px 0;max-width:100%;font-size:13.5px;white-space:normal}
#numv .nm-c td,#numv .nm-c th{border:1px solid #B5B1AA;padding:3px 6px;vertical-align:top;min-width:2.5em}
#numv .nm-tw{overflow-x:auto;max-width:100%}
#numv .nm-c img{max-width:100%;height:auto;vertical-align:top;margin:2px 0}
#numv .nm-c ul,#numv .nm-c ol{margin:2px 0;padding-left:1.6em;white-space:normal}
#numv .nm-c li{white-space:normal}#numv .nm-c li>p{margin:0}#numv .nm-c li:has(>ul:first-child,>ol:first-child){list-style:none}   /* 10-22 글머리 기호 쓸 때 갑자기 줄이 바뀌고 줄 간격이 생기던 것(li 안 줄바꿈 글자·문단 여백) · 안쪽 목록만 든 줄은 JBL처럼 기호 없음 */
#numv .nm-tb .lsi{font-size:12px;font-weight:700;letter-spacing:-.5px}
#numv .nm-c img.nm-isel{outline:2px solid var(--acc,var(--brand,#1A1815));outline-offset:1px}#numv .nm-irh{position:fixed;left:0;top:0;width:14px;height:14px;border-radius:3px;background:#fff;border:2px solid var(--acc,var(--brand,#1A1815));box-shadow:0 1px 3px rgba(0,0,0,.25);cursor:nwse-resize;z-index:58;touch-action:none}
#numv .nm-s .nm-c{cursor:text;border-radius:4px;transition:background .15s;margin:0 -4px;padding:0 4px}
#numv .nm-s .nm-c:not([contenteditable=true]):hover{background:#FBF5E6}
#numv .nm-ph{color:#706C65;font-weight:400}
#numv.hideA .nm-it:not(.revA) .nm-a .nm-c,#numv.hideS .nm-it:not(.revS) .nm-s .nm-c{filter:blur(7px);opacity:.55;user-select:none;cursor:pointer;transition:filter .15s}
#numv.hideA .nm-it:not(.revA) .nm-a .nm-lab::after,#numv.hideS .nm-it:not(.revS) .nm-s .nm-lab::after{content:'가림 · 눌러서 보기';font-weight:600;color:#7A5300;margin-left:auto;letter-spacing:0}
@media (prefers-reduced-motion:reduce){#numv .nm-c,#numv .nm-edb{transition:none}}
#numv .nm-note{font-size:12px;color:#706C65;margin:6px 0 0 var(--nmind);white-space:pre-wrap;overflow-wrap:anywhere}
#numv [contenteditable=true]{background:#FFFFFF;outline:1.5px solid #E8C766;outline-offset:3px;border-radius:3px;cursor:text}
#numv .nm-tb{position:fixed;left:0;top:0;z-index:58;display:flex;align-items:center;gap:0;background:rgba(255,255,255,.9);-webkit-backdrop-filter:saturate(1.5) blur(10px);backdrop-filter:saturate(1.5) blur(10px);color:#2A2723;border:1px solid rgba(31,29,26,.12);border-radius:6px;padding:1px;height:24px;box-sizing:border-box;box-shadow:0 2px 8px rgba(31,29,26,.12),0 1px 2px rgba(31,29,26,.06);visibility:hidden;will-change:transform}
#numv .nm-tb button{border:0;background:transparent;color:#393734;border-radius:4px;min-width:20px;height:20px;padding:0 4px;font-family:inherit;font-size:11.5px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
#numv .nm-tb button:hover,#numv .nm-tb button:focus-visible,#numv .nm-tb button.on{background:rgba(31,29,26,.08)}
#numv .nm-tb .fcA{border-bottom:2px solid #E5484D;line-height:1.05;font-weight:700}
#numv .nm-tb i.sep{width:1px;height:11px;background:rgba(31,29,26,.14);margin:0 2px}
#numv .nm-tb .done{color:var(--brand,#1A1815);font-weight:800;font-size:12px}
@media (pointer:coarse){#numv .nm-tb{height:30px;padding:2px;border-radius:8px}#numv .nm-tb button{min-width:26px;height:24px;padding:0 6px;font-size:13px}}
@media (pointer:coarse){#numv .nm-jbb,#numv .nm-lcb,#numv .nm-edb,#numv .nm-lnk{min-height:32px;display:inline-flex;align-items:center;padding-left:8px;padding-right:8px}}   /* 10-25 점검 C9 폰 누름 칸 21px → 32px */
@media (max-width:600px){#numv .nm-qt{white-space:normal}}   /* 10-25 점검 C12 폰 연도 태그가 넘쳐 교수 이름이 잘리던 것 */
#numv .nm-tb .done:hover{background:rgba(15,92,90,.1)}
#numv .nm-pal{position:fixed;z-index:59;background:#fff;color:#1A1815;border:1px solid #D8D4CE;border-radius:8px;padding:6px;display:flex;flex-wrap:wrap;gap:4px;width:176px;box-shadow:0 6px 20px rgba(0,0,0,.18)}
#numv .nm-pal button{width:26px;height:26px;border-radius:6px;border:1px solid #D8D4CE;cursor:pointer}
#numv .nm-pal .wide{width:100%;height:30px;text-align:left;padding:0 9px;font-family:inherit;font-size:13px;background:#fff;border:0;border-radius:6px;color:#1A1815}
#numv .nm-pal .wide:hover,#numv .nm-pal .wide:focus-visible{background:#F1EEEA}
#numv .nm-pal hr{width:100%;border:0;border-top:1px solid #E9E5DF;margin:2px 0}
#numv .nm-pal.more{width:208px;gap:0;padding:4px}
#numv .nm-pal .hlr{display:flex;align-items:center;gap:4px;padding:4px 6px 5px;width:100%}#numv .nm-pal .hlr span{font-size:12.5px;color:#706C65;margin-right:auto}#numv .nm-pal .hlr button{width:20px;height:20px;border-radius:5px}#numv .nm-pal .hlr .x{background:#fff;font-size:10px;color:#706C65;line-height:1}
#numv .nm-pal.more small{color:#706C65;font-size:11.5px;margin-left:4px}
#numv .nm-menu{position:absolute;z-index:40;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:4px;min-width:220px;max-width:min(320px,92vw);max-height:70vh;overflow:auto;box-shadow:0 8px 28px rgba(0,0,0,.18)}
#numv .nm-menu button{display:block;width:100%;text-align:left;border:0;background:none;color:inherit;padding:8px 10px;border-radius:7px;font-family:inherit;font-size:14px;cursor:pointer;min-height:36px}
#numv .nm-menu button:hover,#numv .nm-menu button:focus-visible{background:var(--tint,#F1EEEA)}
#numv .nm-menu hr{border:0;border-top:1px solid var(--line);margin:4px 0}
#numv .nm-menu .warn{color:#B3261E}
#numv .nm-chip{display:inline-block;border:1px solid #E0DCD7;border-radius:999px;padding:0 7px;line-height:19px;font-size:12px;color:#393734;background:#FAF8F4;white-space:nowrap}
#numv .nm-chip.yr{border-color:transparent;background:#FFF4D6;color:#7A5300;font-weight:600}
#numv .nm-chip.bm{border-color:#EBD08A;background:#FFF6D9;color:#7A5300;font-weight:700}#numv .nm-bm{font-size:13px;color:#B07A00;line-height:21px;padding:0 1px;cursor:help}
#numv .nm-chip.k-jb{border-color:transparent;background:#F4F1ED;color:#393734}#numv .nm-chip.k-pred{border-color:#E8D9C1;background:#F7F4EF;color:#6B4A12}#numv .nm-chip.k-seed,#numv .nm-chip.k-word{border-color:#C8DFD3;background:#EFF7F2;color:#1E5A3B}
#numv .nm-chip.s0{color:#706C65}#numv .nm-chip.s1{color:#7A5300;border-color:#EBD7A8;background:#FFF8E6}#numv .nm-chip.s2{color:#1E6B3F;border-color:#B9DCC5;background:#EDF8F1;font-weight:700}
#numv .nm-chip.rv{color:#9A3412;border-color:#F0C9B0;background:#FAF8F4}
#numv .nm-chip.pr{font-weight:700}#numv .nm-chip.pr.p3,#numv .nm-prt.p3{background:#FBE4E1;color:#8A1C14;border-color:#E9B8B2}#numv .nm-chip.pr.p2,#numv .nm-prt.p2{background:#FFF0D1;color:#6B4500;border-color:#E8C987}#numv .nm-chip.pr.p1,#numv .nm-prt.p1{background:#F1EEEA;color:#57534D;border-color:#D8D4CE}
#numv .nm-chip.fig{border-color:#D8D4CE;color:#393734}
#numv .nm-prt{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:20px;padding:0 5px;border:1px solid;border-radius:6px;font-size:11.5px;font-weight:700;line-height:1;margin-right:4px;cursor:help;user-select:none;-webkit-user-select:none}
#numv .nm-iwhy{grid-column:2/-1;font-size:12.5px;color:#393734;background:#FAF8F4;border:1px solid #E9E5DF;border-radius:6px;padding:3px 8px;margin-top:3px;line-height:1.5}#numv .nm-iwhy b{margin-right:5px;color:#1A1815}#numv .nm-iwhy .nm-iwy{color:#706C65}
#numv .nm-ivb.on{border-color:#89857F;color:#1A1815}
#numv .nm-c img[data-lecimg]:not([src]){background:#F1EEEA;border-radius:6px}#numv .nm-c img[data-lecimg]:not([src]):not([height]){min-height:80px;min-width:160px}   /* S3 강의 그림을 받는 동안 자리(폭·높이가 있으면 그 비율로) */
#numv .nm-det{margin:10px 0 0 var(--nmind);padding:10px 12px;border:1px solid #E0DCD7;border-radius:6px;background:#FFFFFF;font-size:13.5px;display:grid;gap:8px}
#numv .nm-det label{display:grid;grid-template-columns:7.5em 1fr;gap:8px;align-items:center}
#numv .nm-det input,#numv .nm-det textarea{font:inherit;padding:5px 8px;border:1px solid #D8D4CE;border-radius:6px;background:#fff;color:#1A1815;min-height:32px}#numv .nm-det textarea{resize:vertical;font-size:13px;line-height:1.5}#numv .nm-det label:has(textarea){align-items:start}
#numv .nm-det ul{margin:0;padding-left:1.2em}#numv .nm-det li{margin:2px 0}
#numv .nm-det .row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
#numv .nm-empty{padding:34px 10px;color:#706C65;text-align:center;font-size:14.5px;line-height:1.6}
#numv .nm-empty .row{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:14px 0 10px}
#numv .nm-empty small{color:#706C65;font-size:12.5px}
#numv .nm-hid{margin:20px 0 0;font-size:13.5px;color:#706C65}
#numv .nm-hid summary{cursor:pointer;padding:6px 0}
#numv .nm-hid .row{display:flex;gap:8px;align-items:center;padding:4px 0;border-bottom:1px dashed #E0DCD7}
#numv .nm-ov{position:fixed;inset:0;z-index:60;background:rgba(20,18,15,.45);display:flex;align-items:flex-start;justify-content:center;padding:4vh 12px;overflow:auto}
#numv .nm-dlg{position:relative;background:var(--card);color:var(--ink);border-radius:12px;width:min(1100px,100%);box-shadow:0 18px 60px rgba(0,0,0,.3);display:flex;flex-direction:column}
#numv .nm-dlg>header{display:flex;align-items:center;gap:10px;padding:14px 16px 10px;border-bottom:1px solid var(--line)}
#numv .nm-dlg>header h3{margin:0;font-size:17px;font-family:inherit}
#numv .nm-dlg>header .x{margin-left:auto}
#numv .nm-dlg .bd{padding:12px 16px;display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
#numv .nm-dlg>footer{position:sticky;bottom:0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:10px 16px;border-top:1px solid var(--line);background:var(--card);border-radius:0 0 12px 12px}
#numv .nm-dlg select,#numv .nm-dlg input[type=text],#numv .nm-dlg input[type=search]{font:inherit;font-size:14px;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);min-height:34px;max-width:100%}
#numv .nm-dlg .flt{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center}
#numv .nm-ilist{border:1px solid var(--line);border-radius:8px;max-height:56vh;overflow:auto;background:#fff;color:#1A1815}
#numv .nm-irow{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:8px;align-items:start;padding:8px 10px;border-bottom:1px solid #E9E5DF;content-visibility:auto;contain-intrinsic-size:auto 64px}
#numv .nm-irow input{width:18px;height:18px;margin-top:2px}
#numv .nm-irow .t{font-size:14px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
#numv .nm-irow .m{display:flex;flex-wrap:wrap;gap:4px;margin:3px 0 0;font-size:12px;align-items:center}
#numv .nm-irow.dup{background:#F7F4EF}#numv .nm-irow.dup .t{color:#706C65}
#numv .nm-irow .add{font-size:12.5px;padding:3px 9px;min-height:30px}
#numv .nm-irow .m>.nm-chip,#numv .nm-irow .m>.nm-ivb{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;vertical-align:top}   /* 12-10 폰에서 긴 강의 이름 칩이 행 밖으로 잘리던 것 — 줄을 넘기고, 한 칩이 줄보다 길면 말줄임(전체 글 = 마우스 title) */
#numv .nm-irow .t[data-iview]{cursor:pointer}#numv .nm-irow .t[data-iview]:hover{color:var(--acc,var(--brand,#1A1815))}#numv .nm-irow.open .t{-webkit-line-clamp:unset;display:block}
#numv .nm-ivb{border:1px solid transparent;background:#F4F1ED;color:#393734;border-radius:999px;font-family:inherit;font-size:12px;font-weight:600;line-height:19px;padding:0 8px;cursor:pointer}
#numv .nm-ians{margin:0 10px 8px 46px;padding:6px 10px 8px;border:1px solid #E0DCD7;border-radius:6px;background:#FFFFFF;font-size:13.5px}#numv .nm-ians>b{display:block;font-size:11px;color:#706C65;margin:0 0 2px}#numv .nm-ians .nm-c{font-size:13.5px;line-height:1.55}
#numv .nm-fld{display:grid;gap:4px}#numv .nm-fld>span{font-size:12.5px;font-weight:700;color:var(--sub)}
#numv .nm-rich{border:1px solid #D8D4CE;border-radius:6px;background:#fff;color:#1A1815;padding:6px 8px;min-height:3.2em;font-size:14.5px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}
#numv .nm-rich[contenteditable=true]{outline:0}#numv .nm-rich:focus{border-color:#E8C766;box-shadow:0 0 0 2px rgba(232,199,102,.35)}
#numv .nm-rich p{margin:0}#numv .nm-rich img{max-width:100%;height:auto}#numv .nm-rich td{border:1px solid #B5B1AA;padding:3px 6px}#numv .nm-rich table{border-collapse:collapse}
#numv .nm-g2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
#numv .nm-si .nm-sbadge{flex:0 0 auto;min-width:20px;padding:0 6px;border-radius:999px;background:#F0EDE9;color:#393734;font-size:11.5px;font-weight:700;line-height:18px;text-align:center}
#numv .nm-lnote{font-size:13px;color:var(--sub);line-height:1.55}#numv .nm-lmeta{font-size:12.5px;color:var(--sub)}
#numv .nm-lrow{grid-template-columns:28px minmax(0,1fr) auto}#numv .nm-lico{display:grid;place-items:center;width:24px;height:24px;margin-top:1px}#numv .nm-lico svg{width:20px;height:20px;fill:none;stroke:#5B5853;stroke-width:1.4}
#numv .nm-lrow .t{font-weight:700;cursor:pointer}#numv .nm-lpath{font-size:11.5px;color:#8A867F;overflow-wrap:anywhere;margin-top:2px}
#numv .nm-lbt{display:flex;flex-direction:column;gap:4px;align-items:stretch}
#numv .nm-lsech{position:sticky;top:0;z-index:2;padding:6px 10px;background:#F4F1ED;border-bottom:1px solid #E0DCD7;font-size:12.5px;font-weight:700;color:#393734}#numv .nm-lsech small{font-weight:400;color:#706C65}
#numv .nm-lother>summary{padding:8px 10px;cursor:pointer;font-size:13px;font-weight:700;color:#393734;border-bottom:1px solid #E9E5DF}#numv .nm-lother>summary small{font-weight:400;color:#706C65}
#numv .nm-lsec{position:sticky;top:0;z-index:2;display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:8px;align-items:center;padding:7px 10px;background:#F7F4EF;border-bottom:1px solid #E0DCD7}
#numv .nm-lsec input[type=checkbox]{width:18px;height:18px}#numv .nm-lsec .lt{min-width:0;display:grid;gap:1px}#numv .nm-lsec .lt b{font-size:14px;overflow-wrap:anywhere}#numv .nm-lsec .lt small{font-size:12px;color:#5B5853}
#numv .nm-llec{display:flex;align-items:center;gap:6px;font-size:12px;color:#5B5853}#numv .nm-llec select{max-width:240px;min-height:30px;padding:3px 6px;font-size:13px}
#numv .nm-lchk{display:inline-flex;align-items:center;gap:5px;font-size:13px;color:var(--ink);white-space:nowrap}#numv .nm-lchk input{width:16px;height:16px}
#numv .nm-chip.pri{border-color:#CFCAC3;background:#F4F1ED;color:#1A1815;font-weight:700}
#numv .nm-ovp{grid-column:1/-1;margin:0 10px 8px 46px;display:grid;grid-template-columns:minmax(0,1fr);gap:6px;min-width:0}#numv .nm-ovp .nm-body{margin-left:0;background:#fff}#numv .nm-ovp .nm-col{min-width:0;padding:6px 10px 8px;display:grid;grid-template-columns:minmax(0,1fr);gap:3px;align-content:start}#numv .nm-ovp .nm-col+.nm-col{border-left:1px solid #E0DCD7}
#numv .nm-ovp .nm-c{font-size:13.5px;line-height:1.55;max-height:240px;overflow:auto;overflow-wrap:anywhere}#numv .nm-ovp .nm-lab{font-size:11px;color:#706C65;font-weight:700;margin:2px 0 0}#numv .nm-ovp .m{display:flex;flex-wrap:wrap;gap:4px;margin-top:3px;font-size:12px}
#numv .nm-ovp .nm-chip{white-space:normal;max-width:100%;overflow-wrap:anywhere}#numv .nm-ovn{font-size:12.5px;color:#5B5853;line-height:1.5}#numv .nm-ovb{display:flex;flex-wrap:wrap;gap:6px;align-items:center}#numv .nm-ovb .nm-ovmg{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;font-size:12.5px;color:#393734;width:100%}#numv .nm-ovb .nm-ovmg select{min-height:30px;padding:2px 6px;font-size:13px}
#numv .nm-ovr{border-bottom:1px solid #E9E5DF}#numv .nm-ovr .nm-irow{border-bottom:0;grid-template-columns:minmax(0,1fr) auto}#numv .nm-ovr .nm-irow .t{-webkit-line-clamp:1}#numv .nm-ovr.on .nm-irow .t{-webkit-line-clamp:unset;display:block}#numv .nm-ovr .nm-ovp{margin-left:10px}
#numv .nm-ovx{font-size:12px;color:#706C65}
@media (max-width:640px){#numv .nm-ovp{margin-left:10px}#numv .nm-ovp .nm-body{grid-template-columns:minmax(0,1fr)}#numv .nm-ovp .nm-col+.nm-col{border-left:0;border-top:1px solid #E0DCD7}#numv .nm-ovr .nm-irow{grid-template-columns:minmax(0,1fr)}}
@media (max-width:640px){#numv .nm-lsec{grid-template-columns:28px minmax(0,1fr)}#numv .nm-llec{grid-column:2}#numv .nm-llec select{max-width:100%}#numv .nm-lrow{grid-template-columns:28px minmax(0,1fr)}#numv .nm-lbt{grid-column:2;flex-direction:row;flex-wrap:wrap}}
#numv .nm-prev{border:1px solid #E0DCD7;border-radius:6px;padding:8px 10px;background:#fff;color:#1A1815;margin:4px 0 0}
#numv .nm-prev .nm-body{margin-left:0}#numv .nm-prev .nm-note{margin-left:0}
#numv .nm-warn{color:#B45309;font-size:13px}
#numv .nm-prog{font-size:14px;color:var(--sub);padding:40px 20px;text-align:center}
#numv .nm-lecin{font:inherit;font-size:14px;padding:4px 8px;border:1px solid #D8D4CE;border-radius:6px;min-width:12em}
#numv .nm-rads{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}
#numv .nm-rad{display:inline-flex;align-items:center;gap:6px;font-size:14px;cursor:pointer;min-height:32px}#numv .nm-rad.off{color:var(--faint,#89857F);cursor:default}#numv .nm-rad small{color:var(--sub);font-variant-numeric:tabular-nums}#numv .nm-rad input{width:17px;height:17px;margin:0}
#numv .nm-radl{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0}
#numv .nm-dlg .nm-radl select{min-height:32px;max-width:min(300px,70vw);font-size:13.5px;padding:2px 6px}
#numv .nm-chk{display:flex;align-items:center;gap:8px;font-size:14px;cursor:pointer}#numv .nm-chk input{width:17px;height:17px;margin:0}#numv .nm-chk small{color:var(--sub)}
#numv .nm-xsum{font-size:14px;line-height:1.6;padding:9px 12px;border-radius:8px;background:var(--tint,#F1EEEA)}#numv .nm-xsum small{color:var(--sub)}
#numv .nm-xparts{display:grid;gap:6px}
#numv .nm-xpart{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:7px 10px;border:1px solid var(--line);border-radius:8px;font-size:13.5px}
#numv .nm-how{font-size:13.5px;color:var(--sub)}#numv .nm-how summary{cursor:pointer;font-weight:600}#numv .nm-how ol{margin:6px 0 0;padding-left:1.4em;line-height:1.6}
#numv .nm-sub{font-size:12.5px;color:var(--sub);line-height:1.5}
#numv .nm-dlg textarea{font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;width:100%;border:1px solid var(--line);border-radius:8px;padding:8px;background:var(--surface,#fff);color:var(--ink);resize:vertical}
#numv .nm-atabs{display:flex;flex-wrap:wrap;gap:4px}
#numv .nm-atabs button{border:1px solid var(--line);background:var(--surface,#fff);color:var(--ink);border-radius:999px;padding:0 11px;height:30px;font:inherit;font-size:12.5px;cursor:pointer}#numv .nm-atabs button.on{background:var(--brand-w,#F1EEEA);border-color:var(--brand-l,#D8D4CE);color:var(--brand,#1A1815)}#numv .nm-atabs button:disabled{opacity:.45;cursor:default}#numv .nm-atabs .nm-aall{margin-left:auto;border-style:dashed}
#numv .nm-airow{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:8px;align-items:start;padding:8px 10px;border-bottom:1px solid #E9E5DF}
#numv .nm-airow input{width:18px;height:18px;margin-top:2px}
#numv .nm-airow .q{font-size:14px;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;overflow-wrap:anywhere}
#numv .nm-airow .m{display:flex;flex-wrap:wrap;gap:6px;margin-top:3px;font-size:12px;color:#706C65;align-items:center}
#numv .nm-aik{display:inline-block;border-radius:999px;padding:0 8px;line-height:20px;font-size:12px;font-weight:600;border:1px solid #E0DCD7;white-space:nowrap}
#numv .nm-aik.ok{color:#1E6B3F;border-color:#B9DCC5;background:#EDF8F1}#numv .nm-aik.warn{color:#7A5300;border-color:#EBD7A8;background:#FFF8E6}#numv .nm-aik.bad{color:#9A3412;border-color:#F0C9B0;background:#FAF8F4}#numv .nm-aik.mute{color:#706C65;background:#F7F4EF}
#numv .nm-cmp{display:grid;grid-template-columns:1fr 1fr;border:1px solid #E0DCD7;border-radius:6px;margin:0 10px 10px 46px;background:#fff;color:#1A1815}
#numv .nm-cmp section{padding:6px 10px 8px;min-width:0}#numv .nm-cmp section+section{border-left:1px solid #E0DCD7;background:#F7FBF4}
#numv .nm-cmp b{display:block;font-size:11px;color:#706C65;margin:0 0 2px}
#numv .nm-cmp .nm-c{font-size:13.5px}
@container nmm (max-width:940px){
 #numv .nm-vbtn{display:inline-flex}
 #numv .nm-vopt{display:none;position:absolute;right:28px;top:calc(100% - 4px);z-index:30;flex-direction:column;align-items:stretch;gap:8px;background:var(--card,#fff);border:1px solid var(--line);border-radius:12px;box-shadow:0 12px 36px rgba(0,0,0,.16);padding:10px;width:min(300px,calc(100vw - 24px))}
 #numv .nm-vopt.open{display:flex}
 #numv .nm-vopt .nm-seg{width:100%}#numv .nm-vopt .nm-seg button{flex:1}
 #numv .nm-vopt .nm-sel{justify-content:center;border-color:var(--line)}
}
@container nmm (max-width:640px){
 #numv .nm-doc{padding:0 14px 28px}
 #numv:not(.rv) .nm-it{--nmg:14px}
 #numv .nm-body{grid-template-columns:minmax(0,1fr);margin-left:0}
 #numv .nm-col+.nm-col{border-left:0;border-top:1px solid #E0DCD7}
 #numv .nm-s{border-radius:0 0 6px 6px}
 #numv .nm-note,#numv .nm-det{margin-left:0}
 #numv .nm-h{display:grid;grid-template-columns:auto auto minmax(0,1fr) auto;column-gap:6px;row-gap:3px}
 #numv .nm-ck{grid-column:1;grid-row:1}#numv .nm-no{grid-column:2;grid-row:1;min-width:0}#numv .nm-q{grid-column:3;grid-row:1}#numv .nm-more{grid-column:4;grid-row:1}
 #numv .nm-tags{grid-column:3;grid-row:2;justify-content:flex-start;max-width:none;padding-top:0}
 #numv .nm-tags:empty{display:none}
 #numv .nm-q>.nm-edb{display:none}
 #numv .nm-g2{grid-template-columns:1fr}
}
@media (max-width:860px){
 #numv{grid-template-columns:minmax(0,1fr)}
 #numv .nm-side{position:fixed;top:var(--toph,52px);bottom:0;left:0;height:auto;align-self:stretch;width:min(300px,86vw);transform:translateX(-102%);visibility:hidden;transition:transform .2s,visibility .2s;z-index:62;box-shadow:6px 0 26px rgba(0,0,0,.18)}
 #numv.sideo .nm-side{transform:none;visibility:visible}
 #numv.sideo .nm-sbg{display:block;position:fixed;left:0;right:0;bottom:0;top:var(--toph,52px);background:rgba(18,16,13,.38);z-index:61}
 #numv .nm-fold::before{content:'✕'}
 #numv .nm-main{grid-column:1;padding:0 12px 100px}
 #numv .nm-stick{margin:0 -12px;padding:8px 12px 6px}
 #numv .nm-si{min-height:42px}
 #numv .nm-fpan,#numv .nm-vopt{right:12px}
 #numv .nm-fpan{left:12px;width:auto;grid-template-columns:5.6em minmax(0,1fr)}
 #numv .nm-tbtn span{display:none}#numv .nm-tbtn{padding:0 9px}
 #numv .nm-save{position:absolute;right:12px;top:100%;min-width:0;font-size:11px;pointer-events:none;background:var(--bg,#F7F4EF);padding:0 4px;border-radius:4px}
 #numv .nm-save:not(.ok):not(.ing):not(.bad){display:none}
 #numv .nm-top{right:14px;bottom:16px}
 #numv .nm-doc{border-radius:0;border-left:0;border-right:0;margin:0 -12px}
 #numv .nm-irow{grid-template-columns:24px minmax(0,1fr)}#numv .nm-irow .add{grid-column:2;justify-self:start}#numv .nm-ians{margin-left:10px}
 #numv .nm-dlg{border-radius:10px}
 #numv .nm-ov{padding:8px}#numv .nm-dlg{max-height:calc(100vh - 16px);max-height:calc(100dvh - 16px)}#numv .nm-dlg .bd{overflow:auto;min-height:0;flex:1 1 auto}#numv .nm-dlg .nm-ilist{max-height:none;overflow:visible}   /* 10-25 점검 C6 폰 불러오기 창이 화면보다 커서 바닥 줄이 목록을 가리던 것 — 창은 화면 안, 몸통만 스크롤 */
 #numv .nm-cmp{grid-template-columns:1fr;margin-left:10px}#numv .nm-cmp section+section{border-left:0;border-top:1px solid #E0DCD7}
 #numv .nm-airow{grid-template-columns:24px minmax(0,1fr) auto}
}
/* 넘버링 복습(10-11) */
#numv .nm-app{display:flex;gap:2px;padding:3px;margin:0 0 6px;border-radius:9px;background:#F1EEEA;flex:none}
#numv .nm-app button{flex:1 1 0;min-width:0;border:0;background:none;border-radius:7px;font:inherit;font-size:13px;font-weight:600;color:#706C65;padding:6px 4px;cursor:pointer;white-space:nowrap}
#numv .nm-app button.on{background:#fff;color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.1)}
#numv .nm-app button:not(.on):hover{color:var(--ink)}
#numv .nm-rail.on{background:var(--tint,#F1EEEA);color:var(--acc,var(--brand,#1A1815))}
#numv .nm-rses{font-size:12.5px;color:var(--sub);line-height:1.6;padding:2px 10px 6px;flex:none}#numv .nm-rses b{color:var(--ink)}#numv .nm-rses i,#numv .nm-mkc i,#numv .nm-hrow i{font-style:normal}
#numv i.m0,#numv b.m0{color:#B3261E}#numv i.m1,#numv b.m1{color:#7A5300}#numv i.m2,#numv b.m2{color:#1E6B3F}
#numv .nm-lnk{border:0;background:none;color:var(--acc,var(--brand,#1A1815));font:inherit;font-size:12.5px;cursor:pointer;padding:2px 4px;text-decoration:underline;text-underline-offset:2px;white-space:nowrap}
#numv .nm-btn.sm{min-height:28px;font-size:12.5px;padding:0 10px}
#numv.rv .nm-body{position:relative;grid-template-columns:var(--wa,45%) minmax(0,1fr)}
#numv.rv.rvw .nm-body{grid-template-columns:var(--wa,34%) var(--ws,33%) minmax(0,1fr)}
#numv .nm-rz{display:none}
#numv.rv .nm-rz{display:block;position:absolute;top:0;bottom:0;left:calc(var(--wa,45%) - 6px);width:12px;cursor:col-resize;z-index:3;touch-action:none}
#numv.rv.rvw .nm-rz{left:calc(var(--wa,34%) - 6px)}#numv.rv.rvw .nm-rz.r2{left:calc(var(--wa,34%) + var(--ws,33%) - 6px)}
#numv.rv .nm-rz::after{content:'';position:absolute;left:5px;top:4px;bottom:4px;width:2px;border-radius:1px;background:transparent;transition:background .12s}
#numv.rv .nm-rz:hover::after,#numv.rv .nm-rz.drag::after{background:var(--acc,var(--brand,#1A1815))}
#numv.rzing,#numv.rzing *{cursor:col-resize!important;user-select:none}
#numv .nm-w{background:#F7FAFD;border-radius:0 6px 6px 0}#numv.rvw .nm-s{border-radius:0}
#numv .nm-lab small{font-weight:500;color:#706C65;letter-spacing:0;margin-left:6px}
#numv .nm-wt{display:block;width:100%;box-sizing:border-box;min-height:5.4em;border:1px solid #D5DDE6;border-radius:6px;background:#fff;color:#1A1815;font:inherit;font-size:14px;line-height:1.6;padding:6px 8px;resize:vertical;overflow:hidden;white-space:pre-wrap;overflow-wrap:anywhere}
#numv .nm-wt:focus{outline:0;border-color:#5B8DB8;box-shadow:0 0 0 2px rgba(91,141,184,.2)}
#numv .nm-wt.big{min-height:220px;height:calc(100vh - 250px);max-height:760px;overflow:auto}
#numv .nm-eye{border:1px solid #E0DCD7;background:#fff;color:#706C65;border-radius:5px;font-family:inherit;font-size:11px;font-weight:500;line-height:18px;padding:0 6px;cursor:pointer;letter-spacing:0}
#numv .nm-eye::after{content:'가리기'}#numv .nm-it.hA .nm-a .nm-eye::after,#numv .nm-it.hS .nm-s .nm-eye::after{content:'보기'}
#numv .nm-it.hA .nm-a .nm-c,#numv .nm-it.hS .nm-s .nm-c{filter:blur(7px);opacity:.5;user-select:none;cursor:pointer}
#numv .nm-it.hA .nm-a .nm-lab::after,#numv .nm-it.hS .nm-s .nm-lab::after{content:'눌러서 보기';margin-left:auto;font-weight:600;color:#7A5300;letter-spacing:0}
#numv.rv .nm-a .nm-c,#numv.rv .nm-s .nm-c{cursor:default}#numv.rv .nm-s .nm-c:not([contenteditable=true]):hover{background:none}
#numv .nm-rf{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;margin:6px 0 0 var(--nmind);font-size:11.5px;color:var(--sub)}
#numv .nm-rf .nm-mks{border-radius:6px}#numv .nm-rf .nm-mks button{height:22px;padding:0 8px;font-size:11.5px;font-weight:600}
#numv .nm-rf .nm-pm{font-size:11px}#numv .nm-rf .nm-lnk,#numv .nm-crf .nm-lnk{font-size:11px;color:#706C65;padding:1px 3px;text-decoration-color:#D8D4CE}#numv .nm-rf .nm-lnk:hover,#numv .nm-crf .nm-lnk:hover{color:var(--acc,var(--brand,#1A1815))}
@media (pointer:coarse){#numv .nm-rf .nm-mks button{height:28px;padding:0 10px}}
#numv .nm-mks{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff;flex:none}
#numv .nm-mks button{border:0;background:none;font:inherit;font-size:12.5px;font-weight:600;color:#57534D;padding:0 11px;height:28px;cursor:pointer;white-space:nowrap}
#numv .nm-mks button+button{border-left:1px solid var(--line)}
#numv .nm-mks button:hover{background:var(--tint,#F1EEEA)}
#numv .nm-mks button.m0.on{background:#FDECEA;color:#B3261E}#numv .nm-mks button.m1.on{background:#FFF4D6;color:#7A5300}#numv .nm-mks button.m2.on{background:#E6F4EA;color:#1E6B3F}
#numv .nm-pm{font-size:12px;color:#706C65;white-space:nowrap}#numv .nm-pm.m0{color:#B3261E}#numv .nm-pm.m1{color:#7A5300}#numv .nm-pm.m2{color:#1E6B3F}
#numv.rv .nm-it.mk0 .nm-no{color:#B3261E}#numv.rv .nm-it.mk1 .nm-no{color:#7A5300}#numv.rv .nm-it.mk2 .nm-no{color:#1E6B3F}
#numv .nm-hist{margin:8px 0 0 var(--nmind);padding:8px 12px;border:1px solid #E0DCD7;border-radius:6px;background:#FFFFFF;color:#1A1815;font-size:13px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:12px}
#numv .nm-hist ul{margin:4px 0 0;padding-left:1.1em}#numv .nm-hist li{margin:1px 0}#numv .nm-hist .k{font-size:11.5px;color:#706C65}
#numv .nm-pw{border-left:3px solid #D8D4CE;padding:2px 8px;margin:6px 0}#numv .nm-pw b{font-size:11.5px;color:#706C65;font-weight:600}#numv .nm-pw div{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px;line-height:1.55}
#numv .nm-mkc i{margin-left:4px}
#numv .nm-info .nm-btn.sm{margin-left:auto}
#numv .nm-cardv{display:grid;grid-template-columns:minmax(0,var(--wc,56%)) 14px minmax(0,1fr);column-gap:6px;row-gap:12px;align-items:start;margin-top:2px}
#numv .nm-cardv.nowr{grid-template-columns:minmax(0,1fr)}
#numv .nm-cardv>.nm-crf0,#numv .nm-cardv>.nm-hist{grid-column:1/-1}
#numv .nm-crz{align-self:stretch;position:relative;cursor:col-resize;touch-action:none;min-height:120px}#numv .nm-crz::after{content:'';position:absolute;left:6px;top:0;bottom:0;width:2px;border-radius:1px;background:#E0DCD7;transition:background .12s}#numv .nm-crz:hover::after,#numv .nm-crz.drag::after{background:var(--acc,var(--brand,#1A1815))}
#numv .nm-cpos{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12.5px;color:var(--sub);margin:0 0 6px}#numv .nm-cpos b{font-size:15px;color:var(--ink);font-variant-numeric:tabular-nums}#numv .nm-cpos .lt{margin-left:6px;max-width:22em;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#numv .nm-card{position:relative;background:#fff;color:#1A1815;border:1px solid var(--line);border-top:4px solid #D8D4CE;border-radius:12px;box-shadow:0 2px 10px rgba(31,29,26,.06);padding:10px 16px 12px;min-height:150px;cursor:pointer;display:flex;flex-direction:column;outline:none;transition:box-shadow .12s}
#numv .nm-card:focus-visible{box-shadow:0 0 0 3px rgba(15,92,90,.25)}
#numv .nm-card.back{background:#FFFFFF;border-color:#E8DCB8;border-top-color:#E8C766}
#numv .nm-card.mk0{border-top-color:#E5A49C}#numv .nm-card.mk1{border-top-color:#E8C766}#numv .nm-card.mk2{border-top-color:#8CC8A0}
#numv .nm-cfh{display:flex;align-items:center;gap:8px;margin:0 0 6px;min-height:22px}#numv .nm-cft{font-size:11.5px;font-weight:700;color:#706C65;letter-spacing:.03em}
#numv .nm-cfh .nm-edb{opacity:1;margin-left:auto}
#numv .nm-cq{font-size:13px;color:#706C65;border-bottom:1px dashed #E0DCD7;padding:0 0 6px;margin:0 0 8px;line-height:1.5}
#numv .nm-cfc{flex:1 1 auto;font-size:15.5px;line-height:1.72;cursor:inherit}
#numv .nm-card:not(.back) .nm-cfc[data-f=q]{font-weight:650;font-size:16.5px}
#numv .nm-cctl{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 10px;margin:8px 0 0}
#numv .nm-cnav{display:inline-flex;gap:4px}#numv .nm-cnav .nm-btn{min-height:28px;padding:0 10px;font-size:12.5px}#numv .nm-cnav .nm-btn.pri{padding:0 14px}
#numv .nm-cmk{display:inline-flex}#numv .nm-cmk .nm-mks button{height:28px;padding:0 10px;font-size:12.5px}
#numv .nm-c3b{border:1px solid var(--line);background:#fff;color:var(--acc,var(--brand,#1A1815));font:inherit;font-size:12.5px;font-weight:600;cursor:pointer;padding:0 10px;height:28px;border-radius:8px;white-space:nowrap}#numv .nm-c3b.on{background:var(--tint,#F1EEEA)}
#numv kbd{font:11px ui-monospace,SFMono-Regular,Menlo,monospace;border:1px solid #D8D4CE;border-bottom-width:2px;border-radius:4px;padding:0 4px;color:#706C65;background:#fff}
#numv .nm-c3{margin:8px 0 0;background:#fff;color:#1A1815;border:1px solid #E0DCD7;border-radius:10px;padding:8px 14px 10px}#numv .nm-c3 .nm-cfc{font-size:14.5px}
#numv .nm-cr{position:sticky;top:calc(var(--toph,52px) + 76px);min-width:0}
#numv .nm-crf{display:flex;gap:6px;margin:4px 0 0}#numv .nm-crf0{justify-content:flex-end;margin:-4px 0 0}
#numv .nm-cr .nm-hist{margin-left:0;grid-template-columns:1fr}
#numv .nm-sum{background:#fff;color:#1A1815;border:1px solid var(--line);border-radius:12px;padding:18px 20px;display:grid;gap:12px;max-width:760px}
#numv .nm-dlg .nm-sum{border:0;padding:0;max-width:none}
#numv .nm-sum h3{margin:0;font-size:18px;font-family:inherit}
#numv .nm-sumc{display:flex;gap:10px;flex-wrap:wrap}#numv .nm-sumc span{border:1px solid var(--line);border-radius:10px;padding:8px 14px;font-size:14px;display:inline-flex;align-items:baseline;gap:6px}#numv .nm-sumc b{font-size:20px;font-variant-numeric:tabular-nums}
#numv .nm-sumc .m0 b{color:#B3261E}#numv .nm-sumc .m1 b{color:#7A5300}#numv .nm-sumc .m2 b{color:#1E6B3F}
#numv .nm-sum .row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
#numv .nm-hrow{border:1px solid var(--line);border-radius:8px;margin:0 0 6px;background:#fff;color:#1A1815}#numv .nm-hrow>summary{cursor:pointer;padding:8px 12px;font-size:13.5px;line-height:1.5}
#numv .nm-hrow .nm-now{color:var(--acc,var(--brand,#1A1815))}
#numv .nm-hbody{padding:0 12px 10px}#numv .nm-hit{border-top:1px solid #E9E5DF;padding:6px 0}#numv .nm-hit .q{font-size:13px;color:#393734;margin-bottom:2px}
@media (min-width:861px){#numv.sidec .nm-app,#numv.sidec .nm-rses{display:none}}
@media (max-width:860px){
 #numv .nm-cardv{grid-template-columns:minmax(0,1fr);gap:10px}#numv .nm-crz{display:none}
 #numv .nm-cr{position:static}#numv .nm-wt.big{height:auto;min-height:150px}
 #numv .nm-card{min-height:150px;padding:10px 14px}
 #numv .nm-cctl{position:sticky;bottom:0;z-index:5;background:var(--bg,#F7F4EF);padding:6px 0 calc(6px + env(safe-area-inset-bottom));margin:6px -12px 0;gap:6px}
 #numv .nm-cnav .nm-btn,#numv .nm-cmk .nm-mks button,#numv .nm-c3b{height:34px;min-height:34px}
 #numv .nm-rvw button{padding:0 9px}
}
@container nmm (max-width:640px){
 #numv.rv .nm-body,#numv.rv.rvw .nm-body{grid-template-columns:minmax(0,1fr)}
 #numv.rv .nm-rz{display:none}
 #numv .nm-w{border-radius:0 0 6px 6px}#numv.rvw .nm-s{border-radius:0}
 #numv .nm-rf,#numv .nm-hist{margin-left:0}#numv .nm-hist{grid-template-columns:1fr}
}
@media print{#numv{display:block}#numv .nm-side,#numv .nm-stick,#numv .nm-info,#numv .nm-edb,#numv .nm-more,#numv .nm-drag{display:none}#numv .nm-it{content-visibility:visible}}
`;
function css() { const o = document.getElementById('nm-css'); if (o && o.dataset.v === H.v) return; if (o) o.remove(); const s = document.createElement('style'); s.id = 'nm-css'; s.dataset.v = H.v; s.textContent = STYLE; document.head.appendChild(s); }

const SORTN = { lec: '강의 순서', own: '사용자 지정 순서', yr: '출제 연도(최근)', freq: '기출 빈도', pr: '우선순위 높은 순(예상)', upd: '최근 수정', st: '제작 상태' };
const PRV = it => { const m = pmGet(it); return (m && PRN[m.pr]) || 0; };
const yrs2 = y => (y || []).slice().sort((a, b) => b - a).map(x => String(x % 100).padStart(2, '0')).join('·');
const NUMLEAD = /^(\s*)\d{1,3}(?:-\d{1,2})?\s*[.)．]\s*(?!\d)/;
const YPAR = /\s*[(（]\s*((?:20)?\d{2}(?:\s*[,，·]\s*(?:20)?\d{2})*)\s*[)）]/g;
function qDisp(it) {   /* 화면에 보이는 문제 글 — 앞머리의 원래 번호('1.')와, 연도 태그와 똑같은 연도만 든 괄호('(23,24)')만 뺌. 저장된 글은 그대로(수정을 누르면 원문 전체) */
  if (it._qd != null) return it._qd;
  const h = disp(it.q); if (!h) return (it._qd = '');
  const t = document.createElement('template'); t.innerHTML = h;
  let root = t.content; for (const n of t.content.childNodes) { if (n.nodeType === 3 && !n.data.trim()) continue; if (n.nodeType === 1 && n.tagName === 'P') root = n; break; }
  const Y = new Set(it.yrs.map(y => y % 100)), w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let first = true;
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    let s = n.data;
    if (first && s.trim()) { s = s.replace(NUMLEAD, '$1'); first = false; }
    if (Y.size) s = s.replace(YPAR, (m, ys) => { const L = ys.split(/[,，·]/).map(x => +x.trim() % 100); return L.length && L.every(y => Y.has(y)) ? '' : m; });
    if (s !== n.data) n.data = s;
  }
  return (it._qd = t.innerHTML);
}
function profBase(it) {   /* 교수 태그(연도별 표가 없을 때) — JB 출처의 교수(여럿이면 모두), 없으면 그 강의 교수 */
  const P = [];
  for (const s of it.src) if (s.t === 'jb' && s.lab) { const m = /·\s*([^·]+)$/.exec(s.lab); const p = m && m[1].trim(); if (p && !P.includes(p)) P.push(p); }
  if (!P.length) { const l = lecOf(it.lec); if (l && l.prof) P.push(l.prof); }
  return P.join('·');
}
/* 10-16 사용자 '출제연도 기준의 교수님 이름을 적었으면 … 강의자료는 같더라도 출제 교수님이 다르면 그걸 알 수 있게 … 출제연도는 가장 최신순(25,23,22)' —
   연도(최근 해 먼저)마다 그 해 출제 교수: JB 출처 문항의 팩 카드 data-yp(subject.py YEAR_PROF) · 없는 해는 profBase · [[교수, [연도…]], …](최근 해부터 이어진 해끼리) */
function profYrs(it) {
  const Y = new Map();
  for (const s of it.src) if (s.t === 'jb' && s.s && s.id) { const m = jbMaps(s.s), v = m && m.yp.get(s.id); if (v) for (const t of v.split(/\s+(?=\d{2}:)/)) { const i = t.indexOf(':'), y = +t.slice(0, i), p = t.slice(i + 1).trim(); if (p && !Y.has(y)) Y.set(y, p); } }
  const base = profBase(it), ys = (it.yrs || []).slice().sort((a, b) => b - a), G = [];
  for (const y of ys) { const p = Y.get(y % 100) || base, g = G[G.length - 1]; if (g && g[0] === p) g[1].push(y); else G.push([p, [y]]); }   /* 이어진 해끼리만 묶음 — 교수가 오갔다 돌아와도 연도는 최근 해 먼저 그대로 */
  if (!G.length && base) G.push([base, []]);
  return G;
}
function profOf(it) { return [...new Set(profYrs(it).map(g => g[0]).filter(Boolean))].join('·'); }   /* 교수(최근 출제 해 순 · 여럿이면 모두) */
function profTagH(it) { const G = profYrs(it).filter(g => g[0]); return G.length > 1 ? G.map(g => `<b>${esc(g[0])}</b> ${esc(yrs2(g[1]))}`).join(' · ') : (G[0] ? `<b>${esc(G[0][0])}</b>` : ''); }   /* 10-16 굵은 교수(해마다 다르면 연도와 묶음) — 복습 카드·인쇄 */
function profTxt(it) { const G = profYrs(it).filter(g => g[0]); return G.length > 1 ? G.map(g => g[0] + ' ' + yrs2(g[1])).join(' · ') : (G[0] ? G[0][0] : ''); }   /* 카드·인쇄 꼬리표 — 해마다 교수가 다르면 '교수 25·24 · 교수 22' */
/* 10-11 사용자 '각 문제의 끝나는 음절 오른쪽에 순서대로 연도 표기, 그리고 교수 이름' — 화면에서만 문제 글 끝에 붙이는 작은 회색 꼬리표(저장 글·인쇄·ChatGPT 내보내기에는 안 들어감 · 고치는 동안은 빠짐)
   10-16 연도는 최근 해 먼저(25·23·22) · 교수는 굵게 · 해마다 출제 교수가 다르면 '25·24 교수 · 22 교수' */
function qTail(it) {
  const G = profYrs(it), any = G.some(g => g[1].length || g[0]); if (!any) return '';
  const one = G.length === 1, ti = [it.yrs.length ? '출제 연도 ' + it.yrs.slice().sort((a, b) => b - a).join(' · ') : '', G.some(g => g[0]) ? (one ? '교수 ' + G[0][0] : '출제 교수 ' + G.map(g => g[0] + '(' + g[1].join('·') + ')').join(' · ')) : ''].filter(Boolean).join(' · ');
  const part = (g, k) => { const y = yrs2(g[1]); return `${k ? '<span class="sep">·</span>' : ''}${y ? `<span class="y">${esc(y)}</span>` : ''}${g[0] ? `<b class="p"${y ? '' : ' style="margin-left:0"'}>${esc(g[0])}</b>` : ''}`; };
  return `<span class="nm-qt" title="${esc(ti)}">${G.map(part).join('')}</span>`;
}
const TINL = new Set(['B', 'I', 'U', 'SPAN', 'SUP', 'SUB', 'A', 'STRONG', 'EM', 'FONT']);
function qView(it) {   /* 문제 글(qDisp) + 마지막 음절 바로 오른쪽 꼬리표 — 굵게 등 꾸밈 밖, 표 안이면 표 뒤 */
  const h = qDisp(it), tl = qTail(it); if (!tl || !h) return h;
  if (it._qv && it._qv[0] === h && it._qv[1] === tl) return it._qv[2];
  const t = document.createElement('template'); t.innerHTML = h; const R = t.content;
  let last = null; const w = document.createTreeWalker(R, NodeFilter.SHOW_TEXT); for (let n = w.nextNode(); n; n = w.nextNode()) if (n.data.trim()) last = n;
  const sp = document.createElement('template'); sp.innerHTML = tl; const tn = sp.content.firstChild;
  if (!last || (last.parentElement && last.parentElement.closest('table'))) { let tb = last && last.parentElement && last.parentElement.closest('table'); while (tb && tb.parentNode !== R && tb.parentNode) tb = tb.parentNode; if (tb && tb.parentNode === R) tb.after(tn); else R.appendChild(tn); }
  else { let n = last; while (n.parentNode && n.parentNode !== R && n.parentNode.nodeType === 1 && TINL.has(n.parentNode.tagName)) n = n.parentNode; n.after(tn); }
  const out = t.innerHTML; it._qv = [h, tl, out]; return out;
}
/* 10-11 사용자 '수정 버튼 옆에 jb문제 바로가는 버튼 … 넘버링문제에서 Jb 문제로 바로가면 해당 답안이 (간단히 상태로) 펼쳐지고, 다시 넘버링 따는 곳으로 돌아갈 수 있었으면' */
const JBR = new Map();   /* 과목 → {card: JB aid 모음, pred: 예상문제 aid → 관련 기출 JB aid} (팩에서 한 번만) */
function jbMaps(sj) {
  let m = JBR.get(sj); const P = H.PACKS[sj]; if (m && m.P === P) return m; if (!P) return null;
  m = { P, card: new Set(), cid: new Map(), pred: new Map(), yp: new Map(), yr: new Map(), yk: new Map(), lc: new Map() }; const AID = /data-aid="([^"]+)"/, YP = /\sdata-yp="([^"]*)"/, YR = /\sdata-yrs="([^"]*)"/;
  for (const k in P.cards) { const h = String(P.cards[k]).slice(0, 1600), x = AID.exec(h); if (!x) continue; m.card.add(x[1]); m.cid.set(x[1], k); { const g = /\sdata-golec="([^"]+)"/.exec(h); if (g) m.lc.set(x[1], g[1]); }   /* 10-22d JB 문제 → 그 정리본 카드(JB 카드 머리 '정리본 →'과 같은 곳) */ const tg = h.slice(0, h.indexOf('>') + 1 || 1600), y = YP.exec(tg), r = YR.exec(tg);   /* 10-16 출제 연도별 출제 교수 '25:교수 24:교수' */ if (y && y[1]) m.yp.set(x[1], y[1]);
    if (r) { const v = r[1].split(/\s+/).filter(Boolean); m.yr.set(x[1], v.map(z => +z < 100 ? 2000 + +z : +z).sort((a, b) => b - a)); m.yk.set(k, v); } }   /* 10-18 출제 연도(data-yrs) — 넘버링 JB 문제 연도를 지금 팩에 맞출 때 · yk = 카드 id → 원래 값(예상문제 관련 기출) */
  for (const p of P.preds || []) { const h = String(p.html || ''), a = p.aid ? [0, p.aid] : AID.exec(h.slice(0, 800)), g = p.b && p.b.length ? [0, p.b[0]] : /class="jbchip"[^>]*\sdata-go="([^"]+)"/.exec(h); if (!a || !g || !P.cards[g[1]]) continue;   /* S3 팩 preds의 aid·b(관련 기출) 우선 */ const ca = AID.exec(String(P.cards[g[1]]).slice(0, 600)); if (ca) m.pred.set(a[1], ca[1]); }
  JBR.set(sj, m); return m;
}
/* 10-21 사용자 '예상문제에 대해서도 별표 표시가 있는데 … 내 넘버링으로 가져올 때 별표 분류할 수 있는 (또는 별표 표시가 보이게끔)' — JBL ★(mk.<과목>.bm · 키 = JB 카드 id · 예상 'P:<aid>')를
   가져오기 목록(칩·'★ 표시한 것만')과 가져온 문제 머리(★)에 보임 — 읽기만(★ 켜고 끄기는 JBL 카드에서) */
const BMC = new Map();
function bmSet(sj) { const c = BMC.get(sj), t = now(); if (c && t - c.t < 1500) return c.b; let b = {}; try { const m = H.LS.get('mk.' + sj, {}); if (m && m.bm && typeof m.bm === 'object' && !Array.isArray(m.bm)) b = m.bm; } catch (_) {} BMC.set(sj, { t, b }); return b; }
function bmKey(s) { if (!s || !s.s || !s.id) return null; if (s.t === 'pred') return 'P:' + s.id; if (s.t === 'jb') { const m = jbMaps(s.s); return (m && m.cid.get(s.id)) || null; } return null; }
function bmOn(it) { return (it.src || []).some(s => { const k = bmKey(s); return !!(k && bmSet(s.s)[k]); }); }
function bmTag(it) { return bmOn(it) ? '<span class="nm-bm" title="JBL에서 ★ 표시한 문제(JB 기출·예상문제 카드의 ★)" aria-label="★ 표시">★</span>' : ''; }
function jbRef(it) {   /* 이 문제의 JB 기출 문항 { s: 과목, aid } — JB 출처 우선, 예상문제면 '관련 기출'(짤 변형) · 없으면 null */
  for (const s of it.src) if (s.t === 'jb' && s.s && s.id) { const m = jbMaps(s.s); if (m && m.card.has(s.id)) return { s: s.s, aid: s.id }; }
  for (const s of it.src) if (s.t === 'pred' && s.s && s.id) { const m = jbMaps(s.s), a = m && m.pred.get(s.id); if (a) return { s: s.s, aid: a }; }
  return null;
}
/* S3(10-16) 예상문제 출처 메타 — 우선순위(상·중·하)·유형·근거·관련 기출(연도). 사용자 글(문제·답·스토리·복습 기록)과 따로 it.pm(가져올 때 사본) · 화면은 지금 팩 값 우선(사이트가 고치면 메타만 따라감) */
const PRN = { '상': 3, '중': 2, '하': 1 }, PRCL = { '상': 'p3', '중': 'p2', '하': 'p1' };
const PMC = new Map();
function pmOf(sj, p) {
  const M = jbMaps(sj), yr = id => (M && M.yk.get(id) || []).slice();   /* 10-18 글자 수로 자르지 않고 카드 머리(article 태그) 전체에서 */
  const o = {}; if (p.pr) o.pr = p.pr; if (p.t) o.t = p.t; if (p.why) o.why = p.why; if (p.b && p.b.length) o.b = p.b.map(id => ({ id, y: yr(id) })); if (p.f && p.f.length) o.f = p.f.slice(); if (p.m && p.m.length) o.gb = 1;
  return o;
}
function predMeta(sj, aid) {
  const P = H.PACKS[sj]; if (!P) return null; let m = PMC.get(sj);
  if (!m || m.P !== P) { m = { P, by: new Map() }; (P.preds || []).forEach(p => { const a = p.aid || (/data-aid="([^"]+)"/.exec(String(p.html || '').slice(0, 800)) || [])[1]; if (a) m.by.set(a, p); }); PMC.set(sj, m); }
  const p = m.by.get(aid); return p ? pmOf(sj, p) : null;
}
function pmGet(it) { for (const s of it.src || []) if (s.t === 'pred' && s.s && s.id) { const m = predMeta(s.s, s.id); if (m) return m; } return it.pm || null; }
const tShort = t => [...new Set(String(t || '').replace(/교수 형식\(([^)]*)\)/g, '$1').replace('26 새 내용', '26 새').replace('교수 강조', '강조').replace(/26에서 빠짐\s*·\s*JB 대비/, 'JB 대비').split(/\s*·\s*/).map(x => x.trim()).filter(Boolean))].join('·');
const pmYrs = m => [...new Set((m && m.b || []).flatMap(x => x.y || []))].sort((a, b) => b - a);
function pmChips(m) {   /* 불러오기 목록 예상문제 행 — 짧은 태그(우선·유형·관련 기출 연도·그림) + '근거' 단추(펼침) */
  if (!m) return ''; const ys = pmYrs(m), ts = tShort(m.t);
  return (m.pr ? `<span class="nm-chip pr ${PRCL[m.pr] || ''}" title="출제 우선순위 ${esc(m.pr)}">우선 ${esc(m.pr)}</span>` : '')
    + (ts ? `<span class="nm-chip"${ts !== m.t ? ` title="${esc(m.t)}"` : ''}>${esc(ts)}</span>` : '')
    + (ys.length ? `<span class="nm-chip yr" title="관련 기출 ${esc((m.b || []).map(b => b.id).join(', '))}">기출 ${esc(ys.slice(0, 4).join('·'))}${ys.length > 4 ? ' +' + (ys.length - 4) : ''}</span>` : '')
    + (m.f && m.f.length && !/그림/.test(ts) ? `<span class="nm-chip fig" title="${m.gb ? '그림빵(번호 가림 상자) — 넣을 때 그림도 문제 쪽에' : '강의 쪽 그림 — 넣을 때 문제 쪽에 함께'}">${m.gb ? '그림빵' : '그림'}</span>` : '')
    + (m.why ? '<button type="button" class="nm-ivb" data-iwhy="1" aria-expanded="false" title="이 예상문제를 고른 근거">근거</button>' : '');
}
const pmSame = (a, b) => JSON.stringify(a || null) === JSON.stringify(b || null);
function prTag(it) {   /* 넘버링 문제 머리 오른쪽 작은 우선순위 표(예상문제만) — 마우스를 올리면 유형·근거·관련 기출 */
  const m = pmGet(it); if (!m || !m.pr) return '';
  const ys = pmYrs(m), ti = ['출제 우선순위 ' + m.pr, m.t ? '유형 ' + m.t : '', ys.length ? '관련 기출 ' + ys.join('·') : '', m.why ? '근거: ' + m.why : ''].filter(Boolean).join('\n');
  return `<span class="nm-prt ${PRCL[m.pr] || ''}" title="${esc(ti)}">${esc(m.pr)}</span>`;
}
/* 10-22 사용자 '예상문제도 해당 예상문제를 출제한 강의자료 정리본 카드로 바로가는 버튼이 있고, 다시 돌아올 수 있었으면' — 팩 preds의 lc(build4 — 그림·인용 쪽·관련 기출의 정리본 카드) · 길은 JB 문제와 같음(↩ 알약) */
function lcRef(it) { for (const s of it.src || []) if (s.t === 'pred' && s.s && s.id && H.PACKS[s.s]) { predMeta(s.s, s.id); const m = PMC.get(s.s), p = m && m.by.get(s.id); if (p && p.lc) return { s: s.s, lc: p.lc }; }
  for (const s of it.src || []) if (s.t === 'jb' && s.s && s.id && H.PACKS[s.s]) { const m = jbMaps(s.s), g = m && m.lc.get(s.id); if (g) return { s: s.s, lc: g }; }   /* 10-22d 사용자 '탭 간의 연계' — JB 기출 문제도 정리본 카드로 */
  return null; }
const lcBtn = it => lcRef(it) ? `<button type="button" class="nm-lcb" data-act="lecgo" title="이 문제가 나온 정리본 카드로 — 아래 '↩ 돌아가기'로 이 문제로 돌아와요">정리본</button>` : '';
function lecGo(it, btn) {
  const r = lcRef(it); if (!r) { H.toast('이 문제와 이어진 정리본 카드가 없어요'); return; }
  const a = (btn && btn.closest('.nm-it')) || artOf(it.id), no = a ? (a.querySelector('.nm-no') || {}).textContent || '' : '';
  S.npos = { id: it.id, off: a ? Math.round(a.getBoundingClientRect().top) : 0 };
  const label = (S.app === 'rev' ? '넘버링 복습' : '내 넘버링') + (no ? ' ' + no.replace(/\.$/, '') + '번' : '');
  if (H.lecGo && H.lecGo(r.s, r.lc, { label, sj: S.sj, rev: S.app === 'rev', npos: S.npos })) return;
  S.npos = null; H.toast('정리본 카드를 열지 못했어요 — 과목 자료를 불러온 뒤 다시 눌러 주세요');
}
const jbBtn = it => jbRef(it) ?`<button type="button" class="nm-jbb" data-act="jbgo" title="JB 기출 문항으로 — 답(간단히)을 펼쳐 보여 주고, 아래 '↩ 돌아가기'로 이 문제로 돌아와요">JB 문제</button>` : '';
function jbGo(it, btn) {
  const r = jbRef(it); if (!r) { H.toast('이 문제와 이어진 JB 기출이 없어요'); return; }
  const a = (btn && btn.closest('.nm-it')) || artOf(it.id), no = a ? (a.querySelector('.nm-no') || {}).textContent || '' : '';
  S.npos = { id: it.id, off: a ? Math.round(a.getBoundingClientRect().top) : 0 };   /* 돌아올 자리(이 문제) — 허브 기록(history)에도 같이 적힘(state) */
  const label = (S.app === 'rev' ? '넘버링 복습' : '내 넘버링') + (no ? ' ' + no.replace(/\.$/, '') + '번' : '');
  if (H.jbGo) { if (!H.jbGo(r.s, r.aid, { label, sj: S.sj, rev: S.app === 'rev', npos: S.npos })) { S.npos = null; H.toast('JB 기출을 열지 못했어요 — 과목 자료를 불러온 뒤 다시 눌러 주세요'); } return; }
  leave(); H.openDoc(r.s, '_jb', null, r.aid, { open: 1 });
}
function itemHTML(it, no, hid) {
  const st = stOf(it), rv = it.rv && it.rv.length && !it.rvok;
  const edq = it.kind === 'seed' ? it.q !== it.base.q : it.q0 != null, eda = it.kind === 'seed' ? it.a !== it.base.a : it.a0 != null;
  return `<article class="nm-it${st === 2 ? ' ok' : ''}" data-id="${esc(it.id)}" data-st="${st}"${hid ? ' hidden' : ''}><header class="nm-h"><span class="nm-drag" data-drag="1" title="끌어서 순서 바꾸기 — 다른 문제 위·아래에 놓기(손가락은 길게 누른 뒤) · ⋯ 메뉴 '위로/아래로 옮기기'와 같음" aria-hidden="true"></span><label class="nm-ck"><input type="checkbox" data-ck="1"${S.sel.has(it.id) ? ' checked' : ''} aria-label="선택"></label><span class="nm-no"${st === 2 ? ' title="완성"' : ''}>${no}.</span>`
    + `<div class="nm-q"><div class="nm-c" data-f="q">${qView(it) || '<span class="nm-ph">문제 없음</span>'}</div><button type="button" class="nm-edb" data-act="edit" data-f="q" title="문제 수정(작업본만 — 원본은 그대로 · 원래 번호·연도 괄호까지 원문 전체가 보여요)">수정</button></div>`
    + `<span class="nm-tags">${bmTag(it)}${prTag(it)}${jbBtn(it)}${lcBtn(it)}${edq || eda ? `<span class="nm-edm" title="원본에서 고친 작업본(${edq && eda ? '문제·답안' : edq ? '문제' : '답안'}) — ⋯ 메뉴 '원본으로'로 되돌림" aria-label="고친 작업본">✎</span>` : ''}${rv ? `<button type="button" class="nm-rvb" data-act="det" title="${esc(it.rv.map(r => r.m).join('\n'))}" aria-label="검토 필요">⚠</button>` : ''}</span>`
    + `<button type="button" class="nm-more" data-act="more" aria-haspopup="true" title="이 문제 메뉴 — 완성·수정·출처·순서·강의 옮기기·복사·되돌리기·빼기" aria-label="이 문제 메뉴">⋯</button></header>`
    + `<div class="nm-body"><section class="nm-col nm-a"><div class="nm-lab">답안 <button type="button" class="nm-edb" data-act="edit" data-f="a" title="답안 수정(작업본만 — 원본은 그대로)">수정</button></div><div class="nm-c" data-f="a">${disp(it.a) || '<span class="nm-ph">답안 없음 — 수정을 눌러 쓰기</span>'}</div></section>`
    + `<section class="nm-col nm-s"><div class="nm-lab">넘버링 스토리</div><div class="nm-c" data-f="st" tabindex="0" role="textbox" aria-label="넘버링 스토리 — 누르면 바로 편집">${disp(it.st) || '<span class="nm-ph">눌러서 스토리 쓰기</span>'}</div></section></div>`
    + `</article>`;   /* 10-10 사용자 '각 문제마다 아래 참고: 출처 … 아예 없애줘' — 참고사항은 ⋯ '출처·연도·태그·참고'에서만 */
}
function visible(it) {
  const f = S.cfg.f;
  if (it.del) return false;
  if (S.app === 'rev' && !inSes(it)) return false;
  if (f.lec) { const known = S.lecs.some(l => l.k && l.k === it.lec); if (f.lec === '__none' ? known : it.lec !== f.lec) return false; }
  if (f.type) { const t = tyOf(it); if (f.type === 'ess' ? !essayish(t) : t !== f.type) return false; }
  if (f.st !== '') { if (f.st === 'rv') { if (!(it.rv && it.rv.length && !it.rvok)) return false; } else if (String(stOf(it)) !== f.st) return false; }
  if (f.src && !it.src.some(s => s.t === f.src) && it.kind !== f.src) return false;
  if (f.yr) { if (f.yr === 'none' ? it.yrs.length : !it.yrs.includes(+f.yr)) return false; }
  if (f.pr) { const m = pmGet(it); if (!m || f.pr.indexOf(m.pr || '-') < 0) return false; }   /* S3 우선순위(예상문제) */
  if (S.q) { const ws = S.q.toLowerCase().split(/\s+/).filter(Boolean), t = txt(it); if (!ws.every(w => t.indexOf(w) >= 0)) return false; }
  return true;
}
function cmp() {
  const s = S.cfg.sort, L = it => lecIdx(it.lec), Y = it => it.yrs.length ? Math.max(...it.yrs) : 0;
  const by = { lec: (a, b) => L(a) - L(b) || a.o - b.o, own: (a, b) => a.o - b.o, yr: (a, b) => Y(b) - Y(a) || b.yrs.length - a.yrs.length || L(a) - L(b) || a.o - b.o, freq: (a, b) => b.yrs.length - a.yrs.length || Y(b) - Y(a) || L(a) - L(b) || a.o - b.o, upd: (a, b) => (b.u || 0) - (a.u || 0) || a.o - b.o, pr: (a, b) => PRV(b) - PRV(a) || L(a) - L(b) || a.o - b.o, st: (a, b) => stOf(a) - stOf(b) || L(a) - L(b) || a.o - b.o };
  return by[s] || by.lec;
}
function ordered() {   /* 전체 목록 + 섞기 = 화면에서만 무작위 순서(S.shuf: id → 자리) — 저장된 순서(o)·정렬 설정은 그대로 */
  const live = S.items.filter(it => !it.del);
  if (S.app === 'rev') { const r = RV.ses && RV.ses.rnd; if (!r) return live.sort(cmp()); const M = RV.rndM || (RV.rndM = new Map(r.map((id, i) => [id, i]))), f = it => M.has(it.id) ? M.get(it.id) : 1e9 + (it.o || 0); return live.sort((a, b) => f(a) - f(b)); }   /* 넘버링 복습: 회차의 섞은 순서 */
  if (S.shuf && S.cfg.mode === 'all') { const M = S.shuf, r = it => M.has(it.id) ? M.get(it.id) : 1e9 + (it.o || 0); return live.sort((a, b) => r(a) - r(b)); }
  return live.sort(cmp());
}
function shuffle() { const ids = S.items.filter(it => !it.del).map(it => it.id), u = new Uint32Array(ids.length); try { crypto.getRandomValues(u); } catch (e) { for (let i = 0; i < u.length; i++) u[i] = Math.random() * 4294967296 >>> 0; } for (let i = ids.length - 1; i > 0; i--) { const j = u[i] % (i + 1); [ids[i], ids[j]] = [ids[j], ids[i]]; } S.shuf = new Map(ids.map((id, i) => [id, i])); }
function counts() { const c = [0, 0, 0], live = S.items.filter(it => !it.del); live.forEach(it => c[stOf(it)]++); return { n: live.length, c, rv: live.filter(it => it.rv && it.rv.length && !it.rvok).length }; }
const lecKeys = () => new Set(S.lecs.filter(l => l.k).map(l => l.k));
function lecCounts() { const K = lecKeys(), n = {}; for (const it of S.items) if (!it.del) { const lk = K.has(it.lec) ? it.lec : ''; n[lk] = (n[lk] || 0) + 1; } return n; }
const fKeys = ['lec', 'st', 'type', 'src', 'yr', 'pr'];
const fCount = () => fKeys.filter(k => S.cfg.f[k] !== '').length;
function sjCounts() {   /* 과목마다 문제 수(뺀 것 빼고) — 저장 글을 풀지 않고 키·글자로만 셈 */
  const c = {}, P = 'num.i.';
  for (const k of sKeys(P)) { const j = k.indexOf('.', P.length); if (j < 0) continue; const v = sGet(k) || ''; if (v.indexOf('"del":1') < 0 && v.indexOf('"del":true') < 0) { const sj = k.slice(P.length, j); c[sj] = (c[sj] || 0) + 1; } }
  return c;
}

function sideHTML() {
  if (S.app === 'rev') return revSideHTML();
  const subs = subjects(), cur = subs.find(s => s.id === S.sj) || { id: S.sj, t: S.sj }, C = S.sjc || {}, k = counts(), ln = lecCounts();
  const dot = id => `<i class="d" style="background:${esc(H.sjColor ? H.sjColor(id) : '#89857F')}"></i>`;
  const sjl = subs.map(s => { const n = s.id === S.sj ? k.n : (C[s.id] || 0); return `<button type="button" class="nm-si${s.id === S.sj ? ' on' : ''}" data-sj="${esc(s.id)}"${s.id === S.sj ? ' aria-current="true"' : ''}>${dot(s.id)}<span class="l">${esc(s.t)}</span>${n ? `<small>${n}</small>` : ''}</button>`; }).join('') + `<button type="button" class="nm-si" data-sj="__new">${ICO.plus}<span class="l">새 과목 만들기</span></button>`;
  const L = S.lecs.filter(l => ln[l.k]);
  const ljl = L.length ? L.map(l => `<button type="button" class="nm-si nm-lj${S.curLec === l.k ? ' cur' : ''}" data-lj="${esc(l.k)}" title="${esc(l.d || l.t)} — 누르면 그 위치로"><span class="l">${esc(l.d || l.t)}</span><small>${ln[l.k]}</small></button>`).join('') : '<div class="nm-sempty">아직 문제가 없어요</div>';
  const sh = (subjects().find(s => s.id === S.sj) || {}).sh || cur.t, lc = !!S.cfg.ljc;
  return `<div class="nm-sh"><button type="button" class="nm-si nm-home" data-sact="home" title="JBL 홈으로 — 모든 과목" aria-label="JBL 홈">${ICO.home}</button><b class="nm-ttl">내 넘버링</b><button type="button" class="nm-fold" data-sact="fold" title="메뉴 접기·펼치기 (Shift+M)" aria-label="메뉴 접기·펼치기"></button></div>` + appSwHTML()
    + `<details class="nm-sjd"${S.sjOpen ? ' open' : ''}><summary class="nm-si on" title="과목 바꾸기">${dot(cur.id)}<span class="l">${esc(cur.t)}</span><span class="cv" aria-hidden="true">▾</span></summary><div class="nm-sjl">${sjl}</div></details>`
    + `<button type="button" class="nm-si nm-rail nm-rsj" data-act="sjm" title="과목 바꾸기 — 지금 ${esc(cur.t)}" aria-label="과목 바꾸기"><span class="ab" style="border-color:${esc(H.sjColor ? H.sjColor(S.sj) : '#89857F')}">${esc(String(sh).slice(0, 2))}</span></button>` + jblHTML()
    + `<button type="button" class="nm-ssec nm-ljh" data-act="ljt" aria-expanded="${!lc}" title="강의 목록 접기·펼치기">강의 바로 가기<small>누르면 그 위치로</small><span class="cv" aria-hidden="true">▾</span></button><div class="nm-ljl"${lc ? ' hidden' : ''}>${ljl}</div>`
    + `<button type="button" class="nm-si nm-rail" data-act="ctx" title="강의 바로 가기" aria-label="강의 바로 가기">${ICO.list}</button>`
    + `<div class="nm-ssec">ChatGPT · 인쇄</div><button type="button" class="nm-si" data-act="aiout" title="ChatGPT에 넘버링 스토리를 맡길 문제를 파일(JSON)로 — 스토리 없는 문제만·고른 문제·강의·필터 결과">${ICO.aiout}<span class="l">ChatGPT로 내보내기</span></button><button type="button" class="nm-si" data-act="aiin" title="ChatGPT가 쓴 스토리 파일 넣기 — 바뀌는 것을 먼저 보고 고른 것만">${ICO.aiin}<span class="l">ChatGPT 결과 가져오기</span></button><button type="button" class="nm-si" data-act="print" title="인쇄 · PDF 저장(A4) · Word(.docx) 저장 — 범위·내용 고르기 (⌘/Ctrl P)">${ICO.print}<span class="l">인쇄 · PDF · Word</span></button><button type="button" class="nm-si" data-act="pview" aria-pressed="false" title="인쇄 쪽 나눔 보기 — 인쇄 설정(내용·배치·글씨·여백·강의마다 새 쪽)대로 A4 어디서 쪽이 끊기는지 미리 봐요(설정은 여기서 바꿔요 · 인쇄 창과 같은 설정)">${ICO.print}<span class="l">인쇄 쪽 나눔 보기</span></button>`
    + `<div class="nm-ssec">문제</div><button type="button" class="nm-si pri" data-act="new" title="새 문제 만들기">${ICO.plus}<span class="l">새 문제</span></button><button type="button" class="nm-si" data-act="imp" title="JB 기출·강의 예상문제에서 불러오기">${ICO.imp}<span class="l">기존 문제 불러오기</span></button><button type="button" class="nm-si" data-act="file" title="Word(.docx) 넘버링 파일에서 가져오기 — 미리 보고 고른 뒤 넣음">${ICO.file}<span class="l">Word 파일 가져오기</span></button>${libSideBtn()}${ovSideBtn()}`
    + `<div class="nm-sfoot"><div data-sfoot="1">${footHTML(k)}</div><div class="nm-sf2"><span>자동 저장 · 원본은 그대로</span><button type="button" class="nm-bk" data-bkpop="1" title="백업 · 기기 옮기기 — 넘버링도 백업 파일에 함께 들어가요">백업</button></div></div>`;
}
function footHTML(k) { const p = k.n ? Math.round(k.c[2] / k.n * 100) : 0; return `완성 <b>${k.c[2]}</b> / ${k.n}${k.n ? ` · ${p}%` : ''}<div class="nm-pg" aria-hidden="true"><i style="width:${p}%"></i></div>작성 중 ${k.c[1]} · 미작성 ${k.c[0]}`; }
function sideRender() { const a = S.root && $('.nm-side', S.root); if (!a) return; const y = a.scrollTop; a.innerHTML = sideHTML(); a.scrollTop = y; }
function saveTxt() { const st = S.saveSt; return st === 'ok' ? '저장됨 ✓' : st === 'ing' ? '저장 중…' : '자동 저장'; }
function barHTML() {
  const C = S.cfg, nf = fCount(), sub = subjects().find(s => s.id === S.sj), l = S.curLec != null ? lecOf(S.curLec) : null;
  return `<div class="nm-stick"><div class="nm-bar">`
    + `<span class="nm-ctx"><button type="button" data-act="sjm" title="과목 바꾸기"><b>${esc(sub ? sub.t : S.sj)}</b></button><button type="button" data-act="ctx" title="강의 바로 가기"><span>${l ? '› ' + esc(l.d || l.t) : '› 강의'}</span></button></span>`
    + `<label class="nm-sch">${ICO.search}<input type="search" data-cf="q" placeholder="문제·답안·스토리 검색" value="${esc(S.q)}" aria-label="넘버링 검색"></label>`
    + `<button type="button" class="nm-tbtn${S.fp ? ' on' : ''}" data-act="flt" aria-expanded="${!!S.fp}" aria-haspopup="true" title="필터·정렬 — 강의·제작 상태·유형·출처·연도·정렬">${ICO.filter}<span>필터</span>${nf ? `<b class="n">${nf}</b>` : ''}</button>`
    + `<div class="nm-vopt${S.vo ? ' open' : ''}"><span class="nm-seg" role="group" aria-label="보기"><button type="button" data-mode="grp" class="${C.mode === 'grp' ? 'on' : ''}" aria-pressed="${C.mode === 'grp'}" title="강의마다 머리를 두고 보기">강의별</button><button type="button" data-mode="all" class="${C.mode === 'all' ? 'on' : ''}" aria-pressed="${C.mode === 'all'}" title="강의 머리 없이 한 줄로 이어 보기">전체 목록</button></span>`
    + (C.mode === 'all' ? `<span class="nm-seg nm-shf" role="group" aria-label="무작위 순서"><button type="button" data-act="shuf" class="${S.shuf ? 'on' : ''}" aria-pressed="${!!S.shuf}" title="${S.shuf ? '한 번 더 무작위로 섞기' : '문제 순서를 무작위로 섞기(화면에서만 — 저장된 순서는 그대로)'}">${ICO.shuf}${S.shuf ? '다시 섞기' : '섞기'}</button>${S.shuf ? '<button type="button" data-act="unshuf" title="원래 정렬로">원래대로</button>' : ''}</span>` : '')
    + `<span class="nm-seg" role="group" aria-label="가리고 떠올리기 — 누르면 그 문제만 보임"><button type="button" data-hide="a" class="${C.hide.a ? 'on' : ''}" aria-pressed="${!!C.hide.a}" title="답안을 가려 두고 떠올린 뒤 눌러서 확인">답안 가리기</button><button type="button" data-hide="st" class="${C.hide.st ? 'on' : ''}" aria-pressed="${!!C.hide.st}" title="넘버링 스토리를 가려 두고 떠올린 뒤 눌러서 확인">스토리 가리기</button></span>`
    + `<button type="button" class="nm-sel${S.selMode ? ' on' : ''}" data-act="selm" aria-pressed="${S.selMode}" title="여러 문제를 골라 한 번에 — 완성 표시·강의 옮기기·합치기·빼기">${ICO.sel}${S.selMode ? '선택 끝' : '선택'}</button></div>`
    + `<button type="button" class="nm-tbtn nm-vbtn" data-act="vopt" aria-expanded="${!!S.vo}" aria-haspopup="true" title="보기 — 강의별/전체 목록 · 답안/스토리 가리기 · 여러 개 선택">${ICO.view}<span>보기</span></button>`
    + `<span class="nm-save ${esc(S.saveSt || '')}" aria-live="polite">${saveTxt()}</span></div>`
    + (S.selMode ? `<div class="nm-batch" data-batch="1"></div>` : '') + fpanHTML() + `</div><div class="nm-info" data-cnt="1"></div><div class="nm-syncban" data-syncban="1" hidden></div>`;
}
function stgHTML(k) { if (S.app === 'rev') return rscHTML(); const f = S.cfg.f, b = (v, t, n) => `<button type="button" data-stf="${v}" class="${f.st === v ? 'on' : ''}" aria-pressed="${f.st === v}">${t} <b>${n}</b></button>`; return `${b('', '전체', k.n)}${b('0', '미작성', k.c[0])}${b('1', '작성 중', k.c[1])}${b('2', '완성', k.c[2])}${k.rv ? b('rv', '⚠ 검토', k.rv) : ''}`; }
function fpanHTML() {
  const C = S.cfg, f = C.f, ln = lecCounts(), yrs = [...new Set(S.items.filter(i => !i.del).flatMap(i => i.yrs))].sort((a, b) => b - a);
  const opt = (v, t, cur) => `<option value="${esc(v)}"${String(cur) === String(v) ? ' selected' : ''}>${esc(t)}</option>`;
  return `<div class="nm-fpan" data-fpan="1"${S.fp ? '' : ' hidden'} role="group" aria-label="필터·정렬">`
    + `<span class="k">${S.app === 'rev' ? '복습 범위' : '제작 상태'}</span><div class="nm-stg">${stgHTML(counts())}</div>`
    + `<span class="k">강의만 보기</span><select data-cf="lec" aria-label="강의만 보기(그 강의 문제만)">${opt('', '모든 강의', f.lec)}${S.lecs.filter(l => l.k && ln[l.k]).map(l => opt(l.k, (l.d || l.t) + ' (' + ln[l.k] + ')', f.lec)).join('')}${ln[''] ? opt('__none', '강의 미분류 (' + ln[''] + ')', f.lec) : ''}</select>`
    + `<span class="k">문제 유형</span><select data-cf="type" aria-label="문제 유형">${opt('', '모든 유형', f.type)}${opt('ess', '서술형·넘버링형만', f.type)}${Object.keys(TYPES).map(k => opt(k, TYPES[k], f.type)).join('')}</select>`
    + `<span class="k">출처</span><select data-cf="src" aria-label="출처">${opt('', '모든 출처', f.src)}${Object.keys(KIND).map(k => opt(k, KIND[k], f.src)).join('')}</select>`
    + `<span class="k">출제 연도</span><select data-cf="yr" aria-label="출제 연도">${opt('', '모든 연도', f.yr)}${yrs.map(y => opt(String(y), y + '년 출제', f.yr)).join('')}${opt('none', '연도 없음', f.yr)}</select>`
    + (S.items.some(i => !i.del && i.src.some(s => s.t === 'pred')) ? `<span class="k">우선순위</span><select data-cf="pr" aria-label="출제 우선순위(예상문제)">${opt('', '모든 문제', f.pr)}${opt('상', '상만(예상)', f.pr)}${opt('상중', '상+중(예상)', f.pr)}</select>` : '')
    + `<span class="k">정렬</span><select data-cf="sort" aria-label="정렬">${Object.keys(SORTN).map(v => opt(v, SORTN[v], C.sort)).join('')}</select>`
    + `<div class="ft"><button type="button" class="nm-btn" data-act="fclr">필터 모두 해제</button><button type="button" class="nm-btn pri" data-act="flt">닫기</button></div></div>`;
}
function infoHTML(vis, k) {
  const C = S.cfg, f = C.f, ch = [];
  const chip = (x, t) => `<button type="button" class="nm-fchip" data-fx="${x}" title="이 조건 풀기"><span>${esc(t)}</span><i aria-hidden="true">✕</i></button>`;
  if (S.q) ch.push(chip('q', '검색: ' + S.q));
  if (f.lec) ch.push(chip('lec', '강의: ' + (f.lec === '__none' ? '강의 미분류' : (lecOf(f.lec).d || lecOf(f.lec).t))));
  if (f.st !== '') ch.push(chip('st', '상태: ' + (f.st === 'rv' ? '⚠ 검토 필요' : STN[+f.st] || f.st)));
  if (f.type) ch.push(chip('type', '유형: ' + (f.type === 'ess' ? '서술형·넘버링형' : TYPES[f.type] || f.type)));
  if (f.src) ch.push(chip('src', '출처: ' + (KIND[f.src] || f.src)));
  if (f.yr) ch.push(chip('yr', f.yr === 'none' ? '연도 없음' : f.yr + '년 출제'));
  if (f.pr) ch.push(chip('pr', '우선순위: ' + (f.pr === '상중' ? '상+중' : f.pr)));
  if (S.shuf && C.mode === 'all') ch.push(`<button type="button" class="nm-fchip" data-act="unshuf" title="원래 정렬로"><span>순서: 무작위</span><i aria-hidden="true">✕</i></button>`);
  return `<span>${ch.length ? `보이는 문제 <b>${vis}</b> / ${k.n}` : `<b>${k.n}</b>문제`}</span>${ch.join('')}${ch.length > 1 ? '<button type="button" class="nm-clr" data-act="fclr">모두 해제</button>' : ''}${C.sort !== 'lec' ? `<span class="nm-srt">정렬: ${esc(SORTN[C.sort] || C.sort)}</span>` : ''}`;
}
/* 10-26 사용자 '컴퓨터에선 넘버링 … 다 추가해놓은게 왜 모바일에선 안 뜨냐고' — 이 화면의 기기 동기화 상태(칩 — 누르면 💾 백업·동기화 창)와
   ① 이 화면이 동기화 꺼짐(휴대폰·이 과목 문제 0) → 연결 안내(휴대폰 Safari·홈 화면 아이콘·카카오톡 안 브라우저는 저장소가 따로) ② 다른 기기의 이 과목 문제가 아직 다 안 옴 → 받는 중·못 받은 이유·[지금 받기] */
function syncSt(full) { try { return H && H.sync ? H.sync.st(full) : null; } catch (e) { return null; } }
function syncChipHTML() { const st = syncSt(); if (!st) return ''; return `<button type="button" class="nm-sync syncst ${esc(st.cls)}" data-syncst="1" data-bkpop="1" title="${esc(st.tip)}" aria-label="기기 동기화 — ${esc(st.txt)}"><svg class="ico" viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M7.5 18.5h9.25a4.25 4.25 0 0 0 .6-8.46A6 6 0 0 0 5.9 9.6 4.5 4.5 0 0 0 7.5 18.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><span>${esc(st.txt)}</span></button>`; }
function syncBanHTML() {
  const st = syncSt(true); if (!st || !S.sj) return null;
  const mine = S.items ? S.items.filter(it => !it.del && it.kind !== 'seed').length : 0;
  if (!st.on) { const touch = H.sync.touch && H.sync.touch(); if (!touch || mine || H.LS.get('numSyncHint', 0)) return null;
    return { c: '', h: `<span class="t"><b>이 화면은 기기 동기화가 꺼져 있어요</b> — 컴퓨터에서 만든 넘버링을 여기서 보려면: 컴퓨터 JBL [백업] → [연결 코드 복사] → 이 화면 [백업] 창 ☁ 칸에 붙여 넣고 [연결]. 휴대폰은 Safari · 홈 화면 아이콘 · 카카오톡 안 브라우저의 저장소가 서로 따로라, 넘버링을 보는 바로 이 화면에서 연결해요.</span><button type="button" class="pri" data-bkpop="1">연결하기</button><button type="button" data-act="synchint">닫기</button>` }; }
  const far = (st.devs || []).map(d => ({ d, n: (d.miss && d.miss[S.sj]) || 0 })).filter(x => x.n > 0).sort((a, b) => b.n - a.n)[0];
  if (!far) return null;
  const f = (st.fails || [])[0];
  return { c: f ? '' : 'on', h: `<span class="t"><b>${esc(far.d.name)}의 이 과목 넘버링 ${far.n}문제가 아직 이 화면에 안 왔어요</b> — ${f ? '⚠ ' + esc(f.g) + ' 못 받음(' + esc(f.e) + ') · 곧 다시' : '받는 중…'}</span><button type="button" class="pri" data-act="syncnow">지금 받기</button><button type="button" data-bkpop="1">자세히</button>` };
}
function syncBanPaint() { const b = S.root && $('[data-syncban]', S.root); if (!b) return; const x = syncBanHTML(); if (!x) { if (!b.hidden) { b.hidden = true; b.innerHTML = ''; } return; } b.hidden = false; b.className = 'nm-syncban ' + x.c; if (b.innerHTML !== x.h) b.innerHTML = x.h; }
function batchHTML() { const n = S.sel.size; return `<b>${n}개 선택</b><button type="button" class="nm-btn" data-bat="all">보이는 것 모두 선택</button><button type="button" class="nm-btn" data-bat="none">선택 해제</button><span class="nm-sp"></span><button type="button" class="nm-btn" data-bat="done"${n ? '' : ' disabled'}>완성 표시</button><button type="button" class="nm-btn" data-bat="undone"${n ? '' : ' disabled'}>완성 해제</button><button type="button" class="nm-btn" data-bat="move"${n ? '' : ' disabled'}>강의 옮기기</button><button type="button" class="nm-btn" data-bat="merge"${n > 1 ? '' : ' disabled'} title="같은 문제를 하나로 — 출처·연도를 합침(스토리는 하나만)">합치기</button><button type="button" class="nm-btn" data-bat="del"${n ? '' : ' disabled'}>목록에서 빼기</button><button type="button" class="nm-btn" data-act="aiout" data-sc="sel"${n ? '' : ' disabled'} title="고른 문제를 ChatGPT용 파일로">ChatGPT로 내보내기</button><button type="button" class="nm-btn" data-act="print" data-sc="sel"${n ? '' : ' disabled'}>인쇄</button>`; }
function refreshCounts(vis) {
  const R = S.root; if (!R) return; const k = counts(); if (vis == null) vis = S.visN != null ? S.visN : $$('.nm-it:not([hidden])', R).length;
  const c = $('[data-cnt]', R); if (c) c.innerHTML = (S.app === 'rev' ? revInfoHTML(vis) : infoHTML(vis, k)) + syncChipHTML();
  syncBanPaint();
  const g = $('.nm-stg', R); if (g) g.innerHTML = stgHTML(k);
  const ft = $('[data-sfoot]', R); if (ft) ft.innerHTML = S.app === 'rev' ? revFootHTML() : footHTML(k);
  const bt = $('[data-batch]', R); if (bt) bt.innerHTML = batchHTML();
  const fb = $('.nm-tbtn[data-act=flt]', R); if (fb) { const n = fCount(); let e = fb.querySelector('.n'); if (n) { if (!e) { e = document.createElement('b'); e.className = 'n'; fb.appendChild(e); } e.textContent = n; } else if (e) e.remove(); }
}
function vClass() { return (S.app === 'rev' ? 'rv ' + (S.cfg.write ? 'rvw ' : '') + (S.cfg.view === 'card' ? 'rvc ' : '') : (S.selMode ? 'selm ' : '') + (S.cfg.hide.a ? 'hideA ' : '') + (S.cfg.hide.st ? 'hideS ' : '')) + (S.cfg.side === 'c' ? 'sidec ' : '') + (S.drawer ? 'sideo' : ''); }
function frame() {   /* #numv 뼈대 — 사이드바·본문(대화창·메뉴는 #numv 바로 아래에 붙어 다시 그려도 남음) */
  let V = document.getElementById('numv');
  if (!V || !S.root.contains(V) || !$('.nm-main', V)) { S.root.innerHTML = '<div id="numv"><aside class="nm-side" aria-label="내 넘버링 메뉴"></aside><div class="nm-sbg" data-sact="close"></div><div class="nm-main"></div><button type="button" class="nm-top" data-act="top" title="맨 위로" aria-label="맨 위로" hidden>' + ICO.up + '</button></div>'; V = document.getElementById('numv'); }
  V.className = vClass(); if (S.app !== 'rev') wApply(); return V;
}
function libSideBtn(btn) {   /* 12-08 넘버링 자료 단추 — 자료가 있을 때만(목록 lib.js는 넘버링 화면을 열 때 한 번 받음) */
  const L = window.JBLNUM_LIB;
  if (!L) { if (!S.libReq) { S.libReq = 1; libIndex().then(l => { if (l.length && S.root) { sideRender(); if ($('.nm-empty', S.root)) render({ pos: topItem() }); } }).catch(() => {}); } return ''; }
  if (!L.length) return '';
  const n = L.filter(x => x.sid === S.sj).length, nn = L.filter(x => !x.sid).length;
  if (btn) return `<button type="button" class="nm-btn" data-act="lib">넘버링 자료${n ? ' ' + n : ''}</button>`;
  return `<button type="button" class="nm-si" data-act="lib" title="맥 materials/4Q/넘버링에서 올린 과목별 넘버링 자료 — 교수·묶음·우선순위별로 보고 전체·일부 넣기">${ICO.lib}<span class="l">넘버링 자료</span>${n || nn ? `<span class="nm-sbadge">${n || nn}</span>` : ''}</button>`;
}
function emptyHTML() { return `<div class="nm-empty">아직 이 과목에 넘버링 문제가 없어요.<div class="row"><button type="button" class="nm-btn pri" data-act="imp">기존 문제 불러오기</button><button type="button" class="nm-btn" data-act="new">+ 새 문제</button><button type="button" class="nm-btn" data-act="file">Word 파일 가져오기</button>${libSideBtn(1)}</div><small>JB 기출·강의 예상문제를 골라 넣거나, 직접 만들거나, 내 Word(.docx)에서 가져올 수 있어요.</small></div>`; }

function render(o) {
  if (S.app === 'rev') { revRender(o); return; }
  o = o || {}; const tok = ++S.tok, R = S.root; if (!R) return; if (S.shuf && S.cfg.mode !== 'all') S.shuf = null;
  if (DG.s) dragEnd();   /* 끄는 중에 다시 그리면(다른 창 등) 끌기는 취소 */
  endEdit(true);
  const L = ordered(), C = S.cfg, K = lecKeys();
  const chunks = [];   /* [html, ...] — 첫 묶음은 바로, 나머지는 쉬는 틈에 */
  let cur = '', curLec = null, n = 0;
  const flush = () => { if (cur) { chunks.push(cur); cur = ''; } };
  for (const it of L) {
    if (C.mode === 'grp') { const lk = K.has(it.lec) ? it.lec : ''; if (lk !== curLec) { curLec = lk; const l = lecOf(lk); cur += `<h2 class="nm-lec" data-lec="${esc(lk)}">${esc(l.d || l.t)}<small>${esc([l.lab].filter(Boolean).join(' · '))}</small></h2>`; } }
    const v = visible(it); cur += itemHTML(it, 0, !v); n++;
    if (n % 40 === 0) flush();
  }
  flush();
  const hid = S.items.filter(it => it.del);
  const V = frame(), main = $('.nm-main', V);
  main.innerHTML = `${barHTML()}<div class="nm-doc" data-doc="1">${chunks[0] || ''}${L.length ? '' : emptyHTML()}</div>${hid.length ? hidHTML(hid) : ''}`;
  sideRender();
  const doc = $('[data-doc]', R);
  const rest = chunks.slice(1);
  const done = () => {
    if (tok !== S.tok) return; applyFilter();
    const back = o.pos ? restorePos(o.pos) : false; if (back) pinPos(o.pos); else if (o.y != null) window.scrollTo(0, o.y);
    if (o.flash) flash(o.flash); if (o.hl) flash(o.hl, true); if (o.lec) lecSettle(o.lec); S.posOK = true; spy(); topBtn();   /* 10-22d 강의 탭 '✎ 넘버링' — 나눠 그리기가 다 끝난 뒤 그 강의로(아래쪽 강의가 아직 없을 때 맨 위에 떨어지던 것) */
    if (o.resume && back && scrollY > 300) H.toast('마지막으로 보던 문제부터 이어서 보여 드려요', { level: 'result', id: 'nmresume', action: { label: '맨 위로', fn: () => window.scrollTo(0, 0) } });
  };
  applyFilter(true);
  if (!rest.length) { done(); return; }
  let i = 0; const step = () => { if (tok !== S.tok || !doc.isConnected) return; doc.insertAdjacentHTML('beforeend', rest[i++]); lecFill(doc); if (i < rest.length) setTimeout(step, 0); else done(); };
  setTimeout(step, 0);
}
function hidHTML(hid) { return `<details class="nm-hid"><summary>목록에서 뺀 문제 ${hid.length}개 — 다시 넣을 수 있어요(원본은 그대로)</summary>${hid.map(it => `<div class="row" data-id="${esc(it.id)}"><span class="nm-chip k-${esc(it.kind)}">${esc(KIND[it.kind] || it.kind)}</span><span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(plain(it.q).slice(0, 90))}</span><button type="button" class="nm-btn" data-act="undel">다시 넣기</button></div>`).join('')}</details>`; }
function applyFilter(initial) {   /* 숨김·표시 번호(지금 보이는 순서대로 1, 2, 3…)·강의 머리·개수만 고침 — 다시 그리지 않음 */
  const R = S.root; if (!R) return;
  if (S.app === 'rev' && S.cfg.view === 'card') { RV.deck = null; if (!initial) cardPaint(); return; }   /* 카드 복습 = 거르기를 바꾸면 카드 묶음을 다시 */
  const arts = $$('.nm-it', R), K = lecKeys(), vl = {}; let no = 0;
  for (const a of arts) { const it = S.by.get(a.dataset.id); const v = !!it && visible(it); if (a.hidden === v) a.hidden = !v; if (v) { const nb = a.querySelector('.nm-no'); const t = (++no) + '.'; if (nb.textContent !== t) nb.textContent = t; vl[K.has(it.lec) ? it.lec : ''] = 1; } }
  $$('.nm-lec', R).forEach(h => { const any = !!vl[h.dataset.lec]; if (h.hidden === any) h.hidden = !any; });
  $$('.nm-lj', R).forEach(b => b.classList.toggle('off', !vl[b.dataset.lj]));
  S.visN = no; refreshCounts(no);
  if (!initial) { const e = $('.nm-empty2', R); if (e) e.remove(); if (!no && S.items.some(it => !it.del)) $('[data-doc]', R).insertAdjacentHTML('beforeend', '<div class="nm-empty nm-empty2">조건에 맞는 문제가 없어요 — 위의 조건(✕)을 풀거나 검색어를 바꿔 보세요.</div>'); }
}
function rerenderItem(it) {
  if (S.app === 'rev' && S.cfg.view === 'card') { if (S.root && $('[data-cardv]', S.root)) cardPaint(); return; }
  const a = S.root && $(`.nm-it[data-id="${CSS.escape(it.id)}"]`, S.root); if (!a) return;
  const no = parseInt(a.querySelector('.nm-no').textContent, 10) || 0; const t = document.createElement('div'); t.innerHTML = S.app === 'rev' ? revItemHTML(it, no, a.hidden) : itemHTML(it, no, a.hidden); const n = t.firstElementChild; if (S.app !== 'rev') ['revA', 'revS'].forEach(c => { if (a.classList.contains(c)) n.classList.add(c); }); else { const hp = a.querySelector('[data-hist]'); if (hp) n.insertAdjacentHTML('beforeend', histHTML(it.id)); } a.replaceWith(n);
  refreshCounts();
}
function toph() { return parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--toph')) || 52; }
function stuckBottom() { const s = S.root && $('.nm-stick', S.root); if (!s) return toph(); return Math.max(s.getBoundingClientRect().bottom, toph()); }
function flash(id, stay) { const a = S.root && $(`.nm-it[data-id="${CSS.escape(id)}"]`, S.root); if (!a) return; a.hidden = false; if (!stay) a.scrollIntoView({ block: 'center' }); a.classList.remove('flash'); void a.offsetWidth; a.classList.add('flash'); }   /* stay = 화면은 그대로(끌어서 옮긴 자리) */
function topItem() { if (!S.root) return null; const y = stuckBottom(), arts = $$('.nm-it:not([hidden])', S.root); for (const a of arts) { const r = a.getBoundingClientRect(); if (r.bottom > y + 4) return { id: a.dataset.id, off: Math.round(r.top) }; } return null; }
function posEl(p) {   /* 그 문제 — 필터에 걸려 숨었으면 바로 뒤(없으면 앞)의 보이는 문제 */
  if (!p || !p.id || !S.root) return null;
  let a = $(`.nm-it[data-id="${CSS.escape(p.id)}"]`, S.root); if (!a) return null;
  if (a.hidden) { const vis = n => n && n.classList.contains('nm-it') && !n.hidden; let n = a.nextElementSibling; while (n && !vis(n)) n = n.nextElementSibling; if (!n) { n = a.previousElementSibling; while (n && !vis(n)) n = n.previousElementSibling; } if (!n) return null; a = n; }
  return a;
}
const posOff = p => Math.max(p.off || 0, stuckBottom() + 4);
function restorePos(p) {   /* 그 문제 자리로 — 필터에 걸려 숨었으면 바로 뒤(없으면 앞)의 보이는 문제로 */
  const a = posEl(p); if (!a) return false;
  const off = posOff(p);
  window.scrollTo(0, Math.max(0, a.getBoundingClientRect().top + scrollY - off)); requestAnimationFrame(() => { const r = a.getBoundingClientRect(); if (Math.abs(r.top - off) > 4) window.scrollBy(0, r.top - off); });
  return true;
}
let PIN = null;
function unpin() { if (PIN) { PIN.ro.disconnect(); PIN = null; } }
function pinPos(p) {   /* 10-16 그림(JB·예상 그림 자리표)이 늦게 들어와 위 문제가 길어져도 그 문제 자리 그대로 — 사용자가 스크롤·입력하기 전까지 6초 · 다른 곳(이동·찾기)이 화면을 옮겼으면 놓음 */
  unpin(); const doc = S.root && $('[data-doc]', S.root); if (!p || !doc || !window.ResizeObserver) return;
  const ro = new ResizeObserver(() => {
    if (!PIN || PIN.ro !== ro) return;
    if (Date.now() > PIN.until || !S.root || !doc.isConnected) { unpin(); return; }
    if (Math.abs(scrollY - PIN.y) > 4) { const a = posEl(PIN.p); if (!a || Math.abs(a.getBoundingClientRect().top - posOff(PIN.p)) > 8) { unpin(); return; } }   /* 스크롤이 바뀌었는데 그 문제가 제자리가 아님 = 다른 곳이 옮김 */
    restorePos(PIN.p); PIN.y = scrollY; requestAnimationFrame(() => { if (PIN && PIN.ro === ro) PIN.y = scrollY; });
  });
  PIN = { p, ro, until: Date.now() + 6000, y: scrollY }; ro.observe(doc); requestAnimationFrame(() => { if (PIN && PIN.ro === ro) PIN.y = scrollY; });
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(ev => addEventListener(ev, unpin, { once: true, passive: true, capture: true }));
}
function posNow() {   /* 지금 화면 맨 위 문제(한 점만 짚어 봄 — 빠름) · 문서 맨 위면 null */
  const R = S.root, doc = R && $('[data-doc]', R); if (!doc) return null; const y = stuckBottom() + 6, r = doc.getBoundingClientRect(); if (r.top > y - 2) return null;
  const el = document.elementFromPoint(Math.max(r.left + 48, 0), y), a = el && el.closest && el.closest('.nm-it');
  if (a && doc.contains(a) && !a.hidden) return { id: a.dataset.id, off: Math.round(a.getBoundingClientRect().top) };
  return topItem();
}
function posSave() { if (S.root && S.sj && S.posOK && document.getElementById('numv') && !(S.app === 'rev' && S.cfg.view === 'card')) H.LS.set(posKey(S.sj), posNow()); }   /* 내 넘버링 num.pos · 넘버링 복습 num.rpos(스크롤 복습만) */
function keepPos(fn) { const p = posNow(); fn(); if (p) restorePos(p); }   /* 거르기를 바꿔도 보던 자리 근처 그대로 */
function topBtn() { const b = document.querySelector('#numv .nm-top'); if (!b) return; const on = scrollY > 900; if (b.hidden === on) b.hidden = !on; }
/* 강의 바로 가기(문서는 그대로 두고 그 강의 첫 자리로) — '강의만 보기'(필터)와 다름 */
function jumpLec(k) {
  const R = S.root; if (!R) return; let el = null;
  if (S.cfg.mode === 'grp') { el = $(`.nm-lec[data-lec="${CSS.escape(k)}"]`, R); if (el && el.hidden) el = null; }
  if (!el) { const K = lecKeys(); el = $$('.nm-it:not([hidden])', R).find(a => { const it = S.by.get(a.dataset.id); return it && (K.has(it.lec) ? it.lec : '') === k; }) || null; }
  if (S.drawer) drawer(false);
  if (!el) { H.toast('이 강의 문제는 지금 필터·검색에 걸려 안 보여요 — 위의 조건(✕)을 풀어 보세요'); return; }
  const s = S.root && $('.nm-stick', S.root), y = el.getBoundingClientRect().top + scrollY - toph() - (s ? s.offsetHeight : 0) - 6;
  window.scrollTo(0, Math.max(0, y)); setCur(k);
}
function lecSettle(k) {   /* 10-22d 그 강의 머리로 — 위 그림이 늦게 들어와 밀리면 1.5초 동안 다시 맞춤(사용자가 스크롤·터치·키를 쓰면 멈춤) */
  let dead = false; const ev = ['wheel', 'touchstart', 'keydown', 'mousedown'], stop = () => { dead = true; ev.forEach(e => removeEventListener(e, stop, true)); };
  ev.forEach(e => addEventListener(e, stop, { capture: true, passive: true }));
  const run = () => { if (dead || !S.root) return; const h = $(`.nm-lec[data-lec="${CSS.escape(k)}"]`, S.root); if (h && !h.hidden && Math.abs(h.getBoundingClientRect().top - (toph() + (($('.nm-stick', S.root) || {}).offsetHeight || 0) + 6)) < 8) return; jumpLec(k); };
  run(); [200, 600, 1100, 1600].forEach(ms => setTimeout(run, ms)); setTimeout(stop, 1700);
}
function setCur(k) {
  if (k === S.curLec) return; S.curLec = k; const R = S.root; if (!R) return;
  $$('.nm-lj.cur', R).forEach(b => b.classList.remove('cur'));
  const b = $(`.nm-lj[data-lj="${CSS.escape(k)}"]`, R); if (b) { b.classList.add('cur'); const sd = b.closest('.nm-side'); if (sd && sd.scrollHeight > sd.clientHeight) { const t = b.offsetTop, h = sd.clientHeight; if (t < sd.scrollTop + 40 || t > sd.scrollTop + h - 120) sd.scrollTop = Math.max(0, t - h / 2); } }
  const c = $('.nm-ctx [data-act=ctx] span', R); if (c) { const l = lecOf(k); c.textContent = l ? '› ' + l.t : '› 강의'; }
}
function spy() {   /* 지금 화면 맨 위 문제의 강의 → 사이드바 '강의 바로 가기'에 표시(스크롤 중 0.12초마다 한 번 · 한 점만 짚어 봄) */
  spyT = 0; const R = S.root; if (!R || !document.getElementById('numv')) return;
  const doc = $('[data-doc]', R); if (!doc) return; const r = doc.getBoundingClientRect(), y = stuckBottom() + 16;
  if (r.top > y) { const f = $('.nm-lec:not([hidden]),.nm-it:not([hidden])', doc); if (f) pickLec(f); return; }
  const el = document.elementFromPoint(Math.max(r.left + 48, 0), y), a = el && el.closest && (el.closest('.nm-it') || el.closest('.nm-lec'));
  if (a && doc.contains(a)) pickLec(a);
}
function pickLec(a) { if (a.classList.contains('nm-lec')) { setCur(a.dataset.lec); return; } const it = S.by.get(a.dataset.id); if (it) setCur(lecKeys().has(it.lec) ? it.lec : ''); }
let spyT = 0;
function side(on) {   /* 넓은 화면 = 접기·펼치기(기억) · 좁은 화면(≤860) = 서랍 열기·닫기 */
  const V = S.root && document.getElementById('numv'); if (!V) return;
  if (innerWidth <= 860) { drawer(on == null ? !S.drawer : !!on); return; }
  const c = on == null ? S.cfg.side !== 'c' : !on; S.cfg.side = c ? 'c' : ''; cfgSave(); V.classList.toggle('sidec', c); tbKick();
}
function drawer(on) { S.drawer = !!on; const V = document.getElementById('numv'); if (V) V.classList.toggle('sideo', S.drawer); if (on) { const f = V && $('.nm-side .nm-lj.cur, .nm-side [data-act=new]', V); if (f) f.focus({ preventScroll: true }); } }
function fpOpen(on) { S.fp = !!on; if (on) S.vo = false; const R = S.root; if (!R) return; const p = $('[data-fpan]', R); if (p) p.hidden = !S.fp; const b = $('.nm-tbtn[data-act=flt]', R); if (b) { b.classList.toggle('on', S.fp); b.setAttribute('aria-expanded', String(S.fp)); } const v = $('.nm-vopt', R); if (v && on) v.classList.remove('open'); }
function voOpen(on) { S.vo = !!on; if (on) fpOpen(false); S.vo = !!on; const R = S.root; if (!R) return; const v = $('.nm-vopt', R); if (v) v.classList.toggle('open', S.vo); const b = $('[data-act=vopt]', R); if (b) b.setAttribute('aria-expanded', String(S.vo)); }
function fClear(x) {   /* 조건 하나(x) 또는 모두 풀기 — 검색 포함 */
  const C = S.cfg;
  if (!x || x === 'q') { S.q = ''; const i = S.root && $('[data-cf=q]', S.root); if (i) i.value = ''; }
  if (!x) fKeys.forEach(k => { C.f[k] = ''; }); else if (x !== 'q') C.f[x] = '';
  cfgSave(); if (S.root) $$('.nm-fpan select[data-cf]', S.root).forEach(s => { const k = s.dataset.cf; if (k !== 'sort' && C.f[k] != null) s.value = C.f[k]; });
  applyFilter();
}

/* ---------- 편집기(누른 칸 하나만) — 작은 떠 있는 도구 막대: 자주 쓰는 것(굵게·밑줄·글자색·형광펜·번호·글머리표)만, 나머지는 ⋯ ---------- */
const COLORS = ['#000000', '#C00000', '#E36C09', '#BF4E14', '#00B050', '#0070C0', '#7030A0', '#706C65'];
const HILITE = ['#FFFF00', '#00FF00', '#00FFFF', '#FF99CC', '#FFD966', '#C6E0B4'];
const curEd = () => S.formEd || S.ed;
function tbHTML(form) {
  return `<div class="nm-tb" role="toolbar" aria-label="서식">`
    + `<button type="button" data-cmd="bold" title="굵게 (⌘/Ctrl B)"><b>B</b></button><button type="button" data-cmd="underline" title="밑줄 (⌘/Ctrl U)"><u>U</u></button>`
    + `<button type="button" data-cmd="insertUnorderedList" title="글머리 기호 목록" aria-label="글머리 기호 목록"><span class="lsi">•≡</span></button><button type="button" data-cmd="insertOrderedList" title="번호 목록" aria-label="번호 목록"><span class="lsi">1.</span></button>`
    + `<button type="button" data-pal="fc" title="글자색" aria-label="글자색"><span class="fcA">가</span></button>`
    + `<button type="button" data-pal="more" title="더보기 — 형광펜·번호·글머리표·기울임·표·그림·실행 취소" aria-label="서식 더보기">⋯</button>`
    + (form ? '' : `<i class="sep"></i><button type="button" class="done" data-cmd="done" title="편집 끝 (Esc · 바깥 누르기) — 자동 저장됨" aria-label="편집 끝">✓</button>`) + `</div>`;
}
let tbRaf = 0;
function tbKick() { if (!tbRaf) tbRaf = requestAnimationFrame(() => { tbRaf = 0; tbPlace(); palPlace(); irPlace(); }); }
function tbWatch(on) { if (on) { addEventListener('scroll', tbKick, { capture: true, passive: true }); addEventListener('resize', tbKick); } else { removeEventListener('scroll', tbKick, { capture: true }); removeEventListener('resize', tbKick); } }
function tbMount(E, box) {
  const t = document.createElement('div'); t.innerHTML = tbHTML(!!E.form); const tb = t.firstElementChild; box.appendChild(tb); E.tb = tb;
  tb.addEventListener('mousedown', e => e.preventDefault());
  tb.addEventListener('click', e => { const c = e.target.closest('[data-cmd]'), p = e.target.closest('[data-pal]'); if (c) runCmd(c.dataset.cmd); else if (p) palOpen(p, p.dataset.pal); });
  tbPlace(); tbWatch(true);
}
function tbPlace() {   /* 편집 칸 오른쪽 위(문제 칸은 오른쪽 아래 — 비어 있는 '넘버링 스토리' 머리 줄 위) · 위 막대 아래로만 · 칸이 화면 밖이면 숨김 */
  const E = curEd(); if (!E || !E.tb || !E.tb.isConnected) return;
  if (!E.el.isConnected) { E.tb.style.visibility = 'hidden'; return; }
  const tb = E.tb, fr = E.el.getBoundingClientRect(), w = tb.offsetWidth, h = tb.offsetHeight, minT = E.form ? 8 : stuckBottom() + 4;
  const art = E.f === 'q' && E.el.closest('.nm-it'), right = art ? art.getBoundingClientRect().right : fr.right;
  let y = E.f === 'q' ? fr.bottom + 4 : fr.top - h - 6; if (y < minT) y = minT;
  const vis = fr.bottom > minT + 4 && fr.top < innerHeight - 10;
  const x = Math.max(8, Math.min(right - w, innerWidth - w - 8));
  tb.style.transform = `translate(${Math.round(x)}px,${Math.round(y)}px)`; tb.style.visibility = vis ? 'visible' : 'hidden';
}
/* 10-22 사용자 '내가 사진 넣으면 사진 크기 비율 유지되돼 그냥 크기만 조정 가능' — 편집 중 그림을 누르면 오른쪽 아래 손잡이 · 끌면 너비만(높이 = 원래 비율) · 놓으면 width·height 저장 */
const IR = { img: null, h: null };
function irClose() { if (IR.h) IR.h.remove(); if (IR.img) IR.img.classList.remove('nm-isel'); IR.img = null; IR.h = null; }
function irPlace() { if (!IR.img || !IR.h) return; if (!IR.img.isConnected) { irClose(); return; } const r = IR.img.getBoundingClientRect(); IR.h.style.transform = `translate(${Math.round(r.right - 8)}px,${Math.round(r.bottom - 8)}px)`; }
function irOpen(img) {
  irClose(); const root = document.getElementById('numv'); if (!root) return; IR.img = img; img.classList.add('nm-isel');
  const h = document.createElement('div'); h.className = 'nm-irh'; h.title = '끌어서 크기 조절 — 비율 그대로'; h.setAttribute('aria-label', '그림 크기 조절'); root.appendChild(h); IR.h = h; irPlace();
  h.addEventListener('mousedown', e => e.preventDefault());
  h.addEventListener('pointerdown', e => {
    e.preventDefault(); e.stopPropagation(); const E = curEd(), r0 = img.getBoundingClientRect(), x0 = e.clientX, w0 = r0.width, ratio = (img.naturalHeight && img.naturalWidth) ? img.naturalHeight / img.naturalWidth : (r0.height / Math.max(1, r0.width)), max = Math.max(60, (E && E.el.clientWidth) || 2000);
    try { h.setPointerCapture(e.pointerId); } catch (_) {}
    const mv = ev => { const w = Math.max(40, Math.min(max, Math.round(w0 + ev.clientX - x0))); img.style.width = w + 'px'; img.setAttribute('width', String(w)); img.setAttribute('height', String(Math.round(w * ratio))); irPlace(); };
    const up = () => { h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); img.style.width = ''; if (curEd()) edChanged(); irPlace(); };
    h.addEventListener('pointermove', mv); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
  });
}
function palClose() { $$('.nm-pal').forEach(p => p.remove()); S.palBtn = null; }
function palOpen(btn, kind) {
  const was = $('.nm-pal'), same = was && was.dataset.k === kind && S.palBtn === btn; palClose(); if (same) return;
  const E = curEd(); if (!E) return; const box = E.tb && E.tb.parentNode; if (!box) return;
  const p = document.createElement('div'); p.className = 'nm-pal' + (kind === 'more' ? ' more' : ''); p.dataset.k = kind; p.setAttribute('role', 'menu');
  if (kind === 'fc') p.innerHTML = COLORS.map(c => `<button type="button" data-fc="${c}" title="${c}" style="background:${c}"></button>`).join('') + `<button type="button" class="wide" data-fc="">기본색</button>`;
  else if (kind === 'hl') p.innerHTML = HILITE.map(c => `<button type="button" data-hl="${c}" title="${c}" style="background:${c}"></button>`).join('') + `<button type="button" class="wide" data-hl="">형광펜 지우기</button>`;
  else { const inT = !!cellAt();   /* 표 안이면 줄·칸 고치기, 밖이면 표 넣기만 */
    p.innerHTML = `<div class="hlr"><span>형광펜</span>${HILITE.map(c => `<button type="button" data-hl="${c}" title="형광펜" aria-label="형광펜 ${c}" style="background:${c}"></button>`).join('')}<button type="button" class="x" data-hl="" title="형광펜 지우기" aria-label="형광펜 지우기">✕</button></div><hr>`
      + [['cmd', 'insertOrderedList', '1.  번호 목록'], ['cmd', 'insertUnorderedList', '•  글머리표'], ['cmd', 'italic', '<i>기울임</i><small>⌘/Ctrl I</small>'], ['cmd', 'removeFormat', '서식 지우기'], '-'].concat(inT ? [['tb', 'row', '표: 아래에 줄 더하기'], ['tb', 'col', '표: 오른쪽에 칸 더하기'], ['tb', 'drow', '표: 이 줄 빼기'], ['tb', 'dcol', '표: 이 칸 빼기'], ['tb', 'dtbl', '표 지우기']] : [['tb', 'ins2', '표 넣기 2×2'], ['tb', 'ins3', '표 넣기 3×3']], [['cmd', 'img', '그림 넣기'], '-', ['cmd', 'undo', '↶ 실행 취소<small>⌘/Ctrl Z</small>'], ['cmd', 'redo', '↷ 다시 실행']]).map(x => x === '-' ? '<hr>' : `<button type="button" class="wide" data-${x[0]}="${x[1]}">${x[2]}</button>`).join(''); }
  box.appendChild(p); S.palBtn = btn; palPlace();
  p.addEventListener('mousedown', e => e.preventDefault());
  p.addEventListener('click', e => {
    const E2 = curEd(); if (!E2) return; const fc = e.target.closest('[data-fc]'), hl = e.target.closest('[data-hl]'), tb = e.target.closest('[data-tb]'), c = e.target.closest('[data-cmd]');
    if (fc) { E2.el.focus({ preventScroll: true }); document.execCommand('foreColor', false, fc.dataset.fc || '#000000'); palClose(); edChanged(); }
    else if (hl) { E2.el.focus({ preventScroll: true }); document.execCommand('hiliteColor', false, hl.dataset.hl || 'transparent'); palClose(); edChanged(); }
    else if (tb) { E2.el.focus({ preventScroll: true }); palClose(); tblOp(tb.dataset.tb); }
    else if (c) { palClose(); runCmd(c.dataset.cmd); }
  });
}
function palPlace() { const p = $('.nm-pal'), b = S.palBtn; if (!p || !b || !b.isConnected) return; const r = b.getBoundingClientRect(), w = p.offsetWidth, h = p.offsetHeight; let y = r.bottom + 4; if (y + h > innerHeight - 8) y = Math.max(8, r.top - h - 4); p.style.left = Math.round(Math.max(8, Math.min(r.right - w, innerWidth - w - 8))) + 'px'; p.style.top = Math.round(y) + 'px'; }
function edChanged() { if (S.ed) edInput(); tbKick(); }
function edNext(d) {   /* 지금 칸을 저장하고 보이는 다음(이전) 문제의 같은 칸으로 — 넘버링 스토리를 연달아 쓰기 */
  const E = S.ed; if (!E) return; const f = E.f, id = E.it.id; endEdit();
  const arts = $$('.nm-it:not([hidden])', S.root), i = arts.findIndex(a => a.dataset.id === id), a = arts[i + d];
  if (!a) { H.toast(d > 0 ? '마지막 문제예요' : '첫 문제예요', { id: 'nmnext', replace: true }); return; }
  const it = S.by.get(a.dataset.id), el = a.querySelector(`.nm-c[data-f="${f}"]`); if (!it || !el) return;
  const r = a.getBoundingClientRect(); if (r.top < toph() + 40 || r.top > innerHeight * 0.55) window.scrollTo(0, Math.max(0, r.top + scrollY - toph() - 90));
  startEdit(el, it, f);
}
function startEdit(el, it, f, ev) {
  if (S.ed && S.ed.el === el) return;
  { const art = el.closest && el.closest('.nm-it'); if (art) { art.classList.add(f === 'st' ? 'revS' : 'revA'); if (S.app === 'rev' && f !== 'q' && art.classList.contains(f === 'st' ? 'hS' : 'hA')) hidSet(f === 'st' ? 's' : 'a', it.id, false); } }   /* 복습에서 가린 칸을 고치면 그 칸은 보임 */
  endEdit();
  if (!el.isConnected) { el = S.root && $(`.nm-it[data-id="${CSS.escape(it.id)}"] .nm-c[data-f="${f}"]`, S.root); if (!el) return; }   /* 같은 문제의 다른 칸을 고치다 왔으면 그 문제가 새로 그려짐 */
  const orig = it[f] || '';
  el.innerHTML = disp(orig) || '<p><br></p>';
  el.contentEditable = 'true'; el.spellcheck = false;
  let o0 = toStore(el.innerHTML); if (isEmpty(o0)) o0 = '';
  const base = isEmpty(orig) ? '' : o0;   /* 브라우저·정리를 한 번 거친 같은 글 — 열었다 닫기만 하면 '고침'이 생기지 않게 */
  S.ed = { el, it, f, orig: orig, norm0: base, t: 0, saved: base, tb: null };
  tbMount(S.ed, document.getElementById('numv'));
  try { document.execCommand('styleWithCSS', false, true); document.execCommand('defaultParagraphSeparator', false, 'p'); } catch (e) {}
  el.focus({ preventScroll: true });
  const sel = getSelection();
  let r = null;
  if (ev && ev.clientX != null) { if (document.caretRangeFromPoint) r = document.caretRangeFromPoint(ev.clientX, ev.clientY); else if (document.caretPositionFromPoint) { const p = document.caretPositionFromPoint(ev.clientX, ev.clientY); if (p) { r = document.createRange(); r.setStart(p.offsetNode, p.offset); } } }
  if (!r || !el.contains(r.startContainer)) { r = document.createRange(); r.selectNodeContents(el); r.collapse(false); }
  sel.removeAllRanges(); sel.addRange(r);
}
function edInput() { const E = S.ed; if (!E) return; irPlace(); saveState('ing'); clearTimeout(E.t); E.t = setTimeout(edSave, 700); if (E.f === 'q') tbKick(); }
function edSave() {
  const E = S.ed; if (!E) return; clearTimeout(E.t); E.t = 0;
  let h = toStore(E.el.innerHTML); if (isEmpty(h)) h = '';
  if (h === E.saved) { saveState('ok'); return; }
  const it = E.it;
  if (it.stale) reloadIt(it);   /* 편집 중 다른 창에서 이 문제를 고쳤음 — 저장된 글을 다시 읽어 다른 칸은 그쪽 것으로(지금 칸만 내 글) */
  if (E.saved === E.norm0 && h !== E.norm0) it.prev = { f: E.f, h: E.orig, at: now() };   /* 이번 편집 전 글 = 되돌리기 한 칸 */
  if ((E.f === 'q' || E.f === 'a') && it.kind !== 'seed' && it.kind !== 'user' && it[E.f + '0'] == null) it[E.f + '0'] = E.orig;   /* JB·예상·Word 가져온 원본 사본(처음 고칠 때) */
  it[E.f] = h === E.norm0 ? E.orig : h; touch(it); E.saved = h; it._ty = null;   /* 원래 글로 되돌려 쓰면 원본 그대로(작업본 아님) */
  put(it);
}
function reloadIt(it) { it.stale = 0; let r = null; try { const v = sGet(keyI(it.s, it.id)); r = v ? JSON.parse(v) : null; } catch (_) {} if (r) Object.assign(it, it.kind === 'seed' ? mkSeed(it.s, it.base, r, it.oi, S.seed) : mkRec(it.s, r), { _t: null, _ty: null, _k: null, _qd: null }); }
function endEdit(silent) {
  const E = S.ed; if (!E) return; edSave(); S.ed = null; if (E.it.stale) reloadIt(E.it);   /* 고친 것 없이 닫아도 다른 창의 글로 맞춤 */
  try { E.el.contentEditable = 'false'; E.el.removeAttribute('contenteditable'); } catch (e) {}
  if (E.tb && E.tb.isConnected) E.tb.remove(); palClose(); irClose(); if (!S.formEd) tbWatch(false);
  if (!silent && E.el.isConnected) rerenderItem(E.it);
}
function cellAt() { const s = getSelection(), E = curEd(); if (!s.rangeCount || !E) return null; let n = s.anchorNode; while (n && n !== E.el) { if (n.nodeType === 1 && (n.tagName === 'TD' || n.tagName === 'TH')) return n; n = n.parentNode; } return null; }
function replaceNode(node, html) { const r = document.createRange(); r.selectNode(node); const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('insertHTML', false, html); }
function tblOp(k) {
  const E = curEd(); if (!E) return;
  if (k === 'ins2' || k === 'ins3') { const n = k === 'ins2' ? 2 : 3; document.execCommand('insertHTML', false, '<table>' + Array.from({ length: n }, () => '<tr>' + Array.from({ length: n }, () => '<td><p><br></p></td>').join('') + '</tr>').join('') + '</table><p><br></p>'); edChanged(); return; }
  const td = cellAt(); if (!td) { H.toast('표 안의 칸을 먼저 누르세요'); return; }
  const tr = td.parentNode, tb = td.closest('table'), ci = [...tr.children].indexOf(td), t2 = tb.cloneNode(true), rows = [...t2.querySelectorAll('tr')], ri = [...tb.querySelectorAll('tr')].indexOf(tr);
  if (k === 'row') { const nr = document.createElement('tr'); for (let i = 0; i < rows[ri].children.length; i++) { const c = document.createElement('td'); c.innerHTML = '<p><br></p>'; nr.appendChild(c); } rows[ri].after(nr); }
  else if (k === 'col') rows.forEach(r => { const c = document.createElement('td'); c.innerHTML = '<p><br></p>'; const ref = r.children[Math.min(ci, r.children.length - 1)]; if (ref) ref.after(c); else r.appendChild(c); });
  else if (k === 'drow') { if (rows.length <= 1) { tblOp('dtbl'); return; } rows[ri].remove(); }
  else if (k === 'dcol') { rows.forEach(r => { const c = r.children[Math.min(ci, r.children.length - 1)]; if (c) c.remove(); }); if (!t2.querySelector('td,th')) { tblOp('dtbl'); return; } }
  else if (k === 'dtbl') { replaceNode(tb, '<p><br></p>'); edChanged(); return; }
  replaceNode(tb, t2.outerHTML); edChanged();
}
async function shrinkFile(file, maxW) {
  const bmp = await createImageBitmap(file); const sc = Math.min(1, (maxW || 1000) / bmp.width), w = Math.max(1, Math.round(bmp.width * sc)), h = Math.max(1, Math.round(bmp.height * sc));
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.drawImage(bmp, 0, 0, w, h); if (bmp.close) bmp.close();
  let d = cv.toDataURL('image/webp', 0.8); if (!/^data:image\/webp/.test(d)) d = cv.toDataURL('image/jpeg', 0.82);
  return { d, w: Math.min(w, 640), h: Math.round(Math.min(w, 640) * h / w) };
}
function pickImage(cb, onCancel) { const i = document.createElement('input'); i.type = 'file'; i.accept = 'image/*'; if (onCancel) i.addEventListener('cancel', onCancel); i.onchange = async () => { const f = i.files && i.files[0]; if (!f) return; try { cb(await shrinkFile(f)); } catch (e) { H.toast('그림을 열지 못했어요 — 다른 형식(png·jpg)으로 해 주세요', { level: 'error', id: 'nmimg' }); } }; i.click(); }
function runCmd(c) {
  const E = curEd(); if (!E) return; E.el.focus({ preventScroll: true });
  if (c === 'done') { if (S.ed) endEdit(); return; }
  if (c === 'img') { const sel = getSelection(), r = sel.rangeCount ? sel.getRangeAt(0).cloneRange() : null; E.busy = true;
    const back = () => { removeEventListener('focus', back); setTimeout(() => { if (curEd() === E && E.busy === true) { E.busy = false; E.el.focus({ preventScroll: true }); } }, 900); }; addEventListener('focus', back);
    pickImage(im => { E.busy = false; if (curEd() !== E) return; E.el.focus({ preventScroll: true }); if (r) { sel.removeAllRanges(); sel.addRange(r); } document.execCommand('insertHTML', false, `<img src="${im.d}" width="${im.w}" height="${im.h}" alt="">`); edChanged(); }, () => { E.busy = false; if (curEd() === E) E.el.focus({ preventScroll: true }); }); return; }
  try { document.execCommand(c, false, null); } catch (e) {}
  edChanged();
}
async function onPaste(e) {
  const E = curEd(); if (!E) return; const cd = e.clipboardData; if (!cd) return;
  const files = [...(cd.files || [])].filter(f => /^image\//.test(f.type)), h = cd.getData('text/html'), t = cd.getData('text/plain');
  e.preventDefault();
  if (h) { S.pasteLost = 0; const c = sanitize(h, { paste: true }); document.execCommand('insertHTML', false, c); if (S.pasteLost && !files.length) H.toast('Word 안의 그림은 글과 함께 복사되지 않아요 — 그림만 따로 복사해 붙여 넣거나 ⋯ → [그림 넣기]로 넣어 주세요', { level: 'result' }); }
  else if (files.length) { for (const f of files) { try { const im = await shrinkFile(f); if (curEd() !== E) return; E.el.focus({ preventScroll: true }); document.execCommand('insertHTML', false, `<img src="${im.d}" width="${im.w}" height="${im.h}" alt="">`); } catch (_) {} } }
  else if (t) document.execCommand('insertText', false, t);
  if (curEd() === E) edChanged();
}

/* ---------- 메뉴(⋯) ---------- */
function menuClose() { $$('.nm-menu', document).forEach(m => m.remove()); }
function menuOpen(btn, items) {
  menuClose(); const R = $('#numv'); if (!R) return;
  const m = document.createElement('div'); m.className = 'nm-menu'; m.setAttribute('role', 'menu');
  m.innerHTML = items.map(x => x === '-' ? '<hr>' : `<button type="button" role="menuitem" data-mi="${esc(x[0])}"${x[2] ? ` class="${x[2]}"` : ''}>${esc(x[1])}</button>`).join('');
  R.style.position = 'relative'; R.appendChild(m);
  const r = btn.getBoundingClientRect(), rr = R.getBoundingClientRect(), mw = m.offsetWidth;
  m.style.left = Math.max(0, Math.min(r.right - rr.left - mw, rr.width - mw)) + 'px'; m.style.top = (r.bottom - rr.top + 4) + 'px';
  const f = m.querySelector('button'); if (f) f.focus({ preventScroll: true });
  return m;
}
function itemMenu(btn, it) {
  const orig = it.kind === 'seed' ? (it.q !== it.base.q || it.a !== it.base.a) : (it.q0 != null || it.a0 != null);
  const canMove = S.cfg.sort === 'lec' || S.cfg.sort === 'own';
  const L = [[it.done ? 'undone' : 'done', it.done ? '완성 해제' : '✓ 완성으로 표시'], ['editq', '문제 수정'], ['edita', '답안 수정'], ['det', '출처·연도·태그·참고 보기/고치기'], '-',
    ['up', '위로 옮기기' + (canMove ? '' : ' (정렬: 사용자 지정으로)')], ['down', '아래로 옮기기' + (canMove ? '' : ' (정렬: 사용자 지정으로)')], ['lec', '다른 강의로 옮기기'], ['copy', '복사해서 새 문제로'], '-'];
  if (it.prev) L.push(['prev', '마지막 수정 전으로 되돌리기 (' + ({ q: '문제', a: '답안', st: '스토리' }[it.prev.f] || '') + ' · ' + new Date(it.prev.at).toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' }) + ')']);
  if (orig) L.push(['orig', '문제·답안을 원본으로 되돌리기']);
  const s0 = it.src.find(s => s.t === 'jb' || s.t === 'pred'); if (s0 && H.PACKS[s0.s]) L.push(['open', s0.t === 'jb' ? 'JB 기출 원본 열기' : '예상문제 원본 열기']);
  L.push('-', ['del', '목록에서 빼기(원본은 그대로)', 'warn']);
  const m = menuOpen(btn, L); if (!m) return;
  m.addEventListener('click', e => { const b = e.target.closest('[data-mi]'); if (!b) return; menuClose(); itemAct(b.dataset.mi, it, btn); });
}
function itemAct(k, it, btn) {
  if (S.ed && S.ed.it === it) endEdit(true);   /* 고치던 글을 먼저 저장(다시 그릴 때 사라지지 않게) */
  if (k === 'done' || k === 'undone') { it.done = k === 'done'; touch(it); put(it); rerenderItem(it); applyFilter(); return; }
  if (k === 'det') { detOpen(it); return; }
  if (k === 'editq' || k === 'edita') { const f = k === 'editq' ? 'q' : 'a', el = S.root && $(`.nm-it[data-id="${CSS.escape(it.id)}"] .nm-c[data-f="${f}"]`, S.root); if (el) startEdit(el, it, f); return; }
  if (k === 'up' || k === 'down') { moveItem(it, k === 'up' ? -1 : 1); return; }
  if (k === 'lec') { lecPick(btn, l => { it.lec = l; touch(it); put(it); render({ flash: it.id }); }); return; }
  if (k === 'copy') { const n = newItem({ s: it.s, lec: it.lec, q: it.q, a: it.a, st: it.st, note: it.note, tags: it.tags.slice(), yrs: it.yrs.slice(), src: it.src.map(s => Object.assign({}, s)), o: it.o + 0.5 }); renumber(); render({ flash: n.id }); H.toast('복사했어요 — 바로 아래에 새 문제로'); return; }
  if (k === 'prev') { const p = it.prev; const cur = it[p.f]; if ((p.f === 'q' || p.f === 'a') && it.kind !== 'seed' && it.kind !== 'user' && it[p.f + '0'] == null) it[p.f + '0'] = cur;   /* 원본으로 → 되돌리기: 원본 사본을 다시 남김 */ it[p.f] = p.h; it.prev = { f: p.f, h: cur, at: now() }; touch(it); it._ty = null; put(it); rerenderItem(it); H.toast('되돌렸어요 — 한 번 더 누르면 다시 앞으로'); return; }
  if (k === 'orig') { ask('이 문제의 문제·답안을 원본 글로 되돌릴까요?\n(넘버링 스토리는 그대로예요)', { ok: '원본으로' }).then(y => { if (y) itemAct('orig!', it, btn); }); return; }
  if (k === 'orig!') { const oq = it.q, oa = it.a; if (it.kind === 'seed') { it.q = it.base.q; it.a = it.base.a; } else { if (it.q0 != null) { it.q = it.q0; it.q0 = undefined; } if (it.a0 != null) { it.a = it.a0; it.a0 = undefined; } } it.prev = oq !== it.q ? { f: 'q', h: oq, at: now() } : oa !== it.a ? { f: 'a', h: oa, at: now() } : it.prev; touch(it); it._ty = null; put(it); rerenderItem(it); H.toast('원본으로 되돌렸어요 — ⋯ 메뉴 \'마지막 수정 전으로\'로 고친 글을 다시 볼 수 있어요'); return; }
  if (k === 'open') { const s0 = it.src.find(s => s.t === 'jb' || s.t === 'pred'); if (s0 && s0.t === 'jb' && jbRef(it)) { jbGo(it, btn); return; } jumpOrig(s0); return; }   /* JB 원본 = 'JB 문제' 단추와 같이(답 펼침 · ↩ 돌아가기) */
  if (k === 'del') { it.del = true; touch(it); put(it); S.sel.delete(it.id); render({ pos: topItem() }); H.toast('목록에서 뺐어요 — 맨 아래 \'목록에서 뺀 문제\'에서 다시 넣을 수 있어요', { level: 'result', action: { label: '되돌리기', fn: () => { it.del = false; touch(it); put(it); render({ flash: it.id }); } } }); }
}
function jumpOrig(s0) { if (!s0) return; leave(); if (s0.t === 'jb') H.openDoc(s0.s, '_jb', null, s0.id); else H.openDoc(s0.s, s0.lec || (H.PACKS[s0.s].lect[0] || {}).k, 'pred', s0.id); }
function renumber() { /* o 값이 겹치거나 소수가 쌓이면 정수로 다시 매김(바뀐 문제만 저장) */ const L = S.items.slice().sort((a, b) => a.o - b.o); L.forEach((it, i) => { if (it.o !== i) { it.o = i; it.u = it.u || now(); put(it); } }); }
/* 순서 옮기기 — ⋯ 메뉴 '위로/아래로 옮기기'와 끌어서 옮기기가 같은 함수(moveOK → moveList → moveSteps)·같은 저장(문제마다 o · put)을 씀 */
function moveOK() { if (S.shuf && S.cfg.mode === 'all') { H.toast('섞은 순서에서는 옮길 수 없어요 — [원래대로]로 섞기를 끈 뒤 옮겨 주세요', { id: 'nmmove' }); return false; } return true; }
const moveSame = () => S.cfg.sort === 'lec';   /* 강의 순서 정렬 = 같은 강의 안에서만(강의가 먼저 정렬돼 다른 강의 문제와 바꿔도 화면이 안 바뀜) */
function moveList(it) {   /* 옮길 수 있는 줄(지금 보이는 문제 · 저장 순서) — 정렬이 강의/사용자 지정이 아니면 '사용자 지정 순서'로 바꿈 */
  if (S.cfg.sort !== 'lec' && S.cfg.sort !== 'own') { S.cfg.sort = 'own'; cfgSave(); }
  const li = lecIdx(it.lec); return ordered().filter(x => visible(x) && (!moveSame() || lecIdx(x.lec) === li));
}
function moveSteps(it, L, n) {   /* 이웃과 o를 한 칸씩 n번 바꿈(위로 = 음수) → 바뀐 문제만 한 번씩 저장 · 바뀐 문제 수 */
  const ch = new Set(), d = n < 0 ? -1 : 1; let i = L.indexOf(it);
  for (let s = 0; i >= 0 && s < Math.abs(n); s++) {
    const j = i + d; if (j < 0 || j >= L.length) break;
    const o = L[j]; const t = it.o; it.o = o.o; o.o = t; if (it.o === o.o) { it.o += d * 0.5; }
    L[i] = o; L[j] = it; i = j; ch.add(it); ch.add(o);
  }
  for (const x of ch) { touch(x); put(x); }
  return ch.size;
}
function moveItem(it, d) {
  if (!moveOK()) return;
  const L = moveList(it); const i = L.indexOf(it), j = i + d;
  if (i < 0 || j < 0 || j >= L.length) { H.toast(d < 0 ? '맨 위예요' : '맨 아래예요'); return; }
  moveSteps(it, L, d); render({ flash: it.id });
}
/* ---------- 끌어서 순서 바꾸기(10-11 사용자: '메뉴 눌러서 위로 옮기기 누르지 않아도 … 번호 앞에 커서 올리면 직접 드래그해서') ----------
   번호 앞 손잡이(⋮⋮)를 끌어 다른 문제 위·아래에 놓기 · 놓일 자리 선 · 화면 끝 근처 자동 스크롤 · Esc = 취소 · 손가락은 길게(0.3초) 누른 뒤
   놓으면 moveSteps(메뉴와 같은 한 칸씩 바꾸기)를 여러 칸 · 섞은 순서는 막음(메뉴와 같은 안내) · 강의 순서 정렬은 같은 강의 안에서만 · 알림 '되돌리기' */
const DG = { s: null, noclick: 0 };
function dragDown(e, h) {
  if (S.app === 'rev' || DG.s || (e.pointerType === 'mouse' && e.button !== 0)) return;
  const art = h.closest('.nm-it'), it = art && S.by.get(art.dataset.id); if (!it || art.hidden) return;
  const touchy = e.pointerType === 'touch';   /* 마우스: 글 선택·포커스 이동은 아래 mousedown(잡기)에서 막음 — 고치던 칸은 그대로 */
  const s = DG.s = { it, art, h, id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, on: false, touch: touchy, tm: 0, raf: 0, tgt: null, out: false };
  try { h.setPointerCapture(e.pointerId); } catch (_) {}
  addEventListener('pointermove', dragMove, true); addEventListener('pointerup', dragUp, true); addEventListener('pointercancel', dragCancel, true);
  if (touchy) s.tm = setTimeout(() => { if (DG.s === s && !s.on) { if (dragBegin()) { if (navigator.vibrate) try { navigator.vibrate(8); } catch (_) {} dragKick(); } else dragEnd(); } }, 300);
}
function dragMove(e) {
  const s = DG.s; if (!s || e.pointerId !== s.id) return;
  s.x = e.clientX; s.y = e.clientY;
  if (!s.on) {
    const far = Math.abs(s.x - s.x0) + Math.abs(s.y - s.y0);
    if (s.touch) { if (far > 10) dragEnd(); return; }   /* 손가락: 길게 누르기 전에 움직이면 끌기 아님 */
    if (far < 5) return;
    if (!dragBegin()) { dragEnd(); return; }
  }
  e.preventDefault(); dragKick();
}
function dragBegin() {
  const s = DG.s; if (!s) return false;
  if (!moveOK()) return false;
  const li = lecIdx(s.it.lec), same = moveSame();
  s.cands = $$('.nm-it:not([hidden])', S.root).filter(a => { if (!same) return true; const x = S.by.get(a.dataset.id); return !!x && lecIdx(x.lec) === li; });
  s.si = s.cands.indexOf(s.art); if (s.si < 0) return false;
  const V = document.getElementById('numv'); if (!V) return false;
  menuClose(); palClose();
  s.on = true; V.classList.add('nm-dg'); s.art.classList.add('nm-dsrc');
  const ln = document.createElement('div'); ln.className = 'nm-dline'; ln.hidden = true; V.appendChild(ln); s.ln = ln;
  const g = document.createElement('div'); g.className = 'nm-dghost'; g.innerHTML = `<b>${esc(s.art.querySelector('.nm-no').textContent)}</b>${esc(plain(s.it.q).replace(/\s+/g, ' ').trim().slice(0, 60) || '문제')}`; V.appendChild(g); s.g = g;
  try { getSelection().removeAllRanges(); } catch (_) {}
  return true;
}
function dragKick() { const s = DG.s; if (s && s.on && !s.raf) s.raf = requestAnimationFrame(dragFrame); }
function dragFrame() {
  const s = DG.s; if (!s || !s.on) return; s.raf = 0;
  const top = stuckBottom(), y = s.y, zone = 56; let v = 0;   /* 화면 위·아래 끝 근처 = 자동 스크롤(끝에 가까울수록 빠르게) */
  if (y < top + zone) v = -Math.min(28, Math.ceil((top + zone - y) / 2.5)); else if (y > innerHeight - zone) v = Math.min(28, Math.ceil((y - innerHeight + zone) / 2.5));
  if (v) { const y0 = scrollY; window.scrollBy(0, v); if (scrollY === y0) v = 0; }
  const C = s.cands, n = C.length; let lo = 0, hi = n;   /* 손가락·마우스 위치 아래 첫 문제(가운데 기준) — 보이는 순서라 반씩 좁혀 찾음 */
  while (lo < hi) { const m = (lo + hi) >> 1, r = C[m].getBoundingClientRect(); if (r.top + r.height / 2 > y) hi = m; else lo = m + 1; }
  const f = C[0].getBoundingClientRect(), l = C[n - 1].getBoundingClientRect();
  s.out = moveSame() && (y < f.top - 40 || y > l.bottom + 40);   /* 강의 순서 정렬에서 다른 강의 쪽으로 끌면 놓을 곳 없음 */
  const noop = lo === s.si || lo === s.si + 1;
  s.tgt = s.out || noop ? null : lo < n ? { el: C[lo], before: true, i: lo } : { el: C[n - 1], before: false, i: lo };
  const ref = lo < n ? C[lo].getBoundingClientRect() : l, ly = lo < n ? ref.top + 4 : ref.bottom - 3, g0 = parseFloat(getComputedStyle(s.art).getPropertyValue('--nmg')) || 22;
  s.ly = ly;
  if (s.tgt) { s.ln.hidden = false; s.ln.style.width = Math.max(40, Math.round(ref.width - g0)) + 'px'; s.ln.style.transform = `translate(${Math.round(ref.left + g0)}px,${Math.round(ly)}px)`; } else s.ln.hidden = true;
  const gw = s.g.offsetWidth; s.g.style.transform = `translate(${Math.round(Math.min(s.x + 14, innerWidth - gw - 8))}px,${Math.round(y - 30)}px)`;
  s.g.classList.toggle('out', s.out);
  if (v) s.raf = requestAnimationFrame(dragFrame);
}
function dragEnd() {
  const s = DG.s; if (!s) return; DG.s = null;
  clearTimeout(s.tm); if (s.raf) cancelAnimationFrame(s.raf);
  removeEventListener('pointermove', dragMove, true); removeEventListener('pointerup', dragUp, true); removeEventListener('pointercancel', dragCancel, true);
  try { if (s.h.hasPointerCapture && s.h.hasPointerCapture(s.id)) s.h.releasePointerCapture(s.id); } catch (_) {}
  if (s.ln) s.ln.remove(); if (s.g) s.g.remove(); s.art.classList.remove('nm-dsrc');
  const V = document.getElementById('numv'); if (V) V.classList.remove('nm-dg');
  return s;
}
function dragCancel(e) { if (DG.s && (!e || e.pointerId === DG.s.id)) dragEnd(); }
function dragUp(e) {
  const s0 = DG.s; if (!s0 || e.pointerId !== s0.id) return;
  if (s0.on) { s0.x = e.clientX; s0.y = e.clientY; dragFrame(); }   /* 놓은 자리로 마지막 계산 */
  const s = dragEnd(); if (!s.on) return;
  e.preventDefault(); DG.noclick = now();
  if (s.out) { H.toast('강의 순서 정렬에서는 같은 강의 안에서만 옮겨요 — 다른 강의로는 ⋯ 메뉴 \'다른 강의로 옮기기\'', { id: 'nmmove' }); return; }
  if (!s.tgt) return;
  const X = S.by.get(s.tgt.el.dataset.id); if (!X || X === s.it) return;
  dropMove(s.it, X, s.tgt.before, s.tgt.i > s.si ? s.ly - s.art.getBoundingClientRect().height : s.ly);
}
function dropMove(it, X, before, off) {   /* it을 X 바로 위(before)·아래에 — 메뉴 '위로/아래로 옮기기'를 그 칸 수만큼 */
  if (!moveOK()) return false;
  if (S.ed && S.ed.it === it) endEdit(true);
  const sort0 = S.cfg.sort, L = moveList(it), snap = new Map(L.map(x => [x, x.o])), i = L.indexOf(it), R = L.filter(x => x !== it), k = R.indexOf(X);
  if (i < 0 || k < 0) { if (sort0 !== S.cfg.sort) render({ pos: posNow() }); return false; }
  const n = (before ? k : k + 1) - i;
  const nch = n ? moveSteps(it, L, n) : 0;
  render({ pos: { id: it.id, off: Math.round(off) }, hl: it.id });
  if (!nch) return false;
  const sw = sort0 !== S.cfg.sort;
  H.toast(sw ? `정렬을 '사용자 지정 순서'로 바꿔 옮겼어요` : '순서를 옮겼어요', { level: 'result', id: 'nmdrag', replace: true, action: { label: '되돌리기', fn: () => { for (const [x, o] of snap) if (x.o !== o) { x.o = o; touch(x); put(x); } if (sw && S.cfg.sort === 'own') { S.cfg.sort = sort0; cfgSave(); } if (S.root && document.getElementById('numv') && S.app !== 'rev') render({ pos: posNow(), hl: it.id }); } } });
  return true;
}
function lecPick(btn, cb) {
  const L = S.lecs.filter(l => l.k).map(l => [l.k, l.t]).concat([['__new', '+ 새 강의 만들기…'], ['', '강의 미분류']]);
  const m = menuOpen(btn, L); if (!m) return;
  m.addEventListener('click', async e => { const b = e.target.closest('[data-mi]'); if (!b) return; menuClose(); let k = b.dataset.mi; if (k === '__new') { k = await newLecture(); if (k == null) return; } cb(k); });
}
async function newLecture(name) {
  const t = name != null ? name : await ask('새 강의 이름', { input: '', ph: '예: Space closure', ok: '만들기' });
  if (!t || !t.trim()) return null;
  const x = idx(S.sj); x.ul = x.ul || []; const k = 'U' + now().toString(36); x.ul.push({ k, t: t.trim() }); idxPut(S.sj, x); S.lecs = lectures(S.sj, S.seed); return k;
}
function detOpen(it) {
  if (S.ed && S.ed.it === it) endEdit();
  const a = $(`.nm-it[data-id="${CSS.escape(it.id)}"]`, S.root); if (!a) return;
  const old = a.querySelector('.nm-det'); if (old) { old.remove(); return; }
  const rv = it.rv && it.rv.length ? `<div><b>Word 반영 검토</b><ul>${it.rv.map(r => `<li>${esc(r.m)}${r.d ? `<br><small style="white-space:pre-wrap">${esc(r.d)}</small>` : ''}</li>`).join('')}</ul>${it.rvok ? '<span class="nm-chip s2">검토 끝</span> <button type="button" class="nm-btn" data-det="rvundo">다시 검토 필요로</button>' : '<button type="button" class="nm-btn" data-det="rvok">✓ 확인했어요(검토 끝)</button>'}</div>` : '';
  const src = `<div><b>출처</b><ul>${it.src.map((s, i) => `<li>${esc(s.lab || KIND[s.t] || s.t)}${s.yrs && s.yrs.length ? ' · ' + esc(yrsTxt(s.yrs)) : ''}${s.id && (s.t === 'jb' || s.t === 'pred') ? ` <small>(${esc(s.id)})</small>` : ''} ${(s.t === 'jb' || s.t === 'pred') && H.PACKS[s.s] ? `<button type="button" class="nm-btn" data-det="open" data-i="${i}">원본 열기</button>` : ''}${it.src.length > 1 ? ` <button type="button" class="nm-btn" data-det="unsrc" data-i="${i}">연결 끊기</button>` : ''}</li>`).join('')}</ul><div class="row"><input type="text" data-det-in="srcadd" placeholder="출처 더하기(예: 25 수업 강조, 스터디 자료)" aria-label="출처 더하기"><button type="button" class="nm-btn" data-det="srcadd">더하기</button></div></div>`;
  a.insertAdjacentHTML('beforeend', `<div class="nm-det"><label>출제 연도<input type="text" data-det-in="yrs" value="${esc(it.yrs.map(y => String(y).slice(2)).join(', '))}" placeholder="예: 25, 23, 16"></label><label>태그<input type="text" data-det-in="tags" value="${esc((it.tags || []).join(', '))}" placeholder="쉼표로 나눔"></label><label>참고사항<textarea data-det-in="note" rows="${Math.min(8, Math.max(2, (it.note || '').split('\n').length + 1))}">${esc(it.note)}</textarea></label>${src}${rv}<div class="row"><span style="color:#706C65;font-size:12.5px">${esc(KIND[it.kind] || it.kind)} · 만든 때 ${it.c ? new Date(it.c).toLocaleString('ko-KR') : '—'} · 고친 때 ${it.u ? new Date(it.u).toLocaleString('ko-KR') : '—'}</span><span class="nm-sp" style="flex:1"></span><button type="button" class="nm-btn" data-det="close">닫기</button></div></div>`);
  const d = a.querySelector('.nm-det');
  d.addEventListener('change', e => { const k = e.target.dataset.detIn; if (!k || k === 'srcadd') return; const v = e.target.value; if (k === 'yrs') it.yrs = parseYrs(v); else if (k === 'tags') it.tags = v.split(/[,，]/).map(s => s.trim()).filter(Boolean); else if (k === 'note') it.note = v.trim(); touch(it); put(it); refreshItem(it, true); });
  d.addEventListener('click', e => { const b = e.target.closest('[data-det]'); if (!b) return; const k = b.dataset.det, i = +b.dataset.i;
    if (k === 'close') { d.remove(); return; }
    if (k === 'open') { jumpOrig(it.src[i]); return; }
    if (k === 'unsrc') { const s0 = it.src[i], ov = !!(s0 && s0.id && /^(jb|pred|word)$/.test(s0.t));   /* 12-10 B-6 연결이 틀렸을 때 — 그 출처에서만 온 연도도 빼고 '다른 문제'로 기억(자료의 JB 연결 · 겹침 판정 모두 다시 잇지 않음) */
      ask('이 출처 연결을 끊을까요? (원본 문제는 그대로)' + (ov ? '\n이 출처에서만 온 출제 연도도 빠지고, 다른 문제로 기억해 다시 잇거나 겹침으로 묻지 않아요(겹침 검토 \'내가 정한 것\'에서 되돌림).' : ''), { ok: '끊기' }).then(y => { if (!y) return; const z = srcCut(it, i); touch(it); put(it);
        if (ov && z) { const lid = (it.src.find(v => v.t === 'word' && v.lib) || {}).id, P = [[it.id, srcCid(z)]]; if (lid && z.t === 'jb' && lid !== it.id) P.push([lid, srcCid(z)]); ovPut(it.s, P.map(q => q.concat([{ k: 'diff' }]))); }
        refreshItem(it, true); }); return; }
    if (k === 'srcadd') { const inp = d.querySelector('[data-det-in=srcadd]'); const v = inp.value.trim(); if (!v) return; it.src.push({ t: 'user', s: it.s, lab: v, yrs: [] }); touch(it);   /* 출처 이름의 숫자는 출제 연도로 넣지 않음(연도는 '출제 연도' 칸에서만) */ put(it); refreshItem(it, true); return; }
    if (k === 'rvok' || k === 'rvundo') { it.rvok = k === 'rvok'; touch(it); put(it); refreshItem(it, true); applyFilter(); } });
}
function refreshItem(it, keepDet) { const open = keepDet && $(`.nm-it[data-id="${CSS.escape(it.id)}"] .nm-det`, S.root); it._t = null; rerenderItem(it); if (open) detOpen(it); }

/* ---------- 새 문제·복사 ---------- */
function uid() { return 'u:' + now().toString(36) + Math.random().toString(36).slice(2, 6); }
function maxO(sj) { return S.sj === sj ? S.items.reduce((m, it) => Math.max(m, it.o || 0), -1) : 1e6 + now() / 1e7; }
function newItem(o) {
  const t = now(), it = { id: o.id || uid(), s: o.s, kind: o.kind || 'user', lec: o.lec || '', q: o.q || '', a: o.a || '', st: o.st || '', note: o.note || '', tags: o.tags || [], yrs: o.yrs || [], src: o.src || [{ t: 'user', s: o.s, lab: '직접 추가' }], ref: o.ref || null, done: false, o: o.o != null ? o.o : maxO(o.s) + 1, c: t, u: t, del: false, rv: o.rv || [], rvok: false, prev: null };
  if (!put(it)) H.toast('저장 공간이 부족해 이 기기에 바로 쓰지 못했어요 — 창을 닫기 전에 백업하세요', { level: 'error', id: 'nmquota' });
  if (S.sj === o.s) { S.items.push(it); S.by.set(it.id, it); }
  bumpIdx(o.s); return it;
}
function bumpIdx(sj) { const x = idx(sj); idxPut(sj, x); }
function richField(name, label, html, ph) { return `<label class="nm-fld"><span>${esc(label)}</span><div class="nm-rich" contenteditable="true" data-rich="${name}" data-ph="${esc(ph || '')}">${disp(html || '') || '<p><br></p>'}</div></label>`; }
function dlg(title, body, foot, o) {
  const R = $('#numv'); if (!R) return null; endEdit(true); dlgClose(); o = o || {}; if (H.toastOff) H.toastOff('nmresume');   /* 휴대폰에서 '이어서' 알림이 창 단추를 가리던 것 */
  R.insertAdjacentHTML('beforeend', `<div class="nm-ov" data-ov="1" role="dialog" aria-modal="true" aria-label="${esc(title)}"><div class="nm-dlg"><header><h3>${esc(title)}</h3><button type="button" class="nm-btn x" data-x="1" aria-label="닫기">✕ 닫기</button></header><div class="bd">${body}</div><footer>${foot || ''}</footer></div></div>`);
  const ov = $('.nm-ov', R); document.body.style.overflow = 'hidden';
  const close = () => { if (o.dirty && o.dirty()) ask('쓴 내용이 저장되지 않았어요 — 닫을까요?', { ok: '닫기', no: '계속 쓰기' }).then(y => { if (y) { if (o.drop) o.drop(); dlgClose(); } }); else { if (o.drop) o.drop(); dlgClose(); } };   /* drop = 사용자가 손으로 닫음(초안 버림 — 11-11 F1) */
  let downBg = false; ov.addEventListener('mousedown', e => { downBg = e.target === ov; });   /* 칸에서 끌다가 바깥에서 놓은 것은 닫지 않음 */
  ov.addEventListener('click', e => { if (e.target.closest('[data-x]')) { close(); return; } if (e.target === ov && downBg) close(); downBg = false; });
  ov.addEventListener('keydown', e => { if (e.key === 'Escape' && !e.defaultPrevented) { e.stopPropagation(); close(); } });
  const dd = ov.querySelector('.nm-dlg'); dd.setAttribute('tabindex', '-1'); setTimeout(() => { if (dd.isConnected && !dd.contains(document.activeElement)) dd.focus({ preventScroll: true }); }, 0);
  return ov;
}
function dlgClose() { formEnd(); $$('.nm-ov').forEach(o => o.remove()); document.body.style.overflow = ''; }
/* 화면 안 확인·입력 창 — 브라우저 confirm/prompt는 쓰지 않음(미리보기 틀·앱 보기에서 막힘) · Enter = 확인 · Esc = 취소 */
function ask(msg, o) {
  o = o || {}; const R = $('#numv'); if (!R) return Promise.resolve(o.input != null ? null : false);
  return new Promise(res => {
    const box = document.createElement('div'); box.className = 'nm-ov'; box.style.zIndex = 90; box.setAttribute('role', 'alertdialog'); box.setAttribute('aria-modal', 'true');
    box.innerHTML = `<div class="nm-dlg" style="width:min(520px,100%)"><div class="bd"><div style="white-space:pre-wrap;font-size:15px;line-height:1.55">${esc(msg)}</div>${o.input != null ? `<input type="text" data-ask-in="1" value="${esc(o.input)}" placeholder="${esc(o.ph || '')}" aria-label="${esc(o.ph || msg)}">` : ''}</div><footer><span style="flex:1"></span>${o.only ? '' : `<button type="button" class="nm-btn" data-ask="0">${esc(o.no || '취소')}</button>`}<button type="button" class="nm-btn pri" data-ask="1">${esc(o.ok || '확인')}</button></footer></div>`;
    const fin = v => { box.remove(); res(v); };
    box.addEventListener('click', e => { const b = e.target.closest('[data-ask]'); if (b) { const inp = box.querySelector('[data-ask-in]'); fin(b.dataset.ask === '1' ? (inp ? inp.value : true) : (inp ? null : false)); } else if (e.target === box) fin(o.input != null ? null : false); });
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); fin(o.input != null ? null : false); } else if (e.key === 'Enter' && !e.isComposing) { const bb = e.target.closest && e.target.closest('[data-ask]'), inp = box.querySelector('[data-ask-in]'); e.preventDefault(); e.stopPropagation(); if (bb && bb.dataset.ask === '0') fin(inp ? null : false); else fin(inp ? inp.value : true); } });   /* 단추에 포커스면 그 단추의 기본 동작(Enter = 그 단추) — '취소'에서 Enter가 확인이 되지 않게 */
    R.appendChild(box); const f = box.querySelector('[data-ask-in]') || box.querySelector('[data-ask="1"]'); if (f) f.focus();
  });
}
/* 11-11 F1 넘버링 화면을 떠날 때(leave — 허브의 다른 화면으로) 열려 있던 '새 문제 만들기'·'ChatGPT 결과 가져오기/미리 보기'에 글이 있으면 버리지 않고 초안으로 남김 — 다시 열면 이어 쓰기
   · 새 문제 = LS num.draft(이 기기 — 동기화 안 함 · 저장하거나 손으로 닫으면 지움 · 화면이 숨을 때도 써 둠) · ChatGPT = 붙여 넣은 글을 이 창 메모리에(AIDR — 다시 열면 그 글이 든 채) */
let AIDR = null, AISRC = null;
function nfGrab(ov) { const g = n => { const e = ov.querySelector(`[data-rich=${n}]`), h = e ? toStore(e.innerHTML) : ''; return isEmpty(h) ? '' : h; }, v = n => { const e = ov.querySelector(`[data-nf=${n}]`); return e ? e.value : ''; }; return { s: v('s'), lec: v('lec') === '__new' ? '' : v('lec'), q: g('q'), a: g('a'), st: g('st'), src: v('src'), yrs: v('yrs'), tags: v('tags'), note: v('note'), at: now() }; }
function draftKeep(quiet) { let kept = false;
  try { const b = document.querySelector('.nm-ov [data-nfsave]'), ov = b && b.closest('.nm-ov'); if (ov) { const d = nfGrab(ov); if (d.q || d.a || d.st) { H.LS.set('num.draft', d); kept = true; if (!quiet) H.toast('쓰던 새 문제를 초안으로 남겼어요 — 내 넘버링에서 [새 문제]를 누르면 이어 써요', { level: 'result' }); } } } catch (e) {}
  if (quiet) return kept;
  try { const t = document.querySelector('.nm-ov [data-ai=txt]'), pv = document.querySelector('.nm-ov [data-alist]'), x = t ? (t.value.trim() || AISRC || '') : pv ? (AISRC || '') : ''; if (x) { AIDR = x; kept = true; H.toast('ChatGPT 결과는 그대로 뒀어요 — [ChatGPT 결과 가져오기]를 다시 열면 이어서 해요', { level: 'result' }); } } catch (e) {}
  return kept; }
const draftDrop = () => { try { if (H.LS.get('num.draft', null)) H.LS.set('num.draft', null); } catch (e) {} };
function newForm(pre) {
  let dr = null; if (!pre) { try { const d = H.LS.get('num.draft', null); if (d && typeof d === 'object' && (d.q || d.a || d.st)) { dr = d; pre = { s: subjects().some(s => s.id === d.s) ? d.s : S.sj, lec: d.lec, q: d.q, a: d.a, st: d.st }; } } catch (e) {} }
  pre = pre || {};
  const subs = subjects(), sj = pre.s || S.sj;
  const lecOpts = sjv => { const L = sjv === S.sj ? S.lecs : lectures(sjv, (window.JBLNUM_SEED || {})[sjv]); return L.filter(l => l.k).map(l => `<option value="${esc(l.k)}"${l.k === (pre.lec != null ? pre.lec : S.cfg.f.lec) ? ' selected' : ''}>${esc(l.d || l.t)}</option>`).join('') + '<option value="">강의 미분류</option><option value="__new">+ 새 강의 만들기…</option>'; };
  const ov = dlg('새 문제 만들기', `<div class="nm-g2"><label class="nm-fld"><span>과목</span><select data-nf="s">${subs.map(s => `<option value="${esc(s.id)}"${s.id === sj ? ' selected' : ''}>${esc(s.t)}</option>`).join('')}</select></label><label class="nm-fld"><span>강의</span><select data-nf="lec">${lecOpts(sj)}</select></label></div>`
    + richField('q', '문제', pre.q, '예: ○○의 적응증 4가지를 쓰시오.') + `<div class="nm-g2">${richField('a', '답안', pre.a)}${richField('st', '넘버링 스토리 (비워 둬도 저장돼요)', pre.st)}</div>`
    + `<div class="nm-g2"><label class="nm-fld"><span>출처</span><input type="text" data-nf="src" value="직접 추가" placeholder="예: 25 수업 강조, 스터디 예상"></label><label class="nm-fld"><span>출제 연도(있으면)</span><input type="text" data-nf="yrs" placeholder="예: 25, 23"></label></div>`
    + `<div class="nm-g2"><label class="nm-fld"><span>태그</span><input type="text" data-nf="tags" placeholder="쉼표로 나눔"></label><label class="nm-fld"><span>참고사항</span><input type="text" data-nf="note"></label></div><div class="nm-warn" data-nf-msg="1"></div>`,
    `<span style="font-size:13px;color:var(--sub)">칸을 누르면 작은 서식 도구가 떠요(⋯에 표·그림·실행 취소)</span><span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">취소</button><button type="button" class="nm-btn pri" data-nfsave="1">저장</button>`,
    { dirty: () => { const o2 = document.querySelector('.nm-ov'); return !!o2 && [...o2.querySelectorAll('[data-rich]')].some(e => !isEmpty(toStore(e.innerHTML))); }, drop: draftDrop });
  if (!ov) return;
  if (dr) { ['src', 'yrs', 'tags', 'note'].forEach(n => { const e = ov.querySelector(`[data-nf=${n}]`); if (e && typeof dr[n] === 'string' && dr[n]) e.value = dr[n]; }); ov.querySelector('[data-nf-msg]').textContent = '쓰다 만 글을 이어서 열었어요(다른 화면으로 갈 때 남긴 초안) — 필요 없으면 ✕ 닫기'; }
  const sel = ov.querySelector('[data-nf=s]'), lsel = ov.querySelector('[data-nf=lec]');
  sel.addEventListener('change', async () => { if (sel.value !== S.sj) await seedOf(sel.value).catch(() => null); lsel.innerHTML = lecOpts(sel.value); });
  lsel.addEventListener('change', async () => { if (lsel.value === '__new') { const t = await ask('새 강의 이름', { input: '', ph: '예: Space closure', ok: '만들기' }); if (t && t.trim()) { const x = idx(sel.value); x.ul = x.ul || []; const k = 'U' + now().toString(36); x.ul.push({ k, t: t.trim() }); idxPut(sel.value, x); if (sel.value === S.sj) S.lecs = lectures(S.sj, S.seed); lsel.innerHTML = lecOpts(sel.value); lsel.value = k; } else lsel.value = ''; } });
  formRich(ov);
  ov.querySelector('[data-nfsave]').addEventListener('click', () => {
    const g = n => ov.querySelector(`[data-rich=${n}]`), val = n => { const h = toStore(g(n).innerHTML); return isEmpty(h) ? '' : h; };
    const q = val('q'); if (!q) { ov.querySelector('[data-nf-msg]').textContent = '문제를 써 주세요.'; g('q').focus(); return; }
    const sjv = sel.value, srcl = ov.querySelector('[data-nf=src]').value.trim() || '직접 추가', yrs = parseYrs(ov.querySelector('[data-nf=yrs]').value);
    const it = newItem({ s: sjv, lec: lsel.value === '__new' ? '' : lsel.value, q, a: val('a'), st: val('st'), note: ov.querySelector('[data-nf=note]').value.trim(), tags: ov.querySelector('[data-nf=tags]').value.split(/[,，]/).map(s => s.trim()).filter(Boolean), yrs, src: [{ t: 'user', s: sjv, lab: srcl, yrs }] });
    draftDrop(); dlgClose();
    if (sjv !== S.sj) switchSubject(sjv, { flash: it.id }); else render({ flash: it.id });
    H.toast('새 문제를 넣었어요');
  });
  setTimeout(() => { const q = ov.querySelector('[data-rich=q]'); if (q) q.focus(); }, 30);
}
function formRich(ov) {   /* 대화창 안 서식 칸: 누른 칸 위에 같은 작은 떠 있는 도구 막대(완료 단추 없음 — 저장은 대화창의 [저장]) */
  ov.addEventListener('focusin', e => { const el = e.target.closest && e.target.closest('[data-rich]'); if (!el) return; if (S.formEd && S.formEd.el === el) return; formEnd(); S.formEd = { el, form: true }; tbMount(S.formEd, ov); try { document.execCommand('styleWithCSS', false, true); document.execCommand('defaultParagraphSeparator', false, 'p'); } catch (_) {} });
  ov.addEventListener('focusout', e => { const F = S.formEd; if (!F || e.target !== F.el) return; setTimeout(() => { if (S.formEd !== F || F.busy) return; const ae = document.activeElement; if (ae && (F.el.contains(ae) || (F.tb && F.tb.contains(ae)) || (ae.closest && ae.closest('.nm-pal')))) return; formEnd(); }, 150); });
  ov.addEventListener('input', e => { if (S.formEd && S.formEd.el.contains(e.target)) tbKick(); });
  ov.addEventListener('paste', e => { if (e.target.closest && e.target.closest('[data-rich]')) onPaste(e); });
}
function formEnd() { const F = S.formEd; if (!F) return; S.formEd = null; if (F.tb) F.tb.remove(); palClose(); if (!S.ed) tbWatch(false); }

/* ---------- 기존 문제 불러오기(JB 기출·강의 예상문제) ---------- */
function pickHTML(root, sel) { const e = root.querySelector(sel); return e ? e : null; }
function lnHTML(box, skip) {
  if (!box) return '';
  const c = box.cloneNode(true); $$(skip || '.lab0', c).forEach(x => x.remove()); $$('button:not(.cite),.noann summary,details.srcd', c).forEach(x => x.remove());
  if (c.children.length && [...c.children].every(x => x.classList.contains('ln'))) return [...c.children].map(x => { const h = sanitize(x.innerHTML); return '<p>' + (x.classList.contains('hd') ? '<b>' + h + '</b>' : h) + '</p>'; }).join('');
  return sanitize(c.innerHTML);
}
function jbAns(lines) {   /* JB 답 칸 → 답(해설만 든 블록·참고 줄·첫 '답:' 글머리는 뺌) · 해설 글 · 참고(출처) 줄들 */
  if (!lines) return { a: '', ex: '', src: [] };
  const c = lines.cloneNode(true), src = [], ex = [];
  $$('.lab-src', c).forEach(x => { const t = x.textContent.replace(/^\s*(?:\[참고\]\s*[:：]?|참고\s*[:：)]?|출처\s*[:：)]|참조\s*[:：)])\s*/, '').trim(); if (t) src.push(t); x.remove(); });
  $$('.exw', c).forEach(w => { if (w.querySelector('.lab-a')) { w.replaceWith(...w.childNodes); return; }   /* 해설 안에 '답:'이 있으면 그대로 답 */
    const t = [...w.querySelectorAll('.ln')].map(l => l.textContent.trim()).filter(Boolean).join('\n').replace(/^해설\s*[:：)]?\s*/, '').trim(); if (t) ex.push(t); w.remove(); });
  $$('.lab0', c).forEach(x => x.remove());
  const f = c.querySelector('.ln'); if (f && f.classList.contains('lab-a')) { const b = f.querySelector('b'); if (b && /^\s*답\s*[:：)]?\s*$/.test(b.textContent)) b.remove(); }
  return { a: lnHTML(c, '.lab0'), ex: ex.join('\n'), src };
}
const PARSED = new Map();
/* 10-22 사용자 '예상문제 가져올 때 문제와 해설에 출처가 적혀있는데 출처 관련한 모든건 빼줘! 다만 이제 수업시간 강조 이런식으로 기존에 적힌거는 좋은데 어디 피피티 몇페이지 이런 표시는 완전 필요없어!' —
   예상문제 문제·답의 강의자료 쪽 표시(인용 칩 '<강의> p.N' · 'p.N' · '슬라이드 N' · '(25 p.N …)')만 뺌 — '26 필기'·'수업 강조' 같은 말은 그대로 · 새로 가져올 때 + 이미 가져온 예상문제(열 때 한 번) */
const CITE_RE = new Map();
function citeRe(sj) { if (CITE_RE.has(sj)) return CITE_RE.get(sj); const P = H.PACKS[sj], N = new Set(), R = /class="cite[^"]*"[^>]*>([^<]*?)\s*p\.\s*\d+[^<]*</g; for (const p of (P && P.preds) || []) { let m; R.lastIndex = 0; while ((m = R.exec(p.html || ''))) if (m[1].trim()) N.add(m[1].trim()); } const L = [...N].sort((a, b) => b.length - a.length).map(x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')); const r = L.length ? new RegExp('(?:' + L.join('|') + ')\\s*p\\.\\s*\\d+(?:\\s*[-–~]\\s*\\d+)?', 'g') : null; if (P) CITE_RE.set(sj, r); return r; }
function srcTxt(t, re) {
  if (re) t = t.replace(re, '');
  return t.replace(/\(\s*(?:\d{2}\s*)?(?:새\s*)?슬라이드\s*\d+(?:\s*[-–~·,]\s*\d+)*\s*\)/g, '')
    .replace(/\(\s*(?:\d{2}\s*)?p\.\s*\d+[^()]{0,40}\)/g, '')
    .replace(/(?:\b\d{2}\s*)?(?:새\s*)?슬라이드\s*\d+(?:\s*[-–~·,]\s*\d+)*/g, '')
    .replace(/(?:\b\d{2}\s+)?\bp\.\s*\d+(?:\s*[-–~]\s*\d+)?(?:\s*[·,]\s*(?:p\.\s*)?\d+(?:\s*[-–~]\s*\d+)?)*/g, '')
    .replace(/\(\s*[·,/—–-]?\s*\)/g, '').replace(/(?:\s*[·/]\s*){2,}/g, ' · ').replace(/[ \t\u00a0]{2,}/g, ' ').replace(/\s+([.,;:)])/g, '$1').replace(/\(\s+/g, '(');
}
function srcClean(html, sj) { if (!html || !/p\.\s*\d|슬라이드\s*\d/.test(String(html))) return html; const re = citeRe(sj), t = document.createElement('template'); t.innerHTML = html; const w = document.createTreeWalker(t.content, NodeFilter.SHOW_TEXT), ns = []; for (let n = w.nextNode(); n; n = w.nextNode()) ns.push(n); ns.forEach(n => { const v = srcTxt(n.data, re); if (v !== n.data) n.data = v; }); return t.innerHTML; }
function predSrcSync(items) { for (const it of items) { if (it.kind !== 'pred' || !it.s) continue; let ch = false; for (const f of ['q', 'a', 'q0', 'a0']) { if (it[f] == null) continue; const v = srcClean(it[f], it.s); if (v !== it[f]) { it[f] = v; ch = true; } } if (ch) { it._t = null; it._qd = null; it._qv = null; it._k = null; put(it); } } }
function jbList(sj) {
  if (PARSED.has(sj)) return PARSED.get(sj);
  const P = H.PACKS[sj]; if (!P) return [];
  const out = [], tpl = document.createElement('template');
  for (const id in P.cards) {
    tpl.innerHTML = P.cards[id]; const a = tpl.content.querySelector('article'); if (!a) continue;
    figsOf(a, 'q').forEach((im, i) => { im.setAttribute('data-jbfig', sj + '|' + id + '|q|' + i); im.removeAttribute('src'); });   /* 그림 = 자리표(화면에서 팩 그림으로) */
    figsOf(a, 'a').forEach((im, i) => { im.setAttribute('data-jbfig', sj + '|' + id + '|a|' + i); im.removeAttribute('src'); });
    const qfig = [...a.querySelectorAll(':scope > img.fig')].map(im => '<p>' + sanitize(im.outerHTML) + '</p>').join(''), afig = [...a.querySelectorAll('section.ab.jbans > img')].map(im => '<p>' + sanitize(im.outerHTML) + '</p>').join('');
    const A = jbAns(a.querySelector('section.ab.jbans .lines')), fn = (a.querySelector(':scope > .small') || {}).textContent || '';
    const q = lnHTML(a.querySelector('.qtext')) + qfig, an = A.a + afig, qp = plain(q).replace(/\s+/g, '');
    const note = [A.src.length ? '참고: ' + A.src.join(' / ') : '', A.ex ? '해설: ' + A.ex : '', /그림 문항/.test(fn) ? fn.trim() : ''].filter(Boolean).join('\n');
    out.push({ t: 'jb', s: sj, id: a.dataset.aid || (sj + ':' + id), lec: a.dataset.lec || '', yrs: (a.dataset.yrs || '').split(/\s+/).filter(Boolean).map(y => +y < 100 ? 2000 + +y : +y), prof: a.dataset.prof || '', mk: id, fmt: a.dataset.fmt || '', q, a: an, note, ph: /미복원|복원\s*불충분|복원부실/.test(qp) && qp.length < 40 });
  }
  (P.preds || []).forEach(p => {
    if (p.x || p.fn) return;   /* S3 보관(x=1)된 예상문제는 불러오기 목록에서 뺌(이미 넣은 것은 그대로) · 10-29 최종 N제(fn — 객관식 문제집)도 뺌 */
    tpl.innerHTML = p.html; const a = tpl.content.querySelector('article'); if (!a) return;
    const fig = (p.f || []).map((k, i) => { const im = a.querySelector('img[data-img="' + k + '"]'), wh = im && im.getAttribute('width') && im.getAttribute('height') ? ` width="${+im.getAttribute('width')}" height="${+im.getAttribute('height')}"` : ''; return sanitize(`<p><img data-lecimg="${sj}|${k}"${i === 0 && p.m && p.m.length ? ` data-gbm="${p.m.map(b => b.join(',')).join(';')}"` : ''}${wh}></p>`); }).join('');   /* S3 예상 f= 쪽 그림 · 그림빵(가림 상자) — 문제 쪽에 자리표로(폭·높이 = 자리 미리 잡기 — 그림이 늦게 와도 화면이 밀리지 않게) */
    a.querySelectorAll('.cite').forEach(e => e.remove());   /* 10-22 강의자료 쪽 인용 칩은 빼고 가져옴 */
    const q = srcClean(lnHTML(a.querySelector('.pq')), sj) + fig, box = a.querySelector('section.ab.jbans .pre2') || a.querySelector('section.ab.jbans');
    const kind = p.t || (a.querySelector('.ybadge i') || {}).textContent || '';
    out.push({ t: 'pred', s: sj, id: p.aid || a.dataset.aid, mk: 'P:' + (p.aid || a.dataset.aid), lec: p.k, yrs: [], prof: '', fmt: a.dataset.fmt || '', q, a: box ? srcClean(lnHTML(box, 'h5'), sj) : '', note: kind ? '예상문제 · ' + kind : '예상문제', pm: pmOf(sj, p) });
  });
  out.forEach(x => { x.ty = FMTM[x.fmt] || qType(x.q, x.a); x.key = qKey(x.q); x.cid = (x.t === 'jb' ? 'jb:' : 'pr:') + x.id; x.txt = (plain(x.q) + ' ' + plain(x.a)).toLowerCase(); });
  PARSED.set(sj, out); return out;
}
async function itemsOfSubject(sj) {   /* 다른 과목에 넣을 때의 중복 확인용 */
  if (sj === S.sj) return S.items;
  const seed = await seedOf(sj).catch(() => null), R = loadRecs(sj), L = [];
  if (seed) seed.items.forEach((b, i) => { L.push(mkSeed(sj, b, R.get(b.id), i, seed)); R.delete(b.id); });
  for (const r of R.values()) L.push(mkRec(sj, r));
  return L;
}
/* ---------- 12-10 겹침(충돌) 판정 — 사용자 "넘버링 자료의 문제랑 너가 만든 넘버링이나 예상문제, 기출이 충돌하는 경우가 있는데, 이게 누락, 오류 없게끔 … 충돌하더라도 내가 둘다 올리거나 해당 문제를 찾아서 해결할 수 있게끔"
   원칙: 틀리게 합치는 것(누락)이 두 번 들어오는 것보다 나쁨 → 자동으로 건너뛰는 것은 '같은 출처(이미 넣음)'뿐 · 자동 '같은 문제'(출처만 잇기)는 엄격하게 · 나머지는 겹침으로 남겨 사용자가 고름
   dupOf(후보 c, 내 문제들, 결정 D) — c = {t 출처 종류, id 출처 id, cid 넘버링 id 자리(jb:·pr:·lb:…), key 문제 글 키, q, a}
     have  = 그 출처를 가진 문제가 있음(뺀 문제면 back) — 건너뜀
     same  = 문제 글 키가 같고 · 짧거나 그림·표를 가리키는 문제가 아니고 · 답이 뚜렷이 다르지 않음(답 두 개가 다 12자↑인데 겹치는 글이 30% 아래면 '다름') — 또는 사용자가 '같은 문제'로 정한 쌍(w 'me')
     sim   = 글 키는 같지만 위 조건에 걸림(w 'img'·'gen'·'ans' · d 1) · 문제 글 비슷 0.75↑ · 문제 글 0.5↑이면서 답이 거의 같음(0.8↑ · w 'ansim')
     사용자가 '다른 문제임'·'둘 다 두기'로 정한 쌍(num.x.<과목>.dp)은 어느 창에서도 다시 겹침으로 보지 않음 */
const DM = new Map();   /* 12-10 창 메모리(이 화면 안에서만) — 불러오기·넘버링 자료·겹침 검토 창의 스크롤 자리·펼친 답안·고른 문제 */
const OVK = (a, b) => (a < b ? a + '|' + b : b + '|' + a);
const ovDec = sj => { const x = idx(sj); return x.dp && typeof x.dp === 'object' ? x.dp : {}; };
const IMGQ = /<img\b/i, GENQ = /그림|도표|사진|빈칸|다음중|보기/;
const ansN = h => norm(plain(h).replace(/(?:2026\s*)?참고:[\s\S]*/, '')).slice(0, 600);   /* 답 비교 키(앞 600자 · '참고:' 뒤는 뺌 — 감사 담당 ansscan과 같음) */
const ansK = it => (it._akS === it.a ? it._ak : (it._akS = it.a, it._ak = ansN(it.a)));
const qkA = it => (it._qkS === it.q ? it._qk : (it._qkS = it.q, it._qk = ansN(it.q)));
function ansRel(x, y) { if (x.length < 12 || y.length < 12 || x === y) return 0; const c = cover(x, y); return c < 0.3 || (x.length >= 30 && y.length >= 30 && dice(x, y) < 0.3) ? -1 : 0; }   /* -1 = 답이 뚜렷이 다름(짧은 쪽 글이 긴 쪽에 30%도 없음 · 또는 둘 다 30자↑인데 dice 0.3 아래 — 감사 제안 3-①) · 0 = 모름/비슷 */
/* 12-10 감사 제안 2 — 물음 낱말(장점↔단점·적응증↔금기·높은↔낮은 …) 집합이 다르면 '비슷함'에서 뺌(제목 머리만 같은 다른 문제 — 실제 자료 ⓑ 18쌍 중 12쌍 · 같은 sim 48쌍은 안 빠짐) */
const QW = ['장단점', '장점', '단점', '특징', '적응증', '금기', 'contraindication', 'indication', 'disadvantage', 'advantage', '높은', '낮은', '정의', '종류', '원인', '치료', '방법', '용어'];
function qWords(it) { if (it._qwS === it.q) return it._qw; let q = plain(it.q).toLowerCase().replace(/-/g, ''); const o = []; for (const w of QW) if (q.indexOf(w) >= 0) { o.push(w); q = q.split(w).join(' '); } if (/\bhigh\b/.test(q)) o.push('high'); if (/\blow\b/.test(q)) o.push('low'); it._qwS = it.q; return (it._qw = o.join('|')); }
function dupOf(c, items, D) {   /* 같은 출처 = 이미 있음(뺀 문제면 다시 넣기) · 같은 문제(엄격) = 출처만 잇기 · 겹침(비슷함) = 따로 넣고 검토함에 */
  let bk = null; for (const it of items) if (it.src.some(s => s.t === c.t && s.id === c.id)) { if (!it.del) return { k: 'have', it }; bk = bk || it; }   /* 합쳐서 뺀 문제에도 같은 출처가 남아 있음 — 살아 있는 문제가 먼저 */
  if (bk) return { k: 'back', it: bk };
  if (!keyOK(c.key)) return null;
  D = D || {}; const dec = it => (c.cid && it.id !== c.cid ? D[OVK(c.cid, it.id)] : null), off = it => { const r = dec(it); return !!(r && (r.k === 'diff' || r.k === 'both')); };
  for (const it of items) if (!it.del) { const r = dec(it); if (r && r.k === 'same') return { k: 'same', it, w: 'me' }; }
  const ca = c.a != null ? ansN(c.a) : null, cimg = c.q != null && IMGQ.test(c.q), gen = c.key.length < 14 || (c.key.length < 30 && GENQ.test(c.key));
  let hold = null;
  for (const it of items) {
    if (it.del || it.id === c.cid || off(it) || kOf(it) !== c.key) continue;
    const w = cimg || IMGQ.test(it.q || '') ? 'img' : gen ? 'gen' : ca != null && ansRel(ca, ansK(it)) < 0 ? 'ans' : '';
    if (!w) return { k: 'same', it }; if (!hold) hold = { k: 'sim', it, d: 1, w };
  }
  if (hold) return hold;
  const lk = c.lk || (c.t === 'pred' && c.s ? (prLinks(c.s).rev.get(c.id) || null) : null);   /* 12-10 넘버링 자료 ↔ 예상문제 '사실상 같음' 표(lib_pr.json) — 자동 합침이 아니라 겹침(확인) */
  if (lk && lk.length) { const L = new Set(lk); for (const it of items) { if (it.del || it.id === c.cid || off(it)) continue; if (L.has(it.id) || (it.src || []).some(z => L.has(srcCid(z)))) return { k: 'sim', it, d: 1, w: 'pr' }; } }
  let best = null, bs = 0, alt = null; const cw = qWords({ q: c.q != null ? c.q : c.key }), cq = c.q != null ? ansN(c.q) : c.key;
  for (const it of items) {
    if (it.del || it.id === c.cid || off(it)) continue; const k2 = kOf(it); if (!keyOK(k2)) continue;
    const d = dice(k2, c.key); if (d > bs && (d < 0.75 || qWords(it) === cw)) { bs = d; best = it; }
    if (!alt || alt.d < 0.75) {   /* 감사 제안 3-② 같은 문제인데 문제 글을 달리 적은 것·Word 표에서 문제·답이 뒤바뀐 것 — 답 dice 0.75↑(둘 다 30자↑) 또는 문제↔답 교차 dice 0.7↑ → 겹침(확인 · 자동 합침 아님) */
      const ia = ansK(it), iq = qkA(it), lr = (x, y) => Math.min(x.length, y.length) / Math.max(x.length, y.length, 1), ad = ca && ca.length >= 30 && ia.length >= 30 && lr(ca, ia) >= 0.6 ? dice(ca, ia) : 0, cx = Math.max(cq.length >= 30 && lr(cq, ia) >= 0.53 ? dice(cq, ia) : 0, ca && ca.length >= 30 && lr(ca, iq) >= 0.53 ? dice(ca, iq) : 0);   /* 길이 비가 모자라면 dice가 그 값에 못 미침 — 계산 건너뜀 */
      const v = Math.max(ad >= 0.75 ? ad : 0, cx >= 0.7 ? cx : 0); if (v && (!alt || v > alt.d)) alt = { it, d: v, w: ad >= 0.75 ? 'ansim' : 'swap' }; }
  }
  if (bs >= 0.75) return { k: 'sim', it: best, d: bs };
  if (alt) return { k: 'sim', it: alt.it, d: alt.d, w: alt.w };
  return null;
}
const OVW = { pr: '넘버링 자료가 이 예상문제와 사실상 같은 문제로 표시해 둠(lib_pr)', img: '그림이 든 문제라 글만으로는 몰라요', gen: '문제 글이 짧거나 그림·표를 가리켜요', ans: '문제 글은 같은데 답이 많이 달라요', ansim: '문제 글은 다르지만 답이 거의 같아요', swap: '한쪽의 문제 글이 다른 쪽의 답과 거의 같아요(Word 표 칸이 뒤바뀐 꼴)', jb: '넘버링 자료가 이 기출과 같은 문제로 이어 둠', me: '내가 같은 문제로 정함' };
const ovLab = z => !z ? '' : z.k === 'have' ? '이미 넣음' : z.k === 'back' ? '뺀 문제' : z.k === 'same' ? '같은 문제' : z.w === 'ans' ? '글 같음 · 답 다름' : z.w === 'pr' ? '같은 예상문제(확인)' : '비슷함 ' + Math.round(z.d * 100) + '%';
/* 10-22 사용자 '기출 문제 가져올 때는 기본적으로는 각 교수님별로 출제연도 순으로 정렬' — 교수(JB = 그 문제 최근 출제 교수 · 예상 = 강의 교수) 자리 = 그 교수의 첫 강의 순서 → 그 교수 JB 먼저(최근 출제 해 → 출제 횟수) → 예상문제 */
function sortPY(L, sj) { const lect = ((H.PACKS[sj] || {}).lect) || [], R = new Map(), lk = new Map(lect.map((l, i) => [l.k, i])); lect.forEach((l, i) => String(l.prof || '').split(/[·,()]/).map(x => x.trim()).filter(Boolean).forEach(n => { if (!R.has(n)) R.set(n, i); }));
  const pr = x => (x.t === 'jb' && x.prof && R.has(x.prof)) ? R.get(x.prof) : (lk.has(x.lec) ? lk.get(x.lec) : 999), my = x => Math.max(0, ...(x.yrs || []));
  return L.map((x, i) => [x, i]).sort((a, b) => pr(a[0]) - pr(b[0]) || (a[0].t === 'pred') - (b[0].t === 'pred') || my(b[0]) - my(a[0]) || (b[0].yrs || []).length - (a[0].yrs || []).length || a[1] - b[1]).map(z => z[0]); }
function planOf(L, target, sj) {   /* 고른 순서대로 — 앞에서 새로 넣기로 한 문제도 뒤의 같은 문제와 비교(한 묶음 안 중복 방지) · 12-10 겹침(sim)으로 따로 넣을 문제도 뒤의 후보와 견줌 */
  const pool = target.slice(), plan = [], D = ovDec(sj || S.sj);
  for (const x of L) { const d = dupOf(x, pool, D), p = { x, d }; if (!d || d.k === 'sim') { p.ni = { id: x.cid || (x.t === 'jb' ? 'jb:' : 'pr:') + x.id, q: x.q, a: x.a, _k: x.key, src: [{ t: x.t, id: x.id }], del: false, yrs: [], _plan: true }; pool.push(p.ni); } plan.push(p); }
  return plan;
}
/* 10-22d 사용자 '기출을 보다가 기출에 해당하는 넘버링으로 가고 싶으면 다 홈페이지로 나가서 다시 넘버링으로 가야' — JBL 카드의 '✎ 넘버링'
   f = { t: 'jb'|'pred', id: aid } → 이 과목 넘버링에서 그 출처를 가진 문제 · 없으면 하나만 넣음(같은 문제 = 출처만 잇기 · 뺀 문제 = 다시 넣기 · 비슷한 Word 문제(0.75↑) = 그 문제에 출처 잇기) */
function findSrc(f) { let d = null; for (const it of S.items) if ((it.src || []).some(z => z.t === f.t && z.id === f.id)) { if (!it.del) return it; d = d || it; } return d; }
function addOne(sj, f) {
  const x = jbList(sj).find(z => z.t === f.t && z.id === f.id); if (!x) return null;
  const plan = planOf([x], S.items, sj), p = plan[0];
  if (p.d && p.d.k === 'have') return p.d.it;
  const sim = p.d && p.d.k === 'sim' ? [p] : [], r = addMany(plan, sim, new Set(), sj);   /* 12-10 비슷한 문제는 따로 넣고 겹침 검토함에(옛: 비슷한 문제에 출처를 바로 이음 — 다른 문제면 사용자가 알 길이 없었음) */
  if (r.err) { H.toast('넘버링에 넣지 못했어요 — ' + r.err, { level: 'error', id: 'nmone' }); return null; }
  const it = findSrc(f); if (it) it._added = r.ask ? 'ask' : r.add ? 'add' : 'link'; return it;
}
/* 12-10 A 사용자 '기존 문제 불러오기 창을 켰다 껐다 하는 일이 많은데 그때의 분류창 즉 어떤 강의자료 어떤 교수님 창이었는지 그게 리셋되지 않고 떠있으면' — 두 창의 거르기 기억
   LS num.fcfg(이 기기 화면 설정 · 동기화 안 함 — num.cfg·num.rcfg·num.pcfg와 같은 꼴):
     i = 기존 문제 불러오기 {at: {from 넘버링 과목, sj 창에서 고른 과목}, by: {<과목>: {lec, src, yr, ty, pr, bm, so, q}}}
     l = 넘버링 자료 {at: {<과목>: 마지막으로 열어 둔 자료 id('' = 목록)}, by: {<자료 id>: {sj, prof, sec, tag, stt, q, open, sw}}}
   세션 안(DM): 목록 스크롤 자리 · 펼친 답안·겹침 · 고른 문제 — 닫고 다시 열면 보던 자리 */
const FCD = { i: { lec: '', src: '', yr: '', ty: 'ess', pr: '', bm: '', so: 'prof', q: '' }, l: { sj: '', prof: '', sec: '', tag: '', stt: 'new', q: '', open: false, sw: false } };
const fcfg = () => { const c = H.LS.get('num.fcfg', null); return c && typeof c === 'object' ? c : {}; };
function fcGet(kind, key) { const b = ((fcfg()[kind] || {}).by || {})[key], o = Object.assign({}, FCD[kind]); if (b && typeof b === 'object') for (const k in FCD[kind]) if (b[k] != null && typeof b[k] === typeof FCD[kind][k]) o[k] = b[k]; if (kind === 'i' && o.ty && !tyCfg(o.ty)) o.ty = FCD.i.ty; return o; }   /* 12-10 기억한 유형이 옛 '단답형만'(short)이면 기본(서술형·넘버링형만) */
function fcPut(kind, key, v, at) { const c = fcfg(), K = c[kind] = c[kind] && typeof c[kind] === 'object' ? c[kind] : {}; if (key) { K.by = Object.assign({}, K.by); const o = {}; for (const k in FCD[kind]) o[k] = v[k]; K.by[key] = o; } if (at !== undefined) K.at = at; H.LS.set('num.fcfg', c); }
const fcDef = (kind, v) => Object.keys(FCD[kind]).every(k => k === 'sj' || v[k] === FCD[kind][k]);
function dmOf(k) { let m = DM.get(k); if (!m) { m = { y: 0, by: 0, chk: null, op: new Set(), ov: new Set() }; DM.set(k, m); } return m; }
function dmScroll(ov, m) {   /* 스크롤 자리 = 목록(넓은 화면) · 창 본문(폰 — 목록이 늘어남) 둘 다 */
  const L = ov.querySelector('.nm-ilist'), B = ov.querySelector('.nm-dlg .bd'), D = ov.querySelector('.nm-dlg');
  const put = () => { if (L) L.scrollTop = m.y; if (B) B.scrollTop = m.by; if (D) D.scrollTop = m.dy || 0; };
  put(); requestAnimationFrame(put);
  if (L) L.addEventListener('scroll', () => { m.y = L.scrollTop; }, { passive: true }); if (B) B.addEventListener('scroll', () => { m.by = B.scrollTop; }, { passive: true }); if (D) D.addEventListener('scroll', () => { m.dy = D.scrollTop; }, { passive: true });
}
async function importDlg(o0) {
  o0 = o0 || {}; const jbl = subjects().filter(s => s.jbl && H.PACKS[s.id]);
  if (!jbl.length) { H.toast('과목 자료(JB)를 아직 불러오는 중이에요 — 잠시 뒤 다시 눌러 주세요'); return; }
  try { await libIndex(); } catch (e) {}   /* 12-10 자료 ↔ 예상문제 표(prl)를 겹침 판정에 */
  const at = (fcfg().i || {}).at || {}, has = s => jbl.some(x => x.id === s);
  const sj = o0.lec ? (has(S.sj) ? S.sj : jbl[0].id) : at.from === S.sj && has(at.sj) ? at.sj : has(S.sj) ? S.sj : jbl[0].id;   /* 강의를 지정해 열면(강의 탭 '✎ 넘버링'·'이 강의 문제 불러오기') 그 강의가 이김 */
  const st = Object.assign({ sj }, fcGet('i', sj)); let m = dmOf('i:' + sj);
  if (o0.lec) { st.lec = o0.lec; m.y = m.by = m.dy = 0; }
  st.chk = m.chk || (m.chk = new Set());
  const ov = dlg('기존 문제 불러오기 — JB 기출 · 강의 예상문제', `<div class="flt"><select data-if="sj" aria-label="과목">${jbl.map(s => `<option value="${s.id}"${s.id === sj ? ' selected' : ''}>${esc(s.t)}</option>`).join('')}</select><select data-if="lec" aria-label="강의"></select><select data-if="src" aria-label="출처"><option value="">JB 기출 + 예상문제</option><option value="jb">JB 기출만</option><option value="pred">강의 예상문제만</option></select><select data-if="yr" aria-label="출제 연도"></select><select data-if="ty" aria-label="문제 유형"><option value="ess">서술형·넘버링형만</option><option value="">전체 문제</option>${Object.keys(TYPES).map(k => `<option value="${k}">${TYPES[k]}만</option>`).join('')}</select><select data-if="pr" aria-label="출제 우선순위(예상문제)" title="예상문제 출제 우선순위 — 상·중을 고르면 예상문제만 보여요"><option value="">우선순위 전체</option><option value="상">우선 상만</option><option value="상중">우선 상+중</option></select><select data-if="bm" aria-label="★ 표시" title="JBL JB 기출·예상문제 카드에서 ★ 표시한 문제"><option value="">★ 상관없이</option><option value="1">★ 표시한 것만</option></select><select data-if="so" aria-label="정렬" title="가져오는 순서도 이대로"><option value="prof">교수별 · 최근 출제 순</option><option value="">자료 순서</option><option value="pr">우선순위 높은 순</option></select><input type="search" data-if="q" placeholder="문제·답 검색" aria-label="검색"><button type="button" class="nm-btn" data-if="clr" title="강의·출처·연도·유형·우선순위·★·정렬·검색을 처음대로(닫았다 열어도 거르기는 이 과목에 기억돼요)">거르기 초기화</button></div><div class="nm-warn" data-if-info="1"></div><div class="nm-ilist" data-ilist="1"></div>`,
    `<span data-if-sum="1" style="font-size:13.5px"></span><span style="flex:1"></span><button type="button" class="nm-btn" data-ib="sel">고른 것 추가</button><button type="button" class="nm-btn" data-ib="lec">이 강의 전체</button><button type="button" class="nm-btn" data-ib="flt">거른 결과 전체</button><button type="button" class="nm-btn" data-ib="all">과목 전체</button>`);
  if (!ov) return;
  let target = await itemsOfSubject(st.sj), list = [];
  const P = () => H.PACKS[st.sj];
  const save = () => fcPut('i', st.sj, st, { from: S.sj, sj: st.sj });
  const sel = () => { ['src', 'ty', 'pr', 'bm', 'so'].forEach(k => { const e = ov.querySelector(`[data-if=${k}]`); if (e) e.value = st[k]; }); const q = ov.querySelector('[data-if=q]'); if (q) q.value = st.q; const c = ov.querySelector('[data-if=clr]'); if (c) c.disabled = fcDef('i', st); };
  const fill = () => {
    const L = jbList(st.sj), lecs = (H.vlect ? H.vlect(P()) : P().lect);   /* 12-11 숨긴 강의는 강의 고르기 칸에서 뺌(문제는 그대로 — '모든 강의') */
    if (st.lec && !lecs.some(l => l.k === st.lec)) st.lec = '';   /* 기억한 강의·연도가 팩에서 사라졌으면 조용히 '모든 강의' */
    const ys = [...new Set(L.flatMap(x => x.yrs))].sort((a, b) => b - a); if (st.yr && !ys.includes(+st.yr)) st.yr = '';
    ov.querySelector('[data-if=lec]').innerHTML = `<option value="">모든 강의</option>` + lecs.map(l => `<option value="${esc(l.k)}"${l.k === st.lec ? ' selected' : ''}>${esc(lecDisp(l.prof, l.title))}</option>`).join('');
    ov.querySelector('[data-if=yr]').innerHTML = `<option value="">모든 연도</option>` + ys.map(y => `<option value="${y}"${String(y) === st.yr ? ' selected' : ''}>${y}년 출제</option>`).join('');
    sel();
  };
  const lecT = k => { const l = P().lect.find(x => x.k === k); return l ? lecDisp(l.prof, l.title) : k; };
  const filt = () => { const ws = st.q.toLowerCase().split(/\s+/).filter(Boolean), BM = bmSet(st.sj); const r = jbList(st.sj).filter(x => (!st.bm || !!BM[x.mk]) && (!st.lec || x.lec === st.lec) && (!st.src || x.t === st.src) && (!st.yr || x.yrs.includes(+st.yr)) && (!st.ty || (st.ty === 'ess' ? essayish(x.ty) : x.ty === st.ty)) && (!st.pr || (x.pm && st.pr.indexOf(x.pm.pr || '-') >= 0)) && ws.every(w => x.txt.indexOf(w) >= 0)); return ord(r); };
  const ord = L => st.so === 'prof' ? sortPY(L, st.sj) : st.so === 'pr' ? L.map((x, i) => [x, i]).sort((a, b) => ((PRN[(b[0].pm || {}).pr] || 0) - (PRN[(a[0].pm || {}).pr] || 0)) || a[1] - b[1]).map(z => z[0]) : L;
  let DT = null, DC = new Map(); const dupC = x => { if (DT !== target) { DT = target; DC = new Map(); } const k = x.t + '|' + x.id; if (!DC.has(k)) DC.set(k, dupOf(x, target, ovDec(st.sj))); return DC.get(k); };   /* 11-11 F3 dupOf를 (후보, 대상 판)으로 기억 — 거를 때마다 후보 × 내 문제 전부를 다시 견주던 것(대상 = 내 넘버링 목록을 다시 읽으면 새 판) */
  const chipsOf = x => `<span class="nm-chip k-${x.t}">${x.t === 'jb' ? 'JB 기출' + (x.prof ? ' · ' + esc(x.prof) : '') : '예상문제'}</span>${x.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(x.yrs))}</span>` : ''}<span class="nm-chip">${esc(lecT(x.lec))}</span>`;
  const ansP = x => `<div class="nm-ians" data-ians="1"><b>답안</b><div class="nm-c">${x.a || '<span class="nm-ph">답안 없음</span>'}</div></div>`;
  const ovP = x => x.dup ? `<div data-iovp="${esc(x.id)}">${ovPairHTML(['내 문제', ovMine(x.dup.it)], ['가져올 문제', { q: x.q, a: x.a, chips: chipsOf(x) }], ovPreActs(x.dup, { a: x.a }, x.dup.it), ovNote(x.dup))}</div>` : '';
  const ovB = d => { if (!d) return ''; const t = plain(d.it.q).replace(/\s+/g, ' ').trim(); return `<button type="button" class="nm-ivb" data-iov="1" aria-expanded="false" title="겹침 — 내 넘버링의 '${esc(t.slice(0, 120))}' · 누르면 나란히 보고 정해요">겹침: ${esc(ovLab(d))} · ${esc(t.slice(0, 18))}${t.length > 18 ? '…' : ''}</button>`; };
  const draw = () => {
    list = filt();
    const box = ov.querySelector('[data-ilist]');
    box.innerHTML = list.length ? list.map(x => { const d = dupC(x); x.dup = d; const oa = m.op.has(x.id), oo = d && m.ov.has(x.id); return `<div class="nm-irow${d && (d.k === 'have' || d.k === 'same') ? ' dup' : ''}${oa ? ' open' : ''}" data-ix="${esc(x.id)}"><input type="checkbox" data-ick="1"${st.chk.has(x.id) ? ' checked' : ''}${d && d.k === 'have' ? ' disabled' : ''} aria-label="고르기"><div><div class="t" data-iview="1" title="누르면 답안 보기">${esc(plain(x.q))}</div><div class="m"><button type="button" class="nm-ivb" data-iview="1" aria-expanded="${oa}">${oa ? '답안 접기' : '답안 보기'}</button>${bmSet(st.sj)[x.mk] ? '<span class="nm-chip bm" title="JBL에서 ★ 표시한 문제">★</span>' : ''}<span class="nm-chip k-${x.t}">${x.t === 'jb' ? 'JB 기출' + (x.prof ? ' · ' + esc(x.prof) : '') : '예상문제'}</span>${pmChips(x.pm)}${x.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(x.yrs))}</span>` : ''}<span class="nm-chip">${esc(TYPES[x.ty])}</span><span class="nm-chip" title="${esc(lecT(x.lec))}">${esc(lecT(x.lec))}</span>${x.ph ? '<span class="nm-chip rv" title="JB 원문이 복원되지 않은 문제 — 묶어 넣기(이 강의·거른 결과·과목 전체)에서는 빠져요. 직접 고르면 넣을 수 있어요">원문 미복원</span>' : ''}${ovB(d).replace('aria-expanded="false"', `aria-expanded="${!!oo}"`)}</div></div><button type="button" class="nm-btn add" data-iadd="1"${d && d.k === 'have' ? ' disabled' : ''}>${d && d.k === 'same' ? '출처 연결' : d && d.k === 'back' ? '다시 넣기' : '추가'}</button></div>${oa ? ansP(x) : ''}${oo ? ovP(x) : ''}`; }).join('') : '<div class="nm-empty">조건에 맞는 문제가 없어요.</div>';
    sum();
  };
  const sum = () => { const n = list.length, nh = list.filter(x => x.dup && x.dup.k === 'have').length, no = list.filter(x => x.dup && x.dup.k !== 'have').length; ov.querySelector('[data-if-sum]').innerHTML = `보이는 ${n}문제(이미 있음 ${nh}${no ? ' · 겹침 ' + no : ''}) · 고른 것 <b>${st.chk.size}</b>`; ov.querySelector('[data-if-info]').textContent = st.ty === 'ess' ? '서술형·넘버링형만 보는 중 — 판정은 문제 글(서술·설명·~가지 등)과 답 모양으로 해요. 빠진 문제가 있으면 유형을 \'전체 문제\'로 바꿔 직접 고르세요.' : ''; };
  const redraw = () => { save(); sel(); draw(); };
  fill(); save(); draw(); dmScroll(ov, m);
  const on = (s, ev, f) => ov.querySelector(s).addEventListener(ev, f);
  on('[data-if=sj]', 'change', async e => { st.sj = e.target.value; Object.assign(st, fcGet('i', st.sj)); m = dmOf('i:' + st.sj); st.chk = m.chk || (m.chk = new Set()); target = await itemsOfSubject(st.sj); DT = null; fill(); save(); draw(); });   /* 과목마다 따로 기억 — 그 과목에서 보던 강의로 */
  ['lec', 'src', 'yr', 'ty', 'pr', 'bm', 'so'].forEach(k => on(`[data-if=${k}]`, 'change', e => { st[k] = e.target.value; redraw(); }));
  on('[data-if=clr]', 'click', () => { Object.assign(st, FCD.i); fill(); redraw(); });
  let qt = 0; on('[data-if=q]', 'input', e => { clearTimeout(qt); qt = setTimeout(() => { st.q = e.target.value; redraw(); }, 200); });
  ov.querySelector('[data-ilist]').addEventListener('change', e => { const r = e.target.closest('[data-ix]'); if (!r || !e.target.matches('[data-ick]')) return; if (e.target.checked) st.chk.add(r.dataset.ix); else st.chk.delete(r.dataset.ix); sum(); });
  const after = row => { let n = row.nextElementSibling; const o = {}; while (n && !n.matches('[data-ix]')) { if (n.matches('[data-ians]')) o.ans = n; if (n.matches('[data-iovp]')) o.ov = n; n = n.nextElementSibling; } return o; };
  ov.querySelector('[data-ilist]').addEventListener('click', async e => {
    const pa = e.target.closest('[data-iovp] [data-ova]'); if (pa) { const id = pa.closest('[data-iovp]').dataset.iovp, x = list.find(y => y.id === id); if (!x || !x.dup) return; pa.disabled = true;
      const r = await ovPre(pa.dataset.ova, { sj: st.sj, cid: x.cid, it: x.dup.it, cand: { a: x.a, lab: x.t === 'jb' ? 'JB 기출 답' + (x.yrs.length ? ' (' + yrsTxt(x.yrs) + ')' : '') : '예상문제 답' }, back: () => importDlg(),
        add: async () => { const tg = await itemsOfSubject(st.sj), res = addMany(planOf([x], tg, st.sj), [], new Set(), st.sj); if (res.err) { H.toast('넣지 못했어요 — ' + res.err, { level: 'error', id: 'nmimp' }); return null; } H.toast(ovSum(st.sj, res), { level: 'result', id: 'nmimpok' }); return res; } });
      if (!ov.isConnected) return; if (r) { m.ov.delete(id); if (r === 'redraw') target = await itemsOfSubject(st.sj); DT = null; const y = ov.querySelector('[data-ilist]').scrollTop; draw(); ov.querySelector('[data-ilist]').scrollTop = y; } else pa.disabled = false; return; }
    const ob = e.target.closest('[data-iov]'); if (ob) { const row = ob.closest('[data-ix]'), x = list.find(y => y.id === row.dataset.ix), a = after(row); if (a.ov) { a.ov.remove(); m.ov.delete(x.id); ob.setAttribute('aria-expanded', 'false'); return; } if (x && x.dup) { (a.ans || row).insertAdjacentHTML('afterend', ovP(x)); m.ov.add(x.id); ob.setAttribute('aria-expanded', 'true'); } return; }   /* 12-10 겹침 칩 = 나란히 보기(답안 보기와 같은 꼴) */
    const wb = e.target.closest('[data-iwhy]'); if (wb) { const row = wb.closest('[data-ix]'), x = list.find(y => y.id === row.dataset.ix), ex = row.querySelector('.nm-iwhy'); if (ex) { ex.remove(); wb.setAttribute('aria-expanded', 'false'); wb.classList.remove('on'); return; } if (x && x.pm) { row.querySelector('.m').insertAdjacentHTML('afterend', `<div class="nm-iwhy"><b>근거</b> ${esc(x.pm.why || '—')}${pmYrs(x.pm).length ? ` <span class="nm-iwy">· 관련 기출 ${esc((x.pm.b || []).map(b => b.id + (b.y && b.y.length ? '(' + b.y.join('·') + ')' : '')).join(', '))}</span>` : ''}</div>`); wb.setAttribute('aria-expanded', 'true'); wb.classList.add('on'); } return; }   /* S3 '근거'는 펼쳐서(기본 접힘) */
    const v = e.target.closest('[data-iview]'); if (v) { const row = v.closest('[data-ix]'), x = list.find(y => y.id === row.dataset.ix), a = after(row), open = !a.ans; if (!open) { a.ans.remove(); m.op.delete(row.dataset.ix); } else if (x) { row.insertAdjacentHTML('afterend', ansP(x)); m.op.add(x.id); } row.classList.toggle('open', open); const vb = row.querySelector('.nm-ivb[data-iview]'); if (vb) { vb.textContent = open ? '답안 접기' : '답안 보기'; vb.setAttribute('aria-expanded', String(open)); } return; }   /* 10-10 사용자 '문제들이 다 나열되어있는데 클릭하면 답안을 볼 수 있게' */
    const b = e.target.closest('[data-iadd]'); if (!b) return; const r = b.closest('[data-ix]'); const x = list.find(y => y.id === r.dataset.ix); if (x) confirmAdd([x], st.sj, ov, async () => { target = await itemsOfSubject(st.sj); DT = null; draw(); }); });
  ov.querySelector('footer').addEventListener('click', e => { const b = e.target.closest('[data-ib]'); if (!b) return; const k = b.dataset.ib, all = jbList(st.sj);
    const L0 = k === 'sel' ? all.filter(x => st.chk.has(x.id)) : k === 'lec' ? (st.lec ? all.filter(x => x.lec === st.lec && (!st.ty || (st.ty === 'ess' ? essayish(x.ty) : x.ty === st.ty))) : null) : k === 'flt' ? list : all;
    const L = L0 && ord(k !== 'sel' ? L0.filter(x => !x.ph) : L0);   /* '미복원' 자리표 문제는 묶어 넣기에서 뺌 · 넣는 순서 = 고른 정렬(기본 교수별 · 최근 출제 순) */
    if (L == null) { H.toast('강의를 먼저 고르세요(강의 선택 칸)'); return; }
    if (!L.length) { H.toast(k === 'sel' ? '고른 문제가 없어요 — 왼쪽 네모를 눌러 고르세요' : '넣을 문제가 없어요'); return; }
    confirmAdd(L, st.sj, ov, async () => { st.chk.clear(); target = await itemsOfSubject(st.sj); DT = null; draw(); }); });
}
function confirmAdd(L, sj, ov, after) {
  itemsOfSubject(sj).then(target => {
    const plan = planOf(L, target, sj);
    const nMeta = plan.filter(p => p.d && p.d.k === 'have' && !p.d.it._plan && p.x.t === 'pred' && p.x.pm && p.d.it.src.some(z => z.t === 'pred' && z.id === p.x.id) && !pmSame(p.d.it.pm, p.x.pm)).length;   /* S3 이미 있는 예상문제 — 우선순위·근거만 새로 */
    const nNew = plan.filter(p => !p.d || p.d.k === 'back').length, nHave = plan.filter(p => p.d && p.d.k === 'have').length - nMeta, nSame = plan.filter(p => p.d && p.d.k === 'same').length, sim = plan.filter(p => p.d && p.d.k === 'sim');
    const box = document.createElement('div'); box.className = 'nm-ov'; box.style.zIndex = 70;
    box.innerHTML = `<div class="nm-dlg" style="width:min(760px,100%)"><header><h3>${esc(subjT(sj))} 넘버링에 넣기 — 확인</h3></header><div class="bd"><div>고른 문제 <b>${L.length}</b> · 새로 넣을 문제 <b>${nNew}</b> · 이미 있음(건너뜀) <b>${nHave}</b>${nMeta ? ` · 이미 있음(우선순위·근거만 새로 — 문제·답안·스토리는 그대로) <b>${nMeta}</b>` : ''} · 같은 문제(출처·연도만 연결) <b>${nSame}</b>${sim.length ? ` · 겹침(따로 넣고 확인) <b>${sim.length}</b>` : ''}</div>${sim.length ? `<div class="nm-warn">겹치는(비슷한) 문제는 기본으로 따로 넣고 '겹침 검토'에 남겨요 — 나중에 나란히 보고 합치거나 둘 다 둘 수 있어요. 지금 같은 문제라고 확실하면 체크해 출처만 연결하세요.</div><div class="nm-ilist" style="max-height:40vh">${sim.map((p, i) => `<label class="nm-irow" style="grid-template-columns:28px minmax(0,1fr)"><input type="checkbox" data-sim="${i}"><div><div class="t">${esc(plain(p.x.q))}</div><div class="m"><span class="nm-chip rv"${p.d.w ? ` title="${esc(OVW[p.d.w] || '')}"` : ''}>${esc(ovLab(p.d))}</span><span class="t" style="-webkit-line-clamp:1">내 문제: ${esc(plain(p.d.it.q))}</span></div></div></label>`).join('')}</div>` : ''}</div><footer><span style="flex:1"></span><button type="button" class="nm-btn" data-cf2="no">취소</button><button type="button" class="nm-btn pri" data-cf2="ok"${nNew + sim.length + nSame + nMeta ? '' : ' disabled'}>넣기</button></footer></div>`;
    (ov || $('#numv')).appendChild(box);
    const refocus = () => { const d = ov && ov.isConnected && ov.querySelector('.nm-dlg'); if (d) d.focus({ preventScroll: true }); };   /* 10-25 점검 C7 확인 상자를 닫은 뒤 포커스가 body로 빠져 Esc가 안 먹던 것 */
    box.addEventListener('click', e => { const b = e.target.closest('[data-cf2]'); if (!b) return; if (b.dataset.cf2 === 'no') { box.remove(); refocus(); return; }
      const simMerge = new Set($$('[data-sim]:checked', box).map(c => +c.dataset.sim));
      const r = addMany(plan, sim, simMerge, sj); box.remove(); refocus();
      if (r.err) { H.toast('넣다가 멈췄어요 — 기존 넘버링은 그대로예요: ' + r.err, { level: 'error', id: 'nmimp' }); return; }
      H.toast(ovSum(sj, r), { level: 'result', id: 'nmimpok', actions: [sj !== S.sj ? { label: '보기', fn: () => { dlgClose(); switchSubject(sj); } } : null, (r.ask || r.link) && sj === S.sj ? { label: '검토', fn: () => ovBox() } : null].filter(Boolean) });
      if (after) after(); });
  });
}
function addMany(plan, sim, simMerge, sj) {   /* 한 번에 — 기록은 사본에 먼저 만들고, 쓰다가 실패하면 이번에 쓴 키를 모두 쓰기 전 값으로(기존 문제 손상 없음) */
  const t = now(), live = sj === S.sj, before = new Map(), apply = [], dp = []; let add = 0, link = 0, skip = 0, meta = 0, ask = 0;   /* dp = 12-10 겹침 결정 기록([넘버링 id, 넘버링 id, {k}]) — 다 쓴 뒤에 num.x.<과목>.dp로 */
  let o = (live ? S.items.reduce((m, it) => Math.max(m, it.o || 0), -1) : 1e6) + 1;
  const lab = x => x.t === 'jb' ? 'JB 기출' + (x.prof ? ' · ' + x.prof : '') : '예상문제';
  const out = new Map();   /* id → {rec, fin} — 같은 문제에 출처를 여럿 이을 때도 사본 하나 */
  const made = new Map();  /* 계획 자리표 → 새 문제 */
  const srcOf = x => ({ t: x.t, s: x.s, id: x.id, lec: x.lec, yrs: x.yrs, lab: lab(x) });
  const linkTo = (it, x) => {
    const e = out.get(it.id), c = e ? e.c : Object.assign({}, it, { src: it.src.map(z => Object.assign({}, z)), yrs: it.yrs.slice() });
    if (c.src.some(z => z.t === x.t && z.id === x.id)) return false;
    c.src.push(srcOf(x)); c.yrs = [...new Set(c.yrs.concat(x.yrs))].sort((p1, p2) => p2 - p1); c.u = t; if (x.t === 'pred' && x.pm && !c.pm) c.pm = x.pm;
    out.set(it.id, { c, fin: e ? e.fin : () => { if (it !== c && !it._new) Object.assign(it, { src: c.src, yrs: c.yrs, u: t, pm: c.pm || it.pm || null, _t: null, _qd: null }); } }); return true;
  };
  for (const p of plan) {
    const x = p.x, d = p.d, si = sim.indexOf(p);
    if (d && d.k === 'have') { const it = d.it; if (x.t === 'pred' && x.pm && !it._plan && !out.has(it.id) && it.src.some(z => z.t === 'pred' && z.id === x.id) && !pmSame(it.pm, x.pm)) { const c = Object.assign({}, it, { pm: x.pm, u: t }); out.set(it.id, { c, fin: () => { it.pm = x.pm; it.u = t; } }); meta++; } else skip++; continue; }   /* S3 다시 가져오기 = 출처 메타(우선순위·근거·관련 기출)만 새로 — 문제·답·스토리·복습 기록은 그대로 */
    if (d && d.k === 'back') { const it = d.it, pm = x.t === 'pred' && x.pm ? x.pm : it.pm, c = Object.assign({}, it, { del: false, u: t, pm }); out.set(it.id, { c, fin: () => { it.del = false; it.u = t; it.pm = pm; } }); add++; continue; }   /* 뺐던 문제 = 다시 넣기(스토리 그대로) */
    if (d && (d.k === 'same' || (d.k === 'sim' && simMerge.has(si)))) { const tg = d.it._plan ? made.get(d.it) : d.it; if (p.ni && tg) made.set(p.ni, tg);   /* 따로 넣기로 했던 자리표를 이었으면 뒤의 후보도 그 문제로 */
      if (tg && linkTo(tg, x)) { link++; dp.push([x.cid || (x.t === 'jb' ? 'jb:' : 'pr:') + x.id, tg.id, d.k === 'same' && d.w !== 'me' ? { k: 'link', s: x.t + ':' + x.id, w: d.w || '' } : { k: 'same' }]); } else skip++; continue; }
    const it = { id: (x.t === 'jb' ? 'jb:' : 'pr:') + x.id, s: sj, kind: x.t, lec: x.lec, q: x.q, a: x.a, st: '', note: x.note || '', tags: [], yrs: x.yrs.slice(), src: [srcOf(x)], ref: { t: x.t, s: x.s, id: x.id }, done: false, o: o++, c: t, u: t, del: false, rv: [], rvok: false, prev: null, pm: x.pm && Object.keys(x.pm).length ? x.pm : null, _new: 1 };
    if (p.ni) made.set(p.ni, it);
    if (d && d.k === 'sim') { const tg = d.it._plan ? made.get(d.it) : d.it; if (tg) dp.push([it.id, tg.id, { k: 'ask', d: Math.round(d.d * 100) / 100, w: d.w || '' }]); ask++; } else add++;   /* 겹침 = 따로 넣고 검토함에 */
    out.set(it.id, { c: it, fin: () => { delete it._new; if (live && !S.by.has(it.id)) { S.items.push(it); S.by.set(it.id, it); } } });
  }
  try {
    for (const [id, e] of out) { const k = keyI(sj, id); if (!before.has(k)) before.set(k, sGet(k)); const r = toRec(e.c); delete r._new; sSet(k, JSON.stringify(r)); }
    const xk = 'num.x.' + sj; before.set(xk, sGet(xk)); const X = ovApply(idx(sj), dp, t); X.u = now(); sSet(xk, JSON.stringify(X));   /* 과목 정보 u도 새로(bumpIdx와 같음) + 겹침 기록 */
  } catch (e) {
    for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} }
    return { err: e && (e.name === 'QuotaExceededError' || e.code === 22) ? '이 기기 저장 공간이 부족해요' : String(e && e.message || e) };
  }
  lqDrop([...before.keys()]);   /* 다 쓴 뒤에만 대기열에서 뺌 */
  for (const e of out.values()) e.fin();
  if (live && S.root && document.getElementById('numv')) { render({ pos: topItem() }); sideRender(); }
  saveState('ok');
  return { add, link, skip, meta, ask, n: plan.length, before };
}

/* ---------- Word 파일 가져오기(미리 보고 고른 뒤) ---------- */
async function fileImport() {
  const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document';
  inp.onchange = async () => {
    const f = inp.files && inp.files[0]; if (!f) return;
    if (!/\.docx$/i.test(f.name)) { H.toast('Word(.docx) 파일만 가져올 수 있어요 — .doc·.hwp·.pdf는 Word에서 .docx로 저장해 주세요', { level: 'error', id: 'nmfile' }); return; }
    const ov = dlg('파일 가져오기 — ' + f.name, `<div class="nm-prog" data-prog="1">Word 읽는 중…</div>`, '');
    try {
      if (!window.JBLDOCX) await loadScript(H.base + 'num/docx.js?v=' + H.v);
      const r = await window.JBLDOCX.parse(await f.arrayBuffer(), { img: 'inline', maxW: 900, q: 0.72, onProgress: m => { const p = ov && ov.querySelector('[data-prog]'); if (p) p.textContent = m + '…'; } });
      if (!$('.nm-ov')) return;
      filePreview(f.name, r);
    } catch (e) { const p = ov && ov.querySelector('[data-prog]'); if (p) p.innerHTML = '⚠ ' + esc(e.message || String(e)) + '<br><small>기존 넘버링은 바뀌지 않았어요.</small>'; }
  };
  inp.click();
}
function filePreview(fname, r) {
  const subs = subjects(), title = (r.title || fname.replace(/\.docx$/i, '')).trim();
  const guess = subs.find(s => title.indexOf(s.t) >= 0 || title.indexOf(s.sh) >= 0);
  const secs = r.sections.filter(s => s.n);
  const bytes = JSON.stringify(r.items).length;
  const it2 = r.items.map((x, i) => Object.assign(x, { i, on: true }));
  const ov = dlg('파일 가져오기 — 미리 보기', `<div class="nm-g2"><label class="nm-fld"><span>넣을 과목</span><select data-fp="s">${subs.map(s => `<option value="${esc(s.id)}"${guess && guess.id === s.id ? ' selected' : ''}>${esc(s.t)}</option>`).join('')}<option value="__new"${guess ? '' : ' selected'}>+ 새 과목: ${esc(title.slice(0, 30))}</option></select></label><label class="nm-fld"><span>칸 읽기</span><select data-fp="swap"><option value="">답안 = ${r.layout === 'qrow' ? '오른쪽 칸' : '정답 칸'} · 스토리 = ${r.layout === 'qrow' ? '왼쪽 칸' : '암기법 칸'}(자동)</option><option value="1">답안 ↔ 스토리 바꾸기</option></select></label></div>`
    + `<div>형식: <b>${r.layout === 'qas' ? '문제|정답|암기법 3칸 표' : r.layout === 'qrow' ? '문제 줄 + 스토리|답 2칸 표' : '알아보지 못함(첫 칸=문제·둘째=답·셋째=스토리로 읽음)'}</b> · 강의 ${secs.length} · 문제 ${r.items.length} · 그림 ${Object.keys(r.images || {}).length || (JSON.stringify(r.items).match(/<img /g) || []).length} · 검토 표시 ${r.items.filter(x => x.rv && x.rv.length).length} · 저장 크기 약 ${(bytes / 1e6).toFixed(1)}MB${bytes > 2.5e6 ? ' <span class="nm-warn">— 그림이 많아 이 기기 저장 공간을 많이 써요</span>' : ''}</div>`
    + (r.flags.length ? `<div class="nm-warn">${r.flags.map(x => esc(x.m)).join('<br>')}</div>` : '')
    + `<div class="nm-ilist" style="max-height:58vh" data-fplist="1">${secs.map(s => `<div style="padding:8px 10px;background:#F7F4EF;border-bottom:1px solid #E0DCD7;display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b>강의</b><input class="nm-lecin" data-lecname="${esc(s.k)}" value="${esc(s.title)}" aria-label="강의 이름"><small>${esc([s.prof, s.lab].filter(Boolean).join(' · '))} · ${s.n}문제</small></div>` + it2.filter(x => x.lec === s.k).map(x => `<div class="nm-irow" data-fi="${x.i}"><input type="checkbox" checked data-fck="1" aria-label="넣기"><div><div class="t">${esc(plain(x.q))}</div><div class="m">${x.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(x.yrs))}</span>` : ''}${x.tags.map(t => `<span class="nm-chip">${esc(t)}</span>`).join('')}${isEmpty(x.st) ? '<span class="nm-chip s0">스토리 없음</span>' : '<span class="nm-chip s1">스토리 있음</span>'}${x.rv && x.rv.length ? `<span class="nm-chip rv" title="${esc(x.rv.map(v => v.m).join('\n'))}">⚠ 검토</span>` : ''}</div></div><button type="button" class="nm-btn add" data-fview="1">자세히</button></div>`).join('')).join('')}</div>`,
    `<span data-fpsum="1" style="font-size:13.5px"></span><span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">취소</button><button type="button" class="nm-btn pri" data-fpgo="1">가져오기</button>`);
  if (!ov) return;
  const sum = () => { const n = $$('[data-fck]:checked', ov).length; ov.querySelector('[data-fpsum]').textContent = `넣을 문제 ${n} / ${r.items.length} — 같은 문제가 이미 있으면 출처만 연결해요`; };
  sum();
  ov.querySelector('[data-fplist]').addEventListener('change', e => { if (e.target.matches('[data-fck]')) { it2[+e.target.closest('[data-fi]').dataset.fi].on = e.target.checked; sum(); } });
  ov.querySelector('[data-fplist]').addEventListener('click', e => { const b = e.target.closest('[data-fview]'); if (!b) return; const row = b.closest('[data-fi]'), x = it2[+row.dataset.fi]; const nx = row.nextElementSibling; if (nx && nx.classList.contains('nm-prev')) { nx.remove(); return; } const sw = ov.querySelector('[data-fp=swap]').value === '1'; row.insertAdjacentHTML('afterend', `<div class="nm-prev"><div class="nm-q"><div class="nm-c">${sanitize(x.q)}</div></div><div class="nm-body"><section class="nm-col"><div class="nm-lab">답안</div><div class="nm-c">${sanitize(sw ? x.st : x.a) || '<span class="nm-ph">없음</span>'}</div></section><section class="nm-col"><div class="nm-lab">넘버링 스토리</div><div class="nm-c">${sanitize(sw ? x.a : x.st) || '<span class="nm-ph">없음</span>'}</div></section></div>${x.note ? `<div class="nm-note">참고: ${esc(x.note)}</div>` : ''}${x.rv && x.rv.length ? `<div class="nm-warn">${x.rv.map(v => esc(v.m)).join('<br>')}</div>` : ''}</div>`); });
  ov.querySelector('[data-fpgo]').addEventListener('click', async () => {
    let sj = ov.querySelector('[data-fp=s]').value; const sw = ov.querySelector('[data-fp=swap]').value === '1';
    const names = {}; $$('[data-lecname]', ov).forEach(i => { names[i.dataset.lecname] = i.value.trim() || i.dataset.lecname; });
    const pick = it2.filter(x => x.on); if (!pick.length) { H.toast('넣을 문제를 하나 이상 고르세요'); return; }
    const t = now(), before = new Map(), subjBefore = sGet('num.subj');
    try {
      if (sj === '__new') { const L = H.LS.get('num.subj', []) || []; sj = 'U' + t.toString(36).toUpperCase(); L.push({ id: sj, t: title.slice(0, 40) }); sSet('num.subj', JSON.stringify(L)); }
      const target = await itemsOfSubject(sj), pool = target.filter(it => !it.del), x = JSON.parse(JSON.stringify(idx(sj))); x.ul = x.ul || []; const lmap = {};
      const exist = lectures(sj, (window.JBLNUM_SEED || {})[sj]);
      for (const s of secs) { const nm = names[s.k]; const hit = exist.find(l => l.t === nm) || x.ul.find(l => l.t === nm); if (hit) lmap[s.k] = hit.k; else { const k = 'U' + t.toString(36) + s.k; x.ul.push({ k, t: nm }); lmap[s.k] = k; } }
      let o = target.reduce((m, it) => Math.max(m, it.o || 0), -1) + 1, add = 0, link = 0; const recs = new Map();   /* id → 쓸 기록(기존 문제는 사본에) */
      const kq = it => it._k != null ? it._k : (it._k = qKey(it.q));
      for (const y of pick) {
        const q = sanitize(y.q), a = sanitize(sw ? y.st : y.a), st = sanitize(sw ? y.a : y.st), key = qKey(q), okKey = key.length >= 8 && !/미복원|복원불충분/.test(key);
        const aKey = norm(plain(a)), same0 = okKey && pool.find(it => kq(it) === key && norm(plain(it.a)) === aKey), qOnly = !same0 && okKey && pool.find(it => kq(it) === key);   /* 문제·답이 모두 같을 때만 출처 연결 — 문제만 같고 답이 다르면 따로 넣고 검토 표시 */
        const src = { t: 'word', s: sj, lab: 'Word: ' + fname.replace(/\.docx$/i, '') + (y.lab ? ' · ' + y.lab : ''), yrs: y.yrs };
        if (same0) {
          const c = recs.get(same0.id) ? recs.get(same0.id).it : Object.assign({}, same0, { src: same0.src.map(z => Object.assign({}, z)), yrs: same0.yrs.slice() });
          if (!c.src.some(s2 => s2.t === 'word' && s2.lab === src.lab)) { c.src.push(src); c.yrs = [...new Set(c.yrs.concat(y.yrs))].sort((p1, p2) => p2 - p1); c.u = t; recs.set(c.id, { it: c, orig: same0 }); link++; }
          continue;
        }
        const it = { id: 'w:' + t.toString(36) + ':' + y.i, s: sj, kind: 'word', lec: lmap[y.lec] || '', q, a, st, note: y.note || '', tags: y.tags || [], yrs: y.yrs || [], src: [src], ref: null, done: false, o: o++, c: t, u: t, del: false, rv: (y.rv || []).concat(qOnly ? [{ k: 'qsame', m: '문제 글이 같은 문제가 이미 있지만 답이 달라 따로 넣음 — 같은 문제면 \'여러 개 선택 → 합치기\'' }] : []), rvok: false, prev: null };
        recs.set(it.id, { it }); pool.push(it); add++;
      }
      for (const [id, r] of recs) { const k = keyI(sj, id); if (!before.has(k)) before.set(k, sGet(k)); sSet(k, JSON.stringify(toRec(r.it))); }
      const xk = 'num.x.' + sj; before.set(xk, sGet(xk)); x.u = now(); sSet(xk, JSON.stringify(x));
      lqDrop([...before.keys()]);
      dlgClose(); H.toast(`가져왔어요 — 새 문제 ${add}${link ? ' · 같은 문제 출처 연결 ' + link : ''}`, { level: 'result' });
      await switchSubject(sj, { force: sj === S.sj });
    } catch (e) {   /* 이번에 쓴 키는 쓰기 전 값으로 되돌림(기존 문제는 그대로) */
      for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} }
      try { sPut('num.subj', subjBefore); } catch (_) {}
      H.toast('가져오지 못했어요 — 기존 넘버링은 그대로예요: ' + (e && (e.name === 'QuotaExceededError' || e.code === 22) ? '이 기기 저장 공간이 부족해요(그림이 많은 파일은 나눠서)' : String(e && e.message || e)), { level: 'error', id: 'nmfile' });
    }
  });
}

/* ---------- 넘버링 자료(12-08 사용자 "4Q materials 폴더에 넘버링 폴더를 추가해서 거기에 과목별 넘버링 자료를 추가했어 … 워드 불러오기로 안해도 너가 이걸 인식해서 … 교수님별로, 우선순위 등등 나뉘어져있는 경우 … 보거나 부분/전체적으로 추가할 수 있고 수정")
   맥 materials/4Q/넘버링 → push_materials(num_push) → cloud work/num/src4q → tools/num/build_lib.py → docs/num/lib.js(목록) · lib.<FID>.js(자료 하나) · img/lb-*(그림)
   자료는 사이트 파일(읽기만) — 고른 문제만 내 넘버링에 넣음(kind word · id = 자료 문제 id 'lb:<FID>:<해시>' · 출처 {t:'word', id, lib}) → 넣은 뒤엔 보통 문제처럼 고침(⋯ '원본으로' = 넣을 때 글)
   중복 = 기존 문제 불러오기와 같은 dupOf(이미 넣음 = 건너뜀 · 뺀 문제 = 다시 넣기 · 같은 문제 = 출처 잇고 비어 있는 스토리만 채움 · 비슷함 = 따로 넣고 검토 표시) · 한 번에 쓰고 실패하면 되돌림 · 알림 '되돌리기' */
async function libIndex() { if (!window.JBLNUM_LIB) { try { await loadScript(H.base + 'num/lib.js?v=' + H.v); } catch (e) { window.JBLNUM_LIB = []; } } return window.JBLNUM_LIB || []; }
async function libOf(fid) { const x = (window.JBLNUM_LIB || []).find(o => o.id === fid); if (!x) return null; window.JBLNUM_LIBD = window.JBLNUM_LIBD || {}; if (!window.JBLNUM_LIBD[fid]) await loadScript(H.base + 'num/lib.' + fid + '.js?v=' + x.v); return window.JBLNUM_LIBD[fid] || null; }
const libIn = (items, fid) => new Set(items.filter(it => !it.del).flatMap(it => (it.src || []).filter(z => z.t === 'word' && z.lib === fid).map(z => z.id)));   /* 이 자료에서 넣은(빼지 않은) 문제 id */
const libPri = x => [...new Set((x.pri || []).concat((x.secs || []).flatMap(s => s.pri || [])))];
function libLecDefault(sj, sec, L) {   /* 묶음 → 넣을 강의: build_lib 추천(같은 교수·비슷한 제목) → 같은 이름 강의 → 새 강의 */
  if (sec.lk && L.some(l => l.k === sec.lk)) return sec.lk;
  const nm = String(sec.t || '').replace(/\s+/g, ''), hit = L.find(l => l.k && (String(l.t).replace(/\s+/g, '') === nm || String(l.d).replace(/\s+/g, '') === nm));
  return hit ? hit.k : '__new';
}
/* 12-08 사용자 'jb 작업하면서 기존의 내가 넘버링 자료 올려놓은거에 문제가 겹치면 이걸 26년도 표시까지 태그 추가' — 자료 문제 y.jb = 같은 문제인 JB 카드 id(tools/num/lib_jb.json → build_lib)
   넣을 때 JB 출처({t:'jb', id: aid})도 함께 → 출제 연도가 JB 화면을 따라감(jbYrsSync — 26판의 25년 포함) · JB 카드 '✎ 넘버링'이 이 문제로 옴 · 이미 넣은 자료 문제도 과목을 열 때 한 번 맞춤(libJbSync) */
function libJbSrc(sid, y, D) {   /* 12-10 B-6 사용자가 '이 기출과 다른 문제임'으로 끊은 연결(dp[자료 문제 id | jb:<aid>].k 'diff')은 뺌 — 연도 배지도 따라 빠짐 */
  const m = y && y.jb && y.jb.length ? jbMaps(sid) : null; if (!m) return [];
  const rev = new Map(); m.cid.forEach((cid, aid) => rev.set(cid, aid)); D = D || ovDec(sid);
  return y.jb.map(c => rev.get(c)).filter(Boolean).filter(aid => { const r = D[OVK(y.id, 'jb:' + aid)]; return !(r && r.k === 'diff'); }).map(aid => ({ t: 'jb', s: sid, id: aid, lec: '', yrs: (m.yr.get(aid) || []).slice(), lab: 'JB 기출' }));
}
function libDup(sj, x, y, pool, D, q, a) {   /* 넘버링 자료 문제 하나의 겹침 — dupOf + 자료가 이어 둔 JB 문제(lib_jb)를 이미 넣어 둠 = 같은 문제(w 'jb') */
  q = q != null ? q : y.q; let z = dupOf({ t: 'word', id: y.id, cid: y.id, key: qKey(q), q, a: a != null ? a : y.a, lk: sj === x.sid ? libPrCids(sj, y.pr) : null }, pool, D);
  if ((!z || z.k === 'sim') && y.jb && sj === x.sid) { const js = libJbSrc(sj, y, D), h = js.length && pool.find(it => { if (it.del || it.id === y.id || !(it.src || []).some(v => v.t === 'jb' && js.some(j => j.id === v.id))) return false; const r = D[OVK(y.id, it.id)]; return !(r && (r.k === 'diff' || r.k === 'both')); }); if (h) z = { k: 'same', it: h, w: 'jb' }; }
  return z;
}
function libYrs(sj, x, y, D) {   /* 자료 문제의 출제 연도 — JB 연결을 끊었으면 자료에 적힌 연도(y0)만 + 남은 연결의 연도 */
  if (!y.jb || !y.jb.length || sj !== x.sid) return (y.yrs || []).slice();
  const js = libJbSrc(sj, y, D), all = libJbSrc(sj, y, {}); if (js.length === all.length) return (y.yrs || []).slice();
  const cut = new Set(all.filter(j => !js.some(k => k.id === j.id)).flatMap(j => j.yrs)), keep = new Set(js.flatMap(j => j.yrs));
  const base = y.y0 || (y.yrs || []).filter(v => !cut.has(v) || keep.has(v));
  return [...new Set(base.concat([...keep]))].sort((a, b) => b - a);
}
/* 12-10 자료 ↔ 예상문제 표 — 목록 lib.js의 prl(자료 문제 id → 예상문제 aid) · 팩에 없는 예상문제(보관 x=1 · 글이 바뀌어 aid가 바뀜)는 조용히 뺌 */
function prLinks(sj) {
  const L = window.JBLNUM_LIB || [], P = H.PACKS[sj], k = L.length + '|' + (P ? 1 : 0); PRL.m = PRL.m || new Map(); const o = PRL.m.get(sj); if (o && o.k === k && o.P === P) return o;
  const live = new Set(P ? jbList(sj).filter(x => x.t === 'pred').map(x => x.id) : []), fwd = new Map(), rev = new Map();
  for (const x of L) { if (x.sid !== sj || !x.prl) continue; for (const id in x.prl) { const a = (x.prl[id] || []).filter(v => live.has(v)); if (!a.length) continue; fwd.set(id, a); a.forEach(v => { if (!rev.has(v)) rev.set(v, []); rev.get(v).push(id); }); } }
  const r = { k, P, fwd, rev }; PRL.m.set(sj, r); return r;
}
const PRL = {};
const libPrCids = (sj, pr) => { if (!pr || !pr.length || !H.PACKS[sj]) return null; const live = new Set(jbList(sj).filter(x => x.t === 'pred').map(x => x.id)), a = pr.filter(v => live.has(v)); return a.length ? a.map(v => 'pr:' + v) : null; };
function itemLinks(sj, it) {   /* 내 문제 하나의 표 연결(겹침 찾기) — 자료 문제면 같은 예상문제 · 예상문제면 같은 자료 문제 */
  const m = prLinks(sj), o = [];
  for (const z of it.src || []) { if (z.t === 'word' && m.fwd.has(z.id)) m.fwd.get(z.id).forEach(v => o.push('pr:' + v)); if (z.t === 'pred' && m.rev.has(z.id)) m.rev.get(z.id).forEach(v => o.push(v)); }
  return o.length ? o : null;
}
function ovSum(sj, r, lib) { return `${subjT(sj)} ${lib ? '넘버링에 넣었어요 — ' : '— '}새 문제 ${r.add}${r.back ? ' · 다시 넣음 ' + r.back : ''}${r.link ? ' · 같은 문제 출처 연결 ' + r.link + (r.fill ? '(빈 스토리 채움 ' + r.fill + ')' : '') : ''}${r.ask ? ' · 겹쳐서 확인 필요 ' + r.ask + '(따로 넣음)' : ''}${r.meta ? ' · 우선순위·근거만 새로 ' + r.meta : ''}${r.skip ? ' · 이미 있음 ' + r.skip : ''}`; }
async function libJbSync(sj) {
  const fids = new Set(); for (const it of S.items) for (const z of it.src || []) if (z.t === 'word' && z.lib) fids.add(z.lib);
  if (!fids.size) return;
  const L = await libIndex(); let n = 0; const D = ovDec(sj);
  for (const fid of fids) {
    const x = L.find(o => o.id === fid); if (!x || x.sid !== sj || !x.njb) continue;
    let d = null; try { d = await libOf(fid); } catch (e) { continue; } if (!d || S.sj !== sj) return;
    const by = new Map(d.items.map(y => [y.id, y]));
    for (const it of S.items) {
      const z = (it.src || []).find(v => v.t === 'word' && v.lib === fid), y = z && by.get(z.id); if (!y || !y.jb) continue;
      const add = libJbSrc(sj, y, D).filter(j => !it.src.some(v => v.t === 'jb' && v.id === j.id) && !(D[OVK(it.id, 'jb:' + j.id)] && D[OVK(it.id, 'jb:' + j.id)].k === 'diff')); if (!add.length) continue;
      add.forEach(j => { j.yrs = []; it.src.push(j); }); jbYrsSync([it]); put(it); if (S.root && !it.del) refreshItem(it, true); n++;
    }
  }
  return n;
}
const libAt = fid => { const c = fcfg(), at = Object.assign({}, (c.l || {}).at); at[S.sj] = fid; fcPut('l', null, null, at); };   /* 12-10 A 이 과목에서 마지막으로 열어 둔 자료('' = 목록) */
async function libDlg(o) {
  o = o || {}; const L = await libIndex();
  if (!L.length) { H.toast('아직 올라온 넘버링 자료가 없어요 — 맥 materials/4Q/넘버링/에 넣고 git pull && sh tools/push_materials.sh 를 돌린 뒤 알려 주세요', { level: 'error', id: 'nmlib' }); return; }
  if (o.list) libAt('');
  else { const f = ((fcfg().l || {}).at || {})[S.sj], x0 = f && L.find(v => v.id === f); if (x0) { let d0 = null; try { d0 = await libOf(f); } catch (e) {} if (d0) { libPreview(x0, d0); return; } } }   /* 닫을 때 보던 자료 창 그대로(거르기·스크롤 자리 포함) — '← 자료 목록'으로 목록 */
  const sj = S.sj, target = await itemsOfSubject(sj), seed = (window.JBLNUM_SEED || {})[sj];
  const row = x => { const a = libIn(target, x.id).size, P = [...new Set(x.secs.map(s => s.prof).filter(Boolean))], pr = libPri(x);
    return `<div class="nm-irow nm-lrow" data-lf="${esc(x.id)}"><span class="nm-lico" aria-hidden="true">${ICO.lib}</span><div><div class="t" data-lopen="1" title="누르면 묶음·문제를 보고 골라 넣어요">${esc(x.t)}</div><div class="m"><span class="nm-chip">${x.n}문제</span>${x.secs.length > 1 ? `<span class="nm-chip">묶음 ${x.secs.length}</span>` : ''}${x.ns ? `<span class="nm-chip s1">스토리 있음 ${x.ns}</span>` : '<span class="nm-chip s0">스토리 없음</span>'}${P.slice(0, 5).map(p => `<span class="nm-chip">${esc(p)}</span>`).join('')}${P.length > 5 ? `<span class="nm-chip">교수 +${P.length - 5}</span>` : ''}${pr.slice(0, 4).map(p => `<span class="nm-chip pri">${esc(p)}</span>`).join('')}${Object.entries(x.tg || {}).filter(([k]) => !pr.includes(k)).slice(0, 4).map(([k, n]) => `<span class="nm-chip pri" title="이 꼬리표가 붙은 문제 수 — 미리 보기에서 꼬리표로 걸러 한 번에 고를 수 있어요">${esc(k)} ${n}</span>`).join('')}${x.njb ? `<span class="nm-chip k-jb" title="JB 기출과 같은 문제 — 출제 연도가 붙어요">JB 기출 ${x.njb}</span>` : ''}${x.by ? `<span class="nm-chip s0">by ${esc(x.by)}</span>` : ''}${a ? `<span class="nm-chip s2">넣음 ${a}/${x.n}</span>` : ''}</div><div class="nm-lpath">${esc(x.path)}</div></div><div class="nm-lbt"><button type="button" class="nm-btn pri add" data-lopen="1">보기 · 고르기</button>${a < x.n ? `<button type="button" class="nm-btn add" data-lall="1" title="이 자료에서 아직 안 넣은 문제를 모두 넣어요 — 강의는 묶음마다 자동으로 맞춤(교수·제목)">${a ? '나머지' : '전체'} 넣기</button>` : ''}</div></div>`; };
  const mine = L.filter(x => x.sid === sj), none = L.filter(x => !x.sid), other = L.filter(x => x.sid && x.sid !== sj), osj = [...new Set(other.map(x => x.sid))];
  const ov = dlg('넘버링 자료 — ' + subjT(sj), `<div class="nm-lnote">맥 <b>materials/4Q/넘버링</b> 폴더에서 올린 자료예요. 자료는 그대로 두고, 고른 문제만 내 넘버링에 넣어요(넣은 뒤엔 보통 문제처럼 고칠 수 있어요 · 같은 문제가 이미 있으면 출처만 잇고 비어 있는 스토리만 채워요).</div>`
    + `<div class="nm-ilist" style="max-height:62vh">${mine.length ? `<div class="nm-lsech">이 과목 자료 ${mine.length}</div>` + mine.map(row).join('') : `<div class="nm-empty">이 과목(${esc(subjT(sj))}) 자료는 아직 없어요.</div>`}`
    + (none.length ? `<div class="nm-lsech">과목을 정하지 못한 자료 ${none.length} <small>— 열어서 넣을 과목을 고르세요</small></div>` + none.map(row).join('') : '')
    + (other.length ? `<details class="nm-lother"><summary>다른 과목 자료 ${other.length} <small>(${osj.map(s => esc(subjT(s))).join(' · ')})</small></summary>${osj.map(s => `<div class="nm-lsech">${esc(subjT(s))}</div>` + other.filter(x => x.sid === s).map(row).join('')).join('')}</details>` : '') + `</div>`,
    `<span style="font-size:13.5px">자료 ${L.length} · 이 과목 ${mine.length}</span><span style="flex:1"></span>${mine.length > 1 ? `<button type="button" class="nm-btn" data-lsall="1" title="이 과목 자료 ${mine.length}개에서 아직 안 넣은 문제를 모두">이 과목 자료 모두 넣기</button>` : ''}<button type="button" class="nm-btn" data-x="1">닫기</button>`);
  if (!ov) return;
  const go = async (fids, allNow) => {
    const xs = fids.map(f => L.find(o => o.id === f)).filter(Boolean), ds = [];
    try { for (const x of xs) ds.push(await libOf(x.id)); } catch (e) { H.toast('자료를 불러오지 못했어요 — 인터넷 연결을 확인하고 다시 눌러 주세요', { level: 'error', id: 'nmlib' }); return; }
    if (!allNow) { libPreview(xs[0], ds[0]); return; }
    const sj2 = sj, tg = await itemsOfSubject(sj2), Lc = lectures(sj2, seed); let n = 0; const jobs = [];
    xs.forEach((x, i) => { const d = ds[i], have = libIn(tg, x.id), pick = d.items.filter(y => !have.has(y.id)); n += pick.length; const lm = {}; d.secs.forEach(s => { lm[s.k] = libLecDefault(sj2, s, Lc); }); jobs.push({ x, d, pick, lm }); });
    if (!n) { H.toast('넣을 문제가 없어요 — 모두 이미 넣었어요'); return; }
    if (!await ask(`${xs.length > 1 ? '자료 ' + xs.length + '개에서 ' : ''}아직 안 넣은 ${n}문제를 ${subjT(sj2)} 넘버링에 넣을까요?\n강의는 묶음마다 자동으로 맞춰요(같은 교수·비슷한 제목 → 없으면 새 강의) · 같은 문제가 있으면 출처만 이어요.`, { ok: '넣기', no: '취소' })) return;
    libRun(jobs, sj2, false);
  };
  ov.addEventListener('click', e => { const r = e.target.closest('[data-lf]'); if (e.target.closest('[data-lsall]')) { go(mine.map(x => x.id), true); return; } if (!r) return; if (e.target.closest('[data-lall]')) { go([r.dataset.lf], true); return; } if (e.target.closest('[data-lopen]')) go([r.dataset.lf], false); });
}
async function libRun(jobs, sj, sw, o) {   /* o.stay = 창을 닫지 않음(겹침 나란히 보기에서 하나만 넣을 때) · o.quiet = 알림 없음 */
  o = o || {};   /* jobs = [{x 목록 항목, d 자료, pick 넣을 문제, lm 묶음 → 강의 키('__new' = 새 강의)}] */
  const t = now(), before = new Map(), subjBefore = sGet('num.subj');
  try {
    const target = await itemsOfSubject(sj), pool = target.slice(), X = JSON.parse(JSON.stringify(idx(sj))); X.ul = X.ul || []; let xNew = false;
    let o = target.reduce((m, it) => Math.max(m, it.o || 0), -1) + 1, add = 0, back = 0, link = 0, fill = 0, skip = 0, ask = 0, n = 0; const recs = new Map(), dp = [], D = ovDec(sj);
    for (const { x, d, pick, lm } of jobs) {
      const newLec = {};
      const lecK = y => { const v = lm[y.lec]; if (v != null && v !== '__new') return v; if (!newLec[y.lec]) { const s = d.secs.find(z => z.k === y.lec), nm = ((s && s.t) || x.t).slice(0, 80), hit = X.ul.find(l => l.t === nm); if (hit) newLec[y.lec] = hit.k; else { const k = 'U' + t.toString(36) + String(y.lec || 'L').replace(/[^\w-]/g, ''); X.ul.push({ k, t: nm }); xNew = true; newLec[y.lec] = k; } } return newLec[y.lec]; };
      for (const y of pick) {
        const q = sanitize(y.q), a = sanitize(sw ? y.st : y.a), st = sanitize(sw ? y.a : y.st), sec = d.secs.find(z => z.k === y.lec);
        n++;
        const dd = libDup(sj, x, y, pool, D, q, a);
        const jsrc = sj === x.sid ? libJbSrc(sj, y, D) : [];
        const src = { t: 'word', s: sj, id: y.id, lib: x.id, lab: '넘버링 자료: ' + x.t + (sec && sec.t && sec.t !== x.t ? ' · ' + sec.t : '') + (y.lab ? ' · ' + y.lab : ''), yrs: libYrs(sj, x, y, D) };
        if (dd && dd.k === 'have') { skip++; continue; }
        if (dd && dd.k === 'back') { const it = recs.get(dd.it.id) || Object.assign({}, dd.it); it.del = false; it.u = t; it.o = o++; recs.set(it.id, it); back++; continue; }
        if (dd && dd.k === 'same') { const it = recs.get(dd.it.id) || Object.assign({}, dd.it, { src: dd.it.src.map(z => Object.assign({}, z)), yrs: dd.it.yrs.slice() }); if (!it.src.some(z => z.t === 'word' && z.id === y.id)) { it.src.push(src); it.yrs = [...new Set(it.yrs.concat(src.yrs))].sort((p1, p2) => p2 - p1); } jsrc.forEach(j => { if (!it.src.some(z => z.t === 'jb' && z.id === j.id)) { it.src.push(j); it.yrs = [...new Set(it.yrs.concat(j.yrs))].sort((p1, p2) => p2 - p1); } }); const f1 = isEmpty(it.st) && !isEmpty(st); if (f1) { it.st = st; fill++; } it.u = t; recs.set(it.id, it); link++;
          dp.push([y.id, it.id, dd.w === 'me' ? { k: 'same' } : { k: 'link', s: 'word:' + y.id, w: dd.w || '', f: f1 ? 1 : 0 }]); continue; }   /* 12-10 자동으로 이은 것도 기록 — 겹침 검토 '자동으로 이은 것'에서 '다른 문제임 — 떼어 내기' */
        const it = { id: y.id, s: sj, kind: 'word', lec: lecK(y), q, a, st, note: y.note || '', tags: (y.tags || []).concat(sec && sec.pri ? sec.pri.filter(p => !(y.tags || []).includes(p)) : []), yrs: [...new Set(src.yrs.concat(jsrc.flatMap(j => j.yrs)))].sort((p1, p2) => p2 - p1), src: [src].concat(jsrc), ref: null, done: false, o: o++, c: t, u: t, del: false,
          rv: (y.rv || []).slice(), rvok: false, prev: null, pm: null };   /* 12-10 겹침(비슷함)은 ⚠ 검토 대신 겹침 검토함(num.x.dp 'ask') — 나란히 보고 합치기·둘 다 두기 */
        recs.set(it.id, it); pool.push(it);
        if (dd && dd.k === 'sim') { dp.push([it.id, dd.it.id, { k: 'ask', d: Math.round(dd.d * 100) / 100, w: dd.w || '' }]); ask++; } else add++;
      }
    }
    if (!recs.size) { H.toast(`넣을 문제가 없어요${skip ? ' — 이미 넣은 문제 ' + skip : ''}`); return null; }
    for (const [id, it] of recs) { const k = keyI(sj, id); if (!before.has(k)) before.set(k, sGet(k)); sSet(k, JSON.stringify(toRec(it))); }
    const xk = 'num.x.' + sj; before.set(xk, sGet(xk)); ovApply(X, dp, t); X.u = now(); sSet(xk, JSON.stringify(X));
    lqDrop([...before.keys()]);
    if (!o.stay) dlgClose();
    const undo = () => { for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} } lqDrop([...before.keys()]); switchSubject(sj, { force: true }); H.toast('넣기 전으로 되돌렸어요', { level: 'result', id: 'nmlibu' }); };
    const r = { add, back, link, fill, skip, ask, n };
    if (!o.quiet) H.toast(ovSum(sj, r, true) + (xNew ? ' · 새 강의도 만들었어요' : ''), { level: 'result', id: 'nmlibok', action: { label: '되돌리기', fn: undo }, actions: (ask || link) && sj === S.sj ? [{ label: '겹침 검토', fn: () => ovBox() }] : [] });
    if (!o.stay || sj === S.sj) await switchSubject(sj, { force: sj === S.sj });
    return r;
  } catch (e) {
    for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} }
    try { sPut('num.subj', subjBefore); } catch (_) {}
    H.toast('넣지 못했어요 — 기존 넘버링은 그대로예요: ' + (e && (e.name === 'QuotaExceededError' || e.code === 22) ? '이 기기 저장 공간이 부족해요' : String(e && e.message || e)), { level: 'error', id: 'nmlib' });
    return null;
  }
}
function libPreview(x, d) {
  const subs = subjects(), sec = k => d.secs.find(s => s.k === k) || { k, t: '', prof: '', pri: [] };
  const profs = [...new Set(d.secs.map(s => s.prof).filter(Boolean))];
  const st = Object.assign(fcGet('l', x.id), { chk: null, lm: {} }), m = dmOf('l:' + x.id);   /* 12-10 A 이 자료에서 고른 거르기(과목·교수·묶음·꼬리표·넣었는지·검색·펼치기·칸 읽기) 그대로 */
  if (!st.sj || !subs.some(s => s.id === st.sj)) st.sj = x.sid && subs.some(s => s.id === x.sid) ? x.sid : S.sj;
  if (st.prof && !profs.includes(st.prof)) st.prof = ''; if (st.sec && !d.secs.some(s => s.k === st.sec)) st.sec = '';
  const jbOn = y => !!(y.jb && y.jb.length && (st.sj !== x.sid || libJbSrc(st.sj, y).length));   /* '이 기출과 다른 문제임'으로 끊으면 JB 기출 칩·연도도 빠짐 */
  const yrsOf = y => libYrs(st.sj, x, y, ovDec(st.sj));
  const tagsOf = y => [...new Set((y.tags || []).concat(sec(y.lec).pri || [], x.pri || [], jbOn(y) ? ['JB 기출'] : [], !y.jb && y.jr ? ['JB 관련 기출'] : []))];
  const tags = [...new Set(d.items.flatMap(tagsOf))]; if (st.tag && !tags.includes(st.tag)) st.tag = '';
  const save = () => { fcPut('l', x.id, st); libAt(x.id); };
  let target = [], dup = new Map(), Lc = [];
  const load = async () => { target = await itemsOfSubject(st.sj); dup = new Map(); const seed = (window.JBLNUM_SEED || {})[st.sj]; Lc = lectures(st.sj, seed); d.secs.forEach(s => { st.lm[s.k] = libLecDefault(st.sj, s, Lc); }); };
  const dOf = y => { if (!dup.has(y.id)) dup.set(y.id, libDup(st.sj, x, y, target, ovDec(st.sj), y.q, st.sw ? y.st : y.a)); return dup.get(y.id); };
  const have = y => { const z = dOf(y); return !!(z && z.k === 'have'); };
  const ws = () => st.q.toLowerCase().split(/\s+/).filter(Boolean);
  const vis = y => { const s = sec(y.lec), w = ws(); return (!st.prof || s.prof === st.prof) && (!st.sec || y.lec === st.sec) && (!st.tag || tagsOf(y).includes(st.tag)) && (!st.stt || (st.stt === 'new' ? !have(y) : have(y))) && (!w.length || w.every(t => (plain(y.q) + ' ' + plain(y.a) + ' ' + plain(y.st)).toLowerCase().indexOf(t) >= 0)); };
  const lopt = s => `<option value="">강의 미분류</option>` + Lc.filter(l => l.k).map(l => `<option value="${esc(l.k)}"${st.lm[s.k] === l.k ? ' selected' : ''}>${esc(l.d || l.t)}</option>`).join('') + `<option value="__new"${st.lm[s.k] === '__new' ? ' selected' : ''}>+ 새 강의: ${esc((s.t || x.t).slice(0, 40))}</option>`;
  const O = (v, cur, t) => `<option value="${esc(v)}"${v === cur ? ' selected' : ''}>${esc(t)}</option>`;
  const ov = dlg('넘버링 자료 — ' + x.t, `<div class="nm-g2"><label class="nm-fld"><span>넣을 과목</span><select data-lp="sj">${subs.map(s => O(s.id, st.sj, s.t)).join('')}</select></label><label class="nm-fld"><span>칸 읽기</span><select data-lp="sw"><option value="">답안 = ${x.layout === 'qrow' ? '오른쪽 칸' : '정답 칸'} · 스토리 = ${x.layout === 'qrow' ? '왼쪽 칸' : '암기법 칸'}(자동)</option><option value="1"${st.sw ? ' selected' : ''}>답안 ↔ 스토리 바꾸기</option></select></label></div>`
    + `<div class="flt">${profs.length > 1 ? `<select data-lp="prof" aria-label="교수">${O('', st.prof, '모든 교수')}${profs.map(p => O(p, st.prof, p)).join('')}</select>` : ''}${d.secs.length > 1 ? `<select data-lp="sec" aria-label="묶음">${O('', st.sec, '모든 묶음(' + d.secs.length + ')')}${d.secs.map(s => O(s.k, st.sec, lecDisp(s.prof, s.t).slice(0, 50) + ' (' + s.n + ')')).join('')}</select>` : ''}${tags.length ? `<select data-lp="tag" aria-label="꼬리표·우선순위">${O('', st.tag, '꼬리표·우선순위 전체')}${tags.map(p => O(p, st.tag, p + ' (' + d.items.filter(y => tagsOf(y).includes(p)).length + ')')).join('')}</select>` : ''}<select data-lp="stt" aria-label="넣었는지">${O('new', st.stt, '아직 안 넣은 문제')}${O('', st.stt, '모든 문제')}${O('have', st.stt, '이미 넣은 문제')}</select><input type="search" data-lp="q" placeholder="문제·답·스토리 검색" aria-label="검색" value="${esc(st.q)}"><label class="nm-lchk"><input type="checkbox" data-lp="open"${st.open ? ' checked' : ''}> 모두 펼치기</label><button type="button" class="nm-btn" data-lp="clr" title="교수·묶음·꼬리표·넣었는지·검색·펼치기를 처음대로(닫았다 열어도 거르기는 이 자료에 기억돼요)">거르기 초기화</button></div>`
    + `<div class="nm-lmeta">${x.secs.length} 묶음 · ${x.n}문제 · 스토리 있음 ${x.ns || 0}${x.img ? ' · 그림 ' + x.img : ''}${x.nrv ? ' · ⚠ 검토 ' + x.nrv : ''} · <span class="nm-lpath">${esc(x.path)}</span></div>${(x.flags || []).length ? `<div class="nm-warn">${x.flags.map(esc).join('<br>')}</div>` : ''}<div class="nm-ilist" style="max-height:52vh" data-lplist="1"></div>`,
    `<span data-lpsum="1" style="font-size:13.5px"></span><span style="flex:1"></span><button type="button" class="nm-btn" data-lpb="vis">보이는 것만 고르기</button><button type="button" class="nm-btn" data-lpb="none">모두 풀기</button><button type="button" class="nm-btn" data-lpb="back">← 자료 목록</button><button type="button" class="nm-btn pri" data-lpb="go">넣기</button>`);
  if (!ov) return;
  save();
  const box = ov.querySelector('[data-lplist]'), clrSet = () => { const c = ov.querySelector('[data-lp=clr]'); if (c) c.disabled = fcDef('l', st); };
  const ovLib = (z, y) => { if (!z) return ''; const t = plain(z.it.q).replace(/\s+/g, ' ').trim(), f = z.k === 'same' && isEmpty(z.it.st) && !isEmpty(st.sw ? y.a : y.st), tail = z.k === 'same' ? ' → 출처 연결' + (f ? '·스토리 채움' : '') : z.k === 'back' ? ' → 다시 넣기' : ' · ' + t.slice(0, 18) + (t.length > 18 ? '…' : ''); return `<button type="button" class="nm-ivb" data-lov="1" aria-expanded="${m.ov.has(y.id)}" title="겹침 — 내 넘버링의 '${esc(t.slice(0, 120))}'${z.w && OVW[z.w] ? ' · ' + esc(OVW[z.w]) : ''} · 누르면 나란히 보고 정해요">겹침: ${esc(ovLab(z))}${esc(tail)}</button>`; };
  const jbBtn = y => { if (!jbOn(y)) return ''; const js = st.sj === x.sid ? libJbSrc(st.sj, y) : []; return `<button type="button" class="nm-ivb" data-ljb="1" aria-expanded="${m.jb && m.jb.has(y.id) ? 'true' : 'false'}" title="넘버링 자료가 JB의 같은 문제 ${esc((y.jb || []).join(' · '))}로 이어 둠 — 출제 연도가 JB를 따라가요 · 누르면 나란히 보고 '다른 문제임'으로 끊을 수 있어요">JB 기출${js.length ? ' ' + esc(yrsTxt([...new Set(js.flatMap(j => j.yrs))])) : ''}</button>`; };
  const yView = y => ({ q: y.q, a: st.sw ? y.st : y.a, chips: (isEmpty(st.sw ? y.a : y.st) ? '<span class="nm-chip s0">스토리 없음</span>' : '<span class="nm-chip s1">스토리 있음</span>') + (yrsOf(y).length ? `<span class="nm-chip yr">${esc(yrsTxt(yrsOf(y)))}</span>` : '') + `<span class="nm-chip">${esc(sec(y.lec).t || x.t)}</span>` });
  const ovP = y => { const z = dOf(y); return z ? `<div data-lovp="${esc(y.id)}">${ovPairHTML(['내 문제', ovMine(z.it)], ['넘버링 자료 문제', yView(y)], ovPreActs(z, { a: st.sw ? y.st : y.a, st: st.sw ? y.a : y.st }, z.it), ovNote(z))}</div>` : ''; };
  const jbP = y => { const js = libJbSrc(st.sj, y), L = jbList(st.sj); return js.map(j => { const c = L.find(v => v.t === 'jb' && v.id === j.id); return `<div data-ljbp="${esc(y.id)}" data-aid="${esc(j.id)}">${ovPairHTML(['넘버링 자료 문제', yView(y)], ['JB 기출', c ? { q: c.q, a: c.a, chips: `<span class="nm-chip k-jb">JB 기출${c.prof ? ' · ' + esc(c.prof) : ''}</span>${c.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(c.yrs))}</span>` : ''}` } : { q: '<p>' + esc(j.id) + '</p>', a: '' }], [['jbok', '같은 문제 맞아요'], ['jbcut', '이 기출과 다른 문제임'], ['keep', '그대로 두기']], esc('넘버링 자료가 이 JB 문제와 같은 문제로 이어 둠 — 넣으면 JB 출처·출제 연도가 함께 붙어요'))}</div>`; }).join(''); };
  const cell = y => { const z = dOf(y), h = !!(z && z.k === 'have'), yr = yrsOf(y); return `<div class="nm-irow${h ? ' dup' : ''}${st.open ? ' open' : ''}" data-li="${esc(y.id)}"><input type="checkbox" data-lck="1"${st.chk.has(y.id) ? ' checked' : ''}${h ? ' disabled' : ''} aria-label="넣기"><div><div class="t" data-lview="1" title="누르면 답안·스토리 보기">${esc(plain(y.q))}</div><div class="m">${yr.length ? `<span class="nm-chip yr">${esc(yrsTxt(yr))}</span>` : ''}${jbBtn(y)}${tagsOf(y).filter(t => t !== 'JB 관련 기출' && t !== 'JB 기출').map(t => `<span class="nm-chip${(sec(y.lec).pri || []).includes(t) || (x.pri || []).includes(t) ? ' pri' : ''}">${esc(t)}</span>`).join('')}${y.jr && y.jr.length ? `<span class="nm-chip" title="같은 주제의 JB 기출(묻는 범위·꼴이 다름) — ${esc(y.jr.map(r => r.id + (r.yrs.length ? ' ' + yrsTxt(r.yrs) : '')).join(' · '))}">관련 기출 ${esc(yrsTxt([...new Set(y.jr.flatMap(r => r.yrs))]) || y.jr.length + '')}</span>` : ''}${isEmpty(y.st) ? '<span class="nm-chip s0">스토리 없음</span>' : '<span class="nm-chip s1">스토리 있음</span>'}${y.rv && y.rv.length ? `<span class="nm-chip rv" title="${esc(y.rv.map(v => v.m).join('\n'))}">⚠ 검토</span>` : ''}${ovLib(z, y)}</div></div><button type="button" class="nm-btn add" data-lview="1" aria-expanded="${st.open || m.op.has(y.id)}">${st.open || m.op.has(y.id) ? '접기' : '자세히'}</button></div>${st.open || m.op.has(y.id) ? prevHTML(y) : ''}${z && m.ov.has(y.id) ? ovP(y) : ''}${m.jb && m.jb.has(y.id) ? jbP(y) : ''}`; };
  const prevHTML = y => `<div class="nm-prev" data-lprev="1"><div class="nm-q"><div class="nm-c">${disp(sanitize(y.q))}</div></div><div class="nm-body"><section class="nm-col"><div class="nm-lab">답안</div><div class="nm-c">${disp(sanitize(st.sw ? y.st : y.a)) || '<span class="nm-ph">없음</span>'}</div></section><section class="nm-col"><div class="nm-lab">넘버링 스토리</div><div class="nm-c">${disp(sanitize(st.sw ? y.a : y.st)) || '<span class="nm-ph">없음</span>'}</div></section></div>${y.note ? `<div class="nm-note">참고: ${esc(y.note)}</div>` : ''}${y.rv && y.rv.length ? `<div class="nm-warn">${y.rv.map(v => esc(v.m)).join('<br>')}</div>` : ''}</div>`;
  const draw = () => {
    const html = d.secs.map(s => { const its = d.items.filter(y => y.lec === s.k && vis(y)); if (!its.length) return ''; const nOn = its.filter(y => st.chk.has(y.id)).length, nH = d.items.filter(y => y.lec === s.k && have(y)).length;
      return `<div class="nm-lsec" data-ls="${esc(s.k)}"><input type="checkbox" data-lsk="1"${nOn && nOn === its.filter(y => !have(y)).length ? ' checked' : ''}${its.every(have) ? ' disabled' : ''} aria-label="이 묶음 보이는 문제 모두"><div class="lt"><b>${esc(s.t || x.t)}</b><small>${esc([s.prof, s.lab].filter(Boolean).join(' · '))}${(s.pri || []).map(p => ` <span class="nm-chip pri">${esc(p)}</span>`).join('')} · ${s.n}문제${nH ? ' · 넣음 ' + nH : ''}</small></div><label class="nm-llec"><span>넣을 강의</span><select data-lsl="${esc(s.k)}">${lopt(s)}</select></label></div>` + its.map(cell).join(''); }).join('')
      + (() => { const lone = d.items.filter(y => !d.secs.some(s => s.k === y.lec) && vis(y)); return lone.length ? `<div class="nm-lsec"><div class="lt"><b>묶음 없음</b></div></div>` + lone.map(cell).join('') : ''; })();
    box.innerHTML = html || '<div class="nm-empty">조건에 맞는 문제가 없어요.</div>';
    $$('[data-lsk]', box).forEach(c => { const k = c.closest('[data-ls]').dataset.ls, its = d.items.filter(y => y.lec === k && vis(y) && !have(y)), n = its.filter(y => st.chk.has(y.id)).length; c.indeterminate = n > 0 && n < its.length; });
    sum(); clrSet();
  };
  const sum = () => { const n = st.chk.size, nv = d.items.filter(vis).length, no = d.items.filter(y => { const z = dOf(y); return z && z.k !== 'have'; }).length, hid = [...st.chk].filter(id => { const y = d.items.find(z => z.id === id); return y && !vis(y); }).length; ov.querySelector('[data-lpsum]').innerHTML = `고른 문제 <b>${n}</b> / ${d.items.length}${hid ? ` <small>(지금 안 보이는 ${hid} 포함)</small>` : ''} · 보이는 ${nv}${no ? ' · 겹침 ' + no : ''}`; };
  const reset = () => { st.chk = new Set(d.items.filter(y => !have(y)).map(y => y.id)); m.chk = st.chk; };
  const ch = () => { save(); draw(); };
  const on = (sel, ev, f) => { const el = ov.querySelector(sel); if (el) el.addEventListener(ev, f); };
  on('[data-lp=sj]', 'change', async e => { st.sj = e.target.value; await load(); reset(); ch(); });
  on('[data-lp=sw]', 'change', e => { st.sw = e.target.value === '1'; dup = new Map(); ch(); });
  ['prof', 'sec', 'tag', 'stt'].forEach(k => on('[data-lp=' + k + ']', 'change', e => { st[k] = e.target.value; ch(); }));
  on('[data-lp=open]', 'change', e => { st.open = e.target.checked; ch(); });
  on('[data-lp=clr]', 'click', () => { Object.assign(st, { prof: '', sec: '', tag: '', stt: 'new', q: '', open: false }); ['prof', 'sec', 'tag'].forEach(k => { const e = ov.querySelector('[data-lp=' + k + ']'); if (e) e.value = ''; }); ov.querySelector('[data-lp=stt]').value = 'new'; ov.querySelector('[data-lp=q]').value = ''; ov.querySelector('[data-lp=open]').checked = false; ch(); });
  let qt = 0; on('[data-lp=q]', 'input', e => { clearTimeout(qt); qt = setTimeout(() => { st.q = e.target.value; ch(); }, 200); });
  box.addEventListener('change', e => {
    if (e.target.matches('[data-lck]')) { const id = e.target.closest('[data-li]').dataset.li; if (e.target.checked) st.chk.add(id); else st.chk.delete(id); const y = box.scrollTop; draw(); box.scrollTop = y; return; }
    if (e.target.matches('[data-lsk]')) { const k = e.target.closest('[data-ls]').dataset.ls; d.items.filter(y => y.lec === k && vis(y) && !have(y)).forEach(y => { if (e.target.checked) st.chk.add(y.id); else st.chk.delete(y.id); }); const y = box.scrollTop; draw(); box.scrollTop = y; return; }
    if (e.target.matches('[data-lsl]')) st.lm[e.target.dataset.lsl] = e.target.value;
  });
  const redraw = async () => { await load(); const y = box.scrollTop; draw(); box.scrollTop = y; };
  box.addEventListener('click', async e => {
    const ja = e.target.closest('[data-ljbp] [data-ova]'); if (ja) { const p = ja.closest('[data-ljbp]'), id = p.dataset.ljbp, aid = p.dataset.aid, act = ja.dataset.ova, y = d.items.find(z => z.id === id); if (!y) return;   /* 12-10 B-6 자료가 이어 둔 JB 연결 확인·끊기 */
      if (act === 'keep') { m.jb.delete(id); const s = box.scrollTop; draw(); box.scrollTop = s; return; }
      ovPut(st.sj, [[id, 'jb:' + aid, { k: act === 'jbok' ? 'same' : 'diff' }]]);
      if (act === 'jbcut') { const its = (st.sj === S.sj ? S.items : []).filter(it => (it.src || []).some(z => z.t === 'word' && z.id === id)); for (const it of its) { const i = it.src.findIndex(z => z.t === 'jb' && z.id === aid); if (i >= 0 && 'jb:' + aid !== it.id) { srcCut(it, i); touch(it); put(it); if (S.root) refreshItem(it, true); } } H.toast('이 JB 기출과의 연결을 끊었어요 — 넣을 때 JB 출처·연도가 붙지 않아요(겹침 검토 \'내가 정한 것\'에서 되돌림)', { level: 'result', id: 'nmljb' }); }
      m.jb.delete(id); await redraw(); return; }
    const pa = e.target.closest('[data-lovp] [data-ova]'); if (pa) { const id = pa.closest('[data-lovp]').dataset.lovp, y = d.items.find(z => z.id === id), z = y && dOf(y); if (!z) return; pa.disabled = true;
      const r = await ovPre(pa.dataset.ova, { sj: st.sj, cid: y.id, it: z.it, cand: { a: st.sw ? y.st : y.a, st: st.sw ? y.a : y.st, lab: '넘버링 자료 답' }, back: () => libDlg(),
        add: () => libRun([{ x, d, pick: [y], lm: Object.assign({}, st.lm) }], st.sj, st.sw, { stay: 1 }) });
      if (!ov.isConnected) return; if (r) { m.ov.delete(id); st.chk.delete(id); await redraw(); } else pa.disabled = false; return; }
    const jb = e.target.closest('[data-ljb]'); if (jb) { const row = jb.closest('[data-li]'), id = row.dataset.li; m.jb = m.jb || new Set(); if (m.jb.has(id)) m.jb.delete(id); else m.jb.add(id); const s = box.scrollTop; draw(); box.scrollTop = s; return; }
    const ob = e.target.closest('[data-lov]'); if (ob) { const id = ob.closest('[data-li]').dataset.li; if (m.ov.has(id)) m.ov.delete(id); else m.ov.add(id); const s = box.scrollTop; draw(); box.scrollTop = s; return; }   /* 12-10 겹침 칩 = 나란히 보기 */
    const b = e.target.closest('[data-lview]'); if (!b) return; const row = b.closest('[data-li]'), id = row.dataset.li, y = d.items.find(z => z.id === id); const nx = row.nextElementSibling; if (nx && nx.matches('[data-lprev]')) { nx.remove(); row.classList.remove('open'); row.querySelector('.add').textContent = '자세히'; m.op.delete(id); return; } if (y) { row.insertAdjacentHTML('afterend', prevHTML(y)); row.classList.add('open'); row.querySelector('.add').textContent = '접기'; m.op.add(id); } });
  ov.querySelector('footer').addEventListener('click', async e => { const b = e.target.closest('[data-lpb]'); if (!b) return; const k = b.dataset.lpb;
    if (k === 'vis') { st.chk = m.chk = new Set(d.items.filter(y => vis(y) && !have(y)).map(y => y.id)); draw(); return; }
    if (k === 'none') { st.chk.clear(); draw(); return; }
    if (k === 'back') { libDlg({ list: 1 }); return; }
    const pick = d.items.filter(y => st.chk.has(y.id)); if (!pick.length) { H.toast('넣을 문제를 하나 이상 고르세요'); return; }
    const r = await libRun([{ x, d, pick, lm: Object.assign({}, st.lm) }], st.sj, st.sw); if (r) { m.chk = null; m.y = m.by = m.dy = 0; libAt(''); } });   /* 다 넣었으면 다음엔 자료 목록부터 */
  load().then(() => { if (m.chk && m.sj === st.sj) st.chk = m.chk; else reset(); m.sj = st.sj; draw(); dmScroll(ov, m); });
}
/* ---------- 12-10 겹침 검토 — 한 문법: 겹침 칩(답안 보기와 같은 알약 단추) → 나란히 보기(내 문제 │ 상대) → 동작 단추 · 결정은 num.x.<과목>.dp에(백업·합치기·기기 동기화 — 쌍마다 더 최근 t)
   dp[OVK(넘버링 id, 넘버링 id)] = {k, t, d 비슷함, w 까닭, s 이은 출처 't:id', f 스토리를 채웠음}
     k: 'ask' 겹쳐서 따로 넣음(확인 필요) · 'link' 같은 문제로 보고 출처를 자동으로 이음(맞는지 확인) · 'same' 내가 같은 문제로 정함(합침·이음) · 'diff' 다른 문제임 · 'both' 둘 다 둠 · '' 결정 지움(다시 묻기)
   넘버링 id 자리: 내 문제 id · 넣기 전 후보 = 넣으면 받을 id(JB 'jb:<aid>' · 예상 'pr:<aid>' · 넘버링 자료 'lb:…') — 그래서 넣기 전·넣은 뒤가 같은 쌍 */
function ovApply(X, dp, t) {
  X.dp = Object.assign({}, X.dp && typeof X.dp === 'object' ? X.dp : {});
  for (const [a, b, r] of dp) { if (!a || !b || a === b) continue; const k = OVK(a, b), o = X.dp[k]; if ((r.k === 'link' || r.k === 'ask') && o && o.k && o.k !== 'link' && o.k !== 'ask') continue; X.dp[k] = Object.assign({ t: t || now() }, r); }   /* 자동 기록은 사용자 결정을 덮지 않음 */
  return X;
}
function ovPut(sj, dp) { const X = idx(sj); ovApply(X, dp, now()); idxPut(sj, X); if (sj === S.sj && S.root && S.app !== 'rev') sideRender(); }
function ovList(sj) {   /* 검토함 목록 — 지금 과목(S.items)에서 살아 있는 쌍만 */
  const D = ovDec(sj), out = { ask: [], link: [], mine: [] }, by = S.by;
  for (const key in D) { const r = D[key]; if (!r || !r.k) continue; const [a, b] = key.split('|'); const A = by.get(a), B = by.get(b);
    if (r.k === 'ask') { if (A && B && !A.del && !B.del) out.ask.push({ key, r, A, B }); continue; }
    if (r.k === 'link') { const it = A && !A.del && (A.src || []).some(z => z.t + ':' + z.id === r.s) ? A : B && !B.del && (B.src || []).some(z => z.t + ':' + z.id === r.s) ? B : null; if (it) out.link.push({ key, r, it, cid: it === A ? b : a }); continue; }
    out.mine.push({ key, r, A, B, a, b }); }
  out.ask.sort((x, y) => y.r.t - x.r.t); out.link.sort((x, y) => y.r.t - x.r.t); out.mine.sort((x, y) => y.r.t - x.r.t);
  return out;
}
const ovCount = () => { if (!S.sj || !S.items.length) return 0; const L = ovList(S.sj); return L.ask.length + L.link.length; };
function ovSideBtn() { const n = ovCount(); return n ? `<button type="button" class="nm-si" data-act="ovl" title="겹치는 문제 — 넘버링 자료·JB·예상·직접 쓴 문제가 서로 겹친 것을 나란히 보고 합치기·둘 다 두기·떼어 내기">${ICO.ovl}<span class="l">겹침 검토</span><span class="nm-sbadge">${n}</span></button>` : ''; }
const srcLabs = it => [...new Set((it.src || []).map(z => z.lab || KIND[z.t] || z.t))];
function ovSide(lab, o) {   /* 나란히 보기 한 칸 — o = {q, a, st(없으면 칸 안 씀), chips} */
  const ph = '<span class="nm-ph">없음</span>';
  return `<section class="nm-col"><div class="nm-lab">${esc(lab)}</div><div class="nm-c">${disp(sanitize(o.q || '')) || ph}</div><div class="nm-lab">답안</div><div class="nm-c">${disp(sanitize(o.a || '')) || ph}</div><div class="m">${o.chips || ''}</div></section>`;
}
const ovMine = it => ({ q: it.q, a: it.a, chips: (isEmpty(it.st) ? '<span class="nm-chip s0">스토리 없음</span>' : '<span class="nm-chip s1">스토리 있음</span>') + (it.yrs && it.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(it.yrs))}</span>` : '') + srcLabs(it).map(l => `<span class="nm-chip">${esc(l)}</span>`).join('') + (it.lec ? `<span class="nm-chip">${esc(lecName(it.lec))}</span>` : '') });
const lecName = k => { const l = (S.lecs || []).find(x => x.k === k); return l ? (l.d || l.t) : k; };
function ovPairHTML(L, R, acts, note) {
  return `<div class="nm-ovp" data-ovp="1">${note ? `<div class="nm-ovn">${note}</div>` : ''}<div class="nm-body">${ovSide(L[0], L[1])}${ovSide(R[0], R[1])}</div><div class="nm-ovb">${acts.map(x => typeof x === 'string' ? x : `<button type="button" class="nm-btn${x[2] ? ' ' + x[2] : ''}" data-ova="${x[0]}">${esc(x[1])}</button>`).join('')}</div></div>`;
}
const ovNote = z => z ? esc((z.k === 'same' ? '같은 문제로 봄' : z.k === 'sim' ? (z.w === 'ans' ? '문제 글은 같은데 답이 많이 달라요' : z.w === 'pr' ? '사실상 같은 문제(자료 ↔ 예상문제 표)' : '비슷한 문제(' + Math.round(z.d * 100) + '%)') : z.k === 'have' ? '이미 넣은 문제' : '뺀 문제') + (z.w && OVW[z.w] && z.w !== 'ans' ? ' — ' + OVW[z.w] : '')) : '';
/* 넣기 전 겹침(불러오기·넘버링 자료 목록의 행) — 나란히 보기 + 동작 */
function ovPreActs(z, cand, it) {
  if (z.k === 'have' || z.k === 'back') return [['go', '내 문제로 가기']];
  const A = [['keep', '그대로 두기'], ['both', '따로 넣기(둘 다)'], ['link', '출처만 잇기']];
  const fa = isEmpty(it.a) && !isEmpty(cand.a), fs = cand.st != null && isEmpty(it.st) && !isEmpty(cand.st);
  if (fa || fs) A.push(['fill', '빈 칸만 채우기(' + [fa ? '답안' : '', fs ? '스토리' : ''].filter(Boolean).join('·') + ')']);
  else if (!isEmpty(it.a) && !isEmpty(cand.a) && ansN(it.a) !== ansN(cand.a)) A.push(['app', '답안 덧붙이기']);
  A.push(['go', '내 문제로 가기']); return A;
}
async function ovPre(act, o) {   /* o = {sj, cid, it 내 문제, cand {a, st, lab}, add: async () => 넣기(지금 결정 그대로)} → 'redraw' | 'close' | null */
  if (act === 'keep') return 'close';
  if (act === 'go') { ovGo(o.sj, o.it.id, o.back); return null; }
  ovPut(o.sj, [[o.cid, o.it.id, { k: act === 'both' ? 'both' : 'same' }]]);
  const r = await o.add(); if (!r) return 'redraw';
  if (act === 'fill' || act === 'app') recEdit(o.sj, o.it.id, x => {
    if (act === 'fill') { if (isEmpty(x.a) && !isEmpty(o.cand.a)) x.a = sanitize(o.cand.a); if (o.cand.st != null && isEmpty(x.st) && !isEmpty(o.cand.st)) x.st = sanitize(o.cand.st); }
    else x.a = (x.a || '') + `<p><b>＋ ${esc(o.cand.lab || '가져온 답')}</b></p>` + sanitize(o.cand.a);
  });
  return 'redraw';
}
function recEdit(sj, id, f) {   /* 문제 하나 고치기(지금 과목이면 화면 문제 그대로 · 다른 과목이면 저장 기록) — 고친 칸은 '마지막 수정 전으로'에 남김 */
  const it = sj === S.sj ? S.by.get(id) : null;
  if (it) { const a0 = it.a, s0 = it.st; f(it); if (it.a !== a0) it.prev = { f: 'a', h: a0, at: now() }; else if (it.st !== s0) it.prev = { f: 'st', h: s0, at: now() }; touch(it); put(it); if (S.root) refreshItem(it, true); return; }
  let r = null; try { r = JSON.parse(sGet(keyI(sj, id))); } catch (e) {} if (!r) return; f(r); r.u = now(); rawPut(keyI(sj, id), r);
}
function ovGo(sj, id, back) {   /* 내 문제로 가기 — 창을 닫고 그 문제로 · 알림 '↩ 겹침 창으로'(거르기·자리 기억 그대로 다시 열림) */
  dlgClose(); const it = S.by.get(id);
  const ret = back ? { label: '↩ 창으로 돌아가기', fn: back } : null;
  if (sj !== S.sj) { switchSubject(sj, { flash: id }); if (ret) H.toast('그 문제로 왔어요', { level: 'result', id: 'nmovgo', action: ret }); return; }
  if (!it || it.del) { H.toast('그 문제는 목록에서 뺀 문제예요 — 맨 아래 \'목록에서 뺀 문제\'에서 다시 넣을 수 있어요', { level: 'result', id: 'nmovgo', action: ret }); return; }
  flash(id); H.toast('그 문제로 왔어요', { level: 'result', id: 'nmovgo', action: ret });
}
/* 내 문제 ↔ 내 문제(따로 넣은 겹침) — 합치기: 남길 문제 = 먼저 있던 것(B) · 답안·스토리는 고른 쪽 또는 둘 다 이어 붙임 · 다른 쪽은 '뺀 문제'(되돌리기·다시 넣기) */
function ovMergeHTML(A, B) {
  const sel = (f, nm) => { const a = A[f], b = B[f]; if (isEmpty(a) && isEmpty(b)) return ''; if (isEmpty(a) || isEmpty(b) || ansN(a) === ansN(b)) return ''; return `<label>${nm} <select data-ovmf="${f}"><option value="B">먼저 있던 문제 것</option><option value="A">새로 넣은 문제 것</option><option value="AB">둘 다 이어 붙이기</option></select></label>`; };
  const s = sel('a', '답안') + sel('st', '스토리');
  return `<div class="nm-ovmg" data-ovmg="1" hidden><span>합치면 출처·연도·JB 칩·태그는 모두 모아요.${s ? '' : ' 답안·스토리는 비어 있는 칸만 채워요.'}</span>${s}<button type="button" class="nm-btn pri" data-ova="mergego">합치기</button><button type="button" class="nm-btn" data-ova="mergeno">취소</button></div>`;
}
function ovMerge(sj, keep, drop, mf, key) {
  const t = now(), ks = [keyI(sj, keep.id), keyI(sj, drop.id), 'num.x.' + sj], before = new Map(ks.map(k => [k, sGet(k)]));
  const pick = (f, m) => { const a = keep[f], b = drop[f]; if (isEmpty(a)) return b; if (isEmpty(b)) return a; return m === 'A' ? b : m === 'AB' ? a + `<p><b>＋ 합친 문제의 ${f === 'a' ? '답안' : '스토리'}</b></p>` + b : a; };
  const a0 = keep.a, s0 = keep.st;
  keep.a = pick('a', mf.a); keep.st = pick('st', mf.st);
  if (keep.a !== a0) keep.prev = { f: 'a', h: a0, at: t }; else if (keep.st !== s0) keep.prev = { f: 'st', h: s0, at: t };
  drop.src.forEach(s => { if (!keep.src.some(z => z.t === s.t && z.id === s.id && z.lab === s.lab)) keep.src.push(Object.assign({}, s)); });
  keep.yrs = [...new Set(keep.yrs.concat(drop.yrs))].sort((a, b) => b - a); keep.tags = [...new Set((keep.tags || []).concat(drop.tags || []))]; if (!keep.pm && drop.pm) keep.pm = drop.pm;
  drop.del = true; touch(keep); touch(drop);
  if (!put(keep) || !put(drop)) { for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} } switchSubject(sj, { force: true }); H.toast('합치지 못했어요 — 저장 공간이 부족해요(그대로 두었어요)', { level: 'error', id: 'nmovm' }); return false; }
  ovPut(sj, [[keep.id, drop.id, { k: 'same', m: 1 }]]);
  render({ flash: keep.id }); sideRender();
  H.toast('하나로 합쳤어요 — 다른 쪽은 맨 아래 \'목록에서 뺀 문제\'에 있어요', { level: 'result', id: 'nmovm', action: { label: '되돌리기', fn: () => { for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} } lqDrop([...before.keys()]); ovUndo(sj); H.toast('합치기 전으로 되돌렸어요', { level: 'result', id: 'nmovm' }); } } });
  return true;
}
/* 자동으로 이은 것 떼어 내기 — 그 출처를 내 문제에서 빼고(그 출처에서만 온 연도도) '다른 문제'로 기억한 뒤 그 문제를 따로 넣음(누락 없이) */
async function ovUndo(sj) { const open = !!document.querySelector('#numv .nm-ov [data-ovlist]'); dlgClose(); await switchSubject(sj, { force: true }); if (open) ovBox(); }   /* 되돌리기 — 다시 읽고, 겹침 검토함이 열려 있었으면 새로 그려서 다시 엶 */
function srcCut(it, i) {   /* 출처 하나 빼기 + 그 출처에서만 온 연도 빼기 → 뺀 출처 */
  const s = it.src.splice(i, 1)[0]; if (!s) return null;
  const keep = new Set(it.src.flatMap(z => z.yrs || [])), gone = (s.yrs || []).filter(y => !keep.has(y));
  if (gone.length) it.yrs = it.yrs.filter(y => !gone.includes(y));
  return s;
}
const srcCid = s => s.t === 'jb' ? 'jb:' + s.id : s.t === 'pred' ? 'pr:' + s.id : s.id;
async function ovSplit(sj, it, sKey) {
  const i = it.src.findIndex(z => z.t + ':' + z.id === sKey); if (i < 0) return false;
  const s = it.src[i], cid = srcCid(s), ks = [keyI(sj, it.id), keyI(sj, cid), 'num.x.' + sj], before = new Map(ks.map(k => [k, sGet(k)]));
  let y = null, x = null, d = null;
  if (s.t === 'word' && s.lib) { try { d = await libOf(s.lib); } catch (e) {} y = d && d.items.find(z => z.id === s.id); x = (window.JBLNUM_LIB || []).find(o => o.id === s.lib); }
  srcCut(it, i);
  if (y) { const js = libJbSrc(sj, y); it.src = it.src.filter((z, j) => !(z.t === 'jb' && js.some(q => q.id === z.id) && 'jb:' + z.id !== it.id)); const rec = ovDec(sj)[OVK(cid, it.id)]; if (rec && rec.f && it.st === sanitize(y.st)) it.st = ''; }   /* 그 자료 문제가 데려온 JB 출처·채운 스토리도 같이 */
  touch(it); put(it); ovPut(sj, [[cid, it.id, { k: 'diff' }]]);
  let r = null;
  if (y && x) r = await libRun([{ x, d, pick: [y], lm: Object.fromEntries(d.secs.map(z => [z.k, libLecDefault(sj, z, lectures(sj, S.seed))])) }], sj, false, { stay: 1, quiet: 1 });
  else if (s.t === 'jb' || s.t === 'pred') { const c = jbList(sj).find(z => z.t === s.t && z.id === s.id); if (c) r = addMany(planOf([c], S.items, sj), [], new Set(), sj); }
  if (S.root) { render({ flash: it.id }); sideRender(); }
  H.toast(r && !r.err ? '떼어 내서 따로 넣었어요 — 이 쌍은 다시 겹침으로 묻지 않아요' : '연결을 끊었어요 — 원래 문제를 찾지 못해 따로 넣지는 못했어요(불러오기에서 다시 넣을 수 있어요)', { level: 'result', id: 'nmovs', action: { label: '되돌리기', fn: () => { for (const [k, v] of before) { try { sPut(k, v); } catch (_) {} } lqDrop([...before.keys()]); ovUndo(sj); H.toast('떼어 내기 전으로 되돌렸어요', { level: 'result', id: 'nmovs' }); } } });
  return true;
}
/* 이미 들어온 것 중 겹침 찾기 — 같은 과목 문제끼리 같은 판정(dupOf) → 아직 정하지 않은 쌍은 'ask'로 */
function ovScan(sj) {
  const L = S.items.filter(it => !it.del), D = ovDec(sj), seen = [], dp = [];
  for (const it of L) { const k = kOf(it); if (keyOK(k) && seen.length) { const z = dupOf({ t: '-', id: '-', cid: it.id, key: k, q: it.q, a: it.a, lk: itemLinks(sj, it) }, seen, D); if (z && (z.k === 'same' || z.k === 'sim') && z.w !== 'me') { const r = D[OVK(it.id, z.it.id)]; if (!r || !r.k) dp.push([it.id, z.it.id, { k: 'ask', d: z.k === 'same' ? 1 : Math.round(z.d * 100) / 100, w: z.k === 'same' ? 'scan' : (z.w || '') }]); } } seen.push(it); }
  if (dp.length) ovPut(sj, dp); return dp.length;
}
OVW.scan = '문제 글이 같아요(내 넘버링에서 찾음)';
async function ovBox(o) {   /* 겹침 검토함 — 확인 필요(따로 넣은 겹침) · 자동으로 이은 것 · 내가 정한 것 */
  o = o || {}; if (!S.root || S.app === 'rev') return; const sj = S.sj; const mem = DM.get('o:' + sj) || { open: new Set(), y: 0 }; DM.set('o:' + sj, mem); if (o.id) mem.focus = o.id;
  const ov = dlg('겹침 검토 — ' + subjT(sj), `<div class="nm-lnote">넘버링 자료·JB 기출·예상문제·직접 쓴 문제가 서로 겹친 것이에요. 자동으로는 <b>같은 출처(이미 넣음)</b>만 건너뛰고, 나머지는 여기서 나란히 보고 정해요 — 정한 쌍은 어느 창에서도 다시 묻지 않아요.</div><div class="nm-ilist" data-ovlist="1" style="max-height:64vh"></div>`,
    `<span data-ovsum="1" style="font-size:13.5px"></span><span style="flex:1"></span><button type="button" class="nm-btn" data-ovb="scan" title="같은 과목 문제끼리 같은 문제·비슷한 문제를 찾아 확인 목록에 올려요">내 넘버링에서 겹치는 문제 찾기</button><button type="button" class="nm-btn" data-x="1">닫기</button>`);
  if (!ov) return;
  const box = ov.querySelector('[data-ovlist]');
  const row = (key, title, sub, chip) => `<div class="nm-ovr${mem.open.has(key) ? ' on' : ''}" data-ovk="${esc(key)}"><div class="nm-irow"><div><div class="t">${esc(title)}</div><div class="m">${chip}<span class="nm-ovx">↔ ${esc(sub)}</span></div></div><button type="button" class="nm-ivb" data-ovv="1" aria-expanded="${mem.open.has(key)}">${mem.open.has(key) ? '접기' : '나란히 보기'}</button></div>${mem.open.has(key) ? panel(key) : ''}</div>`;
  let OL = ovList(sj);
  const find = key => OL.ask.find(p => p.key === key) || OL.link.find(p => p.key === key) || OL.mine.find(p => p.key === key);
  const candOf = cid => { if (/^(jb|pr):/.test(cid)) { const c = jbList(sj).find(z => z.cid === cid); if (c) return { q: c.q, a: c.a, chips: `<span class="nm-chip k-${c.t}">${c.t === 'jb' ? 'JB 기출' + (c.prof ? ' · ' + esc(c.prof) : '') : '예상문제'}</span>${c.yrs.length ? `<span class="nm-chip yr">${esc(yrsTxt(c.yrs))}</span>` : ''}` }; } return null; };
  const panel = key => { const p = find(key); if (!p) return '';
    if (p.r.k === 'ask') { const [A, B] = p.A.c >= p.B.c ? [p.A, p.B] : [p.B, p.A];   /* B = 먼저 있던 문제 */
      return ovPairHTML(['먼저 있던 문제', ovMine(B)], ['새로 넣은 문제', ovMine(A)], [['both', '둘 다 두기'], ['diff', '다른 문제임'], ['merge', '같은 문제 — 합치기', 'pri'], ['goB', '먼저 있던 문제로 가기'], ['goA', '새로 넣은 문제로 가기'], ovMergeHTML(A, B)], ovNote({ k: 'sim', d: p.r.d || 0, w: p.r.w })); }
    if (p.r.k === 'link') { const s = p.it.src.find(z => z.t + ':' + z.id === p.r.s), c = candOf(p.cid);
      return ovPairHTML(['내 문제(출처를 이음)', ovMine(p.it)], ['이어 붙인 출처', c || { q: '<p>' + esc((s && s.lab) || p.cid) + '</p>', a: '', chips: `<span class="nm-chip">${esc((s && s.lab) || '')}</span>` }], [['ok', '맞아요(같은 문제)', 'pri'], ['split', '다른 문제임 — 떼어 내서 따로 넣기'], ['go', '내 문제로 가기']], esc('같은 문제로 보고 출처만 이었어요' + (p.r.w && OVW[p.r.w] ? ' — ' + OVW[p.r.w] : '') + (p.r.f ? ' · 비어 있던 스토리를 채웠어요' : ''))); }
    const sideOf = (it, id) => it ? ovMine(it) : candOf(id) || { q: '<p>' + esc(id) + '</p>', a: '' };
    return ovPairHTML(['한쪽', sideOf(p.A, p.a)], ['다른 쪽', sideOf(p.B, p.b)], [['undo', '결정 지우기(다시 묻기)']], esc('내가 정함: ' + ({ same: '같은 문제', diff: '다른 문제', both: '둘 다 둠' }[p.r.k] || p.r.k) + ' · ' + new Date(p.r.t).toLocaleString('ko-KR')));
  };
  const tt = it => plain(it.q).replace(/\s+/g, ' ').trim() || '(문제 글 없음)';
  const draw = () => {
    OL = ovList(sj);
    const ask = OL.ask.map(p => { const [A, B] = p.A.c >= p.B.c ? [p.A, p.B] : [p.B, p.A]; return row(p.key, tt(A), tt(B), `<span class="nm-chip rv">${esc(p.r.w === 'ans' ? '글 같음 · 답 다름' : p.r.w === 'pr' ? '같은 예상문제' : p.r.d >= 1 ? '같은 글' : '비슷함 ' + Math.round((p.r.d || 0) * 100) + '%')}</span>`); }).join('');
    const link = OL.link.map(p => { const s = p.it.src.find(z => z.t + ':' + z.id === p.r.s); return row(p.key, tt(p.it), (s && s.lab) || p.cid, '<span class="nm-chip s2">출처 이음</span>'); }).join('');
    const mine = OL.mine.map(p => row(p.key, p.A ? tt(p.A) : p.a, p.B ? tt(p.B) : p.b, `<span class="nm-chip">${esc({ same: '같은 문제', diff: '다른 문제', both: '둘 다 둠' }[p.r.k] || p.r.k)}</span>`)).join('');
    box.innerHTML = (ask ? `<div class="nm-lsech">확인 필요 ${OL.ask.length} <small>— 겹쳐서 따로 넣은 문제 · 같은 문제면 합치고, 아니면 '둘 다 두기'·'다른 문제임'</small></div>` + ask : '')
      + (link ? `<div class="nm-lsech">자동으로 이은 것 ${OL.link.length} <small>— 같은 문제로 보고 출처만 이음 · 다르면 떼어 내기</small></div>` + link : '')
      + (!ask && !link ? '<div class="nm-empty">확인할 겹침이 없어요. 아래 \'내 넘버링에서 겹치는 문제 찾기\'로 이미 들어온 문제끼리도 찾아볼 수 있어요.</div>' : '')
      + (mine ? `<details class="nm-lother"${mem.mineOpen ? ' open' : ''} data-ovmine="1"><summary>내가 정한 것 ${OL.mine.length} <small>(같은 문제·다른 문제·둘 다 둠 — 지우면 다시 물어요)</small></summary>${mine}</details>` : '');
    ov.querySelector('[data-ovsum]').textContent = `확인 필요 ${OL.ask.length} · 자동으로 이은 것 ${OL.link.length}`;
    sideRender();
  };
  draw();
  if (mem.focus) { const k = [...OL.ask, ...OL.link].find(p => p.key.split('|').includes(mem.focus)); mem.focus = null; if (k) { mem.open.add(k.key); draw(); const e = box.querySelector(`[data-ovk="${CSS.escape(k.key)}"]`); if (e) e.scrollIntoView({ block: 'start' }); } }
  else if (mem.y) box.scrollTop = mem.y;
  box.addEventListener('scroll', () => { mem.y = box.scrollTop; }, { passive: true });
  ov.addEventListener('toggle', e => { if (e.target.matches && e.target.matches('[data-ovmine]')) mem.mineOpen = e.target.open; }, true);
  const back = () => ovBox();
  box.addEventListener('click', async e => {
    const r = e.target.closest('[data-ovk]'); if (!r) return; const key = r.dataset.ovk;
    if (e.target.closest('[data-ovv]')) { if (mem.open.has(key)) mem.open.delete(key); else mem.open.add(key); const y = box.scrollTop; draw(); box.scrollTop = y; return; }
    const b = e.target.closest('[data-ova]'); if (!b) return; const act = b.dataset.ova, p = find(key); if (!p) return;
    const [a, c] = key.split('|'), y = box.scrollTop, done = () => { if (!ov.isConnected) return; mem.open.delete(key); draw(); box.scrollTop = y; const dd = ov.querySelector('.nm-dlg'); if (dd && !dd.contains(document.activeElement)) dd.focus({ preventScroll: true }); };   /* 다시 그린 뒤에도 Esc가 먹게 */
    if (act === 'both' || act === 'diff' || act === 'ok') { ovPut(sj, [[a, c, { k: act === 'ok' ? 'same' : act }]]); done(); return; }
    if (act === 'undo') { ovPut(sj, [[a, c, { k: '' }]]); if (p.r.k === 'diff' && /^jb:/.test(c + '|' + a)) libJbSync(sj).catch(() => {}); done(); return; }
    if (act === 'merge') { const m = r.querySelector('[data-ovmg]'); if (m) { m.hidden = false; b.hidden = true; } return; }
    if (act === 'mergeno') { const m = r.querySelector('[data-ovmg]'); if (m) m.hidden = true; const mb = r.querySelector('[data-ova=merge]'); if (mb) mb.hidden = false; return; }
    if (act === 'mergego') { const [A, B] = p.A.c >= p.B.c ? [p.A, p.B] : [p.B, p.A], mf = {}; $$('[data-ovmf]', r).forEach(s => { mf[s.dataset.ovmf] = s.value === 'A' ? 'A' : s.value === 'AB' ? 'AB' : 'B'; }); if (ovMerge(sj, B, A, mf, key)) done(); return; }
    if (act === 'goA' || act === 'goB') { const [A, B] = p.A.c >= p.B.c ? [p.A, p.B] : [p.B, p.A]; ovGo(sj, (act === 'goA' ? A : B).id, back); return; }
    if (act === 'go') { ovGo(sj, p.it.id, back); return; }
    if (act === 'split') { b.disabled = true; await ovSplit(sj, p.it, p.r.s); if (ov.isConnected) done(); return; }
  });
  ov.querySelector('footer').addEventListener('click', e => { if (!e.target.closest('[data-ovb=scan]')) return; const n = ovScan(sj); draw(); H.toast(n ? `겹치는 문제 ${n}쌍을 찾았어요 — '확인 필요'에서 나란히 보고 정하세요` : '새로 찾은 겹침이 없어요', { level: 'result', id: 'nmovscan' }); });
}

/* ---------- ChatGPT 주고받기(파일 · JSON — 따로 AI 연결 없음) ----------
   내보내기: 문제·답안 원문 글(줄바꿈·번호·표 칸 살린 맨글) + 문제마다 고유 id + 내보낼 때 스토리 지문 s0 · 강의로 묶음 · 기본은 스토리 빼고(토큰 절약) · 많으면 나눠 받기
   가져오기: id로만 연결(번호·정렬과 무관) · 넘버링 스토리만 바꿈(문제·답안·출처·연도 그대로) · 바로 덮어쓰지 않고 미리 보기 → 고른 것만
     새 스토리(지금 비어 있음) = 기본 선택 · 이미 있는 스토리 = 기본 보호(직접 골라야 바뀜) · 내보낸 뒤 JBL에서 고친 스토리(s0 ≠ 지금) = 충돌
     ID 없음·중복·뺀 문제·문제 글 다름(ID 엉킴)·형식 오류 = 적용 안 됨 · 한 번에 쓰고 실패하면 전부 되돌림 · ⋯ '마지막 수정 전으로'와 알림 '되돌리기' */
const AIF = 'jbl-numbering', AIV = 1;
const AI_RULES = ['items마다 q(문제)와 a(정답)를 읽고, 정답 항목을 순서대로 떠올리게 하는 한국어 넘버링 스토리(앞글자 따기·연상 문장 등)를 story에 써 줘.', 'id·s0·q는 한 글자도 바꾸지 말고 그대로 돌려줘(q로 문제를 다시 확인해). a는 바꾸지 마(돌려줄 때 빼도 돼).', '정답에 없는 내용은 더하지 마. 정답 항목의 수와 순서를 그대로 따라가.', 'story는 줄바꿈(\\n)으로 나눈 맨글로 쓰고, 강조는 **굵게**만 써.', 'story가 이미 있으면 더 외우기 쉽게 다듬거나 그대로 둬.', '돌려줄 때는 format·v·sid·batch와 구조(lecs → items)를 그대로 두고, 설명 없이 JSON만 줘(가능하면 .json 파일로).'];
const AI_PROMPT = '첨부한 JSON 파일은 치의학 시험 대비 넘버링 문제야. 파일 안 rules를 지켜서 각 문제(items)의 story(넘버링 스토리)를 채운 뒤, 같은 구조의 JSON 파일 하나로 돌려줘. 파일로 못 주면 JSON 전체를 코드 블록 하나로 줘.';
function hsh(s) { s = String(s || ''); if (!s) return '0'; let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36); }   /* 저장된 스토리 글의 지문(내보낸 뒤 고쳤는지 알아봄) */
function toText(h) {   /* AI용 맨글 — 글자는 그대로, 줄바꿈·번호 목록(1. / •)·표(칸 ' | ')만 살림 · 그림은 [그림] */
  if (!h) return '';
  const t = document.createElement('template'); t.innerHTML = h; let out = '';
  const nl = () => { if (out && !out.endsWith('\n')) out += '\n'; };
  const walk = n => {
    for (const c of n.childNodes) {
      if (c.nodeType === 3) { out += c.data; continue; }
      if (c.nodeType !== 1) continue;
      const tg = c.tagName;
      if (tg === 'BR') { out += '\n'; continue; }
      if (tg === 'IMG') { out += '[그림]'; continue; }
      if (tg === 'TABLE') { nl(); for (const tr of c.querySelectorAll('tr')) out += [...tr.children].map(td => toText(td.innerHTML).replace(/\s*\n\s*/g, ' ').trim()).join(' | ') + '\n'; continue; }
      if (tg === 'OL' || tg === 'UL') { nl(); let i = 0; for (const li of c.children) { out += (tg === 'OL' ? (++i) + '. ' : '• '); walk(li); nl(); } continue; }
      const blk = /^(P|DIV|LI|H[1-6]|TR|SECTION)$/.test(tg);
      if (blk) nl(); walk(c); if (blk) nl();
    }
  };
  walk(t.content);
  return out.replace(/ /g, ' ').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
}
function storyHTML(s) {   /* ChatGPT 맨글 → 스토리 HTML(줄 = 문단 · **굵게** · ==형광펜==) */
  const inl = x => esc(x).replace(/\*\*([^*\n]+?)\*\*/g, '<b>$1</b>').replace(/==([^=\n]+?)==/g, '<span style="background-color:#FFFF00">$1</span>');
  const L = String(s).replace(/\r\n?/g, '\n').replace(/\\n/g, '\n').split('\n');
  while (L.length && !L[0].trim()) L.shift(); while (L.length && !L[L.length - 1].trim()) L.pop();
  const h = toStore(L.map(l => l.trim() ? '<p>' + inl(l.replace(/\s+$/, '')) + '</p>' : '<p><br></p>').join(''));
  return isEmpty(h) ? '' : h;
}
const STF = [['', '모든 상태'], ['0', '미작성(스토리 없음)만'], ['1', '작성 중만'], ['n2', '완성 제외'], ['2', '완성만']];
function scopeList(sc, lec, stf) {
  const K = lecKeys(); let L = ordered();
  if (sc === 'sel') L = L.filter(it => S.sel.has(it.id)); else if (sc === 'flt') L = L.filter(visible); else if (sc === 'lec') L = L.filter(it => (K.has(it.lec) ? it.lec : '') === lec);
  if (stf === 'n2') L = L.filter(it => stOf(it) !== 2); else if (stf) L = L.filter(it => String(stOf(it)) === stf);
  return L;
}
function scopeLab(sc, lec) { return sc === 'sel' ? '고른 문제' : sc === 'flt' ? '지금 보이는 문제' : sc === 'lec' ? (lecOf(lec).d || lecOf(lec).t) : '과목 전체'; }
function scopeHTML(pre, name) {
  const n = lecCounts(), nS = [...S.sel].filter(id => S.by.has(id) && !S.by.get(id).del).length, L = S.lecs.filter(l => n[l.k]);
  if (pre === 'sel' && !nS) pre = 'all';
  const r = (v, t, c, dis) => `<label class="nm-rad${dis ? ' off' : ''}"><input type="radio" name="${name}" value="${v}"${pre === v ? ' checked' : ''}${dis ? ' disabled' : ''}>${t}${c != null ? ` <small>${c}</small>` : ''}</label>`;
  const cl = S.curLec != null && n[S.curLec] ? S.curLec : (L[0] || {}).k;
  return `<div class="nm-fld"><span>범위</span><div class="nm-rads">${r('all', '과목 전체', counts().n)}${r('flt', '지금 보이는 문제(필터·검색)', S.visN || 0)}${r('sel', '고른 문제', nS, !nS)}<span class="nm-radl">${r('lec', '강의', null, !L.length)}<select data-sc-lec="1" aria-label="강의"${L.length ? '' : ' disabled'}>${L.map(l => `<option value="${esc(l.k)}"${l.k === cl ? ' selected' : ''}>${esc(l.d || l.t)} (${n[l.k]})</option>`).join('')}</select></span></div></div>`;
}
function scopeOf(ov, name) { const r = ov.querySelector(`input[name=${name}]:checked`), l = ov.querySelector('[data-sc-lec]'); return { sc: r ? r.value : 'all', lec: l ? l.value : '' }; }
function scopeWire(ov, name, f) { ov.addEventListener('change', e => { if (e.target.matches('[data-sc-lec]')) { const r = ov.querySelector(`input[name=${name}][value=lec]`); if (r && !r.disabled) r.checked = true; } f(); }); }
function saveFile(name, text, type) { const b = new Blob([text], { type: type || 'application/json;charset=utf-8' }), u = URL.createObjectURL(b), a = document.createElement('a'); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 5000); }
function copyText(t, okMsg) {
  const fb = () => { const a = document.createElement('textarea'); a.value = t; a.setAttribute('readonly', ''); a.style.cssText = 'position:fixed;left:-9999px;top:0'; document.body.appendChild(a); a.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (e) {} a.remove(); H.toast(ok ? okMsg : '복사하지 못했어요 — [파일 받기]를 써 주세요', ok ? undefined : { level: 'error' }); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(() => H.toast(okMsg), fb); else fb();
}
const fsafe = s => String(s || '').replace(/[\\/:*?"<>|\s]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 40);
function aiPayload(L, inc, batch, part) {
  const K = lecKeys(), gs = [], gm = new Map();
  for (const it of L) {
    const lk = K.has(it.lec) ? it.lec : ''; let g = gm.get(lk); if (!g) { g = { lec: lecOf(lk).t, items: [] }; gm.set(lk, g); gs.push(g); }
    g.items.push({ id: it.id, q: toText(it.q), a: toText(it.a), story: inc && !isEmpty(it.st) ? toText(it.st) : '', s0: hsh(it.st) });
  }
  const o = { format: AIF, v: AIV, sid: S.sj, subject: subjT(S.sj), batch, part, n: L.length, rules: AI_RULES, lecs: gs };
  return JSON.stringify(o).replace(/\[\{"id":/g, '[\n{"id":').replace(/\},\{"id":/g, '},\n{"id":').replace(/,"lecs":\[/, ',\n"lecs":[');   /* 문제 한 줄씩(사람이 열어 봐도 읽힘 · 공백 최소) */
}
function aiExportDlg(pre) {
  endEdit(true);
  const sc0 = pre || (S.sel.size ? 'sel' : 'all'), st0 = sc0 === 'sel' ? '' : '0';   /* 직접 고른 문제는 모두 · 그 밖에는 스토리 없는 문제만 */
  const ov = dlg('ChatGPT로 내보내기 — 넘버링 스토리 맡기기', `${scopeHTML(sc0, 'xsc')}`
    + `<div class="nm-g2"><label class="nm-fld"><span>제작 상태</span><select data-xo="st">${STF.map(([v, t]) => `<option value="${v}"${v === st0 ? ' selected' : ''}>${t}</option>`).join('')}</select></label><label class="nm-fld"><span>한 파일에 (ChatGPT 답이 잘리지 않게)</span><select data-xo="chunk"><option value="30">30문제씩</option><option value="50" selected>50문제씩</option><option value="100">100문제씩</option><option value="0">나누지 않음</option></select></label></div>`
    + `<label class="nm-chk"><input type="checkbox" data-xo="inc">이미 쓴 스토리도 넣기 <small>— ChatGPT가 다듬게(기본은 빼서 토큰 절약)</small></label>`
    + `<div class="nm-xsum" data-xsum="1"></div><div class="nm-xparts" data-xparts="1"></div>`
    + `<details class="nm-how"><summary>쓰는 법</summary><ol><li>[파일 받기]로 .json 파일을 받아요(많으면 나눠서).</li><li>ChatGPT에 파일을 올리고 [안내문 복사]한 글을 붙여 보내요.</li><li>ChatGPT가 돌려준 파일(또는 답 글 전체)을 사이드바 [ChatGPT 결과 가져오기]에 넣어요 — 바뀌는 것을 먼저 보여 주고, 고른 것만 넣어요.</li></ol></details>`,
    `<button type="button" class="nm-btn" data-xo="prompt" title="ChatGPT에 파일과 함께 보낼 짧은 안내문">안내문 복사</button><span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">닫기</button>`);
  if (!ov) return;
  const batch = now().toString(36); let parts = [];
  const draw = () => {
    const { sc, lec } = scopeOf(ov, 'xsc'), stf = ov.querySelector('[data-xo=st]').value, inc = ov.querySelector('[data-xo=inc]').checked, cs = +ov.querySelector('[data-xo=chunk]').value;
    const L = scopeList(sc, lec, stf), nP = cs && L.length > cs ? Math.ceil(L.length / cs) : 1, sub = (subjects().find(s => s.id === S.sj) || {}).sh || S.sj;
    parts = []; for (let i = 0; i < nP; i++) { const seg = cs ? L.slice(i * cs, (i + 1) * cs) : L; if (!seg.length) break; parts.push({ seg, from: i * (cs || 0) + 1, txt: null, name: `JBL넘버링_${fsafe(sub)}_${fsafe(scopeLab(sc, lec))}_${L.length}문제${nP > 1 ? `_${i + 1}of${nP}` : ''}.json`, part: nP > 1 ? (i + 1) + '/' + nP : '1/1' }); }
    const chars = parts.reduce((m, p) => m + (p.txt = aiPayload(p.seg, inc, batch, p.part)).length, 0);
    ov.querySelector('[data-xsum]').innerHTML = L.length ? `내보낼 문제 <b>${L.length}</b>개${nP > 1 ? ` · 파일 <b>${nP}</b>개` : ''} · 약 ${chars.toLocaleString()}자 <small>(문제·답안 원문 그대로 · 문제마다 고유 id)</small>` : '<span class="nm-warn">내보낼 문제가 없어요 — 범위·제작 상태를 바꿔 보세요.</span>';
    ov.querySelector('[data-xparts]').innerHTML = parts.map((p, i) => `<div class="nm-xpart"><b>${nP > 1 ? (i + 1) + '번 파일' : '파일'}</b><span>${p.seg.length}문제${nP > 1 ? ` (${p.from}–${p.from + p.seg.length - 1})` : ''}</span><span style="flex:1"></span><button type="button" class="nm-btn pri" data-xget="${i}">파일 받기</button><button type="button" class="nm-btn" data-xcp="${i}" title="파일 대신 내용을 복사해 ChatGPT에 바로 붙여 넣기">내용 복사</button></div>`).join('');
  };
  scopeWire(ov, 'xsc', draw); draw();
  ov.addEventListener('click', e => {
    const g = e.target.closest('[data-xget]'), c = e.target.closest('[data-xcp]'), pr = e.target.closest('[data-xo=prompt]');
    if (g) { const p = parts[+g.dataset.xget]; if (p) { saveFile(p.name, p.txt); H.toast('받았어요 — ChatGPT에 이 파일과 안내문을 보내세요', { level: 'result' }); } }
    else if (c) { const p = parts[+c.dataset.xcp]; if (p) copyText(AI_PROMPT + '\n\n' + p.txt, '안내문과 함께 복사했어요 — ChatGPT에 붙여 넣으세요'); }
    else if (pr) copyText(AI_PROMPT, '안내문을 복사했어요');
  });
}
function aiParse(txt) {
  let s = String(txt || '').replace(/^﻿/, '').trim();
  const fc = /```(?:json)?\s*([\s\S]*?)```/i.exec(s); if (fc && /[{[]/.test(fc[1])) s = fc[1].trim();
  if (!/^[[{]/.test(s)) { const i = s.search(/[[{]/); if (i >= 0) s = s.slice(i); }
  const j = Math.max(s.lastIndexOf('}'), s.lastIndexOf(']')); if (j >= 0) s = s.slice(0, j + 1);
  let o; try { o = JSON.parse(s); } catch (e) { throw new Error('JSON으로 읽지 못했어요 — ChatGPT가 준 파일(또는 답 글 전체)을 그대로 넣어 주세요'); }
  if (o && !Array.isArray(o) && typeof o === 'object' && o.format != null && o.format !== AIF) throw new Error('JBL 넘버링 파일이 아니에요(format: ' + String(o.format).slice(0, 30) + ')');
  if (o && !Array.isArray(o) && +o.v > AIV) throw new Error('더 새 판 형식(v' + o.v + ')이에요 — 사이트를 새로고침한 뒤 다시 해 주세요');
  const list = [], take = a => { if (Array.isArray(a)) for (const x of a) if (x && typeof x === 'object' && !Array.isArray(x)) list.push(x); };
  if (Array.isArray(o)) take(o); else if (o && typeof o === 'object') { take(o.items); if (Array.isArray(o.lecs)) o.lecs.forEach(g => { if (g && typeof g === 'object') take(g.items); }); }
  if (!list.length) throw new Error('문제(items)가 없어요 — 내보낸 파일 구조(lecs → items)를 그대로 돌려받았는지 확인해 주세요');
  if (list.length > 5000) throw new Error('한 번에 5000문제까지만 가져올 수 있어요 — 나눠서 넣어 주세요');
  return { meta: Array.isArray(o) ? {} : o, list };
}
const AIK = { new: ['새 스토리', 'ok'], upd: ['이미 있는 스토리 바꿈', 'warn'], cf: ['충돌 — 내보낸 뒤 JBL에서 고친 스토리', 'bad'], same: ['변경 없음', 'mute'], empty: ['ChatGPT 스토리가 비어 있음', 'mute'], miss: ['맞는 문제 없음(ID)', 'bad'], dup: ['파일 안에 같은 ID가 여러 번', 'bad'], del: ['목록에서 뺀 문제', 'mute'], qdiff: ['문제 글이 달라요 — ID가 엉켰을 수 있어요', 'bad'], bad: ['스토리 형식 오류', 'bad'] };
const aiCan = k => k === 'new' || k === 'upd' || k === 'cf';
function aiPlan(P) {
  const idOf = x => typeof x.id === 'string' ? x.id.trim() : (typeof x.id === 'number' ? String(x.id) : ''), cnt = new Map();
  P.list.forEach(x => { const id = idOf(x); if (id) cnt.set(id, (cnt.get(id) || 0) + 1); });
  return P.list.map((x, i) => {
    const id = idOf(x), r = { i, id, x, k: '', it: null, html: '', on: false, cur: '' };
    const raw = x.story != null ? x.story : x.st, sv = typeof raw === 'string' ? raw : Array.isArray(raw) && raw.every(v => typeof v === 'string') ? raw.join('\n') : raw == null ? '' : null;
    if (!id) { r.k = 'miss'; return r; }
    if (cnt.get(id) > 1) { r.k = 'dup'; return r; }
    const it = S.by.get(id); if (!it) { r.k = 'miss'; return r; } r.it = it; r.cur = hsh(it.st);
    if (it.del) { r.k = 'del'; return r; }
    if (sv == null) { r.k = 'bad'; return r; }
    if (!sv.trim()) { r.k = 'empty'; return r; }
    if (typeof x.q === 'string' && x.q.trim()) { const a = norm(x.q).slice(0, 200), b = norm(toText(it.q)).slice(0, 200); if (a && b && a !== b && dice(a, b) < 0.6) { r.k = 'qdiff'; return r; } }
    r.html = storyHTML(sv); if (!r.html) { r.k = 'empty'; return r; }
    if (norm(plain(r.html)) === norm(plain(it.st)) || norm(sv) === norm(toText(it.st))) { r.k = 'same'; return r; }   /* 내보낸 글(번호·표 칸·[그림]) 그대로 돌아와도 '변경 없음' — 서식 그대로 둠 */
    const s0 = typeof x.s0 === 'string' ? x.s0.trim() : null;
    if (isEmpty(it.st)) r.k = s0 && s0 !== '0' ? 'cf' : 'new';   /* 내보낼 땐 있던 스토리를 그 뒤 지웠으면 충돌 */
    else r.k = s0 && s0 === r.cur ? 'upd' : 'cf';   /* 지문이 없거나 다르면(내보낸 뒤 고침) 충돌 */
    r.noq = !(typeof x.q === 'string' && x.q.trim());   /* 문제 글이 안 돌아오면 ID만으로는 확인 못 함 — 미리 고르지 않음 */
    r.on = r.k === 'new' && !r.noq; return r;
  });
}
function aiImportDlg() {
  endEdit(true);
  const ov = dlg('ChatGPT 결과 가져오기', `<div class="nm-fld"><span>ChatGPT가 돌려준 파일(.json · .txt)</span><div class="row" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><button type="button" class="nm-btn pri" data-ai="file">파일 고르기</button><span class="nm-sub" data-ai-fn="1"></span></div></div>`
    + `<div class="nm-fld"><span>또는 ChatGPT 답 글 전체를 붙여 넣기</span><textarea data-ai="txt" rows="6" placeholder='{"format":"jbl-numbering", … }' aria-label="ChatGPT 답 붙여 넣기"></textarea></div><div class="nm-warn" data-ai-msg="1" role="alert"></div>`
    + `<div class="nm-sub">바로 바뀌지 않아요 — 다음 화면에서 무엇이 어떻게 바뀌는지 보고 고른 것만 넣어요. 문제·답안·출처·연도는 그대로 두고 넘버링 스토리만 바꿔요.</div>`,
    `<span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">취소</button><button type="button" class="nm-btn pri" data-ai="go">미리 보기</button>`);
  if (!ov) return;
  let fileTxt = null; const msg = m => { ov.querySelector('[data-ai-msg]').textContent = m || ''; };
  if (AIDR) { ov.querySelector('[data-ai=txt]').value = AIDR; AIDR = null; msg('아까 넣은 글을 이어서 열었어요 — [미리 보기]를 누르세요'); }   /* 11-11 F1 */
  const go = async txt => {
    AISRC = txt; let P; try { P = aiParse(txt); } catch (e) { msg('⚠ ' + e.message + ' (기존 넘버링은 그대로예요)'); return; }
    const sid = typeof P.meta.sid === 'string' ? P.meta.sid : '';
    if (sid && sid !== S.sj) { if (!subjects().some(s => s.id === sid)) { msg('⚠ 이 파일의 과목(' + sid + ')이 이 기기 내 넘버링에 없어요'); return; } dlgClose(); await switchSubject(sid); }
    aiPreview(P);
  };
  ov.addEventListener('click', e => {
    const b = e.target.closest('[data-ai]'); if (!b) return;
    if (b.dataset.ai === 'file') { const i = document.createElement('input'); i.type = 'file'; i.accept = '.json,.txt,application/json,text/plain'; i.onchange = async () => { const f = i.files && i.files[0]; if (!f) return; if (f.size > 20e6) { msg('⚠ 파일이 너무 커요(20MB까지)'); return; } try { fileTxt = await f.text(); } catch (_) { msg('⚠ 파일을 읽지 못했어요'); return; } ov.querySelector('[data-ai-fn]').textContent = f.name; go(fileTxt); }; i.click(); }
    else if (b.dataset.ai === 'go') { const t = ov.querySelector('[data-ai=txt]').value.trim() || fileTxt; if (!t) { msg('파일을 고르거나 ChatGPT 답을 붙여 넣어 주세요'); return; } go(t); }
  });
}
function aiPreview(P) {
  const R = aiPlan(P), n = k => R.filter(r => r.k === k).length, skip = R.filter(r => !aiCan(r.k)).length;
  const qline = r => r.it ? plain(qDisp(r.it)).replace(/\s+/g, ' ').trim().slice(0, 140) : (typeof r.x.q === 'string' ? r.x.q.replace(/\s+/g, ' ').slice(0, 140) : '(문제 글 없음)') + (r.id ? ' · id ' + r.id.slice(0, 40) : '');
  const cmp = r => `<div class="nm-cmp" data-cmp="${r.i}"><section><b>지금 스토리</b><div class="nm-c">${disp(r.it.st) || '<span class="nm-ph">없음</span>'}</div></section><section><b>ChatGPT 스토리</b><div class="nm-c">${r.html}</div></section></div>`;
  const row = r => { const [t, c] = AIK[r.k] || [r.k, 'mute'], can = aiCan(r.k); return `<div class="nm-airow" data-ar="${r.i}" data-k="${r.k}"><input type="checkbox" data-ack="1"${r.on ? ' checked' : ''}${can ? '' : ' disabled'} aria-label="적용"><div><div class="q">${esc(qline(r))}</div><div class="m"><span class="nm-aik ${c}">${esc(t)}</span>${r.noq && can ? '<span class="nm-aik warn" title="ChatGPT가 문제 글(q)을 돌려주지 않아 ID만으로 연결했어요 — 비교해 보고 고르세요">문제 글 없음 · 확인 필요</span>' : ''}${r.it ? `<span>${esc(lecOf(lecKeys().has(r.it.lec) ? r.it.lec : '').t)}</span>` : ''}</div></div>${can ? `<button type="button" class="nm-btn" data-acmp="1">${r.k === 'new' ? '보기' : '비교'}</button>` : '<span></span>'}</div>${can && r.k !== 'new' ? cmp(r) : ''}`; };
  const ov = dlg('ChatGPT 결과 — 바뀌는 것 확인', `<div class="nm-xsum">${esc(subjT(S.sj))} · 파일 문제 <b>${R.length}</b> · <span class="nm-aik ok">새 스토리 ${n('new')}</span> <span class="nm-aik warn">바꿈 ${n('upd')}</span> <span class="nm-aik bad">충돌 ${n('cf')}</span> · 적용 안 됨 ${skip}<br><small>새 스토리는 미리 골라 뒀어요. 이미 있는 스토리(바꿈·충돌)는 보호돼요 — 비교해 보고 직접 고른 것만 바뀌어요.</small></div>`
    + `<div class="nm-atabs" role="tablist">${[['all', '전체', R.length], ['new', '새 스토리', n('new')], ['upd', '바꿈', n('upd')], ['cf', '충돌', n('cf')], ['skip', '적용 안 됨', skip]].map(([k, t, c], i) => `<button type="button" data-atab="${k}" class="${i ? '' : 'on'}"${c || !i ? '' : ' disabled'}>${t} <b>${c}</b></button>`).join('')}<button type="button" data-aall="1" class="nm-aall" title="지금 보이는 목록에서 적용할 수 있는 것을 모두 고르기(다시 누르면 해제)">보이는 것 모두 고르기</button></div>`
    + `<div class="nm-ilist" data-alist="1" style="max-height:54vh">${R.map(row).join('')}</div>`,
    `<span data-asum="1" style="font-size:13.5px"></span><span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">취소</button>${n('new') ? `<button type="button" class="nm-btn" data-aapply="new">새 스토리 ${n('new')}개만 적용</button>` : ''}<button type="button" class="nm-btn pri" data-aapply="sel">고른 것 적용</button>`);
  if (!ov) return;
  const sum = () => { const k = R.filter(r => r.on).length, kn = R.filter(r => r.on && r.k === 'new').length; ov.querySelector('[data-asum]').innerHTML = `고른 것 <b>${k}</b>개`; const b = ov.querySelector('[data-aapply=sel]'); b.disabled = !k; b.textContent = `고른 ${k}개 적용`; const bn = ov.querySelector('[data-aapply=new]'); if (bn) { bn.disabled = !kn; bn.textContent = `새 스토리 ${kn}개만 적용`; } };
  sum();
  const list = ov.querySelector('[data-alist]');
  list.addEventListener('change', e => { if (!e.target.matches('[data-ack]')) return; const r = R[+e.target.closest('[data-ar]').dataset.ar]; r.on = e.target.checked; sum(); });
  list.addEventListener('click', e => { const b = e.target.closest('[data-acmp]'); if (!b) return; const row = b.closest('[data-ar]'), r = R[+row.dataset.ar], nx = row.nextElementSibling; if (nx && nx.matches('[data-cmp]')) nx.remove(); else row.insertAdjacentHTML('afterend', cmp(r)); });
  ov.querySelector('.nm-atabs').addEventListener('click', e => { const ab = e.target.closest('[data-aall]'); if (ab) { const vis = $$('[data-ar]', list).filter(row => !row.hidden && aiCan(row.dataset.k)), all = vis.length && vis.every(row => R[+row.dataset.ar].on); vis.forEach(row => { R[+row.dataset.ar].on = !all; row.querySelector('[data-ack]').checked = !all; }); sum(); return; } const b = e.target.closest('[data-atab]'); if (!b || b.disabled) return; const k = b.dataset.atab; $$('[data-atab]', ov).forEach(x => x.classList.toggle('on', x === b)); $$('[data-ar]', list).forEach(row => { const rk = row.dataset.k, v = k === 'all' || (k === 'skip' ? !aiCan(rk) : rk === k); row.hidden = !v; const nx = row.nextElementSibling; if (nx && nx.matches('[data-cmp]')) nx.hidden = !v; }); });
  ov.querySelector('footer').addEventListener('click', e => {
    const b = e.target.closest('[data-aapply]'); if (!b) return;
    const sel = b.dataset.aapply === 'new' ? R.filter(r => r.k === 'new' && r.on) : R.filter(r => r.on && aiCan(r.k)); if (!sel.length) return;
    const risky = sel.filter(r => r.k !== 'new');
    const run = () => {
      const ok = sel.filter(r => hsh(r.it.st) === r.cur && !r.it.del && !storedNewer(r.it)), moved = sel.length - ok.length;   /* 미리 보는 사이 이 창·다른 창에서 바뀐 문제는 건너뜀 */
      const sj0 = S.sj, res = applyStories(ok.map(r => ({ it: r.it, html: r.html })));
      if (res.err) { H.toast('적용하지 못했어요 — 기존 넘버링은 그대로예요: ' + res.err, { level: 'error', id: 'nmai' }); return; }
      dlgClose(); render({ pos: topItem() });
      H.toast(`넘버링 스토리 ${res.n}개를 넣었어요${moved ? ` · 그사이 바뀐 ${moved}개는 건너뜀` : ''}`, { level: 'result', action: res.n ? { label: '되돌리기', fn: () => { if (S.sj !== sj0 || !S.root) { H.toast('과목을 옮겨서 한꺼번에 되돌리지 못해요 — 문제마다 ⋯ \'마지막 수정 전으로\'를 써 주세요'); return; } const back = res.done.map(([it, h, old]) => [S.by.get(it.id), h, old]).filter(([it, h]) => it && it.st === h).map(([it, , old]) => ({ it, html: old })); const r2 = applyStories(back); if (!r2.err) { render({ pos: topItem() }); H.toast('되돌렸어요 — 스토리 ' + r2.n + '개'); } } } : null });
    };
    if (risky.length) ask(`이미 있는 스토리 ${risky.length}개를 ChatGPT 스토리로 바꿔요.${risky.some(r => r.k === 'cf') ? '\n(그중 내보낸 뒤 JBL에서 고친 스토리도 있어요)' : ''}\n바뀌기 전 스토리는 문제 ⋯ 메뉴 '마지막 수정 전으로 되돌리기'로 돌릴 수 있어요.`, { ok: '바꾸기' }).then(y => { if (y) run(); }); else run();
  });
}
function storedNewer(it) {   /* 저장된 기록이 이 화면의 것보다 새것(다른 창에서 고침 · 아직 못 받음) */
  if (H.LSQ && H.LSQ.has(keyI(it.s, it.id))) return false;
  try { const v = sGet(keyI(it.s, it.id)); if (!v) return false; const r = JSON.parse(v); return (+r.u || 0) > (+it.u || 0); } catch (e) { return false; }
}
function applyStories(list) {   /* 넘버링 스토리만 한 번에 — 사본으로 먼저 쓰고, 하나라도 실패하면 이번에 쓴 키를 모두 쓰기 전 값으로 · 저장 실패 대기열은 다 쓴 뒤에만 비움 */
  endEdit(true);
  const t = now(), before = new Map(), done = [];
  try {
    for (const { it, html } of list) {
      const k = keyI(it.s, it.id); if (!before.has(k)) before.set(k, sGet(k));
      const c = Object.assign({}, it, { st: html, prev: { f: 'st', h: it.st, at: t }, u: t });
      sSet(k, JSON.stringify(toRec(c))); done.push([it, html, it.st]);
    }
  } catch (e) {
    let bad = 0; for (const [k, v] of before) { try { sPut(k, v); } catch (_) { bad++; } }
    return { err: (e && (e.name === 'QuotaExceededError' || e.code === 22) ? '이 기기 저장 공간이 부족해요' : String(e && e.message || e)) + (bad ? ` — ${bad}개는 되돌리지 못했어요(새로고침해 확인해 주세요)` : '') };
  }
  lqDrop([...before.keys()]);
  for (const [it, html, old] of done) { it.st = html; it.prev = { f: 'st', h: old, at: t }; it.u = t; it._t = null; }
  if (done.length) { [...new Set(done.map(([it]) => it.s))].forEach(bumpIdx); saveState('ok'); }
  return { n: done.length, done };
}

/* ---------- 인쇄 · PDF(브라우저 인쇄 · A4) — 고른 범위만 따로 짜서 인쇄하고 바로 치움 ---------- */
const PCSS = `@page{size:A4;margin:12mm 12mm 14mm}
@media print{body.nm-printing>*:not(#nm-print){display:none!important}html,body.nm-printing{background:#fff!important}}
@media screen{#nm-print{position:fixed;left:-10000px;top:0;width:186mm;visibility:hidden}}
#nm-print{color:#1A1815;background:#fff;font:10pt/1.5 system-ui,-apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
#nm-print .np-h{display:flex;justify-content:space-between;align-items:baseline;gap:8mm;border-bottom:1.2pt solid #1A1815;padding:0 0 2mm;margin:0 0 2mm;font-size:7.5pt;color:#706C65}#nm-print .np-h b{font-size:12pt;color:#1A1815}
#nm-print h2{font-family:inherit;font-size:11.5pt;font-weight:700;line-height:1.35;color:#1A1815;margin:5mm 0 1mm;padding:0 0 1mm;border-bottom:.8pt solid #1A1815;break-after:avoid;page-break-after:avoid}#nm-print h2 small{font-size:8.5pt;font-weight:400;color:#57534D;margin-left:2mm}
#nm-print h2.np-k{break-before:page;page-break-before:always;margin-top:0}
#nm-print .np-i{padding:2.2mm 0 2.6mm;border-bottom:.4pt solid #B5B1AA;break-inside:avoid;page-break-inside:avoid}
#nm-print .np-q{display:flex;gap:2mm;align-items:baseline;font-weight:700;font-size:10.5pt;break-after:avoid}
#nm-print .np-q .np-n{flex:none;min-width:7mm}#nm-print .np-q .np-t{flex:1;min-width:0;white-space:pre-wrap;overflow-wrap:anywhere}#nm-print .np-q .np-g{flex:none;font-size:8pt;font-weight:500;color:#393734;white-space:nowrap}#nm-print .np-q .np-g b{font-weight:800;color:#1A1815}
#nm-print .np-b{display:grid;grid-template-columns:1fr 1.1fr;border:.6pt solid #89857F;margin:1.4mm 0 0 9mm}
#nm-print .np-b.np-v,#nm-print .np-b.np-1{grid-template-columns:1fr}
#nm-print .np-b section{padding:1.1mm 2.2mm 1.5mm;min-width:0}
#nm-print .np-b.np-2 section+section{border-left:.6pt solid #89857F}#nm-print .np-b.np-v section+section{border-top:.6pt solid #89857F}
#nm-print .np-l{font-size:7.5pt;font-weight:700;color:#706C65;margin:0 0 .5mm}
#nm-print .np-c{white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}#nm-print .np-c>:last-child{margin-bottom:0}
#nm-print p{margin:0}#nm-print table{border-collapse:collapse;margin:1mm 0;font-size:9pt;max-width:100%}#nm-print td,#nm-print th{border:.5pt solid #89857F;padding:.6mm 1.4mm;vertical-align:top}
#nm-print img{max-width:100%;height:auto}#nm-print ul,#nm-print ol{margin:.5mm 0;padding-left:5mm;white-space:normal}#nm-print li,#nm-print table{white-space:normal}#nm-print li:has(>ul:first-child,>ol:first-child){list-style:none}`;   /* 12-19 글머리·표 칸 = 화면 편집기처럼 white-space:normal(옛 pre-wrap — <li> 안 HTML 줄바꿈·띄어쓰기가 인쇄에서만 빈 줄로) · 안쪽 목록만 든 줄은 기호 없음 */
/* 12-13 사용자 '넘버링 안의 내용이 몇줄 안되더라도 프린트할 땐 그 줄보다 훨씬 큰 크기로 … 내용에 맞춰서' — 인쇄 칸 글 다듬기: 앞뒤 빈 문단·줄바꿈·공백 줄 빼고 · 빈 줄은 이어서 한 줄까지(칸 안 글은 pre-wrap이라 HTML 소스 줄바꿈도 빈 줄로 보임) */
const pEmpty = h => { const x = String(h || ''); return !/<(img|table|hr)\b/i.test(x) && !x.replace(/<[^>]+>/g, '').replace(/&nbsp;|&#160;|[\s\u00a0\u200b]/g, ''); };
function pTidy(h) {
  const t = document.createElement('template'); t.innerHTML = String(h || ''); const R = t.content;
  const emp = n => n.nodeType === 3 ? !n.data.replace(/[\s\u00a0\u200b]/g, '') : n.nodeType === 1 && (n.tagName === 'BR' || (/^(P|DIV|SPAN|B|I|U|STRONG|EM)$/.test(n.tagName) && pEmpty(n.innerHTML)));
  const edge = (el) => { while (el.firstChild && emp(el.firstChild)) el.firstChild.remove(); while (el.lastChild && emp(el.lastChild)) el.lastChild.remove();
    for (const c of [el.firstChild, el.lastChild]) if (c && c.nodeType === 1 && /^(P|DIV)$/.test(c.tagName)) edge(c);
    const f = el.firstChild, l = el.lastChild; if (f && f.nodeType === 3) f.data = f.data.replace(/^[\r\n]+/, ''); if (l && l.nodeType === 3) l.data = l.data.replace(/[\s\u00a0]+$/, ''); };
  edge(R);
  let prev = false; for (const c of [...R.childNodes]) { const e = c.nodeType === 1 && /^(P|DIV)$/.test(c.tagName) && emp(c); if (e && prev) c.remove(); prev = e; }   /* 빈 문단 여럿 → 하나 */
  /* 12-16 사용자 '인쇄 형식으로 넘버링 추출할 때 내 기존 넘버링의 줄바꿈이 깨지면서 다 이어지게끔' — 옛 'br+br+br' 고르개는 CSS라 사이의 글을 건너뛰어 '가<br>나<br>다<br>라'의 셋째 br부터 모두 지웠음 → 정말 붙은(사이에 글 없는) 셋째 br부터만 뺌 */
  const pbr = n => { let s = n.previousSibling; while (s && s.nodeType === 3 && !s.data) s = s.previousSibling; return s && s.nodeType === 1 && s.tagName === 'BR' ? s : null; };
  [...R.querySelectorAll('br')].forEach(b => { const a = pbr(b); if (a && pbr(a)) b.remove(); });
  const w = document.createElement('div'); w.appendChild(R); return w.innerHTML.replace(/\n{3,}/g, '\n\n');
}
function printHTML(L, o, lab) {
  const K = lecKeys(), grp = S.cfg.sort === 'lec' || S.cfg.sort === 'own'; let cur = null, n = 0;
  let h = `<header class="np-h"><b>${esc(subjT(S.sj))} 넘버링 - madeby쭘</b><span>총 ${L.length}문제 (기출은 모조리 다 연도표기 함 / 연도 표기 X = 예상문제)</span></header>`;   /* 10-22 사용자 '제목은 과목 이름 넘버링 - madeby쭘 … 오른쪽 위에는 총 문제수 및 (…) 작은 회색 글씨' · 상자 안 '답안'·'넘버링 스토리' 표시 없음 */
  for (const it of L) {
    const lk = K.has(it.lec) ? it.lec : '';
    if (grp && lk !== cur) { const l = lecOf(lk); h += `<h2${o.brk && cur !== null ? ' class="np-k"' : ''}>${esc(l.t)}${l.prof ? `<small>${esc(l.prof)}</small>` : ''}</h2>`; cur = lk; }
    const multi = profYrs(it).filter(g => g[0]).length > 1, tg = multi ? profTagH(it) : [profTagH(it), esc(yrs2(it.yrs))].filter(Boolean).join(' · ');   /* 10-16 해마다 출제 교수가 다르면 '교수 25·24 · 교수 22' */
    const ha = o.what !== 'q' && !pEmpty(it.a), hs = o.what === 'qas' && !pEmpty(it.st);   /* 12-13 사용자 '답안이랑 스토리란이 공백이면 아예 해당칸이 안 보이게' — 빈 칸은 빼고 하나만 남으면 한 칸으로 */
    h += `<article class="np-i"><div class="np-q"><span class="np-n">${++n}.</span><div class="np-t">${pTidy(qDisp(it))}</div>${tg ? `<span class="np-g">${tg}</span>` : ''}</div>`
      + (!ha && !hs ? '' : `<div class="np-b ${!(ha && hs) ? 'np-1' : o.lay === 'stack' ? 'np-v' : 'np-2'}">${ha ? `<section><div class="np-c">${pTidy(disp(it.a))}</div></section>` : ''}${hs ? `<section class="np-s"><div class="np-c">${pTidy(disp(it.st))}</div></section>` : ''}</div>`) + `</article>`;
  }
  return h;
}
const PFS = { s: [0.88, '작게'], m: [1, '보통'], l: [1.15, '크게'], xl: [1.3, '아주 크게'] }, PMG = { n: [6, '좁게 6 mm'], m: [12, '보통 12 mm'], w: [20, '넓게 20 mm'] };   /* 10-18 사용자 'pdf으로 추출할 때 글씨 크기 및 페이지 여백을 조절' — Word 저장에도 같이 */
const pcfg = (v) => { try { if (v) localStorage.setItem(H.NS + 'num.pcfg', JSON.stringify(v)); return JSON.parse(localStorage.getItem(H.NS + 'num.pcfg') || '{}'); } catch (e) { return v || {}; } };
function printRun(L, o, lab) {
  printClean();
  const mg = (PMG[o.mg] || PMG.m)[0], z = (PFS[o.fs] || PFS.m)[0];
  const st = document.createElement('style'); st.id = 'nm-pcss'; st.textContent = PCSS.replace('@page{size:A4;margin:12mm 12mm 14mm}', `@page{size:A4;margin:${mg}mm ${mg}mm ${mg + 2}mm}`) + (z !== 1 ? `#nm-print{zoom:${z}}` : ''); document.head.appendChild(st);
  const d = document.createElement('div'); d.id = 'nm-print'; d.innerHTML = printHTML(L, o, lab); document.body.appendChild(d);
  d.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
  document.body.classList.add('nm-printing');
  addEventListener('afterprint', printClean, { once: true });
  const wait = [...d.querySelectorAll('img')].filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })).concat([lecWait(d, 120)]);   /* S3 강의 그림·그림빵 자리표도 받은 뒤 */
  Promise.race([Promise.all(wait), new Promise(r => setTimeout(r, 2500))]).then(() => requestAnimationFrame(() => { try { window.print(); } catch (e) { printClean(); H.toast('인쇄 창을 열지 못했어요 — 브라우저 메뉴의 인쇄를 써 주세요', { level: 'error' }); } }));
}
function printClean() { document.body.classList.remove('nm-printing'); const a = document.getElementById('nm-print'), b = document.getElementById('nm-pcss'); if (a) a.remove(); if (b) b.remove(); }
/* 10-17 사용자 '넘버링 파트에서 내가 pdf말고도 독스 파일로 추출할 수 있게' — 인쇄와 같은 범위·내용·배치를 Word(.docx)로(외부 라이브러리 없이 · 굵게·색·밑줄·형광·표·그림 유지) */
const DX = {
  esc: s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, ''),
  hex(c) { c = String(c || '').trim().toLowerCase(); if (!c || c === 'transparent' || c === 'inherit' || c === 'initial') return ''; let m = /^#([0-9a-f]{3})$/.exec(c); if (m) return m[1].split('').map(x => x + x).join('').toUpperCase(); m = /^#([0-9a-f]{6})$/.exec(c); if (m) return m[1].toUpperCase(); m = /^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?/.exec(c); if (m) { if (m[4] != null && +m[4] === 0) return ''; return [m[1], m[2], m[3]].map(v => (+v).toString(16).padStart(2, '0')).join('').toUpperCase(); } const N = { red: 'FF0000', blue: '0000FF', green: '008000', yellow: 'FFFF00', black: '000000', white: 'FFFFFF', gray: '808080', grey: '808080', orange: 'FFA500' }; return N[c] || ''; },
  run(t, s) { const p = (s.b ? '<w:b/>' : '') + (s.i ? '<w:i/>' : '') + (s.s ? '<w:strike/>' : '') + (s.c ? `<w:color w:val="${s.c}"/>` : '') + (s.sz ? `<w:sz w:val="${s.sz}"/>` : '') + (s.u ? '<w:u w:val="single"/>' : '') + (s.hl ? `<w:shd w:val="clear" w:color="auto" w:fill="${s.hl}"/>` : '') + (s.va ? `<w:vertAlign w:val="${s.va}"/>` : '');
    return String(t).split('\n').map((x, i) => (i ? '<w:r><w:br/></w:r>' : '') + (x ? `<w:r>${p ? `<w:rPr>${p}</w:rPr>` : ''}<w:t xml:space="preserve">${DX.esc(x)}</w:t></w:r>` : '')).join(''); },
  para: (runs, pp) => `<w:p>${pp ? `<w:pPr>${pp}</w:pPr>` : ''}${runs}</w:p>`
};
function dxConv(root, st0, maxEmu, IMG, nw0) {   /* DOM → w:p·w:tbl 목록(블록) */
  const out = []; let runs = '', hold = null;
  /* 12-19 사용자 '넘버링 문제 프린트할 때 기존의 문제나 해설의 줄바꿈 형식이 깨지는' — Word 저장을 화면 줄과 같게: ① 글머리 줄 안의 문단(<li><p>…)은 기호와 같은 줄(옛: '•'만 한 줄 · 글은 다음 줄) ② 글머리·표 칸 안 줄바꿈 글자는 화면처럼 빈칸(white-space:normal) ③ 문단 끝 줄바꿈 하나는 빈 줄을 만들지 않음(HTML처럼) */
  const BR = '<w:r><w:br/></w:r>';
  const flush = (soft) => { if (soft && runs === hold) return; if (runs) { let r = runs; if (r.endsWith(BR)) r = r.slice(0, -BR.length); out.push(DX.para(r, '<w:spacing w:after="40"/>')); } runs = ''; hold = null; };
  const BLK = /^(P|DIV|H[1-6]|SECTION|ARTICLE|HEADER|BLOCKQUOTE|PRE|FIGURE|FIGCAPTION)$/;
  const walk = (n, s, ind, nw) => {
    if (n.nodeType === 3) { let x = n.data; if (nw) { x = x.replace(/[ \t\r\n]+/g, ' '); if (x === ' ' && (!runs || runs === hold)) return; } if (x) runs += DX.run(x, s); return; }
    if (n.nodeType !== 1) return;
    const t = n.tagName, cs = n.getAttribute('style') || '';
    if (t === 'BR') { runs += '<w:r><w:br/></w:r>'; return; }
    if (t === 'IMG') { const g = IMG.get(n); if (g) { const k = Math.min(1, maxEmu / g.cx); runs += `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${Math.round(g.cx * k)}" cy="${Math.round(g.cy * k)}"/><wp:docPr id="${g.n}" name="그림 ${g.n}"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="${g.n}" name="image${g.n}.jpeg"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rIdI${g.n}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${Math.round(g.cx * k)}" cy="${Math.round(g.cy * k)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`; } else runs += DX.run('[그림]', Object.assign({}, s, { c: '888888' })); return; }
    if (t === 'TABLE') { flush(); out.push(dxTable(n, s, maxEmu, IMG)); return; }
    if (t === 'UL' || t === 'OL') { flush(); let k = 0; for (const li of n.children) { if (li.tagName !== 'LI') continue; k++;
      const f1 = [...li.childNodes].find(c => !(c.nodeType === 3 && !c.data.trim()) && c.nodeType !== 8), nest = f1 && f1.nodeType === 1 && (f1.tagName === 'UL' || f1.tagName === 'OL');   /* 안쪽 목록만 든 줄 = 화면처럼 기호 없음 */
      if (!nest) { runs += DX.run('  '.repeat(ind) + (t === 'OL' ? k + '. ' : '• '), s); hold = runs; }
      for (const c of li.childNodes) { if (c.nodeType === 1 && (c.tagName === 'UL' || c.tagName === 'OL')) { flush(); walk(c, s, ind + 1, true); } else walk(c, s, ind, true); } flush(); } return; }
    if (t === 'STYLE' || t === 'SCRIPT' || t === 'BUTTON') return;
    const s2 = Object.assign({}, s);
    if (t === 'B' || t === 'STRONG' || /^H[1-6]$/.test(t) || /font-weight\s*:\s*(bold|[6-9]00)/i.test(cs)) s2.b = true;
    if (t === 'I' || t === 'EM' || /font-style\s*:\s*italic/i.test(cs)) s2.i = true;
    if (t === 'U' || /text-decoration[^;]*underline/i.test(cs)) s2.u = true;
    if (t === 'S' || t === 'STRIKE' || t === 'DEL' || /text-decoration[^;]*line-through/i.test(cs)) s2.s = true;
    if (t === 'SUP') s2.va = 'superscript'; if (t === 'SUB') s2.va = 'subscript';
    if (t === 'MARK') s2.hl = 'FFF2A8';
    const mc = /(?:^|;)\s*color\s*:\s*([^;]+)/i.exec(cs), fc = t === 'FONT' && n.getAttribute('color'), mb = /background(?:-color)?\s*:\s*([^;]+)/i.exec(cs);
    if (mc || fc) { const h = DX.hex(mc ? mc[1] : fc); if (h) s2.c = h; }
    if (mb) { const h = DX.hex(mb[1].split(/\s+/)[0]); if (h && h !== 'FFFFFF') s2.hl = h; }
    const blk = BLK.test(t); if (blk) flush(true);
    for (const c of n.childNodes) walk(c, s2, ind, nw);
    if (blk) flush();
  };
  for (const c of root.childNodes) walk(c, st0, 0, !!nw0);
  flush(); return out;
}
function dxTable(tb, s, maxEmu, IMG) {   /* HTML 표 → w:tbl(칸 합치기 colspan 유지 · 같은 너비) */
  const rows = [...tb.querySelectorAll(':scope > tr, :scope > thead > tr, :scope > tbody > tr, :scope > tfoot > tr')];
  const nc = Math.max(1, ...rows.map(r => [...r.children].reduce((a, c) => a + (+c.getAttribute('colspan') || 1), 0))), tw = Math.round(maxEmu / 635), cw = Math.floor(tw / nc);
  const body = rows.map(r => '<w:tr>' + [...r.children].map(c => { const sp = +c.getAttribute('colspan') || 1, b = dxConv(c, Object.assign({}, s, c.tagName === 'TH' ? { b: true } : {}), Math.round(maxEmu * sp / nc) - 90000, IMG, true); return `<w:tc><w:tcPr><w:tcW w:w="${cw * sp}" w:type="dxa"/>${sp > 1 ? `<w:gridSpan w:val="${sp}"/>` : ''}</w:tcPr>${b.join('')}${!b.length || /<\/w:tbl>$/.test(b[b.length - 1]) ? '<w:p/>' : ''}</w:tc>`; }).join('') + '</w:tr>').join('');
  const bd = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="888888"/>`).join('');
  return `<w:tbl><w:tblPr><w:tblW w:w="${cw * nc}" w:type="dxa"/><w:tblBorders>${bd}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${Array.from({ length: nc }, () => `<w:gridCol w:w="${cw}"/>`).join('')}</w:tblGrid>${body}</w:tbl>`;
}
async function dxImages(d) {   /* 그림 → JPEG 바이트(Word는 webp를 못 읽음) · 못 그리면 '[그림]' */
  const M = new Map(), files = []; let n = 0;
  for (const im of d.querySelectorAll('img')) {
    try {
      if (!im.complete || !im.naturalWidth) continue;
      const c = document.createElement('canvas'), W = c.width = im.naturalWidth, Hh = c.height = im.naturalHeight, x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, W, Hh); x.drawImage(im, 0, 0);
      const b = await new Promise(r => c.toBlob(r, 'image/jpeg', 0.9)); if (!b) continue;
      n++; files.push({ n, data: new Uint8Array(await b.arrayBuffer()) }); M.set(im, { n, cx: W * 9525, cy: Hh * 9525 });
    } catch (e) { /* 다른 출처 그림 등 — 건너뜀 */ }
  }
  return { M, files };
}
function dxZip(files) {   /* 압축 없는(store) ZIP — [{name, data: Uint8Array}] */
  const T = DX.crcT || (DX.crcT = Array.from({ length: 256 }, (_, k) => { let c = k; for (let j = 0; j < 8; j++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }));
  const crc = a => { let c = 0xFFFFFFFF; for (let i = 0; i < a.length; i++) c = T[(c ^ a[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
  const te = new TextEncoder(), parts = [], cen = []; let off = 0;
  const u16 = v => [v & 255, (v >>> 8) & 255], u32 = v => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255];
  for (const f of files) {
    const nm = te.encode(f.name), d = typeof f.data === 'string' ? te.encode(f.data) : f.data, c = crc(d);
    const h = [0x50, 0x4b, 3, 4, ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(c), ...u32(d.length), ...u32(d.length), ...u16(nm.length), ...u16(0)];
    parts.push(new Uint8Array(h), nm, d);
    cen.push(new Uint8Array([0x50, 0x4b, 1, 2, ...u16(20), ...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(0x21), ...u32(c), ...u32(d.length), ...u32(d.length), ...u16(nm.length), ...u16(0), ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(off)]), nm);
    off += h.length + nm.length + d.length;
  }
  const cl = cen.reduce((a, x) => a + x.length, 0);
  return new Blob([...parts, ...cen, new Uint8Array([0x50, 0x4b, 5, 6, 0, 0, 0, 0, ...u16(files.length), ...u16(files.length), ...u32(cl), ...u32(off), 0, 0])], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
}
async function docxRun(L, o, lab) {
  H.toast('Word 파일을 만드는 중…');
  const d = document.createElement('div'); d.id = 'nm-docx'; d.style.cssText = 'position:fixed;left:-10000px;top:0;width:700px;visibility:hidden'; d.innerHTML = printHTML(L, o, lab); document.body.appendChild(d);
  try {
    d.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
    const wait = [...d.querySelectorAll('img')].filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })).concat([lecWait(d, 150)]);
    await Promise.race([Promise.all(wait), new Promise(r => setTimeout(r, 4000))]);
    await new Promise(r => setTimeout(r, 60));
    const { M, files } = await dxImages(d), FULL = 6120000, HALF = 2650000, B = [];
    const hd = d.querySelector('.np-h');
    if (hd) { B.push(DX.para(DX.run(hd.querySelector('b').textContent, { b: true, sz: 28 }), '<w:spacing w:after="40"/>')); B.push(DX.para(DX.run(hd.querySelector('span').textContent, { c: '888888', sz: 15 }), '<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="1" w:color="111111"/></w:pBdr><w:spacing w:after="120"/><w:jc w:val="right"/>')); }
    for (const el of d.children) {
      if (el.tagName === 'H2') { const sm = el.querySelector('small'), tt = (el.firstChild && el.firstChild.nodeType === 3 ? el.firstChild.data : el.textContent.replace(sm ? sm.textContent : '', '')).trim(); B.push(DX.para(DX.run(tt, { b: true, sz: 24 }) + (sm ? DX.run('  ' + sm.textContent, { c: '555555', sz: 18 }) : ''), '<w:keepNext/>' + (el.classList.contains('np-k') ? '<w:pageBreakBefore/>' : '') + '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="111111"/></w:pBdr><w:spacing w:before="240" w:after="80"/>')); continue; }
      if (!el.classList.contains('np-i')) continue;
      const q = el.querySelector('.np-q'), num = q.querySelector('.np-n').textContent, tg = q.querySelector('.np-g');
      const qb = dxConv(q.querySelector('.np-t'), { b: true }, FULL - 360000, M);
      const lead = DX.run(num + ' ', { b: true }), tail = tg ? DX.run('   ', {}) + [...tg.childNodes].map(c => DX.run(c.textContent, { c: '444444', sz: 16, b: c.nodeType === 1 && c.tagName === 'B' })).join('') : '';
      if (!qb.length || !qb[0].startsWith('<w:p>')) qb.unshift(DX.para('', ''));
      qb[0] = qb[0].replace(/^<w:p>(<w:pPr>.*?<\/w:pPr>)?/, (m, pp) => '<w:p>' + (pp || '') + lead);
      const li = qb.map((x, i) => x.startsWith('<w:p>') ? i : -1).filter(i => i >= 0).pop(); if (tail && li != null) qb[li] = qb[li].replace(/<\/w:p>$/, tail + '</w:p>');
      B.push(...qb.map(x => x.replace('<w:pPr><w:spacing w:after="40"/></w:pPr>', '<w:pPr><w:keepNext/><w:spacing w:before="160" w:after="40"/></w:pPr>')));
      const bx = el.querySelector('.np-b');
      if (bx) {
        const secs = [...bx.querySelectorAll(':scope > section')], side = bx.classList.contains('np-2') && secs.length === 2, cw = side ? [4400, 4900] : [9300];
        const cell = (sec, w, emu) => { const lb = sec.querySelector('.np-l'), c = sec.querySelector('.np-c'), b = dxConv(c, {}, emu, M); return `<w:tc><w:tcPr><w:tcW w:w="${w}" w:type="dxa"/></w:tcPr>${lb ? DX.para(DX.run(lb.textContent, { b: true, c: '666666', sz: 15 }), '<w:spacing w:after="20"/>') : ''}${b.join('')}${!b.length || /<\/w:tbl>$/.test(b[b.length - 1]) ? '<w:p/>' : ''}</w:tc>`; };
        const rows = side ? `<w:tr>${cell(secs[0], cw[0], HALF)}${cell(secs[1], cw[1], HALF)}</w:tr>` : secs.map(sc => `<w:tr>${cell(sc, cw[0], FULL - 400000)}</w:tr>`).join('');
        const bd = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="999999"/>`).join('');
        B.push(`<w:tbl><w:tblPr><w:tblW w:w="${cw.reduce((a, b) => a + b, 0)}" w:type="dxa"/><w:tblInd w:w="300" w:type="dxa"/><w:tblBorders>${bd}</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>${cw.map(w => `<w:gridCol w:w="${w}"/>`).join('')}</w:tblGrid>${rows}</w:tbl>`, DX.para('', '<w:spacing w:after="60"/>'));
      }
    }
    const TW = Math.round((PMG[o.mg] || PMG.m)[0] * 56.7), SZ = Math.round(20 * (PFS[o.fs] || PFS.m)[0]);
    const NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"';
    const doc = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document ${NS}><w:body>${B.join('')}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="${TW}" w:right="${TW}" w:bottom="${TW}" w:left="${TW}" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>`;
    const sty = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Malgun Gothic" w:hAnsi="Malgun Gothic" w:eastAsia="Malgun Gothic" w:cs="Malgun Gothic"/><w:sz w:val="${SZ}"/><w:szCs w:val="${SZ}"/><w:lang w:val="ko-KR" w:eastAsia="ko-KR"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style></w:styles>`;
    const rel = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdS" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>${files.map(f => `<Relationship Id="rIdI${f.n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image${f.n}.jpeg"/>`).join('')}</Relationships>`;
    const Z = [{ name: '[Content_Types].xml', data: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="jpeg" ContentType="image/jpeg"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>' },
      { name: '_rels/.rels', data: '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>' },
      { name: 'word/document.xml', data: doc }, { name: 'word/styles.xml', data: sty }, { name: 'word/_rels/document.xml.rels', data: rel }, ...files.map(f => ({ name: `word/media/image${f.n}.jpeg`, data: f.data }))];
    const nm = `${subjT(S.sj)} 넘버링 ${H.day ? H.day() : (d => d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2))(new Date())}.docx`   /* 11-11 F2 파일 이름 날짜 = 허브 day()(이 기기 날짜 · 백업 파일 이름과 같은 잣대 — 옛: UTC 날짜라 한국 00~09시엔 어제 날짜) */.replace(/[\\/:*?"<>|]/g, '_');
    saveFile(nm, dxZip(Z), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document');
    H.toast(`Word 파일 저장 — ${L.length}문제${files.length ? ` · 그림 ${files.length}` : ''}`);
  } catch (e) { H.toast('Word 파일을 만들지 못했어요 — ' + (e && e.message || e), { level: 'error' }); }
  finally { d.remove(); }
}
/* 12-13 사용자 '프린트하기 전에 메뉴탭에 토글 버튼이 있어서 토글 할 시, 사진 속 설정 기준으로 a4 … 어디서 페이지가 끊기는지 가시적으로 … (설정은 조정할 수 있게끔)'
   — 사이드바 '인쇄 쪽 나눔 보기'(누를 때마다 켜고 끔) · 인쇄와 같은 HTML(printHTML)·같은 CSS(PCSS)를 A4 쪽마다 흰 종이로 나눠 보여 줌 · 나누는 법 = 인쇄 규칙 그대로(문제 하나는 쪽 안에서 안 쪼갬 · 강의 제목은 다음 문제와 붙음 · '강의마다 새 쪽') · 설정은 인쇄 창과 같은 저장(num.pcfg) */
function pvCss() { if (document.getElementById('nm-pvcss')) return; const st = document.createElement('style'); st.id = 'nm-pvcss';
  st.textContent = PCSS.split('\n').filter(l => !/^@(page|media)/.test(l)).join('\n').replace(/#nm-print/g, '.nm-pvdoc')
    + '.nm-pvdoc{display:flow-root}.nm-pvm{position:fixed;left:-10000px;top:0;visibility:hidden}'
    + '#nm-pv{position:fixed;left:var(--nmsw,0px);right:0;bottom:0;top:var(--toph,52px);z-index:60;display:flex;flex-direction:column;background:#D9D6D1}#nm-pv .nm-pvt{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;padding:8px 12px;background:var(--card,#fff);border-bottom:1px solid var(--line,#ddd)}#nm-pv .nm-pvt b{font-size:14px;margin-right:4px}#nm-pv .nm-pvt select{font:inherit;font-size:13px;min-height:30px;padding:2px 6px;border:1px solid var(--line,#ccc);border-radius:7px;background:var(--card,#fff);color:inherit;max-width:46vw}#nm-pv .nm-pvt label{display:inline-flex;align-items:center;gap:4px;font-size:13px}#nm-pv .nm-pvt .nm-pvi{font-size:12.5px;color:#57534D}#nm-pv .nm-pvb{flex:1;overflow:auto;padding:16px 12px 40px}#nm-pv .nm-pvs{display:flex;flex-direction:column;align-items:center;gap:14px;transform-origin:top center}'
    + '#nm-pv .nm-pvp{position:relative;flex:none;box-sizing:border-box;background:#fff;box-shadow:0 2px 10px rgba(0,0,0,.22);overflow:hidden}#nm-pv .nm-pvp::after{content:"";position:absolute;inset:var(--pvm);outline:1px dashed rgba(60,110,200,.45);pointer-events:none}#nm-pv .nm-pvn{position:absolute;right:8px;bottom:4px;font:600 11px/1 system-ui,sans-serif;color:#2F6FC9;background:#EEF4FF;border-radius:6px;padding:3px 6px}#nm-pv .nm-pvx{outline:2px solid #D9534F;outline-offset:1mm}#nm-pv .nm-pvmsg{text-align:center;color:#57534D;padding:30px}@media (max-width:860px){#nm-pv{left:0}}#numv .nm-si[data-act=pview].on{background:rgba(0,0,0,.06);font-weight:700}';   /* 사이드바는 덮지 않음(토글 단추를 다시 누를 수 있게) · 폰은 서랍 사이드바라 꽉 차게(닫기 단추) */
  document.head.appendChild(st); }
function pvToggle(on) {
  const ex = document.getElementById('nm-pv'); on = on == null ? !ex : on;
  const b = S.root && S.root.querySelector('[data-act=pview]'); if (b) { b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.classList.toggle('on', on); }
  if (!on) { if (ex) ex.remove(); return; }
  if (ex) return; endEdit(true); pvCss(); const pc = pcfg(), nS = [...S.sel].filter(id => S.by.has(id)).length;
  const O = (k, arr, v) => `<select data-pv="${k}">${arr.map(([x, t]) => `<option value="${x}"${String(v) === String(x) ? ' selected' : ''}>${t}</option>`).join('')}</select>`;
  const d = document.createElement('div'); d.id = 'nm-pv';
  d.innerHTML = `<div class="nm-pvt"><b>인쇄 쪽 나눔 보기</b>${O('sc', [['all', '과목 전체'], ['flt', '지금 보이는 문제'], ...(nS ? [['sel', '고른 문제']] : [])], 'all')}${O('what', [['qas', '문제 + 답안 + 스토리'], ['qa', '문제 + 답안'], ['q', '문제만']], pc.what || 'qas')}${O('lay', [['side', '나란히(답안 | 스토리)'], ['stack', '위아래']], pc.lay || 'side')}${O('fs', Object.entries(PFS).map(([k, v]) => [k, '글씨 ' + v[1] + (v[0] !== 1 ? ` (${Math.round(v[0] * 100)}%)` : '')]), pc.fs || 'm')}${O('mg', Object.entries(PMG).map(([k, v]) => [k, '여백 ' + v[1]]), pc.mg || 'm')}${O('st', STF, pc.st || '')}<label><input type="checkbox" data-pv="brk"${pc.brk ? ' checked' : ''}>강의마다 새 쪽</label><span class="nm-pvi" data-pvi="1"></span><span style="flex:1"></span><button type="button" class="nm-btn pri sm" data-pvgo="1">인쇄 / PDF</button><button type="button" class="nm-btn sm" data-pvx="1">닫기</button></div><div class="nm-pvb"><div class="nm-pvs"></div></div>`;
  (document.getElementById('numv') || S.root).appendChild(d);
  d.addEventListener('change', () => pvDraw());
  d.querySelector('[data-pvx]').addEventListener('click', () => pvToggle(false));
  d.querySelector('[data-pvgo]').addEventListener('click', () => { const g = pvOpts(d), L = scopeList(g.sc, '', g.st); if (!L.length) return; pvToggle(false); printRun(L, g, scopeLab(g.sc, '')); });
  addEventListener('resize', pvFit); pvDraw();
}
function pvOpts(d) { const v = k => { const e = d.querySelector('[data-pv=' + k + ']'); return e ? (e.type === 'checkbox' ? e.checked : e.value) : ''; }; return { sc: v('sc'), what: v('what'), lay: v('lay'), fs: v('fs'), mg: v('mg'), st: v('st'), brk: v('brk') }; }
function pvFit() { const d = document.getElementById('nm-pv'); if (!d) return; const b = d.querySelector('.nm-pvb'), s = d.querySelector('.nm-pvs'), k = Math.min(1, (b.clientWidth - 24) / (210 * 96 / 25.4)); s.style.zoom = k < 1 ? k.toFixed(3) : ''; }
let PVN = 0;
async function pvDraw() {
  const d = document.getElementById('nm-pv'); if (!d) return; const tok = ++PVN, o = pvOpts(d);
  pcfg(Object.assign(pcfg(), { what: o.what, lay: o.lay, fs: o.fs, mg: o.mg, st: o.st, brk: o.brk }));
  d.querySelector('[data-pv=lay]').disabled = o.what !== 'qas';
  const L = scopeList(o.sc, '', o.st), out = d.querySelector('.nm-pvs'), inf = d.querySelector('[data-pvi]');
  if (!L.length) { out.innerHTML = '<div class="nm-pvmsg">보여 줄 문제가 없어요 — 범위·제작 상태를 바꿔 보세요.</div>'; inf.textContent = ''; return; }
  out.innerHTML = '<div class="nm-pvmsg">쪽을 나누는 중…</div>';
  const mm = 96 / 25.4, mg = (PMG[o.mg] || PMG.m)[0], z = (PFS[o.fs] || PFS.m)[0], cw = 210 - 2 * mg, PH = (297 - mg - (mg + 2)) * mm / z;
  const ms = document.createElement('div'); ms.className = 'nm-pvdoc nm-pvm'; ms.style.width = (cw / z) + 'mm'; ms.innerHTML = printHTML(L, o, ''); document.body.appendChild(ms);
  ms.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
  await Promise.race([Promise.all([...ms.querySelectorAll('img')].filter(i => !i.complete).map(i => new Promise(r => { i.onload = i.onerror = r; })).concat([lecWait(ms, 120)])), new Promise(r => setTimeout(r, 2500))]);
  if (tok !== PVN || !document.getElementById('nm-pv')) { ms.remove(); return; }
  const E = [...ms.children], top = E.map(e => e.offsetTop), H2 = ms.scrollHeight, hh = E.map((e, i) => (i + 1 < E.length ? top[i + 1] : H2) - top[i]);
  const pages = [[]]; let used = 0, tall = 0;
  E.forEach((e, i) => {
    const pg = pages[pages.length - 1];
    if (e.tagName === 'H2' && e.classList.contains('np-k') && pg.length) { pages.push([]); used = 0; }
    const need = e.tagName === 'H2' && i + 1 < E.length ? hh[i] + Math.min(hh[i + 1], PH) : hh[i];
    if (used + need > PH && pages[pages.length - 1].length) { pages.push([]); used = 0; }
    pages[pages.length - 1].push(e); used += hh[i]; if (hh[i] > PH) { e.classList.add('nm-pvx'); e.title = '이 문제는 한 쪽보다 길어요 — 인쇄하면 다음 쪽으로 이어져요'; tall++; }
  });
  const N = pages.length; out.innerHTML = '';
  pages.forEach((P, i) => {
    const pg = document.createElement('div'); pg.className = 'nm-pvp'; pg.style.cssText = `width:210mm;height:297mm;padding:${mg}mm ${mg}mm ${mg + 2}mm;--pvm:${mg}mm ${mg}mm ${mg + 2}mm`;
    const doc = document.createElement('div'); doc.className = 'nm-pvdoc'; doc.style.width = (cw / z) + 'mm'; if (z !== 1) doc.style.zoom = z;
    P.forEach(e => doc.appendChild(e)); const fc = doc.firstElementChild; if (fc && fc.tagName === 'H2') fc.style.marginTop = '0';
    pg.appendChild(doc); const n = document.createElement('span'); n.className = 'nm-pvn'; n.textContent = (i + 1) + ' / ' + N + '쪽'; pg.appendChild(n); out.appendChild(pg);
  });
  ms.remove(); pvFit();
  inf.textContent = `문제 ${L.length}개 · A4 ${N}쪽` + (tall ? ` · 한 쪽보다 긴 문제 ${tall}(빨간 테두리)` : '') + ' · 파란 점선 = 인쇄 여백 안쪽';
}
/* 12-13 사용자 'jb 내용에서 불러와진 이미지들이 복사할 땐 공백으로 복사되는 오류' — 넘버링 화면에서 그림이 든 곳을 복사하면: 그림마다 지금 보이는 그림을 그대로 담은 글(data: PNG/JPEG)로 바꿔 넣고(아직 안 받은 그림·자리표 그림·상대 주소 그림이 빈칸으로 붙던 것) · 그림만 고른 복사는 그림 파일(PNG)도 함께 */
function numCopy(e) {
  const sl = getSelection(); if (!sl || sl.isCollapsed || !sl.rangeCount || !e.clipboardData) return; const rg = sl.getRangeAt(0); if (!S.root || !S.root.contains(rg.commonAncestorContainer)) return;
  const live = [...S.root.querySelectorAll('img')].filter(i => sl.containsNode(i, true)); if (!live.length) return;
  const frag = rg.cloneContents(), cl = [...frag.querySelectorAll('img')]; if (!cl.length) return;
  const toData = im => { try { if (!im.complete || !im.naturalWidth) return ''; const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight; c.getContext('2d').drawImage(im, 0, 0); return c.toDataURL(/jpe?g/i.test(im.currentSrc || im.src) ? 'image/jpeg' : 'image/png', .92); } catch (_) { return ''; } };
  cl.forEach((c, i) => {
    const lv = live[i]; let src = lv ? (lv.currentSrc || lv.getAttribute('src') || '') : (c.getAttribute('src') || '');
    if (!src) { const jf = c.getAttribute('data-jbfig'), li = c.getAttribute('data-lecimg'); src = jf ? jbFig(jf) : li ? (LECC.get(li + '#' + (c.getAttribute('data-gbm') || '')) || '') : ''; }
    if (src && !/^data:/.test(src)) { const v = lv ? toData(lv) : ''; src = v || (() => { try { return new URL(src, location.href).href; } catch (_) { return src; } })(); }
    if (src) c.setAttribute('src', src); else c.remove();
    c.removeAttribute('loading'); c.removeAttribute('decoding');
  });
  const w = document.createElement('div'); w.appendChild(frag); const html = w.innerHTML, text = sl.toString();
  e.preventDefault(); e.clipboardData.setData('text/html', html); e.clipboardData.setData('text/plain', text);
  const one = cl.length === 1 && !text.replace(/\s/g, '') && cl[0].getAttribute('src');
  if (one && navigator.clipboard && window.ClipboardItem) fetch(one).then(r => r.blob()).then(b => createImageBitmap(b)).then(bm => { const c = document.createElement('canvas'); c.width = bm.width; c.height = bm.height; c.getContext('2d').drawImage(bm, 0, 0); return new Promise(r => c.toBlob(r, 'image/png')); })
    .then(png => png && navigator.clipboard.write([new ClipboardItem({ 'image/png': png, 'text/html': new Blob([html], { type: 'text/html' }) })])).catch(() => {});
}
function printDlg(pre) {
  endEdit(true);
  const dflt = pre || (S.sel.size ? 'sel' : (S.visN != null && S.visN < counts().n ? 'flt' : 'all'));
  const ov = dlg('인쇄 · PDF · Word 저장', `${scopeHTML(dflt, 'psc')}`
    + `<div class="nm-g2"><label class="nm-fld"><span>넣을 내용</span><select data-po="what"><option value="qas">문제 + 답안 + 스토리</option><option value="qa">문제 + 답안</option><option value="q">문제만</option></select></label><label class="nm-fld"><span>답안 · 스토리 배치</span><select data-po="lay"><option value="side">나란히(왼쪽 답안 | 오른쪽 스토리)</option><option value="stack">위아래</option></select></label></div>`
    + `<div class="nm-g2"><label class="nm-fld"><span>글씨 크기</span><select data-po="fs">${Object.entries(PFS).map(([k, v]) => `<option value="${k}"${(pcfg().fs || 'm') === k ? ' selected' : ''}>${v[1]}${v[0] !== 1 ? ` (${Math.round(v[0] * 100)}%)` : ''}</option>`).join('')}</select></label><label class="nm-fld"><span>페이지 여백</span><select data-po="mg">${Object.entries(PMG).map(([k, v]) => `<option value="${k}"${(pcfg().mg || 'm') === k ? ' selected' : ''}>${v[1]}</option>`).join('')}</select></label></div>`
    + `<div class="nm-g2"><label class="nm-fld"><span>제작 상태</span><select data-po="st">${STF.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select></label><label class="nm-chk" style="align-self:end;min-height:34px"><input type="checkbox" data-po="brk">강의마다 새 쪽에서 시작</label></div>`
    + `<div class="nm-xsum" data-psum="1"></div><div class="nm-sub">A4에 맞춰 인쇄해요(메뉴·단추는 빠져요). PDF는 인쇄 창의 '대상'에서 'PDF로 저장'을 고르세요. [Word 저장]은 같은 내용을 .docx 파일로 받아요(Word·한글·Pages·구글 문서에서 열고 고치기 — 굵게·색·표·그림 유지). 문제 순서는 지금 정렬 그대로예요.</div>`,
    `<span style="flex:1"></span><button type="button" class="nm-btn" data-x="1">취소</button><button type="button" class="nm-btn" data-po="docx" title="같은 범위·내용을 Word(.docx) 파일로 저장">Word(.docx) 저장</button><button type="button" class="nm-btn pri" data-po="go">인쇄 / PDF 저장</button>`);
  if (!ov) return;
  { const pc = pcfg(); for (const k of ['what', 'lay', 'st']) { const e = ov.querySelector('[data-po=' + k + ']'); if (pc[k] != null && e && [...e.options].some(x => x.value === pc[k])) e.value = pc[k]; } if (pc.brk != null) ov.querySelector('[data-po=brk]').checked = !!pc.brk; }   /* 12-13 쪽 나눔 보기와 같은 설정 */
  const get = () => { const { sc, lec } = scopeOf(ov, 'psc'); return { sc, lec, L: scopeList(sc, lec, ov.querySelector('[data-po=st]').value), o: { what: ov.querySelector('[data-po=what]').value, lay: ov.querySelector('[data-po=lay]').value, brk: ov.querySelector('[data-po=brk]').checked, fs: ov.querySelector('[data-po=fs]').value, mg: ov.querySelector('[data-po=mg]').value } }; };
  const draw = () => { const g = get(); ov.querySelector('[data-psum]').innerHTML = g.L.length ? `인쇄할 문제 <b>${g.L.length}</b>개` : '<span class="nm-warn">인쇄할 문제가 없어요 — 범위·제작 상태를 바꿔 보세요.</span>'; ov.querySelector('[data-po=lay]').disabled = g.o.what !== 'qas'; ov.querySelector('[data-po=go]').disabled = !g.L.length; ov.querySelector('[data-po=docx]').disabled = !g.L.length; };
  scopeWire(ov, 'psc', draw); draw();
  ov.querySelector('[data-po=go]').addEventListener('click', () => { const g = get(); if (!g.L.length) return; pcfg(Object.assign(pcfg(), { fs: g.o.fs, mg: g.o.mg, what: g.o.what, lay: g.o.lay, brk: g.o.brk, st: ov.querySelector('[data-po=st]').value })); dlgClose(); printRun(g.L, g.o, scopeLab(g.sc, g.lec)); });
  ov.querySelector('[data-po=docx]').addEventListener('click', () => { const g = get(); if (!g.L.length) return; pcfg(Object.assign(pcfg(), { fs: g.o.fs, mg: g.o.mg, what: g.o.what, lay: g.o.lay, brk: g.o.brk, st: ov.querySelector('[data-po=st]').value })); dlgClose(); docxRun(g.L, g.o, scopeLab(g.sc, g.lec)); });
}

/* ---------- 여러 개 선택 ---------- */
function batch(k, btn) {
  const L = [...S.sel].map(id => S.by.get(id)).filter(Boolean);
  if (k === 'all') { $$('.nm-it:not([hidden])', S.root).forEach(a => S.sel.add(a.dataset.id)); $$('.nm-it:not([hidden]) [data-ck]', S.root).forEach(c => c.checked = true); applyFilter(); return; }
  if (k === 'none') { S.sel.clear(); $$('[data-ck]', S.root).forEach(c => c.checked = false); applyFilter(); return; }
  if (!L.length) return;
  if (k === 'done' || k === 'undone') { L.forEach(it => { it.done = k === 'done'; touch(it); put(it); }); render({ pos: topItem() }); return; }
  if (k === 'del') { ask(L.length + '개 문제를 목록에서 뺄까요?\n(원본은 그대로 · 맨 아래 \'목록에서 뺀 문제\'에서 다시 넣을 수 있어요)', { ok: '빼기' }).then(y => { if (!y) return; L.forEach(it => { it.del = true; touch(it); put(it); }); S.sel.clear(); render({ pos: topItem() }); }); return; }
  if (k === 'move') { lecPick(btn, l => { L.forEach(it => { it.lec = l; touch(it); put(it); }); render({ pos: topItem() }); H.toast(L.length + '개를 옮겼어요'); }); return; }
  if (k === 'merge') {
    const tgt = L.slice().sort((a, b) => a.o - b.o)[0], rest = L.filter(x => x !== tgt);
    const withSt = L.filter(x => !isEmpty(x.st)); if (withSt.length > 1) { ask('스토리가 있는 문제가 ' + withSt.length + '개라 합칠 수 없어요 — 한 문제에는 스토리 하나만 둬요.\n하나만 남기고 다시 해 주세요.', { only: true, ok: '알겠어요' }); return; }
    ask(`${L.length}개를 첫 문제(${plain(tgt.q).slice(0, 40)}…) 하나로 합칠까요?\n출처·연도·태그를 모으고, 나머지는 목록에서 빼요(원본은 그대로).`, { ok: '합치기' }).then(y => { if (!y) return;
    rest.forEach(x => { x.src.forEach(s => { if (!tgt.src.some(z => z.t === s.t && z.id === s.id && z.lab === s.lab)) tgt.src.push(s); }); tgt.yrs = [...new Set(tgt.yrs.concat(x.yrs))].sort((a, b) => b - a); tgt.tags = [...new Set((tgt.tags || []).concat(x.tags || []))]; if (isEmpty(tgt.st) && !isEmpty(x.st)) tgt.st = x.st; x.del = true; touch(x); put(x); });
    touch(tgt); put(tgt); ovPut(S.sj, rest.map(x => [tgt.id, x.id, { k: 'same', m: 1 }])); S.sel.clear(); render({ flash: tgt.id }); }); return;   /* 12-10 합친 쌍은 기억(겹침으로 다시 묻지 않음) */
  }
}

/* ---------- 넘버링 복습(10-11 · 피드백기록 넘버링 6) ----------
   원본(문제·정답·스토리) = 내 넘버링과 같은 S.items·같은 저장(num.i.*) — 어느 쪽에서 고쳐도 같은 글 · 고칠 때도 같은 편집기(startEdit — 같은 도구 막대·서식·자동 저장)
   복습 기록은 원본과 따로(원본 키를 건드리지 않음):
     num.r.<과목>.<id> = {id, m 최근 평가(0 모름·1 애매함·2 암기 완료), d 최근 복습 때, h [{t,m,s}] 평가 이력(최근 30 · s = 회차), w [{t,s,x}] 지난 회차에 쓴 내 답안(최근 10), u}
     num.rs.<과목> = 진행 중인 회차 {sid, t0, sc 범위, ids 이 회차 문제, rnd 섞은 순서(없으면 null), cur·i 카드 자리, mk {id: 평가}, ov {a:{id:1 보임·0 가림}, s:{…}} 문제마다 가리기, retry}
     내 답안 = 낙서장(10-25c 사용자 '내 답안은 매순간순간마다 자동저장될 필요 없고 그냥 아예 날라가도 돼! 그냥 진짜 낙서장') — 화면 메모리(RV.drm)에만 · 저장·동기화·회차 기록(w) 없음
       (옛 판이 남긴 num.rd.<과목>은 처음 열 때 한 번 읽어 메모리로 옮기고 지움 · 옛 w(지난 회차 답안)는 이력 창에 그대로 보임)
     num.rl.<과목> = 끝낸 회차 기록 [{sid, t0, t1, sc, n, c:[모름,애매함,암기], w 쓴 답안 수, retry}] · 보기 설정 num.rcfg(내 넘버링 num.cfg와 따로) · 스크롤 위치 num.rpos.<과목> */
const MKN = ['모름', '애매함', '암기 완료'];
const RSC = { all: '전체', new: '미복습', weak: '취약(모름·애매함)', m0: '모름', m1: '애매함', m2: '암기 완료' };
const DIRS = { qs: ['q', 'st', 'a', '문제 → 스토리'], sa: ['st', 'a', 'q', '스토리 → 정답'], qa: ['q', 'a', 'st', '문제 → 정답'] };
const FN = { q: '문제', a: '정답', st: '넘버링 스토리' };
const RV = { rr: new Map(), sj: '', ses: null, dr: null, drm: {}, drT: 0, drDirty: false, face: 0, third: false, sum: false, idset: new Set(), rndM: null, hint: new Set(), hist: new Set(), deck: null, tx: null, swiped: false };
function rcfgLoad() {
  const c = H.LS.get('num.rcfg', null) || {}, w3 = Array.isArray(c.w3) && c.w3.length === 2 && c.w3.every(x => +x >= 12) && c.w3[0] + c.w3[1] <= 88 ? c.w3.map(Number) : [34, 33];
  return { sj: c.sj || '', mode: c.mode === 'all' ? 'all' : 'grp', sort: SORTN[c.sort] ? c.sort : 'lec', f: Object.assign({ lec: '', type: '', st: '', src: '', yr: '', pr: '' }, c.f || {}, { type: tyCfg((c.f || {}).type) }), hide: Object.assign({ a: false, st: false }, c.hide || {}), side: c.side === 'c' ? 'c' : '', ljc: !!c.ljc, view: c.view === 'card' ? 'card' : 'scroll', dir: DIRS[c.dir] ? c.dir : 'qs', write: !!c.write, w2: +c.w2 >= 15 && +c.w2 <= 85 ? +c.w2 : 45, w3, sc: RSC[c.sc] ? c.sc : 'all', rord: !!c.rord, cw: c.cw !== false, wc: +c.wc >= 30 && +c.wc <= 80 ? +c.wc : 56 };   /* cw 카드 복습 내 답안 칸 · wc 카드 칸 너비(%) */
}
const hst = () => S.app === 'rev' ? { num: 1, rev: 1, sj: S.sj } : { num: 1, sj: S.sj };
const hpath = sj => (S.app === 'rev' ? '#/_numr/' : '#/_num/') + sj;
const posKey = sj => (S.app === 'rev' ? 'num.rpos.' : 'num.pos.') + sj;
function appTitle() { document.title = (S.app === 'rev' ? '넘버링 복습' : '내 넘버링') + ' — JBL 허브'; if (H.ui) { try { H.ui(); } catch (e) {} } }
function appSet(a, o) {   /* 내 넘버링 ⇄ 넘버링 복습 — 같은 과목·같은 원본(다시 읽지 않음) · 보기 설정·검색·위치는 화면마다 */
  o = o || {}; a = a === 'rev' ? 'rev' : 'make';
  if (a === S.app) { if (o.flash) flash(o.flash); return; }
  endEdit(true); formEnd(); menuClose(); palClose(); dlgClose(); if (S.app === 'rev') { drSave(); sesSave(); } try { posSave(); } catch (e) {}
  const side = S.cfg.side, ljc = S.cfg.ljc; S[S.app === 'rev' ? 'qr' : 'qm'] = S.q;
  S.app = a; cfg(); S.cfg.side = side; S.cfg.ljc = ljc; S.cfg.sj = S.sj; cfgSave(); S.q = S[a === 'rev' ? 'qr' : 'qm'] || '';
  S.fp = false; S.vo = false; S.sel.clear(); S.selMode = false; S.shuf = null; S.posOK = false; S.curLec = null; if (S.drawer) drawer(false);
  if (a === 'rev') revEnter();
  H.histSet(hst(), hpath(S.sj), true); appTitle();
  render({ pos: o.flash ? null : H.LS.get(posKey(S.sj), null), flash: o.flash, y: o.flash ? null : 0 });
}
function revEnter() { if (RV.sj !== S.sj) rLoad(S.sj); sesLoad(); if (!RV.ses) sesNew({ sc: S.cfg.sc }); else if (RV.ses.sc === 'all' && !RV.ses.retry) { const have = new Set(RV.ses.ids), add = scopeIds('all').filter(id => !have.has(id)); if (add.length) { RV.ses.ids = RV.ses.ids.concat(add); sesSave(); } } }   /* 10-22d 감사 3-6 — '전체' 회차는 나중에 넣은 문제도 이어서(빈 과목에서 먼저 열면 0문제로 굳던 것) */
/* 기록 */
function rLoad(sj) {
  const P = 'num.r.' + sj + '.', M = new Map(), fix = new Set();
  for (const k of sKeys(P)) { try { const r = JSON.parse(sGet(k)); if (r && r.id) { if (rNorm(r)) fix.add(r.id); M.set(r.id, r); } } catch (e) {} }
  if (H.LSQ) for (const [k, v] of H.LSQ) if (k.indexOf(P) === 0) { try { const r = JSON.parse(v); if (r && r.id) { if (rNorm(r)) fix.add(r.id); else fix.delete(r.id); M.set(r.id, r); } } catch (e) {} }
  RV.rr = M; RV.sj = sj; if (fix.size) rFix(sj, Array.from(fix));
}
/* 11-11 C2 평가 이력 h = 회차(s)마다 한 칸 — 가장 최근 t가 이김(같은 t면 지움 표시) · 평가를 지우면 줄을 빼지 않고 지움 표시 {t, s, x:1}로 바꿈(줄을 빼면 다른 기기에 남은 옛 평가가 합쳐질 때 되살아났음)
   · 읽는 쪽은 x를 건너뜀(hLive) · 옛 판 기기는 x 줄을 '—'(평가 없음)으로 읽음(m이 없어 최근 평가·지난 평가에 안 걸림) · 허브 mergeData의 num.r 가지와 같은 규칙
   · 처음 한 번 중복 정리(rFix): 옛 판이 남긴 '같은 회차 두 줄'은 읽을 때 한 줄로 보고, 자동 백업을 남긴 뒤에만 저장소에도 고쳐 씀 */
function hNorm(h) { const m = new Map(); (Array.isArray(h) ? h : []).forEach(e => { if (!e || typeof e !== 'object' || !e.t) return; const k = e.s ? 's' + e.s : 't' + e.t, o = m.get(k); if (!o || e.t > o.t || (e.t === o.t && e.x && !o.x)) m.set(k, e); }); return Array.from(m.values()).sort((p, q) => p.t - q.t); }
const hLive = r => r && Array.isArray(r.h) ? r.h.filter(e => e && !e.x) : [];
function rLast(r) { const p = hLive(r).pop(); if (p) { r.m = p.m; r.d = p.t; } else { delete r.m; delete r.d; } }
function rNorm(r) { if (!r || !Array.isArray(r.h)) return false; const h = hNorm(r.h), ch = h.length !== r.h.length; r.h = h; if (ch || h.some(e => e.x)) rLast(r); return ch; }
function rFix(sj, ids) { try { const p = H.autoBak && H.autoBak('넘버링 복습 평가 중복 정리 전'); if (p && p.then) p.then(ok => { if (!ok || RV.sj !== sj) return; ids.forEach(id => { const r = RV.rr.get(id); if (r) rawPut('num.r.' + sj + '.' + id, r); }); }); } catch (e) {} }
const rOf = id => RV.rr.get(id) || null;
function rFresh(id) { try { const v = sGet('num.r.' + S.sj + '.' + id); if (v != null) { const r = JSON.parse(v); if (r && r.id) { rNorm(r); RV.rr.set(r.id, r); return r; } } } catch (e) {} return rOf(id); }   /* 10-24 기기 동기화 — 쓰기 직전엔 저장소에서 다시(다른 기기에서 받은 이력을 화면 메모리의 옛 판이 덮지 않게) */
const lastM = id => { const r = RV.rr.get(id); return r && (r.m === 0 || r.m === 1 || r.m === 2) ? r.m : -1; };
function rPut(r) {
  r.u = now(); RV.rr.set(r.id, r); const ok = rawPut('num.r.' + S.sj + '.' + r.id, r);
  saveState(ok ? 'ok' : 'bad', ok ? '' : '이 기기 저장 공간이 부족해요 — 백업 파일을 받아 두세요'); if (!ok) H.toast('복습 기록을 저장할 공간이 부족해요 — 백업 파일을 받아 두세요', { level: 'error', id: 'nmquota' });
  return ok;
}
function prevMark(id) { const r = rOf(id), sid = RV.ses && RV.ses.sid; if (!r || !Array.isArray(r.h)) return null; for (let i = r.h.length - 1; i >= 0; i--) if (r.h[i].s !== sid && !r.h[i].x && r.h[i].m >= 0) return r.h[i]; return null; }
function markSet(id, m) {   /* 이 회차 평가 — 다시 누르면 고침(이력의 이 회차 칸을 바꿈) · 같은 것을 또 누르면 지움 */
  const s = RV.ses; if (!s) return; const r = rFresh(id) || { id, h: [], w: [] }; r.h = hNorm(r.h);
  const li = r.h.findIndex(e => e.s === s.sid), off = s.mk[id] === m, e = off ? { t: now(), s: s.sid, x: 1 } : { t: now(), m, s: s.sid };   /* 11-11 C2 지움 = 지움 표시(줄을 빼지 않음) */
  if (li >= 0) r.h[li] = e; else r.h.push(e); if (off) delete s.mk[id]; else s.mk[id] = m;
  r.h.sort((p, q) => p.t - q.t); if (r.h.length > 30) r.h = r.h.slice(-30); rLast(r);
  rPut(r); sesSave();
}
/* 회차 */
const sesK = () => 'num.rs.' + S.sj, drK = () => 'num.rd.' + S.sj;
function sesLoad() {
  const s = H.LS.get(sesK(), null);
  RV.ses = s && s.sid && Array.isArray(s.ids) ? Object.assign({ mk: {}, i: 0, cur: null, rnd: null }, s) : null;
  if (RV.ses) { RV.ses.ov = Object.assign({ a: {}, s: {} }, RV.ses.ov || {}); RV.ses.mk = RV.ses.mk || {}; if (RV.ses.rnd && !Array.isArray(RV.ses.rnd)) RV.ses.rnd = null; }
  const m = RV.drm[S.sj], d = H.LS.get(drK(), null); if (d) rawDel(drK());   /* 내 답안 = 메모리만(옛 저장분은 한 번 옮기고 지움) */
  RV.dr = RV.ses ? (m && m.sid === RV.ses.sid ? m : d && d.sid === RV.ses.sid && d.a && typeof d.a === 'object' ? { sid: d.sid, a: d.a } : { sid: RV.ses.sid, a: {} }) : null; RV.drDirty = false; if (RV.dr) RV.drm[S.sj] = RV.dr; else delete RV.drm[S.sj];
  RV.hint = new Set(); RV.hist = new Set(); RV.face = 0; RV.third = false; RV.sum = false; sesIdx();
}
function sesIdx() { RV.idset = new Set(RV.ses ? RV.ses.ids : []); RV.rndM = null; RV.deck = null; }
function sesSave() { if (RV.ses && S.sj) { RV.ses.u = now(); H.LS.set(sesK(), RV.ses); } }
function drSave() { clearTimeout(RV.drT); RV.drT = 0; RV.drDirty = false; }   /* 10-25c 내 답안은 낙서장 — 저장하지 않음(부르는 곳은 그대로 두려고 남김) */
function drInput(ta) { if (!RV.dr || !RV.ses) return; const id = ta.dataset.w, v = ta.value; if (v) RV.dr.a[id] = v; else delete RV.dr.a[id]; grow(ta); }
function grow(ta) { if (ta.classList.contains('big')) return; ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight + 2, 1200) + 'px'; }
function shufIds(ids) { const a = ids.slice(), u = new Uint32Array(a.length); try { crypto.getRandomValues(u); } catch (e) { for (let i = 0; i < u.length; i++) u[i] = Math.random() * 4294967296 >>> 0; } for (let i = a.length - 1; i > 0; i--) { const j = u[i] % (i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const scopeHas = (sc, m) => sc === 'new' ? m < 0 : sc === 'weak' ? m === 0 || m === 1 : sc === 'm0' ? m === 0 : sc === 'm1' ? m === 1 : sc === 'm2' ? m === 2 : true;
function scopeIds(sc) { return ordered().filter(it => scopeHas(sc, lastM(it.id))).map(it => it.id); }
const inSes = it => { const s = RV.ses; return !s || RV.idset.has(it.id) || (s.sc === 'all' && (it.c || 0) > s.t0); };   /* 범위 '전체'면 회차 중에 새로 만든 문제도 */
const scLab = s => s ? (s.retry ? '재복습' : RSC[s.sc] || '전체') : '';
function sesBusy() { const s = RV.ses; return !!s && (Object.keys(s.mk).length > 0 || !!(RV.dr && Object.values(RV.dr.a).some(x => String(x || '').trim()))); }
function sesNew(o) {
  o = o || {}; sesArchive();
  const sc = o.sc || S.cfg.sc || 'all', ids = o.ids || scopeIds(sc);
  RV.ses = { sid: 's' + now().toString(36) + Math.random().toString(36).slice(2, 5), t0: now(), sc, ids, rnd: o.rand ? shufIds(ids) : null, i: 0, cur: null, mk: {}, ov: { a: {}, s: {} }, retry: !!o.retry, from: o.from || '' };
  RV.dr = RV.drm[S.sj] = { sid: RV.ses.sid, a: {} }; RV.drDirty = false; sesSave();
  RV.hint = new Set(); RV.hist = new Set(); RV.face = 0; RV.third = false; RV.sum = false; sesIdx();
}
function sesArchive() {   /* 끝난 회차: 회차 기록 한 줄 — 평가는 이미 문제마다 저장됨 · 내 답안(낙서장)은 버림(10-25c) */
  const s = RV.ses; if (!s) return; drSave();
  const A = (RV.dr && RV.dr.sid === s.sid && RV.dr.a) || {}, wn = Object.keys(A).filter(id => String(A[id] || '').trim());
  const mk = Object.values(s.mk || {});
  if (mk.length || wn.length) { const L = H.LS.get('num.rl.' + S.sj, []) || []; L.push({ sid: s.sid, t0: s.t0, t1: now(), sc: s.sc, n: s.ids.length, c: [0, 1, 2].map(m => mk.filter(v => v === m).length), w: wn.length, retry: s.retry ? 1 : 0 }); H.LS.set('num.rl.' + S.sj, L.slice(-200)); }
  rawDel(drK()); rawDel(sesK()); RV.ses = null; RV.dr = null; delete RV.drm[S.sj];
}
function sesStat() { const s = RV.ses, ids = s ? s.ids.filter(id => { const it = S.by.get(id); return it && !it.del; }) : [], c = [0, 0, 0]; let n = 0; for (const id of ids) { const m = s.mk[id]; if (m === 0 || m === 1 || m === 2) { c[m]++; n++; } } return { ids, c, n, weak: ids.filter(id => s.mk[id] === 0 || s.mk[id] === 1) }; }
function rCounts() { const c = [0, 0, 0], live = S.items.filter(it => !it.del); let nw = 0; for (const it of live) { const m = lastM(it.id); if (m < 0) nw++; else c[m]++; } return { n: live.length, c, nw }; }
/* 가리기 — 전체(설정) + 문제마다 따로(이 회차 동안 유지 · 전체 단추를 누르면 그 칸은 다시 전체를 따름) */
function hidOf(f, id) { const o = RV.ses && RV.ses.ov[f]; return o && Object.prototype.hasOwnProperty.call(o, id) ? !o[id] : !!S.cfg.hide[f === 'a' ? 'a' : 'st']; }
const artOf = id => S.root && $(`.nm-it[data-id="${CSS.escape(id)}"]`, S.root);
function hidSet(f, id, hide) { if (!RV.ses) return; RV.ses.ov[f][id] = hide ? 0 : 1; sesSave(); const a = artOf(id); if (a) a.classList.toggle(f === 'a' ? 'hA' : 'hS', hide); }
function hideAll(f) {
  const k = f === 'a' ? 'a' : 'st', on = !S.cfg.hide[k]; S.cfg.hide[k] = on; cfgSave(); if (RV.ses) { RV.ses.ov[f] = {}; sesSave(); }
  $$('.nm-it', S.root).forEach(a => a.classList.toggle(f === 'a' ? 'hA' : 'hS', on));
  $$(`[data-rhide="${k}"]`, S.root).forEach(b => { b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
}
/* 화면 — 스크롤 복습 */
const mksHTML = (id, m) => `<span class="nm-mks" role="group" aria-label="암기 평가">${[0, 1, 2].map(k => `<button type="button" data-mk="${k}" class="m${k}${m === k ? ' on' : ''}" aria-pressed="${m === k}" title="${MKN[k]}${S.cfg.view === 'card' ? ' (' + (k + 1) + ')' : ''}${m === k ? ' — 한 번 더 누르면 평가 지움' : ''}">${MKN[k]}</button>`).join('')}</span>`;
const wRows = t => Math.min(14, Math.max(3, String(t || '').split('\n').length + 1));
const dtS = t => { const d = new Date(t); return (d.getMonth() + 1) + '/' + d.getDate(); };
const dtTxt = t => new Date(t).toLocaleString('ko-KR', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' });
const pmHTML = pm => pm ? `<span class="nm-pm m${pm.m}" title="지난 회차 평가 ${esc(dtTxt(pm.t))}">지난 ${MKN[pm.m]} · ${esc(dtS(pm.t))}</span>` : '<span class="nm-pm">처음 복습</span>';
function revItemHTML(it, no, hid) {
  const s = RV.ses, m = s.mk[it.id], W = S.cfg.write, r = rOf(it.id), hn = hLive(r).length, dr = (RV.dr && RV.dr.a[it.id]) || '';
  const rz = '<i class="nm-rz" data-rz="1" title="끌어서 칸 너비 조절 · 두 번 누르면 처음대로"></i>' + (W ? '<i class="nm-rz r2" data-rz="2" title="끌어서 칸 너비 조절 · 두 번 누르면 처음대로"></i>' : '');
  return `<article class="nm-it${hidOf('a', it.id) ? ' hA' : ''}${hidOf('s', it.id) ? ' hS' : ''}${m != null ? ' mk' + m : ''}" data-id="${esc(it.id)}"${hid ? ' hidden' : ''}><header class="nm-h"><span class="nm-no">${no}.</span>`
    + `<div class="nm-q"><div class="nm-c" data-f="q">${qView(it) || '<span class="nm-ph">문제 없음</span>'}</div><button type="button" class="nm-edb" data-act="edit" data-f="q" title="문제 수정 — 내 넘버링과 같은 원본(바로 양쪽에 반영)">수정</button></div>`
    + `<span class="nm-tags">${bmTag(it)}${prTag(it)}${jbBtn(it)}${lcBtn(it)}</span></header>`
    + `<div class="nm-body"><section class="nm-col nm-a"><div class="nm-lab">정답<button type="button" class="nm-eye" data-eye="a" aria-label="이 문제 정답 가리기·보기"></button><button type="button" class="nm-edb" data-act="edit" data-f="a" title="정답 수정 — 내 넘버링과 같은 편집기·자동 저장(양쪽에 바로)">수정</button></div><div class="nm-c" data-f="a">${disp(it.a) || '<span class="nm-ph">정답 없음</span>'}</div></section>`
    + `<section class="nm-col nm-s"><div class="nm-lab">넘버링 스토리<button type="button" class="nm-eye" data-eye="s" aria-label="이 문제 스토리 가리기·보기"></button><button type="button" class="nm-edb" data-act="edit" data-f="st" title="스토리 수정 — 내 넘버링과 같은 편집기·자동 저장(양쪽에 바로)">수정</button></div><div class="nm-c" data-f="st">${disp(it.st) || '<span class="nm-ph">스토리 없음</span>'}</div></section>`
    + (W ? `<section class="nm-col nm-w"><div class="nm-lab">내 답안<small>낙서장 · 저장 안 함</small></div><textarea class="nm-wt" data-w="${esc(it.id)}" rows="${wRows(dr)}" placeholder="기억나는 대로 써 보세요(서식 없이 글만)" spellcheck="false" aria-label="내 답안">${esc(dr)}</textarea></section>` : '')
    + rz + `</div><footer class="nm-rf">${mksHTML(it.id, m)}${pmHTML(prevMark(it.id))}<span class="nm-sp"></span><button type="button" class="nm-lnk" data-ract="hist" aria-expanded="false">이력${hn ? ' ' + hn : ''}</button><button type="button" class="nm-lnk" data-ract="src" title="내 넘버링 화면의 이 문제로">내 넘버링에서 보기</button></footer></article>`;
}
function histHTML(id) {
  const r = rOf(id), s = RV.ses, Hh = hLive(r).reverse(), Wl = (r && Array.isArray(r.w) ? r.w : []).slice().reverse();
  const lock = !!s && s.mk[id] == null && !RV.hint.has(id);   /* 이번 회차에 평가하기 전에는 지난 답안을 가림(힌트가 되지 않게) */
  const hh = Hh.length ? `<ul>${Hh.slice(0, 12).map(e => `<li><b class="m${e.m}">${MKN[e.m] || '—'}</b> · ${esc(dtTxt(e.t))}${s && e.s === s.sid ? ' <small>(이번 회차)</small>' : ''}</li>`).join('')}</ul>` : '<p class="nm-sub">아직 평가가 없어요</p>';
  const ww = !Wl.length ? '' : lock ? `<p class="nm-sub">지난 회차에 쓴 답안 ${Wl.length}개 — 이번 회차에서 평가하면 보여요(힌트가 되지 않게). <button type="button" class="nm-lnk" data-ract="hint">지금 보기</button></p>` : Wl.map(w => `<div class="nm-pw"><b>${esc(dtTxt(w.t))}</b><div>${esc(w.x)}</div></div>`).join('');
  return `<div class="nm-hist" data-hist="1"><div><b class="k">평가 이력</b>${hh}</div>${ww ? `<div><b class="k">지난 회차에 쓴 내 답안</b>${ww}</div>` : ''}</div>`;   /* 10-25c 내 답안은 낙서장 — 옛 판에서 남은 답안만 보임 */
}
function revEmptyHTML() {
  if (!S.items.some(it => !it.del)) return `<div class="nm-empty">아직 이 과목에 넘버링 문제가 없어요.<div class="row"><button type="button" class="nm-btn pri" data-app="make">내 넘버링에서 문제 넣기</button></div></div>`;
  return `<div class="nm-empty">이 회차 범위(${esc(scLab(RV.ses))})에 문제가 없어요.<div class="row">${Object.keys(RSC).map(k => `<button type="button" class="nm-btn${k === 'all' ? ' pri' : ''}" data-rsc="${k}">${esc(RSC[k])}</button>`).join('')}</div><small>복습 범위를 고르면 그 범위로 새 회차를 시작해요.</small></div>`;
}
function wApply() {
  const V = document.getElementById('numv'); if (!V) return;
  if (S.app !== 'rev') { V.style.removeProperty('--wa'); V.style.removeProperty('--ws'); return; }
  if (S.cfg.write) { V.style.setProperty('--wa', S.cfg.w3[0] + '%'); V.style.setProperty('--ws', S.cfg.w3[1] + '%'); } else { V.style.setProperty('--wa', S.cfg.w2 + '%'); V.style.removeProperty('--ws'); }
  V.style.setProperty('--wc', S.cfg.wc + '%');
}
function rzStart(e, h) {   /* 열 경계 끌기 — 모든 문제가 같은 너비(#numv의 --wa·--ws) · 놓으면 기억(num.rcfg) */
  const body = h.closest('.nm-body'); if (!body) return; e.preventDefault();
  const r = body.getBoundingClientRect(), V = document.getElementById('numv'), k = h.dataset.rz, w3 = S.cfg.write; let raf = 0, last = null;
  h.classList.add('drag'); V.classList.add('rzing'); try { h.setPointerCapture(e.pointerId); } catch (_) {}
  const rd = x => Math.round(x * 10) / 10;
  const apply = () => { raf = 0; if (last == null) return; let p = (last - r.left) / r.width * 100;
    if (!w3) { S.cfg.w2 = rd(Math.max(18, Math.min(82, p))); } else { const [a, s] = S.cfg.w3; if (k === '1') { p = Math.max(14, Math.min(a + s - 14, p)); S.cfg.w3 = [rd(p), rd(a + s - p)]; } else { p = Math.max(a + 14, Math.min(86, p)); S.cfg.w3 = [a, rd(p - a)]; } }
    wApply(); };
  const mv = ev => { last = ev.clientX; if (!raf) raf = requestAnimationFrame(apply); };
  const up = () => { h.classList.remove('drag'); V.classList.remove('rzing'); h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); if (raf) { cancelAnimationFrame(raf); apply(); } cfgSave(); };
  h.addEventListener('pointermove', mv); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
}
function rzReset() { if (S.cfg.write) S.cfg.w3 = [34, 33]; else S.cfg.w2 = 45; cfgSave(); wApply(); }
function crzStart(e, h) {   /* 카드 | 내 답안 경계 끌기 — 카드 칸 30~80% · 놓으면 기억 */
  const box = h.closest('.nm-cardv'); if (!box) return; e.preventDefault();
  const r = box.getBoundingClientRect(), V = document.getElementById('numv'); let raf = 0, last = null;
  h.classList.add('drag'); V.classList.add('rzing'); try { h.setPointerCapture(e.pointerId); } catch (_) {}
  const apply = () => { raf = 0; if (last == null) return; S.cfg.wc = Math.round(Math.max(30, Math.min(80, (last - r.left) / r.width * 100)) * 10) / 10; wApply(); };
  const mv = ev => { last = ev.clientX; if (!raf) raf = requestAnimationFrame(apply); };
  const up = () => { h.classList.remove('drag'); V.classList.remove('rzing'); h.removeEventListener('pointermove', mv); h.removeEventListener('pointerup', up); h.removeEventListener('pointercancel', up); if (raf) { cancelAnimationFrame(raf); apply(); } cfgSave(); };
  h.addEventListener('pointermove', mv); h.addEventListener('pointerup', up); h.addEventListener('pointercancel', up);
}
function cwSync() { $$('[data-rcw]', S.root).forEach(b => { b.classList.toggle('on', !!S.cfg.cw); b.setAttribute('aria-pressed', String(!!S.cfg.cw)); }); }
function revBarHTML() {
  const C = S.cfg, nf = fCount(), sub = subjects().find(s => s.id === S.sj), l = S.curLec != null ? lecOf(S.curLec) : null, card = C.view === 'card', rnd = !!(RV.ses && RV.ses.rnd);
  const tg = (attr, on, t, ti) => `<button type="button" ${attr} class="${on ? 'on' : ''}" aria-pressed="${!!on}" title="${esc(ti)}">${t}</button>`;
  return `<div class="nm-stick"><div class="nm-bar">`
    + `<span class="nm-ctx"><button type="button" data-act="sjm" title="과목 바꾸기"><b>${esc(sub ? sub.t : S.sj)}</b></button><button type="button" data-act="ctx" title="강의 바로 가기"><span>${l ? '› ' + esc(l.d || l.t) : '› 강의'}</span></button></span>`
    + `<span class="nm-seg nm-rvw" role="group" aria-label="복습 방식">${tg('data-rview="scroll"', !card, '스크롤', '스크롤 복습 — Word처럼 이어서 · 가리기 · 내 답안 쓰기')}${tg('data-rview="card"', card, '카드', '카드 복습 — 한 장씩 뒤집고 평가(Space·←→·1 2 3)')}</span>`
    + `<label class="nm-sch">${ICO.search}<input type="search" data-cf="q" placeholder="문제·정답·스토리 검색" value="${esc(S.q)}" aria-label="복습 검색"></label>`
    + `<button type="button" class="nm-tbtn${S.fp ? ' on' : ''}" data-act="flt" aria-expanded="${!!S.fp}" aria-haspopup="true" title="복습 범위(전체·미복습·취약…) · 강의·유형·출처·연도 · 정렬">${ICO.filter}<span>범위·필터</span>${nf ? `<b class="n">${nf}</b>` : ''}</button>`
    + `<div class="nm-vopt${S.vo ? ' open' : ''}">`
    + (card ? `<span class="nm-seg" role="group" aria-label="카드 방향 — 앞 → 뒤">${Object.keys(DIRS).map(d => tg(`data-rdir="${d}"`, C.dir === d, DIRS[d][3], '카드 앞 → 뒤: ' + DIRS[d][3] + ' · 남은 하나(' + FN[DIRS[d][2]] + ')는 따로 보기')).join('')}</span><button type="button" class="nm-sel${C.cw ? ' on' : ''}" data-rcw="1" aria-pressed="${!!C.cw}" title="오른쪽 내 답안 칸 켜기·끄기 — 끄면 카드가 넓게 (W) · 경계를 끌어 너비 조절">✍ 내 답안 쓰기</button>`
      : (rnd ? '' : `<span class="nm-seg" role="group" aria-label="보기">${tg('data-mode="grp"', C.mode === 'grp', '강의별', '강의마다 머리를 두고 보기')}${tg('data-mode="all"', C.mode === 'all', '전체 목록', '강의 머리 없이 한 줄로 이어 보기')}</span>`)
        + `<span class="nm-seg" role="group" aria-label="모두 가리기 — 문제마다 눌러서 따로 보기·가리기">${tg('data-rhide="a"', C.hide.a, '정답 가리기', '정답을 모두 가리기·보기 — 문제마다 눌러서 따로')}${tg('data-rhide="st"', C.hide.st, '스토리 가리기', '스토리를 모두 가리기·보기 — 문제마다 눌러서 따로')}</span>`
        + `<button type="button" class="nm-sel${C.write ? ' on' : ''}" data-rwrite="1" aria-pressed="${!!C.write}" title="정답 | 스토리 | 내 답안 3칸으로 — 칸 경계를 끌어 너비 조절(기억)">✍ 내 답안 쓰기</button>`)
    + `<span class="nm-seg nm-shf" role="group" aria-label="무작위 순서">${tg('data-ract="shuf"', rnd, ICO.shuf + (rnd ? '다시 섞기' : '섞기'), rnd ? '한 번 더 무작위로' : '이 회차 순서를 무작위로(저장된 순서는 그대로)')}${rnd ? '<button type="button" data-ract="unshuf" title="원래 순서로">원래대로</button>' : ''}</span>`
    + `</div><button type="button" class="nm-tbtn nm-vbtn" data-act="vopt" aria-expanded="${!!S.vo}" aria-haspopup="true" title="보기 — ${card ? '카드 방향·섞기' : '강의별/전체 · 가리기 · 내 답안 쓰기 · 섞기'}">${ICO.view}<span>보기</span></button>`
    + `<span class="nm-save ${esc(S.saveSt || '')}" aria-live="polite">${saveTxt()}</span></div>` + fpanHTML() + `</div><div class="nm-info" data-cnt="1"></div><div class="nm-syncban" data-syncban="1" hidden></div>`;
}
function rscHTML() {
  const n = {}; Object.keys(RSC).forEach(k => { n[k] = 0; }); for (const it of S.items) if (!it.del) { const m = lastM(it.id); for (const k in RSC) if (scopeHas(k, m)) n[k]++; }
  const cur = RV.ses ? (RV.ses.retry ? 'retry' : RV.ses.sc) : S.cfg.sc;
  return Object.keys(RSC).map(k => `<button type="button" data-rsc="${k}" class="${cur === k ? 'on' : ''}" aria-pressed="${cur === k}" title="${cur === k ? '지금 회차 범위 — 다시 누르면 같은 범위로 새 회차' : '이 범위로 새 회차'}">${RSC[k]} <b>${n[k]}</b></button>`).join('') + (cur === 'retry' ? `<button type="button" class="on" disabled>재복습 <b>${RV.ses.ids.length}</b></button>` : '');
}
function revInfoHTML(vis) {
  const s = RV.ses, f = S.cfg.f, st = sesStat(), ch = [];
  const chip = (x, t) => `<button type="button" class="nm-fchip" data-fx="${x}" title="이 조건 풀기"><span>${esc(t)}</span><i aria-hidden="true">✕</i></button>`;
  if (S.q) ch.push(chip('q', '검색: ' + S.q)); if (f.lec) ch.push(chip('lec', '강의: ' + (f.lec === '__none' ? '강의 미분류' : (lecOf(f.lec).d || lecOf(f.lec).t)))); if (f.type) ch.push(chip('type', '유형: ' + (f.type === 'ess' ? '서술형·넘버링형' : TYPES[f.type] || f.type))); if (f.src) ch.push(chip('src', '출처: ' + (KIND[f.src] || f.src))); if (f.yr) ch.push(chip('yr', f.yr === 'none' ? '연도 없음' : f.yr + '년 출제'));
  if (s && s.rnd) ch.push(`<button type="button" class="nm-fchip" data-ract="unshuf" title="원래 순서로"><span>순서: 무작위</span><i aria-hidden="true">✕</i></button>`);
  return `<span><b>${esc(scLab(s))}</b> 회차 · ${ch.length ? `보이는 문제 <b>${vis}</b> / ${st.ids.length}` : `<b>${st.ids.length}</b>문제`} · 평가 <b>${st.n}</b>${st.n ? ` <span class="nm-mkc"><i class="m0">모름 ${st.c[0]}</i> <i class="m1">애매함 ${st.c[1]}</i> <i class="m2">암기 ${st.c[2]}</i></span>` : ''}</span>${ch.join('')}${ch.length > 1 ? '<button type="button" class="nm-clr" data-act="fclr">모두 해제</button>' : ''}<span class="nm-sp"></span><button type="button" class="nm-btn sm" data-ract="end" title="이 회차 정리 — 모름·애매함만 다시 · 새 회차">회차 끝내기</button>`;
}
function revFootHTML() { const k = rCounts(), p = k.n ? Math.round(k.c[2] / k.n * 100) : 0; return `암기 완료 <b>${k.c[2]}</b> / ${k.n}${k.n ? ` · ${p}%` : ''}<div class="nm-pg" aria-hidden="true"><i style="width:${p}%"></i></div>애매함 ${k.c[1]} · 모름 ${k.c[0]} · 미복습 ${k.nw}`; }
function revRender(o) {
  o = o || {}; const tok = ++S.tok, Rt = S.root; if (!Rt) return; endEdit(true);
  if (!RV.ses) sesNew({ sc: S.cfg.sc });
  RV.deck = null; const V = frame(), main = $('.nm-main', V); wApply();
  if (S.cfg.view === 'card') { main.innerHTML = revBarHTML() + '<div class="nm-cardv" data-cardv="1"></div>'; sideRender(); cardPaint(); S.posOK = false; topBtn(); if (o.y != null) window.scrollTo(0, 0); return; }
  const L = ordered(), K = lecKeys(), grp = S.cfg.mode === 'grp' && !RV.ses.rnd, chunks = []; let cur = '', curLec = null, n = 0;
  const fl = () => { if (cur) { chunks.push(cur); cur = ''; } };
  for (const it of L) { if (!inSes(it)) continue; if (grp) { const lk = K.has(it.lec) ? it.lec : ''; if (lk !== curLec) { curLec = lk; const l = lecOf(lk); cur += `<h2 class="nm-lec" data-lec="${esc(lk)}">${esc(l.d || l.t)}<small>${esc([l.lab].filter(Boolean).join(' · '))}</small></h2>`; } } cur += revItemHTML(it, 0, !visible(it)); n++; if (n % 30 === 0) fl(); }
  fl();
  main.innerHTML = `${revBarHTML()}<div class="nm-doc" data-doc="1">${chunks[0] || ''}${n ? '' : revEmptyHTML()}</div>`;
  sideRender();
  const doc = $('[data-doc]', Rt), rest = chunks.slice(1);
  const done = () => { if (tok !== S.tok) return; applyFilter(); const back = o.pos ? restorePos(o.pos) : false; if (back) pinPos(o.pos); else if (o.y != null) window.scrollTo(0, o.y); if (o.flash) flash(o.flash); S.posOK = true; spy(); topBtn(); };
  applyFilter(true);
  if (!rest.length) { done(); return; }
  let i = 0; const step = () => { if (tok !== S.tok || !doc.isConnected) return; doc.insertAdjacentHTML('beforeend', rest[i++]); lecFill(doc); if (i < rest.length) setTimeout(step, 0); else done(); };
  setTimeout(step, 0);
}
/* 화면 — 카드 복습 */
function deckIds() { if (!RV.deck) RV.deck = ordered().filter(visible).map(it => it.id); return RV.deck; }
function faceHTML(it, f) { const h = f === 'q' ? qDisp(it) : disp(it[f]); return h || `<span class="nm-ph">${FN[f]} 없음 — 수정을 눌러 쓰기</span>`; }
function cardPaint() {
  if (S.ed) endEdit(true);
  const box = S.root && $('[data-cardv]', S.root); if (!box || !RV.ses) return;
  const D = deckIds(), s = RV.ses;
  if (RV.sum) { box.innerHTML = sumHTML(false); box.dataset.id = ''; refreshCounts(D.length); sideRender(); return; }
  if (!D.length) { box.innerHTML = s.ids.length || !S.items.some(it => !it.del) ? `<div class="nm-empty">${S.items.some(it => !it.del) ? '이 조건에 맞는 카드가 없어요 — 위의 조건(✕)을 풀거나 검색어를 바꿔 보세요.' : '아직 이 과목에 넘버링 문제가 없어요.'}</div>` : revEmptyHTML(); box.dataset.id = ''; refreshCounts(0); return; }
  let i = D.indexOf(s.cur); if (i < 0) i = Math.max(0, Math.min(s.i || 0, D.length - 1)); s.i = i; s.cur = D[i];
  const it = S.by.get(D[i]), [ff, fb, f3] = DIRS[S.cfg.dir], f = RV.face ? fb : ff, m = s.mk[it.id], pf = profOf(it), l = lecOf(it.lec), dr = (RV.dr && RV.dr.a[it.id]) || '', r = rOf(it.id), hn = hLive(r).length, last = i === D.length - 1;
  const ctx = RV.face && ff === 'q' ? `<div class="nm-cq" title="앞면(문제)">${esc(plain(qDisp(it)).replace(/\s+/g, ' ').trim().slice(0, 160))}</div>` : '';
  box.innerHTML = `<div class="nm-cl"><div class="nm-cpos"><b>${i + 1}</b><span>/ ${D.length}</span><span class="lt">${esc(l.k ? l.t : '강의 미분류')}</span>${pf ? `<span class="nm-tag pf">${profTagH(it)}</span>` : ''}${it.yrs.length && profYrs(it).filter(g => g[0]).length < 2 ? `<span class="nm-tag yr">${esc(yrs2(it.yrs))}</span>` : ''}<span class="nm-tags">${jbBtn(it)}${lcBtn(it)}</span><span class="nm-sp"></span>${pmHTML(prevMark(it.id))}</div>`
    + `<div class="nm-card${RV.face ? ' back' : ''}${m != null ? ' mk' + m : ''}" data-flip="1" tabindex="0" role="button" aria-label="${RV.face ? '뒷면' : '앞면'} ${FN[f]} — 눌러서 뒤집기(Space)"><div class="nm-cfh"><span class="nm-cft">${RV.face ? '뒷면' : '앞면'} · ${FN[f]}</span><button type="button" class="nm-edb" data-ract="cedit" data-f="${f}" title="${FN[f]} 수정 — 내 넘버링과 같은 편집기·자동 저장(양쪽에 바로)">수정</button></div>${ctx}<div class="nm-c nm-cfc" data-f="${f}">${faceHTML(it, f)}</div></div>`
    + `<div class="nm-cctl"><span class="nm-cnav"><button type="button" class="nm-btn" data-cnav="-1"${i ? '' : ' disabled'} title="이전 카드 (←)" aria-label="이전 카드">◀</button><button type="button" class="nm-btn pri" data-cnav="0" title="뒤집기 (Space·카드 누르기${innerWidth <= 860 ? ' · 옆으로 밀면 다음·이전' : ''})">뒤집기</button><button type="button" class="nm-btn" data-cnav="1" title="${last ? '회차 정리' : '다음 카드'} (→)" aria-label="${last ? '회차 정리' : '다음 카드'}">${last ? '정리 ▶' : '▶'}</button></span>`
    + `<span class="nm-cmk" title="평가하면 다음 카드로 (1 · 2 · 3)">${mksHTML(it.id, m)}</span>`
    + `<button type="button" class="nm-c3b${RV.third ? ' on' : ''}" data-ract="third" aria-expanded="${RV.third}" title="${FN[f3]} 따로 보기 (T)">${RV.third ? '−' : '+'} ${FN[f3] === '넘버링 스토리' ? '스토리' : FN[f3]}</button></div>${RV.third ? `<div class="nm-c3"><div class="nm-cfh"><span class="nm-cft">${FN[f3]}</span><button type="button" class="nm-edb" data-ract="cedit" data-f="${f3}" title="${FN[f3]} 수정">수정</button></div><div class="nm-c nm-cfc" data-f="${f3}">${faceHTML(it, f3)}</div></div>` : ''}</div>`
    + (S.cfg.cw ? `<i class="nm-crz" data-crz="1" title="끌어서 카드·내 답안 너비 조절 · 두 번 누르면 처음대로" aria-hidden="true"></i><div class="nm-cr"><div class="nm-lab">내 답안<small>낙서장 · 저장 안 함</small></div><textarea class="nm-wt big" data-w="${esc(it.id)}" placeholder="기억나는 대로 써 보세요(서식 없이 글만) — 뒤집어서 정답과 견줘 보기" title="⌘/Ctrl+Enter 뒤집기 · Esc 칸에서 나가기" spellcheck="false" aria-label="내 답안">${esc(dr)}</textarea><div class="nm-crf"><button type="button" class="nm-lnk" data-ract="hist" aria-expanded="${RV.hist.has(it.id)}">이력${hn ? ' ' + hn : ''}</button><button type="button" class="nm-lnk" data-ract="src" title="내 넘버링 화면의 이 문제로">내 넘버링에서 보기</button></div>${RV.hist.has(it.id) ? histHTML(it.id) : ''}</div>` : `<div class="nm-crf nm-crf0"><button type="button" class="nm-lnk" data-ract="hist" aria-expanded="${RV.hist.has(it.id)}">이력${hn ? ' ' + hn : ''}</button><button type="button" class="nm-lnk" data-ract="src" title="내 넘버링 화면의 이 문제로">내 넘버링에서 보기</button></div>${RV.hist.has(it.id) ? histHTML(it.id) : ''}`);
  box.classList.toggle('nowr', !S.cfg.cw); box.dataset.id = it.id; refreshCounts(D.length); sesSave();
}
function focusCard() { const c = S.root && $('.nm-card', S.root); if (c) c.focus({ preventScroll: true }); }
function cnav(d) {
  const s = RV.ses; if (!s) return; const D = deckIds(); if (!D.length) return; drSave();
  if (RV.sum) { if (d < 0) { RV.sum = false; s.i = D.length - 1; s.cur = D[s.i]; RV.face = 0; cardPaint(); focusCard(); } return; }
  if (d === 0) { const inTa = !!(document.activeElement && document.activeElement.matches && document.activeElement.matches('textarea[data-w]')); RV.face = RV.face ? 0 : 1; cardPaint(); const ta = inTa && S.root && $('.nm-cr textarea', S.root); if (ta) { ta.focus({ preventScroll: true }); const n = ta.value.length; ta.setSelectionRange(n, n); } else focusCard(); return; }   /* 내 답안 칸에서 ⌘/Ctrl+Enter로 뒤집으면 계속 그 칸에서 쓰기 */
  let i = D.indexOf(s.cur); if (i < 0) i = s.i || 0; const j = i + d; if (j < 0) return;
  if (j >= D.length) { RV.sum = true; cardPaint(); const b = S.root && $('.nm-sum [data-ract=retry]:not([disabled]), .nm-sum [data-ract=renew]', S.root); if (b) b.focus({ preventScroll: true }); return; }
  s.i = j; s.cur = D[j]; RV.face = 0; RV.third = false; cardPaint(); focusCard();
  const c = S.root && $('.nm-cardv', S.root); if (c && c.getBoundingClientRect().top < stuckBottom() - 4) window.scrollTo(0, Math.max(0, c.getBoundingClientRect().top + scrollY - stuckBottom() - 6));
}
function cardKey(e) {   /* 카드 복습 단축키 — Space·Enter 뒤집기 · ←→ 이동 · 1 2 3 평가 · T 남은 하나 보기 · W 내 답안 칸 · (칸 안) Esc 나가기 · ⌘/Ctrl+Enter 뒤집기 */
  if (e.isComposing || e.altKey) return false; const t = e.target;
  if (t && t.matches && t.matches('textarea, input, select, [contenteditable=true]')) {
    if (!t.matches('textarea[data-w]')) return false;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); drSave(); t.blur(); focusCard(); return true; }
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); e.stopPropagation(); cnav(0); return true; }
    return false;
  }
  if (e.metaKey || e.ctrlKey) return false;
  const k = e.key; if ((k === ' ' || k === 'Enter') && t && t.closest && t.closest('button, a, summary, label')) return false;
  let h = true;
  if (k === ' ' || k === 'Enter') cnav(0); else if (k === 'ArrowRight') cnav(1); else if (k === 'ArrowLeft') cnav(-1);
  else if ((k === '1' || k === '2' || k === '3') && !RV.sum) { const b = S.root && $(`.nm-cmk [data-mk="${+k - 1}"]`, S.root); if (b) b.click(); else h = false; }
  else if ((k === 't' || k === 'T') && !RV.sum) { RV.third = !RV.third; cardPaint(); focusCard(); }
  else if ((k === 'w' || k === 'W') && !RV.sum) { if (!S.cfg.cw) { S.cfg.cw = true; cfgSave(); cardPaint(); cwSync(); } const ta = S.root && $('.nm-cr textarea', S.root); if (ta) ta.focus(); else h = false; }
  else h = false;
  if (h) { e.preventDefault(); e.stopPropagation(); } return h;
}
/* 회차 정리·재복습·새 회차 */
function sumHTML(inDlg) {
  const s = RV.ses, k = sesStat(), un = k.ids.length - k.n;
  return `<div class="nm-sum"><h3>${esc(scLab(s))} 회차 정리</h3><p class="nm-sub">${esc(dtTxt(s.t0))}에 시작 · ${k.ids.length}문제 중 <b>${k.n}</b>문제 평가${un ? ` · 아직 평가 안 한 문제 ${un}` : ''}</p>`
    + `<div class="nm-sumc"><span class="m0">모름<b>${k.c[0]}</b></span><span class="m1">애매함<b>${k.c[1]}</b></span><span class="m2">암기 완료<b>${k.c[2]}</b></span></div>`
    + `<div class="row"><button type="button" class="nm-btn pri" data-ract="retry"${k.weak.length ? '' : ' disabled'}>모름·애매함 ${k.weak.length}문제 다시 복습</button><label class="nm-chk"><input type="checkbox" data-rord="1"${S.cfg.rord ? ' checked' : ''}> 기존 순서로 <small>(기본은 무작위)</small></label></div>`
    + `<div class="row"><button type="button" class="nm-btn" data-ract="renew">같은 범위(${esc(RSC[S.cfg.sc] || '전체')})로 새 회차</button>${inDlg ? '' : `<button type="button" class="nm-btn" data-ract="again">이 회차 처음 카드로</button><button type="button" class="nm-btn" data-cnav="-1">◀ 마지막 카드</button>`}<button type="button" class="nm-btn" data-ract="hdlg">복습 이력</button></div>`
    + `<p class="nm-sub">새 회차는 내 답안 칸이 빈 채로 시작해요 — 내 답안은 낙서장이라 저장하지 않아요(평가는 '복습 이력'과 문제마다 '이력'에 남아요). 암기 완료한 문제도 범위 '전체'·'암기 완료'로 언제든 다시 볼 수 있어요.</p></div>`;
}
function sesEnd() {
  drSave();
  if (S.cfg.view === 'card') { RV.sum = true; cardPaint(); window.scrollTo(0, 0); return; }
  const ov = dlg('회차 정리', sumHTML(true), '<button type="button" class="nm-btn" data-x="1">닫기</button>'); if (!ov) return;
  ov.addEventListener('click', e => { const b = e.target.closest('[data-ract]'); if (b) ractDo(b.dataset.ract, b); });
  ov.addEventListener('change', e => { if (e.target.matches('[data-rord]')) { S.cfg.rord = e.target.checked; cfgSave(); } });
}
function retry() {
  if (!RV.ses) return; const k = sesStat(), ord = !!S.cfg.rord; if (!k.weak.length) return;
  const keep = ord ? deckOrder(k.weak) : k.weak;
  sesNew({ sc: 'retry', ids: keep, rand: !ord, retry: true, from: RV.ses.sid }); dlgClose(); revRender({ y: 0 });
  H.toast(`모름·애매함 ${k.weak.length}문제로 새 회차 — ${ord ? '기존 순서' : '무작위 순서'} · 내 답안 칸은 빈 채로 시작해요`, { id: 'nmretry' });
}
function deckOrder(ids) { const set = new Set(ids); return ordered().filter(it => set.has(it.id)).map(it => it.id); }
function renew() { const sc = S.cfg.sc; sesNew({ sc }); dlgClose(); revRender({ y: 0 }); H.toast(`'${RSC[sc] || '전체'}' 범위로 새 회차 — ${RV.ses.ids.length}문제`, { id: 'nmretry' }); }
function scopeSet(sc) {
  if (!RSC[sc]) return;
  const go = () => { S.cfg.sc = sc; cfgSave(); sesNew({ sc }); S.fp = false; revRender({ y: 0 }); H.toast(`복습 범위 '${RSC[sc]}' — 새 회차 ${RV.ses.ids.length}문제`, { id: 'nmretry' }); };
  if (sesBusy()) ask('복습 범위를 고르면 그 범위로 새 회차를 시작해요.\n지금 회차의 평가는 복습 이력에 남아요(내 답안은 낙서장 — 저장 안 함).', { ok: '새 회차로' }).then(y => { if (y) go(); }); else go();
}
function rShuf(on) {
  const s = RV.ses; if (!s) return;
  s.rnd = on ? shufIds(ordered().filter(inSes).map(it => it.id)) : null; RV.rndM = null; RV.deck = null; sesSave();
  if (S.cfg.view === 'card') { s.i = 0; s.cur = null; RV.face = 0; RV.sum = false; }
  S.vo = false; revRender({ y: 0 }); if (on) H.toast('이 회차 순서를 무작위로 섞었어요 — 화면에서만(저장된 순서는 그대로)', { id: 'nmshuf' });
}
function viewSet(v) {
  v = v === 'card' ? 'card' : 'scroll'; if (v === S.cfg.view || !RV.ses) return;
  endEdit(true); drSave(); let id = null;
  if (v === 'card') { posSave(); const p = posNow(); id = p && p.id; if (id) RV.ses.cur = id; RV.face = 0; RV.third = false; RV.sum = false; }
  else id = RV.ses.cur;
  S.cfg.view = v; cfgSave(); sesSave(); S.vo = false;
  revRender(v === 'scroll' && id && S.by.get(id) && visible(S.by.get(id)) ? { flash: id } : { pos: v === 'scroll' ? H.LS.get(posKey(S.sj), null) : null, y: 0 });
}
function histDlg() {
  drSave(); const L = (H.LS.get('num.rl.' + S.sj, []) || []).slice().reverse(), s = RV.ses, st = s && sesStat();
  const row = (x, cur) => `<details class="nm-hrow" data-sid="${esc(x.sid)}"><summary><b>${esc(dtTxt(x.t0))}</b>${cur ? ' · <b class="nm-now">진행 중</b>' : x.t1 ? ' ~ ' + esc(dtTxt(x.t1)) : ''} · ${esc(x.retry ? '재복습' : RSC[x.sc] || '전체')} ${x.n}문제 · <i class="m0">모름 ${x.c[0]}</i> · <i class="m1">애매함 ${x.c[1]}</i> · <i class="m2">암기 ${x.c[2]}</i>${x.w ? ` · 쓴 답안 ${x.w}` : ''}</summary><div class="nm-hbody" data-hbody="1"></div></details>`;
  const cw = s && RV.dr ? Object.values(RV.dr.a).filter(x => String(x || '').trim()).length : 0;
  const body = `<p class="nm-sub">회차마다 평가와 그때 쓴 내 답안 — 펼치면 문제별로 보여요(문제마다 '이력'에서도).</p>${s ? row({ sid: s.sid, t0: s.t0, sc: s.sc, n: st.ids.length, c: st.c, w: cw, retry: s.retry }, true) : ''}${L.map(x => row(x, false)).join('') || (s ? '' : '<p class="nm-sub">아직 기록이 없어요</p>')}`;
  const ov = dlg('복습 이력 — ' + subjT(S.sj), body, '<button type="button" class="nm-btn" data-x="1">닫기</button>'); if (!ov) return;
  ov.addEventListener('toggle', e => { const d = e.target; if (!d.matches || !d.matches('details.nm-hrow') || !d.open) return; const b = d.querySelector('[data-hbody]'); if (b.dataset.done) return; b.dataset.done = '1'; b.innerHTML = sesItemsHTML(d.dataset.sid); }, true);
}
function sesItemsHTML(sid) {
  const cur = !!RV.ses && RV.ses.sid === sid, out = [];
  for (const it of ordered()) {
    const r = rOf(it.id), h = r && Array.isArray(r.h) ? r.h.find(e => e.s === sid && !e.x) : null, w = r && Array.isArray(r.w) ? r.w.find(x => x.s === sid) : null, x = cur ? String((RV.dr && RV.dr.a[it.id]) || '') : w ? w.x : '';
    if (!h && !x.trim()) continue;
    out.push(`<div class="nm-hit"><div class="q">${esc(plain(qDisp(it)).replace(/\s+/g, ' ').trim().slice(0, 140))}</div>${h ? `<b class="m${h.m}">${MKN[h.m]}</b>` : '<b>평가 안 함</b>'}${x.trim() ? `<div class="nm-pw"><div>${esc(x)}</div></div>` : ''}</div>`);
  }
  return out.join('') || '<p class="nm-sub">이 회차에 평가하거나 쓴 문제가 없어요(그 문제를 목록에서 뺐을 수 있어요)</p>';
}
function ractDo(k, b) {
  const host = b.closest('.nm-it') || b.closest('[data-cardv]'), id = host && host.dataset.id, it = id && S.by.get(id);
  if (k === 'hist') { if (!id) return; if (S.cfg.view === 'card') { if (RV.hist.has(id)) RV.hist.delete(id); else RV.hist.add(id); cardPaint(); return; } const a = artOf(id), p = a && a.querySelector('[data-hist]'); if (p) { p.remove(); b.setAttribute('aria-expanded', 'false'); } else if (a) { a.insertAdjacentHTML('beforeend', histHTML(id)); b.setAttribute('aria-expanded', 'true'); } return; }
  if (k === 'hint') { if (!id) return; RV.hint.add(id); if (S.cfg.view === 'card') cardPaint(); else { const p = artOf(id) && artOf(id).querySelector('[data-hist]'); if (p) p.outerHTML = histHTML(id); } return; }
  if (k === 'src') { if (it) appSet('make', { flash: id }); return; }
  if (k === 'cedit') { const box = b.closest('.nm-card, .nm-c3'), el = box && box.querySelector('.nm-c[data-f]'), it2 = RV.ses && S.by.get(RV.ses.cur); if (el && it2) startEdit(el, it2, el.dataset.f); return; }
  if (k === 'third') { RV.third = !RV.third; cardPaint(); return; }
  if (k === 'shuf') { rShuf(true); return; }
  if (k === 'unshuf') { rShuf(false); return; }
  if (k === 'end') { if (S.drawer) drawer(false); sesEnd(); return; }
  if (k === 'hdlg') { if (S.drawer) drawer(false); histDlg(); return; }
  if (k === 'retry') { retry(); return; }
  if (k === 'renew') { renew(); return; }
  if (k === 'again') { RV.sum = false; RV.ses.i = 0; RV.ses.cur = null; RV.face = 0; RV.third = false; cardPaint(); focusCard(); }
}
function revClick(e, t) {   /* 넘버링 복습 화면의 누르기 — 처리했으면 true(원본 칸은 읽기 전용: 누르면 가린 칸만 보임 · 고치기는 '수정') */
  if (S.ed && S.ed.el.contains(t)) return true;
  const rv = t.closest('[data-rview]'); if (rv) { if (S.drawer) drawer(false); viewSet(rv.dataset.rview); return true; }
  const rd = t.closest('[data-rdir]'); if (rd) { S.cfg.dir = rd.dataset.rdir; cfgSave(); RV.face = 0; RV.third = false; S.vo = false; revRender(); return true; }
  const rh = t.closest('[data-rhide]'); if (rh) { hideAll(rh.dataset.rhide === 'a' ? 'a' : 's'); return true; }
  const rcw = t.closest('[data-rcw]'); if (rcw) { drSave(); S.cfg.cw = !S.cfg.cw; cfgSave(); S.vo = false; const v = $('.nm-vopt', S.root); if (v) v.classList.remove('open'); cardPaint(); cwSync(); return true; }
  const rw = t.closest('[data-rwrite]'); if (rw) { const p = posNow(); drSave(); S.cfg.write = !S.cfg.write; cfgSave(); S.vo = false; revRender({ pos: p }); return true; }
  const sc = t.closest('[data-rsc]'); if (sc) { scopeSet(sc.dataset.rsc); return true; }
  const mk = t.closest('[data-mk]'); if (mk) {
    const host = mk.closest('.nm-it') || mk.closest('[data-cardv]'), id = host && host.dataset.id; if (!id || !RV.ses) return true;
    const m = +mk.dataset.mk; markSet(id, m); const now2 = RV.ses.mk[id];
    if (S.cfg.view === 'card') { cardPaint(); sideRender(); if (now2 === m) setTimeout(() => { if (RV.ses && RV.ses.cur === id && S.cfg.view === 'card' && !RV.sum && !S.ed) cnav(1); }, 170); }
    else { const a = artOf(id); if (a) { a.classList.remove('mk0', 'mk1', 'mk2'); if (now2 != null) a.classList.add('mk' + now2); $$('[data-mk]', a).forEach(x => { const on = +x.dataset.mk === now2; x.classList.toggle('on', on); x.setAttribute('aria-pressed', String(on)); }); const hp = a.querySelector('[data-hist]'); if (hp) hp.outerHTML = histHTML(id); const hb = a.querySelector('[data-ract=hist]'); if (hb) { const n = hLive(rOf(id)).length; hb.textContent = '이력' + (n ? ' ' + n : ''); } } refreshCounts(); sideRender(); }
    return true;
  }
  const ey = t.closest('[data-eye]'); if (ey) { const a = ey.closest('.nm-it'); if (a) { const f = ey.dataset.eye; hidSet(f, a.dataset.id, !a.classList.contains(f === 'a' ? 'hA' : 'hS')); } return true; }
  const ra = t.closest('[data-ract]'); if (ra) { ractDo(ra.dataset.ract, ra); return true; }
  const cn = t.closest('[data-cnav]'); if (cn) { cnav(+cn.dataset.cnav); return true; }
  const cd = t.closest('.nm-card[data-flip]'); if (cd) { if (RV.swiped) { RV.swiped = false; return true; } const sl = getSelection(); if (sl && !sl.isCollapsed && cd.contains(sl.anchorNode)) return true; cnav(0); return true; }
  const hc = t.closest('.nm-it .nm-a .nm-c, .nm-it .nm-s .nm-c'); if (hc) { const a = hc.closest('.nm-it'), f = hc.closest('.nm-a') ? 'a' : 's'; if (a.classList.contains(f === 'a' ? 'hA' : 'hS')) hidSet(f, a.dataset.id, false); return true; }
  if (t.closest('.nm-it .nm-q .nm-c')) return true;
  return false;
}
/* 10-22d 사용자 '각종 탭들의 구조 … 탭 간의 연계' — 넘버링 사이드바에서 이 과목 JBL(과목 홈·JB·예상·강의)로 바로 · ↩ 알약 = 이 넘버링 자리로 */
function jblHTML() { if (!H.PACKS || !H.PACKS[S.sj]) return '';
  return `<div class="nm-ssec nm-jblh">JBL 이 과목<small>↩로 돌아와요</small></div><div class="nm-jbl"><button type="button" data-jbl="_home" title="이 과목 홈 — 공부 순서·진행률·강의">과목 홈</button><button type="button" data-jbl="_jb" title="이 과목 JB 기출 전체">JB 문제</button><button type="button" data-jbl="_pred" title="이 과목 예상문제 전체">예상문제</button><button type="button" data-jbl="lec" aria-haspopup="true" title="강의 정리본 고르기">강의 ▾</button></div>`; }
function jblGo(btn) { const d = btn.dataset.jbl, P = H.PACKS && H.PACKS[S.sj]; if (!P) return;
  if (d === 'lec') { const m = menuOpen(btn, (H.vlect ? H.vlect(P) : P.lect).filter(l => l.k !== 'WAIT').map(l => [l.k, lecDisp(l.prof, l.title)])); if (m) m.addEventListener('click', e => { const b = e.target.closest('[data-mi]'); if (!b) return; menuClose(); jblOpen(b.dataset.mi, 'learn'); }); return; }
  jblOpen(d); }
function jblOpen(d, t) { if (S.drawer) drawer(false); endEdit(true); const p = posNow(); S.npos = p && p.id ? p : null;
  const r = { label: S.app === 'rev' ? '넘버링 복습' : '내 넘버링', sj: S.sj, rev: S.app === 'rev', npos: S.npos };
  if (H.docGo && H.docGo(S.sj, d, t, r)) return; S.npos = null; leave(); H.openDoc(S.sj, d, t); }
function appSwHTML() {
  const r = S.app === 'rev';
  return `<div class="nm-app" role="tablist" aria-label="넘버링"><button type="button" role="tab" data-app="make" aria-selected="${!r}" class="${r ? '' : 'on'}" title="내 넘버링 — 문제·정답·스토리 만들고 고치기">내 넘버링</button><button type="button" role="tab" data-app="rev" aria-selected="${r}" class="${r ? 'on' : ''}" title="넘버링 복습 — 스크롤·카드로 떠올리고 평가">넘버링 복습</button></div>`
    + `<button type="button" class="nm-si nm-rail${r ? '' : ' on'}" data-app="make" title="내 넘버링" aria-label="내 넘버링">${ICO.pen}</button><button type="button" class="nm-si nm-rail${r ? ' on' : ''}" data-app="rev" title="넘버링 복습" aria-label="넘버링 복습">${ICO.cards}</button>`;
}
function revSideHTML() {
  const subs = subjects(), cur = subs.find(s => s.id === S.sj) || { id: S.sj, t: S.sj }, C = S.sjc || {}, k = counts(), ln = lecCounts(), card = S.cfg.view === 'card', s = RV.ses, st = s ? sesStat() : null;
  const dot = id => `<i class="d" style="background:${esc(H.sjColor ? H.sjColor(id) : '#89857F')}"></i>`;
  const sjl = subs.map(x => { const n = x.id === S.sj ? k.n : (C[x.id] || 0); return `<button type="button" class="nm-si${x.id === S.sj ? ' on' : ''}" data-sj="${esc(x.id)}"${x.id === S.sj ? ' aria-current="true"' : ''}>${dot(x.id)}<span class="l">${esc(x.t)}</span>${n ? `<small>${n}</small>` : ''}</button>`; }).join('');
  const L = S.lecs.filter(l => ln[l.k]), lc = !!S.cfg.ljc, sh = cur.sh || cur.t;
  const ljl = L.length ? L.map(l => `<button type="button" class="nm-si nm-lj${S.curLec === l.k ? ' cur' : ''}" data-lj="${esc(l.k)}" title="${esc(l.d || l.t)} — 누르면 그 위치로"><span class="l">${esc(l.d || l.t)}</span><small>${ln[l.k]}</small></button>`).join('') : '<div class="nm-sempty">아직 문제가 없어요</div>';
  return `<div class="nm-sh"><button type="button" class="nm-si nm-home" data-sact="home" title="JBL 홈으로 — 모든 과목" aria-label="JBL 홈">${ICO.home}</button><b class="nm-ttl">넘버링 복습</b><button type="button" class="nm-fold" data-sact="fold" title="메뉴 접기·펼치기 (Shift+M)" aria-label="메뉴 접기·펼치기"></button></div>` + appSwHTML()
    + `<details class="nm-sjd"${S.sjOpen ? ' open' : ''}><summary class="nm-si on" title="과목 바꾸기">${dot(cur.id)}<span class="l">${esc(cur.t)}</span><span class="cv" aria-hidden="true">▾</span></summary><div class="nm-sjl">${sjl}</div></details>`
    + `<button type="button" class="nm-si nm-rail nm-rsj" data-act="sjm" title="과목 바꾸기 — 지금 ${esc(cur.t)}" aria-label="과목 바꾸기"><span class="ab" style="border-color:${esc(H.sjColor ? H.sjColor(S.sj) : '#89857F')}">${esc(String(sh).slice(0, 2))}</span></button>` + jblHTML()
    + `<div class="nm-ssec">복습</div><button type="button" class="nm-si${card ? '' : ' on'}" data-rview="scroll" title="스크롤 복습 — Word처럼 이어서 · 정답|스토리(|내 답안)">${ICO.list}<span class="l">스크롤 복습</span></button><button type="button" class="nm-si${card ? ' on' : ''}" data-rview="card" title="카드 복습 — 한 장씩 뒤집고 평가">${ICO.cards}<span class="l">카드 복습</span></button>`
    + `<div class="nm-ssec">이번 회차</div><div class="nm-rses">${s ? `<b>${esc(scLab(s))}</b> · ${st.ids.length}문제 · 평가 ${st.n}<br><i class="m0">모름 ${st.c[0]}</i> · <i class="m1">애매함 ${st.c[1]}</i> · <i class="m2">암기 ${st.c[2]}</i><br><small>${esc(dtTxt(s.t0))} 시작</small>` : ''}</div>`
    + `<button type="button" class="nm-si" data-ract="end" title="회차 정리 — 모름·애매함만 다시 · 새 회차">${ICO.check}<span class="l">회차 끝내기 · 정리</span></button><button type="button" class="nm-si" data-act="flt" title="복습 범위 — 전체·미복습·취약…(고르면 새 회차)">${ICO.filter}<span class="l">복습 범위 바꾸기</span></button><button type="button" class="nm-si" data-ract="hdlg" title="회차마다 평가·쓴 답안">${ICO.hist}<span class="l">복습 이력</span></button>`
    + (card ? '' : `<button type="button" class="nm-ssec nm-ljh" data-act="ljt" aria-expanded="${!lc}" title="강의 목록 접기·펼치기">강의 바로 가기<small>누르면 그 위치로</small><span class="cv" aria-hidden="true">▾</span></button><div class="nm-ljl"${lc ? ' hidden' : ''}>${ljl}</div><button type="button" class="nm-si nm-rail" data-act="ctx" title="강의 바로 가기" aria-label="강의 바로 가기">${ICO.list}</button>`)
    + `<div class="nm-sfoot"><div data-sfoot="1">${revFootHTML()}</div><div class="nm-sf2"><span>복습 기록은 원본과 따로 저장</span><button type="button" class="nm-bk" data-bkpop="1" title="백업 · 기기 옮기기 — 복습 기록도 백업 파일에 함께 들어가요">백업</button></div></div>`;
}

/* ---------- 열기·과목 바꾸기 ---------- */
async function switchSubject(sj, o) {
  o = o || {};
  if (!S.root || !document.getElementById('numv')) { location.hash = '#/_num/' + sj; return; }   /* 넘버링 화면을 떠난 뒤(알림의 '보기') = 그 과목으로 다시 열기 */
  endEdit(true); if (S.app === 'rev') { drSave(); sesSave(); } const tok = S.swTok = (S.swTok || 0) + 1, R0 = S.root;
  if (S.sj && S.sj !== sj && S.posOK && !(S.app === 'rev' && S.cfg.view === 'card')) H.LS.set(posKey(S.sj), posNow());
  S.sj = sj; S.cfg.sj = sj; if (H.onSubj) H.onSubj(sj, S.app === 'rev'); if (!o.keepF && !o.force) S.cfg.f.lec = ''; cfgSave(); S.sel.clear(); S.curLec = null; S.fp = false; S.vo = false; S.shuf = null; S.posOK = false; if (S.drawer) drawer(false);
  const V = frame(); $('.nm-main', V).innerHTML = '<div class="nm-prog">넘버링 불러오는 중…</div>';
  await loadSubject(sj);
  if (tok !== S.swTok || S.root !== R0 || !S.root) return;   /* 기다리는 사이 다른 과목·화면으로 옮겼으면 그만 */
  if (S.cfg.f.lec && !S.lecs.some(l => l.k === S.cfg.f.lec) && S.cfg.f.lec !== '__none') S.cfg.f.lec = '';
  S.sjc = sjCounts(); if (S.app === 'rev') { rLoad(sj); revEnter(); }
  H.histSet(hst(), hpath(sj), false);
  render({ pos: o.flash ? null : (o.pos || H.LS.get(posKey(sj), null)), flash: o.flash, resume: !o.flash && !o.pos });
}
function newSubject() { ask('새 과목 이름', { input: '', ph: '예: 교정학 2', ok: '만들기' }).then(t => { if (!t || !t.trim()) return; const L = H.LS.get('num.subj', []) || []; const id = 'U' + now().toString(36).toUpperCase(); L.push({ id, t: t.trim() }); H.LS.set('num.subj', L); switchSubject(id); }); }
function lecMenu(btn) {   /* 사이드바를 접었을 때 위 막대의 '과목 › 강의'를 누르면 — 강의 바로 가기 */
  const n = lecCounts(), L = S.lecs.filter(l => n[l.k]).map(l => [l.k, (l.d || l.t) + ' (' + n[l.k] + ')']);
  if (!L.length) { H.toast('아직 이 과목에 문제가 없어요'); return; }
  const m = menuOpen(btn, L); if (!m) return; menuBeside(m, btn);
  m.addEventListener('click', e => { const b = e.target.closest('[data-mi]'); if (!b) return; menuClose(); jumpLec(b.dataset.mi); });
}
function menuBeside(m, btn) {   /* 사이드바(아이콘 줄)에서 연 메뉴는 단추 오른쪽에, 위 막대에서 연 메뉴는 단추 아래 왼쪽 맞춤 */
  const V = document.getElementById('numv'), r = btn.getBoundingClientRect(), rr = V.getBoundingClientRect();
  if (btn.closest('.nm-side')) { m.style.left = Math.round(r.right - rr.left + 6) + 'px'; m.style.top = Math.round(r.top - rr.top) + 'px'; }
  else m.style.left = Math.max(0, Math.round(r.left - rr.left)) + 'px';
}
function sjMenu(btn) {   /* 과목 바꾸기(사이드바를 접었을 때 · 위 막대의 과목 이름) */
  const C = S.sjc || {}, k = counts(), L = subjects().map(s => [s.id, (s.id === S.sj ? '✓ ' : '') + s.t + ((s.id === S.sj ? k.n : C[s.id]) ? ' (' + (s.id === S.sj ? k.n : C[s.id]) + ')' : '')]).concat(['-', ['__new', '+ 새 과목 만들기']]);
  const m = menuOpen(btn, L); if (!m) return; menuBeside(m, btn);
  m.addEventListener('click', e => { const b = e.target.closest('[data-mi]'); if (!b) return; menuClose(); const id = b.dataset.mi; if (id === '__new') newSubject(); else if (id !== S.sj) switchSubject(id); });
}
let bound = false;
function bind() {
  if (bound) return; bound = true;
  document.addEventListener('click', e => {
    if (!S.root || !S.root.isConnected || !document.getElementById('numv')) return;
    const t = e.target; if (!t.closest) return;
    if (!t.closest('.nm-menu') && !t.closest('[data-act=more]') && !t.closest('[data-act=ctx]') && !t.closest('[data-act=sjm]') && !t.closest('[data-mi]')) menuClose();
    if (!t.closest('.nm-pal') && !t.closest('[data-pal]')) palClose();
    if (S.fp && !t.closest('[data-fpan]') && !t.closest('[data-act=flt]') && S.root.contains(t) && !t.closest('.nm-ov')) fpOpen(false);
    if (S.vo && !t.closest('.nm-vopt') && !t.closest('[data-act=vopt]')) voOpen(false);
    if (!S.root.contains(t)) return;
    if (t.closest('.nm-ov') || t.closest('.nm-tb') || t.closest('.nm-pal')) return;   /* 대화창·도구 막대는 따로 */
    { const ap = t.closest('[data-app]'); if (ap) { if (S.drawer) drawer(false); appSet(ap.dataset.app); return; } }   /* 내 넘버링 ⇄ 넘버링 복습 */
    { const sy = t.closest('[data-act=syncnow],[data-act=synchint]'); if (sy) { if (sy.dataset.act === 'synchint') { H.LS.set('numSyncHint', Date.now()); syncBanPaint(); } else if (H.sync) { sy.disabled = true; sy.textContent = '받는 중…'; H.sync.now(); } return; } }   /* 10-26 동기화 알림 띠 */
    if (S.app === 'rev') { if (t.closest('.nm-side [data-act=flt]')) { if (S.drawer) drawer(false); fpOpen(true); window.scrollTo(0, Math.min(scrollY, 0)); return; } if (revClick(e, t)) return; }
    const jl = t.closest('[data-jbl]'); if (jl) { jblGo(jl); return; }
    const sa = t.closest('[data-sact]'); if (sa) { const k = sa.dataset.sact; if (k === 'home') { const g = document.getElementById('gohome'); if (g) g.click(); else location.hash = '#/'; } else if (k === 'fold') side(); else if (k === 'close') drawer(false); return; }
    const sj = t.closest('[data-sj]'); if (sj) { const id = sj.dataset.sj; S.sjOpen = false; if (id === '__new') newSubject(); else if (id !== S.sj) switchSubject(id); else { const d = t.closest('details'); if (d) d.open = false; if (S.drawer) drawer(false); } return; }
    if (t.closest('.nm-sjd > summary')) { setTimeout(() => { const d = $('.nm-sjd', S.root); S.sjOpen = !!(d && d.open); }, 0); return; }
    const lj = t.closest('[data-lj]'); if (lj) { jumpLec(lj.dataset.lj); return; }
    const fx = t.closest('[data-fx]'); if (fx) { keepPos(() => fClear(fx.dataset.fx)); return; }
    const md = t.closest('[data-mode]'); if (md) { S.cfg.mode = md.dataset.mode; if (S.cfg.mode !== 'all') S.shuf = null; cfgSave(); render({ pos: posNow() }); return; }
    const hd = t.closest('[data-hide]'); if (hd) { const k = hd.dataset.hide; S.cfg.hide[k] = !S.cfg.hide[k]; cfgSave(); $$('.nm-it.revA,.nm-it.revS', S.root).forEach(a => a.classList.remove('revA', 'revS')); const V = document.getElementById('numv'); V.classList.toggle('hideA', !!S.cfg.hide.a); V.classList.toggle('hideS', !!S.cfg.hide.st); $$('[data-hide]', S.root).forEach(b => { const on = !!S.cfg.hide[b.dataset.hide]; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }); return; }
    { const hc = t.closest('.nm-a .nm-c, .nm-s .nm-c'), art = hc && hc.closest('.nm-it'), isA = hc && !!hc.closest('.nm-a');   /* 가린 칸을 누르면 그 문제 그 칸만 보임(편집은 한 번 더 누를 때) */
      if (art && (isA ? S.cfg.hide.a && !art.classList.contains('revA') : S.cfg.hide.st && !art.classList.contains('revS'))) { art.classList.add(isA ? 'revA' : 'revS'); return; } }
    const sf = t.closest('[data-stf]'); if (sf) { S.cfg.f.st = sf.dataset.stf; cfgSave(); keepPos(applyFilter); return; }
    const bt = t.closest('[data-bat]'); if (bt) { batch(bt.dataset.bat, bt); return; }
    const a = t.closest('[data-act]');
    if (a) {
      const k = a.dataset.act, art = a.closest('.nm-it'), cv = !art && a.closest('[data-cardv]'), it = art ? S.by.get(art.dataset.id) : (cv && cv.dataset.id ? S.by.get(cv.dataset.id) : null);   /* 10-22d 카드 복습에서도 JB 문제·정리본 */
      if (k === 'more' && it) { itemMenu(a, it); return; }
      if (k === 'jbgo' && it) { jbGo(it, a); return; }
      if (k === 'lecgo' && it) { lecGo(it, a); return; }
      if (k === 'det' && it) { detOpen(it); return; }
      if (k === 'edit' && it) { const el = art.querySelector(`.nm-c[data-f="${a.dataset.f}"]`); if (el) startEdit(el, it, a.dataset.f); return; }
      if (k === 'flt') { fpOpen(!S.fp); return; }
      if (k === 'top') { window.scrollTo({ top: 0, behavior: 'smooth' }); return; }
      if (k === 'shuf') { shuffle(); S.vo = false; render({ y: 0 }); H.toast(`${counts().n}문제를 무작위로 섞었어요 — 화면에서만(저장된 순서는 그대로)`, { id: 'nmshuf' }); return; }
      if (k === 'unshuf') { S.shuf = null; render({ y: 0 }); return; }
      if (k === 'sjm') { sjMenu(a); return; }
      if (k === 'ljt') { S.cfg.ljc = !S.cfg.ljc; cfgSave(); const l = $('.nm-ljl', S.root); if (l) l.hidden = S.cfg.ljc; a.setAttribute('aria-expanded', String(!S.cfg.ljc)); return; }
      if (k === 'vopt') { voOpen(!S.vo); return; }
      if (k === 'fclr') { keepPos(() => fClear()); return; }
      if (k === 'ctx') { if (innerWidth <= 860 && !a.closest('.nm-side')) drawer(true); else lecMenu(a); return; }
      if (S.drawer && (k === 'new' || k === 'imp' || k === 'file' || k === 'lib' || k === 'ovl' || k === 'aiout' || k === 'aiin' || k === 'print' || k === 'pview')) drawer(false);
      if (k === 'aiout') { aiExportDlg(a.dataset.sc); return; }
      if (k === 'aiin') { aiImportDlg(); return; }
      if (k === 'print') { printDlg(a.dataset.sc); return; }
      if (k === 'pview') { pvToggle(); return; }
      if (k === 'new') { newForm(); return; }
      if (k === 'imp') { importDlg(); return; }
      if (k === 'file') { fileImport(); return; }
      if (k === 'lib') { libDlg(); return; }
      if (k === 'ovl') { ovBox(); return; }
      if (k === 'selm') { S.selMode = !S.selMode; S.vo = false; if (!S.selMode) S.sel.clear(); render({ pos: topItem() }); return; }
      if (k === 'undel') { const id = a.closest('[data-id]').dataset.id, x = S.by.get(id); if (x) { x.del = false; touch(x); put(x); render({ flash: x.id }); } return; }
    }
    const qa = t.closest('.nm-it .nm-c[data-f=q], .nm-it .nm-c[data-f=a]');   /* 10-22 사용자 '문제랑 답안도 굳이 수정 안 눌러도 클릭만 해도 바로 수정' — 가린 칸(흐림)·그림·링크·글 고르기 중이면 아님 */
    if (qa && S.app !== 'rev' && !(S.ed && S.ed.el === qa) && !t.closest('a, img, button, .nm-qt') && getComputedStyle(qa).filter === 'none' && getSelection().isCollapsed) { const art = qa.closest('.nm-it'), it = art && S.by.get(art.dataset.id); if (it) startEdit(qa, it, qa.dataset.f, e); return; }
    const st = t.closest('.nm-s .nm-c[data-f=st]');
    if (st && S.app !== 'rev' && !(S.ed && S.ed.el === st) && !t.closest('a')) { const art = st.closest('.nm-it'), it = S.by.get(art.dataset.id); if (it) startEdit(st, it, 'st', e); return; }
  });
  document.addEventListener('mousedown', e => { const E = curEd(); if (!e.target.closest || e.target.closest('.nm-irh')) return; const im = E && e.target.tagName === 'IMG' && E.el.contains(e.target) ? e.target : null; if (im) irOpen(im); else if (IR.img) irClose(); }, true);   /* 10-22 편집 중 그림 누르기 = 크기 손잡이 */
  document.addEventListener('mousedown', e => { if (!e.target.closest) return; if (e.target.closest('#numv .nm-drag') || (S.ed && (e.target.closest('.nm-tb') || e.target.closest('.nm-pal')))) e.preventDefault(); }, true);   /* 끌기 손잡이 = 글 선택·포커스 이동 없음(고치던 칸 그대로) */
  document.addEventListener('pointerdown', e => { const h = e.target.closest && e.target.closest('#numv .nm-drag'); if (h && S.root && S.root.contains(h)) dragDown(e, h); });
  document.addEventListener('contextmenu', e => { if ((e.target.closest && e.target.closest('#numv .nm-drag')) || (DG.s && DG.s.on)) e.preventDefault(); });   /* 손가락 길게 누르기 = 끌기(메뉴 안 뜸) */
  document.addEventListener('click', e => { if (now() - DG.noclick < 400) { DG.noclick = 0; e.preventDefault(); e.stopPropagation(); } }, true);   /* 끌어 놓은 뒤 따라오는 누르기는 버림 */
  document.addEventListener('selectstart', e => { if (DG.s && DG.s.on) e.preventDefault(); }, true);
  document.addEventListener('change', e => {
    if (!S.root || !S.root.contains(e.target) || e.target.closest('.nm-ov')) return;
    const c = e.target.dataset.cf;
    if (e.target.matches('[data-ck]')) { const id = e.target.closest('.nm-it').dataset.id; if (e.target.checked) S.sel.add(id); else S.sel.delete(id); const b = $('[data-batch]', S.root); if (b) b.innerHTML = batchHTML(); return; }
    if (!c || c === 'q') return;
    if (c === 'sort') { S.cfg.sort = e.target.value; cfgSave(); render({ pos: posNow() }); return; }
    S.cfg.f[c] = e.target.value; cfgSave(); if (c === 'lec') applyFilter(); else keepPos(applyFilter);
    if (c === 'lec' && S.cfg.f.lec) { const d = $('[data-doc]', S.root); if (d) window.scrollTo(0, Math.max(0, d.getBoundingClientRect().top + scrollY - stuckBottom() - 8)); }
  });
  let qt = 0;
  document.addEventListener('input', e => {
    if (!S.root || !S.root.contains(e.target)) return;
    if (e.target.matches && e.target.matches('textarea[data-w]')) { drInput(e.target); return; }   /* 복습 내 답안(맨글 · 원본과 따로) */
    if (S.ed && S.ed.el.contains(e.target)) { edInput(); return; }
    if (e.target.dataset && e.target.dataset.cf === 'q') { clearTimeout(qt); qt = setTimeout(() => { S.q = e.target.value.trim(); applyFilter(); const d = $('[data-doc]', S.root); if (d && d.getBoundingClientRect().top < stuckBottom()) window.scrollTo(0, Math.max(0, d.getBoundingClientRect().top + scrollY - stuckBottom() - 8)); }, 200); }   /* 검색 = 결과 맨 위부터 */
  });
  document.addEventListener('paste', e => { if (S.ed && S.ed.el.contains(e.target)) onPaste(e); });
  document.addEventListener('pointerdown', e => { if (S.ed && e.target.closest && (e.target.closest('.nm-tb') || e.target.closest('.nm-pal'))) S.tbAt = now(); }, true);
  document.addEventListener('focusout', e => { if (e.target && e.target.matches && e.target.matches('textarea[data-w]')) drSave(); }, true);
  document.addEventListener('pointerdown', e => { if (S.app !== 'rev' || e.button !== 0 || !e.target.closest) return; const h = e.target.closest('#numv [data-rz]'); if (h) { rzStart(e, h); return; } const c = e.target.closest('#numv [data-crz]'); if (c) crzStart(e, c); });
  document.addEventListener('dblclick', e => { if (S.app !== 'rev' || !e.target.closest) return; if (e.target.closest('#numv [data-rz]')) rzReset(); else if (e.target.closest('#numv [data-crz]')) { S.cfg.wc = 56; cfgSave(); wApply(); } });
  document.addEventListener('touchstart', e => { const c = S.app === 'rev' && e.target.closest && e.target.closest('#numv .nm-card[data-flip]'); if (!c || e.touches.length !== 1) { RV.tx = null; return; } const p = e.touches[0]; RV.tx = { x: p.clientX, y: p.clientY, t: now() }; }, { passive: true });
  document.addEventListener('touchend', e => { const s0 = RV.tx; RV.tx = null; if (!s0 || S.app !== 'rev' || S.ed) return; const p = e.changedTouches[0], dx = p.clientX - s0.x, dy = p.clientY - s0.y; if (Math.abs(dx) > 60 && Math.abs(dy) < 50 && now() - s0.t < 800) { RV.swiped = true; setTimeout(() => { RV.swiped = false; }, 450); cnav(dx < 0 ? 1 : -1); } }, { passive: true });   /* 카드 옆으로 밀기 = 다음·이전 */
  document.addEventListener('focusout', e => { const E = S.ed; if (!E || e.target !== E.el) return; setTimeout(() => { if (S.ed !== E || E.busy || now() - (S.tbAt || 0) < 600) return; const ae = document.activeElement; if (ae && (E.el.contains(ae) || (E.tb && E.tb.contains(ae)) || ae.closest && ae.closest('.nm-pal'))) return; if (document.hidden) { edSave(); return; } endEdit(); }, 150); });
  document.addEventListener('keydown', e => {
    if (!S.root || !document.getElementById('numv')) return;
    if (DG.s && e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); const s = dragEnd(); if (s && s.on) DG.noclick = now(); return; }   /* 끄는 중 Esc = 취소(순서 그대로) */
    if ((e.metaKey || e.ctrlKey) && !e.altKey && (e.key === 'p' || e.key === 'P' || e.code === 'KeyP') && !$('.nm-ov')) { e.preventDefault(); e.stopPropagation(); printDlg(); return; }   /* 내 넘버링에서 ⌘/Ctrl P = 인쇄 범위·내용 고르기 */
    if (S.app === 'rev' && S.cfg.view === 'card' && !S.ed && !$('.nm-ov') && !$('.nm-menu') && !S.fp && cardKey(e)) return;
    if (!S.ed) { if (e.key === 'Escape' && !$('.nm-ov') && (S.fp || S.vo || S.drawer || $('.nm-menu'))) { e.preventDefault(); e.stopPropagation(); menuClose(); if (S.fp) fpOpen(false); if (S.vo) voOpen(false); if (S.drawer) drawer(false); } return; }
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); endEdit(); return; } const mod = e.metaKey || e.ctrlKey;
    if (mod && e.key === 'Enter' && !e.isComposing && S.ed && S.app !== 'rev') { e.preventDefault(); e.stopPropagation(); edNext(e.shiftKey ? -1 : 1); return; }   /* 10-22d 감사 U5 — ⌘/Ctrl+Enter = 저장하고 다음 문제 같은 칸(Shift = 이전) */ if (mod && e.shiftKey && (e.key === 'x' || e.key === 'X' || e.key === '5')) { e.preventDefault(); }
  }, true);
  let posT = 0;
  addEventListener('scroll', () => { if (!S.root) return; if (!spyT) spyT = setTimeout(() => { spy(); topBtn(); }, 120); clearTimeout(posT); posT = setTimeout(posSave, 900); }, { passive: true });   /* 마지막 위치 = 스크롤이 멈추고 0.9초 뒤 과목마다(num.pos.<과목>) */
  addEventListener('resize', () => { if (S.drawer && innerWidth > 860) drawer(false); });
  addEventListener('pagehide', flush); document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
  const other = key => {   /* 다른 창에서 고친 문제 — 모았다가 한 번에(고치는 중인 문제는 건드리지 않음) */
    if (key && RV.sj && key.indexOf(H.NS + 'num.r.' + RV.sj + '.') === 0) { const id = key.slice((H.NS + 'num.r.' + RV.sj + '.').length); try { const v = sGet('num.r.' + RV.sj + '.' + id); if (v == null) RV.rr.delete(id); else { const r = JSON.parse(v); if (r && r.id) { rNorm(r); RV.rr.set(r.id, r); } } } catch (e) {} RQ.add(id); clearTimeout(rqT); rqT = setTimeout(revOther, 400); return; }   /* 10-24 다른 창·다른 기기의 복습 기록 → 화면 메모리도 */
    if (key && S.sj && key === H.NS + 'num.rs.' + S.sj) { clearTimeout(rsT); rsT = setTimeout(sesOther, 400); return; }   /* 10-25c 다른 기기에서 진행한 회차 */
    if (key && S.sj && key === H.NS + 'num.x.' + S.sj) { clearTimeout(rsT); rsT = setTimeout(idxOther, 400); return; }   /* 10-25c 다른 기기에서 바꾼 내 강의 목록·이름 */
    if (!S.root || !document.getElementById('numv') || !key || key.indexOf(H.NS + 'num.i.' + S.sj + '.') !== 0) return;
    SQ.add(key.slice((H.NS + 'num.i.' + S.sj + '.').length)); clearTimeout(sqT); sqT = setTimeout(syncOther, 400);
  };
  addEventListener('storage', e => { if (H && !H.st) other(e.key || ''); });   /* 옛 허브 */
  addEventListener('jblxs', e => { if (H && H.st) other((e.detail && e.detail.key) || ''); });   /* 10-15 허브가 다른 창의 쓰기(기기 저장소·이 브라우저)를 알림 */
  addEventListener('jblsyncst', () => { if (S.root && document.getElementById('numv')) syncBanPaint(); });   /* 10-26 동기화가 한 번 돌 때마다 — 칩은 허브가, 알림 띠는 여기서 */
}
const SQ = new Set(); let sqT = 0;
const RQ = new Set(); let rqT = 0, rsT = 0;
const busyHere = () => { const ae = document.activeElement; return !!(S.ed || DG.s || $('.nm-ov') || $('.nm-menu') || (ae && ae.matches && ae.matches('textarea[data-w],input,select'))); };   /* 쓰는 중·창이 열린 중이면 다시 그리지 않고 잠시 뒤 */
function sesOther() {   /* 10-25c 사용자 '진행중인 테스트 이런건 실시간 연동' — 다른 기기의 회차(num.rs) → 이 화면(평가·가리기·자리) · 그 기기에서 회차를 끝냈으면 새 회차 */
  if (S.app !== 'rev' || !S.root || !document.getElementById('numv') || RV.sj !== S.sj) return;
  if (busyHere() || RV.sum) { rsT = setTimeout(sesOther, 3000); return; }   /* 회차 정리 화면을 보는 중이면 그 화면을 덮지 않음(거기서 새 회차를 고르면 그 회차가 더 최근이라 다른 기기도 따라옴) */
  const sid0 = RV.ses && RV.ses.sid, s = H.LS.get(sesK(), null);
  if (!s || !s.sid) { if (!sid0) return; RV.ses = null; RV.dr = null; delete RV.drm[S.sj]; H.toast('다른 기기에서 이 회차를 끝냈어요 — 새 회차로 이어서', { id: 'nmrs' }); }
  else { if (RV.ses && s.sid === sid0 && JSON.stringify(s) === JSON.stringify(RV.ses)) return; sesLoad(); if (s.sid !== sid0) H.toast('다른 기기에서 진행한 회차로 맞췄어요', { id: 'nmrs' }); }
  const p = S.cfg.view === 'card' ? null : posNow(); revRender(p ? { pos: p } : {});
}
function idxOther() { if (!S.root || !document.getElementById('numv')) return; if (busyHere()) { rsT = setTimeout(idxOther, 3000); return; } S.lecs = lectures(S.sj, S.seed); render({ pos: S.cfg.view === 'card' && S.app === 'rev' ? null : posNow() }); }
function revOther() {
  const ids = [...RQ]; RQ.clear(); if (S.app !== 'rev' || !S.root || !document.getElementById('numv') || S.sj !== RV.sj) return;
  if (S.cfg.view === 'card') { const ae = document.activeElement; if (!S.ed && !RV.sum && !(ae && ae.closest && ae.closest('.nm-cr')) && RV.ses && ids.includes(RV.ses.cur)) cardPaint(); refreshCounts(); return; }
  for (const id of ids) {
    const a = artOf(id); if (!a) continue;
    const pm = a.querySelector('.nm-rf .nm-pm'); if (pm) pm.outerHTML = pmHTML(prevMark(id));
    const r = rOf(id), hn = hLive(r).length, hb = a.querySelector('.nm-rf [data-ract=hist]'); if (hb) hb.textContent = '이력' + (hn ? ' ' + hn : '');
    const hp = a.querySelector('[data-hist]'); if (hp) hp.outerHTML = histHTML(id);
  }
  refreshCounts();
}
function syncOther() {
  const ids = [...SQ]; SQ.clear(); if (!S.root || !document.getElementById('numv')) return;
  let added = false, moved = false; const re = [];
  for (const id of ids) {
    if (S.ed && S.ed.it.id === id) { S.ed.it.stale = 1; H.toast('다른 창에서 지금 고치는 문제를 바꿨어요 — 지금 고치는 칸만 이 글로 저장하고, 나머지 칸은 그 창의 글로 맞춰요', { level: 'result', id: 'nmother' }); continue; }
    let r = null; try { const v = sGet(keyI(S.sj, id)); r = v ? JSON.parse(v) : null; } catch (_) {}
    const it = S.by.get(id), o0 = it ? it.o + '|' + it.lec : '';
    if (it && it.kind === 'seed') { Object.assign(it, mkSeed(S.sj, it.base, r, it.oi, S.seed), { _t: null, _ty: null, _k: null, _qd: null }); re.push(it); }
    else if (r) { const n = mkRec(S.sj, r); if (it) { Object.assign(it, n, { _t: null, _ty: null, _k: null, _qd: null }); re.push(it); } else { S.items.push(n); S.by.set(n.id, n); added = true; } }
    if (it && o0 !== it.o + '|' + it.lec) moved = true;   /* 다른 창에서 순서(o)·강의를 바꿈 → 이 창도 순서를 다시 */
  }
  if (added || re.length > 20 || (moved && !S.ed && S.app !== 'rev')) { if (!S.ed) render({ pos: topItem() }); return; }
  re.forEach(rerenderItem); applyFilter();
}
function flush() { try { draftKeep(true); } catch (e) {} if (S.ed) edSave(); try { if (S.app === 'rev') { drSave(); sesSave(); } posSave(); } catch (e) {} }
function leave() { if (!S.root) return; unpin(); try { pvToggle(false); } catch (e) {} if (DG.s) dragEnd(); try { draftKeep(); } catch (e) {} try { endEdit(true); formEnd(); if (S.app === 'rev') { drSave(); sesSave(); } posSave(); } catch (e) {} S.posOK = false; menuClose(); dlgClose(); palClose(); tbWatch(false); printClean(); S.fp = false; S.vo = false; S.drawer = false; document.body.classList.remove('v-num'); S.root = null; }
async function open(root, o, host) {
  H = host; S.app = o.rev ? 'rev' : 'make'; css(); bind(); cfg(); S.root = root; if (!root._nmcp) { root.addEventListener('copy', numCopy); root._nmcp = 1; } document.body.classList.add('v-num');
  if (S.app === 'rev' && o.fresh && S.cfg.view !== 'scroll') { S.cfg.view = 'scroll'; cfgSave(); RV.face = 0; RV.sum = false; }   /* 허브 홈·메뉴에서 들어오면 늘 스크롤 복습부터(새로고침·뒤로·화면 안 바꾸기는 마지막 방식 그대로) */
  S.drawer = false; S.fp = false; S.vo = false; S.curLec = null; S.shuf = null; S.posOK = false;
  root.innerHTML = ''; frame(); $('.nm-main', root).innerHTML = '<div class="nm-prog">넘버링 불러오는 중…</div>';
  if (H.xsReady) { const xr = await H.xsReady(); if (S.root !== root) return; if (xr && xr.lost) { $('.nm-main', root).innerHTML = '<div class="nm-prog">⚠ 넘버링 기록이 든 기기 저장소(IndexedDB)를 읽지 못했어요 — 기록은 기기에 그대로 있어요. 새로고침해 주세요.</div>'; return; } }   /* 10-15 옮긴 넘버링 기록(기기 저장소)을 다 읽은 뒤에 그림 · 못 읽으면 아무것도 쓰지 않음 */
  await index();
  const subs = subjects(), has = new Set(); for (const k of sKeys('num.i.')) { const m = /^num\.i\.([^.]+)\./.exec(k); if (m) has.add(m[1]); }
  const lsj = S.cfg.sj || (S.app === 'rev' ? S.mkc.sj : S.rvc.sj);
  let sj = o.sj && subs.some(s => s.id === o.sj) ? o.sj : (lsj && subs.some(s => s.id === lsj) ? lsj : (subs.find(s => has.has(s.id)) || subs.find(s => s.seed) || subs[0]).id);   /* 주소 → 마지막 과목 → 문제가 있는 과목 → 첫 과목 */
  if (S.root !== root) return;
  S.sj = sj; S.cfg.sj = sj; cfgSave(); if (H.onSubj) H.onSubj(sj, S.app === 'rev');
  await loadSubject(sj);
  if (S.root !== root) return;
  if (S.cfg.f.lec && !S.lecs.some(l => l.k === S.cfg.f.lec) && S.cfg.f.lec !== '__none') S.cfg.f.lec = '';
  S.sjc = sjCounts(); if (S.app === 'rev') { RV.sj = ''; revEnter(); }
  H.histSet(hst(), hpath(sj), !!o.push); appTitle();
  const np = o.npos && o.npos.id && S.by.has(o.npos.id) && !(S.app === 'rev' && S.cfg.view === 'card') ? o.npos : null; S.npos = null;   /* JB 문제에서 돌아옴 = 떠난 그 문제 자리로 */
  if (np) { render({ pos: np, hl: np.id }); return; }
  if (o.find && S.app !== 'rev') {   /* 10-22d JBL 카드 '✎ 넘버링' — 그 문제 자리로(없으면 하나 넣고) */
    let it = findSrc(o.find); const was = it && !it.del;
    if (!was) it = addOne(sj, o.find);
    if (it) { if (it.del) { it.del = false; touch(it); put(it); }
      if (S.cfg.f.lec && S.cfg.f.lec !== (lecKeys().has(it.lec) ? it.lec : '')) { S.cfg.f.lec = ''; cfgSave(); }
      render({ pos: { id: it.id, off: Math.round(innerHeight * 0.22) }, hl: it.id });
      if (!was) H.toast(it._added === 'link' ? '같은 넘버링 문제에 이 출처를 이었어요 — 그 문제로 왔어요(다르면 겹침 검토에서 떼어 낼 수 있어요)' : it._added === 'ask' ? '비슷한 넘버링 문제가 있어 따로 넣었어요 — 같은 문제면 겹침 검토에서 합치세요' : '이 문제를 넘버링에 넣었어요 — 스토리를 바로 써 보세요', { level: 'result', id: 'nmone', action: it._added === 'ask' || it._added === 'link' ? { label: '겹침 검토', fn: () => ovBox({ id: it.id }) } : null });
      delete it._added; return; }
    H.toast('이 문제를 넘버링에서 찾지 못했어요');
  }
  const hasL = o.lec && (lecCounts()[o.lec] || 0) > 0;   /* 10-22d 강의 탭 '✎ 넘버링' — 그 강의 묶음으로(없으면 불러오기 안내) */
  if (hasL && S.cfg.f.lec && S.cfg.f.lec !== o.lec) { S.cfg.f.lec = ''; cfgSave(); }
  render({ pos: o.y != null || o.lec ? null : H.LS.get(posKey(sj), null), y: o.y, resume: o.y == null && !o.lec, lec: hasL ? o.lec : '' });
  if (o.lec && !hasL) H.toast('이 강의는 아직 넘버링 문제가 없어요', { level: 'result', id: 'nmlec', action: { label: '이 강의 문제 불러오기', fn: () => importDlg({ lec: o.lec }) } });
}
window.JBLNUM = { open, leave, flush, side, _jbList: jbList, _imp: importDlg, _ovBox: ovBox, _dupOf: dupOf, _qKey: qKey, _aiParse: aiParse, _toText: toText, _hsh: hsh, _printHTML: printHTML, state: () => Object.assign(S.app === 'rev' ? { num: 1, rev: 1, sj: S.sj } : { num: 1, sj: S.sj }, S.npos ? { npos: S.npos } : {}),   /* npos = JB 문제로 가기 전 이 문제(뒤로·↩ 돌아가기 = 그 문제로) */ _S: S, _RV: RV, _app: a => appSet(a), _H: () => H, _qType: qType, _sanitize: sanitize, _plain: plain, _qKey: qKey, _qDisp: qDisp, _put: put };
})();
