// Region explorer connecting TEI zones to IIIF Image API and external apparatus links
// Loads tei_regions_alignment_index.json and apparatus_zone_links.json
// Includes one-click export of selected zone as IIIF Web Annotation
// Auto-opens zone from URL hash (e.g. #region=V375a1)
// Linked lemma numbers are live links back to the apparatus page
// Witness-colored highlight + Open in Mirador button

function initRegionExplorer(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  let currentReg = null;
  let currentLink = null;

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

    const exportBtn = document.createElement('button');
    exportBtn.className = 'chip';
    exportBtn.textContent = 'Export as Web Annotation';
    exportBtn.style.marginTop = '0.75rem';
    exportBtn.style.display = 'none';
    exportBtn.onclick = () => {
      if (!currentReg) return;
      const w = currentReg.lrx - currentReg.ulx;
      const h = currentReg.lry - currentReg.uly;
      const annotation = {
        "@context": "http://www.w3.org/ns/anno.jsonld",
        "id": "https://nicholaskouns-create.github.io/Kiliani/annotations/" + currentReg.id + ".json",
        "type": "Annotation",
        "motivation": "commenting",
        "body": {
          "type": "TextualBody",
          "value": currentLink && currentLink.app_n ? "Linked lemmas: " + currentLink.app_n.join(', ') : "TEI zone " + currentReg.id,
          "format": "text/plain"
        },
        "target": {
          "id": currentReg.graphic_url.replace('/full/full/', `/xywh:${currentReg.ulx},${currentReg.uly},${w},${h}/full/`) + "#xywh=" + currentReg.ulx + "," + currentReg.uly + "," + w + "," + h,
          "type": "Image"
        }
      };
      const blob = new Blob([JSON.stringify(annotation, null, 2)], {type: 'application/json'});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = currentReg.id + '-annotation.json';
      a.click();
    };

    const miradorBtn = document.createElement('button');
    miradorBtn.className = 'chip';
    miradorBtn.textContent = 'Open in Mirador';
    miradorBtn.style.marginTop = '0.75rem';
    miradorBtn.style.marginLeft = '0.5rem';
    miradorBtn.style.display = 'none';
    miradorBtn.onclick = () => {
      if (!currentReg) return;
      const w = currentReg.lrx - currentReg.ulx;
      const h = currentReg.lry - currentReg.uly;
      const canvasId = currentReg.graphic_url.split('/full/')[0] + '/canvas/' + currentReg.surface;
      const fragment = canvasId + '#xywh=' + currentReg.ulx + ',' + currentReg.uly + ',' + w + ',' + h;
      const contentState = {
        "@context": "http://iiif.io/api/presentation/3/context.json",
        "id": fragment,
        "type": "Canvas",
        "partOf": [{"id": "https://nicholaskouns-create.github.io/Kiliani/", "type": "Manifest"}]
      };
      const encoded = btoa(JSON.stringify(contentState)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');
      window.open('https://projectmirador.org/embed/?iiif-content=' + encoded, '_blank');
    };

    view.appendChild(img);
    view.appendChild(hl);

    function showRegion(reg) {
      currentReg = reg;
      currentLink = linkMap[reg.id];
      const w = reg.lrx - reg.ulx;
      const h = reg.lry - reg.uly;
      const base = reg.graphic_url.replace('/full/full/', `/xywh:${reg.ulx},${reg.uly},${w},${h}/full/`);
      img.src = base;
      view.style.display = 'inline-block';
      exportBtn.style.display = 'inline-block';
      miradorBtn.style.display = 'inline-block';
      img.onload = () => {
        const scale = img.clientWidth / (reg.lrx || img.naturalWidth);
        hl.style.left = (reg.ulx * scale) + 'px';
        hl.style.top = (reg.uly * scale) + 'px';
        hl.style.width = (w * scale) + 'px';
        hl.style.height = (h * scale) + 'px';
        // Simple witness coloring: darker if multiple lemmas linked
        const density = (currentLink && currentLink.app_n) ? Math.min(currentLink.app_n.length / 4, 1) : 0.3;
        hl.style.background = `rgba(140,47,39,${0.15 + density * 0.3})`;
      };

      if (currentLink && currentLink.app_n && currentLink.app_n.length) {
        const links = currentLink.app_n.map(n => {
          const [page] = n.split('.');
          return `<a href="collation.html?page=${page}#lemma-${n}">${n}</a>`;
        }).join(', ');
        info.innerHTML = `<strong>${reg.id}</strong> — linked lemmas: ${links} (p. ${currentLink.apparatus_pages.join(', ')})`;
      } else {
        info.innerHTML = `<strong>${reg.id}</strong> — no linked lemmas`;
      }
      history.replaceState(null, '', '#region=' + reg.id);
    }

    (idx.regions || []).forEach(reg => {
      const b = document.createElement('button');
      b.className = 'chip';
      b.textContent = reg.id;
      b.onclick = () => showRegion(reg);
      list.appendChild(b);
    });

    container.appendChild(list);
    container.appendChild(view);
    container.appendChild(info);
    container.appendChild(exportBtn);
    container.appendChild(miradorBtn);

    // Auto-open from hash
    const hash = location.hash;
    if (hash && hash.startsWith('#region=')) {
      const id = hash.slice(8);
      const reg = (idx.regions || []).find(r => r.id === id);
      if (reg) showRegion(reg);
    }
  }).catch(() => {
    container.textContent = 'Region index unavailable';
  });
}
