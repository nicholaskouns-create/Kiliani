#!/usr/bin/env python3
"""Build the IIIF manifest the plates viewer opens.

    python3 tools/make_plates_manifest.py

Reads the checksummed armorial inventory (docs/assets/family/armorial/manifest.json)
and writes docs/exports/manifest.json, a IIIF Presentation 3.0 manifest with one
canvas per scan, plus a 240-pixel navigation thumbnail per scan in
docs/exports/thumbs/. Every canvas paints the archive's own unmodified JPEG.

Before anything is written, each JPEG is checked against its inventory record:
SHA-256, byte count and pixel dimensions. If any of them differs the script stops
and writes nothing, so the viewer cannot show a plate its inventory does not
describe. The inventory is the source; this manifest is derived from it and is
rebuilt, never edited by hand.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ARMORIAL = DOCS / "assets" / "family" / "armorial"
INVENTORY = ARMORIAL / "manifest.json"
OUT = DOCS / "exports"
THUMBS = OUT / "thumbs"
THUMB_HEIGHT = 240

SITE = "https://nicholaskouns-create.github.io/Kiliani/"
MANIFEST_ID = SITE + "exports/manifest.json"
DOSSIER = ("https://github.com/nicholaskouns-create/Kiliani/blob/main/"
           "family/sources/armorial-witnesses-2026-12-18.md")

# The same wording family.html uses for each rights statement.
RIGHTS_LABEL = {
    "https://creativecommons.org/licenses/by/4.0/": "CC BY 4.0",
    "https://creativecommons.org/publicdomain/mark/1.0/": "Public domain",
}


def en(text: str) -> dict:
    return {"en": [text]}


def pair(label: str, value: str) -> dict:
    return {"label": en(label), "value": en(value)}


def link(url: str, text: str) -> str:
    return f'<a href="{url}">{text}</a>'


def short(url: str) -> str:
    """Readable link text: host and path when short, otherwise the host alone."""
    u = urlparse(url)
    text = (u.netloc + u.path).rstrip("/")
    return text if len(text) <= 48 else u.netloc


def verify(scan: dict) -> list[str]:
    """Return every way the file on disk differs from its inventory record."""
    path = ARMORIAL / scan["file"]
    if not path.is_file():
        return [f"{scan['file']}: missing"]
    data = path.read_bytes()
    problems = []
    if hashlib.sha256(data).hexdigest() != scan["sha256"]:
        problems.append(f"{scan['file']}: SHA-256 differs from the inventory")
    if len(data) != scan["bytes"]:
        problems.append(f"{scan['file']}: {len(data)} bytes, inventory says {scan['bytes']}")
    with Image.open(path) as im:
        if im.size != (scan["width"], scan["height"]):
            problems.append(f"{scan['file']}: {im.size[0]}×{im.size[1]} px, inventory says "
                            f"{scan['width']}×{scan['height']}")
    return problems


def thumbnail(scan: dict) -> dict:
    """Write a navigation thumbnail; the original is only read, never rewritten."""
    THUMBS.mkdir(parents=True, exist_ok=True)
    target = THUMBS / scan["file"]
    with Image.open(ARMORIAL / scan["file"]) as im:
        width = round(im.width * THUMB_HEIGHT / im.height)
        im.convert("RGB").resize((width, THUMB_HEIGHT), Image.LANCZOS).save(
            target, "JPEG", quality=85)
    return {"id": SITE + "exports/thumbs/" + scan["file"], "type": "Image",
            "format": "image/jpeg", "width": width, "height": THUMB_HEIGHT}


def canvas(scan: dict, label: str) -> dict:
    slug = f"{scan['event'].lower()}-{Path(scan['file']).stem}"
    cid = f"{MANIFEST_ID}/canvas/{slug}"
    institution = scan["holding"].split(" · ")[0]
    image = SITE + "assets/family/armorial/" + scan["file"]

    metadata = [
        pair("Event", scan["event"]),
        pair("Date", scan["date"]),
        pair("Creator", scan["creator"]),
        pair("Holding", scan["holding"]),
        pair("Note", scan["detail"]),
        pair("Rights", link(scan["rights"],
                            f"{RIGHTS_LABEL.get(scan['rights'], scan['rights'])} · {institution}")),
        pair("Catalogue", link(scan["source"], short(scan["source"]))),
    ]
    if scan.get("manifest"):
        metadata.append(pair("IIIF manifest at the library",
                             link(scan["manifest"], short(scan["manifest"]))))
    metadata += [
        pair("Source image", link(scan["source_image"], "Original-resolution IIIF JPEG")),
        pair("Archive copy", link(image, scan["file"]) +
             f" · {scan['width']:,} × {scan['height']:,} px · {scan['bytes']:,} bytes"),
        pair("SHA-256", scan["sha256"]),
        pair("Status", scan["status"]),
    ]

    return {
        "id": cid,
        "type": "Canvas",
        "label": en(label),
        "width": scan["width"],
        "height": scan["height"],
        "thumbnail": [thumbnail(scan)],
        "metadata": metadata,
        "summary": en(scan["detail"]),
        "rights": scan["rights"],
        "requiredStatement": pair("Attribution", scan["holding"]),
        "items": [{
            "id": f"{cid}/page",
            "type": "AnnotationPage",
            "items": [{
                "id": f"{cid}/page/image",
                "type": "Annotation",
                "motivation": "painting",
                "body": {"id": image, "type": "Image", "format": "image/jpeg",
                         "width": scan["width"], "height": scan["height"]},
                "target": cid,
            }],
        }],
    }


def main() -> int:
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    scans = inventory["scans"]

    problems = [p for s in scans for p in verify(s)]
    if problems:
        print("Not written: the images on disk differ from the inventory.")
        for p in problems:
            print("  -", p)
        return 1

    # An event recorded by more than one impression gets the object number in
    # its label, so the impressions stay distinguishable without becoming events.
    repeated = {e for e in (s["event"] for s in scans)
                if sum(t["event"] == e for t in scans) > 1}
    canvases = []
    for s in scans:
        label = f"{s['event']} · {s['title']}"
        if s["event"] in repeated:
            label += " · " + s["holding"].split(" · ")[-1]
        canvases.append(canvas(s, label))

    # Attribution is assembled from the scans themselves, institution by institution,
    # in the order the inventory first names them.
    credits: dict[str, str] = {}
    for s in scans:
        credits.setdefault(s["holding"].split(" · ")[0],
                           RIGHTS_LABEL.get(s["rights"], s["rights"]))
    in_sentence = lambda t: t if t.split()[0].isupper() else t[0].lower() + t[1:]
    attribution = "; ".join(f"{who}, {in_sentence(terms)}" for who, terms in credits.items())
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    count = words[len(scans)].capitalize() if len(scans) < len(words) else str(len(scans))

    manifest = {
        "@context": "http://iiif.io/api/presentation/3/context.json",
        "id": MANIFEST_ID,
        "type": "Manifest",
        "label": en("Kiliani · Augsburg Plates"),
        "summary": en(f"{count} original-resolution IIIF JPEGs downloaded from the "
                      "institutions, unmodified and individually checksummed."),
        "metadata": [
            pair("Collection", "Iron and Gold · Armorial witnesses through time"),
            pair("Scope", inventory["scope"]),
            pair("Inventory", link(SITE + "assets/family/armorial/manifest.json",
                                   "Image inventory and SHA-256 hashes")
                 + f" · {inventory['date']}"),
            pair("Dossier", link(DOSSIER, "Annotated source dossier")),
            pair("Gallery", link(SITE + "family.html#armorial-witnesses",
                                 "Armorial witnesses through time")),
            pair("Thumbnails", f"{THUMB_HEIGHT}-pixel navigation derivatives made for this "
                               "viewer. Each plate opens on the unmodified original, checked "
                               "against its inventory SHA-256 when this manifest was built."),
        ],
        "requiredStatement": pair(
            "Attribution",
            f"Images: {attribution}. "
            "Catalogue: Killion–Kouns family archive, Nicholas Shane Kouns."),
        "homepage": [{"id": SITE + "plates-viewer.html", "type": "Text",
                      "label": en("Kiliani · Augsburg Plates"), "format": "text/html"}],
        "behavior": ["individuals"],
        "thumbnail": canvases[0]["thumbnail"],
        "items": canvases,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT / 'manifest.json'}: {len(canvases)} canvases, every image matches its inventory record")
    for c in canvases:
        print("  ", c["label"]["en"][0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
