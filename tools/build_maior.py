#!/usr/bin/env python3
"""The close of the Passio maior, word by word.

Reads   texts/passio-maior/collation/closing_chapter.py          Emmerich's text and notes
        texts/passio-minor/collation/de-memoria-sacra/back.xml   Vat. lat. 8565, p. 375
Writes  docs/passio-maior.html (between its markers)
        docs/data/maior-closing.json
        docs/data/apparatus_zone_links.json, and the records that repeat it
        texts/passio-maior/collation/README.md

    python3 tools/build_maior.py
"""
from __future__ import annotations
import difflib, html, importlib.util, json, re, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "texts/passio-maior/collation/closing_chapter.py"
spec = importlib.util.spec_from_file_location("whole_passion", SRC.with_name("whole_passion.py"))
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
spec = importlib.util.spec_from_file_location("closing_chapter", SRC)
D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
e = html.escape


def norm(w: str) -> str:
    """Spelling set aside: case, accents, ae/e, i/j/y, u/v, nihil/nichil, doubled letters."""
    w = unicodedata.normalize("NFKD", w.lower())
    w = re.sub(r"[^a-z]", "", w)
    for a, b in (("ae", "e"), ("oe", "e"), ("j", "i"), ("y", "i"), ("v", "u"), ("ch", "h"), ("mpn", "mn"), ("exst", "ext"), ("w", "uu")):
        w = w.replace(a, b)
    w = re.sub(r"(.)\1+", r"\1", w)
    w = re.sub(r"ti(?=[aeou])", "ci", w)
    w = re.sub(r"bur[hc]$", "burg", w)
    w = {"heiulans": "eiulans", "mogoncie": "magoncie"}.get(w, w)
    return re.sub(r"bonefa[ct]i", "bonifaci", w)


def emmerich() -> list[dict]:
    words, page, sec = [], 0, ""
    for tok in D.TEXT.split():
        if tok[0] == "@": page = int(tok[1:]); continue
        if tok[0] == "§": sec = tok[1:]; first = True; continue
        n = re.findall(r"\{(\d+)\}", tok)
        w = {"i": len(words), "w": re.sub(r"\{\d+\}", "", tok), "page": page, "n": [f"{page}.{x}" for x in n]}
        if sec: w["chapter"] = int(sec); sec = ""
        words.append(w)
    return words


def vatican() -> list[dict]:
    """p. 375 to the Amen, words joined across the line ends."""
    words, carry = [{"w": "obtutum", "z": ["V375a1"]}], None  # the last whole word of p. 374
    for ab in ET.parse(ROOT / "texts/passio-minor/collation/de-memoria-sacra/back.xml").getroot().iter("ab"):
        z = ab.get("n", "")
        if not z.startswith("V375"): continue
        if z == "V375b25": break
        toks = ab.find(".//expan").text.split()
        for k, t in enumerate(toks):
            if carry: words[-1]["w"] += t; words[-1]["z"].append(z); carry = None
            else: words.append({"w": t.replace("[lu]", "lu"), "z": [z]})
            if t.endswith("-") and k == len(toks) - 1: words[-1]["w"] = words[-1]["w"][:-1]; carry = True
    for k in range(len(words) - 2, -1, -1):  # quo modo, written as two words
        if words[k]["w"] == "quo" and words[k + 1]["w"] == "modo": words[k]["w"] = "quo modo"; del words[k + 1]
    return words


