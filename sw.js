// Lyntjies offline cache. Everything the app needs (page, fonts, icons, recorded clips) is stored on the
// device at first visit and served from there, so the app opens and plays instantly even with a bad network.
// Fresh copies are fetched in the background and used from the next launch.
const CACHE='lyntjies-v2';
const CORE=['./','index.html','manifest.webmanifest','icon-512.png','apple-touch-icon.png','fonts/fonts.css','fonts/andika-700.woff2','fonts/fredoka.woff2','audio/clips.json'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{
  const c=await caches.open(CACHE);await c.addAll(CORE);
  try{const l=await (await fetch('audio/clips.json',{cache:'no-store'})).json();await c.addAll(l.map(f=>'audio/'+f))}catch(err){}
  self.skipWaiting()})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==CACHE)await caches.delete(k);await self.clients.claim()})())});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith((async()=>{
    const c=await caches.open(CACHE),hit=await c.match(e.request,{ignoreSearch:true});
    const net=fetch(e.request).then(async r=>{if(r.ok){await c.put(e.request,r.clone());
      if(u.pathname.endsWith('/audio/clips.json')){try{const l=await r.clone().json();for(const f of l){const q='audio/'+f;if(!await c.match(q))c.add(q).catch(()=>{})}}catch(err){}}}return r});
    if(hit){e.waitUntil(net.catch(()=>{}));return hit}
    try{return await net}catch(err){return (await c.match('index.html'))||Response.error()}
  })());
});
