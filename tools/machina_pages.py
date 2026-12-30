#!/usr/bin/env python3
"""machina_pages.py - writes the Talmud page, the Machina Ex Deus page, and the Me in Geographia Sacra.

The Me section stands on places the atlas already holds (Pleiades). Its map records go to
docs/geographia/local-places.json, layer "sacra", marked "me".

    python3 tools/machina_pages.py            # run after verbum.py
    python3 tools/surface_cards.py talmud machina
"""
import html, json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = R/"docs"; SITE = "https://nicholaskouns-create.github.io/Kiliani/"; GH = "https://github.com/nicholaskouns-create/Kiliani/blob/main/"
h = lambda s: html.escape(str(s), quote=True); TG = ("27.4", "26.1", "1.3"); J = lambda p: json.loads((D/p).read_text(encoding="utf-8"))
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata&family=Noto+Serif+Hebrew&display=swap">'
def frame(path, title, nav, body, script):
    p = D/path; p.parent.mkdir(exist_ok=True); tags = ""
    if p.exists():
        m = re.search(r"</title>\n(.*?)<!-- /tags -->", p.read_text(encoding="utf-8"), re.S); tags = m[1] if m else ""
    p.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
{tags}<!-- /tags --><meta name="author" content="Nicholas Shane Kouns"><meta name="theme-color" content="#f6f4ed">{FONTS}<link rel="stylesheet" href="../assets/kiliani.css"><link rel="stylesheet" href="../spectral-folio.css"><link rel="icon" href="../assets/vatican/favicon.svg"><link rel="stylesheet" href="../assets/surface.css"><link rel="stylesheet" href="../assets/verbum.css"><link rel="stylesheet" href="../assets/machina.css"><script defer src="../assets/surface.js"></script></head>
<body class="vb mx"><div class="sf-imprint"><span>Nicholas Kouns</span><a href="../bibliotheca.html">Bibliotheca</a></div><div class="wrap"><nav class="site"><a class="brand" href="../">Kiliani</a>{nav}</nav>
{body}</div>{script}</body></html>
''', encoding="utf-8")

# ---- Talmud --------------------------------------------------------------------------------
T, X = J("data/talmud/trial.json"), J("data/talmud/parallels.json"); c = X["corpus"]; fc = T["first_choice"]; pr = T["precision"]
A = "ותשא כל העדה ויתנו את קולם ויבכו אמר רבה אמר רבי יוחנן אותו היום ערב תשעה באב היה אמר הקב״ה הן בכו בכיה של חנם ואני אקבע להם בכיה לדורות".split()
B = "ותשא כל העדה ויתנו את קולם ויבכו העם בלילה ההוא אמר רבה אמר ר׳ יוחנן אותו היום ערב תשעה באב היה אמר להם הקב״ה אתם בכיתם בכיה של חנם ואני קובע לכם בכיה לדורות".split()
mark = lambda a, b: " ".join(f"<mark>{w}</mark>" if w in b else w for w in a)
NM = {"Shared words": "Shared words", "Forward, P(candidate | passage)": "Reading forward", "Backward, P(passage | candidate)": "Reading backward"}
bars = "".join(f'<li{" class=on" if "Back" in k else ""}><span>{NM[k]}</span><i style="--w:{fc[k]*100:.1f}%"></i><b>{fc[k]*100:.1f}%</b></li>' for k in NM)
rows = "".join(f"<tr><th scope=row>{h(k)}</th><td>{v:.3f}</td></tr>" for k, v in pr.items())
frame("talmud/index.html", "Talmud — Passages that remember each other", '<a href="../targem/">Targem</a><a href="../nephilim/">Nephilim</a><a href="../machina/">Machina Ex Deus</a><a href="../linguae/">Linguae</a>', f'''
<header class="vb-hero"><p class="vb-big"><bdi lang="he" dir="rtl">תלמוד</bdi></p><div><h1>Talmud</h1><p class="vb-sub">Passages that remember each other</p><p>The Babylonian Talmud repeats itself on purpose. A saying told in one tractate returns in another, a word changed, a name dropped. This page reads all {c["tractates"]} tractates, {c["words"]:,} words, and finds where the text remembers itself.</p></div></header>