def align(E, V):
    """Every Emmerich word gets its Vatican word; what is added stands with the word before it."""
    sm = difflib.SequenceMatcher(None, [norm(x["w"]) for x in E], [norm(x["w"]) or "gap" for x in V], autojunk=False)
    for tag, i, j, k, l in sm.get_opcodes():
        if tag == "equal":
            for a, b in zip(range(i, j), range(k, l)): E[a].update(v=V[b]["w"], z=V[b]["z"], s="same" if E[a]["w"].strip(",.:;").lower().replace("v", "u") == V[b]["w"].strip(",.:;").lower().replace("v", "u") else "spelling")
        elif tag == "replace" and j - i == l - k:
            for a, b in zip(range(i, j), range(k, l)): E[a].update(v=V[b]["w"], z=V[b]["z"], s="gap" if V[b]["w"] == "[…]" else "other")
        elif tag == "insert":
            t = E[max(i - 1, 0)]; t.setdefault("add", []).extend({"w": V[b]["w"], "z": V[b]["z"]} for b in range(k, l))
        elif tag == "delete":
            for a in range(i, j): E[a].update(s="absent")
        else: raise SystemExit(f"align by hand: {[x['w'] for x in E[i:j]]} / {[x['w'] for x in V[k:l]]}")
    return E


def main() -> None:
    E, V = emmerich(), vatican()
    align(E, V)
    # Words that only change places read as moved, not as added and lost.
    absent = [w for w in E if w.get("s") == "absent"]
    for host in E:
        for ad in list(host.get("add", [])):
            hit = next((w for w in absent if norm(w["w"]) == norm(ad["w"]) and abs(w["i"] - host["i"]) < 5), None)
            if hit: hit.update(s="moved", v=ad["w"], z=ad["z"]); absent.remove(hit); host["add"].remove(ad)
        if not host.get("add"): host.pop("add", None)

    notes = [{"id": f"{p}.{n}", "page": p, "n": n, "verbatim": v, "readings": [{"r": r, "w": w.split()} for r, w in rs],
              "vatican": {"reading": vr, "with": vw, **({"note": nn} if nn else {})}} for p, n, v, rs, vw, vr, nn in D.NOTES]
    marks = [m for w in E for m in w["n"]]
    assert sorted(marks) == sorted(x["id"] for x in notes), set(marks) ^ {x["id"] for x in notes}
    for x in notes:
        w = next(w for w in E if x["id"] in w["n"]); x["word"] = w["i"]
        x["regions"] = w.get("z") or next(q["z"] for q in E[w["i"]:] if q.get("z"))
    counts = Counter(w.get("s", "?") for w in E)
    added = sum(len(w.get("add", [])) for w in E)
    withs = Counter(s for x in notes if isinstance(x["vatican"]["with"], list) for s in x["vatican"]["with"])
    dep = [x for x in notes if isinstance(x["vatican"]["with"], list)]
    alone = [x for x in notes if x["vatican"]["with"] == "alone"]
    agree = [x for x in notes if x["vatican"]["with"] == "text"]
    places = check_places(E, V)
    summary = {"emmerich_words": len(E), "vatican_words": len(V), "notes": len(notes), "same": counts["same"], "spelling": counts["spelling"],
               "other": counts["other"], "moved": counts["moved"], "gap": counts["gap"], "added": added,
               "notes_with_text": len(agree), "notes_with_a_variant": len(dep), "notes_alone": len(alone), "notes_corrected": sum(x["vatican"]["with"] == "corrected" for x in notes), "shared_with": dict(withs)}
    assert counts["absent"] == 0 and sum(counts.values()) == len(E), counts
    data = {"note": "Emmerich 1896, pp. 23–25, set word by word beside Vat. lat. 8565, p. 375. Generated by tools/build_maior.py.",
            "sources": {"emmerich": "https://archive.org/details/derheiligekilian00emmeuoft/page/24/mode/2up", "vatican": "https://digi.vatlib.it/view/MSS_Vat.lat.8565/0382"},
            "sigla": {k: {"shelfmark": a, "date": b, "note": c} for k, (a, b, c) in D.SIGLA.items()}, "summary": summary, "words": E, "notes": notes,
            "more_manuscripts": D.MORE, "places": places,
            "unnoted": [{"emmerich": a, "vatican": b, "region": z} for a, b, z in D.UNNOTED],
            "seam": [{"witness": a, "latin": b, "says": c, "source": d} for a, b, c, d in D.SEAM],
            "parchment": [{"region": z, "question": q, "seen": s, "look_for": l} for z, q, s, l in D.PARCHMENT]}
    put = lambda p, o: (ROOT / p).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    put("docs/data/maior-closing.json", data)
    data["whole_passion"] = whole(); put("docs/data/maior-closing.json", data)
    links(notes); page(data); readme(data)
    print(json.dumps(summary, ensure_ascii=False))


