#!/usr/bin/env python3
"""Bounded, noncommercial research acquisition of identified public facsimiles.
No credentials, arbitrary URL input, whole-codex scraping, or Vatican downloads.
Keep failed requests distinct from deposited files; preserve original bytes.
"""
import hashlib, io, json, re, sys, urllib.request, urllib.parse
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'docs/assets/dynastic-memory'
ASSETS.mkdir(parents=True,exist_ok=True)
REGISTER=ROOT/'docs/assets/dynastic-memory.json'
USER_AGENT='Kiliani Research Archive/1.0 (noncommercial manuscript research; github.com/nicholaskouns-create/Kiliani)'
MAX=20*1024*1024
ALLOWED={'gallica.bnf.fr','upload.wikimedia.org'}
def get(url):
    if urllib.parse.urlparse(url).scheme!='https' or urllib.parse.urlparse(url).hostname not in ALLOWED:
        raise ValueError('URL outside acquisition allowlist')
    req=urllib.request.Request(url,headers={'User-Agent':USER_AGENT,'Accept':'*/*'})
    with urllib.request.urlopen(req,timeout=22) as response:
        if urllib.parse.urlparse(response.geturl()).hostname not in ALLOWED:
            raise ValueError('Redirect outside acquisition allowlist')
        raw=response.read(MAX+1)
        if len(raw)>MAX: raise ValueError('Resource exceeds 20 MiB')
        return raw
def norm(label):
    if isinstance(label,dict):
        label=label.get('@value') or next(iter(label.values()),'')
    if isinstance(label,list): label=label[0] if label else ''
    label=str(label).lower().strip()
    label=re.sub(r'^(fol(?:io)?\.?|f\.?)\s*','',label)
    label=re.sub(r'\s+','',label)
    label=label.replace('recto','r').replace('verso','v')
    return label
def canvases(ark):
    url='https://gallica.bnf.fr/iiif/ark:/12148/'+ark+'/manifest.json'
    j=json.loads(get(url))
    if 'sequences' in j: return j['sequences'][0]['canvases']
    return j.get('items',[])
def image_url(canvas):
    if 'images' in canvas:
        res=canvas['images'][0]['resource']
    else: res=canvas['items'][0]['items'][0]['body']
    service=res.get('service')
    if isinstance(service,list): service=service[0]
    if not service: raise ValueError('No IIIF image service')
    sid=service.get('@id') or service.get('id')
    if not sid: raise ValueError('Missing IIIF service id')
    sid=sid.replace('http://','https://',1)
    # IIIF v2 full/full and v3 full/max. No artificial upscaling.
    return sid.rstrip('/')+'/full/full/0/default.jpg'
def deposit(item, name, url, rights, folio=None, canvas=None):
    raw=get(url)
    with Image.open(io.BytesIO(raw)) as im:
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        w,h=im.size
        if im.format!='JPEG' or min(w,h)<800: raise ValueError('Unexpected format or low-resolution response')
    sha=hashlib.sha256(raw).hexdigest()
    target=ASSETS/name
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()!=sha:
        raise ValueError('Existing image differs; no overwrite')
    if not target.exists(): target.write_bytes(raw)
    return {'artefact_id':item,'folio':folio,'canvas':canvas,'source_url':url,'rights':rights,
            'local_file':target.relative_to(ROOT/'docs').as_posix(),'sha256':sha,'bytes':len(raw),
            'width':w,'height':h,'status':'deposited'}
def main():
    register=json.loads(REGISTER.read_text())
    previous=register.get('scan_deposits',[])
    deposits={r['local_file']:r for r in previous}
    errors=[]
    jobs=[('DM01','btv1b10511002k','fredegar',['28v','83r','83v']),
          ('DM02','btv1b6000718s','godescalc',['121v','122r','122v','123r','123v','124r']),
          ('DM07','btv1b10550778q','arnulf',['78v'])]
    rights='Source gallica.bnf.fr / Bibliothèque nationale de France; noncommercial reuse; https://gallica.bnf.fr/accueil/fr/html/conditions-dutilisation-de-gallica'
    try:
        r=deposit('DM12','kilianplan-augsburg.jpg','https://upload.wikimedia.org/wikipedia/commons/2/28/Kilianplan_Augsburg.jpg','Public Domain Mark 1.0; https://commons.wikimedia.org/wiki/File:Kilianplan_Augsburg.jpg')
        deposits[r['local_file']]=r
    except Exception as e: errors.append({'artefact_id':'DM12','error':str(e)})
    for ident,ark,prefix,folios in jobs:
        try: cs=canvases(ark)
        except Exception as e:
            errors.append({'artefact_id':ident,'error':str(e)});continue
        for folio in folios:
            try:
                matches=[c for c in cs if norm(c.get('label',''))==folio]
                if len(matches)!=1: raise ValueError('Expected one exact canvas label; found '+str(len(matches)))
                c=matches[0]
                r=deposit(ident,prefix+'-'+folio+'.jpg',image_url(c),rights,folio,c.get('@id') or c.get('id'))
                deposits[r['local_file']]=r
            except Exception as e: errors.append({'artefact_id':ident,'folio':folio,'error':str(e)})
    records=sorted(deposits.values(),key=lambda r:r['local_file'])
    register['scan_deposits']=records
    register['acquisition']={'new_binary_scans':len(records),'errors':errors,'scope':'Selected exact folios and the public-domain Kilianplan; no Vatican or other rights-restricted originals.'}
    for item in register['artefacts']:
        rs=[r for r in records if r['artefact_id']==item['id']]
        if rs:
            item['status']=str(len(rs))+' verified local image(s); see scan_deposits for folio, dimensions, source and SHA-256.'
            item['local_file']=rs[0]['local_file'];item['sha256']=rs[0]['sha256']
    REGISTER.write_text(json.dumps(register,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'deposited':len(records),'errors':errors},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
