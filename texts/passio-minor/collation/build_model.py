#!/usr/bin/env python3
"""
build_model.py — parse the verbatim apparatus into the §6.1 data model and
derive the collation statistics that a stemma has to be built on.

Emits, in out/:
  witnesses.json / .csv        desideratum (a): siglum table with foliation
  variants.json / .csv         every reading, with witnesses and a type
  agreement_matrix.csv         pairwise co-citation (shared readings)
  opposition_matrix.csv        pairwise disagreement at the same lemma
  stemma_signal.json           normalised agreement, ranked
  apparatus_tei.xml            TEI P5 <app>/<rdg> fragment
  VERIFICATION.md              what was read from plate, what is derived

Also reads de-memoria-sacra/, the De Memoria Sacra deposit of 19 December 2026,
kept verbatim: concordance.json (concordance tags on 24 readings, each checked
against its reading), facsimile.xml (the TEI <facsimile> surfaces and zones) and
back.xml (the TEI <back> supplement of expansions and readings).
"""
from __future__ import annotations
import csv, json, math, re, sys, itertools
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from apparatus_verbatim import PAGES
from witnesses_data import WITNESSES
from emmerich_text import TEXT

SIGLA = ["Sg", "Ad", "M¹", "M²", "W", "P", "V"]       # longest-first for greedy match
ID = {"Sg":"Sg","Ad":"Ad","M¹":"M1","M²":"M2","W":"W","P":"P","V":"V"}
ORDER = ["Sg","V","M1","M2","Ad","W","P"]              # chronological
CENTURY = {w["id"]: w["century"] for w in WITNESSES}

SIG_TAIL = re.compile(r"((?:Sg|Ad|M¹|M²|[WPV])+)\s*$")
MEMORIA = Path(__file__).parent / "de-memoria-sacra"

def apply_concordance(variants):
    """Attach the deposited concordance tags. A tag whose reading no longer matches
    its row stops the build, so an edit to the apparatus cannot misplace one."""
    src = MEMORIA / "concordance.json"
    if not src.exists():
        return
    by_id = {v["variant_id"]: v for v in variants}
    for tag in json.loads(src.read_text(encoding="utf-8")):
        v = by_id.get(tag["variant_id"])
        if v is None or v["reading"] != tag["reading"]:
            sys.exit(f"de-memoria-sacra/concordance.json: {tag['variant_id']} "
                     f"({tag['reading']!r}) no longer matches the apparatus")
        v["concordance"] = tag["concordance"]

def fragment(name):
    p = MEMORIA / name
    return p.read_text(encoding="utf-8") if p.exists() else ""

def split_sigla(run: str):
    out, i = [], 0
    while i < len(run):
        for s in SIGLA:
            if run.startswith(s, i):
                out.append(ID[s]); i += len(s); break
        else:
            return None
    return out

def classify(text: str) -> str:
    t = text.lower()
    if "deest" in t or "sine „" in t or "(sine" in t:                     return "omission"
    if "addit" in t:                                     return "addition"
    if "rasura" in t or "ii. m." in t or "ii m." in t \
       or "manus" in t or "mauus" in t or "m. aeq" in t \
       or "a. m." in t or "in margine" in t or "posterior" in t:
                                                          return "scribal_correction"
    if re.search(r"\bl\.\s", text):                      return "alternative_reading"
    if "..." in text or " - " in text:                   return "transposition_or_lacuna"
    return "variant"

# orthographic equivalences characteristic of 9th-14th c. German Latin
ORTHO = [(r"uu","w"),(r"v","u"),(r"ch","c"),(r"k","c"),(r"y","i"),(r"ae","e"),
         (r"oe","e"),(r"ti","ci"),(r"mp","m"),(r"pp","p"),(r"tt","t"),
         (r"ss","s"),(r"ll","l"),(r"nn","n"),(r"mm","m"),(r"h",""),(r"z","c")]
def skeleton(w: str) -> str:
    s = w.lower()
    for a,b in ORTHO: s = s.replace(a,b)
    return s

