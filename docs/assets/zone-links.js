// Reattach evidence links after every apparatus render; never equate cross-work zones with witness evidence.
(async function () {
  const response = await fetch('data/variant-witness-resolver.json');
  if (!response.ok) return;
  const data = await response.json();
  const byLemma = new Map();
  for (const row of data.readings) {
    if (!byLemma.has(row.lemma)) byLemma.set(row.lemma, []);
    byLemma.get(row.lemma).push(row);
  }
  const zones = new Map();
  for (const link of data.proposed_zone_links) for (const n of link.app_n || []) {
    if (!zones.has(n)) zones.set(n, []);
    zones.get(n).push(link.zone_id);
  }
  function refresh() {
    for (const article of document.querySelectorAll('.lemma')) {
      if (article.querySelector('[data-evidence-links]')) continue;
      const loc = article.querySelector('.loc');
      const m = loc && loc.textContent.match(/p\. (\d+) · lemma (\S+)/);
      if (!m) continue;
      const n = m[1]+'.'+m[2];
      article.id = 'lemma-'+n;
      const box = document.createElement('details');
      box.dataset.evidenceLinks = 'true';
      const summary = document.createElement('summary');
      const rows = byLemma.get(n) || [];
      summary.textContent = 'Witness evidence · '+rows.length+' printed attributions';
      box.append(summary);
      for (const row of rows) {
        const w = data.witnesses.find(x=>x.siglum===row.witness);
        const p = document.createElement('p');
        p.textContent = row.reading+' — '+w.siglum+' · '+w.shelfmark+' · '+w.locus+' (printed attribution; exact region not localized)';
        box.append(p);
      }
      for (const id of zones.get(n)||[]) {
        const a = document.createElement('a');
        a.href = 'regions.html#region='+encodeURIComponent(id);
        a.textContent = 'Proposed cross-reference: '+id;
        a.className = 'chip';
        box.append(a,document.createTextNode(' '));
      }
      article.append(box);
    }
  }
  refresh();
  new MutationObserver(refresh).observe(document.body,{childList:true,subtree:true});
})().catch(console.error);
