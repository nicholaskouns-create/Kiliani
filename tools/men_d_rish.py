#!/usr/bin/env python3
"""men_d_rish.py - From the Head: a form in six words, and where each word stands in the Syriac Bible.

The form is Nicholas Kouns's. Every Syriac quotation is cut from the Digital Syriac Corpus files kept in
docs/assets/originals, so a quotation that is not in the source stops the build. Vowel points are left out.

Writes docs/men-d-rish/index.html and docs/data/men-d-rish.json.

    python3 -I tools/men_d_rish.py
    python3 tools/surface_cards.py men-d-rish      # then the share card and the page's tags
"""
import html, json, math, re, zipfile
from pathlib import Path
from urllib.parse import quote
R = Path(__file__).resolve().parent.parent; D = R/"docs"; PAGE = D/"men-d-rish/index.html"
GH = "https://github.com/nicholaskouns-create/Kiliani/blob/main/"; PEN = "https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/ars-sacra/pentekoste.html"
h = lambda s: html.escape(str(s), quote=True)

V = {}
for f in sorted((D/"assets/originals").glob("digital-syriac-corpus-texts-*.zip")):
    z = zipfile.ZipFile(f)
    for n in z.namelist():
        k = Path(n).stem
        if not (n.endswith(".xml") and k.isdigit() and 100 <= int(k) <= 145): continue
        t, ch = z.read(n).decode("utf-8"), "?"
        for m in re.finditer(r"<(div|ab)([^>]*)>([^<]*(?:<(?!ab|div|/ab)[^>]*>[^<]*)*)", t):
            a = re.search(r'\bn="([^"]*)"', m[2])
            if a and m[1] == "div": ch = a[1]
            elif a: V[k, ch, a[1]] = re.sub(r"\s+", " ", re.sub(r"[\u0730-\u074a\u0711\u070f\u0308]", "", re.sub(r"<[^>]+>", "", m[3]))).strip()
HEAD = re.compile(r"ܡܢ ܕܪܝܫ(?![\u0710-\u072f])")
def cut(k, c, v, words):
    assert words in V[k, str(c), str(v)], (k, c, v, words); return words
def syr(s, mark=""): return f'<bdi lang="syc" dir="rtl">{h(s).replace(mark, f"<mark>{mark}</mark>") if mark else h(s)}</bdi>'
corpus = lambda k: f"https://syriaccorpus.org/{k}"
targem = lambda s: "../targem/#lang=syc&text=" + quote(s)

