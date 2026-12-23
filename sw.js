var V = 'hitori-mahjong-ea022fb2';
var FILES = ['./', './manifest.json', './icon-180.png', './icon-512.png'];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(V).then(function (c) {
    return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); }));
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (k) {
    return Promise.all(k.map(function (n) { return n !== V && (n.indexOf('hitori-mahjong-') === 0 || /^mahjong-[0-9a-f]{8}$/.test(n)) ? caches.delete(n) : null; /* 自分の古い保存分だけ消す */ }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.open(V).then(function (c) {
    return c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true });
  }).then(function (r) { return r || fetch(e.request); }));
});
