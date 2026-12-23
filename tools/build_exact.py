#!/usr/bin/env python3
"""build_exact.py - carry the measured results to the pages that already hold their subject.

Reads   texts/passio-minor/collation/data/   variants, stemma_signal, vienna-silences
        docs/data/latin-habits.json          tools/latin_habits.py
Writes, between markers or field by field:
        docs/verification.html               counts, affinities with ranges, Emmerich's silences
        docs/geographia/index.html           Latin through time
        docs/geographia/local-places.json    date and spelling on each manuscript's map record
        docs/data/variant-witness-resolver.json, spatial-relationship-index.json
        texts/passio-minor/collation/README.md   the affinity table

    python3 tools/build_exact.py
"""
import html, json, re
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "texts/passio-minor/collation/data"
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
V = load(DATA / "variants.json"); S = load(DATA / "stemma_signal.json"); Q = load(DATA / "vienna-silences.json")
H = load(ROOT / "docs/data/latin-habits.json")
LAB = {"Sg": "Sg", "V": "V", "M1": "M¹", "M2": "M²", "Ad": "Ad", "W": "W", "P": "P"}
e = html.escape
sg = lambda s: f'<span class="sg">{LAB[s]}</span>'
notes = len({(v["page_printed"], v["lemma_no"]) for v in V})

def splice(rel, name, body, md=False):
    p = ROOT / rel; t = p.read_text(encoding="utf-8")
    a, b = f"<!-- BEGIN {name} (tools/build_exact.py) -->", f"<!-- END {name} -->"
    i, j = t.index(a), t.index(b)
    p.write_text(t[:i] + a + "\n" + body.strip("\n") + "\n" + t[j:], encoding="utf-8")

# ------------------------------------------------------------------ verification.html
k = Counter(v["kind"] for v in V); order = ["wording", "omission", "spelling", "order", "second hand", "note", "as printed"]
says = {"wording": "another word or form", "omission": "words left out", "spelling": "the same word, spelled another way", "order": "the same words, in another order",
        "second hand": "a later correction is reported", "note": "his remark on the page itself", "as printed": "only confirms his text"}
splice("docs/verification.html", "counts", f'''    <div class="scroll">
      <table>
        <thead><tr><th>Measure</th><th>Value</th></tr></thead>
        <tbody>
          <tr><td>Notes, across 8 pages</td><td class="num">{notes}</td></tr>
          <tr><td>Readings</td><td class="num">{len(V)}</td></tr>
          <tr><td>Carrying a witness</td><td class="num">{sum(v["parsed"] for v in V)} &nbsp;({100 * sum(v["parsed"] for v in V) / len(V):.0f}%)</td></tr>
        </tbody>
      </table>
    </div>
    <p>Each reading is measured against the text Emmerich prints, typed from the same pages:</p>
    <div class="scroll">
      <table>
        <thead><tr><th>Kind</th><th>What it means</th><th>n</th></tr></thead>
        <tbody>
''' + "\n".join(f'          <tr><td>{x}</td><td>{says[x]}</td><td class="num">{k[x]}</td></tr>' for x in order) + '''
        </tbody>
      </table>
    </div>''')
top = max(S["citations"].values())
t = (ROOT / "docs/verification.html").read_text(encoding="utf-8")
for w, n in S["citations"].items():                    # the bars of the witness table
    t = re.sub(rf'(<tr><td><span class="sg">{LAB[w]}</span></td>(?:(?!</tr>).)*?<span class="bar"><span class="num">)\d+(</span><i style="--w:)[\d.]+',
               lambda m: f"{m[1]}{n}{m[2]}{n / top:.3f}", t, count=1, flags=re.S)
