#!/usr/bin/env python3
"""Read-only structural audit of local IIIF Presentation 3 resources."""
import json
from pathlib import Path
from urllib.parse import urlparse
ROOT = Path(__file__).resolve().parents[1] / "docs"
CONTEXT = "http://iiif.io/api/presentation/3/context.json"
def audit(root=ROOT):
    errors, manifests, canvases = [], 0, 0
    def need(ok, where, message):
        if not ok: errors.append(f"{where}: {message}")
    def walk(obj, where):
        nonlocal canvases
        if not isinstance(obj, dict): return
        kind = obj.get("type")
        if kind in ("Manifest", "Canvas", "AnnotationPage", "Annotation", "Image"):
            need(isinstance(obj.get("id"), str) and urlparse(obj["id"]).scheme in ("http","https","urn"), where, "invalid identifier")
        if kind in ("Manifest","Canvas"):
            label = obj.get("label")
            need(isinstance(label, dict) and bool(label) and all(isinstance(v,list) and v and all(isinstance(s,str) for s in v) for v in label.values()), where, "invalid language map")
        if kind == "Canvas":
            canvases += 1
            for k in ("width","height"):
                need(type(obj.get(k)) is int and obj[k]>0, where, "invalid "+k)
        expected = {"Manifest":"Canvas","Canvas":"AnnotationPage","AnnotationPage":"Annotation"}.get(kind)
        if expected:
            items = obj.get("items")
            need(isinstance(items,list), where, "missing items")
            if isinstance(items,list):
                for i, child in enumerate(items):
                    need(isinstance(child,dict) and child.get("type")==expected, where, "expected "+expected)
                    walk(child,f"{where}/items/{i}")
        if kind=="Annotation":
            need("body" in obj and "target" in obj, where, "missing body or target")
            body=obj.get("body")
            if isinstance(body,dict) and body.get("type")=="Image": walk(body,where+"/body")
        for i,p in enumerate(obj.get("annotations",[])):
            need(isinstance(p,dict) and p.get("type")=="AnnotationPage" and bool(p.get("id")),where,"invalid annotation page reference")
            if isinstance(p,dict) and "items" in p: walk(p,f"{where}/annotations/{i}")
    for path in sorted(root.rglob("*.json")):
        try: obj=json.loads(path.read_text())
        except (ValueError,UnicodeError) as e:
            errors.append(f"{path}: {e}"); continue
        if not isinstance(obj,dict) or obj.get("type")!="Manifest": continue
        manifests+=1
        ctx=obj.get("@context",[])
        need(CONTEXT in ([ctx] if isinstance(ctx,str) else ctx),path,"missing Presentation 3 context")
        walk(obj,str(path.relative_to(root)))
    return {"manifests":manifests,"canvases":canvases,"errors":errors}
if __name__=="__main__":
    result=audit()
    print(json.dumps(result,indent=2))
    raise SystemExit(bool(result["errors"]) or not result["manifests"])
