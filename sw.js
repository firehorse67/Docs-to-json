/*
 * Service worker for the DOCX to JSON Converter PWA.
 *
 * Makes the app installable and usable fully offline once served over
 * http(s). It does not run under file:// (browsers refuse to register a
 * service worker from a file URL), where the app works without it anyway.
 *
 * Strategy:
 *  - Page loads (navigations): network first, so a new version shows up as
 *    soon as it's deployed; fall back to the cached page when offline.
 *  - Everything else (manifest, icons, vendored Mammoth.js): cache first.
 * Every asset is same-origin, so the whole app caches cleanly.
 *
 * The page is cached under "./" only. Hosts such as Cloudflare redirect
 * /index.html to /, and a cached redirect served back for a navigation makes
 * the browser refuse to show the page, so redirected responses are never
 * cached, and any navigation inside our scope falls back to the cached "./".
 *
 * Bump CACHE when shipping changes so installed copies drop old files.
 */
const CACHE = "docx-to-json-v4";

const APP_SHELL = [
  "./",
  "./manifest.webmanifest",
  "./analytics.js",
  "./vendor/mammoth.browser.min.js",
  "./icons/docx-json.svg",
  "./icons/favicon.ico",
  "./icons/favicon-16.png",
  "./icons/favicon-32.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png",
];

// Only plain, complete, same-origin answers are worth keeping.
function cacheable(res) {
  return res && res.ok && !res.redirected && res.type === "basic";
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(APP_SHELL)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  // Only handle same-origin GETs; anything else goes straight to the network
  // (in practice the app never makes cross-origin requests).
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;

  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req).then((res) => {
        if (cacheable(res)) {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put("./", copy));
        }
        return res;
      }).catch(() =>
        caches.match("./").then((cached) => cached || Response.error())
      )
    );
    return;
  }

  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      if (cached) return cached;
      return fetch(req).then((res) => {
        if (cacheable(res)) {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy));
        }
        return res;
      });
    })
  );
});