(ROOT / "docs/verification.html").write_text(t, encoding="utf-8")
P = S["pairs"]; mx = P[0]["affinity"]
splice("docs/verification.html", "affinity", '''    <div class="scroll">
      <table>
        <thead><tr><th>Pair</th><th>Agree</th><th>Oppose</th><th>Affinity</th><th>95% range</th></tr></thead>
        <tbody>
''' + "\n".join(f'''          <tr><td>{"–".join(sg(x) for x in p["pair"].split("-"))}</td><td class="num">{p["agreements"]}</td><td class="num">{p["oppositions"]}</td>
              <td><span class="bar"><span class="num">{p["affinity"]:.3f}</span><i style="--w:{p["affinity"] / mx:.3f}"></i></span></td><td class="num">{p["range_95"][0]:.2f}–{p["range_95"][1]:.2f}</td></tr>''' for p in P[:9]) + f'''
        </tbody>
      </table>
    </div>
    <p>{sg("Sg")}–{sg("M1")} = {P[0]["affinity"]:.2f} stands first, and {sg("V")}–{sg("M1")} = {P[1]["affinity"]:.2f} behind it: the three oldest copies group through
      Clm 4585. Two of the three places where {sg("Sg")} and {sg("M1")} part are only <em>Ch-</em> or <em>K-</em> in Kilian's name. The ranges are wide because the pairs meet in few notes.</p>''')
s = Q["summary"]
row = lambda r: f'<tr><td class="num">p. {r["page"]}{" n. " + ", ".join(n.split(".")[1] for n in r["notes"]) if r["notes"] else ""}</td><td lang="la">{e(r["emmerich"]) or "—"}</td><td lang="la">{e(r["vienna"]) or "—"}</td><td class="num">{e(r["where"])}</td></tr>'
quiet = [r for r in Q["places"] if r["status"] != "reported" and r["kind"] != "slip"]
splice("docs/verification.html", "silences", f'''  <section id="silences">
    <h2>When Emmerich is silent</h2>
    <p>Emmerich names a manuscript only where it departs from his text. Does his silence mean that it agrees?
      For Vienna, Cod. 552 the parchment can answer, because it has been <a href="https://github.com/nicholaskouns-create/Kiliani/blob/main/texts/passio-minor/collation/vienna-552-transcription.md">read line by line</a>.</p>
    <p><strong>Vienna differs from his text in {s["places"]} places that are more than spelling. His notes report {s["reported"]} of them.</strong>
      In {s["not_named"]} his note names other manuscripts and not {sg("V")}; in {s["no_note"]} there is no note at all. So his silence about a manuscript is not evidence that it agrees with him,
      and the affinities above, which count only what he names, are drawn from part of the record.</p>
    <details><summary>The {len(quiet)} places he does not report</summary>
      <div class="scroll"><table>
        <thead><tr><th>Emmerich</th><th>He prints</th><th>Vienna has</th><th>Leaf</th></tr></thead>
        <tbody>{"".join(row(r) for r in quiet)}</tbody>
      </table></div>
    </details>
    <details><summary>{len(Q["not_on_the_parchment"])} readings he gives for Vienna that the parchment does not show</summary>
      <div class="scroll"><table>
        <thead><tr><th>Note</th><th>He reports</th><th>The codex has</th><th>Leaf</th></tr></thead>
        <tbody>{"".join(f'<tr><td class="num">p. {r["note"].replace(".", " n. ")}</td><td lang="la">{e(r["says"])}</td><td lang="la">{e(r["codex"])}</td><td class="num">{e(r["where"])}</td></tr>' for r in Q["not_on_the_parchment"])}</tbody>
      </table></div>
    </details>
    <p><a href="data/vienna-silences.json">All the places, as data</a></p>
  </section>''')

# ------------------------------------------------------------------ the README table
splice("texts/passio-minor/collation/README.md", "affinity", "| pair | agree | oppose | affinity | 95% range |\n|---|---|---|---|---|\n" + "\n".join(
    f'| {"–".join(LAB[x] for x in p["pair"].split("-"))} | {p["agreements"]} | {p["oppositions"]} | {p["affinity"]:.3f} | {p["range_95"][0]:.2f}–{p["range_95"][1]:.2f} |' for p in P[:6]))

# ------------------------------------------------------------------ the linked records
R = load(ROOT / "docs/data/variant-witness-resolver.json")
R["readings"] = [dict(variant_id=v["variant_id"], lemma=f'{v["page_printed"]}.{v["lemma_no"]}', reading=v["reading"], witness=w,
                      evidence="printed-apparatus", spatial_status="not-localized") for v in V for w in v["witnesses"]]
