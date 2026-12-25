/* The page of Targem. */
(async () => {
"use strict";
const $ = i => document.getElementById(i), X = TARGEM; let T = null, timer;
const pct = v => v >= .01 ? Math.round(v * 100) + "%" : "under 1%", clean = s => s.replace(/^[.,;:?! ]+|[.,;:?! ]+$/g, "") || s;
function merge(L) { const m = new Map(); for (const o of L) { const e = clean(o.english); if (/[a-z]/.test(e)) m.set(e, (m.get(e) || 0) + o.share); } return [...m].sort((a, b) => b[1] - a[1]); }
function open(w, b) { document.querySelectorAll("#wd button").forEach(x => x.setAttribute("aria-pressed", x === b)); const s = X.senses(T, X.skel(w)), h = document.createElement("p"), d = document.createElement("bdi"), u = document.createElement("ul"); d.lang = "arc"; d.dir = "rtl"; d.textContent = w;
  h.append(d, !s ? " is not in the table." : s.how === "prefix" ? ", read as a small word joined to the next:" : ", how the Talmud's translators rendered it:"); if (s) for (const [e, p] of merge(s.list)) { const li = document.createElement("li"), v = document.createElement("span"); li.textContent = e; v.textContent = pct(p); li.append(v); u.append(li); } $("sn").replaceChildren(h, u); }
function go() { if (!T) return; const text = $("tx").value, W = X.words(text); $("sn").replaceChildren();
  $("wd").replaceChildren(...W.slice(0, 200).map(w => { const li = document.createElement("li"), b = document.createElement("button"), a = document.createElement("bdi"), g = document.createElement("span"), s = X.senses(T, X.skel(w)), m = s && merge(s.list); b.type = "button"; b.setAttribute("aria-pressed", false); a.lang = "arc"; a.textContent = w; g.textContent = m && m.length ? m[0][0] : "?"; b.append(a, g); b.onclick = () => open(w, b); li.append(b); return li; }));
  $("dr").textContent = W.length ? X.tidy(X.translate(T, W.slice(0, 200).join(" "))) : ""; $("st").textContent = W.length ? "Touch a word for its senses." : "Write some Aramaic above, in Hebrew letters."; }
$("tx").oninput = () => { $("hb").hidden = true; clearTimeout(timer); timer = setTimeout(go, 250); };
/* only bold survives from the translation's markup */
function put(el, s) { const d = new DOMParser().parseFromString(s, "text/html"); d.querySelectorAll("sup,.footnote").forEach(x => x.remove()); el.replaceChildren(); (function walk(n, bold) { for (const c of n.childNodes) if (c.nodeType === 3) { const x = document.createElement(bold ? "b" : "span"); x.textContent = c.data; el.append(x); } else walk(c, bold || /^(B|STRONG)$/.test(c.tagName)); })(d.body, false); }
async function page(fill) { const r = $("ref").value.trim().replace(/\s+/g, " "); if (!r) return; const m = /^(.+?) (\d+[ab])(?::(\d+))?$/i.exec(r); if (!m) { $("st").textContent = "Write it like this: Sotah 35a:10"; return; }
  const slug = m[1].replace(/ /g, "_") + "." + m[2].toLowerCase() + "." + (m[3] || 1); if (fill) $("st").textContent = "Opening " + r + "…";
  try { const q = await fetch("https://www.sefaria.org/api/v3/texts/" + encodeURIComponent(slug) + "?version=" + encodeURIComponent("english|William Davidson Edition - English") + "&version=" + encodeURIComponent("hebrew|William Davidson Edition - Aramaic")); if (!q.ok) throw 0; const d = await q.json(), en = d.versions.find(v => v.actualLanguage === "en"), he = d.versions.find(v => v.actualLanguage === "he"); if (!he || typeof he.text !== "string") throw 0;
    if (fill) { $("tx").value = X.words(he.text).join(" "); go(); } if (en && typeof en.text === "string") { put($("hu"), en.text); $("hl").href = "https://www.sefaria.org/" + slug; $("hb").hidden = false; } }
  catch { if (fill) $("st").textContent = "That page could not be opened. Check the tractate's name and the number after the colon."; } }
$("pg").onsubmit = e => { e.preventDefault(); page(true); };
try { const r = await fetch("../data/talmud/targem.json.gz"); T = await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).json(); const sent = new URLSearchParams(location.hash.slice(1)).get("text"); if (sent) { $("tx").value = sent; $("ref").value = ""; } go(); if (!sent) page(false); } catch { $("st").textContent = "The table could not be loaded. Reload the page to try again."; }
})();
