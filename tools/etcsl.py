#!/usr/bin/env python3
"""etcsl.py - fetch the Electronic Text Corpus of Sumerian Literature from the Oxford archive.

The archive gives each composition twice: a transliteration, every word carrying its lemma and a
gloss, and a prose translation, paragraph by paragraph. Both are kept as they were issued.

    python3 tools/etcsl.py

J. A. Black, G. Cunningham, J. Ebeling, E. Flückiger-Hawker, E. Robson, J. Taylor and
G. Zólyomi, The Electronic Text Corpus of Sumerian Literature, Oxford 1998-2006.
CC BY-NC-SA 3.0. docs/data/babylonica/etcsl-source.json.gz carries the same licence.
"""
import gzip, html, io, json, re, sys, urllib.request, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
HOST = "https://llds.ling-phil.ox.ac.uk"; ITEM = HOST + "/llds/xmlui/handle/20.500.14106/2518"

def get(u):
    q = urllib.request.Request(u, headers={"User-Agent": "Kiliani critical edition (nicholaskouns-create.github.io/Kiliani)"})
    with urllib.request.urlopen(q, timeout=120) as r: return r.read()

def fetch():
    links = []
    try: links = [html.unescape(x) for x in re.findall(r'href="([^"]*bitstream[^"]*)"', get(ITEM).decode("utf-8", "replace"))]
    except Exception as e: print("item page:", e)
    print("files offered:", links)
    for u in [x for x in links if ".zip" in x] + ["/llds/xmlui/bitstream/handle/20.500.14106/2518/etcsl.zip"]:
        u = u if u.startswith("http") else HOST + u
        try: b = get(u)
        except Exception as e: print("not at", u, e); continue
        if b[:2] == b"PK": print("fetched", u, len(b), "bytes"); return zipfile.ZipFile(io.BytesIO(b))
        print("not a zip:", u, b[:80])
    sys.exit("The archive did not give up etcsl.zip.")

if __name__ == "__main__":
    z = fetch(); names = [n for n in z.namelist() if not n.endswith("/")]; print(len(names), "files", names[:10])
    raw = {n: z.read(n).decode("utf-8", "replace") for n in names if re.search(r"(^|/)[tc]\.[\w.]+\.xml$", n)}
    print(len(raw), "files of text")
    if len(raw) < 700: sys.exit("Fewer files than the corpus holds; nothing was written.")
    o = R / "docs/data/babylonica"; o.mkdir(parents=True, exist_ok=True)
    (o / "etcsl-source.json.gz").write_bytes(gzip.compress(json.dumps(raw, ensure_ascii=False).encode(), 9, mtime=0))
