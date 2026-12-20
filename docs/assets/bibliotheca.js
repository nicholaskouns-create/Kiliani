/* Bibliotheca Kiliani — independent, read-only public discovery instrument. */
(() => {
  "use strict";
  const root=document.getElementById("bibliotheca"); if(!root) return;
  const q=s=>root.querySelector(s), base=root.dataset.base||"./";
  const url=u=>{if(typeof u!=="string"||!u.trim())return null;try{const x=new URL(u,location.href);return x.protocol==="https:"||x.origin===location.origin?x.href:null}catch{return null}};
  const create=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=String(text);if(cls)e.className=cls;return e};
  const link=(label,dest,external=true)=>{const e=create("a",label);const v=url(dest);if(v)e.href=v;if(external){e.target="_blank";e.rel="noopener noreferrer"}return e};
  const flatten=v=>typeof v==="string"?v:Array.isArray(v)?v.map(flatten).join(" "):v&&typeof v==="object"?v["@value"]||Object.values(v).map(flatten).join(" "):"";
  const loadJson=async u=>{const controller=new AbortController(),tm=setTimeout(()=>controller.abort(),15000);try{const r=await fetch(u,{signal:controller.signal,cache:"no-cache"});if(!r.ok)throw Error("HTTP "+r.status);return await r.json()}finally{clearTimeout(tm)}};
  const form=q("#bib-search"),institution=q("#bib-institution"),result=q("#bib-results"),status=q("#bib-status"),metrics=q("#bib-metrics"),downloads=q("#bib-packages");
  let data, selected, canvases=[], page=0, request=0, zoom=null, zoomLoad, manifestCache=new Map(), loadStatus;
  function safeImage(c){return c?.preview_url&&url(c.preview_url)||c?.image_url&&url(c.image_url)||null}
  function descriptor(c){
    let body=c.images?.[0]?.resource||c.items?.[0]?.items?.[0]?.body;
    if(Array.isArray(body))body=body[0]; if(!body)return null;
    const s=Array.isArray(body.service)?body.service[0]:body.service;
    const service=s?.["@id"]||s?.id; const image=body["@id"]||body.id;
    const clean=typeof service==="string"?service.replace(/\/$/,""):"";
    return {id:c["@id"]||c.id,label:flatten(c.label),service_url:url(clean),image_url:url(image),preview_url:clean?url(clean+"/full/900,/0/default.jpg"):url(image)};
  }
  function isLocalImage(c){try{return !!c?.image_url && new URL(c.image_url, location.href).origin===location.origin}catch{return false}}
  function drawPage(){
    const c=canvases[page]; if(!c)return;
    q("#bib-page-label").textContent=(c.label||"Canvas "+(page+1))+" · "+(page+1)+" / "+canvases.length;
    q("#bib-page").value=String(page+1);q("#bib-page").max=String(canvases.length);
    q("#bib-prev").disabled=page===0;q("#bib-next").disabled=page>=canvases.length-1;
    q("#bib-source-image").replaceChildren();
    const direct=url(c.image_url)||safeImage(c);if(direct)q("#bib-source-image").append(link("Open source image",direct));
    if(zoom){zoom.destroy();zoom=null}
    const frame=q("#bib-image");frame.replaceChildren();
    const src=safeImage(c);if(src){const img=create("img");img.alt=selected.shelfmark+" · "+(c.label||"canvas");img.src=src;img.loading="lazy";img.referrerPolicy="no-referrer";img.addEventListener("error",()=>{frame.replaceChildren(create("p","The source preview could not load. Open the holding institution or IIIF manifest above."))});frame.append(img)}
    q("#bib-zoom").disabled=!(c.service_url||isLocalImage(c));
  }
  function openRecord(r){
    selected=r;const version=++request;q("#bib-viewer").hidden=false;q("#bib-view-title").textContent=r.shelfmark+" · "+r.title;
    q("#bib-view-rights").textContent=r.institution+" · "+r.rights_note+(r.identifier==="KRF-001"?" · Original family photographs served by Kiliani.":" · Images served by the holding institution.");
    q("#bib-view-links").replaceChildren(link("Holding institution",r.source_url||r.manifest_url),link("IIIF manifest",r.manifest_url),link("Mirador workspace",new URL("plates-viewer.html?bibliotheca="+encodeURIComponent(r.identifier),new URL(base,location.href)).href));
    const preview=r.preview;canvases=preview?[preview]:[];page=0;
    if(canvases.length) drawPage();else q("#bib-image").replaceChildren(create("p","Loading manifest…"));
    loadStatus=q("#bib-view-status");loadStatus.textContent="Loading source manifest on demand…";q("#bib-viewer").scrollIntoView({block:"nearest",behavior:"smooth"});
    loadManifest(r).then(list=>{if(version!==request)return;canvases=list;page=Math.max(0,Math.min(Number(r.initial_canvas)||0,list.length-1));drawPage();loadStatus.textContent=list.length+" source canvases available. Only the selected image is requested."}).catch(()=>{if(version!==request)return;loadStatus.textContent="Live manifest unavailable in this browser. The verified pilot preview and original source links remain available.";if(!canvases.length)q("#bib-image").replaceChildren(create("p","Open the holding institution or manifest to continue."));});
  }
  async function loadManifest(r){
    if(manifestCache.has(r.identifier))return manifestCache.get(r.identifier);
    const m=await loadJson(r.manifest_url);const list=(m.sequences?.flatMap(s=>s.canvases||[])||m.items||[]).map(descriptor).filter(Boolean);
    if(!list.length)throw Error("No canvases");manifestCache.set(r.identifier,list);return list;
  }
  function render(){
    const tokens=form.value.toLowerCase().trim().split(/\s+/).filter(Boolean), inst=institution.value;
    const rows=data.records.filter(r=>(!inst||r.institution===inst)&&tokens.every(t=>[r.identifier,r.institution,r.shelfmark,r.title,r.language,r.century,r.rights_note,...(r.topics||[])].join(" ").toLowerCase().includes(t)));
    status.textContent=rows.length+" matching collection"+(rows.length===1?"":"s")+" · "+rows.reduce((s,x)=>s+(Number(x.canvas_count)||0),0).toLocaleString()+" indexed canvases";
    result.replaceChildren();
    for(const r of rows){const item=create("article",undefined,"bib-record"),h=create("h3",r.shelfmark),meta=create("p",r.institution,"bib-meta"),t=create("p",r.title),detail=create("p",[r.century,r.language,r.canvas_count+" canvases",r.rights_note].filter(Boolean).join(" · "),"bib-meta");
      const actions=create("div",undefined,"bib-actions");const open=create("button","Open manuscript / artwork");open.type="button";open.onclick=()=>openRecord(r);actions.append(open,link("Source",r.source_url||r.manifest_url),link("Manifest JSON",r.manifest_url));
      if(r.package_ids?.length){const pkg=data.packages?.find(p=>r.package_ids.includes(p.id)&&p.access_verified===true);if(pkg)actions.append(link("Public ZIP",pkg.url));}
      item.append(h,meta,t,detail,actions);result.append(item)}
    if(!rows.length)result.append(create("p","No collections match this search."));
  }
  function renderPackages(){downloads.replaceChildren();for(const p of data.packages||[]){if(p.access_verified!==true)continue;const article=create("article",undefined,"bib-package");article.append(create("h3",p.title),create("p",p.image_count+" images · "+(p.bytes/1e6).toFixed(2)+" MB · "+p.rights,"bib-meta"),link("Open / download public archive",p.url),create("details"));const d=article.lastChild;d.append(create("summary","SHA-256 and access"),create("code",p.sha256),create("p",p.access));downloads.append(article)}}
  async function start(){
    try{data=await loadJson(root.dataset.catalogue||"assets/bibliotheca-catalogue.json")}
    catch(e){if(root.dataset.fallback){try{data=await loadJson(root.dataset.fallback);status.textContent="Showing saved catalogue snapshot."}catch{status.textContent="Catalogue unavailable. Open the Kiliani archive to retry.";return}}else{status.textContent="Catalogue unavailable. Reload to retry.";return}}
    if(!Array.isArray(data.records)){status.textContent="Catalogue format unavailable.";return}
    metrics.textContent=data.records.length+" collections · "+data.records.reduce((s,r)=>s+(Number(r.canvas_count)||0),0).toLocaleString()+" indexed canvases · "+(data.counts?.downloaded_jpegs||0)+" acquired images (public and private)";
    [...new Set(data.records.map(r=>r.institution))].sort().forEach(v=>{let o=create("option",v);o.value=v;institution.append(o)});
    renderPackages();render();form.addEventListener("input",render);institution.addEventListener("change",render);
    const requested=new URLSearchParams(location.search).get("bibliotheca");if(requested){const r=data.records.find(x=>x.identifier===requested);if(r)openRecord(r)}
  }
  q("#bib-prev").onclick=()=>{if(page>0){page--;drawPage()}};q("#bib-next").onclick=()=>{if(page<canvases.length-1){page++;drawPage()}};
  q("#bib-page").onchange=e=>{let n=Number(e.target.value);if(Number.isInteger(n)&&n>0&&n<=canvases.length){page=n-1;drawPage()}else e.target.value=page+1};
  q("#bib-zoom").onclick=async()=>{const c=canvases[page],btn=q("#bib-zoom"),version=request, p=page;if(!(c?.service_url||isLocalImage(c)))return;btn.disabled=true;
    try{if(!window.OpenSeadragon){zoomLoad=zoomLoad||new Promise((ok,fail)=>{const s=document.createElement("script");s.src="https://cdnjs.cloudflare.com/ajax/libs/openseadragon/4.1.0/openseadragon.min.js";s.onload=ok;s.onerror=fail;document.head.append(s)});await zoomLoad}
      if(request!==version||p!==page)return;const frame=q("#bib-image");frame.replaceChildren();const host=create("div",undefined,"bib-osd");frame.append(host);zoom=OpenSeadragon({element:host,tileSources:c.service_url?c.service_url.replace(/\/$/,"")+"/info.json":{type:"image",url:c.image_url},prefixUrl:"https://cdnjs.cloudflare.com/ajax/libs/openseadragon/4.1.0/images/",showNavigator:true,showRotationControl:true});zoom.addHandler("open-failed",()=>{drawPage();loadStatus.textContent="Deep zoom unavailable; source preview restored."})}
    catch{drawPage();loadStatus.textContent="Deep zoom library unavailable; source preview remains."}finally{if(request===version&&p===page)btn.disabled=false}};
  q("#bib-close").onclick=()=>{++request;if(zoom){zoom.destroy();zoom=null}q("#bib-viewer").hidden=true;q("#bib-image").replaceChildren();form.focus()};
  start();
})();
