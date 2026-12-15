// Keeps the app working with no signal. Bump VERSION when you change index.html or other app files.
const VERSION = 'pokemon-inventory-v3';
const IMAGES = 'pokemon-inventory-images';
const FILES = ['./', './index.html', './zxing.min.js', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== IMAGES).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function networkFirst(req, key) {
  return fetch(req).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(key || req, copy)); }
    return res;
  }).catch(() => caches.match(key || req, {ignoreSearch: true}));
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // product photos from TCGplayer: keep a copy so thumbnails show offline
  if (url.hostname === 'tcgplayer-cdn.tcgplayer.com') {
    e.respondWith(caches.open(IMAGES).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok || res.type === 'opaque') c.put(req, res.clone());
      return res;
    }))));
    return;
  }
  if (url.origin !== location.origin) return;           // barcode relay etc.: straight to the network

  if (req.mode === 'navigate') { e.respondWith(networkFirst(req, './index.html')); return; }
  if (url.pathname.endsWith('/data/sealed.json')) { e.respondWith(networkFirst(req, './data/sealed.json')); return; }
  e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req)));
});
