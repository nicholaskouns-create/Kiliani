from pathlib import Path
import urllib.request,json,hashlib,time,concurrent.futures,os
base=Path('bibliotheca-pilot'); m=base/'manifests'
groups=[]
def v2(name): return json.loads((m/(name+'.json')).read_bytes())['sequences'][0]['canvases']
def rec(name,canvas,folder,fn,url,rights,attribution):
 return dict(manifest=name,canvas_id=canvas.get('@id',canvas.get('id')),label=canvas.get('label'),folder=folder,file=fn,url=url,rights=rights,attribution=attribution)
v=v2('Vat.lat.8565')
vat=[]
for i in range(372,382):
 c=v[i];res=c['images'][0]['resource']; url=res['service']['@id']+'/full/'+str(res['width']//2)+',/0/default.jpg'
 vat.append(rec('Vat.lat.8565',c,'private-vatican',f'Vat.lat.8565-p{c["label"]}.jpg',url,'Personal use or study only; not for public redistribution','Images Copyright Biblioteca Apostolica Vaticana'))
groups.append(vat)
b=v2('BSB-bsb00033096')
# Initial manuscript pages, codicological transitions and closing illustration; no claim all contain Kilian.
bsb=[]
for i in [0,1,6,7,8,9,10,11,12,13,14,15,234,235,236,343,344,345]:
 c=b[i];res=c['images'][0]['resource'];bsb.append(rec('BSB-bsb00033096',c,'public-bsb',f'Clm4585-canvas-{i+1:04}.jpg',res['@id'],'https://creativecommons.org/publicdomain/mark/1.0/','München, Bayerische Staatsbibliothek, Clm 4585'))
groups.append(bsb)
h=json.loads((m/'HAB-11021.json').read_bytes());c=h['items'][0];r=c['items'][0]['items'][0]['body']
groups.append([rec('HAB-11021',c,'public-hab','HAB-Portraet-A11019-Lucas-Kilian.jpg',r['id'],h['rights'],'Herzog August Bibliothek Wolfenbüttel, Porträt A 11019; Raphael Custos')])
def work(group):
 out=[]
 for a in group:
  p=base/a['folder']/a['file'];p.parent.mkdir(exist_ok=True)
  try:
   req=urllib.request.Request(a['url'],headers={'User-Agent':'Bibliotheca Kiliani research (bounded digital study)'})
   with urllib.request.urlopen(req,timeout=25) as r:
    raw=r.read(25*1024*1024+1)
   if len(raw)>25*1024*1024 or not raw.startswith(b'\xff\xd8\xff'):raise ValueError('not JPEG or exceeds pilot limit')
   p.write_bytes(raw)
   a.update(status='downloaded',size=len(raw),sha256=hashlib.sha256(raw).hexdigest());print('OK',a['file'],len(raw),flush=True)
  except Exception as e: a.update(status='failed',error=str(e));print('FAIL',a['file'],repr(e),flush=True)
  out.append(a);time.sleep(1.5)
  (base/(group[0]['folder']+'-receipts.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2))
 return out
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:list(e.map(work,groups))
