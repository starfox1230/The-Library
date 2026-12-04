/* Only this app's static assets are cached. The ledger stays in localStorage. */
const CACHE = 'afterglow-static-v32';
const ASSETS = ['./', 'index.html', 'style.css?v=25', 'engine.js?v=32', 'interaction.js?v=17', 'haptics.js?v=17', 'gestures.js?v=32', 'haptic-editor.js?v=17', 'theme.js?v=17', 'theme.css?v=29', 'app.js?v=32', 'cues.js?v=32', 'alerts.js?v=32', 'alarm.wav', 'start-808.wav?v=29', 'icon.svg', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable.png', 'site.webmanifest'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(ASSETS.map(asset => new Request(new URL(asset, self.registration.scope), {cache:'reload'})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('afterglow-static-') && key !== CACHE).map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || !url.href.startsWith(self.registration.scope)) return;
  // Network first prevents a stale cached UI after a GitHub Pages update.
  event.respondWith(fetch(event.request, {cache:'no-cache'}).then(response => {
    if (response.ok && ASSETS.some(asset => new URL(asset, self.registration.scope).pathname === url.pathname)) {
      const copy = response.clone();
      event.waitUntil(caches.open(CACHE).then(cache => cache.put(event.request, copy)));
    }
    return response;
  }).catch(async () => (await caches.match(event.request)) || (event.request.mode === 'navigate' ? await caches.match(new URL('index.html', self.registration.scope)) : Response.error())));
});