def whole() -> dict:
    row = lambda r: dict(zip(("chapter", "emmerich", "vatican", "vatican_page", "brussels", "brussels_folio", "also_in", "kind"), r))
    S = [row(r) for r in W.SHARED]
    for r in S:
        if r["kind"] == "same" and r["also_in"] != "M": assert flat(r["vatican"].split(",")[0]) == flat(r["brussels"]), r
        assert flat(r["emmerich"]) != flat(r["vatican"].split(",")[0]), r
    own = [r for r in S if not r["also_in"]]
    return {"read": "Vat. lat. 8565, pp. 366–375; Brussels, KBR 9290, f. 136v–138v; Clm 22242, f. 25r–29r; Linz, Hs. 378, f. 146v–152r; Emmerich 1896, pp. 11–25. Read 22 December 2026. A list of places, not a full transcription.",
            "shared": S, "kept_in_brussels": [dict(zip(("chapter", "emmerich", "vatican", "vatican_page", "brussels", "brussels_folio"), r)) for r in W.KEPT],
            "from_the_shorter_passion": [dict(zip(("passio_minor_c10", "brussels", "folio"), r)) for r in W.MINOR],
            "counts": {"shared": len(S), "in_no_other": len(own), "same_words": sum(r["kind"] == "same" for r in own), "same_damage": sum(r["kind"] == "gap" for r in own), "also_in_one_of_emmerichs": len(S) - len(own)}}


def flat(t: str) -> str:
    return " ".join(norm(w) for w in t.split() if norm(w))


def check_places(E, V) -> list[dict]:
    """Every quoted reading stands in its manuscript, and no difference in wording is left out."""
    texts = {k: flat(m["text"]) for k, m in D.MORE.items()}
    texts["V"] = flat(" ".join(w["w"] for w in V)); em = flat(" ".join(w["w"] for w in E))
    words = [norm(w["w"]) for w in E]; out = []
    for row in D.PLACES:
        head = flat(row[0].split("…")[0]).split(); k = row[0]
        assert " ".join(head) in em, k
        i = next(i for i in range(len(words)) if words[i:i + len(head)] == head) if k != "adiens" else words.index("adiens")
        rec = {"emmerich": k, "word": i, "length": len(head)}
        for sig, v in zip(("V", "Wi", "Li", "Br"), row[1:]):
            if v == "=": assert " ".join(head) in texts[sig], (k, sig)
            elif v not in ("[…]", "left out", "recast", "left out: the Life follows"): assert flat(v.split(",")[0]) in texts[sig], (k, sig, v)
            rec[sig] = "" if v == "=" else v
        out.append(rec)
    covered = {j for p in out for j in range(p["word"] - 1, p["word"] + p["length"] + 1)}
    q = next(i for i, w in enumerate(words) if w == norm("quia") and words[i + 1] == "ad"); covered |= set(range(q - 1, len(words)))
    covered.add(words.index("magoncie"))  # magontine in Linz, a form of the city's name
    for sig in D.MORE:
        W = texts[sig].split()
        for tag, a, b, c, d in difflib.SequenceMatcher(None, [w for w in words if w], W, autojunk=False).get_opcodes():
            if tag != "equal" and not set(range(a, max(b, a + 1))) <= covered: raise SystemExit(f"{sig}: not in PLACES: {words[a:b]} / {W[c:d]}")
    return out


