/* Build a portable reading copy on request. Only the selected originals travel with it. */
async function saveGenealogyEdition(rows, progress) {
  "use strict";
  if (!rows.length) throw Error("Select at least one image.");
  if (!window.crypto?.subtle) throw Error("Open the archive over HTTPS to verify the images.");

  // This function also runs from a saved file, with no network or library dependencies.
  function readEdition() {
    const get = id => document.getElementById(id);
    const entries = JSON.parse(get("register").textContent);
    const pages = get("pages"), image = get("image"), frame = get("frame");
    entries.forEach((row, i) => pages.add(new Option(`${i + 1} · ${row.record} · ${row.label}`)));

    function size(percent) {
      const row = entries[pages.selectedIndex];
      const fit = Math.min(1, frame.offsetWidth / row.width, frame.offsetHeight / row.height);
      image.style.width = row.width * (percent ? percent / 100 : fit) + "px";
      get("scale").textContent = percent ? percent + "%" : "Fit";
      get("zoom").value = percent || Math.round(100 * fit);
    }
    function show(i) {
      const row = entries[i];
      pages.selectedIndex = i;
      get("prev").disabled = i === 0;
      get("next").disabled = i === entries.length - 1;
      get("title").textContent = row.collection + " · " + row.label;
      image.alt = get("description").textContent = row.description || row.label;
      image.width = row.width;
      image.height = row.height;
      image.src = get("photo-" + i).textContent;
      get("original").href = image.src;
      get("original").download = row.source_filename;
      get("credit").textContent = [row.credit, row.rights].filter(Boolean).join(" · ");
      if (/^https:\/\//.test(row.source)) get("source").href = row.source;
      else get("source").removeAttribute("href");
      get("details").textContent = `${row.record} · Canvas ${row.canvas} · ${row.source_filename} · ${row.width} × ${row.height} px · ${row.bytes} bytes · SHA-256 ${row.sha256}`;
      size(0);
      frame.scrollTo(0, 0);
    }
    pages.onchange = () => show(pages.selectedIndex);
    get("prev").onclick = () => show(pages.selectedIndex - 1);
    get("next").onclick = () => show(pages.selectedIndex + 1);
    get("fit").onclick = () => size(0);
    get("native").onclick = () => size(100);
    get("zoom").oninput = event => size(Number(event.target.value));
    window.onresize = () => { if (get("scale").textContent === "Fit") size(0); };
    show(0);
  }

  const parts = [`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kiliani · Family image archive</title>
<style>
body{background:#f6f4ed;color:#152727;font:1rem/1.5 system-ui,sans-serif;margin:1rem auto;padding:0 1rem;max-width:78rem;overflow-wrap:anywhere}
h1{font:normal 1.6rem Georgia,serif}nav{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.65rem 0}
button,select{background:#fffdf7;color:#103b3c;border:1px solid #b5c0b7;padding:.5rem;font:inherit;cursor:pointer}
button:disabled{opacity:.5}select{min-width:0;flex:1 1 14rem}a{color:#103b3c}a:not([href]){display:none}
#frame{overflow:auto;height:65vh;background:#e4e5dc}img{display:block;margin:auto;height:auto}
</style></head><body>
<strong>Kiliani · Family image archive · Offline edition</strong>
<nav aria-label="Image navigation"><button id="prev">Previous</button><select id="pages" aria-label="Image"></select><button id="next">Next</button></nav>
<nav aria-label="Magnification"><button id="fit">Fit</button><button id="native">100%</button>
<input type="range" id="zoom" min="1" max="300" aria-label="Zoom percentage"><output id="scale"></output>
<a id="original">Save original</a></nav>
<div id="frame" tabindex="0" role="region" aria-label="Scrollable image"><img id="image" alt=""></div>
<h1 id="title" aria-live="polite"></h1><p id="description"></p>
<p id="credit"></p><a id="source" target="_blank" rel="noopener noreferrer">Source online</a>
<p><code id="details"></code></p>
<script type="application/json" id="register">`, JSON.stringify(rows).replaceAll("<", "\\u003c"), "</script>"];

  // Keep image data out of the metadata and decode only the current selection.
  for (const [i, row] of rows.entries()) {
    progress(`Verifying image ${i + 1} of ${rows.length} · ${row.label}`);
    const url = new URL(row.image, location.href);
    const mime = {jpg:"image/jpeg", jpeg:"image/jpeg", png:"image/png", svg:"image/svg+xml"}[url.pathname.split(".").pop().toLowerCase()];
    if (url.origin !== location.origin || !mime) throw Error("Unsupported image " + row.image);
    const response = await fetch(url, {redirect:"error"});
    if (!response.ok) throw Error("Could not load " + row.image);
    const bytes = await response.arrayBuffer();
    const hash = await crypto.subtle.digest("SHA-256", bytes);
    const hex = Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
    if (bytes.byteLength !== row.bytes || hex !== row.sha256) throw Error("Integrity check failed for " + row.image);
    const data = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(reader.error);
      reader.readAsDataURL(new Blob([bytes], {type:mime}));
    });
    parts.push(`<script type="application/octet-stream" id="photo-${i}">`, data, "</script>");
  }
  parts.push("<script>(", readEdition.toString(), ")()</script></body></html>");
  const download = document.createElement("a");
  download.href = URL.createObjectURL(new Blob(parts, {type:"text/html;charset=utf-8"}));
  download.download = "Kiliani-family-offline.html";
  download.click();
  setTimeout(() => URL.revokeObjectURL(download.href), 60000);
}
