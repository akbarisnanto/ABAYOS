// Service worker ABAYOS: hanya meng-cache shell statis (HTML/JS/CSS/
// ikon/manifest) agar aplikasi bisa dipasang sebagai PWA dan terbuka
// saat jaringan putus sebentar. API dan data sensitif TIDAK PERNAH
// di-cache: semua /api/* selalu langsung ke jaringan.
// Naikkan versi cache ini setiap rilis agar shell lama dibersihkan.
const CACHE = "abayos-shell-v0.8.7";
const SHELL = [
  "/",
  "/static/app.js",
  "/static/style.css",
  "/static/montserrat-latin.woff2",
  "/static/montserrat-latin-ext.woff2",
  "/manifest.webmanifest",
  "/static/icon-192.png",
  "/static/icon-512.png",
  "/static/icon-maskable-512.png"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  // Hanya GET satu origin; API selalu jaringan (tanpa cache).
  if (event.request.method !== "GET" || url.origin !== self.location.origin
      || url.pathname.startsWith("/api/")) {
    return;
  }
  const isShell = SHELL.includes(url.pathname)
    || event.request.mode === "navigate";
  if (!isShell) return;
  // Network-first: shell terbaru selalu diambil bila server terjangkau,
  // cache hanya cadangan saat offline. Ikon stale-while-revalidate:
  // tampil dari cache, lalu diperbarui di latar agar tidak basi selamanya.
  if (url.pathname.endsWith(".png")) {
    event.respondWith(
      caches.match(event.request).then(hit => {
        const refresh = fetch(event.request).then(response => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE).then(cache => cache.put(event.request, copy));
          }
          return response;
        }).catch(() => hit);
        return hit || refresh;
      }));
    return;
  }
  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE).then(cache => cache.put(event.request, copy));
        }
        return response;
      })
      .catch(() => caches.match(event.request)
        .then(hit => hit || caches.match("/")))
  );
});
