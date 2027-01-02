const CACHE = 'copilot-v10';
const FILES = ['/index.html', '/manifest.json', '/sw.js'];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  // API calls & non-GET requests — always network, never cache
  if (e.request.method !== 'GET' ||
      e.request.url.includes('api.deepgram.com') ||
      e.request.url.includes('api.groq.com') ||
      e.request.url.includes('api.cerebras.ai') ||
      e.request.url.includes('api.cloudflare.com') ||
      e.request.url.includes('generativelanguage.googleapis.com') ||
      e.request.url.includes('integrate.api.nvidia.com')) {
    e.respondWith(fetch(e.request));
    return;
  }
  // App files — network first, cache fallback (always gets latest on refresh)
  e.respondWith(
    fetch(e.request)
      .then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request))
  );
});
