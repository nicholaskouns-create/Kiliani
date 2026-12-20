"""Bounded Kraken pilot on catalogue-selected canvases; coordinates refer to downloaded image."""
import argparse, json, pathlib, subprocess, urllib.request, hashlib
from acquire_witnesses import ROOT, write
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=pathlib.Path,default=ROOT/"research/witness-cache")
    p.add_argument("--model",type=pathlib.Path)
    a=p.parse_args()
    records=json.loads((ROOT/"docs/assets/bibliotheca-catalogue.json").read_text())["records"]
    inventory=json.loads((a.cache/"inventory.json").read_text())
    index=a.cache/"transcriptions.json"
    transcriptions=json.loads(index.read_text()) if index.exists() else []
    report=[]
    for w in inventory:
        if w["status"]!="manifest-acquired": continue
        r=next((r for r in records if r["shelfmark"]==w["shelfmark"]),None)
        if not r or not r.get("preview"): continue
        preview=r["preview"]; canvas=preview.get("id")
        if canvas not in {c["id"] for c in w["canvases"]}: continue
        if not a.model or not a.model.is_file():
            report.append({"witness":w["siglum"],"status":"recognition-model-required","canvas":canvas}); continue
        if r.get("rights") not in ("https://creativecommons.org/publicdomain/mark/1.0/","https://creativecommons.org/publicdomain/zero/1.0/"):
            report.append({"witness":w["siglum"],"status":"rights-not-enabled-for-public-output"}); continue
        try:
            url=preview.get("image_url") or preview["service_url"]+"/full/full/0/default.jpg"
            stem=w["siglum"]+"-pilot"; image=a.cache/(stem+".jpg"); alto=a.cache/(stem+".xml")
            if not image.exists():
                with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Kiliani research archive"}),timeout=90) as f: raw=f.read(40_000_001)
                if len(raw)>40_000_000: raise ValueError("image exceeds limit")
                image.write_bytes(raw)
            if not alto.exists():
                subprocess.run(["kraken","-i",str(image),str(alto),"-a","segment","ocr","-m",str(a.model)],check=True,timeout=600)
            entry={"witness":w["siglum"],"canvas":canvas,"image":url,"alto":alto.name,"image_sha256":hashlib.sha256(image.read_bytes()).hexdigest(),"model_sha256":hashlib.sha256(a.model.read_bytes()).hexdigest(),"scope":"catalogue pilot canvas; exact textual locus not established"}
            transcriptions=[x for x in transcriptions if (x["witness"],x["canvas"])!=(entry["witness"],entry["canvas"])]+[entry]
            report.append(dict(entry,status="recognized"))
        except Exception as e: report.append({"witness":w["siglum"],"status":"error","error":str(e)})
    write(index,transcriptions); write(a.cache/"recognition-report.json",report)
if __name__=="__main__": main()
