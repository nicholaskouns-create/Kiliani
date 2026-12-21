import urllib.request, pathlib, concurrent.futures,time,json,hashlib
p=pathlib.Path('bibliotheca-pilot/manifests')
groups=[
[(k,f'https://digi.vatlib.it/iiif/MSS_{k}/manifest.json') for k in ['Pal.lat.439','Pal.lat.477','Pal.lat.863']],
[('BSB-bsb00033096','https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00033096/manifest')],
[('e-codices-csg-0566','https://www.e-codices.unifr.ch/metadata/iiif/csg-0566/manifest.json')],
[('HAB-11021','https://portraits.hab.de/werk/11021/iiif/')]
]
def work(g):
 for name,url in g:
  try:
   r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Bibliotheca Kiliani research (manifest metadata acquisition)'}),timeout=30); raw=r.read()
   x=json.loads(raw)
   if not isinstance(x,dict) or not (x.get('sequences') or x.get('items')):raise ValueError('Not manifest')
   (p/(name+'.json')).write_bytes(raw)
   print(name,r.status,len(raw),x.get('label'),str({k:x[k] for k in ['license','rights','attribution','requiredStatement'] if k in x})[:1000],len(x.get('sequences',[{}])[0].get('canvases',x.get('items',[]))),flush=True)
  except Exception as e: print(name,'FAILED',repr(e),flush=True)
  time.sleep(1.5)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: list(e.map(work,groups))
