"""Cache institutional IIIF manifests and enumerate canvases; no guessed folios."""
import argparse, concurrent.futures, hashlib, json, pathlib, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text())
def write(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n")
def acquire(w, records, out):
    matches=[r for r in records if r.get("shelfmark")==w["shelfmark"] and r.get("manifest_url")]
    if len(matches)!=1: return dict(w,status="manifest-unresolved")
    r=matches[0]; url=r["manifest_url"]; p=out/(w["siglum"]+".json")
    try:
        if p.exists(): raw=p.read_bytes()
        else:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Kiliani research archive"}),timeout=30) as f: raw=f.read(20_000_001)
            if len(raw)>20_000_000: raise ValueError("manifest too large")
        m=json.loads(raw)
        canvases=m.get("items") or [c for s in m.get("sequences",[]) for c in s.get("canvases",[])]
        if not canvases: raise ValueError("no canvases")
        p.write_bytes(raw)
        return dict(w,status="manifest-acquired",manifest=url,sha256=hashlib.sha256(raw).hexdigest(),rights=r.get("rights"),canvases=[{"id":c.get("id",c.get("@id")),"label":c.get("label"),"width":c.get("width"),"height":c.get("height")} for c in canvases])
    except Exception as e: return dict(w,status="error",error=str(e),manifest=url)
def main():
    a=argparse.ArgumentParser(); a.add_argument("--out",type=pathlib.Path,default=ROOT/"research/witness-cache"); a.add_argument("--sources",type=pathlib.Path,default=ROOT/"docs/assets/bibliotheca-catalogue.json"); args=a.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    records=read(args.sources)["records"]; ws=read(ROOT/"docs/data/variant-witness-resolver.json")["witnesses"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: results=list(pool.map(lambda w:acquire(w,records,args.out),ws))
    write(args.out/"inventory.json",results)
    print(json.dumps([{k:v for k,v in r.items() if k!="canvases"} for r in results],ensure_ascii=False))
if __name__=="__main__": main()
