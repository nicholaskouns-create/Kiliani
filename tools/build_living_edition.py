#!/usr/bin/env python3
"""Build the Living Edition: docs/edition/index.html.

One page, one set of coordinates. Every word of Levison's text of the Passio
minor (cc. 1-15) has an address, c<chapter>.<word>. Emmerich's 1896 apparatus
(docs/data/variants.json), Levison's notes as transcribed in this archive, the
archive's textual notes (texts/passio-minor/apparatus.md) and the pages of the
Vienna codex (ÖNB Cod. 552, f. 107v-112r) are placed on those addresses.

Emmerich keyed his notes to his own printed text, not to Levison's. Each note
is placed on the Levison word it matches best, in the order of the notes on
Emmerich's page; a note that matches no word well enough is listed as
unplaced, never forced.

    python3 tools/build_living_edition.py
"""
from __future__ import annotations

import difflib
import html
import json
import re
from collections import defaultdict
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "edition" / "index.html"
GH = "https://github.com/nicholaskouns-create/Kiliani/blob/main/"
LEV_SCAN = "https://archive.org/details/passionesvitaequesanctorum3/page/{}/mode/1up"
EMM_SCAN = "https://archive.org/details/derheiligekilian00emmeuoft/page/{}/mode/1up"
IIIF = "https://api.onb.ac.at/iiif/image/v3/117986CF/"


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def norm(w: str) -> str:
    w = re.sub(r"[^a-zæœ]", "", w.lower())
    for a, b in (("æ", "e"), ("œ", "e"), ("ae", "e"), ("oe", "e"), ("v", "u"),
                 ("j", "i"), ("y", "i"), ("ch", "c"), ("k", "c"), ("ph", "f"), ("th", "t")):
        w = w.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", w)


