(async()=>{
 const q=id=>document.getElementById('acq-'+id), form=q('search'),filter=q('filter'),out=q('results'),status=q('status');
 if(!form)return;
 const params=new URLSearchParams(location.search);
 form.value=params.get('q')||'';filter.value=params.get('archive')||'';
 const {rows,failed}=await KilianiDB.ready;
 const art=new Map(rows.filter(x=>x.viewer_canvas).map(x=>[x.identifier,x.viewer_canvas]));
 let page=0,worker,id=0,timer;
 function show(list,count,error){
   const pages=Math.max(1,Math.ceil(count/20));
   status.textContent=count.toLocaleString()+' matching records · Page '+(page+1)+' of '+pages+(error?' · '+error+' files unavailable':'');
   q('prev').disabled=!page;q('next').disabled=page+1>=pages;
   out.replaceChildren();
   for(const r of list){
     const card=document.createElement('article');card.className='bib-record';
     const h=document.createElement('h3');h.textContent=r.title||r.identifier;
     const p=document.createElement('p');p.textContent=[r.artist,r.date,r.medium,r.institution,r.language,r.number].filter(Boolean).join(' · ');
     const nav=document.createElement('div');nav.className='bib-actions';
     function link(label,url){const a=document.createElement('a');a.href=url;a.textContent=label;nav.append(a)}
     if(r.source_url?.startsWith('https://'))link('Institutional record',r.source_url);
     const n=art.get(r.identifier)||1;
     const key=r.manifest_url?'e-codices-'+r.manifest_url.split('/').at(-2):art.has(r.identifier)?'MET-KILIAN-OPEN':null;
     if(key){
       const args='?'+new URLSearchParams({bibliotheca:key,canvas:n});
       link('Reader','bibliotheca.html'+args+'#bib-viewer');link('Mirador','plates-viewer.html'+args);
       for(const side of ['a','b']){
         const u=new URLSearchParams(location.search);
         for(const k of ['manifest','bibliotheca','canvas'])u.delete(k);
         u.set(side,key);u.set(side+'p',n);link('Compare '+side.toUpperCase(),'bibliotheca.html?'+u+'#bib-compare');
       }
     }
     card.append(h,p,nav);out.append(card);
   }
 }
 function search(){
   id++;const query=form.value.trim(),group=filter.value;
   const u=new URL(location.href);
   for(const [k,v] of [['q',query],['archive',group]])v?u.searchParams.set(k,v):u.searchParams.delete(k);
   history.replaceState(null,'',u);
   if(group==='full'){
     worker??=new Worker('assets/met-search.js');
     status.textContent='Searching Met catalogue…';
     worker.onerror=()=>status.textContent='Search unavailable. The full catalogue ZIP is available above.';
     worker.onmessage=({data:d})=>{
       if(d.id!==id)return;
       if(d.part<26){status.textContent='Searching Met catalogue · '+d.part+' / 26';return}
       show(d.rows.map(([object,title,artist,date,medium,institution,number])=>({identifier:'MET-'+object,title,artist,date,medium,institution,number,source_url:'https://www.metmuseum.org/art/collection/search/'+object})),d.count,d.failed);
     };
     worker.postMessage({id,query:query.replace(/^MET-(?=\d)/i,''),page});return;
   }
   const terms=query.toLowerCase().split(/\s+/);
   const m=rows.filter(r=>(!group||r.dataset===group)&&terms.every(t=>[r.identifier,r.title,r.artist,r.date,r.language,r.institution,r.medium,r.description].join(' ').toLowerCase().includes(t)));
   show(m.slice(page*20,page*20+20),m.length,failed);
 }
 form.oninput=()=>{clearTimeout(timer);page=0;timer=setTimeout(search,240)};
 filter.onchange=()=>{page=0;search()};q('prev').onclick=()=>{page--;search()};q('next').onclick=()=>{page++;search()};search();
})();
