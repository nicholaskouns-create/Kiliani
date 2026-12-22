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


# ---------------------------------------------------------------- Cod. 552, word by word
# texts/passio-minor/collation/vienna-552-transcription.md gives the ten pages line by
# line, as the scribe wrote them. It is aligned here with Levison's words, so that every
# word of the text carries what Cod. 552 reads there, with its page and line.
def vnorm(w: str) -> str:
    return norm(w.lower().replace("w", "u"))


def vnear(w: str) -> str:
    """Spelling-level identity: d/t at the end and before q, m/n before labials, h, ci/ti, e/i."""
    w = vnorm(w)
    w = re.sub(r"ci(?=[aeiou])", "ti", w)
    w = re.sub(r"d(?=q|$)", "t", w)
    w = re.sub(r"n(?=[pb])", "m", w)
    return w.replace("h", "").replace("i", "e")


def vletters(dip: str) -> str:
    s = re.sub(r"\{[^}]*\}", "", dip)
    s = re.sub(r"〚[^〛]*〛", "", s)
    s = s.replace("&", "et").replace("\\", "").replace("/", "")
    s = re.sub(r"[()\[\]?=]", "", s).lower()
    s = re.sub(r"^xp", "chr", s)
    return re.sub(r"^ih(es)?u", "iesu", s)


def vplain(w: str) -> str:
    return re.sub(r"[^a-z]", "", w.lower()).replace("v", "u").replace("j", "i")


def vhtml(dip: str) -> str:
    """A diplomatic token as HTML: expansions, letters above the line, erasures, supplied letters."""
    s = html.escape(re.sub(r"\{[^}]*\}", "", dip), quote=False)
    s = re.sub(r"\(([^)]*)\)", r'<span class="ex">\1</span>', s)
    s = re.sub(r"\\(.*?)/", r'<sup class="il">\1</sup>', s)
    s = re.sub(r"〚([^〛]*)〛", r'<span class="er">⟦\1⟧</span>', s)
    return re.sub(r"\[([^\]]*)\]", r'<span class="sp">[\1]</span>', s)


def v_parse(text: str):
    toks, lines, folio, carry = [], {}, None, None
    for raw in text.splitlines():
        m = re.match(r"^## f\. (\d+[rv]) \(scan (\d+)\)", raw)
        if m:
            folio = m.group(1)
            lines[folio] = []
            continue
        m = re.match(r"^(\d+) (.+)$", raw)
        if not m or not folio:
            continue
        ln, row = int(m.group(1)), []
        parts = re.findall(r"(?:[^\s{]|\{[^}]*\})+", m.group(2))
        for k, p in enumerate(parts):
            note = re.findall(r"\{([^}]*)\}", p)
            if carry is not None:
                tok, carry = carry, None
                tok["dip"] += p
                tok["notes"] += note
            else:
                tok = {"dip": p, "folio": folio, "line": ln, "notes": list(note)}
            shown = p[:-1] if p.endswith("=") and k == len(parts) - 1 else p
            row.append((shown, tok))
            if p.endswith("=") and k == len(parts) - 1:
                tok["dip"] = tok["dip"][:-1]
                carry = tok
                continue
            toks.append(tok)
        lines[folio].append((ln, row))
    kept, pending = [], []
    for t in toks:
        t["letters"] = vletters(t["dip"])
        t["doubt"] = "?" in re.sub(r"\{[^}]*\}", "", t["dip"])
        inside = re.sub(r"[^a-z]", "", "".join(re.findall(r"〚([^〛]*)〛", t["dip"])).lower())
        erased_only = t["letters"] == "" and "〚" in t["dip"]
        if erased_only and len(inside) >= 2:
            erased_only, t["letters"] = False, inside
        if erased_only:
            t["shown_only"] = True
            pending.append(t)
            continue
        if pending:
            t["notes"] = [f'an erasure before this word ({q["folio"]}, l. {q["line"]})' for q in pending] + t["notes"]
            pending = []
        t["n"] = vnorm(t["letters"])
        t["idx"] = len(kept)
        kept.append(t)
    return kept, lines


