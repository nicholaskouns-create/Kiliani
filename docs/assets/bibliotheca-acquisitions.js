/* Search acquired public metadata without changing the source viewer or its manifest resolver. */
(() => {
  "use strict";
  const root=document.getElementById("bib-acquisitions");if(!root)return;
  const q=s=>root.querySelector(s),form=q("#acq-search"),filter=q("#acq-filter"),out=q("#acq-results"),status=q("#acq-status"),prev=q("#acq-prev"),next=q("#acq-next");
  const params=new URLSearchParams(location.search);form.value=params.get("q")||"";filter.value=params.get("archive")||"";
  let rows=[],page=0,failed=0;
  const files=["met-kilian.json",...Array.from({length:6},(_,i)=>"ecodices-"+String(i+1).padStart(3,"0")+".json")];
  function e(tag,txt){const el=document.createElement(tag);if(txt!==undefined)el.textContent=txt;return el}
  function sourceLink(dest,label){try{const u=new URL(dest);if(u.protocol!=="https:")return null;const a=e("a",label);a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";return a}catch{return null}}
  function viewerLink(r){const a=e("a",r.viewer_canvas?"Open acquired artwork":"Open IIIF in reader");const p=r.viewer_canvas?new URLSearchParams({bibliotheca:"MET-KILIAN-OPEN",canvas:r.viewer_canvas}):new URLSearchParams({manifest:r.manifest_url});a.href="bibliotheca.html?"+p+"#bib-viewer";return a}
  function render(){
    const terms=form.value.toLowerCase().trim().split(/\s+/).filter(Boolean), group=filter.value;
    const m=rows.filter(r=>(!group||group===r.dataset)&&terms.every(t=>[r.identifier,r.title,r.artist,r.date,r.language,r.institution,r.medium,r.description].join(" ").toLowerCase().includes(t)));
    const total=Math.max(1,Math.ceil(m.length/20));page=Math.min(page,total-1);
    status.textContent=m.length.toLocaleString()+" matching records / "+rows.length.toLocaleString()+" indexed · Page "+(page+1)+" of "+total+(failed?" · "+failed+" index shards unavailable":"");
    prev.disabled=page===0;next.disabled=page>=total-1;out.replaceChildren();
    for(const r of m.slice(page*20,page*20+20)){const a=e("article");a.className="bib-record";a.append(e("h3",r.title||r.identifier),e("p",[r.artist,r.date,r.institution,r.language,r.medium].filter(Boolean).join(" · ")));const d=e("p",r.dataset==="met"?(r.viewer_canvas?"CC0 image archived":"Catalogue name match; image not acquired"):"Institutional catalogue metadata");d.className="bib-meta";a.append(d);const links=e("div");links.className="bib-actions";const l=sourceLink(r.source_url,"Institutional record");if(l)links.append(l);if(r.viewer_canvas||r.manifest_url)links.append(viewerLink(r));a.append(links);out.append(a)}
    if(!m.length)out.append(e("p","No matching records."));
  }
  form.addEventListener("input",()=>{page=0;render()});filter.addEventListener("change",()=>{page=0;render()});prev.onclick=()=>{page--;render()};next.onclick=()=>{page++;render()};
  Promise.allSettled(files.map(async name=>{const r=await fetch("assets/acquisition/"+name);if(!r.ok)throw Error(r.status);const a=await r.json();if(!Array.isArray(a))throw Error("Invalid index");return a})).then(results=>{for(const r of results)if(r.status==="fulfilled")rows.push(...r.value);else failed++;render()});
})();