W = [
 dict(id="introduction", part="Introduction", word="ܡܥܠܬܐ", tr="maʿʿaltā", sense="an entering", kind="A dictionary word", ref="Hebrews 4:1", src=("137", 4, 1), q="ܡܘܠܟܢܐ ܕܡܥܠܬܐ ܕܠܢܝܚܬܗ", en="the promise of entrance into his rest",
      note="From the verb to go in. Akopian’s dictionary gives entrance, inauguration and introduction for it. Here the door is still a promise."),
 dict(id="capitulation", part="Capitulation", word="ܡܫܠܡܢܘܬܐ", tr="mašlmānūtā", sense="a handing over", kind="A dictionary word", ref="Mark 7:13", src=("119", 7, 13), q="ܡܫܠܡܢܘܬܐ ܕܐܫܠܡܬܘܢ", en="the tradition that you have handed down",
      note="One word for tradition, translation, capitulation and surrender. What is given up and what is handed on are the same act. In this verse the word is under judgement: Jesus is speaking of a tradition that has pushed God’s word aside. The verse shows what the word means, and that a handing on can also go wrong."),
 dict(id="improvisation", part="Improvisation", word="ܡܢ ܫܠܝܐ", tr="men šelyā", sense="out of the stillness", kind="A chosen rendering", ref="Acts 2:2", src=("122", 2, 2), q="ܗܘܐ ܡܢ ܫܠܝܐ ܡܢ ܫܡܝܐ ܁ ܩܠܐ ܂ ܐܝܟ ܪܘܚܐ ܥܙܝܙܬܐ", en="suddenly there was, from heaven, a sound like a mighty wind",
      note="The ordinary Syriac for suddenly. By itself šelyā is quiet, calm, silence. No Syriac word for improvisation was found, and this phrase was chosen because it says where the unplanned note comes from."),
 dict(id="recapitulation", part="Recapitulation", word="ܡܢ ܕܪܝܫ", tr="men d-rīš", sense="from the head", kind="A chosen rendering, with a verse behind it", ref="Ephesians 1:10", src=("128", 1, 10), q="ܕܟܠܡܕܡ ܡܢ ܕܪܝܫ ܢܬܚܕܬ ܒܡܫܝܚܐ", en="that everything be made new, from the head, in the Messiah",
      note="Again, anew, from the beginning. The Greek of this verse is ἀνακεφαλαιώσασθαι, the word that Irenaeus made into a theology of recapitulation. The Syriac answers it with the head."),
 dict(id="conclusion", part="Conclusion", word="ܫܘܠܡܐ", tr="šūlāmā", sense="completion", kind="A dictionary word", ref="Luke 1:45", src=("120", 1, 45), q="ܕܗܘܐ ܫܘܠܡܐ ܠܐܝܠܝܢ ܕܐܬܡܠܠ ܥܡܗ", en="that there is completion for the things that were spoken with her",
      note="End, fulfilment, consummation. Elizabeth says it to Mary. The end is a promise kept."),
 dict(id="introduction-again", part="Introduction", word="ܡܥܠܬܐ", tr="maʿʿaltā", sense="an entering", kind="The first word again", ref="2 Peter 1:11", src=("140", 1, 11), q="ܡܥܠܬܐ ܕܡܠܟܘܬܐ ܕܠܥܠܡ", en="the entrance of the kingdom that is forever",
      note="At the start the entrance was promised. Here it is given."),
]
for w in W:
    cut(*w["src"], w["q"]); w["mark"] = next(x for x in ("ܕ"+w["word"], w["word"]) if x in w["q"])

# every verse of the Syriac New Testament that says men d-rish
NAMES = {("121", "3", "3"): ("John 3:3", 1, "ܡܬܝܠܕ ܡܢ ܕܪܝܫ", "born from the head"), ("121", "3", "7"): ("John 3:7", 1, "ܠܡܬܝܠܕܘ ܡܢ ܕܪܝܫ", "to be born from the head"),
 ("126", "3", "1"): ("2 Corinthians 3:1", 0, "ܡܫܪܝܢܢ ܠܢ ܬܘܒ ܡܢ ܕܪܝܫ", "do we begin again, from the head?"), ("127", "4", "9"): ("Galatians 4:9", 0, "ܘܡܢ ܕܪܝܫ ܨܒܝܬܘܢ ܠܡܫܬܥܒܕܘ", "and from the head you wish to be enslaved"),
 ("127", "4", "19"): ("Galatians 4:19", 1, "ܕܡܢ ܕܪܝܫ ܡܚܒܠ ܐ̱ܢܐ", "for whom I am in labour from the head"), ("128", "1", "10"): ("Ephesians 1:10", 0, "ܡܢ ܕܪܝܫ ܢܬܚܕܬ", "be made new from the head"),
 ("135", "3", "5"): ("Titus 3:5", 1, "ܒܣܚܬܐ ܕܡܘܠܕܐ ܕܡܢ ܕܪܝܫ", "by the washing of the birth that is from the head"), ("137", "6", "6"): ("Hebrews 6:6", 0, "ܕܡܢ ܕܪܝܫ ܢܬܚܕܬܘܢ ܠܬܝܒܘܬܐ", "to be renewed from the head to repentance"),
 ("139", "1", "3"): ("1 Peter 1:3", 1, "ܐܘܠܕܢ ܡܢ ܕܪܝܫ", "he gave us birth from the head"), ("139", "1", "23"): ("1 Peter 1:23", 1, "ܕܡܢ ܕܪܝܫ ܐܬܝܠܕܬܘܢ", "you who were born from the head"),
 ("144", "1", "20"): ("Jude 20", 0, "ܐܬܒܢܘ ܡܢ ܕܪܝܫ", "be built up from the head")}
