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
let busy=false,again=false,timer=null,state='';
function show(){if(!btn)return;
  if(!online){btn.textContent='☁';btn.className='off';btn.title='동기화는 사이트 주소(https)로 열었을 때만 됩니다';return}
  if(!code()){btn.textContent='☁';btn.className='off';btn.title='눌러서 동기화 코드 넣기';return}
  btn.textContent=state==='ok'?'☁✓':state==='err'?'☁!':'☁…';btn.className=state==='ok'?'ok':state==='err'?'err':'';
  btn.title=state==='err'?'동기화 실패 — 인터넷 연결 확인 · 눌러서 다시':'기기 동기화 켜짐 — 눌러서 코드 보기·바꾸기'}
function schedule(){if(!online||!code())return;clearTimeout(timer);timer=setTimeout(sync,1200)}
async function sync(){if(!online||!code()){show();return}if(busy){again=true;return}busy=true;state=state||'';show();
  try{const r=await fetch(EP+'?k='+encodeURIComponent(code()),{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({log}),cache:'no-store'});
    if(!r.ok)throw new Error('HTTP '+r.status);const j=await r.json();if(merge(j.log))apply();state='ok'}
  catch(e){state='err'}
  busy=false;show();if(again){again=false;sync()}}
window.__qzSaved=()=>{if(record())schedule()};
record();
btn&&btn.addEventListener('click',e=>{e.stopPropagation();btn.blur();
  if(!online){Q.toast('동기화는 사이트 주소(https)로 열었을 때만 됩니다');return}
  const sug=code()||Array.from(crypto.getRandomValues(new Uint8Array(9)),b=>'abcdefghjkmnpqrstuvwxyz23456789'[b%31]).join('');
  const v=prompt('기기 동기화 코드\n컴퓨터·휴대폰에 같은 코드를 넣으면 앎·애매·모름·별표가 사이트에 함께 저장됩니다.\n(영문·숫자 8~64자 · 남이 짐작하기 어렵게 · 비우면 동기화 끔)',sug);
  if(v===null)return;const t=v.trim();
  if(!t){localStorage.removeItem(CK);state='';show();Q.toast('동기화 끔(이 기기 기록은 그대로)');return}
  if(!/^[A-Za-z0-9_-]{8,64}$/.test(t)){Q.toast('코드는 영문·숫자 8자 이상');return}
  const changed=t!==code();localStorage.setItem(CK,t);state='';sync().then(()=>Q.toast(state==='ok'?(changed?'☁ 동기화 연결됨':'☁ 동기화 완료'):'☁ 동기화 실패 — 인터넷 확인'))});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')sync()});
addEventListener('online',()=>sync());
setInterval(()=>{if(document.visibilityState==='visible')sync()},45000);
show();sync();
})();
