(() => {
  const host = document.getElementById('kiliani-findings');
  if (!host) return;
  const node = (tag, value) => {
    const n = document.createElement(tag);
    n.textContent = value;
    return n;
  };
  const list = host.querySelector('[data-results]');
  fetch(new URL('kiliani-findings.json', document.currentScript.src), {cache:'no-cache'})
    .then(r => { if (!r.ok) throw Error(r.status); return r.json(); })
    .then(({entries}) => {
      const fragment = document.createDocumentFragment();
      const rows = entries.filter(x => host.dataset.tracks.includes(String(x.track)))
        .sort((a,b) => b.tick-a.tick || a.track-b.track);
      for (const row of rows) {
        const item = document.createElement('details');
        item.style.cssText = 'border-top:1px solid #b5c0b7;padding:.75rem 0';
        const title = node('summary',row.title);
        title.style.cssText = 'cursor:pointer;font:600 1.08rem/1.45 Georgia,serif';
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
        fragment.append(item);
      }
      if (rows.length) list.replaceChildren(fragment);
    }).catch(() => { list.textContent='The notes could not load. The source register is linked below.'; });
})();