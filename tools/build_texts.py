#!/usr/bin/env python3
"""Build the searchable ancient-text collections of the Bibliotheca.

    python3 -I tools/build_texts.py --step DIR --bdb DIR --oracc DIR --syriac DIR --talmud DIR --etcsl DIR

STEPBible-Data (CC BY 4.0), openscriptures/HebrewLexicon (CC BY 4.0),
oracc/catf (CC0), srophe/syriac-corpus (CC BY 4.0), Sefaria-Export json
(the Jerusalem Talmud, ed. and tr. H. W. Guggenheimer, CC BY), cdli-gh/ETCSL2conll
(the Oxford deposit of ETCSL, CC BY-NC-SA 3.0).

Each row is [reference, title, original, english, link, note].
"""
import argparse, gzip, html, json, pathlib, re, unicodedata
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets/texts"
SHARD = 2_600_000                     # characters of JSON before compression
squash = lambda s: re.sub(r"\s+", " ", s).strip()
local = lambda e: e.tag.rsplit("}", 1)[-1] if isinstance(e.tag, str) else ""
XML = "{http://www.w3.org/XML/1998/namespace}"


def plain(s):
    s = re.sub(r'<sup[^>]*class="footnote-marker"[^>]*>.*?</sup>', "", s, flags=re.S)
    # Footnotes hold their own <i> elements, so close them by depth.
    out, i = [], 0
    while True:
        j = s.find('<i class="footnote"', i)
        if j < 0:
            out.append(s[i:]); break
        out.append(s[i:j]); depth = 0
        for m in re.compile(r"<(/?)i\b[^>]*>").finditer(s, j):
            depth += -1 if m[1] else 1
            if not depth: break
        i = m.end()
    s = re.sub(r"<(br|BR|p)\s*/?>", " ", "".join(out))
    return squash(html.unescape(re.sub(r"<[^>]+>", "", s)))


def talmud(d):
    order = ["Zeraim", "Moed", "Nashim", "Nezikin", "Tahorot"]
    books = sorted((d / "Yerushalmi").glob("Seder */*"), key=lambda p: (order.index(p.parent.name.split()[1]), p.name))
    for b in books:
        he = next(iter(b.glob("Hebrew/*Guggenheimer*.json")), None)
        en = next(iter(b.glob("English/*Guggenheimer*.json")), None)
        if not he: print("no Guggenheimer text", b.name); continue
        H = json.loads(he.read_text()); E = json.loads(en.read_text()) if en else {"text": []}
        name = b.name.replace("Jerusalem Talmud ", "")
        if H.get("license") != "CC-BY" or (en and E.get("license") != "CC-BY"): print("licence field", name, H.get("license"), E.get("license"))
        def at(t, i): return t[i] if isinstance(t, list) and i < len(t) else ([] if isinstance(t, list) else "")
        for i, c in enumerate(H["text"]):
            for j, h in enumerate(c):
                for k, s in enumerate(h):
                    if not isinstance(s, str) or not s.strip(): continue
                    e = at(at(at(E["text"], i), j), k)
                    r = f"{i+1}:{j+1}:{k+1}"
                    yield [f"{name} {r}", f"Jerusalem Talmud, {name} {r}", plain(s), plain(e) if isinstance(e, str) else "",
                           f"https://www.sefaria.org/Jerusalem_Talmud_{name.replace(' ', '_')}.{r.replace(':', '.')}", ""]


def words(e, lang=None):
    """Text of e outside notes, a space between block elements."""
    out = []
    def walk(x):
        if local(x) in ("note", "fw"): return
        out.append(x.text or "")
        for c in x:
            walk(c); out.append(" " if local(c) in ("l", "p", "ab", "head", "div", "lb", "item", "cell") else ""); out.append(c.tail or "")
    walk(e); return squash("".join(out))


