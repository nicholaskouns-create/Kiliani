// External script: reads ?page= or #lemma= and pre-applies the apparatus filters
// Include with <script src="assets/apparatus-deep-link.js" defer></script>

(function() {
  function applyDeepLink() {
    const params = new URLSearchParams(location.search);
    const page = params.get('page');
    const hash = location.hash;
    let lemma = null;
    if (hash && hash.startsWith('#lemma-')) {
      lemma = hash.slice(7);
    }

    if (page && document.getElementById('page')) {
      document.getElementById('page').value = page;
    }
    if (lemma && document.getElementById('q')) {
      document.getElementById('q').value = lemma.split('.')[1] || lemma;
    }

    // Trigger the existing render if the page has already loaded its data
    const event = new Event('change');
    if (document.getElementById('page')) document.getElementById('page').dispatchEvent(event);
    if (document.getElementById('q')) document.getElementById('q').dispatchEvent(new Event('input'));
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => setTimeout(applyDeepLink, 300));
  } else {
    setTimeout(applyDeepLink, 300);
  }
})();