hits = {k: len(HEAD.findall(t)) for k, t in V.items() if HEAD.search(t)}
assert set(hits) == set(NAMES), set(hits) ^ set(NAMES)
for k, n in NAMES.items(): cut(*k, n[2])
birth = [n for n in NAMES.values() if n[1]]; NUM = {5: "five", 6: "six", 11: "eleven", 12: "twelve"}

ROOT = [("ܐܫܠܡܬܘܢ", "ašlemtūn", "you handed over", "Mark 7:13", ("119", 7, 13), "the verb: to hand over, to give up, to complete"), ("ܡܫܠܡܢܘܬܐ", "mašlmānūtā", "tradition, surrender", "Mark 7:13", ("119", 7, 13), "Capitulation"),
        ("ܫܘܠܡܐ", "šūlāmā", "completion", "Luke 1:45", ("120", 1, 45), "Conclusion"), ("ܫܠܡܐ", "šlāmā", "peace", "John 14:27", ("121", 14, 27), "“Peace I leave with you”")]
for r in ROOT: cut(*r[4], r[0])
FILL = [("Acts 2:1", ("122", 2, 1), "ܐܬܡܠܝܘ ܝܘܡܬܐ ܕܦܢܛܩܘܣܛܐ", "ܐܬܡܠܝܘ", "the days of Pentecost were filled", "συμπληροῦσθαι"), ("Acts 2:2", ("122", 2, 2), "ܘܐܬܡܠܝ ܗ̱ܘܐ ܡܢܗ ܆ ܟܠܗ ܒܝܬܐ", "ܘܐܬܡܠܝ", "and the whole house was filled with it", "ἐπλήρωσεν"), ("Acts 2:4", ("122", 2, 4), "ܘܐܬܡܠܝܘ ܟܠܗܘܢ ܒܪܘܚܐ ܕܩܘܕܫܐ", "ܘܐܬܡܠܝܘ", "and all of them were filled with the Holy Spirit", "ἐπλήσθησαν")]
for r in FILL: cut(*r[1], r[2])

def ring():
    cx, cy, r = 300, 250, 168; P = [(cx+r*math.sin(2*math.pi*i/5), cy-r*math.cos(2*math.pi*i/5)) for i in range(5)]; o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#99f4cc" stroke-width="2"/>']
    for i in range(5):   # direction of travel
        a = 2*math.pi*(i+.5)/5; x, y = cx+r*math.sin(a), cy-r*math.cos(a); o.append(f'<path d="M-6 -6L6 0L-6 6" transform="translate({x:.1f},{y:.1f}) rotate({math.degrees(a):.1f})" fill="none" stroke="#99f4cc" stroke-width="2.4"/>')
    T = [("middle", 0, -66, 0), ("start", 24, -14, 1), ("start", 22, 24, 2), ("end", -22, 24, 3), ("end", -24, -14, 4)]
    for (x, y), (an, dx, dy, i) in zip(P, T):
        w = W[i]; big = i == 0
        o.append(f'<a href="#{w["id"]}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{12 if big else 8}" fill="{"#99f4cc" if big else "#ffad68"}"/><text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" class="s">{w["word"]}</text><text x="{x+dx:.1f}" y="{y+dy+27:.1f}" text-anchor="{an}" class="l">{"Introduction, first and last" if big else w["part"]}</text></a>')
    return f'<svg class="mr-ring" viewBox="-20 0 640 470" role="img" aria-label="The six words on a circle. Introduction stands at the top, as the first word and the last.">{"".join(o)}<text x="{cx}" y="{cy-4}" text-anchor="middle" class="c">From the head</text><text x="{cx}" y="{cy+26}" text-anchor="middle" class="l">and back to it</text></svg>'