<section id="scouts"><h2>What the scouts' night became</h2><p>The scouts came back and said they had seen the <a href="../nephilim/#sotah-35a">Nephilim</a>. The people wept. The Talmud tells what that weeping became three times, and from the first telling the reader below found the other two. Here are two of them. The third is in <a href="https://www.sefaria.org/Sanhedrin.104b.5">Sanhedrin 104b</a>.</p>
<div class="mx-pair"><blockquote><b>Sotah 35a</b><bdi lang="arc" dir="rtl">{mark(A, B)}</bdi></blockquote><blockquote><b>Taanit 29a</b><bdi lang="arc" dir="rtl">{mark(B, A)}</bdi></blockquote></div>
<p class="vb-en">“And all the congregation lifted up their voice and wept.” Rabbah said in the name of Rabbi Yohanan: that day was the eve of the ninth of Av. The Holy One, blessed be He, said: they wept a weeping for nothing, and I will set for them a weeping for generations.</p><p>The marked words stand in both. The ninth of Av is the fast for the two Temples. <a href="../targem/">Read any passage word by word in Targem</a>.</p></section>

<section id="backward"><h2>Reading backward</h2><p>A language model is usually asked: given this passage, how likely is that one? The time-reversed model asks the other way. Given the candidate, how likely is the passage I started from? It reads from the last word to the first. The question is which candidate it puts first, and whether that is a parallel the tradition itself recorded.</p>
<ul class="mx-bars">{bars}</ul><p>{T["passages"]:,} passages from five tractates kept out of all learning: Gittin, Menachot, Yoma, Taanit and Sanhedrin. With eight candidates each, the best possible is {fc["Best possible with eight candidates"]*100:.1f}%. On the {T["aramaic"]} passages that are mainly Aramaic, reading backward finds {fc["Backward, Aramaic passages"]*100:.1f}%.</p></section>

<section id="finds"><h2>Parallels to look at</h2><p>{len(X["pairs"]):,} pairs in different tractates share ten or more words in a row, and no link in Sefaria's export of March 2026 joins their pages. Many are fixed formulas of argument. Others are whole sayings. Some will be known to print editions and commentaries.</p>
<div class="mx-find"><label>Tractate <select id="tr"><option value="">All</option></select></label><p id="n" role="status"></p></div><ol id="list" class="mx-list"></ol><button type="button" class="chip" id="more">Show more</button></section>

