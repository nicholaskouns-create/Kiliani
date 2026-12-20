#!/usr/bin/env python3
"""Independent UTF-8 corpus collation. No dependencies. No source mutation."""
import argparse, hashlib, itertools, json, re, unicodedata
from pathlib import Path
from difflib import SequenceMatcher
import xml.etree.ElementTree as ET
def tokens(raw):
    s=raw.decode("utf-8", errors="strict")
    offsets=[0]
    for c in s: offsets.append(offsets[-1]+len(c.encode("utf-8")))
    return [{"text":m.group(),"norm":unicodedata.normalize("NFC",m.group()).casefold(),"start":offsets[m.start()],"end":offsets[m.end()]} for m in re.finditer(r"[^\W\d_]+",s,re.UNICODE)]
def analyze(manifest,root):
    docs={}
    for d in manifest["corpora"]:
        if not d.get("path"): continue
        raw=(root/d["path"]).read_bytes()
        docs[d["id"]]={**d,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"tokens":tokens(raw)}
    pairs=[]
    for (a,x),(b,y) in itertools.combinations(docs.items(),2):
        u,v=x["tokens"],y["tokens"]
        sm=SequenceMatcher(None,[t["norm"] for t in u],[t["norm"] for t in v],autojunk=False)
        pairs.append({"a":a,"b":b,"alignment":[{"operation":tag,"a":[i,j],"b":[k,l],"classification":"exact-normalized" if tag=="equal" else "requires-philological-review"} for tag,i,j,k,l in sm.get_opcodes()],"shared_sequences":[{"a":i,"b":j,"length":n} for i,j,n in sm.get_matching_blocks() if n>=2]})
    return {"corpora":docs,"pairs":pairs,"missing":[d for d in manifest["corpora"] if not d.get("path")],"complete":all(d.get("status")=="complete" and d.get("path") for d in manifest["corpora"])}
def main():
    p=argparse.ArgumentParser();p.add_argument("manifest",type=Path);p.add_argument("--output",type=Path);p.add_argument("--tei",type=Path);a=p.parse_args()
    result=analyze(json.loads(a.manifest.read_text(encoding="utf-8")),a.manifest.parent)
    out=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.output:a.output.write_text(out,encoding="utf-8")
    else:print(out,end="")
    if a.tei:
        ns="http://www.tei-c.org/ns/1.0";ET.register_namespace("",ns)
        def el(parent,tag,**attrs):return ET.SubElement(parent,"{"+ns+"}"+tag,attrs)
        root=ET.Element("{"+ns+"}TEI");head=el(root,"teiHeader");fd=el(head,"fileDesc");ts=el(fd,"titleStmt");el(ts,"title").text="Kiliani corpus alignment";ps=el(fd,"publicationStmt");el(ps,"p").text="Research export";sd=el(fd,"sourceDesc");el(sd,"p").text="See corpus manifest for edition and locus."
        body=el(el(root,"text"),"body")
        for key,d in result["corpora"].items():
            div=el(body,"div",type="corpus",n=key);el(div,"head").text=d["source"];p=el(div,"p")
            for i,t in enumerate(d["tokens"]):
                w=el(p,"w",n=str(i),**{"{http://www.w3.org/XML/1998/namespace}id":key+"-"+str(i)});w.text=t["text"];w.tail=" "
        stand=el(root,"standOff")
        for pair in result["pairs"]:
            grp=el(stand,"linkGrp",type="lexical-alignment")
            for m in pair["shared_sequences"]:
                for n in range(m["length"]):el(grp,"link",target="#%s-%s #%s-%s"%(pair["a"],m["a"]+n,pair["b"],m["b"]+n))
        ET.ElementTree(root).write(a.tei,encoding="utf-8",xml_declaration=True)
if __name__=="__main__":main()
