// 사진 퀴즈 기기 동기화 — POST /api/state?k=<동기화 코드>  body {log:{"m:Q01":[시각, "o"|"m"|"x"|null], "s:Q01":[시각, 1|null]}}
// 저장소 = Netlify Blobs(사이트에 딸린 저장 공간). 코드는 SHA-256으로만 저장(원래 글자를 남기지 않음).
import { getStore } from '@netlify/blobs';

const KEY = /^[ms]:[A-Za-z0-9_-]{1,12}$/;
const newer = (e, l) => !l || e[0] > l[0] || (e[0] === l[0] && String(e[1]) > String(l[1]));

export function mergeLog(cur, inc) {
  let n = 0;
  for (const [k, e] of Object.entries(inc || {})) {
    if (n++ > 5000) break;
    if (!KEY.test(k) || !Array.isArray(e) || e.length !== 2 || typeof e[0] !== 'number') continue;
    const v = e[1];
    if (!(v === null || v === 1 || (typeof v === 'string' && v.length <= 4))) continue;
    if (newer(e, cur[k])) cur[k] = [e[0], v];
  }
  return cur;
}

async function hash(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode('opq|' + s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
}

export default async (req) => {
  const k = new URL(req.url).searchParams.get('k') || '';
  if (!/^[A-Za-z0-9_-]{8,64}$/.test(k)) return new Response('bad code', { status: 400 });
  const store = getStore('opq-sync');
  const id = await hash(k);
  const cur = (await store.get(id, { type: 'json' })) || { log: {} };
  if (req.method === 'POST') {
    let body;
    try { body = await req.json(); } catch { return new Response('bad json', { status: 400 }); }
    mergeLog(cur.log, body && body.log);
    cur.at = Date.now();
    await store.setJSON(id, cur);
  } else if (req.method !== 'GET') return new Response('method', { status: 405 });
  return Response.json({ log: cur.log }, { headers: { 'cache-control': 'no-store' } });
};

export const config = { path: '/api/state' };
