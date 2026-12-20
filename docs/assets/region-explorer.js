// Region explorer connecting TEI zones to IIIF Image API and external apparatus links
// Loads tei_regions_alignment_index.json and apparatus_zone_links.json

function initRegionExplorer(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  Promise.all([
    fetch('data/tei_regions_alignment_index.json').then(r => r.json()),
    fetch('data/apparatus_zone_links.json').then(r => r.json()).catch(() => ({links:[]}))
  ]).then(([idx, linksData]) => {
    const linkMap = {};
    (linksData.links || []).forEach(l => { linkMap[l.zone_id] = l; });

    const list = document.createElement('div');
    list.className = 'region-list';
    list.style.cssText = 'display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0';

    const view = document.createElement('div');
    view.className = 'region-wrapper';
    view.style.cssText = 'position:relative;display:inline-block;max-width:100%;margin-top:1rem;display:none';

    const img = document.createElement('img');
    img.alt = 'Facsimile region';
    img.style.maxWidth = '100%';

    const hl = document.createElement('div');
    hl.className = 'region-highlight';
    hl.style.cssText = 'position:absolute;border:2px solid #8C2F27;background:rgba(140,47,39,0.25);pointer-events:none';

    const info = document.createElement('div');
    info.className = 'region-info';
    info.style.cssText = 'margin-top:.75rem;font-size:.9rem';

    view.appendChild(img);
    view.appendChild(hl);

    (idx.regions || []).forEach(reg => {
      const b = document.createElement('button');
      b.className = 'chip';
      b.textContent = reg.id;
      b.onclick = () => {
        const w = reg.lrx - reg.ulx;
        const h = reg.lry - reg.uly;
        const base = reg.graphic_url.replace('/full/full/', `/xywh:${reg.ulx},${reg.uly},${w},${h}/full/`);
        img.src = base;
        view.style.display = 'inline-block';
        img.onload = () => {
          const scale = img.clientWidth / (reg.lrx || img.naturalWidth);
          hl.style.left = (reg.ulx * scale) + 'px';
          hl.style.top = (reg.uly * scale) + 'px';
          hl.style.width = (w * scale) + 'px';
          hl.style.height = (h * scale) + 'px';
        };

        const link = linkMap[reg.id];
        if (link && link.app_n && link.app_n.length) {
          info.innerHTML = `<strong>${reg.id}</strong> — linked lemmas: ${link.app_n.join(', ')} (p. ${link.apparatus_pages.join(', ')})`;
        } else {
          info.innerHTML = `<strong>${reg.id}</strong> — no linked lemmas`;
        }
        history.replaceState(null, '', '#region=' + reg.id);
      };
      list.appendChild(b);
    });

    container.appendChild(list);
    container.appendChild(view);
    container.appendChild(info);
  }).catch(() => {
    container.textContent = 'Region index unavailable';
  });
}
