#!/usr/bin/env python3
"""Build or check the family image registers and their Bibliotheca records (Pillow)."""

import argparse
import csv
import hashlib
import io
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FAMILY = DOCS / "assets/family"
BOOK = FAMILY / "reynolds-baker"
PLATES = ROOT / "family/plates"
CATALOGUE = DOCS / "assets/bibliotheca-catalogue.json"
SITE = "https://nicholaskouns-create.github.io/Kiliani/"
ARCHIVE = "Kouns–Killion Family Archive"
REGISTER = SITE + "assets/family/image-register.json"
OWN = "\u00a9 Nicholas Shane Kouns. All rights reserved."
FORMATS = {".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def local(path):
    return path.relative_to(DOCS).as_posix()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def en(text):
    return {"en": [text]}


def pair(label, value):
    return {"label": en(label), "value": en(value)}


def dimensions(path):
    if path.suffix == ".svg":
        root = ET.parse(path).getroot()
        return int(root.get("width")), int(root.get("height"))
    with Image.open(path) as image:
        image.load()
        require(image.getexif().get(274, 1) == 1, f"Check orientation of {path}")
        return image.size


def photographs(inv):
    pages = [item["page"] for item in inv["images"]]
    missing = [n for n in range(1, 130) if str(n) not in pages]
    expected = [str(n) for n in range(1, 130) if n not in missing]
    expected.insert(expected.index("33") + 1, "33A")
    require(pages == inv["available_pages"] == expected and missing == inv["absent_numbered_pages"],
            "Check page order, 33A and missing pages against the inventory")
    captions = read(ROOT / "family/reynolds-baker-pages.json")
    require(set(captions) == set(pages), "Every photograph needs a page description")
    sums = "".join(f"{x['sha256']}  {x['file']}\n" for x in inv["images"])
    require(sums == (BOOK / "SHA256SUMS.txt").read_text(), "Inventory differs from SHA256SUMS")
    for x in inv["images"]:
        yield BOOK / x["file"], "Page " + x["page"], captions[x["page"]], x


def plates():
    for name, title, note in read(PLATES / "catalogue.json"):
        path = FAMILY / name if name.endswith(".svg") else PLATES / name
        yield path, title, note, {"rights": "Capture of another author's web page, kept for reference. Rights remain with its author."
                                  if name == "kilian-webpage-fictional-bearers.png" else OWN}


def migration():
    for entry in read(DOCS / "assets/kiliani-findings.json")["entries"]:
        if entry["id"] not in ("K2-7A", "K2-7C"):
            continue
        for x in entry["facsimiles"]:
            x["source"] = entry["sources"][0]
            if entry["id"] == "K2-7A":
                x["credit"] = "Pennsylvania German Pioneers, facsimile volume, List 137 C"
                note = "Dragon, Philadelphia, 26 September 1749. The cross on p. 467 is a mark. Identification with Michael of Ittlingen remains open."
            else:
                x["credit"] = "Adelaide L. Fries, Records of the Moravians in North Carolina, vol. V"
                note = "Marriage of Samuel Fockel and the widow Anna Gertraut Kilian. The year and her earlier spouse are unconfirmed on this page."
            yield DOCS / "assets" / x["path"], x["label"], note, x


def armorial():
    for x in read(FAMILY / "armorial/manifest.json")["scans"]:
        x["credit"] = f"{x['creator']} · {x['date']} · {x['holding']}"
        yield FAMILY / "armorial" / x["file"], x["event"] + " · " + x["title"], x["detail"], x


def soma():
    base = FAMILY / "soma-1991"
    for x in read(base / "catalogue.json"):
        yield base / x["file"], x["label"], x["note"], x


def collections(inv):
    yield ("KRF-001", BOOK / "manifest.json", inv["title"], "reynolds-baker-facsimile",
           inv["credit"], "Family-supplied public reading facsimile. Reuse rights unspecified.",
           "English", "20th century (family typescript)",
           ["Reynolds", "Baker", "Hill", "Killion", "Kouns", "Kentucky", "family history",
            "genealogy", "reunions", "burials", "Anna Rose", "Paul Welch Watts", "Nicholasville"],
           f"Partial photographic facsimile. {len(inv['images'])} pages available including 33A. "
           + inv["note"], photographs(inv))
    yield ("KRF-002", FAMILY / "plates/manifest.json", "Family trees and surname research",
           "family-plates", ARCHIVE, "Family plates \u00a9 Nicholas Shane Kouns, all rights reserved. The web capture belongs to its author.",
           "English", "21st century", ["genealogy", "pedigree", "Kilian", "Reynolds", "Hill",
           "FamilySearch", "Linea Familiae"], "Current and historical charts and web captures. "
           "Earlier readings and disputed relationships are retained. See the family notes.", plates())
    yield ("KRF-003", FAMILY / "migration/manifest.json", "Migration and Moravian records",
           "kiliani-findings", "See individual editions", "Historical facsimiles. See individual records.",
           "English, German", "18th century records", ["genealogy", "Dragon", "Philadelphia",
           "Michael Killian", "Anna Gertraut Kilian", "Friedland", "North Carolina"],
           "Printed reproductions of the passenger oath and the Moravian diary entry.", migration())
    yield ("KRF-004", DOCS / "exports/manifest.json", "Kiliani · Augsburg Plates",
           "armorial-witnesses", "Herzog August Bibliothek and Rijksmuseum",
           "CC BY 4.0 or Public Domain Mark, as specified per image.", "German, Latin",
           "17th–18th centuries", ["genealogy", "armorial", "portraits", "Kilian", "Heckenauer",
           "Herzog August Bibliothek", "Rijksmuseum"], "Armorial witnesses through time.", armorial())


    yield ("KRF-005", FAMILY / "soma-1991/manifest.json",
           "Student DOctor, December 1991, and the International Health Program",
           "soma-1991", ARCHIVE, "See individual records.", "English", "20th century (1991)",
           ["Nicholas Kouns", "SOMA", "IFMSA", "SECOM", "international health", "medical education",
            "osteopathic medicine", "New Orleans", "Egypt", "Latvia", "Elmars Rancans", "exchange"],
           "The issue of Student DOctor that records Nicholas Shane Kouns's year as national "
           "co-director of the Student Osteopathic Medical Association's International Health "
           "Program, 1991\u201392, with his certificate from the "
           "IFMSA meeting at Alexandria in March 1992 and a photograph from that trip.", soma())

def canvas(manifest, row, thumb, note):
    key = Path(row["image"]).stem
    # Mirador strips fragments when comparing canvas IDs. Use a distinct path
    # per image so the information panel and the image always refer to the same page.
    cid = manifest.rsplit("/", 1)[0] + "/canvas/" + key + ".json"
    size = dict(width=row["width"], height=row["height"])
    body = dict(id=SITE + row["image"], type="Image", format=row["format"], **size)
    painting = dict(id=cid + "#painting", type="Annotation",
                    motivation="painting", body=body, target=cid)
    page = dict(id=cid + "#page", type="AnnotationPage", items=[painting])
    metadata = [pair("Capture note", note)] if note else []
    metadata.extend(pair(title, str(row[field])) for title, field in [
        ("Source file", "source_filename"), ("Credit", "credit"), ("Rights", "rights"),
        ("Bytes", "bytes"), ("SHA-256", "sha256")])
    return dict(id=cid, type="Canvas", label=en(row["label"]), **size, items=[page],
                summary=en(row["description"]), thumbnail=[thumb], metadata=metadata,
                homepage=[dict(id=row["reader"], type="Text", format="text/html",
                               label=en("Read in Bibliotheca"))])


def build(check):
    outputs = {}
    catalogue = read(CATALOGUE)
    records = catalogue["records"]
    inv = read(BOOK / "inventory.json")
    rows = []
    for key, path, title, anchor, credit, rights, lang, era, topics, summary, items in collections(inv):
        manifest = SITE + local(path)
        source = SITE + "family.html#" + anchor
        inventory = SITE + local(BOOK / "inventory.json") if key == "KRF-001" else REGISTER
        register = SITE + "genealogy.html?record=" + key
        # The Augsburg manifest is maintained separately by make_plates_manifest.py.
        imported = read(path) if key == "KRF-004" else None
        canvases = []
        for index, (original, label, description, info) in enumerate(items, 1):
            data = original.read_bytes()
            width, height = dimensions(original)
            stats = dict(bytes=len(data), width=width, height=height, sha256=digest(data))
            for field, value in stats.items():
                require(info.get(field, value) == value, f"{original}: incorrect {field}")
            if "git_blob_sha" in info:
                blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
                require(blob == info["git_blob_sha"], f"{original}: incorrect Git object")
            image = original
            if original.parent == PLATES:
                image = FAMILY / "plates" / original.name
                outputs[image] = data
            thumb = image
            if imported:
                thumb = DOCS / "exports/thumbs" / original.name
            elif original.suffix != ".svg":
                thumb = FAMILY / "thumbs" / f"{original.stem}-{stats['sha256'][:12]}.jpg"
                if not check and not thumb.exists():
                    thumb.parent.mkdir(exist_ok=True)
                    with Image.open(original) as im:
                        im.thumbnail((320, 360), Image.Resampling.LANCZOS)
                        im.convert("RGB").save(thumb, quality=85, optimize=True)
            tw, th = dimensions(thumb)
            preview = dict(id=SITE + local(thumb), type="Image", format=FORMATS[thumb.suffix],
                           width=tw, height=th)
            row = dict(record=key, collection=title, canvas=index, label=label,
                       description=description, image=local(image), thumbnail=local(thumb),
                       source_filename=info.get("source_filename", original.name),
                       format=FORMATS[image.suffix], **stats, credit=info.get("credit", credit),
                       rights=info.get("rights", rights), source=info.get("source", source),
                       reader=SITE + f"bibliotheca.html?bibliotheca={key}&canvas={index}",
                       manifest=manifest)
            if imported:
                item = imported["items"][index - 1]
                row["label"] = item["label"]["en"][0]
                body = item["items"][0]["items"][0]["body"]
                require(body["id"] == SITE + local(image) and item["thumbnail"] == [preview] and item["rights"] == row["rights"]
                        and row["label"].startswith(label) and item["summary"] == en(description)
                        and (item["width"], item["height"]) == (width, height),
                        f"Rebuild Augsburg manifest for {label}")
            else:
                item = canvas(manifest, row, preview, info.get("note"))
                outputs[DOCS / item["id"].removeprefix(SITE)] = encode({
                    "@context": "http://iiif.io/api/presentation/3/context.json", **item,
                    "partOf": [{"id": manifest, "type": "Manifest", "label": en(title)}]})
            row["canvas_id"] = item["id"]
            row["thumbnail_sha256"] = digest(thumb.read_bytes())
            row["legacy_canvas_id"] = (manifest + "#canvas-" + original.stem
                                       if key == "KRF-001" else "")
            rows.append(row)
            canvases.append(item)

        if imported:
            require(len(canvases) == len(imported["items"]), "Extra armorial canvases")
            payload = path.read_bytes()
        else:
            m = {"@context": "http://iiif.io/api/presentation/3/context.json",
                 "id": manifest, "type": "Manifest", "label": en(title), "summary": en(summary),
                 "metadata": [pair("Collection", ARCHIVE), pair("Rights", rights)],
                 "requiredStatement": pair("Attribution", credit), "behavior": ["individuals"],
                 "viewingDirection": "left-to-right",
                 "homepage": [dict(id=source, type="Text", label=en("Family history and source context"),
                                   format="text/html")],
                 "seeAlso": [dict(id=inventory, type="Dataset", label=en("Image integrity inventory"),
                                  format="application/json")],
                 "items": canvases}
            if key == "KRF-001":
                m["metadata"] += [pair("Compiler", "Paul Welch Watts"),
                                  pair("Collection", "Anna Rose Killion Kouns family collection"),
                                  pair("Extent", inv["source_extent"])]
            payload = outputs[path] = encode(m)

        first = canvases[0]
        record = next((r for r in records if r["identifier"] == key), None)
        if record is None:
            record = {}
            records.append(record)
        record.update(identifier=key, institution=ARCHIVE, shelfmark=key, title=title,
                      manifest_url=manifest, canvas_count=len(canvases), manifest_bytes=len(payload),
                      manifest_sha256=digest(payload), rights=None, rights_note=rights,
                      acquired=True, drive_readback_verified=False, language=lang, century=era,
                      source_url=source, topics=topics, initial_canvas=0,
                      preview=dict(id=first["id"], label=first["label"]["en"][0],
                                   image_url=first["items"][0]["items"][0]["body"]["id"],
                                   preview_url=first["thumbnail"][0]["id"], service_url=None),
                      package_ids=[], local=True, inventory_url=inventory, register_url=register)

    require(len({r["sha256"] for r in rows}) == len(rows), "Duplicate image")
    require(len({r["identifier"] for r in records}) == len(records), "Duplicate shelfmark")
    files = {local(p) for p in FAMILY.rglob("*") if p.suffix.lower() in FORMATS
             and p.parent != FAMILY / "thumbs" and not (p.parent == FAMILY and p.suffix == ".jpg")}
    files.update(local(FAMILY / "plates" / p.name) for p in PLATES.iterdir() if p.suffix in FORMATS)
    require(files == {r["image"] for r in rows}, "Unregistered family originals")
    require({p.stem for p in FAMILY.glob("*.jpg")} == {p.stem for p in PLATES.iterdir()
            if p.suffix in FORMATS}, "Check correspondence of legacy JPEGs and plates")
    catalogue["counts"].update(manifests=len(records), canvases=sum(r["canvas_count"] for r in records),
                               local_family_jpegs=len(inv["images"]), local_family_images=len(rows))
    outputs[CATALOGUE] = encode(catalogue)
    outputs[FAMILY / "image-register.json"] = encode(rows)
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    outputs[FAMILY / "image-register.csv"] = stream.getvalue().encode()
    for target, value in outputs.items():
        if check:
            require(target.read_bytes() == value, f"Stale {target}, run {Path(__file__).name}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(value)
    print(f"{len(rows)} unique family images, {len(records)} Bibliotheca collections")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify without writing")
    build(parser.parse_args().check)