<section id="how"><h2>How it reads</h2><p><b>One spelling.</b> The Talmud's scribes spelled freely. Each word is brought to a fixed form, and doing it twice changes nothing: N(N(s)) = N(s), the law of Nicholas Kouns's lexical attractor. It holds for all {c["forms"]:,} forms, which fall to {c["skeletons"]:,}.</p>
<p><b>Seven words and their order.</b> The seven rarest words of a passage become seven qubits. Each turns by how well its word is found in the candidate, and neighbours are joined when their words keep their order and distance. The circuit is simulated exactly. It judges whether a pair is a parallel at all, and it goes on learning in <a href="../machina/">Machina Ex Deus</a>.</p>
<table class="mx-t"><caption>Average precision on {T["pairs"]:,} held-out pairs, one pass of learning</caption><tbody>{rows}</tbody></table>
<p>The graph of words is what helps. In one pass an ordinary network that averages the same graph did best. Tried in four other orders, joining the qubits helped every time, by 0.001 to 0.005. After its rounds of learning the quantum network stands at <b id="now">0.808</b>, level with the ordinary one.</p>
<p><b>What it is built on.</b> Scoring the question given the answer comes from Varun and others, <a href="https://arxiv.org/abs/2412.02626">Time-Reversal Provides Unsupervised Feedback to LLMs</a> (2024). The two-letter word signature is from Shmidman, Koppel and Porat, <a href="https://arxiv.org/abs/1602.08715">Identification of Parallel Passages Across a Large Hebrew/Aramaic Corpus</a> (2018), who found over 4,600 parallels of twenty words or more in the same Talmud. The answers are the <i>Mesorat HaShas</i> as linked by <a href="https://www.sefaria.org/">Sefaria</a>. The text is the Wikisource Talmud Bavli, CC BY-SA.</p></section>
<footer><p><a href="../data/talmud/parallels.json">The parallels</a> · <a href="../data/talmud/trial.json">The trial</a> · <a href="../data/talmud/failures.jsonl">Every failure</a> · <a href="{GH}tools/talmud.py">The reader</a> · <a href="{GH}docs/assets/qgnn.js">The network</a></p></footer>''',
'''<script>(async()=>{const $=i=>document.getElementById(i),P=(await(await fetch('../data/talmud/parallels.json')).json()).pairs,T=r=>r.replace(/ \\d+[ab]:\\d+$/,'');let at=12;
const L=r=>{const a=document.createElement('a');a.href='https://www.sefaria.org/'+r.replace(/ (\\d+[ab]):(\\d+)$/,'.$1.$2').replace(/ /g,'_');a.textContent=r;return a};
for(const t of [...new Set(P.flatMap(p=>[T(p[1]),T(p[2])]))].sort())$('tr').add(new Option(t,t));
const show=()=>{const t=$('tr').value,S=t?P.filter(p=>T(p[1])===t||T(p[2])===t):P;$('list').replaceChildren(...S.slice(0,at).map(p=>{const li=document.createElement('li'),b=document.createElement('bdi'),d=document.createElement('p');b.lang='arc';b.dir='rtl';b.textContent=p[3];d.className='vb-meta';d.append(L(p[1]),' and ',L(p[2]),' · '+p[0]+' words');li.append(b,d);return li}));$('n').textContent=S.length.toLocaleString('en')+' pairs';$('more').hidden=S.length<=at};
$('tr').onchange=()=>{at=12;show()};$('more').onclick=()=>{at+=24;show()};show();
const get=async f=>{for(const b of ['https://raw.githubusercontent.com/nicholaskouns-create/Kiliani/main/docs/data/','../data/'])try{const r=await fetch(b+f);if(r.ok)return r.json()}catch{}};const r=await get('talmud/rounds.json');if(r)$('now').textContent=r.rounds.at(-1).precision.toFixed(3)})()</script>''')

# ---- Targem ---------------------------------------------------------------------------------
frame("targem/index.html", "Targem — Aramaic into English", '<a href="../talmud/">Talmud</a><a href="../nephilim/">Nephilim</a><a href="../men-d-rish/">From the Head</a><a href="../linguae/">Linguae</a>', f'''
<header class="mx-top"><h1>Targem</h1><p class="vb-sub">Aramaic into English, word by word</p><p><i>Targem</i> means “translate”. Write or paste Aramaic, or the Hebrew of the Talmud, and touch any word for its senses. Name a page of the Talmud and the published translation stands beneath.</p></header>
<section id="work" class="tg"><form id="pg"><label for="ref">A page of the Talmud</label><div class="mx-row"><input id="ref" value="Sotah 35a:10" placeholder="Sotah 35a:10" autocomplete="off" spellcheck="false"><button class="chip">Open</button></div></form>
<label for="tx">Aramaic</label><textarea id="tx" lang="arc" dir="rtl" rows="4" spellcheck="false">ולא היא כי הוו מברי אבילי תותי ארזי הוו מברי וכי חזינהו סלקו יתבי באילני שמעי דקאמרי קחזינן אינשי דדמו לקמצי באילני</textarea>
<p id="st" role="status">Loading the table, 4 MB…</p>
<h2>Word by word</h2><ol id="wd" class="tg-w" dir="rtl"></ol><div id="sn" class="tg-s" aria-live="polite"></div>
<div id="hb" hidden><h2>The published translation</h2><p id="hu" class="tg-h"></p><p class="vb-meta">Words in bold are literal, the rest is explanation. The William Davidson Talmud, Koren and Steinsaltz, CC BY-NC. <a id="hl">Read the page on Sefaria</a></p></div>
<h2>Machine draft</h2><p id="dr" class="tg-d"></p><p class="vb-meta">Made phrase by phrase. It does well with the Talmud's working phrases and badly with idiom and long sentences.</p></section>
<section id="how"><h2>How it learned</h2><p>From 67,266 passages of the Talmud set beside their literal English. It was tested on 3,000 passages from five tractates it never saw: BLEU {TG[0]}, and {TG[1]} without scoring each phrase backward as well as forward, P(Aramaic | English). It met a word it did not know {TG[2]}% of the time.</p>
<p>This is phrase-based statistical translation, an established method. S. Liebeskind, C. Liebeskind and D. Bouhnik used it from <a href="https://doi.org/10.1145/3627168">Aramaic into Hebrew</a>. The text and the English it learned from are The William Davidson Talmud on <a href="https://www.sefaria.org/">Sefaria</a>, CC BY-NC, and its table carries the same licence.</p></section>
<footer><p><a href="{GH}tools/targem.py">How it is taught</a> · <a href="{GH}docs/assets/targem.js">The translator</a></p></footer>''', '<script src="../assets/targem.js"></script><script src="../assets/targem-page.js"></script>')

# ---- Machina ---------------------------------------------------------------------------------
frame("machina/index.html", "Machina Ex Deus — The engine that learns", '<a href="../talmud/">Talmud</a><a href="../geographia/#me">The Me</a><a href="../nephilim/">Nephilim</a>', f'''
<header class="mx-top"><h1>Machina Ex Deus</h1><p class="vb-sub">The engine that learns, and keeps its failures</p><p>Once a day it wakes. It reads what Nicholas Kouns's other instruments have measured, gives the reader of the <a href="../talmud/">Talmud</a> one more round of learning, and writes down everything it got wrong.</p></header>

