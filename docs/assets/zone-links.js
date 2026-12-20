// External script that injects "Open zone" links into the apparatus browser
// Loads apparatus_zone_links.json and adds links to lemmas that have matching app_n
// Does not modify collation.html; include via <script src="assets/zone-links.js" defer></script>

(function() {
  function injectLinks() {
    fetch('data/apparatus_zone_links.json')
      .then(r => r.json())
      .then(data => {
        const appToZone = {};
        (data.links || []).forEach(link => {
          (link.app_n || []).forEach(n => {
            if (!appToZone[n]) appToZone[n] = [];
            appToZone[n].push(link.zone_id);
          });
        });

        document.querySelectorAll('.lemma').forEach(lemma => {
          const loc = lemma.querySelector('.loc');
          if (!loc) return;
          const text = loc.textContent || '';
          const match = text.match(/p\. (\d+) · lemma (\S+)/);
          if (!match) return;
          const page = match[1];
          const lemmaNo = match[2];
          const appN = page + '.' + lemmaNo;
          const zones = appToZone[appN];
          if (zones && zones.length) {
            const a = document.createElement('a');
            a.href = 'regions.html#region=' + zones[0];
            a.textContent = 'Open zone';
            a.className = 'chip';
            a.style.marginLeft = '0.75rem';
            a.style.fontSize = '0.7rem';
            loc.appendChild(a);
          }
        });
      })
      .catch(() => {});
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', injectLinks);
  } else {
    injectLinks();
  }
})();
