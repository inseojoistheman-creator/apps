const C='peoplehub-2';
self.addEventListener('install',e=>{self.skipWaiting()});
// 같은 주소에 다른 앱도 산다. 이 허브의 옛 저장분만 지운다
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('peoplehub-')&&k!==C).map(k=>caches.delete(k)))).then(leaveHubV1).catch(()=>{}).then(()=>self.clients.claim()))});
// 옛 hub-v1은 여러 허브가 같이 쓰던 저장분이다. 내 폴더 것만 옮겨 오고, 남은 것이 없을 때만 통째로 지운다
async function leaveHubV1(){
  if(!await caches.has('hub-v1'))return;
  const old=await caches.open('hub-v1'),my=await caches.open(C),home=new URL('./',location).href;
  for(const r of await old.keys())if(r.url.startsWith(home)){if(!await my.match(r))await my.put(r,await old.match(r));await old.delete(r)}
  if(!(await old.keys()).length)await caches.delete('hub-v1');
}
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
e.respondWith(fetch(r).then(res=>{if(res&&res.ok)caches.open(C).then(c=>c.put(r,res.clone()));return res}).catch(()=>caches.match(r)))});