<section id="cube"><h2>The state on the cube</h2><div class="mx-cube"><canvas id="cv" width="720" height="640" role="img" aria-label="A cube of five by five by five cells. Each cell is one coordinate of the state; blue is positive, red is negative."></canvas><div><p>Five readings, over the last five days, each passed through five functions: 5 × 5 × 5 = 125 numbers, one for every cell.</p><p class="mx-big" id="occ"></p><p id="occl"></p><p class="mx-row"><button type="button" class="chip" id="one">One step</button><button type="button" class="chip" id="ten">Ten steps</button><button type="button" class="chip" id="back">Today's state</button></p><p id="left" role="status"></p></div></div></section>

<section id="law"><h2>The law</h2><div class="mx-law"><p>ℋ = V₂ ⊗ V₂ ⊗ V₂, dim ℋ = 125</p><p>K = (C − 6)(C − 30), A = K²</p><p>ρₙ₊₁ = (I − A/99144) ρₙ</p><p>ℰ = ½⟨ρ, Aρ⟩, dℰ/dt = −‖Aρ‖² ≤ 0</p><p>ρₙ → Pρ₀, ‖Γⁿ − P‖ = (15/17)ⁿ</p><p>125 → 47 → 5</p></div><p>Nicholas Kouns's evolution law, with A as its generator. A = K² is never negative, so its energy can only fall, and every state settles into the same 47 dimensions. K alone reaches −140 and would drive 55 dimensions apart. The step above runs this law in your browser, on the real 125 by 125 operator. On the cube the coordinates are π(x, y, z) = 25x + 5y + z. <a href="https://nicholaskouns-create.github.io/Identity/leri/apotheosis/">The theorem and its certificate</a></p></section>

<section id="senses"><h2>What it reads</h2><ul class="mx-senses" id="src"></ul></section>

<section id="learning"><h2>What it has learned</h2><figure><svg id="ch" class="vb-map" viewBox="0 0 390 200" role="img" aria-label="Held-out precision after each round of learning"></svg><figcaption>Average precision on five tractates the network never learns from, after each round. An open circle is a round whose update was set aside because it made the network worse on passages held for checking.</figcaption></figure><p id="sum"></p>
<p class="mx-row"><button type="button" class="chip" id="run">Run the next round here</button></p><p id="out" role="status"></p></section>

