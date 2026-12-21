from pathlib import Path
import json,hashlib,datetime
b=Path('bibliotheca-pilot'); now=datetime.datetime.now(datetime.timezone.utc).isoformat()
d=json.loads((b/'drive-receipts.json').read_text()); receipt={x['manifest']:x for x in d['manifest_receipts']}
info={
 'Vat.lat.8565':('Biblioteca Apostolica Vaticana','Vat.lat.8565','Latin manuscript; Kiliani witness','private study only'),
 'Pal.lat.439':('Biblioteca Apostolica Vaticana','Pal.lat.439','Palatine manuscript','private study only'),
 'Pal.lat.477':('Biblioteca Apostolica Vaticana','Pal.lat.477','Palatine manuscript','private study only'),
 'Pal.lat.863':('Biblioteca Apostolica Vaticana','Pal.lat.863','Palatine manuscript','private study only'),
 'e-codices-csg-0566':('Stiftsbibliothek St. Gallen / e-codices','Cod. Sang. 566','Lives of early Roman and early German saints','CC BY-NC 4.0; private study in pilot'),
 'BSB-bsb00033096':('Bayerische Staatsbibliothek','Clm 4585','Vitae et passiones sanctorum','Public Domain Mark 1.0'),
 'HAB-11021':('Herzog August Bibliothek','Porträt A 11019','Lucas Kilian, engraved by Raphael Custos','CC BY 4.0')}
a=[]
for p in sorted((b/'manifests').glob('*.json')):
 x=json.loads(p.read_bytes());name=p.stem; inst,shelf,title,rights=info[name]
 count=sum(len(s.get('canvases',[])) for s in x.get('sequences',[])) or len(x.get('items',[]))
 sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==receipt[name]['sha256'] and p.stat().st_size==receipt[name]['size']
 a.append(dict(identifier=name,institution=inst,shelfmark=shelf,title=title,manifest_url=x.get('@id',x.get('id')),canvas_count=count,manifest_bytes=p.stat().st_size,manifest_sha256=sha,rights=x.get('license',x.get('rights')),rights_note=rights,acquired=True,drive_readback_verified=True))
images=[]
for p in sorted(b.glob('*-receipts.json')):
 if p.name=='drive-receipts.json':continue
 images.extend(json.loads(p.read_text()))
public=dict(schema='bibliotheca.kiliani.catalogue.v1',date=now,records=a,counts=dict(manifests=len(a),canvases=sum(x['canvas_count'] for x in a),downloaded_jpegs=sum(x['status']=='downloaded' for x in images)),notes=['Canvas counts are metadata references, not local image downloads.','Drive packages verified; the public-reusable package is not yet publicly shared.','Vatican study images are private and excluded from public copies.','No Drive private IDs or links exposed.'],pending=['Continue BSB Clm 4585 coverage and exact folio alignment for ff.115r–119v','Acquire other rights-verified German collections via official package or permitted APIs','Resolve St. Gallen TEI 503 on next independent route','Heidelberg item page unavailable (access denied); do not bypass access control','Verify Drive capacity before substantial bulk growth; pilot below 1 GB'])
(b/'bibliotheca-catalogue.json').write_text(json.dumps(public,ensure_ascii=False,indent=2)+'\n')
private=dict(schema='bibliotheca.kiliani.acquisition.v1',date=now,**d,catalogue=public,images=images,uploaded_payload_bytes=sum(x['size'] for x in d['manifest_receipts']+d['package_receipts']),storage_quota_verified=False)
(b/'acquisition-checkpoint.json').write_text(json.dumps(private,ensure_ascii=False,indent=2)+'\n')
print('catalogue',public['counts'],'payload bytes',private['uploaded_payload_bytes'],'checkpoint bytes',(b/'acquisition-checkpoint.json').stat().st_size)
