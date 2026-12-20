#!/usr/bin/env python3
"""Reproduce W3C exports; optionally generate IIIF pages using explicit canvas mapping."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE="https://nicholaskouns-create.github.io/Kiliani/data/"
WA="http://www.w3.org/ns/anno.jsonld"
IIIF="http://iiif.io/api/presentation/3/context.json"
def generate(regions, mapping):
    cid=BASE+"regions_web_annotations.json"
    pid=BASE+"regions_web_annotations_page.json"
    items=[]; groups={}; seen=set()
    for r in regions:
        key=r["id"]; x,y,X,Y=(r[k] for k in ("ulx","uly","lrx","lry"))
        if key in seen or not all(type(v) is int for v in (x,y,X,Y)) or min(x,y)<0 or X<=x or Y<=y: raise ValueError(key)
        seen.add(key)
        a={"id":pid+"#"+key,"type":"Annotation","motivation":"commenting","body":{"type":"TextualBody","value":"TEI zone "+key,"format":"text/plain"},"target":{"type":"SpecificResource","source":r["graphic_url"],"selector":{"type":"FragmentSelector","conformsTo":"http://www.w3.org/TR/media-frags/","value":f"xywh=pixel:{x},{y},{X-x},{Y-y}"}}}
        items.append(a)
        if r["graphic_url"] in mapping:
            m=mapping[r["graphic_url"]]
            if X>m["width"] or Y>m["height"]: raise ValueError("Canvas bounds: "+key)
            if m.get("image_width")!=m["width"] or m.get("image_height")!=m["height"]: raise ValueError("Unverified coordinate equivalence: "+key)
            canvas=m["id"]
            groups.setdefault(canvas,[]).append(dict(a,target=canvas+f"#xywh={x},{y},{X-x},{Y-y}"))
    ref={"id":pid,"type":"AnnotationPage"}
    out={"regions_web_annotations.json":{"@context":WA,"id":cid,"type":"AnnotationCollection","label":"Kiliani TEI region alignments","total":len(items),"first":ref,"last":ref},"regions_web_annotations_page.json":{"@context":WA,"id":pid,"type":"AnnotationPage","partOf":{"id":cid,"type":"AnnotationCollection","total":len(items)},"startIndex":0,"items":items}}
    import hashlib
    for canvas,annotations in groups.items():
        name="canvas-annotations-"+hashlib.sha256(canvas.encode()).hexdigest()[:20]+".json"
        out[name]={"@context":IIIF,"id":BASE+name,"type":"AnnotationPage","items":annotations}
    return out
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--canvas-map",type=Path); p.add_argument("--write",action="store_true"); args=p.parse_args()
    src=json.loads((ROOT/"texts/passio-minor/collation/data/tei_regions_alignment_index.json").read_text())
    assert src["total_regions"]==len(src["regions"])
    out=generate(src["regions"],json.loads(args.canvas_map.read_text()) if args.canvas_map else {})
    for name,obj in out.items():
        path=ROOT/"docs/data"/name
        if args.write: path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n")
        else: print(name, "matches" if path.exists() and json.loads(path.read_text())==obj else "differs or absent")
