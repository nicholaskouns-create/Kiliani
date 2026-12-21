/* Read the same IIIF canvases and originals as the main Bibliotheca reader. */
(()=>{
  "use strict";
  const root=document.getElementById("bib-compare");if(!root)return;
  const {catalogue,reader,link,create,loadManifest,pageSelect,resetSize,showImage,imageLinks}=window.KilianiBibliotheca;
  const params=new URLSearchParams(location.search);
  const panes=[...root.querySelectorAll("[data-side]")];
  const exportButton=root.querySelector("[data-export]");
  exportButton.disabled=true;
  function setup(pane,records,index){
    const side=pane.dataset.side, q=s=>pane.querySelector(s);
    const sel=q("select"),num=q("input"),out=q(".compare-image"),meta=q(".compare-meta"),notes=q("textarea");
    const prev=q("[data-prev]"),next=q("[data-next]");
    let seq=0,key,jump;
    for(const r of records)sel.append(new Option(r.shelfmark+" · "+r.institution,r.identifier));
    sel.value=params.get(side)||records[index%records.length].identifier;
    if(!sel.value){sel.selectedIndex=0;out.textContent="Requested collection unavailable.";return}
    notes.oninput=()=>{try{if(key)localStorage.setItem(key,notes.value)}catch{}};
    async function render(number,update=false){
      const token=++seq,r=records.find(x=>x.identifier===sel.value);
      prev.disabled=next.disabled=num.disabled=notes.disabled=exportButton.disabled=true;
      const initial=(r.initial_canvas||0)+1;
      num.value=Math.max(1,Math.trunc(number)||initial);
      key=null;notes.value="";jump?.remove();jump=null;
      resetSize(out);out.textContent="Loading source manifest…";
      meta.replaceChildren(create("p",r.institution+" · "+r.shelfmark+" · "+r.rights_note),
        link("Source",r.source_url),document.createTextNode(" · "),link("IIIF manifest",r.manifest_url));
      try{
        const list=await loadManifest(r).catch(e=>{
          if(!r.preview||Number(num.value)!==initial)throw e;
          return null;
        });
        if(token!==seq)return;
        const total=list?.length||r.canvas_count,n=Math.min(total,Number(num.value)),c=list?list[n-1]:r.preview;
        num.max=total;num.value=n;
        if(list?.length>1){
          jump=pageSelect(list,i=>render(i+1,true));
          jump.querySelector("select").selectedIndex=n-1;
          q(".bib-controls").append(jump);
        }
        showImage(out,r,c);
        meta.append(create("p",(list?"Canvas ":"Preview only · Canvas ")+n+" / "+total+" · "+c.label),
          link("Open canvas in Bibliotheca",reader(r,n)+"#bib-viewer"));
        if(c.id&&(!r.local||c.id.endsWith(".json")))meta.append(document.createTextNode(" · "),link("Exact canvas",c.id));
        meta.append(imageLinks(out,c),link("Open in Mirador",reader(r,n,"plates-viewer.html")));
        if(c.summary)meta.append(create("p",c.summary));
        if(c.credit)meta.append(create("p",c.credit));
        if(update){
          const p=new URLSearchParams(location.search);
          p.delete("bibliotheca");p.delete("canvas");
          for(const el of panes){
            p.set(el.dataset.side,el.querySelector("select").value);
            p.set(el.dataset.side+"p",el.querySelector("input").value);
          }
          history.replaceState(null,"","?"+p+"#bib-compare");
        }
        key="kiliani.compare."+sel.value+"."+n;
        try{notes.value=localStorage.getItem(key)||""}catch{}
        prev.disabled=!list||n===1;next.disabled=!list||n===total;num.disabled=!list;notes.disabled=false;
      }catch{
        if(token!==seq)return;
        out.textContent="Manifest unavailable. Open the source to continue.";
      }
      exportButton.disabled=panes.every(el=>el.querySelector("textarea").disabled);
    }
    sel.onchange=()=>render(null,true);
    num.onchange=()=>render(num.value,true);
    prev.onclick=()=>render(+num.value-1,true);
    next.onclick=()=>render(+num.value+1,true);
    num.value=params.get(side+"p")||(records.find(x=>x.identifier===sel.value).initial_canvas||0)+1;
    render(num.value);
  }
  function start(){
    catalogue.then(({records})=>panes.forEach((pane,i)=>setup(pane,records,i)))
      .catch(()=>{root.querySelector("[role=status]").textContent="Catalogue unavailable."});
  }
  // Reading a local page alone should never contact unrelated image providers.
  if(params.has("a")||params.has("b")||location.hash==="#bib-compare"||!("IntersectionObserver" in window))start();
  else {
    const observer=new IntersectionObserver(entries=>{
      if(entries.some(e=>e.isIntersecting)){observer.disconnect();start()}
    });
    observer.observe(root.querySelector(".compare-grid"));
  }
  exportButton.onclick=()=>{
    const data={url:location.href,notes:panes.filter(p=>!p.querySelector("textarea").disabled).map(p=>({
      record:p.querySelector("select").value,canvas:Number(p.querySelector("input").value),note:p.querySelector("textarea").value
    }))};
    const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
    const a=create("a");a.href=u;a.download="kiliani-comparison.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);
  };
})();

