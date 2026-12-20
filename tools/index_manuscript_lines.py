"""Import spatial ALTO transcriptions, preserving source coordinates and text."""
import argparse, json, pathlib, re, unicodedata, xml.etree.ElementTree as ET
from acquire_witnesses import ROOT, write
def normalize(s):
    s=unicodedata.normalize("NFKD",s.casefold()).replace("j","i").replace("v","u")
    return " ".join(re.findall(r"[a-z]+",s))
def main():
    p=argparse.ArgumentParser(); p.add_argument("--input",type=pathlib.Path,default=ROOT/"research/witness-cache/transcriptions.json"); p.add_argument("--out",type=pathlib.Path,default=ROOT/"research/witness-cache/lines.json"); a=p.parse_args()
    records=json.loads(a.input.read_text()) if a.input.exists() else []
    lines=[]; errors=[]
    for r in records:
        try:
            if not all(r.get(k) for k in ("witness","canvas","alto","image")): raise ValueError("missing source metadata")
            path=a.input.parent/r["alto"]
            for i,line in enumerate(ET.parse(path).getroot().findall(".//{*}TextLine")):
                text=" ".join(x.get("CONTENT","") for x in line.findall(".//{*}String"))
                box=[int(float(line.attrib[k])) for k in ("HPOS","VPOS","WIDTH","HEIGHT")]
                if not text.strip() or min(box)<0 or min(box[2:])<=0: continue
                lines.append(dict(witness=r["witness"],canvas=r["canvas"],image=r["image"],line=line.get("ID",str(i)),text=text,normalized=normalize(text),xywh=box,source=r["alto"],status="transcription-candidate"))
        except Exception as e: errors.append({"record":r,"error":str(e)})
    write(a.out,{"lines":lines,"errors":errors}); print(f"{len(lines)} lines; {len(errors)} errors")
if __name__=="__main__": main()
