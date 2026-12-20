"""Read-only ETNS incidence analysis. Run: python atlas-absentiae/analyze.py"""
import json, hashlib, itertools, unicodedata
from pathlib import Path
root=Path(__file__).resolve().parent.parent
paths=['texts/passio-minor/witness-concordance.json','texts/passio-minor/collation/data/variants.json']
raw=[(root/p).read_bytes() for p in paths]
w,v=map(json.loads,raw)
assert len({x['variant_id'] for x in v})==len(v)
targets=[x for x in w['witnesses'] if x.get('emmerich') and x['differences']]
sig=[unicodedata.normalize('NFKC',x['emmerich']['siglum']) for x in targets]
assert len(set(sig))==len(sig)
sets=[{i for i,x in enumerate(v) if s in x['witnesses']} for s in sig]
gram=[[len(a&b) for b in sets] for a in sets]
union=set().union(*sets)
assert all(gram[i][i]==len(s) for i,s in enumerate(sets))
assert gram==list(map(list,zip(*gram)))
optimal=[]
for k in range(1,len(sets)+1):
    choices=list(itertools.combinations(range(len(sets)),k))
    scores=[len(set().union(*(sets[i] for i in c))) for c in choices]
    optimal.append({'k':k,'coverage':max(scores),'choices':[[sig[i] for i in c] for c,s in zip(choices,scores) if s==max(scores)]})
print(json.dumps({'source_sha256':dict(zip(paths,[hashlib.sha256(x).hexdigest() for x in raw])),'variants':len(v),'sigla':sig,'gram':gram,'exposed':len(union),'optimal':optimal},indent=2))
