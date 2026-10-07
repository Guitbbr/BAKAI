// Only a generic offline page is cached. Never cache CVs, API responses or decisions.
self.addEventListener('install',e=>e.waitUntil(caches.open('bakai-safe-shell-v1').then(c=>c.add('/offline.html'))));
self.addEventListener('fetch',e=>{if(e.request.mode==='navigate')e.respondWith(fetch(e.request).catch(()=>caches.match('/offline.html')))});