def entry(w):
    k, c, v = w["src"]
    return f'''<li id="{w["id"]}" style="--c:{"#246b9a" if w["kind"].startswith("A chosen") else "#934526"}"><p class="vb-date">{h(w["part"])}</p><p class="vb-word"><span class="vb-form">{syr(w["word"])}</span> <i>{w["tr"]}</i> <span class="vb-tr">{h(w["sense"])}</span></p>
<blockquote class="vb-q">{syr(w["q"], w["mark"])}</blockquote><p class="vb-en">{h(w["en"][0].upper()+w["en"][1:])}. <span>{h(w["ref"])}</span></p><p>{h(w["note"])}</p><p class="vb-meta"><b>{h(w["kind"])}</b> · <a href="{corpus(k)}">The Syriac text</a> · <a href="{targem(w["q"])}">Word by word in Targem</a></p></li>'''

tags = ""
if PAGE.exists():
    m = re.search(r"</title>\n(.*?)<!-- /tags -->", PAGE.read_text(encoding="utf-8"), re.S); tags = m[1] if m else ""
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata&family=Noto+Sans+Syriac&display=swap">'
CSS = '''<style>.mr [lang=syc]{font-family:"Noto Sans Syriac","Estrangelo Edessa",serif}.mr mark{background:#f4e6d8;color:#7a3218;padding:0 .1em}.mr .vb-big{font-size:clamp(3.4rem,11vw,6.4rem)}
.mr-panel{background:#103b3c;border-radius:4px;padding:1rem}.mr-ring{display:block;width:100%;max-width:640px;height:auto;margin:auto}.mr-ring text{fill:#f6f4ed}.mr-ring .s{font:27px "Noto Sans Syriac",serif}.mr-ring .l{font:15px system-ui,sans-serif;fill:#cfe0d8}.mr-ring .c{font:italic 25px Literata,Georgia,serif}.mr-ring a:hover .l{text-decoration:underline}
.mr-list{list-style:none;margin:.6rem 0 0;padding:0}.mr-list li{display:grid;grid-template-columns:9.5rem 1fr minmax(0,1.1fr);gap:.2rem 1.2rem;align-items:baseline;padding:.7rem 0;border-top:1px solid #b5c0b7}.mr-list li.on{border-top-color:#934526}.mr-list b{font:400 1.05rem/1.4 Georgia,serif;color:#103b3c}.mr-list .on b{color:#934526}.mr-list bdi{font-size:1.3rem;line-height:1.7;text-align:right}.mr-list small{display:block;font:14px/1.5 system-ui,sans-serif;color:#445858}
.mr .mr-list small bdi{font-size:1.05em;line-height:inherit;text-align:left}.mr section p>[lang=syc]{font-size:1.2em}
@media(max-width:640px){.mr-list li{grid-template-columns:1fr}.mr-list bdi{text-align:left}.mr-ring .s{font-size:31px}.mr-ring .l{font-size:19px}}</style>'''
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>From the Head — A form in six words</title>
{tags}<!-- /tags --><meta name="author" content="Nicholas Shane Kouns"><meta name="theme-color" content="#f6f4ed">{FONTS}<link rel="stylesheet" href="../assets/kiliani.css"><link rel="stylesheet" href="../spectral-folio.css"><link rel="icon" href="../assets/vatican/favicon.svg"><link rel="stylesheet" href="../assets/surface.css"><link rel="stylesheet" href="../assets/verbum.css">{CSS}<script defer src="../assets/surface.js"></script></head>
<body class="vb mr"><div class="sf-imprint"><span>Nicholas Kouns</span><a href="../bibliotheca.html">Bibliotheca</a></div><div class="wrap"><nav class="site"><a class="brand" href="../">Kiliani</a><a href="../nephilim/">Nephilim</a><a href="../targem/">Targem</a><a href="../linguae/#verbum">Linguae</a><a href="{PEN}">Pentēkostē</a></nav>
<header class="vb-hero"><p class="vb-big">{syr("ܡܢ ܕܪܝܫ")}</p><div><h1>From the Head</h1><p class="vb-sub">A form in six words</p><p>Introduction. Capitulation. Improvisation. Recapitulation. Conclusion. Introduction. Nicholas Kouns wrote the line in December 2026, as a form for a piece of music and for a life. Then he asked for it in Aramaic. In Syriac, the Aramaic of the early Church, the words turn out to know each other.</p><p class="vb-by">Nicholas Shane Kouns</p></div></header>

