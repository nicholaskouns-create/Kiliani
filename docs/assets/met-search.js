// Index the museum's CC0 fields in a worker, only on request.
let cache=[],latest=0;
onmessage=async ({data:{id,query,page}})=>{
 latest=id;
 const terms=query.toLowerCase().trim().split(/\s+/).filter(Boolean);
 let count=0,rows=[],failed=0;
 for(let i=1;i<=26;i++){
   try{
     const part=cache[i]??=fetch('acquisition/met-'+String(i).padStart(3,'0')+'.json.gz').then(async r=>{
       if(!r.ok)throw Error(r.status);
       const buf=await r.arrayBuffer();
       const bytes=new Uint8Array(buf);
       const source=bytes[0]===31&&bytes[1]===139?new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip')):buf;
       return new Response(source).json();
     });
     const a=await part;
     if(latest!==id)return;
     for(const row of a){
       if(terms.length){const str=row.join(' ').toLowerCase();if(!terms.every(t=>str.includes(t)))continue}
       if(count>=page*20&&rows.length<20)rows.push(row);
       count++;
     }
   }catch{failed++;delete cache[i]}
   if(latest!==id)return;
   postMessage({id,count,rows,failed,part:i});
 }
};
