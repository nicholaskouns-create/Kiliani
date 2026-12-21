"""Lossless source references; TEI readings are observations, not historical truth."""
import xml.etree.ElementTree as ET
import hashlib
from pathlib import Path
def extract_tei(path):
    raw=Path(path).read_bytes()
    root=ET.fromstring(raw)
    ns={"t":"http://www.tei-c.org/ns/1.0"}
    out=[]
    for i,app in enumerate(root.findall(".//t:app",ns)):
        locus=app.get("{http://www.w3.org/XML/1998/namespace}id") or f"app[{i+1}]"
        for rdg in list(app.findall("t:lem",ns))+list(app.findall("t:rdg",ns)):
            out.append({"source":str(path),"sha256":hashlib.sha256(raw).hexdigest(),"locus":locus,"witnesses":rdg.get("wit","").split(),"reading":"".join(rdg.itertext()),"xml":ET.tostring(rdg,encoding="unicode")})
    return out