def v_align(L: list, V: list) -> list:
    n, m, band, GAP = len(L), len(V), 60, -0.45
    score, back = [dict() for _ in range(n + 1)], [dict() for _ in range(n + 1)]
    score[0][0] = 0.0
    sim = lambda a, b: 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
    for i in range(n + 1):
        mid = int(i * m / max(n, 1))
        for j in range(max(0, mid - band), min(m, mid + band) + 1):
            if i == 0 and j == 0:
                continue
            best, arg = -1e9, None
            if i and j and (j - 1) in score[i - 1]:
                v = score[i - 1][j - 1] + 2 * sim(L[i - 1][1], V[j - 1]["n"]) - 1
                if v > best: best, arg = v, "s"
            if i and j in score[i - 1]:
                v = score[i - 1][j] + GAP
                if v > best: best, arg = v, "d"
            if j and (j - 1) in score[i]:
                v = score[i][j - 1] + GAP
                if v > best: best, arg = v, "i"
            if i > 1 and j and (j - 1) in score[i - 2] and vnear(L[i - 2][1] + L[i - 1][1]) == vnear(V[j - 1]["n"]):
                v = score[i - 2][j - 1] + 1.6
                if v > best: best, arg = v, "m2"
            if i and j > 1 and (j - 2) in score[i - 1] and vnear(L[i - 1][1]) == vnear(V[j - 2]["n"] + V[j - 1]["n"]):
                v = score[i - 1][j - 2] + 1.6
                if v > best: best, arg = v, "m1"
            if arg:
                score[i][j], back[i][j] = best, arg
    i, j, out = n, m, []
    while i or j:
        a = back[i][j]
        if a == "s": out.append((i - 1, [j - 1])); i -= 1; j -= 1
        elif a == "d": out.append((i - 1, None)); i -= 1
        elif a == "i": out.append((None, [j - 1])); j -= 1
        elif a == "m2": out.append((i - 1, "join")); out.append((i - 2, [j - 1])); i -= 2; j -= 1
        else: out.append((i - 1, [j - 2, j - 1])); i -= 1; j -= 2
    return out[::-1]


def v_class(lw: str, toks: list) -> str:
    if not toks:
        return "o"
    letters = "".join(t["letters"] for t in toks)
    if any("〚" in t["dip"] for t in toks):
        # an erasure inside a word whose remaining letters agree with Levison is a
        # correction, not a different reading; an erased word, or remaining letters
        # that differ, is classed as erased
        outside = "".join(vletters(t["dip"]) for t in toks)
        if not outside or not (vplain(outside) == vplain(lw) or vnorm(outside) == vnorm(lw)
                               or vnear(outside) == vnear(lw)):
            return "e"
    if vplain(letters) == vplain(lw):
        return "s"
    if vnorm(letters) == vnorm(lw) or vnear(letters) == vnear(lw):
        return "p"
    return "d"


vtoks, vlines = v_parse(read("texts/passio-minor/collation/vienna-552-transcription.md"))
v_start = next(k for k, t in enumerate(vtoks) if t["n"] == vnorm("fuit"))
v_end = max(k for k, t in enumerate(vtoks) if t["n"] == vnorm("feliciter"))
L = [(f"{c}.{i}", vnorm(w)) for c in sorted(tok_out) for i, (w, _) in enumerate(tok_out[c])]
LW = {f"{c}.{i}": w for c in sorted(tok_out) for i, (w, _) in enumerate(tok_out[c])}
body = vtoks[v_start:v_end + 1]
vw, vadd, last, nxt = {}, defaultdict(list), None, 0
for li, vj in v_align(L, body):
    if li is None:
        vadd[last or "1.0"].append(body[vj[0]]["idx"])
        continue
    at = L[li][0]
    if vj == "join":
        vw[at] = ["j", vw[last][1]]
    elif vj is None:
        vw[at] = ["o", None]
    else:
        ts = [body[j] for j in vj]
        vw[at] = [v_class(LW[at], ts), ts[0]["idx"]] + ([ts[1]["idx"]] if len(ts) > 1 else [])
    last = at
# a word written together with the next: judge the pair against the one written word
for at, v in vw.items():
    if v[0] == "j":
        c, i = map(int, at.split("."))
        prev = f"{c}.{i - 1}"
        vw[prev][0] = v_class(LW[prev] + LW[at], [vtoks[vw[prev][1]]])
# neighbours written in the other order, and a word omitted here that stands a little further on
for at, v in vw.items():
    c, i = map(int, at.split("."))
    if v[0] == "d":
        for k in range(i - 3, i + 4):
            o = vw.get(f"{c}.{k}")
            if k != i and o and o[0] in ("d", "r") and vnorm(vtoks[v[1]]["letters"]) == vnorm(LW[f"{c}.{k}"]) \
                    and vnorm(vtoks[o[1]]["letters"]) == vnorm(LW[at]):
                v[0] = o[0] = "r"
    if v[0] == "o":
        for k in range(i - 4, i + 5):
            for ti in list(vadd.get(f"{c}.{k}", [])):
                if vnorm(vtoks[ti]["letters"]) == vnorm(LW[at]):
                    v[0], v[1] = "r", ti
                    vadd[f"{c}.{k}"].remove(ti)
                    break
            if v[0] == "r":
                break
vadd = {k: v for k, v in vadd.items() if v}
# an omitted word sits before the next word Cod. 552 does have
order = [a for a, _ in L]
for n_, at in enumerate(order):
    if vw[at][1] is None:
        nx = next((vw[b][1] for b in order[n_ + 1:] if vw[b][1] is not None), len(vtoks) - 1)
        vw[at] = ["o", nx]
for t in vtoks:
    if t["doubt"]:
        t["notes"] = t["notes"] + ["a doubtful reading"]

# where Emmerich's report of V differs from the page; each read on his printed page and on the image
def after(c: int, word: str) -> str:
    ci, i = find(c, word).split(".")
    return f"{ci}.{int(i) + 1}"


