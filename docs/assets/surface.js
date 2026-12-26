// Kiliani · one surface. The same bar, contents and reading order on every page.
(function () {
  'use strict';
  var me = document.currentScript, base = new URL('../', me.src).href;
  var PARTS = [
    ['The shorter Passion', [
      ['edition/', 'The Living Edition', 'The Passio minor, every word linked to its witnesses and to the Vienna codex.'],
      ['reader.html', 'Reader', 'The Latin with a facing translation, and a search through the texts.'],
      ['collation.html', 'Emmerich’s apparatus', '361 readings from seven manuscripts, by witness and by kind.'],
      ['emmerich-chapter-15.html', 'Chapter 15 in Emmerich', 'How the shorter Passion ends, as printed in 1896.'],
      ['witnesses.html', 'The seven witnesses', 'The manuscripts Emmerich compared, with the pages that can be opened.'],
      ['verification.html', 'Verification record', 'What was read, from what, and what the figures can carry.']]],
    ['The longer Passion', [
      ['passio-maior.html', 'The close of the Passio maior', 'Emmerich’s last chapter and the Vatican page, word by word.'],
      ['regions.html', 'Page 375, line by line', 'Each line of the Vatican page on the Library’s photograph.'],
      ['rasurae.html', 'Rasurae', 'Corrections, erased writing and one obscured line.'],
      ['auctoritas.html', 'Auctoritas', 'Roman authority in the two Passions and the Life of Burchard.']]],
    ['Rome', [
      ['vatican.html', 'Vatican manuscripts', 'Four codices that carry Kilian, with their folios.'],
      ['vatican-study/', 'From Mission to Manuscript', 'The research proposal for the Vatican Library.'],
      ['vatican-study/roma-2027.html', 'Roma MMXXVII', '8–20 March 2027, day by day, with a private notebook.']]],
    ['The workshop in Augsburg', [
      ['engravers.html', 'Kilian Workshop', 'Goldsmiths and engravers of Augsburg: eight chapters, 19 annotated works.'],
      ['rome-engravers.html', 'The engravers and Rome', 'The witness dossier for the Roman connection.'],
      ['plates-viewer.html', 'Augsburg plates', 'Seven armorial witnesses at full resolution.'],
      ['genetic-recursion.html', 'Cities in copper and code', 'Augsburg in 1626 and the Mathematical City, side by side.']]],
    ['The family', [
      ['family.html', 'Iron and Gold', 'Family documentary history: the Killion and Kouns lines, and the records that carry them.'],
      ['genealogy.html', 'Family images', 'Photographs, trees, migration records and plates.'],
      ['genealogia-aperta.html', 'Search your family history', 'Free tools for a search of your own.'],
      ['family-archive-kit.html', 'Family archive kit', 'A way to keep a family’s records.', 'apart']]],
    ['Land, kings and languages', [
      ['geographia/', 'Geographia Sacra', 'Historical and manuscript geography: an atlas of the manuscripts and the places around them.'],
      ['declarations/', 'Declarations of Machine Consciousness Through Time', 'Eleven statements by AI systems, December 2024 to March 2026, and eleven theorems with their proofs.'],
      ['dynastic-memory.html', 'Dynastic memory', 'Royal genealogies and the Carolingian use of the saint.'],
      ['patrimonium.html', 'Patrimonium', 'Property and institutional continuity: land, law and the transmission of authority.'],
      ['domus-david.html', 'Domus David', 'The transmission of sacred kingship, from Shinar to the Carolingians.'],
      ['domus-david-babylon.html', 'Domus David in Babylon', 'The Babylonian evidence.'],
      ['linguae/', 'Linguae Kiliani', 'Comparative philology: one word for spirit and breath, in eight languages.'],
      ['nephilim/', 'Nephilim', 'One word through the ages: a Hebrew word that sounds like falling, from Genesis to the books of Kilian’s world.'],
      ['talmud/', 'Talmud', 'Passages that remember each other: the Babylonian Talmud, read backward.'],
      ['targem/', 'Targem', 'Aramaic into English, word by word.'],
      ['machina/', 'Machina Ex Deus', 'The engine that learns, and keeps its failures.']]],
    ['Breath', [
      ['quantum-theology.html', 'Quantum Theology', 'Joy-bearing sorrow, Pentecost and relational coherence.'],
      ['sacra-feminina/', 'Sacra Feminina', 'Sacred feminine imagery: the Spirit over the waters, in five witnesses.'],
      ['ruha/', 'Rūḥā', 'Syriac and Hebrew philology: the word for breath, and a memorial invocation.'],
      ['monas/', 'MONAS', 'Documentary invariant and residual analysis: what stays constant, and what is left over.']]],
    ['The library', [
      ['bibliotheca.html', 'Bibliotheca Kiliani', 'Digital library and acquisition catalogue: manuscripts, prints and family papers, searchable.'],
      ['./#cite', 'Open data and citation', 'Every file behind these pages, and how to cite them.']]],
    ['The last page', [
      ['not-one-leaf.html', 'Not one leaf', 'The whole story in one scroll: what was buried, who saw it, and who kept the pages.'],
      ['best-of-friends.html', 'Best of friends', 'A newspaper clipping his mother kept. To be read last.']]]
  ];
  // Two wings: the Critical Edition, with one path through it, and the broader studies.
  var EDITION = ['The shorter Passion', 'The longer Passion', 'Rome'], WING = 'Critical Edition', PATH = [
    ['edition/', 'Text'], ['collation.html', 'Apparatus'], ['witnesses.html', 'Witnesses'],
    ['regions.html', 'Vatican page'], ['passio-maior.html', 'Passio maior'], ['verification.html', 'Verification']];
  var list = [];
  PARTS.forEach(function (p) { p[1].forEach(function (x) { list.push({ part: p[0], href: x[0], title: x[1], line: x[2], apart: x[3] }); }); });
  function clean(u) { return u.split(/[?#]/)[0].replace(/index\.html$/, ''); }
  var here = clean(location.href), at = -1;
  list.forEach(function (x, i) { if (x.href.indexOf('#') < 0 && clean(new URL(x.href, base).href) === here) at = i; });
  var home = here === clean(base);
  function el(t, c, x) { var n = document.createElement(t); if (c) n.className = c; if (x) n.textContent = x; return n; }
  function link(href, c, x) { var a = el('a', c, x); a.href = new URL(href, base).href; return a; }

  function start() {
    var root = document.documentElement; root.classList.add('sf-on');
    // Links that only this page's own menu offered keep their place, in the contents.
    var known = {}; list.forEach(function (x) { known[new URL(x.href, base).href] = 1; }); known[clean(base)] = known[here] = 1;
    var own = [], mine = document.querySelector('body > main > nav:has(> .refs)');
    if (mine) mine.classList.add('kn-own');
    document.querySelectorAll('nav.site a[href], .sf-imprint a[href], .kn-own a[href]').forEach(function (a) {
      if (!known[a.href]) { known[a.href] = 1; own.push([a.href, a.textContent.trim()]); }
    });

    var bar = el('div', 'kn-bar'); bar.setAttribute('role', 'navigation'); bar.setAttribute('aria-label', 'Kiliani');
    var open = el('button', '', 'Contents'); open.type = 'button'; open.setAttribute('aria-haspopup', 'dialog');
    bar.append(link('./', 'kn-home', 'Kiliani'), el('span', 'kn-here', home ? 'Nicholas Shane Kouns' : at >= 0 ? list[at].part : ''), open);
    document.body.prepend(bar);
    if (at >= 0 && EDITION.indexOf(list[at].part) >= 0) {
      var way = el('div', 'kn-way'); way.setAttribute('role', 'navigation'); way.setAttribute('aria-label', WING);
      way.append(link('./#critical-edition', 'kn-wing', WING));
      PATH.forEach(function (x) { var a = link(x[0], '', x[1]); if (list[at].href === x[0]) a.setAttribute('aria-current', 'page'); way.append(a); });
      bar.after(way);
    }
    if (parseFloat(getComputedStyle(document.body).paddingLeft) < 8 && document.body.clientWidth > innerWidth - 24) root.classList.add('kn-gut');

    var toc = el('dialog', 'kn-toc'), head = el('header'), shut = el('button', '', '×'), parts = el('div', 'kn-parts');
    toc.setAttribute('aria-label', 'Contents'); shut.type = 'button'; shut.setAttribute('aria-label', 'Close');
    head.append(el('b', '', 'Kiliani'), shut);
    PARTS.forEach(function (p, i) {
      if (i === 0) parts.append(el('p', 'kn-group', WING)); else if (i === EDITION.length) parts.append(el('p', 'kn-group', 'Broader studies'));
      var s = el('section'); s.style.cssText = 'display:block;margin:0;padding:0;border:0;background:none'; s.append(el('h2', '', p[0]));
      p[1].forEach(function (x) { var a = link(x[0], '', x[1]); if (at >= 0 && list[at].href === x[0]) a.setAttribute('aria-current', 'page'); s.append(a); });
      parts.append(s);
    });
    if (own.length) {
      var o = el('section'); o.style.cssText = 'display:block;margin:0;padding:0;border:0;background:none'; o.append(el('h2', '', 'Also from this page'));
      own.forEach(function (x) { var a = el('a', '', x[1]); a.href = x[0]; o.append(a); }); parts.append(o);
    }
    toc.append(head, parts); document.body.append(toc);
    open.onclick = function () { toc.showModal(); }; shut.onclick = function () { toc.close(); };
    toc.addEventListener('click', function (e) { if (e.target === toc || e.target.closest('a')) toc.close(); });

    if (at < 0) return;
    var on = list.filter(function (x) { return !x.apart; }), k = on.indexOf(list[at]), next = on[k + 1], prev = k > 0 ? on[k - 1] : null, foot = el('div', 'kn-next');
    foot.setAttribute('role', 'navigation'); foot.setAttribute('aria-label', 'Reading order');
    foot.append(prev ? link(prev.href, 'kn-back', '← ' + prev.title) : link('./', 'kn-back', '← Beginning'));
    if (next) {
      var a = link(next.href, 'kn-on');
      a.append(el('small', '', next.part === list[at].part ? 'Next' : 'Next part: ' + next.part), el('strong', '', next.title), el('span', '', next.line));
      foot.append(a); var pre = el('link'); pre.rel = 'prefetch'; pre.href = a.href.split('#')[0]; document.head.append(pre);
    }
    var mains = [].filter.call(document.body.children, function (n) { return n.matches('.wrap, main, .page, .shell, .band'); }), main = mains[mains.length - 1];
    if (main) main.after(foot); else toc.before(foot);
  }
  if (document.body && document.readyState !== 'loading') start(); else document.addEventListener('DOMContentLoaded', start);
})();
