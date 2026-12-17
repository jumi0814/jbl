// 기기 동기화(12-17): 앎·애매·모름·별표를 사이트(Netlify Functions + Blobs)에 저장 — 같은 동기화 코드를 넣은 기기끼리 공유.
// 기록은 항목마다 [바꾼 시각, 값] — 두 기기가 따로 바꿔도 항목별로 더 늦은 쪽이 남는다(서버도 같은 규칙으로 합침).
(function(){
const Q=window.__qz;if(!Q)return;
const EP='/api/state',LK='opq.sync.log',CK='opq.sync.code',SK='opq.sync.snap';
const btn=document.getElementById('qz-sync');
const online=/^https?:$/.test(location.protocol);
let log={},snap=null;
try{log=JSON.parse(localStorage.getItem(LK)||'{}')||{}}catch(e){}
try{snap=JSON.parse(localStorage.getItem(SK)||'null')}catch(e){}
const code=()=>localStorage.getItem(CK)||'';
function cur(){const s=Q.st(),o={};for(const[k,v]of Object.entries(s.marks||{}))if(v)o['m:'+k]=v;for(const[k,v]of Object.entries(s.stars||{}))if(v)o['s:'+k]=1;return o}
function persist(){try{localStorage.setItem(LK,JSON.stringify(log));localStorage.setItem(SK,JSON.stringify(snap))}catch(e){}}
function record(){const c=cur();
  if(!snap){for(const[k,v]of Object.entries(c))if(!log[k])log[k]=[1,v];snap=c;persist();return true}   // 처음: 지금 기록을 '아주 옛날'로 심음(다른 기기의 새 표시가 이김)
  let ch=false;const now=Date.now();
  for(const k of new Set([...Object.keys(c),...Object.keys(snap)])){const a=c[k]??null,b=snap[k]??null;if(a!==b){log[k]=[now,a];ch=true}}
  snap=c;persist();return ch}
function newer(e,l){return !l||e[0]>l[0]||(e[0]===l[0]&&String(e[1])>String(l[1]))}
function merge(r){let ch=false;for(const[k,e]of Object.entries(r||{})){if(Array.isArray(e)&&newer(e,log[k])){log[k]=e;ch=true}}return ch}
function apply(){const s=Q.st(),m={},t={};
  for(const[k,e]of Object.entries(log)){const v=e[1];if(v==null)continue;if(k.startsWith('m:'))m[k.slice(2)]=v;else if(k.startsWith('s:'))t[k.slice(2)]=1}
  for(const k of Object.keys(s.marks))delete s.marks[k];Object.assign(s.marks,m);
  for(const k of Object.keys(s.stars))delete s.stars[k];Object.assign(s.stars,t);
  snap=cur();persist();Q.paint();Q.renderSP()}
let busy=null,again=false,timer=null,state='',why='',retry=0;
const host=location.host;
function show(){if(!btn)return;
  if(!online){btn.textContent='☁';btn.className='off';btn.title='동기화는 사이트 주소(https)로 열었을 때만 됩니다';return}
  if(!code()){btn.textContent='☁';btn.className='off';btn.title='눌러서 동기화 코드 넣기';return}
  btn.textContent=state==='ok'?'☁✓':state==='err'?'☁!':'☁…';btn.className=state==='ok'?'ok':state==='err'?'err':'';
  btn.title=state==='err'?'동기화 실패 — '+why+' · 눌러서 다시':'기기 동기화 켜짐 — 눌러서 코드 보기·바꾸기'}
function schedule(){if(!online||!code())return;clearTimeout(timer);timer=setTimeout(sync,1200)}
// 실패 까닭을 사람 말로(12-17 아이폰 '실패' — 원인을 보이게)
function reason(e){const m=String(e&&e.message||e);
  if(/^HTTP (404|405)/.test(m))return '이 주소('+host+')엔 저장 기능이 없어요 — 컴퓨터에서 ☁✓ 뜨는 주소와 똑같은 주소로 여세요';
  if(/^HTTP 400/.test(m))return '코드 형식 오류 — 영문·숫자만 8자 이상';
  if(/^HTTP 5/.test(m))return '서버 일시 오류('+m.slice(5)+') — 잠시 뒤 자동 재시도';
  if(/^BADJSON/.test(m))return '이 주소('+host+')의 응답이 저장 기능이 아님 — 컴퓨터와 같은 주소로 여세요';
  return '인터넷 연결 안 됨 또는 막힘('+m.slice(0,60)+')'}
async function once(){
  let r;try{r=await fetch(EP+'?k='+encodeURIComponent(code())+'&t='+Date.now(),{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({log}),cache:'no-store',credentials:'same-origin'})}
  catch(e){throw new Error('NET '+(e&&e.message||e))}
  if(!r.ok)throw new Error('HTTP '+r.status);
  let j;try{j=await r.json()}catch(e){throw new Error('BADJSON')}
  if(!j||typeof j.log!=='object')throw new Error('BADJSON');
  if(merge(j.log)){try{apply()}catch(e){console.warn('opq sync apply',e);snap=cur();persist()}}   // 화면 다시 그리기 오류는 동기화 실패가 아님
}
function sync(){if(!online||!code()){show();return Promise.resolve()}
  if(busy){again=true;return busy}
  busy=(async()=>{if(state!=='ok')state='';show();
    try{await once();state='ok';why='';retry=0}
    catch(e){why=reason(e);
      if(/^NET|^HTTP 5/.test(e.message)&&retry<2){retry++;await new Promise(r=>setTimeout(r,1500*retry));try{await once();state='ok';why='';retry=0}catch(e2){state='err';why=reason(e2)}}
      else state='err'}
    show()})();
  return busy.then(()=>{busy=null;if(again){again=false;return sync()}})}
window.__qzSaved=()=>{if(record())schedule()};
record();
btn&&btn.addEventListener('click',e=>{e.stopPropagation();btn.blur();
  if(!online){Q.toast('동기화는 사이트 주소(https)로 열었을 때만 됩니다 — 지금은 파일로 열려 있어요');return}
  if(state==='err'&&code()){Q.toast('☁ 다시 시도 중…');retry=0;sync().then(()=>Q.toast(state==='ok'?'☁ 동기화 완료':'☁ 실패: '+why));return}
  const sug=code()||Array.from(crypto.getRandomValues(new Uint8Array(9)),b=>'abcdefghjkmnpqrstuvwxyz23456789'[b%31]).join('');
  const v=prompt('기기 동기화 코드\n컴퓨터·휴대폰에 같은 코드를 넣으면 앎·애매·모름·별표가 사이트에 함께 저장됩니다.\n(영문·숫자 8~64자 · 대소문자 구분 · 비우면 동기화 끔)\n지금 주소: '+host,sug);
  if(v===null)return;const t=v.replace(/\s+/g,'');
  if(!t){localStorage.removeItem(CK);state='';show();Q.toast('동기화 끔(이 기기 기록은 그대로)');return}
  if(!/^[A-Za-z0-9_-]{8,64}$/.test(t)){Q.toast('코드는 영문·숫자 8자 이상 (한글·특수문자 안 됨)');return}
  const changed=t!==code();localStorage.setItem(CK,t);state='';retry=0;sync().then(()=>Q.toast(state==='ok'?(changed?'☁ 동기화 연결됨':'☁ 동기화 완료'):'☁ 실패: '+why))});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')sync()});
addEventListener('online',()=>sync());
setInterval(()=>{if(document.visibilityState==='visible')sync()},45000);
show();sync();
})();
