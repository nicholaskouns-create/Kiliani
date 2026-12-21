(() => {
  const files = ['met-kilian.json', ...Array.from({length:6},(_,i)=>'ecodices-00'+(i+1)+'.json')];
  const ready = Promise.allSettled(files.map(async file=>{
    const response=await fetch('assets/acquisition/'+file);
    if(!response.ok) throw Error(file);
    return response.json();
  })).then(results=>{
    const rows=results.flatMap(x=>x.value||[]);
    const records=rows.filter(x=>x.manifest_url).map(x=>{
      const key=x.manifest_url.split('/').at(-2);
      const [shelfmark,...title]=x.title.split(' : ');
      return {identifier:'e-codices-'+key,shelfmark,title:title.join(' : ')||key,
        institution:'e-codices',source_url:x.source_url,manifest_url:x.manifest_url,
        language:x.language,century:x.date,topics:[x.artist,x.institution,x.description],
        rights_note:x.rights||'See holding institution',initial_canvas:0,package_ids:['ecodices-oai-001']};
    });
    return {rows,records,failed:results.filter(x=>x.status==='rejected').length};
  });
  async function extend(data){
    const {records,failed}=await ready;
    const byId=new Map(data.records.map(x=>[x.identifier,x]));
    for(const r of records) {
      const old=byId.get(r.identifier);
      if(!old) byId.set(r.identifier,r);
      else old.topics=[...new Set([...(old.topics||[]),...r.topics])];
    }
    return {...data,records:[...byId.values()],failed};
  }
  window.KilianiDB={ready,extend};
})();
