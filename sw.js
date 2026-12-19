// Lyntjies offline cache.
// - The page itself: try the network first (fresh version), but if it doesn't answer within 3 seconds or there's
//   no signal, open the copy stored on the device. So a good network always gets the newest app, a bad one still opens fast.
// - Fonts, icons and recorded clips: served from the device straight away, refreshed in the background.
// Every network fetch skips the browser's HTTP cache, so updates are never held back by it.
const CACHE='lyntjies-v15';
const CORE=['./','index.html','manifest.webmanifest','icon-512.png','apple-touch-icon.png','fonts/fonts.css','fonts/andika-700.woff2','fonts/fredoka.woff2','audio/clips.json'];
const fresh=u=>fetch(u,{cache:'no-store'});
self.addEventListener('install',e=>{e.waitUntil((async()=>{
  const c=await caches.open(CACHE);
  for(const u of CORE){try{const r=await fresh(u);if(r.ok)await c.put(u,r)}catch(err){}}
  try{const l=await (await fresh('audio/clips.json')).json();for(const f of l){try{const r=await fresh('audio/'+f);if(r.ok)await c.put('audio/'+f,r)}catch(err){}}}catch(err){}
  await self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==CACHE)await caches.delete(k);await self.clients.claim()})())});
self.addEventListener('fetch',e=>{
  const req=e.request,u=new URL(req.url);if(req.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('/version.txt'))return;
  const isPage=req.mode==='navigate'||u.pathname.endsWith('/')||u.pathname.endsWith('/index.html');
  const key=isPage?'index.html':u.pathname.replace(/^.*?\/lyntjies\//,'').replace(/^\//,'');
  e.respondWith((async()=>{
    const c=await caches.open(CACHE);
    const net=fresh(u.pathname).then(async r=>{if(r.ok){await c.put(key,r.clone());
      if(key==='audio/clips.json'){try{const l=await r.clone().json();for(const f of l){if(!await c.match('audio/'+f)){const a=await fresh('audio/'+f);if(a.ok)await c.put('audio/'+f,a)}}}catch(err){}}}return r});
    const hit=await c.match(key);
    if(isPage){
      const timeout=new Promise(res=>setTimeout(()=>res(null),3000));
      try{const r=await Promise.race([net,timeout]);if(r&&r.ok)return r}catch(err){}
      if(hit){e.waitUntil(net.catch(()=>{}));return hit}
      try{return await net}catch(err){return Response.error()}
    }
    if(hit){e.waitUntil(net.catch(()=>{}));return hit}
    try{return await net}catch(err){return Response.error()}
  })());
});
