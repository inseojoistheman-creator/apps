// 앱 화면은 판마다 새로 받고, 악기 소리(s/)는 판이 올라가도 다시 받지 않는다
const CACHE="topline-v12", SND="topline-s1", CORE=["./","index.html","icon.png","icon-512.png","manifest.json"];
const isSnd=u=>u.origin===location.origin&&/\/beat\/s\//.test(u.pathname);
self.addEventListener("install",e=>{ e.waitUntil((async()=>{ const c=await caches.open(CACHE); for(const u of CORE){ try{ await c.add(new Request(u,{cache:"reload"})); }catch(err){} }
  try{ const s=await caches.open(SND); for(const k of await caches.keys()){ if(!/^topline-v/.test(k)||k===CACHE) continue; const old=await caches.open(k); for(const r of await old.keys()){ if(isSnd(new URL(r.url))&&!(await s.match(r))){ const res=await old.match(r); if(res) await s.put(r,res); } } } }catch(err){}
  self.skipWaiting(); })()); });
self.addEventListener("activate",e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith("topline-")&&k!==CACHE&&k!==SND).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
const first=(req,name)=>caches.open(name).then(async c=>{ const hit=await c.match(req,{ignoreSearch:true}); if(hit) return hit; const res=await fetch(req); if(res&&(res.ok||res.type==="opaque")) c.put(req,res.clone()); return res; });
self.addEventListener("fetch",e=>{ const req=e.request; if(req.method!=="GET") return; const u=new URL(req.url);
  if(isSnd(u)) return e.respondWith(first(req,SND));
  if(/(^|\.)fonts\.(googleapis|gstatic)\.com$/.test(u.host)) return e.respondWith(first(req,CACHE));
  if(u.origin!==location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c=>{ const hit=await c.match(req,{ignoreSearch:true})||(req.mode==="navigate"?await c.match("index.html"):null);
    const net=fetch(req).then(res=>{ if(res&&res.ok) c.put(req,res.clone()); return res; });
    if(!hit) return net; net.catch(()=>{});
    // 새 판이 있으면 새 판을, 인터넷이 느리거나 없으면 갖고 있던 판을 연다
    if(req.mode==="navigate") return Promise.race([net.catch(()=>hit),new Promise(r=>setTimeout(()=>r(hit),3500))]);
    return hit; })); });