def spelled(w: str) -> str:
    """One word with its spelling habits set aside, so that praedicans = predicans,
    Kyliano = Chiliano, uuirziburch = Wirziburg."""
    w = re.sub(r"[^a-z]", "", w.lower().replace("æ", "ae"))
    for a, b in (("uu", "w"), ("v", "u"), ("j", "i"), ("y", "i"), ("ae", "e"), ("oe", "e"),
                 ("ph", "f"), ("ch", "c"), ("k", "c"), ("h", ""), ("mpn", "mn"), ("mpt", "mt"), ("mb", "nb")):
        w = w.replace(a, b)
    w = re.sub(r"n(?=[pm])", "m", w)
    w = re.sub(r"^w(?=u)|(?<=.)w", "u", w)
    w = re.sub(r"^(ad|ob|con)(?=[cpqt])", lambda m: m[1][0] + {"ad": "", "ob": "p", "con": "m"}[m[1]], w)
    w = re.sub(r"ti(?=[aeou])", "ci", w)
    w = re.sub(r"([^i])\1+", r"\1", w)
    w = re.sub(r"(bur)[cgp]*$", r"\1", re.sub(r"^wirz[ei]?[bp]ur", "wirzibur", w))
    return re.sub(r"d$", "t", w)

def printed():
    """Emmerich's text page by page: its words, and where each note stands."""
    pages, notes, pg = {}, {}, 0
    for tok in TEXT.split():
        if tok[0] == "@":
            pg = int(tok[1:]); pages[pg] = []; continue
        pages[pg].append(re.sub(r"\{\d+\}", "", tok))
        for n in re.findall(r"\{(\d+)\}", tok):
            notes[(pg, n)] = len(pages[pg])          # words up to and including the noted one
    return pages, notes

NOTE_WORDS = re.compile(r"[„\"“]|\bl\.|rasura|reliqui|omnes|omnibus|marg|\bcf\.|syllaba|sine „|\(sine|addit")
# Read one by one where the rule below cannot see what the note means.
BY_EYE = {
    (3, "3", "didicit"): "as printed", (7, "9", "die"): "as printed", (9, "1", "sicut et"): "as printed",
    (4, "19", "Gozperto"): "spelling", (4, "20", "baethenis"): "spelling", (4, "36", "eligantem"): "spelling",
    (4, "3", "aruuale"): "spelling", (4, "4", "thotmanno"): "spelling",
    (5, "25", "adque"): "spelling", (5, "37", "imprimitus"): "spelling", (6, "8", "acquiescens"): "spelling",
    (6, "13", "maherimonia"): "spelling", (7, "11", "unianimiter"): "spelling", (7, "16", "Gelanae"): "spelling",
    (8, "8", "putridine"): "spelling", (8, "15", "infreniticus"): "spelling", (9, "28", "Hetanium"): "spelling",
    (9, "37", "quodquod autem"): "spelling",
    (10, "3", "uuirziburgensium"): "spelling", (10, "3", "Wirciburchgensium"): "spelling",
    (4, "40", "principis"): "omission", (5, "37", "primitus"): "omission",
    (4, "42", "iohannis"): "wording", (7, "28", "et crux"): "wording", (5, "40", "„essent\""): "wording",
    (7, "25", "legitur „decollati sunt\""): "wording",
}

def kind_of(v, pages, notes) -> str:
    """What sort of difference a reading is, measured against the text he prints:
    spelling, order, omission or wording; 'second hand' where the note reports a
    correction; 'as printed' where it only confirms his text."""
    r = v["reading"]
    seen = BY_EYE.get((v["page_printed"], v["lemma_no"], r))
    if v["marginal_note"]: return "second hand"
    if seen: return seen
    if v["type"] == "omission" or re.search(r"\bdeest\b", v["verbatim"]) and re.match(r"^[„\"]", r) and not v["parsed"]:
        return "omission"
    if re.fullmatch(r"ita:?", r):
        return "as printed"
    if NOTE_WORDS.search(r):
        return "wording" if re.search(r"\bl\.|loco|addit", r) else "note"
    at = notes[(v["page_printed"], v["lemma_no"])]
    here = [spelled(w) for w in pages[v["page_printed"]][max(0, at - 9):at + 6]]
    r = [spelled(w) for w in r.replace(",", " ").split()]
    n = len(r)
    runs = [here[i:i + n] for i in range(len(here) - n + 1)]
    if r in runs: return "spelling"
    if any(sorted(r) == sorted(x) for x in runs): return "order"
    return "wording"

