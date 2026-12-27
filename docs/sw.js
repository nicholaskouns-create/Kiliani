/* sw.js: serves the pages kept on the reader's device.
   Pages, scripts and styles come from the network when it answers within three seconds, so a new
   edition is always seen; otherwise the kept copy opens. Texts, tables and pictures open from the
   kept copy at once, and are fetched again when the site's copy has changed. What the Contents
   button "Preload full site" fetches is kept here too. */
"use strict";
const STORE = "kiliani-library-1", ROOT = new URL("./", self.location).href;
const key = u => { u = new URL(u); u.hash = ""; u.search = ""; u.pathname = u.pathname.replace(/index\.html$/, ""); return u.href; };
const HEAVY = /\.(gz|jpe?g|png|webp|pdf|zip|csv|jsonl|woff2?)$|places-\d+\.json$/i, TEXT = /\.(gz|csv|jsonl)$|places-\d+\.json$/i;
const good = r => r.ok && r.status === 200 && !r.redirected && r.type === "basic", tag = r => (r.headers.get("etag") || "").replace(/^W\//, "");
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
async function keep(k, r) { try { await (await caches.open(STORE)).put(k, r); } catch {} }
async function fresh(k, had) { try { const h = await fetch(k, { method: "HEAD", cache: "no-cache" }); if (h.ok && tag(h) && tag(h) !== tag(had)) { const r = await fetch(k, { cache: "no-cache" }); if (good(r)) await keep(k, r); } } catch {} }
self.addEventListener("fetch", e => {
  const q = e.request; if (q.method !== "GET" || !q.url.startsWith(ROOT) || q.headers.has("range")) return;
  const k = key(q.url);
  if (HEAVY.test(new URL(k).pathname)) return e.respondWith((async () => {
    const had = await caches.match(k, { cacheName: STORE }); if (had) { e.waitUntil(fresh(k, had.clone())); return had; }
    const r = await fetch(q); if (good(r) && (TEXT.test(new URL(k).pathname) || q.destination === "" && !/\.zip$/i.test(k))) e.waitUntil(keep(k, r.clone())); return r; })());
  const net = fetch(q).then(r => { if (good(r)) e.waitUntil(keep(k, r.clone())); return r; });
  e.respondWith((async () => {
    const had = await caches.match(k, { cacheName: STORE }); if (!had) return net;
    const late = new Promise(f => setTimeout(f, 3000)); return await Promise.race([net.catch(() => null), late]) || had; })());
  e.waitUntil(net.catch(() => {}));
});
