// Region explorer connecting TEI zones to IIIF Image API and Web Annotations
// Loads tei_regions_alignment_index.json and provides Open controls + coordinate overlay

function initRegionExplorer(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  fetch('data/tei_regions_alignment_index.json')
    .then(r => r.json())
    .then(idx => {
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

      view.appendChild(img);
      view.appendChild(hl);

      (idx.regions || []).forEach(reg => {
        const b = document.createElement('button');
        b.className = 'chip';
        b.textContent = reg.id;
        b.onclick = () => {
          // IIIF region request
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
          history.replaceState(null, '', '#region=' + reg.id);
        };
        list.appendChild(b);
      });

      container.appendChild(list);
      container.appendChild(view);
    })
    .catch(() => {
      container.textContent = 'Region index unavailable';
    });
}
