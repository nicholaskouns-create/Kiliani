// Opens collation.html?page=4#lemma-4.12 on printed page 4, at lemma 12.
// Include with <script src="assets/apparatus-deep-link.js" defer></script>
(function () {
  const select = document.getElementById('page'), out = document.getElementById('out');
  if (!select || !out) return;

  function open() {
    const lemma = location.hash.startsWith('#lemma-') ? decodeURIComponent(location.hash.slice(7)) : '';
    const page = lemma.split('.')[0] || new URLSearchParams(location.search).get('page');
    if (!page || ![...select.options].some(o => o.value === page)) return;
    select.value = page;
    select.dispatchEvent(new Event('change'));
    if (!lemma) return;
    const label = 'p. ' + page + ' · lemma ' + lemma.slice(page.length + 1);
    const loc = [...out.querySelectorAll('.loc')].find(n => n.textContent === label);
    if (!loc) return;
    const entry = loc.closest('.lemma');
    entry.style.outline = '2px solid var(--siglum)';
    const bar = document.querySelector('.controls'); // sticky, so keep the entry clear of it
    entry.style.scrollMarginTop = (bar ? bar.offsetHeight : 0) + 12 + 'px';
    entry.scrollIntoView();
  }

  // The readings arrive after this script runs, so wait for the first render.
  if (out.children.length) open();
  else new MutationObserver((_, seen) => { seen.disconnect(); open(); }).observe(out, {childList: true});
  window.addEventListener('hashchange', open);
})();
