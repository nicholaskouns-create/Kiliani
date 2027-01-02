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
      ['vaticanum.html', 'A Vatican on the Rhine', 'In 236 a holy place at Mainz-Kastel was called the Vatican Hill. Then Kilian came to the one in Rome.'],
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
      ['family-memoir.html', 'The Family Memoir', 'Written for Melanie: goldsmiths in Augsburg, the Atlantic crossing, the Revolution in the backcountry, and a little girl in Lancaster, Kentucky.', 'chapter'],
      ['family-lines.html', 'The Two Lines', 'The maternal line out of Augsburg and the paternal line out of Nassau-Siegen, 1429 to 2026, with Donald Ray Kouns, the Dahn–Alsace line and the trees.', 'chapter'],
      ['family-evidence.html', 'The Evidence', 'FamilySearch, the church registers, the confidence labels, the findings of November 2026 and the archives still being searched.', 'chapter'],
      ['family-copper.html', 'Copper and Maps', 'The engravers: four centuries of maps, the lateral workshop, portraits of the family, plates for teaching, and the imperial privileges.', 'chapter'],
      ['family-arms.html', 'Arms and Plates', 'The family’s charts as they were made, the Armorialia Kiliani, and the armorial witnesses through time.', 'chapter'],
      ['family-margins.html', 'Family in the Margins', 'Family names in letters, prints, registers and catalogues that were kept for some other reason. They can be searched.', 'chapter'],
      ['many-hands.html', 'One Line, Many Hands', 'The family in pictures through time, 1548 to 2026.', 'apart'],
      ['greenup.html', 'Six suits for freedom', 'Greenup County, 1817: Harry Black, Mariam, their children, and Jacob Kouns.'],
      ['watson-1987.html', 'The Watson Year', 'Oxford, Santorini, Jerusalem, Galilee and Giza, 1987–88, in his own photographs.'],
      ['papers.html', 'Papers and first drafts', 'The original papers and the first family histories, with their dates.'],
      ['genealogy.html', 'Family images', 'Photographs, trees, migration records and plates.'],
      ['genealogia-aperta.html', 'Search your family history', 'Free tools for a search of your own.'],
      ['family-archive-kit.html', 'Family archive kit', 'A way to keep a family’s records.', 'apart']]],
    ['Land, kings and languages', [
      ['geographia/', 'Geographia Sacra', 'Historical and manuscript geography: an atlas of the manuscripts and the places around them.'],
      ['declarations/', 'Declarations of Machine Consciousness Through Time', 'Eleven statements by AI systems, December 2024 to March 2026, and twelve theorems with their proofs.'],
      ['dynastic-memory.html', 'Dynastic memory', 'Royal genealogies and the Carolingian use of the saint.'],
      ['patrimonium.html', 'Patrimonium', 'Property and institutional continuity: land, law and the transmission of authority.'],
      ['domus-david.html', 'Domus David', 'The transmission of sacred kingship, from Shinar to the Carolingians.'],
      ['domus-david-babylon.html', 'Domus David in Babylon', 'The Babylonian evidence.'],
      ['duae-viduae.html', 'Duae Viduae · The Two Widows', 'Joseph’s genealogy and the marriage of Gozbert and Geilana.'],
      ['linguae/', 'Linguae Kiliani', 'Comparative philology: one word for spirit and breath, in eight languages.'],
      ['nephilim/', 'Nephilim', 'One word through the ages: a Hebrew word that sounds like falling, from Genesis to the books of Kilian’s world.'],
      ['men-d-rish/', 'From the Head', 'A form in six words, followed through the Syriac Bible.'],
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
  PARTS.forEach(function (p) { p[1].forEach(function (x) { list.push({ part: p[0], href: x[0], title: x[1], line: x[2], apart: x[3] === 'apart', chapter: x[3] === 'chapter' }); }); });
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
    // Iron and Gold is read in chapters, with the same strip on each.
    if (at >= 0 && (list[at].chapter || list[at].href === 'family.html')) {
      var fam = el('div', 'kn-way'); fam.setAttribute('role', 'navigation'); fam.setAttribute('aria-label', 'Iron and Gold');
      fam.append(link('family.html', 'kn-wing', 'Iron and Gold'));
      list.forEach(function (x) { if (!x.chapter) return; var a = link(x.href, '', x.title.replace(/^(The|Family in the) /, '')); if (x === list[at]) a.setAttribute('aria-current', 'page'); fam.append(a); });
      bar.after(fam);
    }
    if (parseFloat(getComputedStyle(document.body).paddingLeft) < 8 && document.body.clientWidth > innerWidth - 24) root.classList.add('kn-gut');

    var toc = el('dialog', 'kn-toc'), head = el('header'), shut = el('button', '', '×'), parts = el('div', 'kn-parts');
    toc.setAttribute('aria-label', 'Contents'); shut.type = 'button'; shut.setAttribute('aria-label', 'Close');
    head.append(el('b', '', 'Kiliani'), shut);
    PARTS.forEach(function (p, i) {
      if (i === 0) parts.append(el('p', 'kn-group', WING)); else if (i === EDITION.length) parts.append(el('p', 'kn-group', 'Broader studies'));
      var s = el('section'); s.style.cssText = 'display:block;margin:0;padding:0;border:0;background:none'; s.append(el('h2', '', p[0]));
      p[1].forEach(function (x) { if (x[3] === 'chapter') return; var a = link(x[0], '', x[1]); if (at >= 0 && (list[at].href === x[0] || list[at].chapter && x[0] === 'family.html')) a.setAttribute('aria-current', 'page'); s.append(a); });
      parts.append(s);
    });
    if (own.length) {
      var o = el('section'); o.style.cssText = 'display:block;margin:0;padding:0;border:0;background:none'; o.append(el('h2', '', 'Also from this page'));
      own.forEach(function (x) { var a = el('a', '', x[1]); a.href = x[0]; o.append(a); }); parts.append(o);
    }
    toc.append(head, parts); document.body.append(toc);

    // Use the browser HTTP cache. Keep the original URLs, including gzip shards.
    (function preloadPanel() {
      const box = el('section'), button = el('button', '', 'Preload full site'), info = el('small');
      box.style.cssText = 'padding:1rem 1.25rem;border-block-end:1px solid #b5c0b7';
      button.type = 'button';
      button.style.cssText = 'font:inherit;background:#103b3c;color:#f6f4ed;border:0;border-radius:.35rem;padding:.6rem .9rem;cursor:pointer';
      info.style.cssText = 'display:block;margin-top:.45rem;line-height:1.45;overflow-wrap:anywhere';
      info.textContent = 'Pages, images, six text collections, maps, museum records and Targem. Large download. Wi-Fi recommended.';
      box.append(button, info); toc.insertBefore(box, parts);
      const key = 'kiliani-preload-1', queue = [], seen = new Set(), failed = new Set();
      let running = false, done = 0, position = 0;
      function remember(v) { try { if(v) sessionStorage.setItem(key,'1'); else sessionStorage.removeItem(key); } catch {} }
      function add(path, parent = base) {
        if (!path || /^(#|data:|blob:|javascript:)/i.test(path)) return;
        try {
          const u = new URL(path, parent);
          if (u.pathname.split('/').length>24 || !u.href.startsWith(base) || u.search || u.username || u.password) return;
          u.hash = '';
          if (!seen.has(u.href)) { seen.add(u.href); queue.push(u.href); }
        } catch {}
      }
      function page(path,parent) {
        if (path && /(?:\/|\.html?)(?:#.*)?$/i.test(path)) add(path,parent);
      }
      ['.', 'bibliotheca.html','targem/','sitemap.xml','assets/texts/index.json','assets/texts-search.js',
       'assets/met-search.js','assets/acquisition/met-kilian.json','data/geographia/manifest.json',
       'geographia/local-places.json','data/geographia-index.json','data/talmud/targem.json.gz',
       'data/tongues/results.json','data/tongues/rounds.json'].forEach(x=>add(x));
      list.forEach(x=>add(x.href));
      for(let i=1;i<=26;i++) {
        add('assets/acquisition/met-'+String(i).padStart(3,'0')+'.json.gz');
        if(i<=6) add('assets/acquisition/ecodices-00'+i+'.json');
      }
      for(const l of ['syc','sux','akk']) for(const s of ['','-practice']) add('data/tongues/'+l+s+'.json.gz');
      function show() {
        info.textContent = done+' / '+seen.size+' loaded'+(failed.size?' · '+failed.size+' unavailable · '+[...failed][0].slice(base.length):'')+(running?' · You can close Contents.':'');
      }
      async function read(url) {
        const r=await fetch(url,{priority:'low',cache:'default',mode:'same-origin'});
        if (!r.ok || !r.url.startsWith(base)) throw Error(url);
        const p=url.slice(base.length);
        if(p==='sitemap.xml') {
          new DOMParser().parseFromString(await r.text(),'application/xml').querySelectorAll('loc').forEach(n=>page(n.textContent.trim(),base));
        } else if(p==='assets/texts/index.json') {
          for(const [name,v] of Object.entries(await r.json())) for(let i=1;i<=v.shards;i++) add('assets/texts/'+name+'-'+String(i).padStart(2,'0')+'.json.gz');
        } else if(p==='data/geographia/manifest.json') {
          for(const f of (await r.json()).files) add('data/geographia/'+f);
        } else if(p==='data/tongues/results.json') {
          for(const [lang,v] of Object.entries(await r.json())) if(v.after_rounds?.used) add('data/tongues/'+lang+'-learned.json');
        } else if(r.headers.get('content-type')?.includes('text/html')) {
          if(!/(\/|\.html?)$/i.test(r.url)) throw Error(url);
          const tpl=document.createElement('template');tpl.innerHTML=await r.text();
          const doc=tpl.content;
          doc.querySelectorAll('a[href]').forEach(n=>page(n.getAttribute('href'),r.url));
          doc.querySelectorAll('script[src],img[src],source[src],link[rel=stylesheet],link[rel=icon],link[rel=preload]').forEach(n=>add(n.getAttribute('src')||n.getAttribute('href'),r.url));
        } else if(p.endsWith('.css')) {
          for(const m of (await r.text()).matchAll(/url\(\s*['"]?([^'")\s]+)/g)) add(m[1],r.url);
        } else if(r.body) {
          const reader=r.body.getReader();while(!(await reader.read()).done) {}
        } else await r.arrayBuffer();
      }
      async function run(){
        if(running)return;
        running=true;remember(true);button.textContent='Pause preload';show();
        while(running && position<queue.length) {
          const batch=queue.slice(position,position+3);
          await Promise.all(batch.map(async u=>{try{await read(u);done++}catch{failed.add(u)}}));
          position+=batch.length;show();
        }
        running=false;remember(false);button.disabled=false;show();
        if(position<queue.length) button.textContent='Resume preload';
        else if(failed.size) {
          button.textContent='Retry unavailable files';
          queue.length=0;position=0;
          queue.push(...failed);failed.clear();
        } else {button.disabled=true;button.textContent='Preload complete';}
      }
      button.onclick=()=>{if(running){running=false;remember(false);button.disabled=true;}else run()};
      try {if(sessionStorage.getItem(key)==='1') run();} catch {}
    })();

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
  // Every page keeps the site on the reader's device.
  var keep = el('script'); keep.src = new URL('assets/preload.js', base).href; document.head.append(keep);
  if (document.body && document.readyState !== 'loading') start(); else document.addEventListener('DOMContentLoaded', start);
})();
