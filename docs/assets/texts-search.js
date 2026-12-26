// Search the ancient-text collections in a worker. A row is
// [reference, title, original, english, link, note].
const norm=s=>s.normalize('NFKD').replace(/[\p{M}ʾʿ׳״'"’]/gu,'').toLowerCase();
const joined=s=>s.replace(/[-{}[\]#?!*⸢⸣]/g,'');
let index,held='',cache=[],latest=0;
async function load(set,i){
 const r=await fetch('texts/'+set+'-'+String(i).padStart(2,'0')+'.json.gz');
 if(!r.ok)throw Error(r.status);
 const buf=await r.arrayBuffer(),b=new Uint8Array(buf);
 const rows=await new Response(b[0]===31&&b[1]===139?new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip')):buf).json();
 return rows.map(row=>{const t=norm(row.join(' '));return [row,set==='oracc'||set==='etcsl'?t+' '+joined(t):t]});
}
onmessage=async({data:{id,query,page,sets}})=>{
 latest=id;
 index??=await (await fetch('texts/index.json')).json();
 const name=sets.join();if(name!==held){held=name;cache=[]}
 const terms=norm(query).trim().split(/\s+/).filter(Boolean),whole=terms.join(' ');
 const parts=sets.flatMap(s=>Array.from({length:index[s].shards},(_,i)=>[s,i+1]));
 const first=[],rest=[];let failed=0;
 for(let k=0;k<parts.length;k++){
  try{
   const part=cache[k]||await load(...parts[k]);
   if(latest!==id)return;
   if(sets.length===1)cache[k]=part;
   for(const [row,t] of part){
    if(!terms.every(x=>t.includes(x)||((parts[k][0]==='oracc'||parts[k][0]==='etcsl')&&joined(x)&&t.includes(joined(x)))))continue;
    // a dictionary's own headword or meaning comes before a mention
    const head=whole&&(norm(row[3])===whole||norm(row[1]).split(' · ').includes(whole)||norm(row[0])===whole);
    (head?first:rest).push([parts[k][0],row]);
   }
  }catch{failed++}
  if(latest!==id)return;
  postMessage({id,part:k+1,of:parts.length});
 }
 const all=first.concat(rest);
 postMessage({id,done:true,count:all.length,failed,terms,rows:all.slice(page*20,page*20+20)});
};