def interval(k: int, n: int, z: float = 1.96) -> list:
    """Wilson's 95% range for k out of n."""
    p, d = k / n, 1 + z * z / n
    c, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((c - h) / d, 2), round((c + h) / d, 2)]

def main():
    out = Path("data")
    variants, unparsed = [], []
    for page, entries in sorted(PAGES.items()):
        for raw in entries:
            m = re.match(r"^(\d+[a-z]?)\s+(.*)$", raw)
            if not m:
                unparsed.append((page, raw)); continue
            lemma_no, body = m.group(1), m.group(2)
            for chunk in [c.strip() for c in body.split(";") if c.strip()]:
                marg = None
                mm = re.search(r"\[([^\]]+)\]", chunk)
                if mm:
                    marg = mm.group(1); chunk = chunk[:mm.start()].strip()
                sm = SIG_TAIL.search(chunk)
                wits, reading, ok = [], chunk, False
                if sm:
                    cand = split_sigla(sm.group(1))
                    if cand:
                        wits, reading, ok = cand, chunk[:sm.start()].strip(), True
                if ok and not reading and variants and variants[-1]["verbatim"] == raw and not variants[-1]["parsed"]:
                    variants[-1].update(witnesses=wits, parsed=True)      # "finivit; P": one reading, a stray semicolon
                    continue
                variants.append(dict(
                    variant_id=f"PMK-{page}-{lemma_no}-{len(variants)}",
                    work="Passio minor Kiliani (BHL 4660)",
                    edition="Emmerich 1896",
                    page_printed=page,
                    lemma_no=lemma_no,
                    verbatim=raw,
                    reading=reading,
                    witnesses=wits,
                    marginal_note=marg,
                    type=classify(chunk + (" " + marg if marg else "")),
                    parsed=ok,
                    source="plate (rendered 430 dpi), hand-transcribed",
                ))
    # orthographic refinement: within a lemma, readings sharing a skeleton
    bylem = defaultdict(list)
    for v in variants: bylem[(v["page_printed"], v["lemma_no"])].append(v)
    for group in bylem.values():
        skels = [skeleton(re.sub(r"[^A-Za-zÀ-ÿ ]","",v["reading"]).strip()) for v in group]
        for v, s in zip(group, skels):
            if v["type"] == "variant" and sum(1 for t in skels if t == s) > 1:
                v["type"] = "orthographic"
    pages, notes = printed()
    for v in variants: v["kind"] = kind_of(v, pages, notes)
    apply_concordance(variants)

    # ---- witness citation counts
    cites = defaultdict(int)
    for v in variants:
        for w in v["witnesses"]: cites[w] += 1

    # ---- agreement (the SAME reading at a lemma) and opposition (different readings)
    # Emmerich sometimes gives one reading twice at a note, once for each manuscript,
    # because a later hand has touched one of them (p. 3 n. 3, "didicit Sg; didicit M1").
    # Those are one reading: witnesses are pooled by the words before they are counted.
    agree = defaultdict(int); oppose = defaultdict(int)
    for group in bylem.values():
        same = defaultdict(set)
        for v in group: same[v["reading"].casefold()] |= set(v["witnesses"])
        for wits in same.values():
            for a, b in itertools.combinations(sorted(wits), 2): agree[(a, b)] += 1
        for x, y in itertools.combinations(same.values(), 2):
            for pair in {tuple(sorted((a, b))) for a in x for b in y if a != b}: oppose[pair] += 1

    # ---- write
    json.dump(WITNESSES, open(out/"witnesses.json","w"), indent=2, ensure_ascii=False)
    with open(out/"witnesses.csv","w",newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(WITNESSES[0])); wr.writeheader()
        for w in WITNESSES: wr.writerow(w)
    (out/"variants.json").write_text(json.dumps(variants, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    with open(out/"variants.csv","w",newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["variant_id","page_printed","lemma_no","type","kind","reading","witnesses","marginal_note","verbatim"])
        for v in variants:
            wr.writerow([v["variant_id"],v["page_printed"],v["lemma_no"],v["type"],v["kind"],
                         v["reading"],"|".join(v["witnesses"]),v["marginal_note"] or "",v["verbatim"]])
    def matrix(d, path):
        with open(out/path,"w",newline="") as f:
            wr = csv.writer(f); wr.writerow([""]+ORDER)
            for a in ORDER:
                wr.writerow([a]+[("" if a==b else d.get(tuple(sorted((a,b))),0)) for b in ORDER])
    matrix(agree, "agreement_matrix.csv"); matrix(oppose, "opposition_matrix.csv")

    ranked = []
    for a,b in itertools.combinations(ORDER,2):
        k=(min(a,b),max(a,b)); ag=agree.get(k,0); op=oppose.get(k,0)
        if ag+op: ranked.append(dict(pair=f"{a}-{b}", agreements=ag, oppositions=op,
                                     affinity=round(ag/(ag+op),3), range_95=interval(ag, ag+op)))
    ranked.sort(key=lambda r:-r["affinity"])
    json.dump(dict(citations=dict(sorted(cites.items(), key=lambda kv:-kv[1])),
                   pairs=ranked), open(out/"stemma_signal.json","w"), indent=2)

    # TEI
    tei = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<TEI xmlns="http://www.tei-c.org/ns/1.0">',
           '  <teiHeader><fileDesc><titleStmt><title>Passio minor Kiliani — apparatus criticus</title>',
           '  <respStmt><resp>collation</resp><name>Franz Emmerich, Der heilige Kilian (Würzburg 1896), pp. 3-10</name></respStmt>',
           '  <respStmt><resp>machine-readable encoding</resp><name>N. S. Kouns research corpus</name></respStmt>',
           '  </titleStmt><publicationStmt><p>Research edition.</p></publicationStmt>',
           '  <sourceDesc><listWit>']
    for w in WITNESSES:
        tei.append(f'    <witness xml:id="{w["id"]}"><msDesc><msIdentifier>'
                   f'<repository>{w["repository"]}</repository><idno>{w["shelfmark"]}</idno>'
                   f'</msIdentifier><history><origin>{w["century"]}</origin></history>'
                   f'<physDesc><p>{w["locus"]}</p></physDesc></msDesc></witness>')
    tei += ['  </listWit></sourceDesc></fileDesc></teiHeader>']
    if fragment("facsimile.xml"):
        tei.append(fragment("facsimile.xml").rstrip("\n"))
    tei += ['  <text><body>']
    for (page, lemma), group in sorted(bylem.items(), key=lambda kv:(kv[0][0], int(re.sub(r"\D","",kv[0][1]) or 0))):
        tei.append(f'    <app n="{page}.{lemma}">')
        for v in group:
            wits = " ".join("#"+w for w in v["witnesses"])
            r = (v["reading"] or "").replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            tei.append(f'      <rdg wit="{wits}" type="{v["type"]}">{r}</rdg>')
        tei.append('    </app>')
    tei += ['  </body>' + fragment("back.xml") + '</text>', '</TEI>']
    (out/"apparatus_tei.xml").write_text("\n".join(tei), encoding="utf-8")

    # report
    n_ok = sum(1 for v in variants if v["parsed"])
    types = defaultdict(int)
    for v in variants: types[v["type"]] += 1
    print(f"lemma entries (from plate) : {sum(len(v) for v in PAGES.values())}")
    print(f"readings parsed            : {len(variants)}  witness-attributed: {n_ok} ({100*n_ok/len(variants):.0f}%)")
    print("types                      : " + ", ".join(f"{k}={v}" for k,v in sorted(types.items(), key=lambda kv:-kv[1])))
    kinds = defaultdict(int)
    for v in variants: kinds[v["kind"]] += 1
    print("kinds                      : " + ", ".join(f"{k}={v}" for k,v in sorted(kinds.items(), key=lambda kv:-kv[1])))
    print("citations per witness      : " + ", ".join(f"{w}={cites.get(w,0)}" for w in ORDER))
    print("\ntop witness affinities (shared readings / all co-occurrences):")
    for r in ranked[:8]:
        print(f"   {r['pair']:<8} agree={r['agreements']:<4} oppose={r['oppositions']:<4} affinity={r['affinity']}")
    if unparsed: print("\nUNPARSED:", unparsed)
    return variants, ranked, cites

if __name__ == "__main__":
    main()
