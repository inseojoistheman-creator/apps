const C='faith-v3';
self.addEventListener('install',e=>{self.skipWaiting()});
// 같은 주소에 다른 앱도 산다. 이 앱의 옛 저장분만 지운다
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('faith-')&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
e.respondWith(fetch(r).then(res=>{if(res&&res.ok)caches.open(C).then(c=>c.put(r,res.clone()));return res}).catch(()=>caches.match(r)))});