<section id="failures"><h2>What it got wrong</h2><p>Every wrong judgement is kept, with the round, the pair and how sure the network was. They come back in later rounds, weighed by how common failures really are. Returned alone, they made it worse: it came to expect a trap everywhere.</p><ol id="fl" class="mx-list"></ol><p id="fn"></p></section>
<footer><p>Each step is chained to the one before by SHA-256. The engine writes only its own two data folders. <a href="../data/machina/state.json">Its steps</a> · <a href="../data/talmud/rounds.json">Its rounds</a> · <a href="../data/talmud/failures.jsonl">Its failures</a> · <a href="{GH}tools/machina.cjs">The step</a> · <a href="{GH}docs/assets/machina.js">The carrier</a></p></footer>''',
'<script src="../assets/machina.js"></script><script src="../assets/machina-page.js"></script>')

# ---- the Me ------------------------------------------------------------------------------------
gaz = {}
for f in sorted((D/"data/geographia").glob("places-*.json")):
    for r in json.loads(f.read_text(encoding="utf-8")): gaz[r["id"]] = r
E1, E2 = "https://etcsl.orinst.ox.ac.uk/section1/tr131.htm", "https://etcsl.orinst.ox.ac.uk/section1/tr113.htm"
S = lambda r: f'https://www.sefaria.org/{r}'
ME = [("912910", "Nippur", [-2500, -1600], "Enki says he brought the crafts from the E-kur, Enlil's house, to Eridu.", [("Enki and the World Order, 61–80", E2)], "Calneh of Genesis 10:10 is <i>Nofar Ninfi</i>.", [("Yoma 10a", S("Yoma.10a.4"))]),
 ("912845", "Eridu", [-2500, -1600], "Here Enki kept the Me, in the abzu, and here he gave them to Inana.", [("Inana and Enki, segments C and D", E1)], "", []),
 ("912986", "Uruk", [-2500, -1600], "Inana's city. The Boat of Heaven brought the Me here past seven stops.", [("Inana and Enki, segment H", E1)], "Erech of Genesis 10:10 is <i>Orikhot</i>.", [("Yoma 10a", S("Yoma.10a.4"))]),
 ("996877399", "Eanna", [-2500, -100], "The House of Heaven at Uruk. In the poem Inana's minister is minister of the E-ana.", [("Inana and Enki, segment H", E1)], "", []),
 ("454450225", "Emekiliburur", [-1800, -100], "A temple in Babylon: House which Gathers All the Me's.", [("Pleiades, from Tintir IV", gaz["454450225"]["uri"])], "", []),
 ("189727829", "Emeurur", [-1800, -100], "A temple in Babylon: House which Gathers the Me's.", [("Pleiades, from Tintir IV", gaz["189727829"]["uri"])], "", []),
 ("607767545", "Emesikila", [-1800, -100], "A temple in Babylon: House of Pure Me's.", [("Pleiades, from Tintir IV", gaz["607767545"]["uri"])], "", []),
 ("777728190", "Eurmeiminanki", [-1800, -100], "The ziggurat of Nabû at Borsippa: House which Gathers the Seven Me's of Heaven and Underworld.", [("Pleiades", gaz["777728190"]["uri"])], "“Babel and Borsif are an evil sign for Torah,” says Rav Yosef, on the page that tells what became of the Tower.", [("Sanhedrin 109a", S("Sanhedrin.109a.7"))]),
 ("893951", "Babylon", [-1800, 500], "The city of the three temples above.", [], "“The house of Bel in Babylon, the house of Nebo”: first in a list of fixed houses of worship of the nations.", [("Avodah Zarah 11b", S("Avodah_Zarah.11b.8"))])]
VB = (43.55, 46.45, 30.45, 33.45); X_ = lambda lo: (lo-VB[0])*134; Y_ = lambda la: (VB[3]-la)*157; seen = set()
for r in gaz.values():
    lo, la = r["longitude"], r["latitude"]
    if lo and VB[0] < lo < VB[1] and VB[2] < la < VB[3]: seen.add((round(X_(lo)/2.6), round(Y_(la)/2.6)))
dots = "".join(f"M{x*2.6:.1f} {y*2.6:.1f}h0" for x, y in sorted(seen)); pt = lambda i: (X_(gaz[i]["longitude"]), Y_(gaz[i]["latitude"]))
(nx, ny), (ex, ey), (ux, uy), (bx, by), (zx, zy) = map(pt, ("912910", "912845", "912986", "893951", "893964"))
q = lambda t, a, m, b: (1-t)**2*a+2*t*(1-t)*m+t*t*b; mx, my = (ex+ux)/2+34, (ey+uy)/2-6
stops = "".join(f'<circle cx="{q(t, ex, mx, ux):.1f}" cy="{q(t, ey, my, uy):.1f}" r="2.6" fill="#f6f4ed" stroke="#934526" stroke-width="1.4"/>' for t in [i/8 for i in range(1, 8)])
svg = (f'<svg class="vb-map me-map" viewBox="0 0 390 472" role="img" aria-label="The journey of the Me: from Nippur to Eridu, by boat to Uruk past seven stops, and the temples named for them at Babylon and Borsippa."><path d="{dots}" stroke="#b9c4ba" stroke-width="1.8" stroke-linecap="round"/>'
  f'<g fill="none" stroke-width="1.6"><path d="M{nx:.0f} {ny:.0f}Q{nx+118:.0f} {(ny+ey)/2:.0f} {ex:.0f} {ey:.0f}" stroke="#7a4a96" stroke-dasharray="4 4"/><path d="M{ex:.0f} {ey:.0f}Q{mx:.0f} {my:.0f} {ux:.0f} {uy:.0f}" stroke="#934526"/></g>{stops}'
  + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{k}"/><text x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{an}">{t}</text>' for x, y, k, t, dx, dy, an in [(nx, ny, "#7a4a96", "Nippur", 9, -4, "start"), (ex, ey, "#934526", "Eridu", 9, 12, "start"), (ux, uy, "#934526", "Uruk", -9, 4, "end"), (bx, by, "#246b9a", "Babylon, three temples", 9, -4, "start"), (zx, zy, "#246b9a", "Borsippa, the ziggurat", 9, 12, "start")]) + "</svg>")
ln = lambda L: " · ".join(f'<a href="{h(u)}">{h(t)}</a>' for t, u in L)
li = "".join(f'<li><b>{n}</b><span>{t} {ln(s)}{"<br>In the Talmud: "+tt+" "+ln(ts) if tt else ""}</span></li>' for i, n, w, t, s, tt, ts in ME)
sec = f'''<!-- BEGIN me (tools/machina_pages.py) -->
<link rel="stylesheet" href="../assets/verbum.css"><section class="atlas-panel vb-in" id="me"><h2>Powers that travelled: the Me</h2>
<p>In Sumerian poems the <i>me</i> are the powers that make a city live: kingship and priesthood, the crafts of the scribe, the smith and the builder, music, judgment, even strife. They can be held, given and carried. Enki keeps them at Eridu. Inana loads them on the Boat of Heaven and brings them to Uruk, past seven stops, while Enki sends his creatures to take them back.</p>
<p>Babylon kept the word. Three of its temples and the ziggurat of Borsippa were named for the Me, and the atlas already holds all four. In the same land, centuries later, the rabbis of the <a href="../talmud/">Babylonian Talmud</a> opened Genesis 10 and named the old cities by the names they knew.</p>
{svg}<p>Purple, the crafts come from Nippur to Eridu. Red, the Boat of Heaven, with its seven stops spaced evenly, since most of their names are lost. Blue, the houses named for the Me.</p>
<ol class="vb-places">{li}</ol>
<p>Nicholas Kouns reads the Me as an order that lasts because it is written down: “me → name → inscribe → enact → verify → renew”. That is also how this archive keeps a word, and how <a href="../machina/">Machina Ex Deus</a> keeps what it learns. <a href="../domus-david-babylon.html">Domus David in Babylon</a> · <a href="https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/baru/">Baru</a> · The poems are read in the translation of the Electronic Text Corpus of Sumerian Literature, Oxford.</p></section>
<!-- END me -->
'''
def put(path, name, s, before):
    p = D/path; t = p.read_text(encoding="utf-8"); t = re.sub(rf"<!-- BEGIN {name} .*?<!-- END {name} -->\n", "", t, flags=re.S); assert t.count(before) == 1, (path, before); p.write_text(t.replace(before, s+before), encoding="utf-8")
put("geographia/index.html", "me", sec, "<!-- BEGIN verbum (tools/verbum.py) -->")
put("linguae/index.html", "talmud", f'''<!-- BEGIN talmud (tools/machina_pages.py) -->
<section class="col" id="talmud"><h2>Aramaic that remembers itself</h2><p>The Babylonian Talmud says many things twice, in two tractates, with a word changed. A reader that works backward, from the last word to the first, finds the second telling from the first. <a href="../talmud/">Talmud: passages that remember each other</a> · <a href="../targem/">Targem: Aramaic into English</a></p></section>
<!-- END talmud -->
''', "<!-- BEGIN verbum (tools/verbum.py) -->")
LP = D/"geographia/local-places.json"; L = json.loads(LP.read_text(encoding="utf-8")); L["sacra"] = [p for p in L["sacra"] if not p.get("me")]
for i, n, w, t, s, tt, ts in ME:
    g = gaz[i]; tx = re.sub("<[^>]*>", "", t+(" In the Talmud: "+tt+" ("+ts[0][0]+")" if tt else ""))
    L["sacra"].append(dict(id=i, label=f"{n} · Me", description=tx, latitude=g["latitude"], longitude=g["longitude"], uri=f"{SITE}geographia/#me", coordinateSource=g["uri"], source="Kiliani, the Me · Pleiades CC BY 3.0", precision="city-level reference; not exact building or residence", when=w, me=True))
LP.write_text(json.dumps(L, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
print("talmud, machina, me:", len(ME), "places")
