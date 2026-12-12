const C="ever-after-v8";const SHELL=["./","./index.html","./manifest.webmanifest","./room-bg.webp","./room-beach.webp","./room-tokyo.webp","./room-forest.webp","./room-paris.webp","./ever.webp","./dev.webp","./bulb-logo.webp","./icon-192.png","./icon-512.png","./pic-working.webp","./pic-teal.webp","./pic-crystal.webp","./pic-closeup.webp","./pic-star.webp","./pic-dance.webp","./pic-dark.webp"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);
 if(u.pathname.includes("ever-signal")||u.pathname.includes("ever-status"))return;
 e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})))});
