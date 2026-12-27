(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const search = byId("search"), collection = byId("collection"), results = byId("results");
  const save = byId("save"), progress = byId("progress");
  const canonical = "https://nicholaskouns-create.github.io/Kiliani/";
  const relative = url => url.startsWith(canonical) ? url.slice(canonical.length) : url;
  const normalize = text => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  const names = {
    "KRF-001": "Reynolds–Baker typescript", "KRF-002": "Family trees",
    "KRF-003": "Migration records", "KRF-004": "Augsburg plates",
    "KRF-005": "SOMA, 1991"
  };

  function card(row, count) {
    const node = byId("entry").content.firstElementChild.cloneNode(true);
    const q = selector => node.querySelector(selector);
    node.id = row.record + "-" + row.canvas;
    q(".preview").href = q("h2 a").href = relative(row.reader) + "#bib-viewer";
    q("img").src = row.thumbnail;
    q("img").alt = "Read " + row.label + " in Bibliotheca";
    q(".lbl").textContent = row.record + " · " + names[row.record];
    q("h2 a").textContent = row.label;
    q(".description").textContent = row.description;
    q(".original").href = row.image;
    q(".mirador").href = relative(row.reader).replace("bibliotheca.html", "plates-viewer.html");
    const pair = new URLSearchParams({a: row.record, ap: row.canvas, b: row.record,
      bp: row.canvas < count ? row.canvas + 1 : Math.max(1, count - 1)});
    q(".compare").href = "bibliotheca.html?" + pair + "#bib-compare";
    q(".credit").textContent = row.credit;
    q(".rights").textContent = row.rights;
    q(".file").textContent = [row.source_filename, row.width + " × " + row.height,
      row.bytes.toLocaleString() + " bytes"].join(" · ");
    q("code").textContent = "SHA-256 " + row.sha256;
    q(".source").href = relative(row.source);
    q(".manifest").href = relative(row.manifest);
    q(".permalink").href = "genealogy.html?" + new URLSearchParams({record:row.record, canvas:row.canvas});
    return node;
  }

  function start(rows) {
    const params = new URLSearchParams(location.search);
    const counts = new Map();
    for (const r of rows) counts.set(r.record, (counts.get(r.record) || 0) + 1);
    for (const [key, count] of counts) {
      collection.add(new Option(names[key] + " (" + count + ")", key));
    }
    if (counts.has(params.get("record"))) collection.value = params.get("record");
    search.value = params.get("q") || "";
    let matches, busy = false;
    function render() {
      const query = normalize(search.value).trim();
      const page = query.match(/^(?:page\s+|p\.?\s*)?(\d{1,3}a?)$/);
      const terms = query.split(/\s+/);
      matches = rows.filter(r => {
        if (collection.value && collection.value !== r.record) return false;
        if (page) return normalize(r.label) === "page " + page[1];
        if (/^[a-f0-9]{8,64}$/.test(query)) return r.sha256.startsWith(query);
        const text = normalize([r.label, r.description, r.source_filename, r.image, r.record,
          names[r.record], r.collection].join(" "));
        return terms.every(term => text.includes(term));
      });
      const total = matches.reduce((n, r) => n + r.bytes, 0);
      byId("status").textContent = matches.length ? matches.length + " of " + rows.length +
        " images · " + (total / 1e6).toFixed(1) + " MB of originals" : "No images found. Try a surname or clear the filters.";
      results.replaceChildren(...matches.map(r => card(r, counts.get(r.record))));
      save.disabled = busy || !matches.length;
      save.textContent = "Save offline edition (" + matches.length + ")";
    }
    function filter() {
      const url = new URL(location.href);
      url.search = url.hash = "";
      if (search.value) url.searchParams.set("q", search.value);
      if (collection.value) url.searchParams.set("record", collection.value);
      history.replaceState(null, "", url);
      if (!busy) progress.hidden = true;
      render();
    }
    search.oninput = collection.onchange = filter;
    byId("clear").onclick = () => { search.value = collection.value = ""; filter(); search.focus(); };
    save.onclick = async () => {
      save.disabled = busy = true;
      progress.hidden = false;
      try {
        await saveGenealogyEdition(matches, message => { progress.textContent = message; });
        progress.textContent = "Verified originals. Open the downloaded HTML file to read offline.";
      } catch (error) {
        progress.textContent = "Download stopped. " + error.message;
      } finally {
        busy = false;
        save.disabled = !matches.length;
      }
    };
    render();
    const focused = byId(collection.value + "-" + params.get("canvas"));
    if (focused) {
      focused.querySelector("details").open = true;
      focused.scrollIntoView({block:"center"});
      focused.querySelector("h2 a").focus({preventScroll:true});
    }
  }
  fetch("assets/family/image-register.json").then(response => {
    if (!response.ok) throw Error();
    return response.json();
  }).then(start).catch(() => {
    byId("status").textContent = "Image register unavailable. Open the CSV below or try again.";
  });
})();
