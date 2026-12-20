(() => {
  const host = document.getElementById('kiliani-findings');
  if (!host) return;
  const node = (tag, value) => {
    const n = document.createElement(tag);
    n.textContent = value;
    return n;
  };
  const list = host.querySelector('[data-results]');
  const base = new URL('.', document.currentScript.src);
  fetch(new URL('kiliani-findings.json', document.currentScript.src), {cache:'no-cache'})
    .then(r => { if (!r.ok) throw Error(r.status); return r.json(); })
    .then(({entries}) => {
      const fragment = document.createDocumentFragment();
      const rows = entries.filter(x => host.dataset.tracks.includes(String(x.track)))
        .sort((a,b) => b.tick-a.tick || a.track-b.track);
      for (const row of rows) {
        const item = document.createElement('details');
        item.id = row.id;
        item.style.cssText = 'border-top:1px solid var(--rule,#b5c0b7);padding:.75rem 0';
        const title = node('summary',row.title);
        title.style.cssText = 'cursor:pointer;font:600 1.08rem/1.45 var(--serif,Georgia),serif';
        item.append(title,node('small',row.date+' · '+row.evidence+' · Clock tick '+row.tick),node('p',row.finding));
        const links = node('div','Sources ');
        for (const url of row.sources) {
          let u;
          try { u = new URL(url); } catch { continue; }
          if (u.protocol !== 'https:') continue;
          const link = node('a',u.hostname.replace(/^www\./,''));
          link.href = u.href;
          links.append(' · ',link);
        }
        item.append(links);
        if (Array.isArray(row.facsimiles) && row.facsimiles.length) {
          const gallery = document.createElement('div');
          gallery.style.cssText = 'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:1rem;margin:1rem 0';
          for (const plate of row.facsimiles) {
            if (!/^family\/migration\/[A-Za-z0-9._-]+\.jpg$/.test(plate.path)) continue;
            const url = new URL(plate.path, base);
            if (url.origin !== base.origin) continue;
            const figure = document.createElement('figure');
            figure.style.cssText = 'margin:0;min-width:0;border:1px solid var(--rule,#b5c0b7);padding:.65rem;background:var(--surface,transparent)';
            const anchor = node('a','Open original resolution');
            anchor.href = url.href;
            const img = document.createElement('img');
            img.src = url.href; img.alt = plate.label; img.loading = 'lazy'; img.decoding = 'async';
            img.style.cssText = 'display:block;max-width:100%;width:100%;height:17rem;object-fit:contain;margin-bottom:.5rem';
            anchor.prepend(img);
            const caption = node('figcaption',plate.label);
            const provenance = node('small',plate.rights+' · '+plate.bytes.toLocaleString()+' bytes');
            const digest = node('code',plate.sha256);
            digest.style.cssText = 'display:block;overflow-wrap:anywhere;font-size:.72rem;margin-top:.35rem';
            figure.append(anchor,caption,provenance,digest);
            gallery.append(figure);
          }
          item.append(gallery);
        }
        if (location.hash === '#'+row.id) item.open = true;
        fragment.append(item);
      }
      if (rows.length) list.replaceChildren(fragment);
      if (/^#K\d+-|^#RAA-/.test(location.hash)) document.getElementById(location.hash.slice(1))?.scrollIntoView();
    }).catch(() => { list.textContent='The notes could not load. The source register is linked below.'; });
})();