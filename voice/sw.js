// 허브 화면만 맡는다. 발성실과 탑라인은 저마다 자기 저장분을 갖고 있다
const C='voicehub-2', CORE=['./','./index.html','./manifest.json','./icon-180.png','./icon-512.png'];
self.addEventListener('install',e=>{ e.waitUntil((async()=>{ const c=await caches.open(C); await Promise.all(CORE.map(u=>c.add(new Request(u,{cache:'reload'})).catch(()=>{}))); await self.skipWaiting(); })()); });
// 같은 주소에 다른 앱도 산다. 이 허브의 옛 저장분만 지운다
self.addEventListener('activate',e=>{ e.waitUntil((async()=>{ for(const k of await caches.keys()) if(k.startsWith('voicehub-')&&k!==C) await caches.delete(k); await leaveHubV1().catch(()=>{}); await self.clients.claim(); })()); });
// 전에는 다른 허브들과 hub-v1을 같이 썼다. 내 폴더 것만 치우고, 남은 것이 없을 때만 통째로 지운다
async function leaveHubV1(){ if(!await caches.has('hub-v1')) return; const old=await caches.open('hub-v1'), home=new URL('./',location).href; for(const r of await old.keys()) if(r.url.startsWith(home)) await old.delete(r); if(!(await old.keys()).length) await caches.delete('hub-v1'); }
self.addEventListener('fetch',e=>{ const q=e.request, u=new URL(q.url); if(q.method!=='GET'||u.origin!==location.origin||!u.pathname.startsWith(new URL('./',location).pathname)) return;
  e.respondWith((async()=>{ const c=await caches.open(C), key=q.mode==='navigate'?'./index.html':q, net=fetch(q).then(r=>{ if(r&&r.ok) c.put(key,r.clone()); return r; }); try{ return await Promise.race([net,new Promise((_,n)=>setTimeout(n,3500,'느림'))]); }catch(x){ const h=await c.match(key,{ignoreSearch:true}); if(h){ net.catch(()=>{}); return h; } return net; } })()); });