def inline_md(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    return s


# ---------------------------------------------------------------- Levison's text
rt = read("texts/passio-minor/reading-text-la-en.md")
body = rt.split("\n---\n", 1)[1].split("## Biblical and typological register", 1)[0]
incipit = re.search(r"^\*\*(INCIPIT[^*]+)\*\* — (.+?)\n\n", body, re.S | re.M)
explicit = re.search(r"^\*\*(EXPLICIT[^*]+)\*\* — (.+?)\n\n", body, re.S | re.M)

sections, chapters = [], {}
for sec in re.split(r"^## ", body, flags=re.M)[1:]:
    title = sec.split("\n", 1)[0].strip()
    m = re.search(r"^Levison \[(p{1,2}\. [\d–]+)\]\((\S+?)\) · Emmerich \[(p{1,2}\. [\d–]+)\]\((\S+?)\)", sec, re.M)
    roman, rest = title.split(". ", 1)
    name = re.sub(r" — c{1,2}\. [\d–]+$", "", rest)
    rows = re.findall(r"^\| \((\d+)\) (.+?) \| \((\d+)\) (.+?) \|$", sec, re.M)
    sections.append({"roman": roman, "title": name, "chapters": [int(r[0]) for r in rows],
                     "levison": m.group(1), "levison_url": m.group(2),
                     "emmerich": m.group(3), "emmerich_url": m.group(4)})
    for n, la, _, en in rows:
        chapters[int(n)] = {"la": la, "en": en, "section": roman}

TOKEN = re.compile(r"\S+")
lev = []          # (chapter, index, normalised)
tok_out = {}      # chapter -> list of [display, italic]
for c in sorted(chapters):
    italic, toks = False, []
    for i, t in enumerate(TOKEN.findall(re.sub(r"^\(\d+\)\s+", "", chapters[c]["la"]))):
        starts = t.startswith("*") or (t[:1] in "‘“(" and t[1:2] == "*")
        ends = t.rstrip(".,;:!?’”)").endswith("*")
        if starts:
            italic = True
        disp = t.replace("*", "")
        toks.append([disp, 1 if italic else 0])
        if ends:
            italic = False
        lev.append((c, i, norm(disp)))
    tok_out[c] = toks
levn = [x[2] for x in lev]


def addr(j: int) -> str:
    return f"{lev[j][0]}.{lev[j][1]}"


def find(c: int, word: str, nth: int = 0) -> str:
    hits = [i for i, (d, _) in enumerate(tok_out[c]) if norm(d) == norm(word)]
    if len(hits) <= nth:
        raise SystemExit(f"anchor not found: c. {c} {word!r}")
    return f"{c}.{hits[nth]}"


# ---------------------------------------------------------------- Emmerich's apparatus
reader = read("docs/reader.html")
variants = json.loads(read("docs/data/variants.json"))
witnesses = {w["id"]: w for w in json.loads(read("docs/data/witnesses.json"))}
MARK = re.compile(r"""^[A-Za-zÆæŒœ]+[.,;:!?]*['’‘"„“^*°¹²³⁴⁵⁶⁷⁸⁹⁰]+""")


def emmerich_ocr(p: int) -> list[str]:
    m = re.search(r'<article data-match id="minor-%d">.*?<pre lang="la">(.*?)</pre>' % p, reader, re.S)
    lines = []
    for line in html.unescape(m.group(1)).split("\n"):
        if re.match(r"^\s*\d+\s+\S", line) and ("—" in line or "]" in line or " deest" in line):
            break
        lines.append(line)
    return re.sub(r"-\n", "", "\n".join(lines)).split()


def quoted(v: str) -> list[str]:
    return re.findall(r"[„\"“]([^„\"“”]+?)[\"“”]", v or "")


def candidates(group: list[dict]) -> list[str]:
    out = set()
    for v in group:
        r = (v.get("reading") or "").strip()
        if r and not r.startswith("om"):
            out.add(r)
        out.update(quoted(v.get("verbatim")))
    return [c for c in out if norm(c)]


def sim_at(c: str, j: int) -> float:
    ws = c.split()
    q = "".join(norm(w) for w in ws)
    best = difflib.SequenceMatcher(None, q, "".join(levn[j:j + len(ws)])).ratio()
    for w in ws:
        best = max(best, difflib.SequenceMatcher(None, norm(w), levn[j]).ratio() * 0.97)
    return best


bypage = defaultdict(list)
for v in variants:
    bypage[v["page_printed"]].append(v)

emm = []           # placed and unplaced lemma groups
for p in sorted(bypage):
    raw = emmerich_ocr(p)
    toks = [norm(re.sub(r"[^A-Za-zÆæŒœ]", "", r)) for r in raw]
    marks = [i for i, r in enumerate(raw) if MARK.match(r)]
    sm = difflib.SequenceMatcher(None, toks, levn, autojunk=False)
    o2l = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            o2l[a + k] = b + k
    vals = sorted(o2l.values())
    lo = max(0, vals[int(len(vals) * 0.03)] - 8)
    hi = min(len(levn) - 1, vals[int(len(vals) * 0.97) - 1] + 8)
    markpos = {o2l[i] for i in marks if i in o2l}
    groups = defaultdict(list)
    for v in bypage[p]:
        groups[str(v["lemma_no"])].append(v)
    keys = sorted(groups, key=lambda k: int(re.sub(r"\D", "", k) or 999))
    W = list(range(lo, hi + 1))
    S = []
    for k in keys:
        cs = candidates(groups[k])
        S.append([max((sim_at(c, j) for c in cs), default=0) + (0.15 if j in markpos else 0) for j in W])
    n, m = len(keys), len(W)
    best = [[0.0] * m for _ in range(n)]
    back = [[0] * m for _ in range(n)]
    for a in range(n):
        run, arg = -1e9, 0
        for b in range(m):
            gain = S[a][b] - 0.62
            if a == 0:
                best[a][b] = gain
            else:
                if best[a - 1][b] > run:
                    run, arg = best[a - 1][b], b
                best[a][b], back[a][b] = run + gain, arg
    b = max(range(m), key=lambda x: best[n - 1][x])
    pos = [0] * n
    for a in range(n - 1, -1, -1):
        pos[a] = b
        b = back[a][b] if a else b
    for a, k in enumerate(keys):
        g = groups[k]
        score = S[a][pos[a]]
        readings = []
        for v in g:
            readings.append({"r": v.get("reading") or "", "w": v["witnesses"], "t": v["type"]})
        emm.append({"page": p, "lemma": k, "verbatim": g[0]["verbatim"], "readings": readings,
                    "at": addr(W[pos[a]]) if score >= 0.68 else None, "score": round(score, 2)})

# ---------------------------------------------------------------- Levison's notes, as transcribed here
LEV_NOTES = [
    (find(1, "Kilianus"), "722", "k", "<i>Kylianus</i> 1c; <i>Chilianus</i> 2b. c"),
    (find(1, "Kilianus"), "722", "n. 5", "<i>Immo Kilianus idem sine dubio nomen est atque Killena.</i>"),
    (find(2, "sequere"), "722", "o", "<i>ita</i> pr. m. 1b. 2b; <i>sequi</i> rell."),
    (find(12, "agebat"), "727", "f", "<i>ita</i> 1a. b; <i>aiebat</i> rell."),
    (find(12, "ferocissima"), "727", "h", "<i>ita</i> 1b; <i>ferocissimo</i> plerique; <i>ferocissi:mo</i> 2b; <i>fortissimo</i> 1d."),
    (find(12, "exurat!’"), "727", "i", "<i>ita</i> 1a (pr. m.). b. 2b; <i>exurit</i> rell."),
    (find(13, "gaudentes"), "727", "y", "(<i>atque</i> om.) <i>gaudebant</i> 1e; <i>spoponderunt</i> add. 1d."),
    (find(13, "gaudentes"), "727", "z", "<i>clamabant</i> add. 2c et m. al. 2b; <i>promittebant</i> add. 2a."),
    (find(15, "Bonifatio"), "728", "f", "<i>ita</i> 1c; <i>Bonif(acio archiepō</i> m. al. in ras.) 1b; <i>Bonifacio</i> rell."),
    (find(15, "Wirziburcgensium"), "728", "h", "<i>ita</i> 2b (<i>ras.</i> c); <i>Wirzeburcgensium</i> 2a; <i>Wirziburchgensium</i> 1b; <i>Wirziburgensium</i> 1a. c; <i>Wirzeburgensium</i> 1d; <i>Wirziburnensium</i> 1e."),
]
lev_notes = [{"at": a, "page": p, "id": i, "html": h} for a, p, i, h in LEV_NOTES]

# ---------------------------------------------------------------- the Vienna codex
vienna = json.loads(read("texts/passio-minor/collation/vienna-552-pages.json"))
seen = [{"at": find(r["chapter"], r["word"]), "folio": r["folio"], "html": r["html"]} for r in vienna["readings_seen"]]


# ---------------------------------------------------------------- the archive's textual notes
app = read("texts/passio-minor/apparatus.md")
notes = {}
for m in re.finditer(r"^### n\. (\d+) — (.+?)\n(.*?)(?=^### |^## |^---\s*$)", app, re.S | re.M):
    num, head, text = m.group(1), m.group(2), m.group(3)
    h = markdown.markdown(text, extensions=["tables"])
    h = re.sub(r'href="(?!https?:|#)([^"]+)"',
               lambda x: f'href="{GH}texts/passio-minor/{x.group(1)}"', h)
    h = h.replace(f'{GH}texts/passio-minor/../../', GH).replace(f'{GH}texts/passio-minor/../', GH + "texts/")
    notes[num] = {"head": inline_md(head.replace(" ✓ closed", "").replace(" ⚠", "")), "html": h}

for c, ch in chapters.items():
    en = inline_md(ch["en"])
    en = re.sub(r"\(n\. (\d+)\)", lambda x: f'<a class="nref" href="#n{x.group(1)}" data-n="{x.group(1)}">n.&nbsp;{x.group(1)}</a>', en)
    ch["en_html"] = re.sub(r"^\((\d+)\) ", "", en)

# ---------------------------------------------------------------- the mathematics, from the README blocks
readme = read("README.md").split("\n")
pre = "\n".join(readme)
first = readme[0]
blk = pre[pre.index("[The E₄₇ spectral kernel · formalism and verification]"):pre.index("<!-- /E47-QEC-LINK-20261129 -->")]
blk = re.sub(r"<!--.*?-->", "", first + "\n\n" + blk + "\n")
blk = re.sub(r"^---$", "", blk, flags=re.M)
math_html = markdown.markdown(blk)
math_html = re.sub(r'href="\./', 'href="', math_html)
math_html = re.sub(r'href="(?!https?:|#)([^"]+)"', lambda x: f'href="{GH}{x.group(1)}"', math_html)
math_html = re.sub(r"<(/?)h3>", r"<\1h4>", math_html)
math_html = re.sub(r"<(/?)h2>", r"<\1h3>", math_html)

SOURCES = [("omega-ba/", "ΩBA derivation, validation and local plate"),
           ("proofs/kkp-r-heron/", "Heron proofs in Lean and Coq, with checker"),
           ("research/e47-quantum-energy/", "Quantum-energy theorem and certificates"),
           ("research/e47-qec/README.md", "E₄₇ quantum error correction"),
           ("research/e47-invariant-transport-gradient-2026-11-20.md", "Invariant transport gradient"),
           ("docs/e47-spectral-kernel/", "Spectral kernel plate and verifier"),
           ("e47-geometry/index.html", "Computed spectral geometry"),
           ("E47_PHI4_QSP_LCU.md", "Φ₄ QSP and LCU packet"),
           ("KKPR_G47_RESEARCH_LINK.md", "KKP-R · G47 research link"),
           ("docs/KKP_R_ALPHA_FROM_OMEGA_2026-11-22.md", "α from Ω"),
           ("CANONICAL_BUNDLE.md", "Canonical shared bundle")]
for path, _ in SOURCES:
    if not (ROOT / path.rstrip("/")).exists():
        raise SystemExit(f"missing source {path}")

# ---------------------------------------------------------------- sigla
EMM_SIGLA = {k: v["name"].replace("Vindobonensis", "Vienna").replace("Sangallensis", "St Gallen")
             .replace("Monacensis", "Munich").replace("Admontensis", "Admont")
             .replace("Wirceburgensis", "Würzburg").replace("Pommersfeldensis", "Pommersfelden")
             for k, v in witnesses.items()}
LEV_SIGLA = {"1a": "Munich, Clm 4585", "1b": "Vienna, ÖNB, Cod. 552", "1c": "Hannover, Ms I 189",
             "1d": "Berlin, theol. lat. oct. 162", "1e": "Saint-Omer, ms. 716-7", "2a": "Einsiedeln, Codex 248",
             "2b": "St Gallen, Cod. Sang. 566", "2c": "Vienna, ÖNB, Cod. 430", "2c¹": "Munich, Clm 332",
             "2c²": "St Florian, Cod. XI 384"}

# ---------------------------------------------------------------- where each page of Cod. 552 begins
# Each page's opening words, as read on the image, are placed on Levison's words in
# the chapter the page opens in; every word of the text then knows its page.
def page_start(pg: dict) -> tuple[int, int, float]:
    c = pg["chapters"][0]
    want = [norm(w) for w in pg["opens"].split()]
    toks = [norm(t[0]) for t in tok_out[c]]
    best = (-1.0, 0)
    for i in range(len(toks)):
        sc = sum(difflib.SequenceMatcher(None, w, toks[i + j]).ratio()
                 for j, w in enumerate(want) if i + j < len(toks))
        best = max(best, (sc, -i))
    return c, -best[1], best[0] / len(want)


page_report = []
for k, pg in enumerate(vienna["pages"]):
    if k == 0:
        pg["from"] = [pg["chapters"][0], 0]
        continue
    c, i, q = page_start(pg)
    pg["from"] = [c, i]
    page_report.append(f'{pg["folio"]} at c. {c} word {i + 1} {tok_out[c][i][0]!r} ({q:.2f})')

# ---------------------------------------------------------------- assemble
chap_folios = defaultdict(list)
for pg in vienna["pages"]:
    for c in pg["chapters"]:
        chap_folios[c].append(pg["folio"])

data = {
    "sections": sections,
    "chapters": {c: {"t": tok_out[c], "en": chapters[c]["en_html"], "s": chapters[c]["section"],
                     "f": chap_folios[c]} for c in sorted(chapters)},
    "emm": emm, "lev": lev_notes, "seen": seen, "notes": notes,
    "folios": vienna["pages"], "canvases": vienna["canvases"],
    "emm_sigla": EMM_SIGLA, "lev_sigla": LEV_SIGLA,
    "incipit": [incipit.group(1).strip(), " ".join(incipit.group(2).split())],
    "explicit": [explicit.group(1).strip(), " ".join(explicit.group(2).split())],
}
placed = sum(1 for e in emm if e["at"])
stats = {"lemmas": len(emm), "placed": placed, "readings": len(variants),
         "words": sum(len(t) for t in tok_out.values())}

template = (ROOT / "tools" / "living-edition.template.html").read_text(encoding="utf-8")
page = (template
        .replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
        .replace("{{LEMMAS}}", str(stats["lemmas"])).replace("{{PLACED}}", str(stats["placed"]))
        .replace("{{UNPLACED}}", str(stats["lemmas"] - stats["placed"]))
        .replace("{{READINGS}}", str(stats["readings"])).replace("{{WORDS}}", f'{stats["words"]:,}')
        .replace("{{MATH}}", math_html)
        .replace("{{SOURCES}}", "\n".join(
            f'<li><a href="{(GH.replace("/blob/", "/tree/") + p.rstrip("/")) if p.endswith("/") else GH + p}">'
            f'<code>{html.escape(p)}</code></a> {html.escape(d)}</li>' for p, d in SOURCES)))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)}: {stats['words']} words, {stats['lemmas']} Emmerich notes "
      f"({stats['placed']} placed, {stats['lemmas'] - stats['placed']} unplaced), "
      f"{len(lev_notes)} Levison notes, {len(seen)} Vienna readings, {len(notes)} textual notes")
print("Cod. 552 pages begin: " + "; ".join(page_report))
