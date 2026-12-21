/* Bibliotheca Kiliani — independent, read-only public discovery instrument. */
(() => {
  "use strict";
  const root=document.getElementById("bibliotheca"); if(!root) return;
  const q=s=>root.querySelector(s), base=root.dataset.base||"./";
  // Keep public IIIF identifiers stable, but read Kiliani assets from this deployment.
  const site=new URL(base,location.href), canonical="https://nicholaskouns-create.github.io/Kiliani/";
  function url(u){
    if(typeof u!=="string"||!u.trim())return null;
    try{
      const x=new URL(u.startsWith(canonical)?u.slice(canonical.length):u,site);
      return x.protocol==="https:"||x.origin===location.origin?x.href:null;
    }catch{return null}
  }
  const local=u=>{const value=url(u);return !!value&&new URL(value).origin===location.origin};
  const reader=(r,n,path="bibliotheca.html")=>path+"?"+new URLSearchParams({bibliotheca:r.identifier,canvas:n});
  const create=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=String(text);if(cls)e.className=cls;return e};
  const link=(label,dest,external=true)=>{const e=create("a",label);const v=url(dest);if(v)e.href=v;if(external){e.target="_blank";e.rel="noopener noreferrer"}return e};
  const flatten=v=>typeof v==="string"?v:Array.isArray(v)?v.map(flatten).join(" "):v&&typeof v==="object"?v["@value"]||Object.values(v).map(flatten).join(" "):"";
  const loadJson=async u=>{const controller=new AbortController(),tm=setTimeout(()=>controller.abort(),15000);try{const r=await fetch(u,{signal:controller.signal,cache:"no-cache"});if(!r.ok)throw Error("HTTP "+r.status);return await r.json()}finally{clearTimeout(tm)}};
  const form=q("#bib-search"),institution=q("#bib-institution"),result=q("#bib-results"),status=q("#bib-status"),metrics=q("#bib-metrics"),downloads=q("#bib-packages");
  const loadStatus=q("#bib-view-status"), frame=q("#bib-image"), manifestCache=new Map();
  let data, selected, canvases=[], page=0, request=0, zoom=null, zoomLoad, jump;
  // Printed page labels (including inserts and gaps) need not match canvas numbers.
  function pageSelect(list,go){
    const label=create("label","Jump to "), select=create("select");
    label.className="bib-jump";
    list.forEach((c,i)=>select.append(new Option(c.label||"Canvas "+(i+1),i)));
    select.onchange=()=>go(select.selectedIndex);
    label.append(select);
    return label;
  }
  function safeImage(c){return c?.preview_url&&url(c.preview_url)||c?.image_url&&url(c.image_url)||null}
  function descriptor(c){
    let body=c.images?.[0]?.resource||c.items?.[0]?.items?.[0]?.body;
    if(Array.isArray(body))body=body[0]; if(!body)return null;
    const s=Array.isArray(body.service)?body.service[0]:body.service;
    const service=s?.["@id"]||s?.id; const image=body["@id"]||body.id;
    const clean=typeof service==="string"?service.replace(/\/$/,""):"";
    return {id:c["@id"]||c.id,label:flatten(c.label),summary:flatten(c.summary),
      credit:flatten(c.requiredStatement?.value||c.metadata?.find(entry=>flatten(entry.label)==="Credit")?.value),
      width:body.width||c.width,height:body.height||c.height,service_url:url(clean),image_url:url(image),preview_url:clean?url(clean+"/full/900,/0/default.jpg"):url(image)};
  }
  function loadManifest(r){
    if(!manifestCache.has(r.identifier)){
      const load=loadJson(url(r.manifest_url)).then(m=>{
        const list=(m.sequences?.flatMap(s=>s.canvases||[])||m.items||[]).map(descriptor).filter(Boolean);
        if(!list.length)throw Error("No canvases");
        return list;
      }).catch(e=>{manifestCache.delete(r.identifier);throw e});
      manifestCache.set(r.identifier,load);
    }
    return manifestCache.get(r.identifier);
  }
  function showImage(box,r,c){
    const img=create("img"), src=safeImage(c);
    if(!src){box.textContent="No image available for this canvas.";return}
    img.alt=r.shelfmark+" · "+(c.label||"Canvas");img.referrerPolicy="no-referrer";
    img.onerror=()=>{
      if(!box.contains(img))return;
      if(url(c.image_url)&&img.src!==url(c.image_url))img.src=url(c.image_url);
      else box.textContent="Image unavailable. Open the source or IIIF manifest.";
    };
    img.src=src;
    box.replaceChildren(img);
  }
  // Local originals can be inspected pixel for pixel without a tile server or CDN.
  function actualSize(box,c){
    const btn=create("button","Actual size","bib-size");
    btn.type="button";
    btn.onclick=()=>{
      const img=box.querySelector("img");
      if(!img)return;
      const full=box.classList.toggle("bib-full");
      btn.textContent=full?"Fit image":"Actual size";
      if(full){
        if(img.src!==url(c.image_url))img.src=url(c.image_url);
        img.draggable=false;
        box.tabIndex=0;box.focus({preventScroll:true});
        box.onpointerdown=e=>{
          if(e.pointerType!=="mouse"||e.button!==0)return;
          box.setPointerCapture(e.pointerId);
          box.onpointermove=e=>box.scrollBy(-e.movementX,-e.movementY);
        };
        box.onlostpointercapture=()=>{box.onpointermove=null};
      }else resetSize(box);
    };
    return btn;
  }
  function resetSize(box){
    box.classList.remove("bib-full");
    box.removeAttribute("tabindex");
    box.onpointerdown=box.onpointermove=box.onlostpointercapture=null;
  }
  function imageLinks(box,c){
    const wrap=create("div",undefined,"bib-original"), direct=url(c.image_url)||safeImage(c);
    if(direct)wrap.append(link("Open source image",direct));
    if(url(c.image_url)){
      if(c.width&&c.height)wrap.append(create("span",c.width+" × "+c.height+" px","bib-meta"));
      wrap.append(actualSize(box,c));
    }
    return wrap;
  }
  function clearImage(){
    if(zoom){zoom.destroy();zoom=null}
    q("#bib-zoom").textContent="Deep zoom";
    resetSize(frame);frame.replaceChildren();q("#bib-source-image").replaceChildren();
  }
  function drawPage(){
    const c=canvases[page]; if(!c)return;
    const r=selected,preview=c===r.preview;
    const n=preview?(r.initial_canvas||0)+1:page+1,total=preview?r.canvas_count:canvases.length;
    if(r.register_url){
      const dest=new URL(r.register_url,site);
      dest.searchParams.set("canvas",n);
      q("#bib-register").href=url(dest.href);
    }
    if(jump)jump.querySelector("select").selectedIndex=page;
    q("#bib-page-label").textContent=(preview?"Preview · ":"")+(c.label||"Canvas "+n)+" · "+n+" / "+total;
    q("#bib-page").value=String(n);q("#bib-page").max=String(total);
    q("#bib-prev").disabled=page===0;q("#bib-next").disabled=page>=canvases.length-1;
    clearImage();showImage(frame,r,c);
    const links=imageLinks(frame,c);
    links.append(link("Link to canvas",reader(r,n)+"#bib-viewer"),link("Mirador workspace",reader(r,n,"plates-viewer.html")));
    const compare=new URLSearchParams({a:r.identifier,ap:n});
    if(url(c.image_url)&&total>1){
      compare.set("b",r.identifier);compare.set("bp",n<total?n+1:n-1);
    }
    links.append(link("Compare", "bibliotheca.html?"+compare+"#bib-compare"));
    q("#bib-source-image").append(links);
    if(c.summary)q("#bib-source-image").append(create("p",c.summary));
    if(c.credit)q("#bib-source-image").append(create("p",c.credit,"bib-meta"));
    q("#bib-zoom").disabled=!(c.service_url||url(c.image_url));
  }
  async function openRecord(r,canvas){
    selected=r;const version=++request;
    q("#bib-viewer").hidden=false;q("#bib-view-title").textContent=r.shelfmark+" · "+r.title;
    q("#bib-view-rights").textContent=r.institution+" · "+r.rights_note+(r.local?" · Images served by Kiliani.":" · Images served by the holding institution.");
    const links=q("#bib-view-links");
    links.replaceChildren(link("Source",r.source_url||r.manifest_url),link("IIIF manifest",r.manifest_url));
    if(r.register_url){const gallery=link("Image register",r.register_url);gallery.id="bib-register";links.append(gallery)}
    if(r.inventory_url)links.append(link("Inventory and SHA-256",r.inventory_url));
    clearImage();jump?.remove();jump=null;canvases=[];page=0;
    for(const id of ["#bib-prev","#bib-next","#bib-zoom","#bib-page"])q(id).disabled=true;
    q("#bib-page-label").textContent="";
    loadStatus.textContent="Loading source manifest…";
    if(r.preview&&!r.local)showImage(frame,r,r.preview);
    q("#bib-viewer").scrollIntoView({block:"start"});
    try{
      const list=await loadManifest(r);
      if(version!==request)return;
      canvases=list;
      page=Number.isInteger(canvas)&&canvas>0&&canvas<=list.length?canvas-1:Math.min(r.initial_canvas||0,list.length-1);
      if(list.length>1){
        jump=pageSelect(list,i=>{page=i;drawPage()});
        q("#bib-page-label").before(jump);
      }
      q("#bib-page").disabled=false;
      loadStatus.textContent=list.length+" source canvases available. Only the selected image is requested.";
      drawPage();
    }catch{
      if(version!==request)return;
      loadStatus.textContent="Manifest unavailable. Open the source to continue.";
      if(r.preview){canvases=[r.preview];page=0;drawPage()}
    }
  }
  let limit=30; function render(){
    const tokens=form.value.toLowerCase().trim().split(/\s+/).filter(Boolean), inst=institution.value;
    const rows=data.records.filter(r=>(!inst||r.institution===inst)&&tokens.every(t=>[r.identifier,r.institution,r.shelfmark,r.title,r.language,r.century,r.rights_note,...(r.topics||[])].join(" ").toLowerCase().includes(t)));
    status.textContent=rows.length+" matching collection"+(rows.length===1?"":"s")+" · "+rows.reduce((s,x)=>s+(Number(x.canvas_count)||0),0).toLocaleString()+" indexed canvases";
    result.replaceChildren();
    for(const r of rows.slice(0,limit)){const item=create("article",undefined,"bib-record"),h=create("h3",r.shelfmark),meta=create("p",r.institution,"bib-meta"),t=create("p",r.title),detail=create("p",[r.century,r.language,r.canvas_count?r.canvas_count+" canvases":"IIIF catalogue record",r.rights_note].filter(Boolean).join(" · "),"bib-meta");
      const actions=create("div",undefined,"bib-actions");const open=create("button",r.register_url?"Open collection":"Open manuscript / artwork");open.type="button";open.onclick=()=>openRecord(r);actions.append(open,link("Source",r.source_url||r.manifest_url),link("Manifest JSON",r.manifest_url));
      if(r.register_url)actions.append(link("Image register",r.register_url));
      if(r.package_ids?.length){for(const pkg of data.packages?.filter(p=>r.package_ids.includes(p.id)&&p.access_verified===true)||[])actions.append(link(pkg.title,pkg.url));}
      item.append(h,meta,t,detail,actions);result.append(item)}
    if(rows.length>limit){const more=create("button","Show next 30");more.type="button";more.onclick=()=>{limit+=30;render()};result.append(more)}
    if(!rows.length)result.append(create("p","No collections match this search."));
  }
  function renderPackages(){downloads.replaceChildren();for(const p of data.packages||[]){if(p.access_verified!==true)continue;const article=create("article",undefined,"bib-package");article.append(create("h3",p.title),create("p",[p.image_count? p.image_count+" images":null,p.record_count? p.record_count.toLocaleString()+" records":null,(p.bytes/1e6).toFixed(2)+" MB",p.rights].filter(Boolean).join(" · "),"bib-meta"),link("Open / download public archive",p.url),create("details"));const d=article.lastChild;d.append(create("summary","SHA-256 and access"),create("code",p.sha256),create("p",p.access));downloads.append(article)}}
  async function start(){
    try{data=await loadJson(root.dataset.catalogue||"assets/bibliotheca-catalogue.json")}
    catch(e){if(root.dataset.fallback){try{data=await loadJson(root.dataset.fallback);status.textContent="Showing saved catalogue snapshot."}catch{status.textContent="Catalogue unavailable. Open the Kiliani archive to retry.";return}}else{status.textContent="Catalogue unavailable. Reload to retry.";return}}
    if(!Array.isArray(data.records)){status.textContent="Catalogue format unavailable.";return}
    if(window.KilianiDB)data=await KilianiDB.extend(data);
    metrics.textContent=data.records.length+" collections · "+data.records.reduce((s,r)=>s+(Number(r.canvas_count)||0),0).toLocaleString()+" indexed canvases · "+(data.counts?.downloaded_jpegs||0)+" institutional images acquired (public and private) · "+(data.counts?.local_family_images??data.counts?.local_family_jpegs??0)+" family images hosted here"+(data.failed?" · Some database files unavailable":"");
    [...new Set(data.records.map(r=>r.institution))].sort().forEach(v=>{let o=create("option",v);o.value=v;institution.append(o)});
    renderPackages();render();form.addEventListener("input",render);institution.addEventListener("change",render);
    const params=new URLSearchParams(location.search);const external=params.get("manifest");if(external&&/^https:\/\//i.test(external)){const u=url(external);if(u){await openRecord({identifier:u,manifest_url:u,source_url:u,shelfmark:"External document",title:"External document",institution:"External collection",initial_canvas:0},Number(params.get("canvas")));return data}} const requested=params.get("bibliotheca");if(requested){const r=data.records.find(x=>x.identifier===requested);if(r)openRecord(r,Number(new URLSearchParams(location.search).get("canvas")));else status.textContent="Record unavailable in this catalogue."}
    return data;
  }
  q("#bib-prev").onclick=()=>{if(page>0){page--;drawPage()}};q("#bib-next").onclick=()=>{if(page<canvases.length-1){page++;drawPage()}};
  q("#bib-page").onchange=e=>{let n=Number(e.target.value);if(Number.isInteger(n)&&n>0&&n<=canvases.length){page=n-1;drawPage()}else e.target.value=page+1};
  q("#bib-zoom").onclick=async()=>{const c=canvases[page],btn=q("#bib-zoom"),version=request, p=page;if(!(c?.service_url||local(c.image_url)))return;btn.disabled=true;
    if(zoom){drawPage();return}
    try{if(!window.OpenSeadragon){zoomLoad=zoomLoad||new Promise((ok,fail)=>{const s=document.createElement("script");s.src="assets/vendor/openseadragon-4.1.0/openseadragon.min.js";s.onload=ok;s.onerror=fail;document.head.append(s)});await zoomLoad}
      if(request!==version||p!==page)return;
      resetSize(frame);q("#bib-source-image .bib-size")?.remove();btn.textContent="Exit deep zoom";
      const host=create("div",undefined,"bib-osd");frame.replaceChildren(host);
      zoom=OpenSeadragon({element:host,tileSources:c.service_url?c.service_url.replace(/\/$/,"")+"/info.json":{type:"image",url:url(c.image_url)},prefixUrl:"assets/vendor/openseadragon-4.1.0/images/",showNavigator:true,showRotationControl:true});
      zoom.addHandler("open-failed",()=>{if(request!==version||p!==page)return;drawPage();loadStatus.textContent="Deep zoom unavailable; source preview restored."})}
    catch{zoomLoad=null;if(request!==version||p!==page)return;drawPage();loadStatus.textContent="Deep zoom library unavailable. "+(local(c.image_url)?"Use Actual size to inspect the original.":"The source preview remains.")}finally{if(request===version&&p===page)btn.disabled=false}};
  q("#bib-close").onclick=()=>{++request;clearImage();q("#bib-viewer").hidden=true;form.focus()};
  window.KilianiBibliotheca={catalogue:start(),reader,link,create,loadManifest,local,pageSelect,resetSize,showImage,imageLinks};
})();