def syriac(d):
    files = sorted((d / "data/tei").glob("*.xml"), key=lambda p: (0, int(p.stem)) if p.stem.isdigit() else (1, p.stem))
    for f in files:
        try: r = ET.parse(f).getroot()
        except ET.ParseError as e: print("unreadable", f.name, e); continue
        find = lambda n: [x for x in r.iter() if local(x) == n]
        ts = next(iter(find("titleStmt")), None); body = next(iter(find("body")), None)
        if ts is None or body is None: continue
        T = {t.get("level"): words(t) for t in reversed([x for x in ts if local(x) == "title"])}
        title = T.get("a") or T.get("m") or T.get("s") or f.stem
        author = ", ".join(filter(None, (words(a) for a in ts if local(a) == "author")))
        series = T.get("s") if T.get("s") not in (title, "Digital Syriac Corpus") else ""
        dates = [x for x in find("origDate")]; date = squash(words(dates[0])) if dates else ""
        url = next((squash(x.text or "") for x in find("idno") if "syriaccorpus.org" in (x.text or "")), f"https://syriaccorpus.org/{f.stem}")
        url = re.sub(r"/tei$", "", url).replace("http://", "https://")
        w = words(body).split(" ")
        w = [x for x in w if x]
        if not any("\u0700" <= c <= "\u074f" for c in "".join(w[:4000])): continue
        n = -(-len(w) // 160)
        for i in range(n):
            yield [f"DSC {f.stem}" + (f" · {i+1}/{n}" if n > 1 else ""), title, " ".join(w[i*160:i*160+160]), "", url, " · ".join(filter(None, [author, series, date]))]


SAA = {"saao": "State Archives of Assyria", "riao": "Royal Inscriptions of Assyria", "ribo": "Royal Inscriptions of Babylonia",
       "rinap": "Royal Inscriptions of the Neo-Assyrian Period", "suhu": "Inscriptions of Suhu", "ario": "Achaemenid Royal Inscriptions"}


def letters(s):
    for a, b in (("sz", "š"), ("SZ", "Š"), ("s,", "ṣ"), ("S,", "Ṣ"), ("t,", "ṭ"), ("T,", "Ṭ"), ("h,", "ḫ"), ("'", "ʾ")): s = s.replace(a, b)
    return re.sub(r"(?<=[^\W\d_])\d+", lambda m: m[0].translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")), s.replace("_", ""))


def oracc(d):
    seen = set()
    for f in sorted(d.glob("*.catf")):
        for block in re.split(r"(?m)^(?=&[PQX]\d)", f.read_text())[1:]:
            L = block.splitlines(); m = re.match(r"&([PQX]\d+) = (.*)", L[0]); lang = re.search(r"lang (\w+)", block)
            # The export writes the Old Persian signs m and f as "disz" and "munus"; put them back.
            if lang and lang[1] == "peo":
                block = re.sub(r"(?<![({])disz(?![)}])", "m", re.sub(r"(?<![({])munus(?![)}])", "f", block)); L = block.splitlines()
            url = re.search(r"http://oracc.org/(\S+)", block); url = url and "https://oracc.org/" + url[1] or ""
            if url in seen: continue
            seen.add(url)
            text = " ".join(re.sub(r"^\S+\.\s", "", x) for x in L[1:] if x and x[0] not in "#@$&>")
            proj = url.split("/")[3] if url else f.stem.split("-")[0]
            if not text.strip(): continue
            text = letters(squash(text)).replace("ḫ", "h")
            if lang and lang[1] == "akk": text = text.replace("h", "ḫ").replace("H", "Ḫ")
            yield [m[1], letters(m[2]), text, "", url, " · ".join(filter(None, [SAA.get(proj, proj), {"akk": "Akkadian", "peo": "Old Persian", "sux": "Sumerian"}.get(lang and lang[1], lang and lang[1])]))]


def etcsl(d):
    """The Oxford corpus as deposited: each paragraph of English with the lines it translates."""
    b = d / "data/ota/extracted/etcsl"
    ent = {"c": "š", "C": "Š", "g": "ĝ", "G": "Ĝ", "s": "ṣ", "t": "ṭ", "h": "ḫ", "H": "Ḫ", "aleph": "ʾ", "X": "…", "S": "Ṣ", "T": "Ṭ", **{f"s{i}": "₀₁₂₃₄₅₆₇₈₉"[i] for i in range(10)}}
    sign = {"d", "ki", "jic", "mucen", "kuc", "m", "f", "urud", "sar", "gi", "dug", "kac", "sa", "im", "iku", "ance", "uzu", "ninda", "udu", "id2", "e2", "gud", "itid", "ku6", "kur", "lu2", "munus", "na4", "tug2", "u2", "iri", "zabar", "cah2", "gada", "siki", "cim", "tu9", "ku3", "ba", "nindan", "car2", "mul", "tum9"}
    old = str.maketrans("cCjJ", "šŠĝĜ")
    def read(f):
        t = f.read_text(errors="replace")
        t = re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#)([\w.]+);", lambda m: ent.get(m[1]) or ("{%s}" % m[1] if m[1] in sign else html.unescape(m[0]) if html.unescape(m[0]) != m[0] else ""), t)
        return ET.fromstring(re.sub(r"<!DOCTYPE.*?\]>|<!DOCTYPE[^>]*>", "", t, flags=re.S))
    key = lambda f: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", f.name)]
    for f in sorted((b / "transliterations").glob("*.xml"), key=key):
        n = f.name[2:-4]; r = read(f); g = b / "translations" / f"t.{n}.xml"
        title = re.sub(r"\s*-- a composite trans\w+", "", next(words(x) for x in r.iter() if local(x) == "title"))
        url = f"https://etcsl.orinst.ox.ac.uk/cgi-bin/etcsl.cgi?text=t.{n}"
        P, order = {}, []
        for l in [x for x in r.iter() if local(x) == "l"]:
            k = l.get("corresp") or f"none{len(order)//12}"
            if k not in P: P[k] = [l.get("n") or "", "", []]; order.append(k)
            P[k][1] = l.get("n") or ""; P[k][2].append(re.sub(r"(?<=[^\W\d_])\d+", lambda m: m[0].translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")), words(l).translate(old)))
        E = {x.get("id"): words(x) for x in read(g).iter() if local(x) == "p"} if g.exists() else {}
        for k in order:
            a, z, L = P[k]; yield [f"{n} · {a}" + (f"–{z}" if z != a else ""), title, " / ".join(filter(None, L)), E.get(k, ""), url, "Sumerian literature"]
        for k, v in E.items():
            if k not in P and v: yield [n, title, "", v, url, "Sumerian literature"]


def bdb(d):
    r = ET.parse(d / "BrownDriverBriggs.xml").getroot(); part = ""
    for p in r:
        lang = {"heb": "Hebrew", "arc": "Aramaic"}.get(p.get(XML + "lang"), "")
        for e in p.iter():
            if local(e) != "entry": continue
            for s in [x for x in e if local(x) == "status"]: e.remove(s)
            head = next((squash("".join(w.itertext())) for w in e.iter() if local(w) == "w"), "")
            defs = []
            for x in e.iter():
                if local(x) == "def":
                    v = squash("".join(x.itertext()))
                    if v and v not in defs: defs.append(v)
            yield [f"BDB {e.get('id')}", head, words(e), "; ".join(defs[:8]), "", lang]


def step(d):
    for pat, kind in (("TBESH*", "Hebrew and Aramaic"), ("TBESG*", "Greek"), ("TFLSJ  0-5624*", "Greek · Liddell, Scott and Jones"), ("TFLSJ extra*", "Greek · Liddell, Scott and Jones")):
        for line in next((d / "Lexicons").glob(pat)).read_text(encoding="utf-8-sig").splitlines():
            c = line.split("\t")
            if len(c) < 8 or not re.match(r"[HG]\d{4}", c[0]): continue
            sid = re.match(r"[HG]\d+\w?", c[1]); sid = sid[0] if sid else c[0]
            k = ("Aramaic" if c[5].startswith("A:") else "Hebrew") if kind.startswith("Heb") else kind
            yield [sid, f"{c[3].strip()} · {c[4].strip()}", plain(c[7]), c[6].strip(" `"), f"https://www.stepbible.org/?q=strong={sid}" if "extra" not in pat else "", k]


def main():
    a = argparse.ArgumentParser(); jobs = {"talmud": talmud, "syriac": syriac, "oracc": oracc, "etcsl": etcsl, "bdb": bdb, "step": step}
    for j in jobs: a.add_argument("--" + j, type=pathlib.Path)
    a = a.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    idx = OUT / "index.json"; index = json.loads(idx.read_text()) if idx.exists() else {}
    for j, fn in jobs.items():
        d = getattr(a, j)
        if not d: continue
        for old in OUT.glob(j + "-*.json.gz"): old.unlink()
        shards, buf, size, rows, nbytes = 0, [], 0, 0, 0
        def flush():
            nonlocal shards, buf, size, nbytes
            if not buf: return
            shards += 1; z = gzip.compress(json.dumps(buf, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0)
            (OUT / f"{j}-{shards:02d}.json.gz").write_bytes(z); nbytes += len(z); buf, size = [], 0
        for r in fn(d):
            r = [unicodedata.normalize("NFC", x or "") for x in r]
            buf.append(r); size += sum(map(len, r)); rows += 1
            if size > SHARD: flush()
        flush(); index[j] = {"shards": shards, "rows": rows, "bytes": nbytes}; print(j, index[j])
    idx.write_text(json.dumps(index, indent=1) + "\n")


if __name__ == "__main__": main()