<section id="form"><h2>The form</h2><p>Classical sonata form goes from exposition through development to recapitulation. This one puts surrender where the theme is set out, and improvisation where it is developed. Its last word is its first, so the end opens.</p><figure><div class="mr-panel">{ring()}</div></figure></section>

<section id="words"><h2>The six words, and where they stand</h2><p>Each word is shown in a verse of the Syriac New Testament. Three are dictionary words for their part of the form. Two, marked blue, are chosen renderings.</p><ol class="vb-line">{"".join(entry(w) for w in W)}</ol></section>

<section id="root"><h2>Surrender, completion, peace</h2><p>The second word and the fifth grow from one root, š-l-m. So does the Syriac for peace.</p><div class="vb-root"><p class="vb-stem">{syr("ܫ ܠ ܡ")}<span>š-l-m, to be whole, to be complete</span></p><ul>{"".join(f'<li style="--c:#934526"><a href="{corpus(k[0])}">{syr(a)}<i>{b}</i><b>{h(c)}</b><span>{h(d)} · {h(e)}</span></a></li>' for a, b, c, d, k, e in ROOT)}</ul></div></section>

<section id="head"><h2>Four languages, one head</h2><p><i lang="la">Recapitulation</i> has a head in it. Latin <i lang="la">capitulum</i>, a chapter or heading, is a little <i lang="la">caput</i>. Greek <bdi lang="grc">ἀνακεφαλαιώσασθαι</bdi> comes through <bdi lang="grc">κεφάλαιον</bdi>, the main point, from <bdi lang="grc">κεφαλή</bdi>. Syriac says <i>men d-rīš</i>, from the <i>rīšā</i>. And when a musician is sent back to the beginning, the page says <i lang="it">da capo</i>.</p>
<h3>Born from the head</h3><p>The phrase stands in {NUM[len(hits)]} verses of the Syriac New Testament, {NUM[sum(hits.values())]} times. In {NUM[len(birth)]} of those verses, marked red, it is about birth. “Unless one is born again” is, in Syriac, unless one is born <i>men d-rīš</i>.</p>
<ul class="mr-list">{"".join(f'<li{" class=on" if n[1] else ""}><b>{h(n[0])}</b><span>{h(n[3][0].upper()+n[3][1:])}</span>{syr(n[2], "ܡܢ ܕܪܝܫ")}</li>' for n in NAMES.values())}</ul></section>