def links(notes) -> None:
    """The lines of p. 375 point to Emmerich's notes on this text, the Passio maior."""
    load = lambda n: json.loads((ROOT / "docs/data" / n).read_text(encoding="utf-8"))
    put = lambda n, o: (ROOT / "docs/data" / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    by = {}
    for x in notes:
        for z in x["regions"]: by.setdefault(z, []).append(x)
    regs = [r["id"] for r in load("tei_regions_alignment_index.json")["regions"]]
    out = {"note": "Lines of Vat. lat. 8565, p. 375, and Emmerich's notes on the same words of the Passio maior (1896, pp. 23–25). Generated by tools/build_maior.py.",
           "work": "Passio maior Kiliani, BHL 4661", "href": "passio-maior.html#n{n}", "total_zones": len(regs),
           "links": [{"zone_id": z, "surface": "Vat.lat.8565_0382.jpg", "apparatus_pages": sorted({x["page"] for x in by[z]}), "app_n": [x["id"] for x in by[z]]} for z in regs if z in by]}
    put("apparatus_zone_links.json", out)
    r = load("variant-witness-resolver.json"); r["proposed_zone_links"] = []
    r["note"] = "Printed apparatus witness attributions for the Passio minor. The lines of Vat. lat. 8565 carry the Passio maior and are linked to its own apparatus in apparatus_zone_links.json."
    put("variant-witness-resolver.json", r)
    q = load("spatial-relationship-index.json")
    q["note"] = "Each manuscript line and the notes on its words. Lines of Vat. lat. 8565 carry Emmerich's notes on the Passio maior; the 361 readings listed by variant belong to the Passio minor."
    for z, rec in q["byRegion"].items():
        rec.update(lemmas=[x["id"] for x in by.get(z, [])], variants=[], status="emmerich-maior" if z in by else "unlinked")
        if z in by: rec["work"] = "BHL 4661"
    for v in q["byVariant"].values(): v["regions"] = []
    q["counts"].update(region_variant_edges=0, region_maior_note_edges=sum(len(v) for v in by.values()))
    put("spatial-relationship-index.json", q)
    a = load("spatial-annotations.json")
    for it in a["items"]:
        z = it["id"].split("#")[1]
        it["body"] = [it["body"][0]] + [{"type": "TextualBody", "purpose": "commenting", "value": f"Emmerich 1896, Passio maior, p. {x['page']}, n. {x['n']}: {x['verbatim']}"} for x in by.get(z, [])]
    put("spatial-annotations.json", a)
    # The stored line texts follow the transcription.
    root = ET.parse(ROOT / "texts/passio-minor/collation/de-memoria-sacra/back.xml").getroot()
    text = {ab.get("n"): (ab.find(".//abbr").text, ab.find(".//expan").text) for ab in root.iter("ab") if ab.find(".//expan") is not None}
    def walk(o):
        if isinstance(o, dict):
            t = text.get(str(o.get("id")))
            if t:
                if "diplomatic" in o: o["diplomatic"] = t[0]
                if "expanded" in o: o["expanded"] = t[1]
                if "text" in o and isinstance(o["text"], str): o["text"] = t[1]
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for n in ("spatial-lexical-candidates.json", "continuous-sequence-alignment.json"):
        o = load(n); walk(o); put(n, o)
    p = ROOT / "docs/vatican.html"; s = p.read_text(encoding="utf-8")
    for z, (ab, ex) in text.items():
        if not z.startswith("V375"): continue
        s = re.sub(r'(>%s0?%s</a></td><td lang="la">)[^<]*(</td><td lang="la">)[^<]*(</td>)' % (z[4], z[5:]), lambda m: m[1] + e(ab, False) + m[2] + e(ex, False) + m[3], s)
    p.write_text(s, encoding="utf-8")


def norm_all(t: str) -> str:
    return flat(t)


def sg(x) -> str:
    return " ".join('<span class="sg">' + re.sub(r"(\d)", r"<sup>\1</sup>", s) + "</span>" for s in x)


def crop(z, regs, pad=8) -> str:
    r = regs[z]; x, y = max(0, r["ulx"] - pad), max(0, r["uly"] - pad); w, h = r["lrx"] - x + pad, r["lry"] - y + pad
    return r["graphic_url"].replace("/full/full/", f"/{x},{y},{w},{h}/full/"), w, h


def page(d) -> None:
    regs = {r["id"]: r for r in json.loads((ROOT / "docs/data/tei_regions_alignment_index.json").read_text())["regions"]}
    s, out = d["summary"], []
    note = {x["id"]: x for x in d["notes"]}
    out.append(f'<p class="lbl">{s["emmerich_words"]} words · {s["notes"]} notes · {s["same"]} words alike, {s["spelling"]} spelled otherwise, {s["other"]} different, {s["moved"]} moved, {s["added"]} added, {s["gap"]} rubbed</p>')
    out.append('<div class="pm-key"><span class="k other">different word</span><span class="k moved">moved</span><span class="k added">added</span><span class="k gap">rubbed</span><span class="k n">has a note</span></div>')
    para, lastp = [], 0
    inplace = {j for p in d["places"] for j in range(p["word"], p["word"] + p["length"])}
    def flush():
        if para: out.append('<div class="pm" lang="la">' + "".join(para) + "</div>"); para.clear()
    for w in d["words"]:
        if w.get("chapter"):
            flush(); out.append(f'<h3 class="pm-ch">{w["chapter"]}</h3>')
        if w["page"] != lastp:
            para.append(f'<span class="pm-pg">p. {w["page"]}</span>'); lastp = w["page"]
        cls = [w["s"]] + (["n"] if w["n"] or w["i"] in inplace else [])
        v = w["v"] if w["s"] != "same" else ""
        nt = "".join(f'<sup>{note[i]["n"]}</sup>' for i in w["n"])
        attr = f' data-n="{" ".join(w["n"])}"' if w["n"] else ""
        tag = "button type=\"button\"" if w["n"] or w["i"] in inplace else "span"
        para.append(f'<{tag} class="w {" ".join(cls)}" id="w{w["i"]}" data-z="{w["z"][0]}"{attr}><b>{e(w["w"])}{nt}</b><i>{e(v) or "&nbsp;"}</i></{tag.split()[0]}> ')
        for a in w.get("add", []): para.append(f'<span class="w added" data-z="{a["z"][0]}"><b>&nbsp;</b><i>{e(a["w"])}</i></span> ')
    flush()
    collation = "\n".join(out)

    def withv(x):
        w = x["vatican"]["with"]
        return "with the printed text" if w == "text" else "alone" if w == "alone" else "rubbed" if w == "gap" else "corrected" if w == "corrected" else "with " + sg(w)
    rows = "\n".join(f'<tr id="n{x["id"]}"><td class="num"><a href="#w{x["word"]}">{x["page"]}, {x["n"]}</a></td><td lang="la">{e(x["verbatim"], False)}</td><td lang="la">{e(x["vatican"]["reading"], False)}</td><td>{withv(x)}{". " + e(x["vatican"]["note"], False)[0].upper() + e(x["vatican"]["note"], False)[1:] if x["vatican"].get("note") else ""}</td><td class="num">{", ".join(f"<a href=\'regions.html#region={z}\'>{z[4:]}</a>" for z in x["regions"])}</td></tr>' for x in d["notes"])
    place = {p["emmerich"]: p for p in d["places"]}
    def new(k):
        me = norm_all(place[k]["V"]); return sg([x for x in ("Wi", "Li", "Br") if place[k][x] and (norm_all(place[k][x]) == me or k == "obtutum")])
    key = {"23.33": "obtutum", "24.1": "ad oculos mentis", "24.2": "puerorum praeconia", "24.11": "Ex longinquis Kylianum", "24.16": "oblivione", "24.9": "persequi"}
    dep = "\n".join(f'<tr><td lang="la">{e(x["vatican"]["reading"], False)}</td><td>{sg(x["vatican"]["with"])}</td><td>{new(key[x["id"]]) or "–"}</td><td class="num"><a href="#n{x["id"]}">p. {x["page"]}, n. {x["n"]}</a></td></tr>' for x in d["notes"] if isinstance(x["vatican"]["with"], list))
    alone = [x for x in d["notes"] if x["vatican"]["with"] == "alone"]
    al = "\n".join([f'<tr><td lang="la">{e(x["vatican"]["reading"], False)}</td><td lang="la">{e(place[{"24.4": "ab incolis", "24.28": "eo itaque tempore", "25.11": "fuerant"}[x["id"]]]["emmerich"])}</td><td>–</td><td class="num"><a href="#n{x["id"]}">p. {x["page"]}, n. {x["n"]}</a></td></tr>' for x in alone] +
                   [f'<tr><td lang="la">{e(u["vatican"])}</td><td lang="la">{e(u["emmerich"])}</td><td>{new(u["emmerich"]) or "–"}</td><td class="num"><a href="regions.html#region={u["region"]}">line {u["region"][4:]}</a></td></tr>' for u in d["unnoted"]])
    seam = "\n".join(f'<li><h3>{e(x["witness"], False)}</h3><blockquote lang="la">{e(x["latin"], False)}</blockquote><p>{e(x["says"], False)}</p><p class="lbl">{e(x["source"], False)}</p></li>' for x in d["seam"])
    par = []
    for x in d["parchment"]:
        u, w, h = crop(x["region"], regs)
        par.append(f'<li id="q-{x["region"]}"><h3>{e(x["question"], False)}</h3><a class="strip" href="regions.html#region={x["region"]}"><img loading="lazy" src="{u}" width="{w}" height="{h}" alt="Vat. lat. 8565, p. 375, line {x["region"][4:]}"></a><p>{e(x["seen"], False)}</p><p><strong>Look for:</strong> {e(x["look_for"], False)}</p><p class="lbl">p. 375, line {x["region"][4:]}</p></li>')
    sw = s["shared_with"]
    num = ["No", "One", "Two", "Three", "Four", "Five", "Six"]
    prose = (f'<p>At {s["notes_with_text"]} of Emmerich’s {s["notes"]} notes the Vatican copy reads as he prints. {num[s["notes_with_a_variant"]]} times it shares a variant with his manuscripts: with Bern 598 ({sg(["B1"])}) {sw.get("B1",0)} times, with Bern 111 ({sg(["B2"])}) {sw.get("B2",0)} and with Bamberg ({sg(["Bb"])}) {sw.get("Bb",0)}. Once a darker stroke corrects <i lang="la">persequi</i>, his reading, to <i lang="la">prosequi</i>.</p>'
             '<p>The third column adds the manuscripts he did not use: Windberg (<span class="sg">Wi</span>), Linz (<span class="sg">Li</span>) and Brussels (<span class="sg">Br</span>).</p>')
    wp = d["whole_passion"]; vp = lambda z: f'<a href="https://digi.vatlib.it/view/MSS_Vat.lat.8565/{int(z[:3]) + 7:04d}">{z[:3]}{z[3]}</a>'
    wrow = lambda r, extra="": f'<tr><td lang="la">{e(r["emmerich"], False)}</td><td lang="la">{e(r["vatican"], False)}</td><td lang="la">{e(r["brussels"], False)}</td><td class="num">c. {r["chapter"]}{extra}</td><td class="num">p. {vp(r["vatican_page"])}; f. {r["brussels_folio"]}</td></tr>'
    whole_t = "\n".join(wrow(r, f' · also {sg([r["also_in"]])}' if r["also_in"] else "") for r in wp["shared"]); kept_t = "\n".join(wrow(r) for r in wp["kept_in_brussels"])
    from PIL import Image
    def pair(h, t, v, b):
        w, hh = Image.open(ROOT / "docs/assets/maior" / b[0]).size; alt = lambda c: re.sub("<[^>]+>", "", c)
        return (f'<h3>{h}</h3><p>{t}</p><figure class="strip"><img loading="lazy" src="{v[0]}" width="{v[1]}" height="{v[2]}" alt="Vat. lat. 8565, {alt(v[3])}"><figcaption>Vatican, {v[3]}. <span class="muted">Biblioteca Apostolica Vaticana.</span></figcaption></figure>'
                f'<figure class="strip"><img loading="lazy" src="assets/maior/{b[0]}" width="{w}" height="{hh}" alt="Brussels, ms. 9290, {alt(b[1])}"><figcaption>Brussels, {b[1]}. <span class="muted">KBR, ms. 9290. CC0.</span></figcaption></figure>')
    figs = {f: f'<figure class="strip"><img loading="lazy" src="assets/maior/{f}" width="{w}" height="{h}" alt="{re.sub("<[^>]+>", "", c)}"><figcaption>{c} <span class="muted">{cr}</span></figcaption></figure>' for f, w, h, c, cr in D.STRIPS}
    cell = lambda v: '<td class="same">=</td>' if not v else f'<td lang="la">{e(v, False)}</td>' if v not in ("left out", "recast", "left out: the Life follows") else f"<td>{v}</td>"
    ptab = "\n".join(f'<tr id="p{i}"><td lang="la"><a href="#w{p["word"]}">{e(p["emmerich"], False)}</a></td>{"".join(cell(p[k]) for k in ("V", "Wi", "Li", "Br"))}</tr>' for i, p in enumerate(d["places"]))
    mlist = "\n".join(f'<li><strong>{m["name"]}</strong> <span class="sg">{k}</span> · <a href="{m["view"]}">{m["shelfmark"]}</a>, {m["folios"]}, {m["date"].replace("s.", "saec.")}, from {m["origin"]}</li>' for k, m in d["more_manuscripts"].items())
    blocks = {"PROSE": prose, "COLLATION": collation, "NOTES": rows, "SHARED": dep, "ALONE": al, "SEAM": seam, "PARCHMENT": "\n".join(par), "MSS": mlist, "PLACES": ptab, "COUNT": f'<p>Two words in one chapter could be chance. So the whole Passion was read, from the prologue on, in the Vatican copy, Brussels, Windberg and Linz side by side. The Vatican copy and Brussels go together at <strong>{wp["counts"]["shared"]} places</strong>. At {wp["counts"]["in_no_other"]} of them no other manuscript read here has the reading, and Emmerich reports none that does.</p>', "PAIRS": "\n".join(pair(*x) for x in W.PAIRS), "WHOLE": whole_t, "KEPT": kept_t,
              "FIGGAP": figs["windberg-f29r-publicitus.jpg"] + figs["linz-f152r-pollicitus.jpg"], "FIGBR": figs["brussels-f138v-presbyter.jpg"] + figs["brussels-f138v-martyris.jpg"], "FIGPROMISE": figs["brussels-f138v-promise.jpg"],
              "PJSON": '<script type="application/json" id="pm-places">' + json.dumps([[p["word"], p["length"], p["V"], p["Wi"], p["Li"], p["Br"], p["emmerich"]] for p in d["places"]], ensure_ascii=False) + "</script>",
              "JSON": '<script type="application/json" id="pm-notes">' + json.dumps({k: {"v": n["verbatim"], "p": n["page"], "n": n["n"], "r": n["vatican"]["reading"], "w": n["vatican"]["with"], "t": n["vatican"].get("note", ""), "z": n["regions"]} for k, n in note.items()}, ensure_ascii=False).replace("</", "<\\/") + "</script>"}
    p = ROOT / "docs/passio-maior.html"; t = p.read_text(encoding="utf-8")
    for k, b in blocks.items():
        t, n = re.subn(rf"(<!-- {k} -->).*?(<!-- /{k} -->)", lambda m: m[1] + "\n" + b + "\n" + m[2], t, flags=re.S); assert n == 1, k
    p.write_text(t, encoding="utf-8")


def readme(d) -> None:
    s = d["summary"]; sw = ", ".join(f"{k} {v}" for k, v in sorted(s["shared_with"].items(), key=lambda x: -x[1]))
    rows = "\n".join(f'| {x["page"]}, {x["n"]} | {x["verbatim"]} | {x["vatican"]["reading"]} | {x["vatican"]["with"] if isinstance(x["vatican"]["with"], str) else "with " + ", ".join(x["vatican"]["with"])} | {", ".join(x["regions"])} |' for x in d["notes"])
    (ROOT / "texts/passio-maior/collation/README.md").write_text(f"""# The close of the *Passio maior*, word by word

<!-- Generated by tools/build_maior.py from closing_chapter.py. Edit that file, not this one. -->

Emmerich 1896, pp. 23–25, from the word where Vat. lat. 8565, p. 375 takes up the
text to the Amen, with his {s["notes"]} notes, transcribed from the page images on
22 December 2026 and set beside the Vatican page, whose transcription was read
again on the Library's photograph the same day.
[Read it on the site](https://nicholaskouns-create.github.io/Kiliani/passio-maior.html).

- {s["emmerich_words"]} words: {s["same"]} alike, {s["spelling"]} spelled otherwise, {s["other"]} different, {s["moved"]} moved, {s["added"]} added in the Vatican copy, {s["gap"]} rubbed.
- In {s["notes_with_text"]} of the {s["notes"]} notes the Vatican copy stands with the printed text; in {s["notes_with_a_variant"]} it shares a variant ({sw}); in {s["notes_alone"]} it stands alone.
- Three manuscripts Emmerich did not use were read on their libraries' photographs the same day: Windberg (Munich, BSB, Clm 22242), Linz (OÖ Landesbibliothek, Hs. 378) and Brussels (KBR, ms. 9290), a copy of Namur 53 (Barlava 2005, p. 40). Their full text of this chapter is in `closing_chapter.py`, under `MORE`.
- Through the whole Passion the Vatican copy and Brussels go together at {d["whole_passion"]["counts"]["shared"]} places listed in `whole_passion.py`; at {d["whole_passion"]["counts"]["in_no_other"]} of them no other manuscript read here, and none that Emmerich reports, has the reading.
- Dublin, NLI 19375, Namur 53 and Cologne W 164 are not in Emmerich. They join when their pages can be read: add their readings to `closing_chapter.py` and run `python3 tools/build_maior.py`.

## Where the wording differs

"=" means as Emmerich prints.

| Emmerich | Vatican | Windberg | Linz | Brussels |
|---|---|---|---|---|
{chr(10).join("| " + " | ".join([p["emmerich"]] + [p[k] or "=" for k in ("V", "Wi", "Li", "Br")]) + " |" for p in d["places"])}

## The Vatican copy and Brussels, whole Passion

Read side by side with Windberg and Linz on 22 December 2026. A list of places, not a full transcription.

| c. | Emmerich, Windberg, Linz | Vatican | p. | Brussels | f. | Also in |
|---|---|---|---|---|---|---|
{chr(10).join(f'| {r["chapter"]} | {r["emmerich"]} | {r["vatican"]} | {r["vatican_page"]} | {r["brussels"]} | {r["brussels_folio"]} | {r["also_in"] or "–"} |' for r in d["whole_passion"]["shared"])}

Brussels keeps what the Vatican copy has lost or changed:

{chr(10).join(f'- c. {r["chapter"]}: *{r["brussels"]}* (f. {r["brussels_folio"]}); Vatican, p. {r["vatican_page"]}: *{r["vatican"]}*' for r in d["whole_passion"]["kept_in_brussels"])}

In c. 14 Brussels (f. 138ra) carries words of the shorter Passion, c. 10: *eadem nocte cum omni celeritate* and *illorum capse et crux et euangelium*.

## Emmerich's notes

| Emmerich | His note | Vat. lat. 8565 | Stands | Line |
|---|---|---|---|---|
{rows}
""", encoding="utf-8")


if __name__ == "__main__":
    main()
