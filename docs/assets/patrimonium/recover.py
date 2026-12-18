"""Patrimonium source index and bounded concordance experiment.
FISCUS-derived output: CC BY-SA 4.0; cite DOI 10.6092/unibo/amsacta/8624.
Usage: python recover.py SOURCE.zip rights-transmission.json OUTPUT_DIRECTORY
"""
import csv, hashlib, json, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
src,trace,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
ns={'t':'http://www.tei-c.org/ns/1.0'}
def norm(el): return ' '.join(''.join(el.itertext()).split()) if el is not None else ''
rows=[]; authorities={}; errors=[]; refs=Counter()
with zipfile.ZipFile(src) as z:
    assert z.testzip() is None
    for member in sorted(z.namelist()):
        if not member.endswith('.xml'): continue
        try: root=ET.fromstring(z.read(member))
        except ET.ParseError as e: errors.append([member,str(e)]);continue
        if '/FISCUS_doc_' not in member:
            authorities[Path(member).name]=len(list(root.iter()));continue
        idno=root.find('.//t:publicationStmt/t:idno[@type="filename"]',ns)
        title=root.find('.//t:titleStmt/t:title',ns)
        date=root.find('.//t:origin/t:origDate',ns)
        r=Counter()
        for el in root.iter():
            tag=el.tag.rsplit('}',1)[-1]
            if tag in ('persName','placeName','orgName','rs','name','ref') and el.get('ref'):
                r[tag]+=1
        refs.update(r)
        rows.append({'id':norm(idno) or Path(member).stem,'title':norm(title),'date_attributes':json.dumps(date.attrib if date is not None else {},sort_keys=True),'displayed_date':norm(date.find('t:note[@type="displayed_date"]',ns)) if date is not None else '', 'reference_counts':json.dumps(dict(r),sort_keys=True),'source_member':member})
assert len({r["source_member"] for r in rows})==len(rows)
with (out/'fiscus-index.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
d=json.loads(trace.read_text()); c=d['concordance']; retained=[r for r in c if r.get('name_923')]
# Baseline candidate rule: earlier names predict candidates, never fabricate later spelling.
# Hold out each retained later observation; earlier row still proposes corresponding prior name.
recovered=sum(bool(r['name_889']) for r in retained)
assert len(c)==43 and len(retained)==41 and recovered==41
receipt={'schema':'patrimonium-import-v1','source':'https://doi.org/10.6092/unibo/amsacta/8624','source_archive':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'license':'CC BY-SA 4.0 (FISCUS-derived data)','fiscus':{'document_xml_parsed':len(rows),'unique_ids':len({r['id'] for r in rows}),'duplicate_ids':{k:v for k,v in Counter(r['id'] for r in rows).items() if v>1},'authority_xml_parsed':len(authorities),'authority_xml_element_counts':authorities,'parse_errors':errors,'reference_tag_counts':dict(refs),'date_attribute_present':sum(r['date_attributes']!='{}' for r in rows),'index_sha256':hashlib.sha256((out/'fiscus-index.csv').read_bytes()).hexdigest()},'concordance':{'earlier_candidates':len(c),'later_attestations':len(retained),'omitted_unresolved':[r['name_889'] for r in c if not r.get('name_923')],'coverage':len(retained)/len(c),'leave_one_out_earlier_candidate_inclusion':{'included':recovered,'trials':len(retained)},'interpretation':'Candidate retrieval using known historical concordance; not blind entity resolution, prediction of lost text, or proof of extinguishment.'}}
(out/'recovery-receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(receipt,ensure_ascii=False))