<section id="pentecost"><h2>Pentecost, heard in Syriac</h2><p>The middle of the form comes from the Pentecost story, and the Syriac tells it with fewer different words than the Greek. <a href="{PEN}">Pentēkostē · The Geometry of Sacred Time</a> gathers the Hebrew, Greek and Latin witnesses to the feast. This is a Syriac companion to its <a href="{PEN}#lexicon">lexical concordance</a>.</p>
<h3>One word for the wind and the Spirit</h3><p>In Greek the sound from heaven is like a rushing <bdi lang="grc">πνοή</bdi>, and two verses later they are filled with holy <bdi lang="grc">πνεῦμα</bdi>. Syriac uses <i>rūḥā</i> both times: {syr("ܪܘܚܐ ܥܙܝܙܬܐ")}, a mighty wind, and {syr("ܪܘܚܐ ܕܩܘܕܫܐ")}, the Spirit of holiness. The wind here is feminine: <i>ʿazzīztā</i>, mighty, has the feminine ending. <a href="../ruha/">Rūḥā</a> follows that word.</p>
<h3>One verb for the days, the house and the people</h3><p>Greek uses three different verbs. Syriac says the same one three times.</p>
<ul class="mr-list">{"".join(f'<li><b>{h(a)}</b><span>{h(e[0].upper()+e[1:])}<small>Greek <bdi lang="grc">{g}</bdi></small></span>{syr(q, m)}</li>' for a, _, q, m, e, g in FILL)}</ul>
<p>The days are filled, then the house, then everyone in it.</p>
<h3>The first day and the fiftieth</h3><p>Pentecost is seven weeks and a day. The <a href="{PEN}#formalism">sacred-time model</a> on the Pentēkostē page puts it in one line: day 1 and day 50 are different dates with the same place in the week. Both are Sunday. The form above closes the same way. The last <i>Introduction</i> is a later moment than the first, and it stands where the first one stood.</p></section>

<section id="known"><h2>What was known, and what is new here</h2><p>The meanings are standard. Arman Akopian’s <a href="https://www.gorgiaspress.com/Images/uploaded/Arman%20Akopian%20Download/Akopian_Syriac_English_Dictionary.pdf">Syriac–English dictionary</a> gives tradition, capitulation and surrender for one word, and <a href="https://sedra.bethmardutho.org/">SEDRA</a> gives both <i>suddenly</i> and <i>silence</i> for <i>šelyā</i>. J. W. Etheridge already heard the beginning in the Syriac of Ephesians 1:10. Neil Douglas-Klotz, in <a href="https://abwoon.org/wp-content/uploads/2013/10/ReadingJohn.pdf">Reading John in Bereshit Time</a> (2003), read <i>men d-rīš</i> in John 3 as birth from the first beginning.</p>
<p>The form is Nicholas Kouns’s: these six parts, in this order, returning to the first. So is the setting of it beside the fiftieth day. A short web search on 30 December 2026 found no earlier use of the six words together.</p>
<p>The oldest Peshitta New Testament has 22 books. 2 Peter and Jude came into Syriac later, so the last <i>maʿʿaltā</i> and the verse from Jude are younger than the rest.</p></section>
<footer><p>Syriac text from the <a href="https://syriaccorpus.org/">Digital Syriac Corpus</a>, transcribed by George A. Kiraz, encoded by James E. Walters, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, shown here without its vowel points. English renderings are made for this archive. Greek from the SBL Greek New Testament. <a href="../data/men-d-rish.json">The words, as data</a> · <a href="{GH}tools/men_d_rish.py">The method</a></p></footer></div></body></html>
'''
PAGE.parent.mkdir(exist_ok=True); PAGE.write_text(page, encoding="utf-8")
(D/"data/men-d-rish.json").write_text(json.dumps(dict(title="From the Head: a form in six words", author="Nicholas Shane Kouns", date="2026-12", source="Digital Syriac Corpus, CC BY 4.0", related=[PEN],
  form=[dict(part=w["part"], syriac=w["word"], transliteration=w["tr"], sense=w["sense"], kind=w["kind"], citation=w["ref"], quotation=w["q"], translation=w["en"], source=corpus(w["src"][0])) for w in W],
  men_d_rish=[dict(citation=n[0], times=hits[k], birth=bool(n[1]), quotation=n[2], translation=n[3]) for k, n in NAMES.items()]), ensure_ascii=False, indent=1)+"\n", encoding="utf-8")
print(len(hits), "verses,", sum(hits.values()), "times,", len(birth), "of birth")