EMM_V = [
    (find(1, "Scottica"), 3, "2", "<i>scottorum</i> V", "107v", 4),
    (find(2, "Arnuvale"), 4, "3", "<i>atque arnuuale</i> V", "108r", 2),
    (after(3, "caeli"), 4, "27", "<i>adque</i> V", "108r", 15),
    (find(9, "ieiuniis,"), 7, "5", "<i>ieiuniis et orationibus unanimiter</i> V", "109v", 17),
    (after(13, "ergo"), 9, "18", "<i>ergo viderant</i>, sine „<i>cum</i>“ V", "111v", 5),
    (find(14, "finiebat."), 9, "25", "<i>finiret</i> V M² Ad", "111v", 13),
    (find(15, "Quotquot"), 9, "37", "<i>quodquod autem</i> V", "112r", 3),
    (find(15, "Wirziburcgensium"), 10, "3", "<i>Wirciburchgensium</i> V", "112r", 7),
]
vemm = defaultdict(list)
for a, pg, no, txt, fo, ln in EMM_V:
    vemm[a].append([pg, no, txt, fo, ln])

FOLIOS = [pg["folio"] for pg in vienna["pages"]]
vpages = {}
for fo, rows in vlines.items():
    out = []
    for ln, row in rows:
        cells = []
        for shown, tok in row:
            ti = tok.get("idx")
            note = "; ".join(tok["notes"]) if tok.get("notes") else ""
            attr = (f' data-n="{ti}"' if ti is not None else "") + (f' title="{html.escape(note)}"' if note else "")
            cells.append(f'<span class="vt{" vn" if note else ""}"{attr}>{vhtml(shown)}</span>')
        out.append(f'<li><span class="vl">{ln}</span>{" ".join(cells)}</li>')
    vpages[fo] = '<ol class="vtr">' + "".join(out) + "</ol>"

counts = defaultdict(int)
for v in vw.values():
    counts[v[0]] += 1
vstats = {"same": counts["s"] + counts["j"], "spelling": counts["p"],
          "other": counts["d"] + counts["o"] + counts["r"] + counts["e"] + sum(len(x) for x in vadd.values()),
          "lines": sum(len(r) for r in vlines.values())}
v_words = [[vhtml(t["dip"]), FOLIOS.index(t["folio"]), t["line"]] for t in vtoks]
v_notes = {t["idx"]: t["notes"] for t in vtoks if t["notes"]}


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
    # the first of Levison's words that Cod. 552 writes on this page
    first = next(a for a in order if vw[a][0] != "o" and vtoks[vw[a][1]]["folio"] == pg["folio"])
    c, i = map(int, first.split("."))
    pg["from"] = [c, i]
    c2, i2, q = page_start(pg)
    agree = "" if (c2, i2) == (c, i) else f" (its opening words point to c. {c2} word {i2 + 1})"
    page_report.append(f'{pg["folio"]} at c. {c} word {i + 1} {tok_out[c][i][0]!r}{agree}')

# ---------------------------------------------------------------- assemble
chap_folios = defaultdict(list)
for pg in vienna["pages"]:
    for c in pg["chapters"]:
        chap_folios[c].append(pg["folio"])

data = {
    "sections": sections,
    "chapters": {c: {"t": tok_out[c], "en": chapters[c]["en_html"], "s": chapters[c]["section"],
                     "f": chap_folios[c], "v": [vw[f"{c}.{i}"] for i in range(len(tok_out[c]))]}
                 for c in sorted(chapters)},
    "emm": emm, "lev": lev_notes, "notes": notes,
    "vt": v_words, "vn": v_notes, "vadd": vadd, "vemm": vemm, "vpages": vpages, "vstats": vstats,
    "vinc": " ".join(vhtml(t["dip"]) for t in vtoks[:v_start]),
    "vexp": " ".join(vhtml(t["dip"]) for t in vtoks[v_end + 1:]),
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
        .replace("{{VSAME}}", f'{vstats["same"]:,}').replace("{{VSPELL}}", str(vstats["spelling"]))
        .replace("{{VOTHER}}", str(vstats["other"])).replace("{{VLINES}}", str(vstats["lines"]))
        .replace("{{MATH}}", math_html)
        .replace("{{SOURCES}}", "\n".join(
            f'<li><a href="{(GH.replace("/blob/", "/tree/") + p.rstrip("/")) if p.endswith("/") else GH + p}">'
            f'<code>{html.escape(p)}</code></a> {html.escape(d)}</li>' for p, d in SOURCES)))
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT.relative_to(ROOT)}: {stats['words']} words, {stats['lemmas']} Emmerich notes "
      f"({stats['placed']} placed, {stats['lemmas'] - stats['placed']} unplaced), "
      f"{len(lev_notes)} Levison notes, {len(notes)} textual notes; Cod. 552: {len(vtoks)} words in "
      f"{vstats['lines']} lines, {vstats['same']} as Levison, {vstats['spelling']} spelled otherwise, "
      f"{vstats['other']} otherwise")
print("Cod. 552 pages begin: " + "; ".join(page_report))