I = load(ROOT / "docs/data/spatial-relationship-index.json")
I["byVariant"] = {v["variant_id"]: dict(lemma=f'{v["page_printed"]}.{v["lemma_no"]}', reading=v["reading"], witnesses=v["witnesses"], regions=[],
                                        status="printed-apparatus") for v in V}
for w in I["byWitness"]: I["byWitness"][w]["variants"] = [v["variant_id"] for v in V if w in v["witnesses"]]
I["counts"]["variants"] = len(V)
for n, d in (("variant-witness-resolver", R), ("spatial-relationship-index", I)):
    (ROOT / f"docs/data/{n}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# ------------------------------------------------------------------ Geographia: Latin through time
K = H["kiliani"]; T = H["test"]
X = lambda y: 34 + (y - 780) / (1560 - 780) * 352
Y = lambda r: 212 - r * 180
share = lambda c: c["ae_e"][0] / c["ae_e"][1]
dots = "".join(f'<circle cx="{X((d["lo"] + d["hi"]) / 2):.1f}" cy="{Y(share(d["counts"])):.1f}" r="3"><title>{e(d["id"])}, {d["lo"]}{"–" + str(d["hi"]) if d["hi"] != d["lo"] else ""}: {d["counts"]["ae_e"][0]} of {d["counts"]["ae_e"][1]}</title></circle>'
               for d in H["dated"] if d["counts"].get("ae_e", [0, 0])[1] >= 5)
line = " ".join(f"{X(g):.1f},{Y(r):.1f}" for g, r in H["e_for_ae_by_date"])
pos = {"V552": (8, 4, "start", "Vienna"), "V8565": (8, -5, "start", "Vatican"), "Wi": (-4, -8, "end", "Windberg, Brussels"), "Li": (4, -8, "start", "Linz")}
marks = ""
for key, (dx, dy, anchor, name) in pos.items():
    m = K[key]; x, y = X(sum(m["catalogue"]) / 2), Y(share(m["counts"]))
    marks += f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" transform="rotate(45 {x:.1f} {y:.1f})"/><text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}">{name}</text>'
svg = f'''<svg viewBox="0 0 400 244" role="img" aria-labelledby="lt-t"><title id="lt-t">Share of words written with e where classical Latin has ae, in {len(H["dated"])} dated manuscripts from 795 to 1549. Low in the ninth century, nearly all from the thirteenth, low again in the sixteenth.</title>
<g class="lt-grid">{"".join(f'<line x1="34" x2="386" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="29" y="{Y(v) + 4:.1f}" text-anchor="end">{int(v * 100)}%</text>' for v in (0, .5, 1))}{"".join(f'<text x="{X(c):.1f}" y="232" text-anchor="middle">{c}</text>' for c in (800, 1000, 1200, 1400))}</g>
<g class="lt-dots">{dots}</g><polyline class="lt-line" points="{line}"/><g class="lt-ours">{marks}</g></svg>'''
def cat(c): return f"{c[0]}–{c[1]}" if c != [1050, 1150] else "11th–12th c."
def century(c): return {(1100, 1199): "12th c.", (1200, 1299): "13th c."}.get(tuple(c), cat(c))
WORD = {"ae kept": "keeps <i>ae</i>", "mixed": "wavers", "e throughout": "writes <i>e</i>"}
trs = "".join(f'<tr><th scope="row">{e(K[x]["name"])}</th><td>{century(K[x]["catalogue"])}</td><td>{WORD[K[x]["spelling"]]} ({K[x]["counts"]["ae_e"][0]} of {K[x]["counts"]["ae_e"][1]})</td><td>{K[x]["spelled_like"][0]}–{K[x]["spelled_like"][2]}</td></tr>' for x in ("V552", "V8565", "Br", "Wi", "Li"))
splice("docs/geographia/index.html", "latin through time", f'''<section class="atlas-panel" id="latin-through-time"><h2>Latin through time</h2>
<p>School Latin kept the old spelling <i>ae</i>: <i>caelum</i>, <i>praesens</i>. The spoken language had long said <i>e</i>, and scribes wrote what they heard: <i>celum</i>, <i>presens</i>. Each dot is a dated manuscript.</p>
<figure class="lt">{svg}<figcaption>How often a scribe writes <i>e</i> for <i>ae</i>. The diamonds are Kiliani’s manuscripts, at their catalogue dates.</figcaption></figure>
<p>Three schools show. In the ninth century most scribes keep <i>ae</i>. From the thirteenth nearly all write <i>e</i>. In the sixteenth the humanists bring <i>ae</i> back.</p>
<h3>Reading the spelling backward</h3>
<p>Given only a manuscript’s spelling, which dates explain it best? Thirteen habits are weighed, not only <i>ae</i>.</p>
<div class="lt-scroll"><table><thead><tr><th>Manuscript</th><th>Catalogue</th><th>For <i>ae</i></th><th>Spelled like</th></tr></thead><tbody>{trs}</tbody></table></div>
<p><strong>Vienna is the exception, and the interesting one.</strong> The catalogue puts it in Bavaria in 825–849, yet it is spelled like a book of a century or more later. Its scribe writes <i>caeli</i> on one leaf and <i>ceci</i> on another, and puts <i>ae</i> where it never belonged: <i>atquae</i>, <i>timorae</i>. That is a hand between the school and the spoken word. It is not alone: the dot beside it is Clm 6375, also Bavarian, 800–830, which writes <i>e</i> in 6 of 8.</p>
<p>Tested by hiding each of the {T["manuscripts"]} dated manuscripts in turn: half are dated within {T["median_miss_years"]} years, against {T["guessing_the_middle_median"]} for guessing the middle date every time. The range holds the true date {round(T["range_80_held"] * 100)}% of the time. Spelling did not find the <em>place</em>: among the 30 manuscripts of known origin it did no better than ignoring the spelling. The map keeps each book’s recorded home.</p>
<p><a href="../data/latin-habits.json">The counts, as data</a> · <a href="https://github.com/nicholaskouns-create/Kiliani/blob/main/tools/latin_habits.py">The method</a> · <a href="../verification.html#silences">When Emmerich is silent</a></p></section>''')

L = load(ROOT / "docs/geographia/local-places.json"); M = L["manuscripta"]
for want in (dict(id="geonames-2800866", label="Brussels · KBR 9290", description="KBR, Royal Library of Belgium", latitude=50.85045, longitude=4.34878,
                  uri="https://nicholaskouns-create.github.io/Kiliani/passio-maior.html", coordinateSource="https://www.geonames.org/2800866/",
                  source="Kiliani documentary locality · GeoNames CC BY 4.0", precision="city-level reference; not exact building or residence"),
             dict(id="pleiades-118803", label="Linz · Hs. 378", description="Oberösterreichische Landesbibliothek", latitude=48.304564, longitude=14.2884245,
                  uri="https://nicholaskouns-create.github.io/Kiliani/passio-maior.html", coordinateSource="https://pleiades.stoa.org/places/118803",
                  source="Kiliani documentary locality · Pleiades CC BY 3.0", precision="city-level reference; not exact building or residence")):
    if not any(m["id"] == want["id"] for m in M): M.append(want)
home = {"geonames-2761369": "V552", "geonames-6691831": "V8565", "geonames-2800866": "Br", "pleiades-118803": "Li", "geonames-2867714": "Wi"}
plain = {"ae kept": "keeps ae", "mixed": "wavers between ae and e", "e throughout": "writes e for ae"}
for m in M:
    x = home.get(m["id"])
    if not x: continue
    m["description"] = m["description"].split(" · Latin: ")[0]
    if x == "Wi": m["label"] = "Munich · Clm 4585 / Clm 4332 / Clm 22242"
    who = "Clm 22242 (Windberg) " if x == "Wi" else ""
    c = K[x]
    m["description"] += f' · Latin: {who}{plain[c["spelling"]]}; catalogue {century(c["catalogue"])}; spelled like {c["spelled_like"][0]}–{c["spelled_like"][2]}'
    m["when"] = c["catalogue"]; m["latin"] = dict(spelling=c["spelling"], spelled_like=c["spelled_like"])
(ROOT / "docs/geographia/local-places.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(notes, "notes;", len(V), "readings;", s)
