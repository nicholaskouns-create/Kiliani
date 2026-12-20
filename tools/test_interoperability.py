#!/usr/bin/env python3
"""Opt-in public HTTP checks; no writes. Pillow enables raster dimension checks."""
import argparse,json
from urllib.request import urlopen,Request
from urllib.parse import urlsplit
from io import BytesIO
def run(url):
    errors=[]; seen=set(); warnings=[]
    def fetch(u):
        with urlopen(Request(u,headers={"Origin":"https://example.org","User-Agent":"Kiliani interoperability audit"}),timeout=20) as r:
            if r.headers.get("Access-Control-Allow-Origin") not in ("*","https://example.org"): warnings.append("CORS not confirmed: "+u)
            return r.read()
    def walk(obj):
        if not isinstance(obj,dict): return
        kind=obj.get("type"); u=obj.get("id")
        if kind=="Image" and u and u not in seen:
            seen.add(u)
            try:
                data=fetch(u)
                try:
                    from PIL import Image
                    with Image.open(BytesIO(data)) as im:
                        if "width" in obj and "height" in obj and im.size!=(obj["width"],obj["height"]): errors.append("Dimension mismatch: "+u)
                except ImportError: warnings.append("Pillow unavailable: dimensions unchecked")
                except OSError: warnings.append("Raster dimensions not readable: "+u)
            except Exception as e: errors.append(f"{u}: {e}")
        for key in ("items","annotations","body","first","next"):
            values=obj.get(key,[])
            if isinstance(values,dict): values=[values]
            if not isinstance(values,list): continue
            for child in values:
                if not isinstance(child,dict): continue
                if child.get("type")=="AnnotationPage" and "items" not in child:
                    ref=child.get("id")
                    if ref and ref not in seen:
                        seen.add(ref)
                        try:
                            page=json.loads(fetch(ref))
                            if page.get("type")!="AnnotationPage" or page.get("id")!=ref: errors.append("Invalid page: "+ref)
                            walk(page)
                        except Exception as e: errors.append(f"{ref}: {e}")
                else: walk(child)
    try: walk(json.loads(fetch(url)))
    except Exception as e: errors.append(str(e))
    return {"resources_checked":len(seen)+1,"errors":errors,"warnings":warnings}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("url");a=p.parse_args()
    result=run(a.url);print(json.dumps(result,indent=2));raise SystemExit(bool(result["errors"]))
