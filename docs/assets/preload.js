/* preload.js: keeps the site on the reader's device.
   Every page, with its scripts, styles and small data, is kept quietly after the first visit.
   The texts and the pictures are large, so the reader asks for those with one touch, in Bibliotheca. */
(() => {
"use strict";
const me = document.currentScript, base = new URL("../", me.src).href, STORE = "kiliani-library-1", MADE = base + "preload.made";
if (!("serviceWorker" in navigator) || !window.caches || !base.startsWith(location.origin)) return;
const mb = n => n < 1e6 ? "under 1 MB" : Math.round(n / 1e6) + " MB", url = p => new URL(p, base).href;
const list = fetch(base + "preload.json", { cache: "no-cache" }).then(r => { if (!r.ok) throw 0; return r.json(); });
async function take(files, again, tick, stopped) { const c = await caches.open(STORE), have = new Set((await c.keys()).map(q => q.url)), todo = files.filter(([p]) => again || !have.has(url(p))); let done = files.reduce((a, [p, n]) => a + (again || !have.has(url(p)) ? 0 : n), 0), missed = 0, full = false; tick?.(done);
  await Promise.all(Array.from({ length: 4 }, async () => { for (let f; !full && !stopped?.() && (f = todo.shift());) { try { const r = await fetch(url(f[0]), { cache: "no-cache" }); if (!r.ok || r.redirected) throw 0; await c.put(url(f[0]), r); done += f[1]; } catch (e) { missed++; if (e && e.name === "QuotaExceededError") full = true; } tick?.(done); } }));
  return { missed, full }; }
async function quiet() { await navigator.serviceWorker.register(base + "sw.js"); if (navigator.connection?.saveData) return; const L = await list, c = await caches.open(STORE), was = await c.match(MADE), same = was && await was.text() === L.made; if (same && !navigator.onLine) return; const { missed } = await take(L.pages, !same); if (!missed) await c.put(MADE, new Response(L.made)); }
async function shelf(box) { const L = await list, c = await caches.open(STORE), size = l => l.reduce((a, f) => a + f[1], 0), sets = { texts: L.pages.concat(L.texts), all: L.pages.concat(L.texts, L.pictures) }, out = box.querySelector("[role=status]"), bar = box.querySelector("progress"), B = [...box.querySelectorAll("[data-keep]")], stop = box.querySelector("[data-stop]"); let halt = false;
  async function mark() { const have = new Set((await c.keys()).map(q => q.url)); for (const b of B) { const l = sets[b.dataset.keep], left = l.filter(([p]) => !have.has(url(p))); b.textContent = (b.dataset.keep === "texts" ? "Pages and texts" : "Everything, with pictures") + (left.length ? " · " + mb(size(left)) : " · kept"); b.disabled = !left.length; } }
  for (const b of B) b.onclick = async () => { const l = sets[b.dataset.keep], of = size(l); halt = false; B.forEach(x => x.disabled = true); stop.hidden = bar.hidden = false; bar.max = of; try { await navigator.storage?.persist?.(); } catch {}
    const r = await take(l, false, n => { bar.value = n; out.textContent = mb(n) + " of " + mb(of); }, () => halt); stop.hidden = bar.hidden = true;
    out.textContent = r.full ? "This device has no more room for the library. What was kept so far still opens." : halt ? "Stopped. Touch the button again to go on from here." : r.missed ? r.missed + " files did not arrive. Touch the button again to fetch them." : "Kept. It opens here without a connection."; await mark(); };
  stop.onclick = () => { halt = true; }; await mark(); box.hidden = false; }
const go = () => { const box = document.getElementById("keep"); if (box) shelf(box).catch(() => {}); (window.requestIdleCallback || (f => setTimeout(f, 1500)))(() => quiet().catch(() => {})); };
document.readyState === "complete" ? go() : addEventListener("load", go);
})();
