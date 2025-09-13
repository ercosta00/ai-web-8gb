// Cache “lungo nome”, aumenta la versione per forzare update
const CACHE_NAME = "aiweb-cache-v5";
const ASSETS = [
  "/", "/index.html", "/styles.css", "/app.js",
  "/manifest.webmanifest",
  "/assets/logo.png",
  "/assets/banner.png"
];

// Install: pre-cache asset principali
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

// Activate: elimina vecchie cache
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.map(k => (k !== CACHE_NAME ? caches.delete(k) : null)))
    ).then(() => self.clients.claim())
  );
});

// Fetch: cache-first con fallback rete + caching dinamico GET
self.addEventListener("fetch", (event) => {
  const req = event.request;
  event.respondWith(
    caches.match(req).then(cached => {
      if (cached) return cached;
      return fetch(req).then(res => {
        if (req.method === "GET" && res.ok) {
          const clone = res.clone();
          caches.open(CACHE_NAME).then(c => c.put(req, clone));
        }
        return res;
      }).catch(() => {
        // Fallback offline alla shell app
        if (req.destination === "document") return caches.match("/index.html");
        return new Response("Offline", { status: 503, statusText: "Offline" });
      });
    })
  );
});