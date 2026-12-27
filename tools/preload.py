#!/usr/bin/env python3
"""preload.py: lists what the site keeps on a reader's device, in docs/preload.json.

    python3 tools/preload.py

pages: every page, script, style, drawing and small data file, kept after the first visit.
texts: the language tables, ancient texts, catalogues and gazetteer.
pictures: photographs, plates and PDFs. Texts and pictures are kept when the reader asks.
Archives, share cards and the readers' own offline copies are left out. Run it after adding files;
a file not listed still opens, and a page is kept when it is visited.
"""
import hashlib, json, re
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "docs"; out = dict(pages=[], texts=[], pictures=[]); h = hashlib.sha256()
for p in sorted(x for x in D.rglob("*") if x.is_file()):
    r = p.relative_to(D).as_posix(); n = p.stat().st_size; e = p.suffix.lower()
    if r in ("preload.json", "sw.js") or r.startswith("assets/originals/") or "offline" in p.name and e == ".html" or e in (".zip", ".md", ".py", ".txt", "") or (r.startswith("assets/og/") and e != ".svg") or p.name.startswith("."): continue
    if e in (".html", ".js", ".css", ".svg", ".xml") or e == ".json" and n < 200_000: k = "pages"
    elif e in (".gz", ".json", ".csv", ".jsonl"): k = "texts"
    elif e in (".jpg", ".jpeg", ".png", ".webp", ".pdf", ".woff2", ".woff"): k = "pictures"
    else: print("left out:", r); continue
    if k == "pages": h.update(r.encode() + p.read_bytes())
    out[k].append([re.sub(r"(^|/)index\.html$", r"\1", r) or "./", n])
out["made"] = h.hexdigest()[:16]
(D / "preload.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
print({k: (len(v), round(sum(x[1] for x in v) / 1e6, 1)) for k, v in out.items() if k != "made"}, out["made"])
